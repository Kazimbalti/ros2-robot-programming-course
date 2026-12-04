import math
import time

import rclpy
from cv_bridge import CvBridge
from geometry_msgs.msg import PoseStamped, Twist
from nav2_simple_commander.robot_navigator import BasicNavigator
from pyzbar.pyzbar import decode
from sensor_msgs.msg import Image, LaserScan
from std_msgs.msg import Int32

from intelligentbot_scripts.read_lidar import nearest

#            x     y     yaw
WAYPOINTS = [(2.4,  2.4,  0.0), (5.7,  2.4, -1.57), (5.4, -2.3, 3.14), (2.9, -0.3, 3.14)]
PRE_DOCK = (-0.6, 0.0, 3.14)                         # 0.8 m in front of the dock, looking at it


class Patrol(BasicNavigator):
    """BasicNavigator is already a node, so our topics can live in it too."""

    def __init__(self):
        super().__init__()
        self.battery, self.front, self.qr = 100, math.inf, None
        self.bridge = CvBridge()
        self.create_subscription(Int32, 'battery_status', self.on_battery, 10)
        self.create_subscription(LaserScan, 'scan', self.on_scan, 1)
        self.create_subscription(Image, 'camera/image_raw', self.on_image, 1)
        self.vel = self.create_publisher(Twist, 'cmd_vel', 10)

    def on_battery(self, msg):
        self.battery = msg.data

    def on_scan(self, msg):
        self.front = nearest(msg.ranges, 0, 5)

    def on_image(self, msg):
        codes = [c for c in decode(self.bridge.imgmsg_to_cv2(msg, 'mono8')) if c.data == b'dock']
        # Where is the sign? -1 = left edge of the picture, 0 = middle, 1 = right edge
        self.qr = (codes[0].rect.left + codes[0].rect.width / 2) / (msg.width / 2) - 1 if codes else None

    def drive(self, v=0.0, w=0.0):
        cmd = Twist()
        cmd.linear.x, cmd.angular.z = v, w
        self.vel.publish(cmd)
        rclpy.spin_once(self)                        # let new sensor data in

    def pose(self, x, y, yaw):
        p = PoseStamped()
        p.header.frame_id = 'map'
        p.header.stamp = self.get_clock().now().to_msg()
        p.pose.position.x, p.pose.position.y = x, y
        p.pose.orientation.z, p.pose.orientation.w = math.sin(yaw / 2), math.cos(yaw / 2)
        return p

    # --- The four jobs ---
    def patrol(self):
        self.followWaypoints([self.pose(*w) for w in WAYPOINTS])
        while not self.isTaskComplete():
            if self.battery <= 20:
                self.info('Battery low: going to the dock')
                self.cancelTask()
                time.sleep(1.0)                      # Nav2 needs a moment to stop
                return

    def go_to_dock(self):
        self.goToPose(self.pose(*PRE_DOCK))
        while not self.isTaskComplete():
            pass

    def dock(self):
        while self.qr is None or abs(self.qr) > 0.03:            # 1. turn until the sign is in the middle
            self.drive(w=0.3 if self.qr is None else -0.6 * self.qr)
        while self.front > 0.25:                                 # 2. drive in, keep it in the middle
            self.drive(v=0.08, w=-0.6 * (self.qr or 0.0))
        self.drive()
        self.info(f'Docked, {self.front:.2f} m from the wall')

    def undock(self):
        while self.front < 0.7:
            self.drive(v=-0.1)
        self.drive()


def main():
    rclpy.init()
    robot = Patrol()
    robot.waitUntilNav2Active(localizer='map_server')
    while rclpy.ok():
        robot.patrol()
        if robot.battery <= 20:
            robot.go_to_dock()
            robot.dock()
            while robot.battery < 90:                            # charging
                rclpy.spin_once(robot)
            robot.info('Charged: back to work')
            robot.undock()
