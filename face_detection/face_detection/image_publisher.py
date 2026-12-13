import cv2
import rclpy
from cv_bridge import CvBridge
from rcl_interfaces.msg import ParameterDescriptor
from rclpy.node import Node
from sensor_msgs.msg import Image


class ImagePublisher(Node):
    def __init__(self):
        super().__init__('image_publisher')
        # "source" is a camera number (0) or a video file path
        any_type = ParameterDescriptor(dynamic_typing=True)
        self.declare_parameter('source', '0', any_type)
        self.declare_parameter('fps', 30.0)

        source = str(self.get_parameter('source').value)
        fps = self.get_parameter('fps').value

        self.cap = cv2.VideoCapture(int(source) if source.isdigit() else source)
        if not self.cap.isOpened():
            raise RuntimeError(f'Cannot open video source: {source}')

        self.bridge = CvBridge()
        self.publisher = self.create_publisher(Image, '/image_raw', 10)
        self.timer = self.create_timer(1.0 / fps, self.publish_frame)
        self.get_logger().info(f'Publishing from {source}')

    def publish_frame(self):
        ok, frame = self.cap.read()
        if not ok:
            # End of a video file: rewind and try again
            self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            ok, frame = self.cap.read()
            if not ok:
                self.get_logger().warn('No frame', throttle_duration_sec=2.0)
                return
        msg = self.bridge.cv2_to_imgmsg(frame, encoding='bgr8')
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = 'camera_frame'
        self.publisher.publish(msg)


def main():
    rclpy.init()
    node = ImagePublisher()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.cap.release()
        node.destroy_node()


if __name__ == '__main__':
    main()
