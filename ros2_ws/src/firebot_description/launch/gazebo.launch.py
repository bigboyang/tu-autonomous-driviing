"""firebot을 Gazebo Classic에 스폰해 시뮬 주행하는 런치.

    ros2 launch firebot_description gazebo.launch.py            # 헤드리스(원격 기본)
    ros2 launch firebot_description gazebo.launch.py gui:=true  # gzclient GUI(화면 있을 때)

주행: 다른 터미널에서
    ros2 topic pub /cmd_vel geometry_msgs/msg/Twist "{linear: {x: 0.3}}"
검증: /odom 이 변하면 이동, /tf 에 odom->base_footprint 가 흐른다.
"""

from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    IncludeLaunchDescription,
    SetEnvironmentVariable,
)
from launch.launch_description_sources import PythonLaunchDescriptionSource
from launch.substitutions import (
    Command,
    EnvironmentVariable,
    LaunchConfiguration,
    PathJoinSubstitution,
)
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue
from launch_ros.substitutions import FindPackageShare

# Gazebo Classic 11의 기본 리소스 경로(OGRE media/materials가 여기 있다).
GAZEBO_MEDIA_PATH = '/usr/share/gazebo-11'


def generate_launch_description():
    pkg_share = FindPackageShare('firebot_description')
    gazebo_ros = FindPackageShare('gazebo_ros')

    xacro_file = PathJoinSubstitution([pkg_share, 'urdf', 'firebot.urdf.xacro'])
    robot_description = ParameterValue(Command(['xacro ', xacro_file]), value_type=str)

    gui = LaunchConfiguration('gui')

    # gazebo_ros의 GazeboRosPaths가 ament 인덱스를 훑어 GAZEBO_RESOURCE_PATH를
    # 만드는데, 기본값(/usr/share/gazebo-11)에 덧붙이지 않고 통째로 덮어쓴다.
    # 그러면 OGRE가 media/materials를 못 찾아 렌더링 엔진이 죽고,
    # 카메라 센서가 에러 없이 조용히 사라진다(라이다는 레이캐스팅이라 멀쩡).
    # 기본 경로를 앞에 다시 붙여 준다. 이슈 #3과 같은 GazeboRosPaths 문제.
    gazebo_resource_path = SetEnvironmentVariable(
        name='GAZEBO_RESOURCE_PATH',
        value=[
            GAZEBO_MEDIA_PATH, ':',
            EnvironmentVariable('GAZEBO_RESOURCE_PATH', default_value=''),
        ],
    )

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
        gazebo_resource_path,  # gazebo include보다 먼저 — gzserver 기동 전에 걸어야 한다
        gazebo,
        robot_state_publisher,
        spawn_entity,
    ])
