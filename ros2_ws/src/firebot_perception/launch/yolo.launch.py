"""USB 웹캠 + YOLO 탐지 통합 실행.

YOLO 노드는 cv_bridge(numpy 1.x) 호환을 위해 프로젝트 전용 venv python 으로 실행한다.
ros2 launch 자체는 system python 으로 도는데, launch 오케스트레이터는 numpy/cv_bridge 를
쓰지 않으므로 문제없다. 실제 추론 프로세스만 venv python 으로 띄운다.

    ros2 launch firebot_perception yolo.launch.py
    ros2 launch firebot_perception yolo.launch.py device:=cpu model_path:=yolov5s.pt
"""
import os

from ament_index_python.packages import get_package_prefix
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node

# 이 머신의 프로젝트 전용 venv (README 의 설치 절차로 생성됨)
DEFAULT_VENV_PYTHON = '/home/fe/projects/tu-autonomous-driviing/.venv/bin/python'


def generate_launch_description():
    # colcon 이 설치한 콘솔 스크립트 경로 (shebang 은 system python 이라 직접 안 쓰고
    # venv python 으로 이 스크립트를 실행한다)
    node_script = os.path.join(
        get_package_prefix('firebot_perception'),
        'lib', 'firebot_perception', 'yolo_node')

    venv_python = LaunchConfiguration('venv_python')
    device = LaunchConfiguration('device')
    model_path = LaunchConfiguration('model_path')
    image_topic = LaunchConfiguration('image_topic')

    return LaunchDescription([
        DeclareLaunchArgument(
            'venv_python', default_value=DEFAULT_VENV_PYTHON,
            description='YOLO 노드를 실행할 venv python 절대경로'),
        DeclareLaunchArgument('device', default_value='cuda:0',
                              description="'cuda:0' 또는 'cpu'"),
        DeclareLaunchArgument('model_path', default_value='yolov5s.pt',
                              description='.pt 모델 경로 (없으면 자동 다운로드)'),
        DeclareLaunchArgument('image_topic', default_value='/image_raw'),

        # USB 웹캠 (C++ 노드 → numpy 무관, 그대로 실행)
        Node(
            package='usb_cam',
            executable='usb_cam_node_exe',
            name='usb_cam',
            output='screen',
        ),

        # YOLO 탐지 (venv python 으로 직접 실행)
        ExecuteProcess(
            cmd=[
                venv_python, node_script, '--ros-args',
                '-p', ['device:=', device],
                '-p', ['model_path:=', model_path],
                '-p', ['image_topic:=', image_topic],
                '-p', 'pub_result_img:=true',
            ],
            output='screen',
        ),
    ])
