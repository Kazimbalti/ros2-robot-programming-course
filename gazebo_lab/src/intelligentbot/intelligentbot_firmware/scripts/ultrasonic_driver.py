#!/usr/bin/env python3
"""HC-SR04 on GPIO 17 (trigger) and 27 (echo, through a voltage divider) -> ultrasonic"""
import time

import rclpy
import RPi.GPIO as GPIO
from rclpy.node import Node
from sensor_msgs.msg import Range

TRIG, ECHO = 17, 27


class Ultrasonic(Node):
    def __init__(self):
        super().__init__('ultrasonic_driver')
        GPIO.setmode(GPIO.BCM)
        GPIO.setup(TRIG, GPIO.OUT, initial=False)
        GPIO.setup(ECHO, GPIO.IN)
        self.pub = self.create_publisher(Range, 'ultrasonic', 10)
        self.create_timer(0.1, self.loop)

    def wait_for(self, level):
        end = time.time() + 0.03
        while GPIO.input(ECHO) != level and time.time() < end:
            pass
        return time.time()

    def loop(self):
        GPIO.output(TRIG, True)
        time.sleep(0.00001)
        GPIO.output(TRIG, False)
        start, stop = self.wait_for(1), self.wait_for(0)
        msg = Range(radiation_type=Range.ULTRASOUND, field_of_view=0.26, min_range=0.02, max_range=4.0)
        msg.header.stamp, msg.header.frame_id = self.get_clock().now().to_msg(), 'base_link'
        msg.range = (stop - start) * 343 / 2                     # there and back
        self.pub.publish(msg)


rclpy.init()
try:
    rclpy.spin(Ultrasonic())
finally:
    GPIO.cleanup()
