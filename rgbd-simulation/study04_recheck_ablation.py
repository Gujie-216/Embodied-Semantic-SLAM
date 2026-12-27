"""Compare immediate and consecutive confirmation on the same two-box snapshots."""

import argparse
from math import dist

import numpy as np

from study03_measure import ROOT, camera_pose
from study03_memory import OBJECT_ID
from study04 import POSITION_TOLERANCE_M, load_sequence
from study04_boxes import TwoBoxMemory, detect_boxes


def experiment(frames, burst, recheck, extra_frames=0, *, verbose=True,
               asymmetric=False, false_return=False):
    memory = TwoBoxMemory(recheck=recheck, asymmetric=asymmetric)
    pose = camera_pose()
    delay = None
    normal_start = 5 + burst if burst else None
    if false_return:
        if burst or extra_frames:
            raise ValueError("False return requires the original relocation sequence")
        normal_start = 10
    recovered = None
    total = len(frames) + extra_frames
    wrong_updates = wrong_answers = correct = 0
    if verbose:
        print(f"\n新位置确认 {memory.required_views} 帧，历史位置确认 {memory.return_views} 帧")
        print("帧  来源  状态           Y(m)     查询")
    for index in range(1, total + 1):
        # In a burst trial A stays put. After the injected B packets, replay
        # the original A+C snapshots alternately, keeping the distractor visible.
        if false_return and index in (8, 9):
            # Replay A+C while the true target stays at B.
            source = frames[index - 6]
        elif burst and index >= normal_start:
            source = frames[2 + (index - normal_start) % 2]
        else:
            source = frames[index - 1]
        readings = np.loadtxt(source.source / "camera_pose.txt")
        if readings.shape != (2, 6) or not np.allclose(readings, pose, atol=1e-5, rtol=0):
            raise ValueError(f"Expected fixed camera in {source.source}")
        boxes, depth, info = detect_boxes(source.source, pose)
        rows = memory.update(boxes, depth, info, pose)
        truth = frames[0].truth if burst else frames[index - 1].truth
        status, y, result = "unconfirmed", "-", "未回答"
        for key, state, box in rows:
            if key not in (OBJECT_ID, OBJECT_ID + "?"):
                continue
            status, y = state, f"{box.point[1]:.3f}"
            if key == OBJECT_ID:
                if dist(box.point, truth) <= POSITION_TOLERANCE_M:
                    result = "正确"
                    correct += 1
                    if normal_start and index >= normal_start and wrong_updates and recovered is None:
                        recovered = index
                    if not burst and index >= 5 and delay is None:
                        delay = index - 5
                else:
                    result = "错误"
                    wrong_answers += 1
                    if state == "relocated":
                        wrong_updates += 1
            break
        if verbose:
            print(f"{index:02d}   {source.source.name}   {status:13} {y:>6}    {result}")
    metrics = dict(views=memory.required_views, wrong_updates=wrong_updates,
                   wrong_answers=wrong_answers, unanswered=total-correct-wrong_answers,
                   qsr=correct/total, delay=delay,
                   recovery=recovered-normal_start if recovered is not None else None)
    if not verbose:
        return metrics
    print(f"误更新 {wrong_updates} 次，错误回答 {wrong_answers} 帧，QSR {correct/total:.2%}")
    if not burst:
        print(f"确认延迟 {delay} 帧" if delay is not None else "未确认新位置")
    if normal_start is None:
        return metrics
    if not wrong_updates:
        print("未发生误更新，恢复延迟不适用")
    elif recovered is None:
        print(f"第 {normal_start} 帧恢复正常输入，到第 {total} 帧仍未恢复正确回答")
    else:
        print(f"正常输入始于第 {normal_start} 帧，首次恢复正确回答在第 {recovered} 帧，"
              f"恢复延迟 {recovered - normal_start} 帧")
    return metrics


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--false-frames", type=int, choices=(1, 2, 3),
                        help="Keep A as truth and inject this many B snapshots from frame 5")
    parser.add_argument("--extra-frames", type=int, default=0,
                        help="Append normal observations by alternating snapshots 03 and 04")
    parser.add_argument("--compare-recovery", action="store_true",
                        help="Compare fixed 3/3 with asymmetric 3/2 confirmation")
    parser.add_argument("--false-return", action="store_true",
                        help="After moving to B, inject two misleading A observations at frames 8 and 9")
    args = parser.parse_args()
    if args.extra_frames < 0 or (args.extra_frames and not args.false_frames):
        parser.error("Use a nonnegative --extra-frames with --false-frames")
    frames = load_sequence(ROOT / "runs/study04/capture05/distractor", 9)
    if args.false_return:
        if not args.compare_recovery or args.false_frames:
            parser.error("Use --false-return with --compare-recovery alone")
        print("目标搬至 B，第 8、9 帧误报 A，随后复用第 8、9 帧的 B 观测")
        frames.extend(frames[7:9])
    elif args.false_frames:
        print(f"静止真值 A，第 5 帧起注入 {args.false_frames} 帧错误 RGB-D")
    else:
        print("真实搬移，第 5 帧从 A 移到 B")
    if args.compare_recovery:
        for asymmetric in (False, True):
            experiment(frames, args.false_frames, True, args.extra_frames,
                       asymmetric=asymmetric, false_return=args.false_return)
        return
    for recheck in (True, False):
        experiment(frames, args.false_frames, recheck, args.extra_frames)


if __name__ == "__main__":
    main()
