"""Launch the omnidirectional robot in Gazebo Classic for ROS 2."""

from pathlib import Path

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.conditions import IfCondition
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    package_share = Path(get_package_share_directory('omni_gazebo'))
    gazebo_share = Path(get_package_share_directory('gazebo_ros'))

    world = LaunchConfiguration('world')
    gui = LaunchConfiguration('gui')
    paused = LaunchConfiguration('paused')
    rviz = LaunchConfiguration('rviz')
    use_sim_time = LaunchConfiguration('use_sim_time')
    robot_description = ParameterValue(
        Command(['xacro ', str(package_share / 'urdf' / 'omni_robot.xacro')]),
        value_type=str,
    )

    return LaunchDescription([
        DeclareLaunchArgument(
            'world', default_value=str(package_share / 'world' / 'multiroom.world')),
        DeclareLaunchArgument('gui', default_value='true'),
        DeclareLaunchArgument('paused', default_value='false'),
        DeclareLaunchArgument('rviz', default_value='true'),
        DeclareLaunchArgument('use_sim_time', default_value='true'),
        IncludeLaunchDescription(
            PythonLaunchDescriptionSource(
                str(gazebo_share / 'launch' / 'gazebo.launch.py')),
            launch_arguments={
                'world': world,
                'gui': gui,
                'pause': paused,
            }.items(),
        ),
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            parameters=[{
                'robot_description': robot_description,
                'use_sim_time': use_sim_time,
            }],
            output='screen',
        ),
        Node(
            package='gazebo_ros',
            executable='spawn_entity.py',
            arguments=[
                '-topic', 'robot_description',
                '-entity', 'omni_robot',
                '-x', '0.0', '-y', '0.0', '-z', '0.08',
            ],
            output='screen',
        ),
        Node(
            package='omni_gazebo',
            executable='cmd_vel_timeout.py',
            parameters=[{'use_sim_time': use_sim_time, 'timeout': 0.22}],
            output='screen',
        ),
        Node(
            package='rviz2',
            executable='rviz2',
            arguments=['-d', str(package_share / 'config' / 'rviz_config.rviz')],
            parameters=[{'use_sim_time': use_sim_time}],
            condition=IfCondition(rviz),
            output='screen',
        ),
    ])
