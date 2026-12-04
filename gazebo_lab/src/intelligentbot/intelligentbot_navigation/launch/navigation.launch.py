"""Nav2: plan a route and follow it.   ros2 launch intelligentbot_navigation navigation.launch.py"""
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare

SERVERS = {'planner_server': 'nav2_planner', 'controller_server': 'nav2_controller',
           'smoother_server': 'nav2_smoother', 'behavior_server': 'nav2_behaviors',
           'bt_navigator': 'nav2_bt_navigator', 'waypoint_follower': 'nav2_waypoint_follower'}


def generate_launch_description():
    pkg = FindPackageShare('intelligentbot_navigation')
    sim = {'use_sim_time': LaunchConfiguration('use_sim_time')}
    tree = {'default_nav_to_pose_bt_xml': PathJoinSubstitution([pkg, 'behavior_tree', 'navigate.xml'])}
    settings = PathJoinSubstitution([pkg, 'config', 'nav2.yaml'])
    return LaunchDescription([
        DeclareLaunchArgument('use_sim_time', default_value='true', description='false on the real robot'),
        DeclareLaunchArgument('rviz', default_value='true'),
        *[Node(package=package, executable=name, parameters=[settings, tree, sim])
          for name, package in SERVERS.items()],
        Node(package='nav2_lifecycle_manager', executable='lifecycle_manager', name='lifecycle_manager_navigation',
             parameters=[{'autostart': True, 'node_names': list(SERVERS)}, sim]),
        Node(package='rviz2', executable='rviz2', condition=IfCondition(LaunchConfiguration('rviz')),
             arguments=['-d', PathJoinSubstitution([pkg, 'rviz', 'nav.rviz'])], parameters=[sim]),
    ])
