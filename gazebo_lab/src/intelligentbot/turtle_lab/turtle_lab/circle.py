import rclpy
from geometry_msgs.msg import Twist
from rclpy.node import Node


class Circle(Node):
    def __init__(self):
        super().__init__('circle')
        self.declare_parameter('speed', 2.0)
        self.declare_parameter('turn', 1.0)
        self.pub = self.create_publisher(Twist, 'turtle1/cmd_vel', 10)
        self.create_timer(0.1, self.on_timer)

    def on_timer(self):
        cmd = Twist()
        cmd.linear.x = self.get_parameter('speed').value      # read every time: you can change it live
        cmd.angular.z = self.get_parameter('turn').value
        self.pub.publish(cmd)


def main():
    rclpy.init()
    rclpy.spin(Circle())
