"""Compare confirmed red_box_01 queries on the nine-frame distractor replay."""

from math import dist
from statistics import mean

import numpy as np

from study03_measure import ROOT, camera_pose
from study03_memory import OBJECT_ID
from study04 import Case, POSITION_TOLERANCE_M, evaluate, load_sequence, stage_frames
from study04_boxes import TwoBoxMemory, detect_boxes
from tempfile import TemporaryDirectory
from pathlib import Path


def track_target(folders, *, use_cooccurrence=True):
    memory = TwoBoxMemory(use_cooccurrence=use_cooccurrence)
    pose = camera_pose()
    for folder in folders:
        readings = np.loadtxt(folder / "camera_pose.txt")
        if readings.shape != (2, 6) or not np.allclose(readings, pose, atol=1e-5, rtol=0):
            raise ValueError(f"Expected a fixed camera in {folder}")
        boxes, depth, info = detect_boxes(folder, pose)
        rows = memory.update(boxes, depth, info, pose)
        # A tentative ID ends in '?'. Never score the cached old position as an answer.
        yield next((box.point for key, _, box in rows if key == OBJECT_ID), None)


def display(error):
    if error is None:
        return "no answer"
    status = "correct" if error <= POSITION_TOLERANCE_M else "wrong"
    return f"{status} {error:.6f}"


def correct_count(errors):
    return sum(e is not None and e <= POSITION_TOLERANCE_M for e in errors)


def summary(name, errors):
    answered = [e for e in errors if e is not None]
    correct = correct_count(errors)
    average = f"{mean(answered):.6f} m" if answered else "N/A"
    print(f"{name}: correct={correct}/{len(errors)}  wrong={len(answered)-correct}  "
          f"unanswered={len(errors)-len(answered)}  QSR={correct/len(errors):.2%}  "
          f"mean OLE (answered)={average}")


def compare():
    frames = load_sequence(ROOT / "runs/study04/capture05/distractor", 9)
    case = Case("same_color_distractor", frames)
    with TemporaryDirectory() as tmp:
        folders = stage_frames(Path(tmp), frames)
        baseline = evaluate(case, folders, threshold=3)
        positions = list(track_target(folders))

    before = [row["position_error_m"] for row in baseline]
    after = [dist(point, frame.truth) if point is not None else None
             for point, frame in zip(positions, frames, strict=True)]
    reused = [row["frame"] for row in baseline if not row["processed"]]
    return before, after, reused


def main():
    before, after, reused = compare()
    print("Frame  Baseline (m)         TwoBox (m)")
    for i, (old, new) in enumerate(zip(before, after, strict=True), 1):
        print(f"{i:02d}     {display(old):20} {display(new)}")
    summary("Baseline", before)
    summary("TwoBox", after)
    common = [i for i in range(len(before)) if before[i] is not None and after[i] is not None]
    if common:
        print("Common answered frames:", [i + 1 for i in common])
        print(f"Paired mean OLE: {mean(before[i] for i in common):.6f} m -> "
              f"{mean(after[i] for i in common):.6f} m")
    print("Baseline reused its last answer on frames:", reused)


if __name__ == "__main__":
    main()
