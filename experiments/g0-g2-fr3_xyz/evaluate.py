"""Summarize valid tracking frames, outages, and 1 s relative pose error."""

import csv
from bisect import bisect_left
import json
from pathlib import Path
import sys
from zipfile import ZipFile

from evo.core import sync
from evo.tools import file_interface
import numpy as np
from scipy.spatial.transform import Rotation


def outages(rows, tracked):
    began, recovered = None, []
    ever_tracked = False
    for row, valid in zip(rows, tracked):
        timestamp = float(row["timestamp"])
        if valid:
            ever_tracked = True
            if began is not None:
                recovered.append(timestamp - began)
                began = None
        elif ever_tracked and began is None:
            began = timestamp
    return recovered, began is not None


def one_second_rpe(reference_file, estimate_file):
    reference, estimate = sync.associate_trajectories(
        file_interface.read_tum_trajectory_file(str(reference_file)),
        file_interface.read_tum_trajectory_file(str(estimate_file)),
        max_diff=0.02,
    )
    stamps = reference.timestamps
    pairs = []
    for start, stamp in enumerate(stamps):
        target = stamp + 1.0
        point = bisect_left(stamps, target)
        available = [end for end in (point - 1, point) if start < end < len(stamps)]
        if available:
            end = min(available, key=lambda index: abs(stamps[index] - target))
            if abs(stamps[end] - target) <= 0.02:
                pairs.append((start, end))
    if not pairs:
        return {"rpe_pairs": 0}
    starts, ends = np.array(pairs).T
    # Pose matrices encode world-from-camera. t0^-1 @ t1 is relative motion.
    ref = np.array(reference.poses_se3)
    est = np.array(estimate.poses_se3)
    ref_rel = np.linalg.inv(ref[starts]) @ ref[ends]
    est_rel = np.linalg.inv(est[starts]) @ est[ends]
    error = np.linalg.inv(ref_rel) @ est_rel
    angle_deg = np.degrees(Rotation.from_matrix(error[:, :3, :3]).magnitude())
    return {
        "rpe_pairs": len(pairs),
        "rpe_translation_rmse_m": float(np.sqrt(np.mean(np.sum(error[:, :3, 3] ** 2, axis=1)))),
        "rpe_rotation_rmse_deg": float(np.sqrt(np.mean(angle_deg ** 2))),
    }


def summarize(run, reference):
    with (run / "frames.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    input_pairs = (run / "associations.txt").read_text().splitlines()
    if len(rows) != len(input_pairs):
        raise ValueError("Input/processed frame counts differ")
    if not all(abs(float(row["timestamp"]) - float(pair.split()[0])) < 1e-6
               for row, pair in zip(rows, input_pairs)):
        raise ValueError("Input/processed frame timestamps differ")
    tracked = [int(row["state"]) in (2, 5) for row in rows]
    recovered, trailing = outages(rows, tracked)
    elapsed = np.array([float(row["tracking_seconds"]) for row in rows]) * 1000
    estimate = run / "CameraTrajectory.txt"
    trajectory = estimate.read_text().splitlines()
    valid_times = {round(float(row["timestamp"]), 6) for row, valid in zip(rows, tracked) if valid}
    # Position export may include poses that are outside the valid tracking states.
    scored = run / "tracked_trajectory.txt"
    scored.write_text("".join(row + "\n" for row in trajectory
                              if round(float(row.split()[0]), 6) in valid_times))
    scored_count = len(scored.read_text().splitlines())
    result = {
        "input_pairs": len(rows),
        "valid_tracking_frames": sum(tracked),
        "exported_poses": len(trajectory),
        "valid_exported_poses": scored_count,
        "tracking_completeness": sum(tracked) / len(rows),
        "valid_pose_coverage": scored_count / len(rows),
        "tracking_outages": len(recovered) + int(trailing),
        "recovery_seconds": recovered,
        "unrecovered_at_end": trailing,
        "tracking_call_p50_ms": float(np.median(elapsed)),
        "tracking_call_p95_ms": float(np.percentile(elapsed, 95)),
        "keypoints_median": float(np.median([int(row["keypoints"]) for row in rows])),
    }
    if (run / "ape" / "ape.zip").is_file():
        from io import BytesIO
        with ZipFile(run / "ape" / "ape.zip") as archive:
            result["ate_rmse_m"] = json.loads(archive.read("stats.json"))["rmse"]
            result["ate_poses"] = int(np.load(BytesIO(archive.read("error_array.npy"))).size)
        result.update(one_second_rpe(reference, scored))
    (run / "summary.json").write_text(json.dumps(result, indent=2) + "\n")


if __name__ == "__main__":
    summarize(Path(sys.argv[1]), Path(sys.argv[2]))
