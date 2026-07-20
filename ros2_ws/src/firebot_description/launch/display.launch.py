"""RViz에서 firebot 모델을 확인하는 런치 파일.

    ros2 launch firebot_description display.launch.py
"""

from launch import LaunchDescription
from launch.substitutions import Command, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    pkg_share = FindPackageShare('firebot_description')

    xacro_file = PathJoinSubstitution([pkg_share, 'urdf', 'firebot.urdf.xacro'])
    rviz_config = PathJoinSubstitution([pkg_share, 'rviz', 'firebot.rviz'])

    # xacro를 실행해 URDF 텍스트를 만든다. 'xacro ' 뒤 공백과 value_type=str 둘 다 필수.
    robot_description = ParameterValue(
        Command(['xacro ', xacro_file]),
        value_type=str,
    )

    return LaunchDescription([
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            parameters=[{'robot_description': robot_description}],
        ),
        Node(
            package='joint_state_publisher_gui',
            executable='joint_state_publisher_gui',
        ),
        Node(
            package='rviz2',
            executable='rviz2',
            arguments=['-d', rviz_config],
        ),
    ])
