"""Replay Study03 against controlled RGB-D disturbances and Gazebo ground truth."""

import argparse
import csv
from dataclasses import dataclass, replace
import json
import math
import os
from pathlib import Path
import tempfile

import cv2
import numpy as np

from study03_measure import ROOT
from study03_recheck import OBJECT_ID, REQUIRED_NEW_VIEWS, replay

THRESHOLDS = (1, 3, 5)
POSITION_TOLERANCE_M = 0.10


@dataclass(frozen=True)
class Frame:
    source: Path
    info: dict
    truth: tuple
    timestamp: str
    depth_missing: bool = False


@dataclass(frozen=True)
class Case:
    name: str
    frames: list[Frame]
    recovery_start: int | None = None


def load_frame(folder):
    info = json.loads((folder / "metadata.json").read_text())
    return Frame(folder.resolve(), info, tuple(info["box_center_world_m"]), info["timestamp"])


def load_sequence(folder, length):
    return [load_frame(folder / f"{index:02d}") for index in range(1, length + 1)]


def build_cases(capture):
    control = load_sequence(capture / "control", 9)
    distractor = load_sequence(capture / "distractor", 9)
    clipped = load_sequence(capture / "distractor_clipped", 9)
    study03 = ROOT / "runs/study03"
    occlusion = load_sequence(study03 / "occlusion01", 5)
    stationary_tail = [
        *load_sequence(study03 / "relocation07", 2),
        *load_sequence(study03 / "recheck01", 2),
        occlusion[-1],
    ]
    # Keep the control sequence's timestamps as a common clock for paired injection.
    stationary = [replace(frame, timestamp=clock.timestamp) for frame, clock in
                  zip(control[:4] + stationary_tail, control, strict=True)]
    cases = [
        Case("relocation_control", control),
        Case("same_color_distractor", distractor),
        Case("clipped_distractor", clipped),
        Case("physical_occlusion", occlusion, recovery_start=5),
        Case("stationary_control", stationary),
    ]
    for count in (1, 2, 3):
        wrong_packets = [
            replace(control[index], truth=stationary[index].truth)
            for index in range(4, 4 + count)
        ]
        cases.append(Case(f"false_frames_{count}",
                          stationary[:4] + wrong_packets + stationary[4 + count:],
                          recovery_start=5 + count))
    for count in (1, 2):
        masked = [replace(frame, depth_missing=True) for frame in control[5:5 + count]]
        cases.append(Case(f"depth_dropout_{count}",
                          control[:5] + masked + control[5 + count:],
                          recovery_start=6 + count))
    return cases


def stage_frames(path, frames):
    folders = []
    for index, frame in enumerate(frames, 1):
        folder = path / f"{index:02d}"
        folder.mkdir(parents=True)
        for name in ("rgb.png", "depth.png", "camera_pose.txt"):
            original = frame.source / name
            if not original.is_file():
                raise ValueError(f"Missing input file {original}")
            if name == "depth.png" and frame.depth_missing:
                invalid = np.zeros((frame.info["height"], frame.info["width"]), dtype=np.uint16)
                if not cv2.imwrite(str(folder / name), invalid):
                    raise OSError(f"Could not write invalid depth image to {folder}")
            else:
                (folder / name).symlink_to(original)
        info = {key: frame.info[key] for key in ("height", "width", "distortion_coefficients",
                                                "camera_matrix_row_major", "depth_units_per_m")}
        info["timestamp"] = frame.timestamp
        (folder / "metadata.json").write_text(json.dumps(info) + "\n")
        folders.append(folder)
    return folders


def evaluate(case, folders, threshold):
    rows = []
    for index, frame in enumerate(case.frames, 1):
        # Query every prefix through the original Study03 replay entry point.
        trace = []
        result = replay(folders[:index], False, threshold, trace=trace)
        box = result["objects"][OBJECT_ID]
        current = box.get("current", {})
        retired = bool(box["history"])
        first_retirement = retired and not (rows and rows[-1]["retired"])
        processed = trace[-1]["frame"] == folders[index - 1].name
        status = current.get("status", "unconfirmed")
        position = current.get("center_world_m") if status == "valid" else None
        error = math.dist(position, frame.truth) if position is not None else None
        false_retirement = (first_retirement and math.dist(
            box["history"][-1]["center_world_m"], frame.truth
        ) <= POSITION_TOLERANCE_M)
        assessment = status
        if error is not None:
            assessment = "correct" if error <= POSITION_TOLERANCE_M else "wrong"
        rows.append({
            "frame": index,
            "timestamp_s": frame.timestamp,
            "source": os.path.relpath(frame.source, ROOT),
            "source_timestamp_s": frame.info["timestamp"],
            "truth_world_m": frame.truth,
            "distractor_world_m": frame.info.get("distractor_center_world_m"),
            "depth_missing": frame.depth_missing,
            "processed": processed,
            "evidence": trace[-1]["evidence"] if processed else None,
            "median_depth_m": trace[-1]["median_depth_m"] if processed else None,
            "consecutive_clear": trace[-1]["consecutive_clear"] if processed else None,
            "old_status": trace[-1]["old_status"],
            "retired": retired,
            "false_retirement": false_retirement,
            "query_status": status,
            "query_world_m": position,
            "query_source": current.get("source") if position is not None else None,
            "position_error_m": error,
            "assessment": assessment,
        })
    return rows


def summarize(case, threshold, rows):
    move_frame = next((row["frame"] for row in rows
                       if math.dist(case.frames[0].truth, row["truth_world_m"]) > POSITION_TOLERANCE_M), None)
    correct = [row["frame"] for row in rows if row["assessment"] == "correct"]
    wrong = [row["frame"] for row in rows if row["assessment"] == "wrong"]
    new_confirmed = next((frame for frame in correct if move_frame and frame >= move_frame), None)
    recovery = next((frame for frame in correct if case.recovery_start and
                     frame >= case.recovery_start), None)
    return {
        "case": case.name,
        "threshold": threshold,
        "frames": len(rows),
        "move_frame": move_frame,
        "retired_frame": next((row["frame"] for row in rows if row["retired"]), None),
        "false_retired_frame": next((row["frame"] for row in rows if row["false_retirement"]), None),
        "first_wrong_frame": wrong[0] if wrong else None,
        "wrong_frames": len(wrong),
        "correct_frames": len(correct),
        "new_confirmed_frame": new_confirmed,
        "confirmation_delay_frames": new_confirmed - move_frame if new_confirmed else None,
        "recovery_start": case.recovery_start,
        "recovery_frame": recovery,
        "last_assessment": rows[-1]["assessment"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("capture", type=Path, help="captures from study04_capture.py")
    parser.add_argument("output", type=Path, help="new directory for CSV and JSON results")
    args = parser.parse_args()
    if args.output.exists():
        parser.error("Choose a new output directory")
    cv2.setNumThreads(1)
    summaries, results = [], []
    with tempfile.TemporaryDirectory(prefix="study04-") as scratch:
        for case in build_cases(args.capture):
            folders = stage_frames(Path(scratch) / case.name, case.frames)
            for threshold in THRESHOLDS:
                rows = evaluate(case, folders, threshold)
                summary = summarize(case, threshold, rows)
                summaries.append(summary)
                results.append({"summary": summary, "frames": rows})

    args.output.mkdir(parents=True, exist_ok=False)
    with (args.output / "summary.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=summaries[0].keys())
        writer.writeheader()
        writer.writerows(summaries)
    trace = {"position_tolerance_m": POSITION_TOLERANCE_M,
             "new_views_required": REQUIRED_NEW_VIEWS, "runs": results}
    (args.output / "trace.json").write_text(json.dumps(trace, indent=2, allow_nan=False) + "\n")
    print(f"Saved {len(summaries)} replays to {args.output.resolve()}")


if __name__ == "__main__":
    main()
