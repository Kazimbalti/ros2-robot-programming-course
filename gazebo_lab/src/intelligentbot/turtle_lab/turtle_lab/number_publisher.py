import rclpy
from rclpy.node import Node
from turtle_interfaces.msg import TwoInt


class NumberPublisher(Node):
    def __init__(self):
        super().__init__('number_publisher')
        self.count = 0
        self.pub = self.create_publisher(TwoInt, 'numbers', 10)
        self.create_timer(1.0, self.on_timer)

    def on_timer(self):
        self.count += 1
        self.pub.publish(TwoInt(a=self.count, b=self.count + 1))


def main():
    rclpy.init()
    rclpy.spin(NumberPublisher())
