import random

import rclpy
from rclpy.node import Node
from turtlesim.srv import Kill, Spawn


class Spawner(Node):
    """A new turtle every second. When there are more than five, the oldest goes."""

    def __init__(self):
        super().__init__('spawner')
        self.turtles = []
        self.spawn = self.create_client(Spawn, 'spawn')
        self.kill = self.create_client(Kill, 'kill')
        self.spawn.wait_for_service()
        self.create_timer(1.0, self.on_timer)

    def on_timer(self):
        place = Spawn.Request(x=random.uniform(1, 10), y=random.uniform(1, 10))
        self.spawn.call_async(place).add_done_callback(self.on_spawned)
        if len(self.turtles) > 5:
            self.kill.call_async(Kill.Request(name=self.turtles.pop(0)))

    def on_spawned(self, future):
        self.turtles.append(future.result().name)
        self.get_logger().info(f'{self.turtles}')


def main():
    rclpy.init()
    rclpy.spin(Spawner())
