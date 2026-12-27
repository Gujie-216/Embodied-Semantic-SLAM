"""Measure a fixed-orientation red box from Study03's stationary RGB-D camera."""

import json
from pathlib import Path
import xml.etree.ElementTree as ET

import cv2
import numpy as np

ROOT = Path(__file__).resolve().parent
BOX_LENGTH_M = 0.60  # Along the optical axis, from study03.py.


def measure(folder, *, verbose=True):
    red, depth, info = read_red_depth(folder)
    center, (u, v, raw) = measure_front(red, depth, info)
    if verbose:
        z = raw / info["depth_units_per_m"]
        surface = center - [0, 0, BOX_LENGTH_M / 2]
        print(f"{folder.name}: (u,v)=({u},{v}), depth={raw}, Z={z:.4f} m")
        print("  front_camera_m =", surface, " center_camera_m =", center)
    return center, info


def read_red_depth(folder):
    info = json.loads((folder / "metadata.json").read_text())
    rgb = cv2.imread(str(folder / "rgb.png"))
    depth = cv2.imread(str(folder / "depth.png"), cv2.IMREAD_UNCHANGED)
    if rgb is None or depth is None or depth.dtype != np.uint16 or depth.shape != rgb.shape[:2]:
        raise ValueError(f"Expected registered RGB and uint16 depth in {folder}")
    if depth.shape != (info["height"], info["width"]) or any(info["distortion_coefficients"]):
        raise ValueError("Expected Study03 calibration with zero distortion")

    red = cv2.inRange(rgb, (0, 0, 100), (12, 12, 255)) > 0
    return red, depth, info


def measure_front(red, depth, info):
    # The flat front has constant Z in this simulation. Side and top depths vary.
    samples = depth[red & (depth > 0)]
    if not samples.size:
        raise ValueError("No valid red pixels")
    raw = np.bincount(samples).argmax()
    front = (red & (depth == raw)).astype(np.uint8)
    _, _, stats, _ = cv2.connectedComponentsWithStats(front)
    x, y, w, h, area = stats[1 + stats[1:, cv2.CC_STAT_AREA].argmax()]
    if area < 0.9 * w * h or min(w, h) < 20 or x == 0 or y == 0 or x+w == depth.shape[1] or y+h == depth.shape[0]:
        raise ValueError("Expected an unobstructed rectangular front face")
    u, v = x + (w - 1) / 2, y + (h - 1) / 2
    k = np.array(info["camera_matrix_row_major"]).reshape(3, 3)
    z = raw / info["depth_units_per_m"]
    surface = z * np.linalg.solve(k, [u, v, 1])
    center = surface + [0, 0, BOX_LENGTH_M / 2]
    return center, (u, v, raw)


def camera_pose():
    scene = ET.parse(ROOT / "corridor.world")
    pose = np.fromstring(scene.findtext(".//model[@name='rgbd_car']/pose"), sep=" ")
    if any(pose[3:]):
        raise ValueError("Expected the original camera orientation")
    return pose


def world_center(center, pose):
    # Camera (right, down, forward) to world (forward, left, up).
    right, down, forward = center
    return pose[:3] + [forward, -right, -down]


def main():
    np.set_printoptions(precision=5, suppress=True)
    pose = camera_pose()
    print("Assuming a stationary camera at the corridor start pose:", pose)
    points = []
    truth = []
    for name in ("A", "B"):
        center, info = measure(ROOT / "runs" / "study03" / name)
        world = world_center(center, pose)
        points.append(world)
        print("  center_world_m =", world)
        truth.append(info["box_center_world_m"])
    delta = points[1] - points[0]
    distance = np.linalg.norm(delta)
    reference = np.linalg.norm(np.subtract(truth[1], truth[0]))
    print("delta_world_m =", delta)
    print(f"distance = {distance:.5f} m, Gazebo = {reference:.5f} m")
    print(f"absolute distance error = {abs(distance - reference) * 1000:.2f} mm")


if __name__ == "__main__":
    main()
