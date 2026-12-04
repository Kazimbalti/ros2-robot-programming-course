import math

import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node
from turtlesim.msg import Pose


class Polygon(Node):
    def __init__(self):
        super().__init__('polygon')
        self.sides = self.declare_parameter('sides', 4).value
        self.length = self.declare_parameter('length', 2.0).value
        self.start, self.heading, self.turning, self.done = None, 0.0, False, 0
        self.create_subscription(Pose, 'turtle1/pose', self.on_pose, 10)
        self.pub = self.create_publisher(Twist, 'turtle1/cmd_vel', 10)

    def on_pose(self, pose):
        if self.start is None:
            self.start, self.heading = pose, pose.theta
        cmd = Twist()
        error = math.atan2(math.sin(self.heading - pose.theta), math.cos(self.heading - pose.theta))
        left = self.length - math.hypot(pose.x - self.start.x, pose.y - self.start.y)

        if self.done == self.sides:
            return
        if self.turning:
            cmd.angular.z = 4.0 * error
            if abs(error) < 0.002:
                self.turning, self.start = False, pose
                self.done += 1
        elif left > 0.01:
            cmd.linear.x = min(1.5, 2.0 * left)
        else:
            self.turning = True
            self.heading += 2 * math.pi / self.sides
        self.pub.publish(cmd)


def main():
    rclpy.init()
    rclpy.spin(Polygon())
