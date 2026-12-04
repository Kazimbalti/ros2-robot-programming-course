#!/usr/bin/env python3
"""MPU6050 on the Pi's I2C pins -> imu/out"""
import math
import struct

import rclpy
import smbus
from rclpy.node import Node
from sensor_msgs.msg import Imu

ADDRESS = 0x68


class ImuDriver(Node):
    def __init__(self):
        super().__init__('imu_driver')
        self.bus = smbus.SMBus(1)
        self.bus.write_byte_data(ADDRESS, 0x6B, 0)               # wake up
        self.get_logger().info('Measuring the gyro offset: keep the robot still')
        self.offset = sum(self.read()[5] for _ in range(300)) / 300
        self.yaw, self.last = 0.0, self.get_clock().now()
        self.pub = self.create_publisher(Imu, 'imu/out', 10)
        self.create_timer(0.02, self.loop)

    def read(self):
        raw = bytes(self.bus.read_i2c_block_data(ADDRESS, 0x3B, 14))
        ax, ay, az, _, gx, gy, gz = struct.unpack('>7h', raw)
        return [a / 16384 * 9.81 for a in (ax, ay, az)] + [math.radians(g / 131) for g in (gx, gy, gz)]

    def loop(self):
        ax, ay, az, gx, gy, gz = self.read()
        now = self.get_clock().now()
        self.yaw += (gz - self.offset) * (now - self.last).nanoseconds * 1e-9
        self.last = now
        msg = Imu()
        msg.header.stamp, msg.header.frame_id = now.to_msg(), 'imu_link'
        msg.linear_acceleration.x, msg.linear_acceleration.y, msg.linear_acceleration.z = ax, ay, az
        msg.angular_velocity.x, msg.angular_velocity.y, msg.angular_velocity.z = gx, gy, gz - self.offset
        msg.orientation.z, msg.orientation.w = math.sin(self.yaw / 2), math.cos(self.yaw / 2)
        self.pub.publish(msg)


rclpy.init()
rclpy.spin(ImuDriver())
