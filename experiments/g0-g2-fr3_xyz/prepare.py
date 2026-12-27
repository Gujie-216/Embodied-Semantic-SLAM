"""Prepare timestamp pairs and causal G1/G2 feature-exclusion masks for TUM fr3."""

import argparse
from bisect import bisect_left, bisect_right
import csv
from pathlib import Path
import time

import cv2
import numpy as np


def read_index(path):
    rows = [line.split() for line in path.read_text().splitlines()
            if line.strip() and not line.lstrip().startswith("#")]
    return sorted(rows, key=lambda row: float(row[0]))


def associate(dataset, output):
    rgb = read_index(dataset / "rgb.txt")
    depth = read_index(dataset / "depth.txt")
    stamps = [float(row[0]) for row in depth]
    candidates = []
    for rgb_id, (stamp, _) in enumerate(rgb):
        seconds = float(stamp)
        for depth_id in range(bisect_left(stamps, seconds - 0.02),
                              bisect_right(stamps, seconds + 0.02)):
            candidates.append((abs(seconds - stamps[depth_id]), rgb_id, depth_id))
    used_rgb, used_depth = set(), set()
    pairs = []
    for delta, rgb_id, depth_id in sorted(candidates):
        if delta <= 0.02 and rgb_id not in used_rgb and depth_id not in used_depth:
            used_rgb.add(rgb_id)
            used_depth.add(depth_id)
            pairs.append((rgb_id, depth_id))
    lines = []
    for rgb_id, depth_id in sorted(pairs):
        row = rgb[rgb_id] + depth[depth_id]
        if not all((dataset / row[index]).is_file() for index in (1, 3)):
            raise FileNotFoundError(row)
        lines.append(" ".join(row))
    if not lines:
        raise ValueError(f"No RGB-D pairs in {dataset}")
    (output / "associations.txt").write_text("\n".join(lines) + "\n")


class HumanMask:
    def __init__(self, weights):
        self.model = cv2.dnn.readNetFromONNX(str(weights))

    def __call__(self, rgb, depth):
        blob = cv2.dnn.blobFromImage(rgb, 1 / 127.5, (192, 192), (127.5,) * 3, swapRB=True)
        self.model.setInput(blob)
        scores = self.model.forward()[0].transpose(1, 2, 0)
        scores = cv2.resize(scores, (rgb.shape[1], rgb.shape[0]), interpolation=cv2.INTER_LINEAR)
        return (scores.argmax(axis=2).astype(np.uint8) * 255, "", "")


class GeometryMask:
    def __init__(self, calibration):
        config = cv2.FileStorage(str(calibration), cv2.FILE_STORAGE_READ)
        fx, fy, cx, cy = [config.getNode(f"Camera1.{key}").real()
                          for key in ("fx", "fy", "cx", "cy")]
        self.scale = config.getNode("RGBD.DepthMapFactor").real()
        config.release()
        self.camera = np.array([[fx, 0, cx], [0, fy, cy], [0, 0, 1]], dtype=np.float64)
        self.previous = None

    def unproject(self, pixels, depth):
        samples = np.rint(pixels).astype(int)
        z = (depth[samples[:, 1], samples[:, 0]] / self.scale).astype(np.float32)
        points = np.empty((len(pixels), 3), dtype=np.float32)
        points[:, :2] = (pixels - self.camera[:2, 2]) / self.camera.diagonal()[:2] * z[:, None]
        points[:, 2] = z
        return points

    def __call__(self, rgb, depth):
        gray = cv2.cvtColor(rgb, cv2.COLOR_BGR2GRAY)
        previous = self.previous
        self.previous = gray, depth
        mask = np.zeros(gray.shape, dtype=np.uint8)
        if previous is None:
            return mask, 0, "first_frame"
        previous_gray, previous_depth = previous
        seeds = cv2.goodFeaturesToTrack(previous_gray, 800, 0.01, 7)
        if seeds is None:
            return mask, 0, "no_corners"
        tracked, status, _ = cv2.calcOpticalFlowPyrLK(previous_gray, gray, seeds, None)
        if tracked is None:
            return mask, 0, "no_flow"
        back, reverse_status, _ = cv2.calcOpticalFlowPyrLK(gray, previous_gray, tracked, None)
        if back is None:
            return mask, 0, "no_reverse_flow"
        observed = tracked.reshape(-1, 2)
        width, height = gray.shape[1], gray.shape[0]
        valid = (
            (status.ravel() == 1)
            & (reverse_status.ravel() == 1)
            & (np.linalg.norm(back - seeds, axis=2).ravel() <= 1.0)
            & (observed[:, 0] >= 0) & (observed[:, 0] < width - 1)
            & (observed[:, 1] >= 0) & (observed[:, 1] < height - 1)
        )
        points = self.unproject(seeds.reshape(-1, 2)[valid], previous_depth)
        observed = np.ascontiguousarray(observed[valid])
        valid_depth = (points[:, 2] > 0.3) & (points[:, 2] < 6.0)
        points, observed = points[valid_depth], observed[valid_depth]
        if len(points) < 30:
            return mask, 0, "insufficient_depth"
        success, rot, trans, inliers = cv2.solvePnPRansac(
            points, observed, self.camera, None, iterationsCount=100, reprojectionError=2.5
        )
        if not success or len(inliers) < max(30, 0.35 * len(points)):
            return mask, 0 if inliers is None else len(inliers), "insufficient_inliers"
        cells = np.floor(observed[inliers.ravel()] / [width / 4, height / 4]).astype(int)
        if len(np.unique(cells, axis=0)) < 6:
            return mask, len(inliers), "insufficient_spread"
        projection, _ = cv2.projectPoints(points, rot, trans, self.camera, None)
        reprojection_error = np.linalg.norm(projection[:, 0] - observed, axis=1)
        predicted = points @ cv2.Rodrigues(rot)[0].T + trans.reshape(1, 3)
        measured = self.unproject(observed, depth)
        displacement = np.linalg.norm(predicted - measured, axis=1)
        moving = ((measured[:, 2] > 0.3) & (measured[:, 2] < 6.0) & (predicted[:, 2] > 0.3)
                  & (reprojection_error > 4.0) & (displacement > 0.035))
        for x, y in np.rint(observed[moving]).astype(int):
            cv2.circle(mask, (int(x), int(y)), 12, 255, -1)
        return mask, len(inliers), ""


def masks(dataset, output, method, weights, calibration):
    generator = HumanMask(weights) if method == "g1" else GeometryMask(calibration)
    folder = output / method
    folder.mkdir(exist_ok=True)
    pairs = read_index(output / "associations.txt")
    with (output / f"{method}_masks.csv").open("w", newline="") as stream:
        log = csv.writer(stream)
        log.writerow(["timestamp", "blocked_fraction", "seconds", "pose_inliers", "fallback"])
        for stamp, rgb_path, _, depth_path in pairs:
            rgb = cv2.imread(str(dataset / rgb_path))
            depth = cv2.imread(str(dataset / depth_path), cv2.IMREAD_UNCHANGED) if method == "g2" else None
            if rgb is None or (method == "g2" and (depth is None or depth.shape != rgb.shape[:2])):
                raise ValueError(f"Invalid input at {stamp}")
            start = time.perf_counter()
            mask, inliers, fallback = generator(rgb, depth)
            elapsed = time.perf_counter() - start
            if not cv2.imwrite(str(folder / Path(rgb_path).name), mask):
                raise OSError(f"Could not write mask for {stamp}")
            log.writerow([stamp, np.count_nonzero(mask) / mask.size, elapsed, inliers, fallback])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dataset", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("mode", choices=["associate", "g1", "g2"])
    parser.add_argument("--model", type=Path, default=Path.home() / "slam-data/models/pphumanseg_2023mar.onnx")
    parser.add_argument("--calibration", type=Path, default=Path(__file__).with_name("TUM3.yaml"))
    args = parser.parse_args()
    cv2.setNumThreads(2)
    cv2.setRNGSeed(2026)
    if args.mode == "associate":
        args.output.mkdir(parents=True, exist_ok=True)
        associate(args.dataset, args.output)
    else:
        masks(args.dataset, args.output, args.mode, args.model, args.calibration)
