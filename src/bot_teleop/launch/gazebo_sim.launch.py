#!/usr/bin/env python3

import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue

def generate_launch_description():
    pkg_path = get_package_share_directory('bot_teleop')
    gazebo_ros_dir = get_package_share_directory('gazebo_ros')
    
    # 1. Define paths, updating to the xacro file
    xacro_file = os.path.join(pkg_path, 'urdf', 'rover.urdf.xacro')
    world_file = os.path.join(pkg_path, 'worlds', 'depot.world')
    
    # 2. Process the xacro file to get the robot_description
    robot_description = ParameterValue(Command(['xacro ', xacro_file]), value_type=str)

    # Start Gazebo
    # In your gazebo_sim.launch.py file

    # Start Gazebo
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            os.path.join(gazebo_ros_dir, 'launch', 'gazebo.launch.py')
        ),
        launch_arguments={
            'world': world_file,
        }.items()
    )

    # Robot State Publisher
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        # 3. Pass the processed robot_description and set use_sim_time
        parameters=[{'robot_description': robot_description, 'use_sim_time': True}]
    )
    
    # Spawn the robot in Gazebo
    spawn_entity = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=[
            '-topic', 'robot_description',
            '-entity', 'mars_rover',
            '-x', '0.0',
            '-y', '0.0',
            '-z', '0.5'   
        ],
        output='screen'
    )

    return LaunchDescription([
        gazebo,
        robot_state_publisher,
        spawn_entity,
    ])