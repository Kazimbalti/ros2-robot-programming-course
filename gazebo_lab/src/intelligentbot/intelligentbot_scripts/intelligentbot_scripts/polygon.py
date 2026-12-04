import math

import rclpy
from geometry_msgs.msg import Twist
from nav_msgs.msg import Odometry
from rclpy.node import Node

from intelligentbot_scripts.read_imu import yaw_of


class Polygon(Node):
    """Drive a polygon and measure every side and turn with the odometry."""

    def __init__(self):
        super().__init__('polygon')
        self.sides = self.declare_parameter('sides', 4).value
        self.length = self.declare_parameter('length', 1.0).value
        self.start, self.heading, self.done, self.turning = None, None, 0, False
        self.create_subscription(Odometry, 'wheel_controller/odom', self.on_odom, 10)
        self.pub = self.create_publisher(Twist, 'cmd_vel', 10)

    def on_odom(self, msg):
        p, yaw = msg.pose.pose.position, yaw_of(msg.pose.pose.orientation)
        if self.start is None:
            self.start, self.heading = p, yaw if self.heading is None else self.heading
        error = math.atan2(math.sin(self.heading - yaw), math.cos(self.heading - yaw))
        cmd = Twist()

        if self.done == self.sides:
            pass                                                     # finished: stay still
        elif self.turning:
            cmd.angular.z = max(-0.8, min(0.8, 2.0 * error))
            if abs(error) < 0.01:
                self.turning, self.start = False, p
                self.done += 1
                self.get_logger().info(f'side {self.done} of {self.sides}')
        else:
            left = self.length - math.hypot(p.x - self.start.x, p.y - self.start.y)
            cmd.linear.x = max(0.03, min(0.2, left))
            cmd.angular.z = 2.0 * error
            if left < 0.005:
                self.turning = True
                self.heading += 2 * math.pi / self.sides
        self.pub.publish(cmd)


def main():
    rclpy.init()
    rclpy.spin(Polygon())
