#!/usr/bin/env python3
"""Right-hand rule: keep a wall on your right and you find the way through the maze."""
import math
import rclpy
from rclpy.node import Node
from rclpy.signals import SignalHandlerOptions
from geometry_msgs.msg import Twist
from sensor_msgs.msg import LaserScan

WALL = 0.25                    # distance to keep from the right wall (m)
SPEED = 0.15                   # m/s
TURN = SPEED / WALL            # fastest turn while moving: a circle of radius WALL
GAP = math.radians(20)         # angle between the two side beams


class MazeSolver(Node):
    def __init__(self):
        super().__init__('maze_solver')
        self.pub = self.create_publisher(Twist, 'cmd_vel', 10)
        self.create_subscription(LaserScan, 'scan', self.on_scan, 10)

    def on_scan(self, scan):
        def beam(deg):                              # 0 = ahead, -90 = right
            return scan.ranges[round((math.radians(deg) - scan.angle_min) / scan.angle_increment)]

        front = min(beam(d) for d in range(-20, 21))
        a, b = beam(-90), beam(-70)
        heading = math.atan2(b * math.cos(GAP) - a, b * math.sin(GAP))   # + means away from the wall
        distance = a * math.cos(heading)

        cmd = Twist()
        if front < 0.27 or heading < -0.4:          # facing a wall: turn left on the spot
            cmd.angular.z = 0.8
        else:                                       # follow the wall, and turn right where it ends
            cmd.linear.x = SPEED
            w = 4.0 * (WALL - distance) - 2.0 * heading
            cmd.angular.z = max(-TURN, min(TURN, w))
        self.pub.publish(cmd)


def main():
    rclpy.init(signal_handler_options=SignalHandlerOptions.NO)
    node = MazeSolver()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        node.pub.publish(Twist())                   # Ctrl+C: stop the robot


if __name__ == '__main__':
    main()
