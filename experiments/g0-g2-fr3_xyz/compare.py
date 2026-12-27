"""Collect completed runs and plot ATE alongside tracking completeness."""

import csv
import json
from pathlib import Path
from statistics import median

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def collect(root):
    records = []
    for summary in sorted((root / "runs").glob("*/*/*/summary.json")):
        sequence, method, run_id = summary.relative_to(root / "runs").parts[:3]
        records.append({
            "sequence": sequence, "method": method.upper(), "run": run_id,
            **json.loads(summary.read_text())
        })
    if not records:
        raise ValueError("No completed runs")
    columns = list(dict.fromkeys(key for row in records for key in row))
    with (root / "metrics.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=columns)
        writer.writeheader()
        writer.writerows(records)
    return records


def plot(root, records):
    colors = {"G0": "#4b5563", "G1": "#2563eb", "G2": "#047857"}
    figure, axes = plt.subplots(1, 2, figsize=(9, 3.5), layout="constrained")
    for ax, sequence in zip(axes, ("sitting_xyz", "walking_xyz")):
        for position, (method, color) in enumerate(colors.items()):
            values = [row["ate_rmse_m"] * 1000 for row in records
                      if row["sequence"] == sequence and row["method"] == method
                      and "ate_rmse_m" in row and row["valid_pose_coverage"] >= 0.9]
            if values:
                ax.scatter([position] * len(values), values, color=color, s=26, alpha=0.7)
                ax.hlines(median(values), position - 0.25, position + 0.25, color=color, lw=2)
        ax.set_xticks(range(len(colors)), colors)
        ax.set_xlim(-0.5, 2.5)
        ax.set_title(sequence)
        ax.set_ylabel("Translation ATE RMSE (mm)")
        ax.set_yscale("log")
        ax.grid(axis="y", which="major", alpha=0.22)
    figure.savefig(root / "ate_comparison.png", dpi=180)
    plt.close(figure)


if __name__ == "__main__":
    directory = Path(__file__).parent
    plot(directory, collect(directory))
