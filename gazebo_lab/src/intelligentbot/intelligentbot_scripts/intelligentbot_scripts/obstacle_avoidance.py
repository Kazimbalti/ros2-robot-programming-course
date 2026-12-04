import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node
from sensor_msgs.msg import LaserScan

from intelligentbot_scripts.read_lidar import nearest


class ObstacleAvoidance(Node):
    def __init__(self):
        super().__init__('obstacle_avoidance')
        self.turn = 0.0                                  # 0 = drive, + = left, - = right
        self.create_subscription(LaserScan, 'scan', self.on_scan, 1)
        self.pub = self.create_publisher(Twist, 'cmd_vel', 10)

    def on_scan(self, msg):
        front, left, right = (nearest(msg.ranges, a, 30) for a in (0, 60, 300))
        if front > 0.6:
            self.turn = 0.0
        elif front < 0.45 and self.turn == 0.0:
            self.turn = 0.8 if left > right else -0.8    # choose once, then keep turning that way
        cmd = Twist()
        cmd.linear.x = 0.0 if self.turn else 0.2
        cmd.angular.z = self.turn
        self.pub.publish(cmd)


def main():
    rclpy.init()
    rclpy.spin(ObstacleAvoidance())
