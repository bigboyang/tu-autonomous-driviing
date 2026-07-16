# tu-autonomous-driviing

ROS2(Humble) 기반 YOLO 자율주행 프로젝트. **이 문서는 설치 가이드다.**

## 환경 (이 버전에 맞춘다)

| 항목 | 버전 |
|------|------|
| OS | Ubuntu 22.04.5 LTS (jammy) |
| ROS 2 | Humble (`ros-humble-desktop`) |
| Python | 3.10.x (시스템 기본) |
| 빌드 | colcon + ament |

## 설치 순서

**⓪ 저장소·워크스페이스 연결 → ① ROS2 apt source → ② ROS Humble → ③ 빌드 도구 → ④ rosdep → ⑤ 자율주행 스택(Nav2·SLAM) → ⑥ 셸 설정 → ⑦ 워크스페이스 빌드 → ⑧ YOLO 인지 환경**

> **빠른 설치**: ROS 본체(①②③)를 설치하고 `source /opt/ros/humble/setup.bash` 를 한 뒤에는,
> `./scripts/setup_all.sh` 한 번으로 **④ rosdep + ⑤ Nav2·SLAM·런타임 + ⑧ YOLO 환경**이 한꺼번에 설치된다.
> (⑥ 셸 설정과 ⑦ 워크스페이스 빌드는 아래를 따라 별도로 진행.)
> 아래 ①~⑧ 은 각 단계를 수동으로 풀어 쓴 것이다.

## ⓪ 저장소 받기 & 워크스페이스 연결 (최초 1회)

```bash
# 원하는 위치에 클론
git clone https://github.com/bigboyang/tu-autonomous-driviing.git
cd tu-autonomous-driviing

# colcon 워크스페이스는 저장소 안의 ros2_ws/ 다.
# 아래 문서·.bashrc·스크립트가 ~/ros2_ws 를 가정하므로 심링크로 연결한다.
# (이미 ~/ros2_ws 가 있으면 먼저 정리하거나 다른 이름을 쓴다.)
ln -s "$(pwd)/ros2_ws" ~/ros2_ws
```

> 이후 모든 설치 명령은 **이 저장소 루트(`tu-autonomous-driviing/`)에서 실행**한다.
> `./scripts/*.sh` 는 자기 위치를 기준으로 동작하므로 어디서 호출해도 되지만, 루트에서 실행하길 권장한다.

## ① ROS2 apt source 등록

```bash
sudo apt install software-properties-common
sudo add-apt-repository universe
sudo apt update && sudo apt install curl -y
export ROS_APT_SOURCE_VERSION=$(curl -s https://api.github.com/repos/ros-infrastructure/ros-apt-source/releases/latest | grep -F "tag_name" | awk -F\" '{print $4}')
curl -L -o /tmp/ros2-apt-source.deb "https://github.com/ros-infrastructure/ros-apt-source/releases/download/${ROS_APT_SOURCE_VERSION}/ros2-apt-source_${ROS_APT_SOURCE_VERSION}.$(. /etc/os-release && echo $UBUNTU_CODENAME)_all.deb"
sudo apt install /tmp/ros2-apt-source.deb
```

## ② ROS 2 Humble 설치

```bash
sudo apt update
sudo apt install -y ros-humble-desktop ros-dev-tools
```

## ③ 빌드 도구 & 기타 패키지

```bash
sudo apt update && sudo apt install -y build-essential cmake git libbullet-dev python3-colcon-common-extensions python3-flake8 python3-pip python3-pytest-cov python3-rosdep python3-setuptools python3-vcstool wget python3-argcomplete
python3 -m pip install -U flake8-blind-except flake8-builtins flake8-class-newline flake8-comprehensions flake8-deprecated flake8-docstrings flake8-import-order flake8-quotes pytest-repeat pytest-rerunfailures pytest
sudo apt install --no-install-recommends -y libasio-dev libtinyxml2-dev libcunit1-dev
```

## ④ rosdep 초기화 (최초 1회)

워크스페이스 패키지 의존성을 자동 해결하려면 rosdep 을 먼저 초기화한다.

```bash
sudo rosdep init      # 이미 되어 있으면 "already exists" 메시지는 무시
rosdep update
```

## ⑤ 자율주행 스택 (Nav2 · SLAM · 파이프라인 런타임)

`ros-humble-desktop` 에는 Nav2·SLAM 이 포함되지 않으므로 별도로 설치한다.
아래는 현재 개발 머신에 설치된 것과 동일한 구성이다.

```bash
# 자율주행 뇌: Nav2(경로계획) + slam_toolbox(2D SLAM)
sudo apt install -y ros-humble-navigation2 ros-humble-nav2-bringup ros-humble-slam-toolbox

# 구동/상태추정: ros2_control(하드웨어 IF·diff_drive_controller) + robot_localization(EKF)
sudo apt install -y \
  ros-humble-ros2-control ros-humble-ros2-controllers \
  ros-humble-robot-localization ros-humble-gazebo-ros2-control

# 파이프라인 런타임: 카메라 / 브리지 / 안전 mux / 텔레옵 / 로봇모델 / 시뮬
sudo apt install -y \
  ros-humble-usb-cam ros-humble-cv-bridge ros-humble-vision-msgs \
  ros-humble-image-transport ros-humble-compressed-image-transport \
  ros-humble-twist-mux ros-humble-teleop-twist-keyboard \
  ros-humble-robot-state-publisher ros-humble-xacro ros-humble-gazebo-ros
```

설치 확인:

```bash
ros2 pkg list | grep -E 'nav2|slam_toolbox|usb_cam|twist_mux'
```

## ⑥ 셸 설정 (`~/.bashrc` 에 추가)

```bash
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
```

> 편집 후 `source ~/.bashrc` 또는 새 터미널로 반영한다.

## ⑦ 워크스페이스 빌드 (최초 및 소스 변경 시)

```bash
cd ~/ros2_ws
# 워크스페이스 패키지들의 의존성 자동 설치 (package.xml 기반)
rosdep install --from-paths src --ignore-src -r -y
colcon build --symlink-install
source install/setup.bash
```

## ⑧ YOLO 인지 환경 설치

머신마다 전역 numpy 버전 등 환경이 달라 문제가 생길 수 있으므로,
**검증된 버전을 고정한 격리 venv** 를 만드는 스크립트를 실행한다. 프로젝트 루트에서:

```bash
source /opt/ros/humble/setup.bash   # ROS 먼저 소싱
./scripts/setup_yolo.sh             # numpy1 고정 격리 venv + YOLO 의존성 설치
```

스크립트가 하는 일:
- ROS 런타임 apt 패키지(`usb_cam`, `cv_bridge`, `vision_msgs`) 설치
- host 전역 numpy 와 무관한 `.venv` 생성(`--system-site-packages` 미사용 → 격리)
- 검증 조합 고정 설치: `numpy==1.26.4`, `yolov5==7.0.14`, `ultralytics==8.4.90`, `opencv-python==4.11.0.86`, `setuptools<81`, `torch`
- 여러 번 실행해도 안전(idempotent)

> **핵심**: numpy 를 `1.26.4` 로 고정하는 것 — ROS Humble 의 `cv_bridge`(numpy 1.x ABI)와 맞는 조합이다.
> 전역이 numpy 2.x 여도 venv 가 격리하므로 영향받지 않는다.
> ⚠️ YOLO ROS 노드(`yolov5_ros2`)는 별도 패키지다. `ros2_ws/src` 에 없으면 먼저 배치해야 한다.

---

**설치 완료.**