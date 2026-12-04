"""Drive with a gamepad.   ros2 launch intelligentbot_description joystick.launch.py"""
from launch import LaunchDescription
from launch.substitutions import PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    config = PathJoinSubstitution([FindPackageShare('intelligentbot_description'), 'config', 'joystick.yaml'])
    return LaunchDescription([
        Node(package='joy', executable='joy_node', parameters=[config]),
        Node(package='teleop_twist_joy', executable='teleop_node', name='teleop_twist_joy_node',
             parameters=[config], remappings=[('cmd_vel', 'joy_vel')]),
    ])
