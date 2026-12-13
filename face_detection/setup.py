from setuptools import setup

name = 'face_detection'

setup(
    name=name,
    version='0.1.0',
    packages=[name],
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + name]),
        ('share/' + name, ['package.xml']),
        ('share/' + name + '/launch', ['launch/detection.launch.py']),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='student',
    maintainer_email='student@example.com',
    description='Image publisher and face detector',
    license='MIT',
    entry_points={
        'console_scripts': [
            'image_publisher = face_detection.image_publisher:main',
            'detector = face_detection.detector:main',
        ],
    },
)
