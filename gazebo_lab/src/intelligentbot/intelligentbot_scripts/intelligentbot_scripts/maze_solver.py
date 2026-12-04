import math

import rclpy
from cv_bridge import CvBridge
from geometry_msgs.msg import Twist
from pyzbar.pyzbar import decode
from rclpy.node import Node
from sensor_msgs.msg import Image, Imu, LaserScan

from intelligentbot_scripts.read_imu import yaw_of
from intelligentbot_scripts.read_lidar import nearest

TURN = {'left': math.pi / 2, 'right': -math.pi / 2}


class MazeSolver(Node):
    def __init__(self):
        super().__init__('maze_solver')
        self.bridge = CvBridge()
        self.state, self.order = 'FORWARD', None
        self.front, self.yaw, self.target = math.inf, None, 0.0
        # Queue of 1: an old picture must never give a new order
        self.create_subscription(Image, 'camera/image_raw', self.on_image, 1)
        self.create_subscription(LaserScan, 'scan', self.on_scan, 1)
        self.create_subscription(Imu, 'imu/out', self.on_imu, 10)
        self.pub = self.create_publisher(Twist, 'cmd_vel', 10)
        self.create_timer(0.1, self.loop)

    # --- Sense ---
    def on_image(self, msg):
        if self.state != 'FORWARD' or self.order or self.front > 1.2:
            return
        for code in decode(self.bridge.imgmsg_to_cv2(msg, 'mono8')):
            self.order = code.data.decode()          # left, right or stop
            self.get_logger().info(f'QR says: {self.order}')

    def on_scan(self, msg):
        self.front = nearest(msg.ranges, 0)

    def on_imu(self, msg):
        self.yaw = yaw_of(msg.orientation)

    # --- Think and act, 10 times a second ---
    def loop(self):
        if self.yaw is None:
            return
        cmd = Twist()
        error = self.target - self.yaw
        error = math.atan2(math.sin(error), math.cos(error))

        if self.state == 'FORWARD':
            if self.front > 0.45:
                cmd.linear.x = 0.2
                cmd.angular.z = 2.0 * error          # keep the heading straight
            elif self.order == 'stop':
                self.state = 'STOPPED'
                self.get_logger().info('Maze solved!')
            elif self.order:
                self.target += TURN[self.order]
                self.state = 'TURNING'
        elif self.state == 'TURNING':
            cmd.angular.z = max(-0.8, min(0.8, 2.0 * error))
            if abs(error) < 0.03:
                self.state, self.order, self.front = 'FORWARD', None, math.inf

        self.pub.publish(cmd)


def main():
    rclpy.init()
    rclpy.spin(MazeSolver())
