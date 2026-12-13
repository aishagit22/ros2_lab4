# Lab 4: ROS 2 Face Detection

- `detection_interfaces`: `BBox.msg` and `BBoxArray.msg`
- `face_detection`: image publisher and Haar cascade detector (Python)

| Topic | Type |
|---|---|
| `/image_raw` | `sensor_msgs/Image` |
| `/image_with_detection` | `sensor_msgs/Image` |
| `/raw_detection` | `detection_interfaces/BBoxArray` |

## Install (Ubuntu, with ROS 2 already installed)

    sudo apt update
    sudo apt install python3-colcon-common-extensions python3-opencv opencv-data \
      ros-$ROS_DISTRO-cv-bridge ros-$ROS_DISTRO-rqt-image-view

## Build

Clone this repository into `~/ros2_ws/src`, then:

    cd ~/ros2_ws
    source /opt/ros/$ROS_DISTRO/setup.bash
    colcon build
    source install/setup.bash

## Run

    ros2 launch face_detection detection.launch.py                              # webcam
    ros2 launch face_detection detection.launch.py source:=/full/path/face.mp4  # video

Or in two terminals:

    ros2 run face_detection image_publisher --ros-args -p source:=0
    ros2 run face_detection detector

## Check

    ros2 run rqt_image_view rqt_image_view   # select /image_with_detection
    ros2 topic echo /raw_detection
    ros2 topic hz /raw_detection

## Bonus: pose

Depth is estimated as `focal_length * real_face_width / box_width`. The focal
length and face width are assumed values, so distances are approximate.
Orientation is not estimated (identity quaternion).
