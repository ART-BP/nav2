"""Launch Gazebo and modular Nav2 nodes for the omni robot."""

from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node


def generate_launch_description():
    package_share = Path(get_package_share_directory('omni_nav2'))
    gazebo_share = Path(get_package_share_directory('omni_gazebo'))
    params = package_share / 'params'

    def planner_param(filename):
        return PathJoinSubstitution([str(params), planner, filename])

    planner = LaunchConfiguration('planner')
    use_sim_time = LaunchConfiguration('use_sim_time')
    autostart = LaunchConfiguration('autostart')
    start_gazebo = LaunchConfiguration('start_gazebo')
    start_rviz = LaunchConfiguration('start_rviz')
    gui = LaunchConfiguration('gui')
    map_yaml = LaunchConfiguration('map')
    world = LaunchConfiguration('world')

    tf_remaps = [('/tf', 'tf'), ('/tf_static', 'tf_static')]
    common = {'use_sim_time': use_sim_time}

    return LaunchDescription([
        DeclareLaunchArgument('use_sim_time', default_value='true'),
        DeclareLaunchArgument('autostart', default_value='true'),
        DeclareLaunchArgument('start_gazebo', default_value='true'),
        DeclareLaunchArgument('gui', default_value='true'),
        DeclareLaunchArgument('start_rviz', default_value='true'),
        DeclareLaunchArgument(
            'map', default_value=str(package_share / 'maps' / 'm1.yaml')),
        DeclareLaunchArgument(
            'world',
            default_value=str(gazebo_share / 'world' / 'multiroom.world')),
        DeclareLaunchArgument('planner', default_value='orin'),


        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                str(gazebo_share / 'launch' / 'gazebo.launch.py')),
            condition=IfCondition(start_gazebo),
            launch_arguments={
                'world': world,
                'gui': gui,
                'rviz': 'false',
                'use_sim_time': use_sim_time,
            }.items(),
        ),

        Node(
            package='nav2_map_server', executable='map_server', name='map_server',
            parameters=[str(params / 'map_server.yaml'), common,
                        {'yaml_filename': map_yaml}],
            remappings=tf_remaps, output='screen'),
        Node(
            package='nav2_amcl', executable='amcl', name='amcl',
            parameters=[str(params / 'amcl.yaml'), common],
            remappings=tf_remaps, output='screen'),
        Node(
            package='nav2_lifecycle_manager', executable='lifecycle_manager',
            name='lifecycle_manager_localization', output='screen',
            parameters=[common, {'autostart': autostart},
                        {'node_names': ['map_server', 'amcl']}]),

        Node(
            package='nav2_controller', executable='controller_server',
            name='controller_server', output='screen',
            parameters=[planner_param('local_controller.yaml'),
                        planner_param('local_costmap.yaml'), common],
            remappings=tf_remaps + [('cmd_vel', 'cmd_vel_nav')]),
        Node(
            package='nav2_smoother', executable='smoother_server',
            name='smoother_server', output='screen',
            parameters=[planner_param('smoother.yaml'), common],
            remappings=tf_remaps),
        Node(
            package='nav2_planner', executable='planner_server',
            name='planner_server', output='screen',
            parameters=[planner_param('global_planner.yaml'),
                        planner_param('global_costmap.yaml'), common],
            remappings=tf_remaps),
        Node(
            package='nav2_behaviors', executable='behavior_server',
            name='behavior_server', output='screen',
            parameters=[str(params / 'behaviors.yaml'), common],
            remappings=tf_remaps),
        Node(
            package='nav2_bt_navigator', executable='bt_navigator',
            name='bt_navigator', output='screen',
            parameters=[str(params / 'bt_navigator.yaml'), common],
            remappings=tf_remaps),
        Node(
            package='nav2_waypoint_follower', executable='waypoint_follower',
            name='waypoint_follower', output='screen',
            parameters=[planner_param('waypoint_follower.yaml'), common],
            remappings=tf_remaps),
        Node(
            package='nav2_velocity_smoother', executable='velocity_smoother',
            name='velocity_smoother', output='screen',
            parameters=[planner_param('velocity_smoother.yaml'), common],
            remappings=tf_remaps + [
                ('cmd_vel', 'cmd_vel_nav'), ('cmd_vel_smoothed', 'cmd_vel')]),
        Node(
            package='nav2_lifecycle_manager', executable='lifecycle_manager',
            name='lifecycle_manager_navigation', output='screen',
            parameters=[common, {'autostart': autostart},
                        {'node_names': [
                            'controller_server', 'smoother_server',
                            'planner_server', 'behavior_server', 'bt_navigator',
                            'waypoint_follower', 'velocity_smoother']}]),

        Node(
            package='rviz2', executable='rviz2', name='nav2_rviz',
            arguments=['-d', str(package_share / 'rviz' / 'nav2.rviz')],
            parameters=[common], condition=IfCondition(start_rviz),
            output='screen'),
    ])
