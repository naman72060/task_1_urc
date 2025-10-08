#!/usr/bin/env python3

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import TimerAction
from launch_ros.actions import Node

def generate_launch_description():
    pkg_path = get_package_share_directory('bot_teleop')
    controllers_file = os.path.join(pkg_path, 'config', 'controllers.yaml')

    ros2_control_node = Node(
        package='controller_manager',
        executable='ros2_control_node',
        parameters=[controllers_file],
        output='screen',
    )

    joint_state_broadcaster_spawner = Node(
        package="controller_manager",
        executable="spawner",
        arguments=["joint_state_broadcaster", "--controller-manager", "/controller_manager"],
        output="screen",
    )

    diff_drive_controller_spawner = Node(
        package="controller_manager",
        executable="spawner",
        arguments=["diff_drive_controller", "--controller-manager", "/controller_manager"],
        output="screen",
    )

    return LaunchDescription([
        TimerAction(period=5.0, actions=[ros2_control_node]),
        TimerAction(period=7.0, actions=[joint_state_broadcaster_spawner]),
        TimerAction(period=8.0, actions=[diff_drive_controller_spawner]),
    ])