"""Capture one synchronized observation from the running Study03 camera."""

import json
import math
from pathlib import Path
import tempfile
import time

import cv2
from cv_bridge import CvBridge
from message_filters import Subscriber, TimeSynchronizer
import numpy as np
import rclpy
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import CameraInfo, Image

from record_rgbd import CAMERA_TOPIC, DEPTH_FACTOR, OPTICAL_FRAME, stamp_ns, timestamp, write_png


def observe():
    rclpy.init()
    node = rclpy.create_node("study03_snapshot")
    try:
        streams = [
            Subscriber(node, kind, f"{CAMERA_TOPIC}/{topic}", qos_profile=qos_profile_sensor_data)
            for kind, topic in ((Image, "image_raw"), (Image, "depth/image_raw"),
                                (CameraInfo, "camera_info"))
        ]
        sync = TimeSynchronizer(streams, 20)
        frames = []
        sync.registerCallback(lambda *messages: frames.append(messages))
        deadline = time.monotonic() + 12
        # Skip startup frames so the renderer can catch up after a move.
        while len(frames) < 4:
            if time.monotonic() > deadline:
                raise RuntimeError("No synchronized RGB-D stream. Check that Gazebo is running and unpaused.")
            rclpy.spin_once(node, timeout_sec=0.2)
        return frames[-1]
    finally:
        node.destroy_node()
        rclpy.shutdown()


def capture(output, label, xyz, read_position):
    if output.exists():
        raise RuntimeError(f"Choose a new output folder: {output}")
    rgb_msg, depth_msg, info = observe()
    if math.dist(xyz, read_position()) >= 0.001:
        raise RuntimeError("Box moved during capture. Retry after it stops.")
    if any(msg.header.frame_id != OPTICAL_FRAME for msg in (rgb_msg, depth_msg, info)):
        raise RuntimeError("Unexpected optical frame")
    bridge = CvBridge()
    rgb = bridge.imgmsg_to_cv2(rgb_msg, "bgr8")
    depth = bridge.imgmsg_to_cv2(depth_msg, "32FC1")
    if rgb.shape != (info.height, info.width, 3) or depth.shape != rgb.shape[:2]:
        raise RuntimeError("Camera dimensions differ")
    valid = np.isfinite(depth) & (depth > 0) & (depth <= 65535 / DEPTH_FACTOR)
    if not valid.any():
        raise RuntimeError("No valid depth")
    encoded = np.zeros(depth.shape, np.uint16)
    encoded[valid] = np.rint(depth[valid] * DEPTH_FACTOR).astype(np.uint16)
    colors = cv2.applyColorMap(
        np.rint(np.clip(encoded / (8 * DEPTH_FACTOR), 0, 1) * 255).astype(np.uint8),
        cv2.COLORMAP_VIRIDIS,
    )
    colors[encoded == 0] = 0
    stamp = timestamp(stamp_ns(rgb_msg.header))
    metadata = dict(timestamp=stamp, optical_frame=OPTICAL_FRAME, width=info.width,
                    height=info.height, camera_matrix_row_major=list(info.k),
                    distortion_model=info.distortion_model, distortion_coefficients=list(info.d),
                    depth_units_per_m=DEPTH_FACTOR, box_label=label, box_center_world_m=xyz)
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as staging:
        folder = Path(staging) / "snapshot"
        folder.mkdir()
        write_png(folder / "rgb.png", rgb)
        write_png(folder / "depth.png", encoded)
        write_png(folder / "preview.png", np.hstack((rgb, colors)))
        (folder / "metadata.json").write_text(json.dumps(metadata, indent=2) + "\n")
        folder.rename(output)
    print(f"Saved {label}  {stamp}  {info.width}x{info.height}  {output.resolve()}")
