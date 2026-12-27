"""Replay fixed-camera relocation or occlusion, using depth to recheck the old box footprint."""

import argparse
from decimal import Decimal
import json
import math
from pathlib import Path
import tempfile

import cv2
import numpy as np

from study03_measure import BOX_LENGTH_M, ROOT, camera_pose, measure, world_center
from study03_memory import OBJECT_ID, answer

# Pilot thresholds for the simulated red box, not calibrated sensor parameters.
REQUIRED_CLEAR_VIEWS = 3
REQUIRED_NEW_VIEWS = 3  # Keep new-position confirmation fixed during ablations.
DEPTH_MARGIN_M = 0.05
ASSOCIATION_RADIUS_M = 0.10
MIN_SUPPORT = 0.90


def inspect_old_center(point, pose, info, depth):
    forward, left, up = np.subtract(point, pose[:3])
    front = forward - BOX_LENGTH_M / 2
    if front <= 0 or depth is None or depth.dtype != np.uint16:
        return "unknown", None
    if depth.shape != (info["height"], info["width"]) or any(info["distortion_coefficients"]):
        return "unknown", None
    k = np.array(info["camera_matrix_row_major"]).reshape(3, 3)
    u, v, _ = k @ [-left / front, -up / front, 1]
    # Inspect only the central part of the original box face, away from edges.
    radius = int(k[0, 0] * 0.15 / front)
    x, y = round(u), round(v)
    h, w = depth.shape
    if radius < 2 or x-radius < 0 or y-radius < 0 or x+radius >= w or y+radius >= h:
        return "unknown", None
    region = depth[y-radius:y+radius+1, x-radius:x+radius+1] / info["depth_units_per_m"]
    valid = region > 0
    if valid.mean() < MIN_SUPPORT:
        return "unknown", None
    median = round(float(np.median(region[valid])), 4)
    if np.mean(valid & (region < front - DEPTH_MARGIN_M)) >= MIN_SUPPORT:
        return "occluded", median
    if np.mean(region > forward + BOX_LENGTH_M / 2 + DEPTH_MARGIN_M) >= MIN_SUPPORT:
        return "clear", median
    if np.mean(np.abs(region - front) <= DEPTH_MARGIN_M) >= MIN_SUPPORT:
        return "supported", median
    return "unknown", median


def replay(folders, assume_fixed, threshold=REQUIRED_CLEAR_VIEWS, *, trace=None):
    if threshold < 1 or not folders:
        raise ValueError("Expected a positive threshold and at least one observation")
    retired = False
    pose = camera_pose()
    old = candidate = None
    streak = 0
    previous_time = None
    for folder in folders:
        info = json.loads((folder / "metadata.json").read_text())
        stamp = Decimal(info["timestamp"])
        if previous_time is not None and stamp <= previous_time:
            raise ValueError("Observations must have distinct, increasing timestamps")
        previous_time = stamp
        poses = folder / "camera_pose.txt"
        pose_ok = assume_fixed
        if poses.exists():
            readings = np.loadtxt(poses)
            pose_ok = readings.shape == (2, 6) and np.allclose(readings, pose, atol=1e-5, rtol=0)
        point = None
        if pose_ok:
            try:
                center, _ = measure(folder, verbose=False)
                point = world_center(center, pose).tolist()
            except ValueError:
                # A failed detection alone cannot invalidate the old location.
                pass
        if old is None:
            if point is None:
                raise ValueError("First observation needs a valid pose and visible box")
            old = dict(center_world_m=point, timestamp_s=info["timestamp"], source=folder.name)
        evidence, median = "unknown", None
        if pose_ok:
            depth = cv2.imread(str(folder / "depth.png"), cv2.IMREAD_UNCHANGED)
            evidence, median = inspect_old_center(old["center_world_m"], pose, info, depth)
        same = point is not None and math.dist(point, old["center_world_m"]) <= ASSOCIATION_RADIUS_M
        streak = streak + 1 if evidence == "clear" else 0
        if evidence == "clear" and point is not None and not same:
            if candidate and math.dist(candidate["center_world_m"], point) <= ASSOCIATION_RADIUS_M:
                count = candidate["views"] + 1
            else:
                count = 1
            candidate = dict(center_world_m=point, timestamp_s=info["timestamp"],
                             source=folder.name, views=count)
        else:
            candidate = None

        box = {"history": []}
        # Withdrawal and confirmation are separate decisions in this single-move replay.
        retired = retired or streak >= threshold
        if retired:
            old["status"] = "invalid"
            box["history"].append(old)
            if candidate and candidate["views"] >= REQUIRED_NEW_VIEWS:
                box["current"] = dict(candidate, status="valid")
        else:
            if same and evidence == "supported":
                old.update(status="valid", source=folder.name, timestamp_s=info["timestamp"],
                           center_world_m=point)
            else:
                old["status"] = "pending"
            box["current"] = old
        box["review"] = dict(frame=folder.name, evidence=evidence, median_depth_m=median,
                             consecutive_clear=streak, old_status=old["status"])
        if trace is not None:
            trace.append(dict(box["review"], timestamp_s=info["timestamp"],
                              current_status=box.get("current", {}).get("status", "unconfirmed")))
        else:
            print(folder.name, evidence, median, "m", streak, old["status"])
        if retired and "current" in box:
            break
    return {"frame": "world", "objects": {OBJECT_ID: box}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--occlusion", action="store_true", help="Replay temporary occlusion at A")
    mode.add_argument("--original", action="store_true", help="Replay the original A/B snapshots")
    mode.add_argument("--long", action="store_true", help="Two observations at A, then five at B")
    parser.add_argument("--until", type=int)
    parser.add_argument("--threshold", type=int, choices=(1, 2, 3, 5),
                        help="Consecutive clear views required to retire the old position")
    args = parser.parse_args()
    root = ROOT / "runs/study03"
    sequence = "occlusion01" if args.occlusion else "recheck01"
    if args.long:
        sequence = "relocation07"
    limit = 7 if args.long else 5
    if args.until is None:
        args.until = limit
    if not 1 <= args.until <= limit:
        parser.error(f"--until must be between 1 and {limit}")
    if args.original:
        folders = [root / "A", root / "B"]
        name = "original"
        print("Original A/B: assuming the camera stayed at its start pose.")
    else:
        folders = [root / sequence / f"{i:02d}" for i in range(1, args.until+1)]
        name = f"frame{args.until:02d}"
    result = replay(folders, args.original, args.threshold or REQUIRED_CLEAR_VIEWS)
    if args.threshold is not None:
        name += f"_k{args.threshold}"
    output = ROOT / "output/study03" / sequence / (name + ".json")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", dir=output.parent, delete=False) as temp:
        json.dump(result, temp, indent=2, allow_nan=False)
    Path(temp.name).replace(output)
    answer("红色箱子在哪里", result["objects"])


if __name__ == "__main__":
    main()
