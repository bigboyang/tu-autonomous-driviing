"""firebot URDF 뷰잉 런치. 공통 데이터 노드는 항상 띄우고,
viewer 인자로 뷰어(Foxglove/rviz)만 갈아끼운다.

    ros2 launch firebot_description display.launch.py                 # 기본: foxglove (원격)
    ros2 launch firebot_description display.launch.py viewer:=rviz    # rviz  (host 화면)
    ros2 launch firebot_description display.launch.py viewer:=none    # 뷰어 없이 데이터만

Foxglove: 실행 후 Foxglove Studio에서 Open connection -> ws://<host-ip>:8765
"""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import LaunchConfigurationEquals
from launch.substitutions import Command, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    pkg_share = FindPackageShare('firebot_description')
    xacro_file = PathJoinSubstitution([pkg_share, 'urdf', 'firebot.urdf.xacro'])
    rviz_config = PathJoinSubstitution([pkg_share, 'rviz', 'firebot.rviz'])

    viewer = LaunchConfiguration('viewer')

    # xacro를 실행해 URDF 텍스트를 만든다. 'xacro ' 뒤 공백과 value_type=str 둘 다 필수.
    robot_description = ParameterValue(Command(['xacro ', xacro_file]), value_type=str)

    return LaunchDescription([
        DeclareLaunchArgument(
            'viewer',
            default_value='foxglove',
            choices=['foxglove', 'rviz', 'none'],
            description='시각화 대상: foxglove(원격 websocket) | rviz(host 화면) | none(데이터만)',
        ),

        # ===== 공통: 데이터 층 (뷰어와 무관하게 항상 실행) =====
        Node(
            package='robot_state_publisher',
            executable='robot_state_publisher',
            parameters=[{'robot_description': robot_description}],
        ),
        # non-gui: joint가 생기면 기본값을 /joint_states로 퍼블리시(현재는 no-op).
        # rviz에서 joint 슬라이더가 필요하면 joint_state_publisher_gui로 교체
        # (그 경우 package.xml에 joint_state_publisher_gui 의존성 추가).
        Node(
            package='joint_state_publisher',
            executable='joint_state_publisher',
        ),
        # 단일 링크(base_link) URDF는 TF가 비어 뷰어가 모델 놓을 프레임이 없다.
        # 앵커용 world->base_link 정적 변환을 발행한다.
        # (실제 주행에서 odom->base_link 등이 TF를 채우면 이 뷰어 전용 노드는 뺀다.)
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            arguments=['--frame-id', 'world', '--child-frame-id', 'base_link'],
        ),

        # ===== 뷰어: viewer 인자로 택일 =====
        Node(
            package='foxglove_bridge',
            executable='foxglove_bridge',
            parameters=[{'port': 8765}],
            condition=LaunchConfigurationEquals('viewer', 'foxglove'),
        ),
        Node(
            package='rviz2',
            executable='rviz2',
            arguments=['-d', rviz_config],
            condition=LaunchConfigurationEquals('viewer', 'rviz'),
        ),
    ])
