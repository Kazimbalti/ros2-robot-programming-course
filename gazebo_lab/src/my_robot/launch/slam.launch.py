"""Make a map while driving.   Start sim.launch.py first, then:   ros2 launch my_robot slam.launch.py"""
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.substitutions import PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    pkg = FindPackageShare('my_robot')
    return LaunchDescription([
        IncludeLaunchDescription(
            PathJoinSubstitution([FindPackageShare('slam_toolbox'), 'launch', 'online_async_launch.py']),
            launch_arguments={'use_sim_time': 'true',
                              'slam_params_file': PathJoinSubstitution([pkg, 'config', 'slam.yaml'])}.items()),
        Node(package='rviz2', executable='rviz2', parameters=[{'use_sim_time': True}],
             arguments=['-d', PathJoinSubstitution([pkg, 'rviz', 'nav.rviz'])]),
    ])
