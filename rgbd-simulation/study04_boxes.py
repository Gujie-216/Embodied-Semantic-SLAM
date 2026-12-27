"""Replay the fixed-camera two-box exercise, assigning IDs by co-occurrence."""

import argparse
from dataclasses import dataclass
from pathlib import Path

import cv2
import numpy as np

from study03_measure import ROOT, camera_pose, measure_front, read_red_depth, world_center
from study03_recheck import ASSOCIATION_RADIUS_M, REQUIRED_NEW_VIEWS, inspect_old_center


@dataclass
class Detection:
    point: np.ndarray
    pixel: tuple


def detect_boxes(folder, pose):
    red, depth, info = read_red_depth(folder)
    count, labels, stats, _ = cv2.connectedComponentsWithStats(red.astype("uint8"))
    boxes = []
    for label in range(1, count):  # Label 0 is the background.
        if stats[label, cv2.CC_STAT_AREA] < 360:
            continue  # A valid 20 x 20 front needs at least 90% support.
        try:
            center, (u, v, _) = measure_front(labels == label, depth, info)
        except ValueError:
            continue  # A clipped or missing face cannot provide a reliable center.
        boxes.append(Detection(world_center(center, pose), (round(u), round(v))))
    return boxes, depth, info


def nearby(a, b):
    return np.linalg.norm(a - b) <= ASSOCIATION_RADIUS_M


class TwoBoxMemory:
    """One initial target, then a second box. Only one can move at a time."""

    def __init__(self, *, use_cooccurrence=True, recheck=True, asymmetric=False):
        self.use_cooccurrence = use_cooccurrence
        self.required_views = REQUIRED_NEW_VIEWS if recheck else 1
        self.return_views = 2 if asymmetric and recheck else self.required_views
        self.previous_positions = {}
        self.positions = {}
        self.pending = None

    def confirmation_views(self, key, candidate, depth, info, pose):
        history = self.previous_positions.get(key)
        returning = history is not None and nearby(history, candidate.point)
        return self.return_views if returning else self.required_views

    def update(self, boxes, depth, info, pose):
        previous = self.pending
        self.pending = None
        if not self.positions:
            if len(boxes) != 1:
                raise ValueError("Start with one visible target")
            self.positions["red_box_01"] = boxes[0].point
            return [("red_box_01", "new", boxes[0])]

        # Accept a local match only when unique in both directions.
        pairs = [(key, i) for key, point in self.positions.items()
                 for i, box in enumerate(boxes) if nearby(point, box.point)]
        matched = dict(pairs)
        if len(matched) != len(pairs) or len(set(matched.values())) != len(pairs) or len(boxes) > 2:
            return [("?", "ambiguous", box) for box in boxes]

        rows = []
        for key, i in matched.items():
            self.positions[key] = boxes[i].point
            rows.append((key, "matched", boxes[i]))
        remaining = [box for i, box in enumerate(boxes) if i not in matched.values()]
        if not remaining:
            return rows
        if not self.use_cooccurrence:
            # Keep only the target's history. A distant nearest neighbour is
            # a relocation proposal, still subject to depth and view checks.
            if matched:
                return rows
            missing = "red_box_01"
            distances = [np.linalg.norm(box.point - self.positions[missing]) for box in remaining]
            if len(distances) == 2 and np.isclose(*distances):
                return [("?", "ambiguous", box) for box in remaining]
            other = remaining[np.argmin(distances)]
        elif not matched:
            return [("?", "ambiguous", box) for box in remaining]
        else:
            # With two detections and one match, the other box is distinct.
            other = remaining[0]
            if len(self.positions) == 1:
                self.positions["red_box_02"] = other.point
                return rows + [("red_box_02", "new", other)]
            missing = next(key for key in self.positions if key not in matched)
        evidence, _ = inspect_old_center(self.positions[missing], pose, info, depth)
        if evidence != "clear":
            return rows + [("?", evidence, other)]
        required = self.confirmation_views(missing, other, depth, info, pose)
        views = 1
        if (previous and previous[0] == missing and nearby(previous[1], other.point)
                and previous[3] == required):
            views += previous[2]
        if views < required:
            self.pending = (missing, other.point, views, required)
            return rows + [(missing + "?", f"pending {views}/{required}", other)]
        self.previous_positions[missing] = self.positions[missing].copy()
        self.positions[missing] = other.point
        return rows + [(missing, "relocated", other)]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--until", type=int, choices=range(1, 10), default=9)
    parser.add_argument("--no-recheck", action="store_true",
                        help="Confirm relocation on the first clear view with a candidate")
    parser.add_argument("--no-cooccurrence", action="store_true",
                        help="Track only the target and propose its nearest 3D candidate after a move")
    parser.add_argument("--image", type=Path, help="save the last frame with IDs as a new PNG")
    args = parser.parse_args()
    pose = camera_pose()
    memory = TwoBoxMemory(use_cooccurrence=not args.no_cooccurrence, recheck=not args.no_recheck)
    for frame in range(1, args.until + 1):
        folder = ROOT / "runs/study04/capture05/distractor" / f"{frame:02d}"
        readings = np.loadtxt(folder / "camera_pose.txt")
        if readings.shape != (2, 6) or not np.allclose(readings, pose, atol=1e-5, rtol=0):
            raise ValueError(f"Expected fixed camera in {folder}")
        boxes, depth, info = detect_boxes(folder, pose)
        rows = memory.update(boxes, depth, info, pose)
        for key, status, box in sorted(rows, key=lambda row: row[0]):
            xyz = ", ".join(f"{value:.3f}" for value in box.point)
            print(f"{frame:02d}  {key:12} {status:12} ({xyz}) m")

    if args.image:
        image = cv2.imread(str(folder / "rgb.png"))
        for key, status, box in rows:
            x, y = box.pixel
            color = (0, 220, 255) if "?" in key else (100, 255, 130)
            cv2.circle(image, (x, y), 5, color, -1)
            cv2.putText(image, key, (x - 54, y - 15), cv2.FONT_HERSHEY_SIMPLEX,
                        0.55, color, 2, cv2.LINE_AA)
        success, png = cv2.imencode(".png", image)
        if not success:
            raise OSError("Could not encode preview")
        with args.image.open("xb") as stream:
            stream.write(png.tobytes())


if __name__ == "__main__":
    main()
