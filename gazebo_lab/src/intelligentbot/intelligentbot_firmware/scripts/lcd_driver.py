#!/usr/bin/env python3
"""Shows the text from lcd_text on a 16x2 I2C screen. Use / for the second line."""
import time

import rclpy
import smbus
from rclpy.node import Node
from std_msgs.msg import String

ADDRESS = 0x27                                # or 0x3F: check with  i2cdetect -y 1
LINES = (0x80, 0xC0)


class Lcd(Node):
    def __init__(self):
        super().__init__('lcd_driver')
        self.bus = smbus.SMBus(1)
        for code in (0x33, 0x32, 0x28, 0x0C, 0x06, 0x01):
            self.send(code, 0)
        self.create_subscription(String, 'lcd_text', self.on_text, 10)
        self.on_text(String(data='IntelligentBot/ready'))

    def send(self, byte, is_text):
        for half in (byte & 0xF0, (byte << 4) & 0xF0):         # the screen takes 4 bits at a time
            value = half | is_text | 0x08                      # 0x08 = light on
            for pulse in (value | 0x04, value):
                self.bus.write_byte(ADDRESS, pulse)
                time.sleep(0.001)

    def on_text(self, msg):
        parts = (msg.data + '/').split('/')
        for address, text in zip(LINES, parts):
            self.send(address, 0)
            for char in text[:16].ljust(16):
                self.send(ord(char), 1)


rclpy.init()
rclpy.spin(Lcd())
