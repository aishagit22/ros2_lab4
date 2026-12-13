from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('source', default_value='0'),
        Node(package='face_detection', executable='image_publisher',
             parameters=[{'source': LaunchConfiguration('source')}]),
        Node(package='face_detection', executable='detector'),
    ])
