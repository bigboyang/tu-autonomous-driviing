"""Foxglove에서 firebot 모델을 확인하는 런치 파일.

rviz 대신 foxglove_bridge(websocket)를 띄운다. host는 데이터만 내보내고
3D 렌더링은 클라이언트(Foxglove Studio)에서 한다. 헤드리스/원격에 적합.

    ros2 launch firebot_description foxglove.launch.py

이후 Foxglove Studio에서 Open connection -> ws://<host-ip>:8765 로 접속.
"""

from launch import LaunchDescription
from launch.substitutions import Command, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    pkg_share = FindPackageShare('firebot_description')

    xacro_file = PathJoinSubstitution([pkg_share, 'urdf', 'firebot.urdf.xacro'])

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
        # GUI가 아닌 non-gui 버전: joint가 생기면 기본값을 /joint_states로 퍼블리시.
        # 현재는 non-fixed joint가 없어 사실상 no-op이지만, 원격/헤드리스에서
        # Qt 창을 띄우지 않으려고 _gui 대신 이걸 쓴다.
        Node(
            package='joint_state_publisher',
            executable='joint_state_publisher',
        ),
        # 단일 링크(base_link) URDF는 robot_state_publisher가 TF를 하나도
        # 발행하지 않아, Foxglove/rviz가 모델을 놓을 프레임이 없어 렌더가 안 된다.
        # 뷰어가 앵커로 쓸 world->base_link 정적 변환을 하나 발행한다.
        # (실제 주행에선 odom->base_link 등이 TF를 채우므로 이 뷰어 전용 노드는 뺀다.)
        Node(
            package='tf2_ros',
            executable='static_transform_publisher',
            arguments=['--frame-id', 'world', '--child-frame-id', 'base_link'],
        ),
        Node(
            package='foxglove_bridge',
            executable='foxglove_bridge',
            parameters=[{'port': 8765}],
        ),
    ])
