"""Drive to a goal on a saved map.   Start sim.launch.py first, then:
   ros2 launch my_robot nav.launch.py map:=/full/path/to/my_map.yaml"""
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    pkg = FindPackageShare('my_robot')
    return LaunchDescription([
        DeclareLaunchArgument('map', default_value=PathJoinSubstitution([pkg, 'maps', 'maze.yaml'])),
        IncludeLaunchDescription(
            PathJoinSubstitution([FindPackageShare('nav2_bringup'), 'launch', 'bringup_launch.py']),
            launch_arguments={'use_sim_time': 'true', 'map': LaunchConfiguration('map'),
                              'params_file': PathJoinSubstitution([pkg, 'config', 'nav2.yaml'])}.items()),
        Node(package='rviz2', executable='rviz2', parameters=[{'use_sim_time': True}],
             arguments=['-d', PathJoinSubstitution([pkg, 'rviz', 'nav.rviz'])]),
    ])
