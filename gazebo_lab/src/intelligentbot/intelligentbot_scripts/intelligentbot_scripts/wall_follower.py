import math

import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node
from sensor_msgs.msg import LaserScan

from intelligentbot_scripts.read_lidar import nearest


def wall_on_left(ranges):
    """Distance to the wall, and the robot's angle to it, from two rays."""
    b = nearest(ranges, 90, 2)
    a = min(nearest(ranges, 45, 2), 1.6 * b)             # don't look past the end of the wall
    angle = math.atan2(a * math.cos(math.pi / 4) - b, a * math.sin(math.pi / 4))
    return b * math.cos(angle), angle


class WallFollower(Node):
    def __init__(self):
        super().__init__('wall_follower')
        self.target = self.declare_parameter('distance', 0.45).value
        self.create_subscription(LaserScan, 'scan', self.on_scan, 1)
        self.pub = self.create_publisher(Twist, 'cmd_vel', 10)

    def on_scan(self, msg):
        cmd = Twist()
        if nearest(msg.ranges, 0, 20) < self.target + 0.1:
            cmd.angular.z = -0.8                         # corner: turn right
        elif nearest(msg.ranges, 90, 20) > 2 * self.target:
            cmd.linear.x = 0.2                           # the wall ends: drive an arc around the corner
            cmd.angular.z = 0.2 / self.target
        else:
            distance, angle = wall_on_left(msg.ranges)
            cmd.linear.x = 0.2
            cmd.angular.z = 1.5 * (distance - self.target) + 1.5 * angle
            cmd.angular.z = max(-0.8, min(0.8, cmd.angular.z))
        self.pub.publish(cmd)


def main():
    rclpy.init()
    rclpy.spin(WallFollower())
