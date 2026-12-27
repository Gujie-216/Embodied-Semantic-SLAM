"""Draw QSR and per-frame position errors for the Study04 two-box replay."""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import numpy as np

from study03_measure import ROOT
from study04 import POSITION_TOLERANCE_M
from study04_compare import compare, correct_count

OUTPUT = ROOT / "output/study04"
COLORS = ("#B64E22", "#006F78")
LABELS = ("原算法  Baseline", "双箱关联  TwoBox")


def chart(title):
    fig, ax = plt.subplots(figsize=(8, 4.4), layout="constrained")
    ax.set_title(title, loc="left", fontsize=16, pad=16)
    ax.set_axisbelow(True)
    ax.grid(axis="y", color="#DBE3E8")
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.tick_params(length=0, pad=7)
    return fig, ax


def plot_qsr(before, after):
    fig, ax = chart("同色箱干扰下的查询成功率")
    totals = [len(before), len(after)]
    counts = [correct_count(before), correct_count(after)]
    rates = [100 * n / total for n, total in zip(counts, totals)]
    bars = ax.bar(LABELS, rates, width=0.48, color=COLORS)
    for bar, rate, n, total in zip(bars, rates, counts, totals):
        x = bar.get_x() + bar.get_width() / 2
        ax.text(x, rate + 2, f"{rate:.2f}%  ({n}/{total})", ha="center", fontsize=13)
    ax.set_ylim(0, 100)
    ax.yaxis.set_major_formatter(PercentFormatter(100))
    ax.margins(x=0.2)
    return fig


def plot_errors(before, after, reused):
    fig, ax = chart("同色箱干扰下的逐帧定位误差")
    frames = np.arange(1, len(before) + 1)
    # NaN breaks the line at unanswered frames. Use hollow circles for overlaps.
    old = np.array(before, dtype=float) * 1000
    new = np.array(after, dtype=float) * 1000
    ax.plot(frames, old, "o-", color=COLORS[0], label=LABELS[0],
            markerfacecolor="white", markersize=11, markeredgewidth=2, linewidth=2)
    ax.plot(frames, new, "s--", color=COLORS[1], label=LABELS[1], linewidth=2)
    threshold = POSITION_TOLERANCE_M * 1000
    ax.axhline(threshold, color="#647786", linestyle=":", label=f"正确阈值 {threshold:g} mm")
    ax.set_yscale("log")
    ax.set_ylim(3, 6000)
    ticks = [5, 10, 50, 100, 500, 1000, 2000]
    ax.set_yticks(ticks, labels=list(map(str, ticks)))
    ax.set_ylabel("三维误差（毫米，对数刻度）")
    ax.set_xticks(frames)
    ax.legend(loc="upper left", framealpha=1, edgecolor="none")
    note = "帧号    ·    断线表示未回答"
    if reused:
        note += "    ·    原算法在第 " + "、".join(map(str, reused)) + " 帧沿用上次回答"
    ax.set_xlabel(note, labelpad=10)
    return fig


def main():
    plt.rcParams.update({"font.family": "Noto Sans CJK JP", "font.size": 11})
    before, after, reused = compare()
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for name, fig in [("qsr.png", plot_qsr(before, after)),
                      ("frame_errors.png", plot_errors(before, after, reused))]:
        fig.savefig(OUTPUT / name, dpi=200)
        plt.close(fig)
        print(OUTPUT / name)


if __name__ == "__main__":
    main()
