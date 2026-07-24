"""firebot을 Gazebo Classic에 스폰해 시뮬 주행하는 런치.

    ros2 launch firebot_description gazebo.launch.py            # 헤드리스(원격 기본)
    ros2 launch firebot_description gazebo.launch.py gui:=true  # gzclient GUI(화면 있을 때)

주행: 다른 터미널에서
    ros2 topic pub /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.3}}"
검증: /odom 이 변하면 이동, /tf 에 odom->base_footprint 가 흐른다.
"""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, IncludeLaunchDescription
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import Command, LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare


def generate_launch_description():
    pkg_share = FindPackageShare('firebot_description')
    gazebo_ros = FindPackageShare('gazebo_ros')

    xacro_file = PathJoinSubstitution([pkg_share, 'urdf', 'firebot.urdf.xacro'])
    robot_description = ParameterValue(Command(['xacro ', xacro_file]), value_type=str)

    gui = LaunchConfiguration('gui')

    # gazebo_ros의 gazebo.launch.py(gzserver + 선택적 gzclient)를 포함.
    gazebo = IncludeLaunchDescription(
        PythonLaunchDescriptionSource(
            PathJoinSubstitution([gazebo_ros, 'launch', 'gazebo.launch.py'])
        ),
        launch_arguments={'gui': gui}.items(),
    )

    # 시뮬 시간(use_sim_time) 사용 — TF 타임스탬프를 gazebo /clock에 맞춘다.
    robot_state_publisher = Node(
        package='robot_state_publisher',
        executable='robot_state_publisher',
        parameters=[{'robot_description': robot_description, 'use_sim_time': True}],
    )

    # /robot_description 토픽을 읽어 gazebo에 로봇을 스폰. z를 살짝 띄워 안착.
    spawn_entity = Node(
        package='gazebo_ros',
        executable='spawn_entity.py',
        arguments=['-topic', 'robot_description', '-entity', 'firebot', '-z', '0.05'],
        output='screen',
    )

    return LaunchDescription([
        DeclareLaunchArgument(
            'gui', default_value='false',
            description='Gazebo GUI(gzclient) 사용 여부. 원격/헤드리스면 false.',
        ),
        gazebo,
        robot_state_publisher,
        spawn_entity,
    ])
