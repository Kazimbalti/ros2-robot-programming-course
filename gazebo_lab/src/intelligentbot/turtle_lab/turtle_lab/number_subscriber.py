import rclpy
from rclpy.node import Node
from turtle_interfaces.msg import TwoInt


class NumberSubscriber(Node):
    def __init__(self):
        super().__init__('number_subscriber')
        self.create_subscription(TwoInt, 'numbers', self.on_numbers, 10)

    def on_numbers(self, msg):
        self.get_logger().info(f'{msg.a} + {msg.b} = {msg.a + msg.b}')


def main():
    rclpy.init()
    rclpy.spin(NumberSubscriber())
