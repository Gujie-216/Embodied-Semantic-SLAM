#!/usr/bin/env python3
"""Record a moving Gazebo RGB-D camera as a TUM-style sequence."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import socket
import subprocess
import time

import cv2
from cv_bridge import CvBridge
from geometry_msgs.msg import Twist
from message_filters import Subscriber, TimeSynchronizer
from nav_msgs.msg import Odometry
import numpy as np
import rclpy
from ament_index_python.packages import get_package_prefix
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from scipy.spatial.transform import Rotation, Slerp
from sensor_msgs.msg import CameraInfo, Image


DEPTH_FACTOR = 5000
CAMERA_TOPIC = "/rgbd_sim/camera"
LINEAR_SPEED = 0.35
YAW_SPEED = 0.035
OPTICAL_FRAME = "camera_optical_frame"


def stamp_ns(header):
    return header.stamp.sec * 1_000_000_000 + header.stamp.nanosec


def timestamp(ns):
    return f"{ns // 1_000_000_000}.{ns % 1_000_000_000:09d}"


def write_png(path, image):
    if not cv2.imwrite(str(path), image):
        raise RuntimeError(f"Could not write {path}")


class Recorder(Node):
    def __init__(self, output, frame_count, image_writer):
        super().__init__("record_rgbd_corridor")
        self.output = output
        self.frame_count = frame_count
        self.image_writer = image_writer
        self.pending_images = []
        self.bridge = CvBridge()
        self.frames = []
        self.poses = {}
        self.info = None
        self.ready_pair = False
        self.moving = False
        self.valid_fractions = []
        self.command = self.create_publisher(Twist, "/rgbd_sim/cmd_vel", 10)
        self.create_subscription(
            CameraInfo, f"{CAMERA_TOPIC}/camera_info", self.on_info, qos_profile_sensor_data
        )
        self.create_subscription(
            Odometry, "/rgbd_sim/camera_link_pose", self.on_pose, qos_profile_sensor_data
        )
        rgb = Subscriber(self, Image, f"{CAMERA_TOPIC}/image_raw", qos_profile=qos_profile_sensor_data)
        depth = Subscriber(
            self, Image, f"{CAMERA_TOPIC}/depth/image_raw", qos_profile=qos_profile_sensor_data
        )
        self.sync = TimeSynchronizer([rgb, depth], 20)
        self.sync.registerCallback(self.on_pair)

    def on_info(self, info):
        self.info = info

    def on_pose(self, message):
        if message.header.frame_id != "world":
            raise RuntimeError(f"Unexpected ground-truth frame: {message.header.frame_id}")
        position = message.pose.pose.position
        orientation = message.pose.pose.orientation
        self.poses[stamp_ns(message.header)] = (
            (position.x, position.y, position.z),
            (orientation.x, orientation.y, orientation.z, orientation.w),
        )

    def on_pair(self, rgb_message, depth_message):
        self.ready_pair = True
        if not self.moving or len(self.frames) == self.frame_count:
            return

        stamp = stamp_ns(rgb_message.header)
        if self.frames and stamp <= self.frames[-1]:
            return
        if rgb_message.header.frame_id != OPTICAL_FRAME or depth_message.header.frame_id != OPTICAL_FRAME:
            raise RuntimeError("RGB and depth must both use the camera optical frame")

        rgb = self.bridge.imgmsg_to_cv2(rgb_message, desired_encoding="bgr8")
        depth = self.bridge.imgmsg_to_cv2(depth_message, desired_encoding="32FC1")
        if rgb.shape != (self.info.height, self.info.width, 3) or depth.shape != rgb.shape[:2]:
            raise RuntimeError("RGB, depth and camera calibration dimensions differ")

        valid = np.isfinite(depth) & (depth > 0) & (depth <= 65535 / DEPTH_FACTOR)
        if not np.any(valid):
            raise RuntimeError("A depth frame contains no valid pixels")
        depth_png = np.zeros(depth.shape, dtype=np.uint16)
        depth_png[valid] = np.rint(depth[valid] * DEPTH_FACTOR).astype(np.uint16)
        name = f"{timestamp(stamp)}.png"
        self.pending_images.append(self.image_writer.submit(write_png, self.output / "rgb" / name, rgb))
        self.pending_images.append(self.image_writer.submit(write_png, self.output / "depth" / name, depth_png))
        self.valid_fractions.append(float(np.count_nonzero(depth_png) / depth_png.size))
        self.frames.append(stamp)

    def capture(self, server, timeout):
        deadline = time.monotonic() + timeout
        while time.monotonic() < deadline:
            if server.poll() is not None:
                raise RuntimeError(f"gzserver exited with status {server.returncode}")
            rclpy.spin_once(self, timeout_sec=0.1)
            if not self.moving and self.ready_pair and self.poses and self.info:
                if self.command.get_subscription_count():
                    command = Twist()
                    command.linear.x = LINEAR_SPEED
                    command.angular.z = YAW_SPEED
                    self.command.publish(command)
                    self.moving = True
            if len(self.frames) == self.frame_count and max(self.poses) >= self.frames[-1]:
                return
        raise RuntimeError(
            f"Capture timed out: {len(self.frames)} RGB-D pairs, {len(self.poses)} poses, "
            f"camera_info={self.info is not None}, motion_started={self.moving}"
        )

    def export(self, *, min_speed=0.65 * LINEAR_SPEED):
        for image in self.pending_images:
            image.result()
        stamps = np.array(sorted(self.poses), dtype=np.int64)
        frames = np.array(self.frames, dtype=np.int64)
        if stamps[0] > frames[0] or stamps[-1] < frames[-1]:
            raise RuntimeError("Ground truth does not cover the entire recording")

        right = np.searchsorted(stamps, frames)
        left = np.maximum(right - 1, 0)
        pose_gaps = np.where(stamps[right] == frames, 0, stamps[right] - stamps[left])
        if np.max(pose_gaps) > 50_000_000:
            raise RuntimeError("A ground-truth interpolation gap exceeds 50 ms")

        positions, quaternions = zip(*(self.poses[int(stamp)] for stamp in stamps))
        origin = stamps[0]
        pose_seconds = (stamps - origin) / 1e9
        image_seconds = (frames - origin) / 1e9
        xyz = np.column_stack([
            np.interp(image_seconds, pose_seconds, axis) for axis in np.array(positions).T
        ])
        # Optical axes (right, down, forward) expressed in camera_link (forward, left, up).
        link_from_optical = Rotation.from_matrix([[0, 0, 1], [-1, 0, 0], [0, -1, 0]])
        world_from_link = Slerp(pose_seconds, Rotation.from_quat(quaternions))(image_seconds)
        optical_quaternions = (world_from_link * link_from_optical).as_quat()
        displacement = float(np.linalg.norm(xyz[-1] - xyz[0]))
        if displacement < min_speed * (image_seconds[-1] - image_seconds[0]):
            raise RuntimeError("Ground truth does not show the expected camera motion")

        with (
            (self.output / "rgb.txt").open("w") as rgb_file,
            (self.output / "depth.txt").open("w") as depth_file,
            (self.output / "associations.txt").open("w") as pairs_file,
            (self.output / "groundtruth.txt").open("w") as poses_file,
        ):
            poses_file.write("# timestamp tx ty tz qx qy qz qw (world from camera optical frame)\n")
            for ns, position, orientation in zip(self.frames, xyz, optical_quaternions):
                stamp = timestamp(ns)
                rgb_path = f"rgb/{stamp}.png"
                depth_path = f"depth/{stamp}.png"
                rgb_file.write(f"{stamp} {rgb_path}\n")
                depth_file.write(f"{stamp} {depth_path}\n")
                pairs_file.write(f"{stamp} {rgb_path} {stamp} {depth_path}\n")
                pose = " ".join(f"{value:.9f}" for value in (*position, *orientation))
                poses_file.write(f"{stamp} {pose}\n")

        info = self.info
        summary = {
            "frames": self.frame_count,
            "duration_s": float(image_seconds[-1] - image_seconds[0]),
            "max_frame_interval_s": float(np.max(np.diff(frames)) / 1e9),
            "displacement_m": displacement,
            "max_pose_interpolation_gap_ms": float(np.max(pose_gaps) / 1e6),
            "min_valid_depth_fraction": min(self.valid_fractions),
            "width": info.width,
            "height": info.height,
            "camera_matrix_row_major": list(info.k),
            "distortion_model": info.distortion_model,
            "distortion_coefficients": list(info.d),
            "depth_units_per_m": DEPTH_FACTOR,
        }
        name = f"{timestamp(self.frames[len(self.frames) // 2])}.png"
        rgb = cv2.imread(str(self.output / "rgb" / name))
        depth = cv2.imread(str(self.output / "depth" / name), cv2.IMREAD_UNCHANGED)
        color_depth = cv2.applyColorMap(
            np.rint(np.clip(depth / (8 * DEPTH_FACTOR), 0, 1) * 255).astype(np.uint8),
            cv2.COLORMAP_VIRIDIS,
        )
        color_depth[depth == 0] = 0
        write_png(self.output / "preview.png", np.hstack((rgb, color_depth)))
        (self.output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
        print(json.dumps(summary, indent=2), flush=True)


def gazebo_environment(output):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]

    ros_lib = Path(get_package_prefix("gazebo_ros")) / "lib"
    plugin_path = os.pathsep.join(filter(None, (str(ros_lib), os.getenv("GAZEBO_PLUGIN_PATH"))))
    log_path = output / "gazebo"
    log_path.mkdir()
    return dict(
        os.environ,
        GAZEBO_MASTER_URI=f"http://127.0.0.1:{port}",
        GAZEBO_IP="127.0.0.1",
        GAZEBO_PLUGIN_PATH=plugin_path,
        GAZEBO_LOG_PATH=str(log_path),
        GAZEBO_MODEL_DATABASE_URI="",
        LIBGL_ALWAYS_SOFTWARE="1",
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path, help="new directory for the recorded sequence")
    parser.add_argument("--frames", type=int, default=60)
    parser.add_argument("--timeout", type=float, default=75, help="wall-clock timeout in seconds")
    parser.add_argument("--domain-id", type=int, default=73, help="isolated local ROS domain")
    args = parser.parse_args()
    if args.frames < 2 or args.timeout <= 0 or not 0 <= args.domain_id <= 101:
        parser.error("Requires at least two frames, a positive timeout, and domain ID 0–101")

    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    (output / "rgb").mkdir()
    (output / "depth").mkdir()
    os.environ["ROS_DOMAIN_ID"] = str(args.domain_id)
    os.environ["ROS_LOCALHOST_ONLY"] = "1"
    env = gazebo_environment(output)
    world = Path(__file__).with_name("corridor.world").resolve()
    cv2.setNumThreads(1)

    rclpy.init()
    try:
        image_writer = ThreadPoolExecutor(max_workers=1)
        recorder = Recorder(output, args.frames, image_writer)
        try:
            with (output / "gazebo.log").open("w") as log, subprocess.Popen(
                ["gzserver", "--verbose", "--lockstep", "-s", "libgazebo_ros_init.so", str(world)],
                env=env,
                stdout=log,
                stderr=subprocess.STDOUT,
                cwd=output,
            ) as server:
                try:
                    recorder.capture(server, args.timeout)
                    recorder.command.publish(Twist())
                finally:
                    if server.poll() is None:
                        try:
                            subprocess.run(
                                [
                                    "gz", "topic", "-p", "/gazebo/server/control", "-m", "stop: true",
                                ],
                                env=env, stdout=log, stderr=subprocess.STDOUT, timeout=3,
                            )
                            server.wait(timeout=3)
                        except subprocess.TimeoutExpired:
                            server.terminate()
                            try:
                                server.wait(timeout=3)
                            except subprocess.TimeoutExpired:
                                server.kill()
                                server.wait()
            recorder.export()
        finally:
            recorder.destroy_node()
            image_writer.shutdown()
    finally:
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
