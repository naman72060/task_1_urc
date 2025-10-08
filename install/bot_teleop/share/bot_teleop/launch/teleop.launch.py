from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='teleop_twist_keyboard',
            executable='teleop_twist_keyboard',
            name='teleop_twist_keyboard',
            output='screen',
        ),

        # forward kinematics node
        Node(
            package='bot_teleop',
            executable='forward_kinematics.py',
            name='forward_kinematics',
            output='screen',
            parameters=[{
                'wheel_separation': 0.4,
                'wheel_radius': 0.1
            }]
        )
    ])
