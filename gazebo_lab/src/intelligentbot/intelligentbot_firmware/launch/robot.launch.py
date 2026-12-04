"""The real robot.   ros2 launch intelligentbot_firmware robot.launch.py
No robot yet?  Run fake_esp32.py, then add  port:=/tmp/esp32 sensors:=false"""
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import Command, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    pkg = FindPackageShare('intelligentbot_description')
    urdf = ParameterValue(Command(['xacro ', PathJoinSubstitution([pkg, 'urdf', 'intelligentbot.urdf.xacro']),
                                   ' sim:=false port:=', LaunchConfiguration('port')]), value_type=str)
    sensors = IfCondition(LaunchConfiguration('sensors'))

    return LaunchDescription([
        DeclareLaunchArgument('port', default_value='/dev/esp32'),
        DeclareLaunchArgument('lidar_port', default_value='/dev/rplidar'),
        DeclareLaunchArgument('sensors', default_value='true'),
        # 1. The same robot description, wheel controller and twist_mux as in Gazebo
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             parameters=[{'robot_description': urdf}]),
        Node(package='controller_manager', executable='ros2_control_node',
             parameters=[{'robot_description': urdf}, PathJoinSubstitution([pkg, 'config', 'controllers.yaml'])]),
        Node(package='controller_manager', executable='spawner', arguments=['joint_state_broadcaster']),
        Node(package='controller_manager', executable='spawner', arguments=['wheel_controller']),
        Node(package='twist_mux', executable='twist_mux',
             parameters=[PathJoinSubstitution([pkg, 'config', 'twist_mux.yaml'])],
             remappings=[('cmd_vel_out', 'wheel_controller/cmd_vel_unstamped')]),
        # 2. Real sensors instead of Gazebo's
        Node(package='rplidar_ros', executable='rplidar_node', condition=sensors,
             parameters=[{'serial_port': LaunchConfiguration('lidar_port'), 'serial_baudrate': 115200,
                          'frame_id': 'lidar_link', 'angle_compensate': True}]),
        Node(package='v4l2_camera', executable='v4l2_camera_node', condition=sensors,
             parameters=[{'image_size': [640, 480], 'camera_frame_id': 'camera_link_optical'}],
             remappings=[('image_raw', 'camera/image_raw')]),
        Node(package='intelligentbot_firmware', executable='imu_driver.py', condition=sensors),
    ])
