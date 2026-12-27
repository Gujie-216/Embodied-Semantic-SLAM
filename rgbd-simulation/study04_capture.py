"""Record Gazebo relocations with a fully visible or clipped red distractor."""

import argparse
import json
import os
from pathlib import Path
import subprocess
import time
import xml.etree.ElementTree as ET

import cv2
import numpy as np

from record_rgbd import gazebo_environment
from study03 import MODEL, POSITIONS, WORLD, add_red_box
from study03_capture import capture, observe
from study03_measure import ROOT, camera_pose

DISTRACTOR = "study04_red_distractor"
DISTRACTOR_VISIBLE = (-0.43, 0.85, 0.40)
DISTRACTOR_CLIPPED = (-0.95, 0.65, 0.40)
DISTRACTOR_HIDDEN = (-0.95, 4.00, 0.40)


def model_command(model, env, *args):
    return subprocess.run(
        ["gz", "model", "-w", WORLD, "-m", model, *args],
        env=env, capture_output=True, text=True, timeout=3, check=True,
    ).stdout


def model_pose(model, env):
    fields = model_command(model, env, "-p").split()
    if len(fields) != 6:
        raise ValueError(f"No Gazebo pose for {model}")
    pose = np.array([float(field) for field in fields])
    if not np.isfinite(pose).all():
        raise ValueError(f"Nonfinite Gazebo pose for {model}")
    return pose


def wait_for_pose(server, model, env, xyz):
    deadline = time.monotonic() + 15
    last = None
    while time.monotonic() < deadline and server.poll() is None:
        try:
            actual = model_pose(model, env)
        except (subprocess.SubprocessError, ValueError) as error:
            last = str(error)
            time.sleep(0.1)
            continue
        last = actual.tolist()
        if np.allclose(actual, (*xyz, 0, 0, 0), atol=1e-5, rtol=0):
            return
        time.sleep(0.1)
    raise RuntimeError(f"Gazebo did not report {model} at {xyz}. Last reading: {last}")


def move(server, model, env, xyz):
    x, y, z = map(str, xyz)
    model_command(model, env, "-x", x, "-y", y, "-z", z)
    wait_for_pose(server, model, env, xyz)


def record_sequence(path, server, env, distractor_position=None):
    move(server, MODEL, env, POSITIONS["A"])
    move(server, DISTRACTOR, env, DISTRACTOR_HIDDEN)
    fixed_pose = camera_pose()
    for frame in range(1, 10):
        if distractor_position is not None and frame == 3:
            move(server, DISTRACTOR, env, distractor_position)
        if frame == 5:
            move(server, MODEL, env, POSITIONS["B"])
        label = "A" if frame < 5 else "B"
        visible = distractor_position is not None and frame >= 3
        folder = path / f"{frame:02d}"
        before = model_pose("rgbd_car", env)
        target = model_pose(MODEL, env)
        decoy_before = model_pose(DISTRACTOR, env)
        capture(folder, label, tuple(target[:3]), lambda: model_pose(MODEL, env)[:3])
        after = model_pose("rgbd_car", env)
        decoy_after = model_pose(DISTRACTOR, env)
        if not np.allclose([before, after], fixed_pose, atol=1e-5, rtol=0):
            raise RuntimeError(f"Camera moved during {folder}")
        decoy_expected = distractor_position if visible else DISTRACTOR_HIDDEN
        if not np.allclose([decoy_before, decoy_after], (*decoy_expected, 0, 0, 0),
                           atol=1e-5, rtol=0):
            raise RuntimeError(f"Distractor moved during {folder}")
        np.savetxt(folder / "camera_pose.txt", [before, after], fmt="%.9f")
        metadata = folder / "metadata.json"
        info = json.loads(metadata.read_text())
        info["distractor_center_world_m"] = decoy_after[:3].tolist() if visible else None
        metadata.write_text(json.dumps(info, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new directory for the three capture conditions")
    parser.add_argument("--domain-id", type=int, choices=range(102), metavar="0–101", default=78)
    args = parser.parse_args()
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    os.environ.update(ROS_DOMAIN_ID=str(args.domain_id), ROS_LOCALHOST_ONLY="1")
    env = gazebo_environment(output)
    cv2.setNumThreads(1)
    scene = ET.parse(ROOT / "corridor.world")
    world = scene.find("world")
    add_red_box(world, MODEL, POSITIONS["A"])
    add_red_box(world, DISTRACTOR, DISTRACTOR_HIDDEN)
    world_path = output / "study04.world"
    scene.write(world_path, encoding="utf-8", xml_declaration=True)

    with (output / "gazebo.log").open("w") as log, subprocess.Popen(
        ["gzserver", "--verbose", "--lockstep", "-s", "libgazebo_ros_init.so", str(world_path)],
        env=env, cwd=output, stdout=log, stderr=subprocess.STDOUT,
    ) as server:
        try:
            # Wait for the renderer and ROS topics before querying model poses.
            observe()
            wait_for_pose(server, MODEL, env, POSITIONS["A"])
            wait_for_pose(server, DISTRACTOR, env, DISTRACTOR_HIDDEN)
            record_sequence(output / "control", server, env)
            record_sequence(output / "distractor", server, env, DISTRACTOR_VISIBLE)
            record_sequence(output / "distractor_clipped", server, env, DISTRACTOR_CLIPPED)
        finally:
            if server.poll() is None:
                try:
                    subprocess.run(["gz", "topic", "-p", "/gazebo/server/control", "-m", "stop: true"],
                                   env=env, stdout=log, stderr=subprocess.STDOUT, timeout=3)
                    server.wait(timeout=5)
                except subprocess.TimeoutExpired:
                    server.terminate()
                    try:
                        server.wait(timeout=3)
                    except subprocess.TimeoutExpired:
                        server.kill()
                        server.wait()


if __name__ == "__main__":
    main()
