#!/usr/bin/env bash
# ============================================================
# 자율주행 스택 일괄 설치 스크립트 (A안)
# 전제: ROS 2 Humble 본체(README ①②③)는 이미 설치돼 있음.
# 이 스크립트가 하는 일 = README 의 ④ + ⑤ + ⑧:
#   ④ rosdep 초기화/업데이트
#   ⑤ Nav2 · slam_toolbox · 파이프라인 런타임 패키지 설치
#   ⑧ YOLO 인지 환경(setup_yolo.sh) 실행
# 사용법:
#   source /opt/ros/humble/setup.bash
#   ./scripts/setup_all.sh
# (워크스페이스 빌드 ⑦ 은 포함하지 않음 — 소스 준비 후 별도로 colcon build)
# ============================================================
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$SCRIPT_DIR/.."

# 0) ROS 소싱 확인
: "${ROS_DISTRO:?[에러] 먼저 'source /opt/ros/humble/setup.bash' 를 실행하세요}"
echo "==> ROS_DISTRO=$ROS_DISTRO 확인"

# ④ rosdep 초기화 (최초 1회) — 이미 되어 있으면 넘어감
echo "==> [1/3] rosdep 초기화/업데이트"
if [ ! -f /etc/ros/rosdep/sources.list.d/20-default.list ]; then
  sudo rosdep init
else
  echo "    rosdep 이미 초기화됨 — 건너뜀"
fi
rosdep update

# ⑤ 자율주행 스택 (Nav2 · SLAM · 런타임)
echo "==> [2/3] Nav2 · slam_toolbox · 파이프라인 런타임 설치"
sudo apt update
# 자율주행 뇌: Nav2(경로계획) + slam_toolbox(2D SLAM)
sudo apt install -y \
  ros-humble-navigation2 \
  ros-humble-nav2-bringup \
  ros-humble-slam-toolbox
# 구동/상태추정: ros2_control(하드웨어 IF·diff_drive_controller) + robot_localization(EKF)
sudo apt install -y \
  ros-humble-ros2-control ros-humble-ros2-controllers \
  ros-humble-robot-localization \
  ros-humble-gazebo-ros2-control
# 파이프라인 런타임: 카메라 / 브리지 / 안전 mux / 텔레옵 / 로봇모델 / 시뮬
sudo apt install -y \
  ros-humble-usb-cam ros-humble-cv-bridge ros-humble-vision-msgs \
  ros-humble-image-transport ros-humble-compressed-image-transport \
  ros-humble-twist-mux ros-humble-teleop-twist-keyboard \
  ros-humble-robot-state-publisher ros-humble-xacro ros-humble-gazebo-ros

# ⑧ YOLO 인지 환경
echo "==> [3/3] YOLO 인지 환경(setup_yolo.sh) 실행"
"$SCRIPT_DIR/setup_yolo.sh"

echo
echo "==> 완료. 설치 확인:"
echo "    ros2 pkg list | grep -E 'nav2|slam_toolbox|usb_cam|twist_mux'"
echo "==> 다음: 워크스페이스 빌드(README ⑦)"
echo "    cd ~/ros2_ws && rosdep install --from-paths src --ignore-src -r -y && colcon build --symlink-install"
