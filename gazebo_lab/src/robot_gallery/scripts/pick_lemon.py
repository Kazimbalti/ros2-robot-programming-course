#!/usr/bin/env python3
"""Pick a lemon and drop it in the box, using one ROS 2 action (Lecture 4).
   ros2 run robot_gallery pick_lemon.py"""
import rclpy
from builtin_interfaces.msg import Duration
from control_msgs.action import FollowJointTrajectory
from rclpy.action import ActionClient
from rclpy.node import Node
from std_msgs.msg import Empty
from trajectory_msgs.msg import JointTrajectoryPoint

# Joint angles a1..a6 in radians
HOME = [0.0, 0.0, 0.0, 0.0, 0.0, 0.0]
PICK = [-0.6661, -0.5357, 0.0797, -0.4245, 1.1829, 0.5580]
PLACE = [1.0098, -1.1275, 1.4109, 0.2391, 1.2046, -0.0062]


class PickLemon(Node):
    def __init__(self):
        super().__init__('pick_lemon')
        self.arm = ActionClient(self, FollowJointTrajectory,
                                '/arm_controller/follow_joint_trajectory')
        self.attach = self.create_publisher(Empty, '/lemon/attach', 1)
        self.detach = self.create_publisher(Empty, '/lemon/detach', 1)
        self.arm.wait_for_server()
        while self.detach.get_subscription_count() == 0:   # wait for the bridge
            rclpy.spin_once(self, timeout_sec=0.1)

    def move(self, name, angles, seconds=4):
        self.get_logger().info(f'Moving to {name}')
        goal = FollowJointTrajectory.Goal()
        goal.trajectory.joint_names = [f'joint_a{i}' for i in range(1, 7)]
        goal.trajectory.points = [JointTrajectoryPoint(
            positions=angles, time_from_start=Duration(sec=seconds))]
        sent = self.arm.send_goal_async(goal)
        rclpy.spin_until_future_complete(self, sent)
        done = sent.result().get_result_async()
        rclpy.spin_until_future_complete(self, done)


def main():
    rclpy.init()
    node = PickLemon()
    node.detach.publish(Empty())          # Gazebo starts with the lemon attached
    node.move('home', HOME)
    node.move('pick', PICK)
    node.attach.publish(Empty())
    node.move('place', PLACE)
    node.detach.publish(Empty())
    node.move('home', HOME)
    node.get_logger().info('Done')
    rclpy.shutdown()


if __name__ == '__main__':
    main()
