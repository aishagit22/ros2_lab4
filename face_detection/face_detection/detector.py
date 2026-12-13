import os

import cv2
import rclpy
from cv_bridge import CvBridge
from detection_interfaces.msg import BBox, BBoxArray
from rclpy.node import Node
from sensor_msgs.msg import Image

CASCADE = 'haarcascade_frontalface_default.xml'


def load_cascade():
    # The file's location depends on how OpenCV was installed
    folders = ['/usr/share/opencv4/haarcascades', '/usr/share/opencv/haarcascades']
    if hasattr(cv2, 'data'):
        folders.insert(0, cv2.data.haarcascades)
    for folder in folders:
        path = os.path.join(folder, CASCADE)
        if os.path.isfile(path):
            return cv2.CascadeClassifier(path)
    raise RuntimeError('Haar cascade not found: sudo apt install opencv-data')


class Detector(Node):
    def __init__(self):
        super().__init__('detector')
        self.declare_parameter('face_width_m', 0.16)  # typical face width
        self.declare_parameter('focal_length_px', 600.0)  # guess, not calibrated

        self.cascade = load_cascade()
        self.bridge = CvBridge()
        self.image_pub = self.create_publisher(Image, '/image_with_detection', 10)
        self.box_pub = self.create_publisher(BBoxArray, '/raw_detection', 10)
        # Queue of 1: if detection is slow, drop old frames instead of lagging
        self.create_subscription(Image, '/image_raw', self.on_image, 1)

    def on_image(self, msg):
        frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding='bgr8')
        gray = cv2.equalizeHist(cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY))
        faces = self.cascade.detectMultiScale(
            gray, scaleFactor=1.1, minNeighbors=5, minSize=(40, 40))

        fx = self.get_parameter('focal_length_px').value
        real_width = self.get_parameter('face_width_m').value
        img_h, img_w = gray.shape

        result = BBoxArray()
        for (x, y, w, h) in faces:
            box = BBox(x=float(x), y=float(y), w=float(w), h=float(h))

            # Pinhole camera model: smaller in the image means farther away
            z = fx * real_width / float(w)
            box.pose.position.x = (x + w / 2 - img_w / 2) * z / fx
            box.pose.position.y = (y + h / 2 - img_h / 2) * z / fx
            box.pose.position.z = z
            box.pose.orientation.w = 1.0  # placeholder: rotation is not estimated
            result.boxes.append(box)

            cv2.rectangle(frame, (int(x), int(y)), (int(x + w), int(y + h)),
                          (0, 255, 0), 2)
            cv2.putText(frame, f'face {z:.2f} m', (int(x), max(int(y) - 8, 15)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

        self.box_pub.publish(result)
        out = self.bridge.cv2_to_imgmsg(frame, encoding='bgr8')
        out.header = msg.header
        self.image_pub.publish(out)


def main():
    rclpy.init()
    node = Detector()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()


if __name__ == '__main__':
    main()
