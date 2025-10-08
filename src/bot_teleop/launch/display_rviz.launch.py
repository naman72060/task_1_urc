import os
from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.substitutions import Command
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue

def generate_launch_description():
    # 1. Update the filename to your xacro file
    urdf_file_name = 'rover.urdf.xacro' # Or your specific xacro file name

    urdf_path = os.path.join(
        get_package_share_directory('bot_teleop'),
        'urdf',
        urdf_file_name
    )

    # 2. Process the xacro file to generate the URDF
    # The 'Command' substitution will run 'xacro <path_to_xacro_file>'
    # and the output is used as the robot_description
    robot_description = ParameterValue(Command(['xacro ', urdf_path]), value_type=str)

    robot_state_publisher_node = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        name='robot_state_publisher',
        output='screen',
        # 3. Pass the processed URDF to the node
        parameters=[{'robot_description': robot_description}]
    )

    joint_state_publisher_gui_node = Node(
        package='joint_state_publisher_gui',
        executable='joint_state_publisher_gui',
        name='joint_state_publisher_gui'
    )

    rviz_node = Node(
        package='rviz2',
        executable='rviz2',
        name='rviz2',
        output='screen',
    )

    return LaunchDescription([
        robot_state_publisher_node,
        joint_state_publisher_gui_node,
        rviz_node
    ])