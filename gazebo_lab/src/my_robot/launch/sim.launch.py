"""Spawn the rover in Gazebo Sim.   ros2 launch my_robot sim.launch.py world:=maze"""
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription, SetEnvironmentVariable
from launch.substitutions import Command, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    pkg = FindPackageShare('my_robot')
    urdf = ParameterValue(
        Command(['xacro ', PathJoinSubstitution([pkg, 'urdf', 'rover.urdf.xacro'])]),
        value_type=str)
    gui = [' --gui-config ', PathJoinSubstitution([pkg, 'config', 'gui.config']), ' ']
    world = [PathJoinSubstitution([pkg, 'worlds', LaunchConfiguration('world')]), '.sdf']

    return LaunchDescription([
        DeclareLaunchArgument('world', default_value='empty', description='empty, maze or arena'),
        DeclareLaunchArgument('gz_args', default_value='-r', description='add -s for no window'),
        # Lets <uri>model://arena</uri> find our models folder
        SetEnvironmentVariable('IGN_GAZEBO_RESOURCE_PATH', PathJoinSubstitution([pkg, 'models'])),

        # 1. Start Gazebo with a world
        IncludeLaunchDescription(
            PathJoinSubstitution([FindPackageShare('ros_gz_sim'), 'launch', 'gz_sim.launch.py']),
            launch_arguments={'gz_args': [LaunchConfiguration('gz_args')] + gui + world}.items()),
        # 2. Publish the robot description
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             parameters=[{'robot_description': urdf, 'use_sim_time': True}]),
        # 3. Spawn the robot from that description
        Node(package='ros_gz_sim', executable='create',
             arguments=['-topic', 'robot_description', '-name', 'rover', '-z', '0.05']),
        # 4. Connect ROS 2 topics to Gazebo topics
        Node(package='ros_gz_bridge', executable='parameter_bridge',
             parameters=[{'config_file': PathJoinSubstitution([pkg, 'config', 'bridge.yaml']),
                          'use_sim_time': True}]),
    ])
