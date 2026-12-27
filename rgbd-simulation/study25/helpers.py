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
