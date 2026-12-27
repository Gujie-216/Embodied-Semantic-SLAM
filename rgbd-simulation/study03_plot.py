"""Plot withdrawal and confirmation delays from the Study03 sweep."""
from decimal import Decimal
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties

out = Path(__file__).resolve().parent / "output/study03"
font = FontProperties(fname="/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
rows = [row for row in json.loads((out / "threshold_ablation.json").read_text())
        if row["sequence"] == "relocation07"]
fig, ax = plt.subplots(figsize=(8, 3.8), layout="constrained")
for i, row in enumerate(rows):
    times = {frame["frame"]: Decimal(frame["timestamp_s"]) for frame in row["trace"]}
    first = next(frame for frame in row["trace"] if frame["evidence"] == "clear")
    start = times[first["frame"]]
    old = float(times[row["retired_frame"]] - start)
    new = float(times[row["new_confirmed_frame"]] - start)
    assert old == row["seconds_from_first_clear"]
    print(row["threshold"], old, new)
    for offset, delay, color, label in [
        (.17, old, "#3275a1", "撤回旧位置"), (-.17, new, "#e58033", "确认新位置")]:
        ax.barh(i+offset, delay, height=.28, color=color, label=label if not i else None)
        ax.text(delay+.15, i+offset, f"{delay:.3f}", va="center", fontsize=9)
ax.set_yticks(range(len(rows)), [f"K = {r['threshold']}" for r in rows])
ax.set_xlim(0,17)
ax.set_xticks(range(0,17,2))
ax.set_axisbelow(True)
ax.grid(axis="x", color="#e0e8ed")
ax.spines[["top","right","left"]].set_visible(False)
ax.tick_params(length=0, pad=6)
ax.set_xlabel("从首次观测到旧位置空出起算的仿真时间（秒）", fontproperties=font)
ax.legend(loc="lower right", prop=font, frameon=False)
fig.savefig(out / "threshold_delays.png", dpi=150)
