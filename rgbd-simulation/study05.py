"""Move the Gazebo planar camera rig sideways while the red box stays at A."""

import argparse
import os
import time

from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
import rclpy
from rclpy.qos import qos_profile_sensor_data

from study03_measure import camera_pose

VIEWS = {"P1": 0.0, "P2": 0.35, "P3": -0.35}


def control(node, action):
    topic = "/rgbd_sim/cmd_vel"
    cmd = node.create_publisher(Twist, topic, 10)
    pose = None
    received = None

    def on_pose(message):
        nonlocal pose, received
        if message.header.frame_id == "world":
            pose = message.pose.pose
            received = time.monotonic()

    node.create_subscription(Odometry, "/rgbd_sim/camera_link_pose", on_pose,
                             qos_profile_sensor_data)
    start = time.monotonic()
    while pose is None or not cmd.get_subscription_count():
        if time.monotonic() - start > 6:
            raise RuntimeError("Check study03.py start, simulation pause and ROS domain 77")
        rclpy.spin_once(node, timeout_sec=0.05)

    def show():
        p = pose.position
        print(f"camera_link  x={p.x:.3f}  y={p.y:.3f}  z={p.z:.3f} m")

    if action == "pose":
        show()
        return
    while True:
        subscribers = node.get_subscriptions_info_by_topic(topic)
        if len(subscribers) == 1 and subscribers[0].node_name == "planar_motion":
            break
        if time.monotonic() - start > 6:
            raise RuntimeError(f"Expected Gazebo planar_motion, found {subscribers}")
        rclpy.spin_once(node, timeout_sec=0.05)
    origin = camera_pose()
    try:
        while action != "stop":
            if time.monotonic() - received > 0.5 or time.monotonic() - start > 20:
                raise RuntimeError("Pose stream stalled or motion timed out")
            p = pose.position
            if abs(p.x-origin[0]) > 0.02 or abs(p.y) > 0.45 or abs(pose.orientation.z) > 0.005:
                raise RuntimeError("Restart the corridor at its original heading and position")
            error = VIEWS[action] - p.y
            if abs(error) < 0.002:
                break
            velocity = Twist()
            velocity.linear.y = max(-0.15, min(0.15, 2 * error))
            cmd.publish(velocity)
            rclpy.spin_once(node, timeout_sec=0.05)
    finally:
        for _ in range(10):
            cmd.publish(Twist())
            rclpy.spin_once(node, timeout_sec=0.03)
    show()
    if action != "stop" and abs(pose.position.y - VIEWS[action]) > 0.005:
        raise RuntimeError("Outside 5 mm tolerance. Check the pose again.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["pose", "stop", *VIEWS])
    args = parser.parse_args()
    os.environ.update(ROS_DOMAIN_ID="77", ROS_LOCALHOST_ONLY="1")
    rclpy.init(signal_handler_options=rclpy.signals.SignalHandlerOptions.NO)
    node = rclpy.create_node("study05_viewpoint")
    try:
        control(node, args.action)
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
