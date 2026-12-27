"""Study03: move a red box between two known poses in the RGB-D corridor."""

import argparse
import math
import os
from pathlib import Path
import subprocess
import tempfile
import time
import xml.etree.ElementTree as ET

WORLD = "rgbd_corridor"
MODEL = "study03_red_box"
POSITIONS = {"A": (-0.35, 0.0, 0.40), "B": (-0.35, -1.10, 0.40)}
MODEL_COMMAND = ["gz", "model", "-w", WORLD, "-m", MODEL]


def add_red_box(world, name, position):
    model = ET.SubElement(world, "model", name=name)
    ET.SubElement(model, "pose").text = " ".join(map(str, position)) + " 0 0 0"
    ET.SubElement(model, "static").text = "false"
    link = ET.SubElement(model, "link", name="box_link")
    # The original floor is visual only. Keep the box at its commanded height.
    ET.SubElement(link, "gravity").text = "false"
    for kind in ("visual", "collision"):
        shape = ET.SubElement(link, kind, name="box_" + kind)
        geometry = ET.SubElement(shape, "geometry")
        ET.SubElement(ET.SubElement(geometry, "box"), "size").text = "0.60 0.60 0.80"
        if kind == "visual":
            material = ET.SubElement(shape, "material")
            for field in ("ambient", "diffuse"):
                ET.SubElement(material, field).text = "0.95 0.025 0.025 1"


def launch():
    tree = ET.parse(Path(__file__).with_name("corridor.world"))
    world = tree.find("world")
    if world.get("name") != WORLD:
        raise ValueError("Unexpected corridor world")
    world.find("gui/camera/pose").text = "-4.65 -1.68 2.30 0 0.55 0.43"
    add_red_box(world, MODEL, POSITIONS["A"])

    with tempfile.TemporaryDirectory(prefix="study03-") as folder:
        scene = Path(folder) / "study03.world"
        tree.write(scene, encoding="utf-8", xml_declaration=True)
        subprocess.run(["gazebo", "--verbose", "-s", "libgazebo_ros_init.so", str(scene)],
                       check=True)


def position():
    result = subprocess.run(MODEL_COMMAND + ["-p"], capture_output=True, text=True,
                            timeout=5, check=True)
    fields = result.stdout.split()
    if len(fields) != 6:
        raise RuntimeError("Open Study03 and wait for the red box to appear.")
    return tuple(map(float, fields[:3]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("start", "pose", "capture", *POSITIONS))
    parser.add_argument("--out", type=Path, help="New directory for a single RGB-D snapshot")
    args = parser.parse_args()
    if (args.action == "capture") != (args.out is not None):
        parser.error("Use capture --out NEW_DIRECTORY for a snapshot")
    os.environ.update(GAZEBO_MASTER_URI="http://127.0.0.1:11349", GAZEBO_IP="127.0.0.1",
                      GAZEBO_MODEL_DATABASE_URI="", ROS_DOMAIN_ID="77", ROS_LOCALHOST_ONLY="1",
                      QT_QPA_PLATFORM="xcb", LIBGL_ALWAYS_SOFTWARE="1")
    if args.action == "start":
        launch()
        return
    xyz = position()
    if args.action == "capture":
        from study03_capture import capture

        label = next((key for key, point in POSITIONS.items() if math.dist(point, xyz) < 0.001), None)
        if label is None:
            raise RuntimeError("Move the box to A or B first.")
        capture(args.out, label, xyz, position)
        return
    if args.action in POSITIONS:
        target = POSITIONS[args.action]
        x, y, z = target
        subprocess.run(MODEL_COMMAND + ["-x", str(x), "-y", str(y), "-z", str(z)],
                       timeout=5, check=True)
        for _ in range(10):
            time.sleep(0.1)
            xyz = position()
            if math.dist(xyz, target) < 0.001:
                break
        else:
            raise RuntimeError(f"Expected {target}, Gazebo reported {xyz}")
    print(f"{MODEL}  x={xyz[0]:.2f}  y={xyz[1]:.2f}  z={xyz[2]:.2f} m")


if __name__ == "__main__":
    try:
        main()
    except (RuntimeError, subprocess.SubprocessError, OSError) as error:
        raise SystemExit(f"Study03: {error}") from error
