import cv2
import numpy as np
import rclpy
from cv_bridge import CvBridge
from pyzbar.pyzbar import decode
from rclpy.node import Node
from sensor_msgs.msg import Image


class QrDetector(Node):
    def __init__(self):
        super().__init__('qr_detector')
        self.bridge = CvBridge()
        self.create_subscription(Image, 'camera/image_raw', self.on_image, 10)

    def on_image(self, msg):
        frame = self.bridge.imgmsg_to_cv2(msg, 'bgr8')
        for code in decode(frame):
            box = np.array(code.polygon)
            x, y = box.mean(axis=0).astype(int).tolist()
            cv2.polylines(frame, [box], True, (0, 255, 0), 2)
            cv2.circle(frame, (x, y), 6, (0, 0, 255), -1)                  # centre of the code
            cv2.circle(frame, (msg.width // 2, y), 8, (0, 255, 255), 2)    # centre of the image
            cv2.putText(frame, code.data.decode(), (20, 50), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 255), 3)
        cv2.imshow('QR', frame)
        cv2.waitKey(1)


def main():
    rclpy.init()
    rclpy.spin(QrDetector())
