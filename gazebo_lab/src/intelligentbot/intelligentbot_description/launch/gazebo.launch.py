"""Robot + Gazebo + wheel controller.   ros2 launch intelligentbot_description gazebo.launch.py world:=qr_maze"""
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, SetEnvironmentVariable
from launch.substitutions import Command, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    pkg = FindPackageShare('intelligentbot_description')
    urdf = ParameterValue(
        Command(['xacro ', PathJoinSubstitution([pkg, 'urdf', 'intelligentbot.urdf.xacro'])]), value_type=str)
    world = [PathJoinSubstitution([pkg, 'worlds', LaunchConfiguration('world')]), '.sdf']

    return LaunchDescription([
        DeclareLaunchArgument('world', default_value='empty', description='empty, qr_maze or warehouse'),
        DeclareLaunchArgument('gz_args', default_value='-r ', description='"-r -s " hides the window'),
        # Where Gazebo looks for model://qr_left and for the robot's meshes
        SetEnvironmentVariable('IGN_GAZEBO_RESOURCE_PATH',
                               [PathJoinSubstitution([pkg, 'models']), ':', PathJoinSubstitution([pkg, '..'])]),

        # 1. Gazebo with a world
        IncludeLaunchDescription(
            PathJoinSubstitution([FindPackageShare('ros_gz_sim'), 'launch', 'gz_sim.launch.py']),
            launch_arguments={'gz_args': [LaunchConfiguration('gz_args'), *world]}.items()),
        # 2. The robot description and its frames
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             parameters=[{'robot_description': urdf, 'use_sim_time': True}]),
        # 3. Put the robot in the world
        Node(package='ros_gz_sim', executable='create',
             arguments=['-topic', 'robot_description', '-name', 'intelligentbot', '-z', '0.01']),
        # 4. Copy sensor topics from Gazebo to ROS 2
        Node(package='ros_gz_bridge', executable='parameter_bridge',
             parameters=[{'config_file': PathJoinSubstitution([pkg, 'config', 'bridge.yaml'])}]),
        Node(package='ros_gz_image', executable='image_bridge', arguments=['/camera/image_raw']),
        # 5. Start the wheel controller
        Node(package='controller_manager', executable='spawner', arguments=['joint_state_broadcaster']),
        Node(package='controller_manager', executable='spawner', arguments=['wheel_controller']),
        # 6. Choose who may drive
        Node(package='twist_mux', executable='twist_mux',
             parameters=[PathJoinSubstitution([pkg, 'config', 'twist_mux.yaml'])],
             remappings=[('cmd_vel_out', 'wheel_controller/cmd_vel_unstamped')]),
    ])
