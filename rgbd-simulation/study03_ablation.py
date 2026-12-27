"""Sweep old-position withdrawal thresholds on the Study03 RGB-D snapshots."""

from decimal import Decimal
import json
from pathlib import Path
import tempfile

from study03_recheck import ROOT, OBJECT_ID, REQUIRED_NEW_VIEWS, replay


def experiment(sequence, count, threshold):
    folders = [ROOT / "runs/study03" / sequence / f"{i:02d}" for i in range(1, count + 1)]
    trace = []
    result = replay(folders, False, threshold, trace=trace)
    first_clear = next((row for row in trace if row["evidence"] == "clear"), None)
    retired = next((row for row in trace if row["old_status"] == "invalid"), None)
    delay = None
    if retired:
        delay = float(Decimal(retired["timestamp_s"]) - Decimal(first_clear["timestamp_s"]))
    box = result["objects"][OBJECT_ID]
    new_frame = box.get("current", {}).get("source") if retired else None
    return dict(sequence=sequence, threshold=threshold, new_views_required=REQUIRED_NEW_VIEWS,
                retired_frame=retired["frame"] if retired else None,
                seconds_from_first_clear=delay, new_confirmed_frame=new_frame,
                last_old_status=trace[-1]["old_status"], trace=trace)


def main():
    results = []
    print("Sequence       K   Retired   Delay(s)   New frame   Old status")
    for sequence, count in (("relocation07", 7), ("recheck01", 5), ("occlusion01", 5)):
        for threshold in (1, 2, 3, 5):
            row = experiment(sequence, count, threshold)
            results.append(row)
            delay = row["seconds_from_first_clear"]
            elapsed = "-" if delay is None else f"{delay:.3f}"
            print(f"{sequence:14} {threshold}   {row['retired_frame'] or '-':9} "
                  f"{elapsed:10} {row['new_confirmed_frame'] or '-':11} {row['last_old_status']}")
    path = ROOT / "output/study03/threshold_ablation.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as temp:
        json.dump(results, temp, indent=2, allow_nan=False)
    Path(temp.name).replace(path)
    print(path)


if __name__ == "__main__":
    main()
