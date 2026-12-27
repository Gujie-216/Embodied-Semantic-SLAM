"""Compare two-box memory with target-only nearest-neighbour association."""

from math import dist
from statistics import mean
from tempfile import TemporaryDirectory
from pathlib import Path

from study03_measure import ROOT
from study04 import POSITION_TOLERANCE_M, load_sequence, stage_frames
from study04_compare import correct_count, track_target


def errors_for(folders, frames, use_cooccurrence):
    positions = track_target(folders, use_cooccurrence=use_cooccurrence)
    return [None if point is None else dist(point, frame.truth)
            for point, frame in zip(positions, frames, strict=True)]


def describe(error):
    if error is None:
        return "未回答"
    result = "正确" if error <= POSITION_TOLERANCE_M else "错误"
    return f"{result} {error:.6f}"


def main():
    frames = load_sequence(ROOT / "runs/study04/capture05/distractor", 9)
    with TemporaryDirectory() as tmp:
        folders = stage_frames(Path(tmp), frames)
        full = errors_for(folders, frames, True)
        ablated = errors_for(folders, frames, False)

    common = [i for i, (a, b) in enumerate(zip(full, ablated, strict=True))
              if a is not None and b is not None]
    lines = [
        "# Study04 同色双箱关联消融实验", "",
        f"capture05/distractor，共 {len(frames)} 帧，每帧查询 red_box_01 一次。"
        f"误差不超过 {POSITION_TOLERANCE_M:.2f} m 计为正确，未回答计入 QSR 分母。",
        "完整组保留第二个对象 ID 并排除已匹配候选。消融组仅保留目标历史，搬移时选三维最近邻。",
        "",
        "| 组别 | 正确 | 错误 | 未回答 | QSR ↑ | 共同回答帧平均 OLE（m）↓ |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for name, errors in [("完整组", full), ("消融组", ablated)]:
        correct = correct_count(errors)
        missing = errors.count(None)
        wrong = len(errors) - correct - missing
        ole = f"{mean(errors[i] for i in common):.6f}" if common else "—"
        lines.append(f"| {name} | {correct} | {wrong} | {missing} | "
                     f"{correct / len(errors):.2%} | {ole} |")

    indices = "、".join(str(i + 1) for i in common) or "无"
    lines.extend(["", f"平均 OLE 使用的共同回答帧为 {indices}。", "",
                  "| 帧号 | 完整组（m） | 消融组（m） |", "|---:|---|---|"])
    for i, (a, b) in enumerate(zip(full, ablated, strict=True), 1):
        lines.append(f"| {i:02d} | {describe(a)} | {describe(b)} |")
    output = ROOT / "output/study04/ablation.md"
    output.parent.mkdir(parents=True, exist_ok=True)
    report = "\n".join(lines) + "\n"
    output.write_text(report, encoding="utf-8")
    print(report, output, sep="\n")


if __name__ == "__main__":
    main()
