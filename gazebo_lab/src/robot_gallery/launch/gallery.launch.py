"""One launch file, four robots.
   ros2 launch robot_gallery gallery.launch.py robot:=krytn | scorpion | haul_truck | kr6"""
import os
import re
from ament_index_python.packages import get_package_share_directory as share
from launch import LaunchDescription
from launch.actions import (DeclareLaunchArgument, IncludeLaunchDescription, OpaqueFunction,
                            SetEnvironmentVariable)
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
import xacro

PKG = share('robot_gallery')

#            robot file                            world          z     camera x y z roll pitch yaw
ROBOTS = {
    'krytn':      ('krytn/krytn.urdf.xacro',           'cafe.sdf',    0.25, '-2.5 -2 2 0 0.5 0.67'),
    'scorpion':   ('scorpion/scorpion.urdf.xacro',     'empty.sdf',   0.03, '-0.6 -0.6 0.5 0 0.5 0.785'),
    'haul_truck': ('haul_truck/haul_truck.urdf.xacro', 'mine.sdf',    0.10, '-13 -13 8 0 0.4 0.75'),
    'kr6':        ('kr6/kr6.urdf.xacro',               'packing.sdf', 0.0,  '1.9 -1.5 1.6 0 0.55 2.5'),
}


def start(context):
    name = LaunchConfiguration('robot').perform(context)
    file, world, z, camera = ROBOTS[name]
    urdf = xacro.process_file(os.path.join(PKG, 'robots', file)).toxml()
    gz_args = LaunchConfiguration('gz_args').perform(context)

    # The same window layout for every robot, with its own camera position
    layout = open(f'{PKG}/config/gui.config').read()
    with open('/tmp/gallery_gui.config', 'w') as f:
        f.write(re.sub('<camera_pose>.*?<', f'<camera_pose>{camera}<', layout))

    nodes = [
        IncludeLaunchDescription(
            os.path.join(share('ros_gz_sim'), 'launch', 'gz_sim.launch.py'),
            launch_arguments={'gz_args': f'{gz_args} --gui-config /tmp/gallery_gui.config {PKG}/worlds/{world}'}.items()),
        Node(package='robot_state_publisher', executable='robot_state_publisher',
             parameters=[{'robot_description': urdf, 'use_sim_time': True}]),
        Node(package='ros_gz_sim', executable='create',
             arguments=['-topic', 'robot_description', '-name', name, '-z', str(z)]),
        Node(package='ros_gz_bridge', executable='parameter_bridge',
             parameters=[{'config_file': f'{PKG}/config/bridge.yaml', 'use_sim_time': True}]),
    ]
    if name == 'kr6':      # the arm is moved by ros2_control, so start its controllers
        nodes += [Node(package='controller_manager', executable='spawner',
                       arguments=[c, '--controller-manager-timeout', '120'])
                  for c in ('joint_state_broadcaster', 'arm_controller')]
    return nodes


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('robot', default_value='krytn', choices=list(ROBOTS)),
        DeclareLaunchArgument('gz_args', default_value='-r', description='add -s for no window'),
        SetEnvironmentVariable('IGN_GAZEBO_RESOURCE_PATH', os.path.join(PKG, 'models')),
        OpaqueFunction(function=start),
    ])
