import rclpy
from rclpy.node import Node
from turtle_interfaces.srv import ComputeArea


class AreaServer(Node):
    def __init__(self):
        super().__init__('area_server')
        self.create_service(ComputeArea, 'compute_area', self.on_request)

    def on_request(self, request, response):
        response.area = request.length * request.width
        return response


def main():
    rclpy.init()
    rclpy.spin(AreaServer())
