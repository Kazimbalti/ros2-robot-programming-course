import math

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import LaserScan


def nearest(ranges, centre, width=15):
    """Nearest hit within +-width degrees. Rays that hit nothing are inf."""
    rays = [ranges[(centre + i) % len(ranges)] for i in range(-width, width + 1)]
    return min((r for r in rays if math.isfinite(r)), default=math.inf)


class LidarReader(Node):
    def __init__(self):
        super().__init__('lidar_reader')
        self.create_subscription(LaserScan, 'scan', self.on_scan, 10)

    def on_scan(self, msg):
        front, left, back, right = (nearest(msg.ranges, a) for a in (0, 90, 180, 270))
        self.get_logger().info(f'front {front:.2f}  left {left:.2f}  back {back:.2f}  right {right:.2f}')


def main():
    rclpy.init()
    rclpy.spin(LidarReader())
