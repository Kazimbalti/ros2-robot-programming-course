"""Find the robot on a saved map.   ros2 launch intelligentbot_navigation localization.launch.py map:=warehouse"""
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    pkg = FindPackageShare('intelligentbot_navigation')
    sim = {'use_sim_time': LaunchConfiguration('use_sim_time')}
    map_file = [PathJoinSubstitution([pkg, 'maps', LaunchConfiguration('map')]), '.yaml']
    return LaunchDescription([
        DeclareLaunchArgument('use_sim_time', default_value='true', description='false on the real robot'),
        DeclareLaunchArgument('map', default_value='warehouse', description='a name from the maps folder'),
        Node(package='nav2_map_server', executable='map_server', parameters=[{'yaml_filename': map_file}, sim]),
        Node(package='nav2_amcl', executable='amcl', parameters=[PathJoinSubstitution([pkg, 'config', 'amcl.yaml']), sim]),
        # Switches the two nodes on, in this order
        Node(package='nav2_lifecycle_manager', executable='lifecycle_manager', name='lifecycle_manager_localization',
             parameters=[{'autostart': True, 'node_names': ['map_server', 'amcl']}, sim]),
    ])
