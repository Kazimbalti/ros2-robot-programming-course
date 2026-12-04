import math

import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Imu


def yaw_of(q):
    return math.atan2(2 * (q.w * q.z + q.x * q.y), 1 - 2 * (q.y * q.y + q.z * q.z))


class ImuReader(Node):
    def __init__(self):
        super().__init__('imu_reader')
        self.create_subscription(Imu, 'imu/out', self.on_imu, 10)

    def on_imu(self, msg):
        yaw = math.degrees(yaw_of(msg.orientation))
        rate = math.degrees(msg.angular_velocity.z)
        self.get_logger().info(f'yaw {yaw:6.1f} deg   rate {rate:6.1f} deg/s', throttle_duration_sec=0.5)


def main():
    rclpy.init()
    rclpy.spin(ImuReader())
