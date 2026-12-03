"""Plan and move the KR6 with MoveIt. Start the robot first:
   ros2 launch robot_gallery gallery.launch.py robot:=kr6"""
from launch import LaunchDescription
from launch_ros.actions import Node
from moveit_configs_utils import MoveItConfigsBuilder


def generate_launch_description():
    cfg = MoveItConfigsBuilder('kuka_kr6', package_name='kr6_moveit').planning_pipelines(
        pipelines=['ompl']).to_moveit_configs()
    sim = {'use_sim_time': True}
    return LaunchDescription([
        Node(package='moveit_ros_move_group', executable='move_group', output='screen',
             parameters=[cfg.to_dict(), sim]),
        Node(package='rviz2', executable='rviz2',
             arguments=['-d', str(cfg.package_path / 'config' / 'moveit.rviz')],
             parameters=[cfg.robot_description, cfg.robot_description_semantic,
                         cfg.robot_description_kinematics, cfg.planning_pipelines,
                         cfg.joint_limits, sim]),
    ])
