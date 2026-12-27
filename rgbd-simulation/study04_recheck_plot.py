"""Summarize ten-frame relocation and burst trials, then plot the burst results."""

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from study04_recheck_ablation import ROOT, experiment, load_sequence

OUT = ROOT / "output/study04"
GROUPS = {True: ("完整组", "#007570"), False: ("消融组", "#B34E1F")}


def collect():
    frames = load_sequence(ROOT / "runs/study04/capture05/distractor", 9)
    results = {}
    for burst in (None, 1, 2, 3):
        # Extend the real move with B+C, the stationary trials with A+C.
        sequence = frames if burst else frames + [frames[-1]]
        for group in GROUPS:
            results[burst, group] = experiment(sequence, burst, group,
                                               extra_frames=int(bool(burst)), verbose=False)
    return results


def report(results):
    lines = ["# Study04 连续复核消融实验", "",
             "每组回放 10 帧。搬移组第 10 帧复用第 9 帧，干扰结束后交替回放第 3、4 帧。"
             "位置误差不超过 10 cm 计为正确。未回答计入 QSR 分母。",
             "", "| 条件 | 组别 | 误更新次数 | 错答帧 | 未答帧 | QSR | 搬移延迟（帧） | 恢复延迟（帧） |",
             "|---|---|---:|---:|---:|---:|---:|---:|"]
    for (burst, group), row in results.items():
        case = f"错误 {burst} 帧" if burst else "真实搬移"
        delay = "—" if burst else row["delay"]
        recovery = row["recovery"]
        if recovery is None:
            recovery = "未恢复" if burst and row["wrong_updates"] else "—"
        lines.append(f"| {case} | {GROUPS[group][0]} | {row['wrong_updates']} | "
                     f"{row['wrong_answers']} | {row['unanswered']} | {row['qsr']:.0%} | "
                     f"{delay} | {recovery} |")
    lines += ["", "— 表示不适用。恢复延迟从正常输入恢复起，计至首次正确回答。"
              "0 表示当帧恢复。每个条件仅一次固定相机回放。"]
    return "\n".join(lines) + "\n"


def plot(results):
    plt.rcParams.update({"font.family": "Noto Sans CJK JP", "font.size": 11})
    fig, (left, right) = plt.subplots(1, 2, figsize=(10, 4.6))
    fig.subplots_adjust(left=.07, right=.97, bottom=.25, top=.74, wspace=.25)
    x = np.arange(1, 4)
    for group, (name, color) in GROUPS.items():
        rows = [results[n, group] for n in x]
        offset = -.17 if group else .17
        legend = f"{name}（{rows[0]['views']} 帧确认）"
        bars = left.bar(x + offset, [r["wrong_updates"] for r in rows],
                        width=.3, color=color, label=legend)
        left.bar_label(bars, padding=4, color=color)
        for n, row in zip(x, rows):
            value = row["recovery"]
            if value is None:
                label = "未误更新" if not row["wrong_updates"] else "未恢复"
                right.text(n + offset, 0.58, label, ha="center", color=color, fontsize=10)
            else:
                right.scatter(n + offset, value, s=85, color=color, marker="o" if group else "s")
                right.annotate(str(value), (n + offset, value), xytext=(0, 9),
                               textcoords="offset points", ha="center", color=color)
    left.set(ylim=(0, 1.28), yticks=[0, 1])
    right.set(ylim=(-.23, 2.5), yticks=[0, 1, 2])
    for ax, title in [(left, "误更新次数（次）"), (right, "误更新后的恢复延迟（帧）")]:
        ax.set_title(title, loc="left", pad=12)
        ax.set(xlim=(.45, 3.55), xticks=x, xlabel="连续错误输入帧数")
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#DFE6EB")
        ax.tick_params(length=0, pad=6)
    fig.legend(loc="upper center", ncol=2, frameon=False)
    fig.text(.5, .045, "每组回放 10 帧    ·    未误更新时无需恢复    ·    0 帧表示正常输入恢复当帧即答对",
             ha="center", fontsize=10)
    fig.savefig(OUT / "recheck_ablation.png", dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True, parents=True)
    results = collect()
    table = report(results)
    (OUT / "recheck_ablation.md").write_text(table, encoding="utf-8")
    print(table)
    plot(results)
    print(OUT / "recheck_ablation.png")
