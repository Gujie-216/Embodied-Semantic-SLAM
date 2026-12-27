"""Study03 object memory for one known red box and a stationary camera."""

import argparse
from decimal import Decimal
import fcntl
import json
import math
from pathlib import Path
import re
import tempfile

from study03_measure import ROOT, camera_pose, measure, world_center

OBJECT_ID = "red_box_01"
DEFAULT_MAP = ROOT / "output/study03/memory.json"


def observe(path, source):
    center, info = measure(ROOT / "runs/study03" / source)
    point = world_center(center, camera_pose())
    observation = {
        "source": source,
        "timestamp_s": info["timestamp"],
        "center_world_m": point.tolist(),
    }
    path.parent.mkdir(parents=True, exist_ok=True)
    # Serialize read-modify-write even when two terminals submit frames together.
    with path.with_suffix(path.suffix + ".lock").open("a") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        data = json.loads(path.read_text()) if path.exists() else {
            "frame": "world", "objects": {OBJECT_ID: {"history": []}}
        }
        box = data["objects"][OBJECT_ID]
        previous = box.get("current")
        if previous:
            if previous == observation:
                print("Already recorded.")
                return
            if Decimal(observation["timestamp_s"]) <= Decimal(previous["timestamp_s"]):
                raise ValueError("Older or conflicting observation. Current memory preserved.")
            box["history"].append(previous)
            distance = math.dist(previous["center_world_m"], point)
            print(f"Displacement: {distance:.5f} m")
        box["current"] = observation
        with tempfile.NamedTemporaryFile(mode="w", dir=path.parent, delete=False) as temp:
            json.dump(data, temp, indent=2, allow_nan=False)
            temp.write("\n")
        Path(temp.name).replace(path)


def answer(question, objects):
    text = "".join(question.split()).rstrip("？?。")
    match = re.fullmatch(r"(?:请问[，,]?)?(.+?)(现在|以前|之前)?在哪(?:里|儿)?", text)
    if not match:
        print("请用位置问句，例如“红色箱子在哪里？”")
        return
    target = match.group(1)
    if target not in ("红色箱子", "红箱子", "红色的箱子", "红色箱", OBJECT_ID):
        print(f"当前只支持查询红色箱子，无法定位“{target}”。")
        return
    box = objects.get(OBJECT_ID, {})
    previous = match.group(2) in ("以前", "之前")
    if not previous and box.get("history") and not box.get("current"):
        print("旧位置已失效，新位置尚未确认。")
        return
    if previous and not box.get("history"):
        print("地图里还没有红色箱子的历史位置。")
        return
    if not previous and box.get("current", {}).get("status") == "pending":
        print("红色箱子的旧位置待复核，暂时无法确认当前位置。")
        return
    item = box["history"][-1] if previous else box.get("current")
    if not item:
        print("地图里还没有红色箱子的观测记录。")
        return
    x, y, z = item["center_world_m"]
    when = "上一次" if previous else "最近一次"
    if item["source"].isdigit():
        print(f"{when}观测红色箱子的记录来自第 {item['source']} 帧。")
    else:
        print(f"{when}观测到红色箱子在 {item['source']} 点。")
    print(f"箱子中心的世界坐标为 ({x:.5f}, {y:.5f}, {z:.5f}) 米。")
    print(f"观测时刻为仿真时间 {float(item['timestamp_s']):.3f} 秒。")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["A", "B", "query", "history"])
    parser.add_argument("question", nargs="?", help="中文位置问句，例如：红色箱子在哪里？")
    parser.add_argument("--map", type=Path, default=DEFAULT_MAP)
    args = parser.parse_args()
    if args.question is not None and args.action != "query":
        parser.error("Use query with a question")
    if args.action in ("A", "B"):
        observe(args.map, args.action)
    if not args.map.exists():
        raise ValueError("No map yet. Start with study03_memory.py A")
    objects = json.loads(args.map.read_text())["objects"]
    if args.question is not None:
        answer(args.question, objects)
        return
    box = objects[OBJECT_ID]
    print(f"Map: {args.map.resolve()}")
    if args.action == "history":
        for item in box["history"]:
            show("history", item)
    if box.get("current"):
        show(box["current"].get("status", "current"), box["current"])
    else:
        print("No confirmed current position.")


def show(status, item):
    coords = ", ".join(f"{value:.5f}" for value in item["center_world_m"])
    print(f"{OBJECT_ID} {status} {item['source']}  ({coords}) m  t={item['timestamp_s']} s")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as error:
        raise SystemExit(f"Study03: {error}") from error
