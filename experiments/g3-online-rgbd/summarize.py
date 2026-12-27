"""Compare the two runs from the timestamp-paced synchronous RGB-D pilot."""

import csv
import json
from pathlib import Path
import sys

import numpy as np


def summarize(directory, mode):
    summary = json.loads((directory / "summary.json").read_text())
    with (directory / "frames.csv").open() as stream:
        frames = list(csv.DictReader(stream))
    inferred = [row for row in frames if row["inference_seconds"]]
    expected = len(frames) if mode == "sync" else 0
    if len(frames) != summary["input_pairs"] or len(inferred) != expected:
        raise ValueError(f"Unexpected frame or inference count in {mode}")
    if any(row["timestamp"] != row["mask_source_timestamp"] for row in inferred):
        raise ValueError(f"Mask and frame timestamps differ in {mode}")

    timings = {}
    for field in (
        "load_seconds",
        "inference_seconds",
        "tracking_seconds",
        "decoded_to_track_return_seconds",
        "scheduled_to_track_return_seconds",
    ):
        samples = np.array([float(row[field]) for row in frames if row[field]]) * 1000
        if samples.size:
            p50, p95 = np.percentile(samples, [50, 95])
            timings[field.removesuffix("_seconds")] = {"p50_ms": p50, "p95_ms": p95}

    fractions = [float(row["mask_fraction"]) for row in inferred]
    return {
        "mode": mode,
        "tracking": summary,
        "completed_inferences": len(inferred),
        "mean_mask_fraction": float(np.mean(fractions)) if fractions else None,
        "timing": timings,
    }


if __name__ == "__main__":
    output = Path(sys.argv[1])
    results = [summarize(output / mode, mode) for mode in ("g0", "sync")]
    (output / "comparison.json").write_text(json.dumps(results, indent=2) + "\n")
    for result in results:
        timing = result["timing"]["decoded_to_track_return"]
        track = result["tracking"]
        ate = track.get("ate_rmse_m")
        ate_text = f"{ate * 1000:.2f} mm" if ate is not None else "n/a"
        print(
            f'{result["mode"]}: {track["valid_tracking_frames"]}/{track["input_pairs"]} tracked, '
            f'APE {ate_text}, {result["completed_inferences"]} inferences, '
            f'decoded to TrackRGBD return P95 {timing["p95_ms"]:.2f} ms'
        )
