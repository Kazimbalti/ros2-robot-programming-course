import rclpy
from rclpy.node import Node
from turtle_interfaces.srv import ComputeArea


class AreaClient(Node):
    def __init__(self):
        super().__init__('area_client')
        client = self.create_client(ComputeArea, 'compute_area')
        client.wait_for_service()
        self.future = client.call_async(ComputeArea.Request(length=5.0, width=3.0))


def main():
    rclpy.init()
    node = AreaClient()
    rclpy.spin_until_future_complete(node, node.future)
    print('Area:', node.future.result().area)
