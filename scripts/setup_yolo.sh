#!/usr/bin/env bash
# ============================================================
# YOLO 인지 스택 표준 설치 스크립트 (재현용)
# 어느 머신에서든 동일한, 검증된 환경을 만든다.
#   - .venv 사용
#   - numpy 1.26.4 고정 (ROS Humble cv_bridge 의 numpy 1.x ABI 와 호환되는 조합)
# 사용법:
#   source /opt/ros/humble/setup.bash
#   ./scripts/setup_yolo.sh
# ============================================================
set -euo pipefail

# 프로젝트 루트로 이동 (스크립트 위치 기준)
cd "$(dirname "$0")/.."

# 0) ROS 소싱 확인
: "${ROS_DISTRO:?[에러] 먼저 'source /opt/ros/humble/setup.bash' 를 실행하세요}"
echo "[1/4] ROS_DISTRO=$ROS_DISTRO 확인"

# 1) ROS 런타임 의존성 (apt) — 카메라 / 브리지 / 메시지
echo "[2/4] ROS 런타임 패키지 설치 (sudo)"
sudo apt update
sudo apt install -y \
  ros-humble-usb-cam \
  ros-humble-cv-bridge \
  ros-humble-vision-msgs \
  python3-virtualenv

# 2) 격리 venv 생성 (host numpy 오염 차단: --system-site-packages 미사용)
if [ ! -d .venv ]; then
  echo "[3/4] .venv 생성"
  python3 -m virtualenv .venv
else
  echo "[3/4] .venv 이미 존재 — 재사용"
fi

# 3) 검증된 버전 고정 설치
#    numpy 1.26.4 가 핵심(ROS cv_bridge 와 맞는 유일 조합).
#    torch 는 머신 CUDA 에 맞는 기본 휠로 자동 설치된다 (CPU 전용이면 CPU 휠).
echo "[4/4] 파이썬 의존성 설치"
.venv/bin/python -m pip install --upgrade pip
.venv/bin/python -m pip install \
  "numpy==1.26.4" \
  "yolov5==7.0.14" \
  "ultralytics==8.4.90" \
  "opencv-python==4.11.0.86" \
  "setuptools<81" \
  torch \
  pyyaml

# 4) 검증 출력
.venv/bin/python - <<'PY'
import numpy, torch
print(f"[OK] numpy={numpy.__version__}  torch={torch.__version__}  CUDA={torch.cuda.is_available()}")
PY

echo
echo "완료. YOLO venv(.venv) 준비됨."
echo "주의: YOLO ROS 노드(yolov5_ros2)는 별도 패키지다. ros2_ws/src 에 없으면 먼저 배치해야 한다."
