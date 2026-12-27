"""Three confirmation policies on matched two-box RGB-D replays."""
import argparse
import json
from math import dist, exp
from statistics import mean

import numpy as np

from study03_measure import BOX_LENGTH_M, ROOT, camera_pose
from study03_recheck import DEPTH_MARGIN_M, OBJECT_ID
from study04 import POSITION_TOLERANCE_M, load_sequence
from study04_boxes import TwoBoxMemory, detect_boxes, nearby


def confidence(n, age, support):
    return 0.4 * min(n / 5, 1) + 0.3 * exp(-0.1 * age) + 0.3 * support


class ConfidenceMemory(TwoBoxMemory):
    def __init__(self):
        super().__init__()
        self.active = {}
        self.history = {}

    def confirmation_views(self, key, candidate, depth, info, pose):
        if key not in self.history or not nearby(self.previous_positions[key], candidate.point):
            return self.required_views
        n, last = self.history[key]
        age = self.time - last
        x, y = candidate.pixel
        patch = depth[y-10:y+11, x-10:x+11] / info["depth_units_per_m"]
        front = candidate.point[0] - pose[0] - BOX_LENGTH_M / 2
        support = float(np.mean((patch > 0) & (np.abs(patch - front) <= DEPTH_MARGIN_M)))
        score = confidence(n, age, support)
        self.factors = dict(n=n, age=age, support=support, score=score)
        return 2 if score >= 0.8 else 3

    def update(self, boxes, depth, info, pose):
        self.time = info["replay_time"]
        self.factors = None
        rows = super().update(boxes, depth, info, pose)
        for key, state, box in rows:
            if state == "relocated":
                self.history[key] = self.active[key]
            if state in ("new", "relocated"):
                self.active[key] = (1, self.time)
            elif state == "matched":
                self.active[key] = (self.active[key][0] + 1, self.time)
        return rows


def run(frames, case, memory, step):
    pose = camera_pose()
    trace = []
    burst = int(case[-1]) if case.startswith("burst") else 0
    normal = 5 + burst if burst else (10 if case == "reverse" else None)
    stamps = [float(f.timestamp) for f in frames]
    total = 11 if case == "reverse" else 10
    for i in range(1, total + 1):
        source = min(i, 9)
        truth = frames[source-1].truth
        if burst:
            truth = frames[0].truth
            if i >= normal:
                source = 3 + (i - normal) % 2
        if case == "reverse" and i >= 8:
            source = i - 5 if i <= 9 else i - 2
        folder = frames[source-1].source
        readings = np.loadtxt(folder / "camera_pose.txt")
        if readings.shape != (2, 6) or not np.allclose(readings, pose, atol=1e-5, rtol=0):
            raise ValueError("Moving camera")
        boxes, depth, meta = detect_boxes(folder, pose)
        # Keep a monotonic replay clock even when an old image is repeated.
        time = stamps[min(i, 9)-1] - stamps[0] + max(0, i-9) * (stamps[-1]-stamps[-2])
        if step is not None:
            time = (i-1) * step
        info = {k: meta[k] for k in ("height", "width", "camera_matrix_row_major",
                                    "depth_units_per_m", "distortion_coefficients")}
        info["replay_time"] = time
        rows = memory.update(boxes, depth, info, pose)
        state, point, error = "unknown", None, None
        for key, status, box in rows:
            if key in (OBJECT_ID, OBJECT_ID + "?"):
                state = status
                if key == OBJECT_ID:
                    point = box.point.tolist()
                    error = dist(point, truth)
        result = "unanswered" if error is None else ("correct" if error <= POSITION_TOLERANCE_M else "wrong")
        trace.append(dict(frame=i, source=source, time=time, state=state, point=point,
                          truth=truth, error=error, result=result, factors=getattr(memory, "factors", None)))
    wrong = sum(r["result"] == "wrong" for r in trace)
    updates = sum(r["state"] == "relocated" and r["result"] == "wrong" for r in trace)
    correct = [r["frame"] for r in trace if r["result"] == "correct"]
    recovery = None
    if normal and updates:
        recovery = next((i-normal for i in correct if i >= normal), "unrecovered")
    delay = None if burst else next((i-5 for i in correct if i >= 5), "unconfirmed")
    metrics = dict(updates=updates, wrong=wrong, unanswered=total-wrong-len(correct),
                   qsr=len(correct)/total, delay=delay, recovery=recovery)
    return dict(metrics=metrics, trace=trace)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--step", type=float, help="synthetic seconds per frame")
    args = parser.parse_args()
    if args.step is not None and not 0 < args.step < float("inf"):
        parser.error("step must be positive and finite")
    frames = load_sequence(ROOT / "runs/study04/capture05/distractor", 9)
    results = {}
    print("case      policy     updates wrong missing   QSR     delay recovery  paired_OLE_m")
    for case in ("move", "burst1", "burst2", "burst3", "reverse"):
        policies = {"fixed": TwoBoxMemory(), "asym": TwoBoxMemory(asymmetric=True),
                    "confidence": ConfidenceMemory()}
        runs = {name: run(frames, case, memory, args.step) for name, memory in policies.items()}
        results[case] = runs
        common = [i for i, rows in enumerate(zip(*(r["trace"] for r in runs.values()), strict=True))
                  if all(row["error"] is not None for row in rows)]
        for name, record in runs.items():
            m = record["metrics"]
            m["paired_ole"] = mean(record["trace"][i]["error"] for i in common) if common else None
            print(f"{case:9} {name:11} {m['updates']:4} {m['wrong']:6} {m['unanswered']:6} "
                  f"{m['qsr']:9.2%} {str(m['delay']):>6} {str(m['recovery']):>8}  {m['paired_ole']:.6f}")
    out = ROOT / "output/study04"
    out.mkdir(exist_ok=True, parents=True)
    name = "confidence.json" if args.step is None else f"confidence_step_{args.step:g}.json"
    (out / name).write_text(json.dumps(dict(step=args.step, results=results), indent=2, allow_nan=False))
    print(out / name)


if __name__ == "__main__":
    main()
