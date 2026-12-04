#!/usr/bin/env python3
"""A pretend ESP32, so you can run the real-robot software without the robot.   Port: /tmp/esp32"""
import os
import pty
import select
import time
import tty

master, slave = pty.openpty()
tty.setraw(slave)
if os.path.islink('/tmp/esp32'):
    os.remove('/tmp/esp32')
os.symlink(os.ttyname(slave), '/tmp/esp32')
print('Pretend ESP32 on /tmp/esp32', flush=True)

target, speed, position, text = [0.0, 0.0], [0.0, 0.0], [0.0, 0.0], ''
last_command = 0.0
while True:
    time.sleep(0.02)
    while select.select([master], [], [], 0)[0]:
        text += os.read(master, 1000).decode()
    *lines, text = text.split('\n')
    if lines:
        target, last_command = [float(x) for x in lines[-1].split()], time.time()
    if time.time() - last_command > 0.5:
        target = [0.0, 0.0]
    for i in (0, 1):
        speed[i] += 0.2 * (target[i] - speed[i])      # a motor needs a moment to speed up
        position[i] += speed[i] * 0.02
    os.write(master, '{:.3f} {:.3f} {:.2f} {:.2f}\n'.format(*position, *speed).encode())
