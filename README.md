# tu-autonomous-driviing

## ros2 repo

sudo apt install software-properties-common
sudo add-apt-repository universe
sudo apt update && sudo apt install curl -y
export ROS_APT_SOURCE_VERSION=$(curl -s https://api.github.com/repos/ros-infrastructure/ros-apt-source/releases/latest | grep -F "tag_name" | awk -F\" '{print $4}')
curl -L -o /tmp/ros2-apt-source.deb "https://github.com/ros-infrastructure/ros-apt-source/releases/download/${ROS_APT_SOURCE_VERSION}/ros2-apt-source_${ROS_APT_SOURCE_VERSION}.$(. /etc/os-release && echo $UBUNTU_CODENAME)_all.deb"
sudo apt install /tmp/ros2-apt-source.deb


## ros2 install

sudo apt update
sudo apt install ros-humble-desktop
sudo apt install ros-dev-tools

## other packages

sudo apt update && sudo apt install -y build-essential cmake git libbullet-dev python3-colcon-common-extensions python3-flake8 python3-pip python3-pytest-cov python3-rosdep python3-setuptools python3-vcstool wget python3-argcomplete
python3 -m pip install -U flake8-blind-except flake8-builtins flake8-class-newline flake8-comprehensions flake8-deprecated flake8-docstrings flake8-import-order flake8-quotes pytest-repeat pytest-rerunfailures pytest
sudo apt install --no-install-recommends -y libasio-dev libtinyxml2-dev libcunit1-dev

## .bashrc

source /opt/ros/humble/setup.bash
source ~/ros2_ws/install/local_setup.bash
# source ~/uros_ws/install/local_setup.bash

source /usr/share/colcon_argcomplete/hook/colcon-argcomplete.bash
source /usr/share/vcstool-completion/vcs.bash
source /usr/share/colcon_cd/function/colcon_cd.sh
export _colcon_cd_root=~/ros2_ws

# argcomplete for ros2 & colcon
eval "$(register-python-argcomplete3 ros2)"
eval "$(register-python-argcomplete3 colcon)"

# export ROS_NAMESPACE=robot1

export RMW_IMPLEMENTATION=rmw_fastrtps_cpp
# export RMW_IMPLEMENTATION=rmw_connext_cpp
# export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp
# export RMW_IMPLEMENTATION=rmw_gurumdds_cpp

# export RCUTILS_CONSOLE_OUTPUT_FORMAT='[{severity} {time}] [{name}]: {message} ({function_name}() at {file_name}:{line_number})'
export RCUTILS_CONSOLE_OUTPUT_FORMAT='[{severity}]: {message}'
export RCUTILS_COLORIZED_OUTPUT=1
export RCUTILS_LOGGING_USE_STDOUT=0
export RCUTILS_LOGGING_BUFFERED_STREAM=1

alias cw='cd ~/ros2_ws'
alias cs='cd ~/ros2_ws/src'
alias ccd='colcon_cd'

alias cb='cd ~/ros2_ws && colcon build --symlink-install'
alias cbs='colcon build --symlink-install'
alias cbp='colcon build --symlink-install --packages-select'
alias cbu='colcon build --symlink-install --packages-up-to'
alias ct='colcon test'
alias ctp='colcon test --packages-select'
alias ctr='colcon test-result'

alias tl='ros2 topic list'
alias te='ros2 topic echo'
alias nl='ros2 node list'

alias killgazebo='killall -9 gazebo & killall -9 gzserver & killall -9 gzclient'

alias af='ament_flake8'
alias ac='ament_cpplint'

alias testpub='ros2 run demo_nodes_cpp talker'
alias testsub='ros2 run demo_nodes_cpp listener'
alias testpubimg='ros2 run image_tools cam2image'
alias testsubimg='ros2 run image_tools showimage'

alias di='rosdep install --from-paths src -y --ignore-src --os=ubuntu:jammy'

# export ROS_DOMAIN_ID=7
# export ROS_LOCALHOST_ONLY=1

## YOLO 자율주행 (USB 웹캠 + yolov5_ros2 재사용)

`~/ros2_ws`에 이미 설치된 `yolov5_ros2` 패키지를 그대로 재사용한다.
이 노드는 `ultralytics`가 아니라 `yolov5` pip 패키지(`from yolov5 import YOLOv5`)를 사용하고,
커스텀 `interfaces` 메시지 패키지에 의존한다.

> **왜 venv 인가**: 이 머신 전역(`~/.local`)에는 numpy 2.x 가 깔려 있는데,
> ROS Humble 의 `cv_bridge` 는 numpy 1.x ABI 로 빌드돼 있어 그대로 쓰면
> `_ARRAY_API not found` 로 노드가 죽는다. 전역 numpy 를 내리면 vllm 등 다른 작업이
>깨질 수 있으므로, **numpy 1.26 + torch + yolov5 를 담은 프로젝트 전용 venv(`.venv/`)**
> 를 만들어 격리한다. (검증 완료: 웹캠→YOLO(GPU)→`/yolo_result` ~22Hz 동작 확인)

### 1. 프로젝트 전용 venv 생성 + 패키지 설치 (최초 1회)

```bash
# python3-venv(ensurepip) 없이도 되도록 virtualenv 사용
python3 -m pip install --user virtualenv

# ~/.local(numpy2) 를 격리하려면 --system-site-packages 를 쓰지 않는다
python3 -m virtualenv .venv

# numpy 는 반드시 1.x 로 고정. yolov5 가 torch 를 함께 끌어온다.
.venv/bin/python -m pip install "numpy<2" yolov5 opencv-python pyyaml
# yolov5 7.x 가 pkg_resources 를 쓰므로 setuptools 는 81 미만으로
.venv/bin/python -m pip install "setuptools<81"
```

ROS 패키지(`cv_bridge`, `rclpy`, `yolov5_ros2`, `interfaces`, `usb_cam`)는 venv 밖
`setup.bash` 의 PYTHONPATH 로 접근하므로 venv 에 넣지 않는다. 실행 전 항상 source:

```bash
source /opt/ros/humble/setup.bash
source ~/ros2_ws/install/setup.bash
# USB 웹캠 드라이버가 없으면: sudo apt install -y ros-humble-usb-cam
```

### 2. USB 웹캠 실행

```bash
# /image_raw 토픽으로 카메라 프레임 발행 (기본 장치 /dev/video0)
ros2 run usb_cam usb_cam_node_exe
```

### 3. YOLO 탐지 노드 실행 (venv python 으로 직접 실행)

`ros2 run` 은 설치 스크립트의 shebang(`/usr/bin/python3`) 을 쓰므로 venv 가 무시된다.
따라서 **venv 의 python 으로 설치된 스크립트를 직접 실행**한다.

```bash
TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD=1 \
.venv/bin/python \
  ~/ros2_ws/install/yolov5_ros2/lib/yolov5_ros2/yolo_detect \
  --ros-args \
  -p device:=cuda:0 \
  -p model:=yolov5s \
  -p image_topic:=/image_raw \
  -p pub_result_img:=true
```

- `TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD=1`: torch 2.6+ 는 `torch.load` 기본이
  `weights_only=True` 라 구형 `.pt` 로딩이 막힌다. 신뢰된 로컬 모델이므로 해제한다.
- `device`: `cuda:0`(GPU) 또는 `cpu`. **`cuda` 나 정수 `0` 은 안 됨**
  (`cuda` 는 select_device 가 거부, `0` 은 ROS 가 INTEGER 로 파싱해 STRING 파라미터와 충돌).
- `model`: `~/ros2_ws/src/yolov5_ros2/config/` 안의 `.pt` 파일 이름(확장자 제외)
  - 사용 가능: `yolov5s`, `best`, `garbage_classification`, `traffic_signs_640s_7_0`
- 이미지가 들어오면 별도 서비스 호출 없이 바로 추론한다.

### 4. 결과 확인

```bash
ros2 topic hz /yolo_result          # 추론 FPS (GPU 기준 ~22Hz)
ros2 topic echo /yolo_result --once # vision_msgs/Detection2DArray (탐지 결과)
ros2 run rqt_image_view rqt_image_view /result_img   # 바운딩박스 오버레이 영상
```

발행 토픽:
- `/yolo_result` : `vision_msgs/msg/Detection2DArray`
- `/result_img`  : `sensor_msgs/msg/Image` (`pub_result_img:=true` 일 때)
- `/yolov5_ros2/object_detect` : `interfaces/msg/ObjectsInfo`

> 참고: 모델 가중치(`*.pt`)와 `build/ install/ log/`, `.venv/` 는 커밋하지 않는다.
> 제어 명령(`cmd_vel` 등)과 연동하는 자율주행 로직은 시뮬레이션에서 먼저 검증 후 실차에 적용한다.