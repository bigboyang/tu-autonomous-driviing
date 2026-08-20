# URDF 요구사항 · 작업 · 이슈 로그

`firebot_description` 패키지의 로봇 모델(URDF/xacro) 작업을 추적하는 문서.
이 파일은 **결정·미정·이슈**만 관리한다.

- 대상 패키지: `ros2_ws/src/firebot_description`

---

## 1. 로봇 요구사항

### 확정된 것
| 항목 | 값 | 비고 |
|---|---|---|
| 구동 방식 | 궤도(track), 차동 조향 | 스키드 스티어 |
| 총 중량 | 약 30 kg | 중형 |
| 자율주행 스택 | ROS2 Humble + Nav2 + SLAM | |
| 인지 | YOLO 기반 사람 탐지 | 소방 현장 |
| 시뮬레이터 | Gazebo | |

### 미정 (URDF 수치에 직접 영향 — CAD 확정 시 교체)
| 항목 | 현재 임시값 | 확정 담당 | 상태 |
|---|---|---|---|
| 본체 크기 (L×W×H) | 0.70 × 0.50 × 0.30 m | 기계 | ⬜ |
| 궤도 크기 (L×W×H) | 0.60 × 0.15 × 0.20 m | 기계 | ⬜ |
| 궤도 중심 간 거리 (track separation) | 0.50 m | 기계 | ⬜ |
| 스프로킷 반경 (= 등가 바퀴 반경) | 0.10 m | 기계 | ⬜ |
| 질량 배분 (본체/궤도 각각) | 20 / 5 / 5 kg | 기계 | ⬜ |
| 무게중심(CoM) 위치 | 본체 기하 중심 가정 | 기계 | ⬜ |
| LiDAR 장착 위치·모델 | 미정 | 임베디드 | ⬜ |
| 카메라 장착 위치 | 미정 (C920 후보) | 임베디드 | ⬜ |
| IMU 장착 위치 | 미정 | 임베디드 | ⬜ |

> ⚠️ 위 임시값은 **RViz에서 형태를 확인하기 위한 자리표시자**다.
> Gazebo 물리 검증이나 Nav2 footprint 튜닝에 그대로 쓰면 안 된다.

### 향후 확장 (지금은 만들지 않음)
- 투척형 소화기 발사 모듈 — 자율주행 완성 후 별도 링크/조인트로 추가.
  URDF는 `base_link` 아래에 마운트 링크 하나를 추가하는 형태로 확장 가능하게 설계해 둔다.

---

## 2. 설계 결정

- **궤도는 URDF에 "궤도"로 표현할 수 없다.** URDF/SDF에 연속 벨트 프리미티브가 없으므로,
  각 궤도를 하나의 등가 바퀴(`continuous` 조인트)로 모델링하고 차동구동으로 제어한다.
- **xacro를 처음부터 사용한다.** 순수 URDF는 좌/우 궤도 정의가 통째로 중복되고,
  치수가 확정되면 여러 곳을 손으로 고쳐야 한다.
- **좌표계는 REP-103 준수.** x 전방, y 좌측, z 상방. 단위는 m, rad, kg.
- **프레임 이름은 REP-105 준수.** `map` → `odom` → `base_footprint` → `base_link` → 센서 프레임.

---

## 3. 작업 단계

- [0] 1. `firebot_description/urdf/firebot.urdf.xacro` — `base_link` 박스 하나만
- [0] 2. `display.launch.py` + RViz로 눈으로 확인
- [0] 3. `base_footprint` 추가, TF 트리 확인 (`ros2 run tf2_tools view_frames`)
- [0] 4. 좌/우 궤도 링크 + `continuous` 조인트 (xacro 매크로로 좌우 공통화)
- [0] 5. `inertial` 채우기 (30kg 배분, 박스 관성 모멘트)
- [0] 6. 센서 링크(LiDAR/카메라/IMU) `fixed` 조인트로 부착
- [0] 6.5. 센서 Gazebo 플러그인 연결(ray/camera/imu) → `/scan`·`/camera/image_raw`·`/imu` 발행.
  열화상은 Gazebo Classic에 대응 센서 타입이 없어 제외(TF 자리만 유지)
- [0] 7. Gazebo 플러그인(`diff_drive`) 연결 → 시뮬 주행. 헤드리스 검증: `/cmd_vel`(0.3 m/s, 4s)로 `/odom` x 0→1.22 m, `odom→base_footprint` TF 발행 확인
- [ ] 8. CAD 확정 후 임시 치수 일괄 교체 + 재검증

각 단계 완료 기준: `check_urdf`로 파싱 통과 + RViz에서 형상/TF 확인.

---

## 4. 이슈 로그

| # | 날짜 | 내용 | 상태 |
|---|---|---|---|
| 1 | 2026-07-20 | 기구 CAD 미확정 → URDF 치수 전부 임시값. CAD 나오면 일괄 교체 필요 | 🟡 열림 |
| 2 | 2026-07-20 | 궤도 로봇의 스키드 스티어는 제자리 회전 시 미끄러짐이 커서 오도메트리 오차가 큼. 시뮬-실차 차이 검증 필요 | 🟡 열림 |
| 3 | 2026-07-24 | `build/`·`install/`에 옛 레이아웃의 유령 패키지(`lidar`, `rgb_camera`)가 남아 gzserver `GazeboRosPaths` 스캔을 깨뜨림 → `ros2 launch ... gazebo` 실패. `rm -rf build install log && colcon build`로 정리 완료, 정상 소싱으로 재현 안 됨 확인 | 🟢 닫힘 |
| 4 | 2026-08-20 | `gazebo_ros`의 `GazeboRosPaths`가 `GAZEBO_RESOURCE_PATH`를 기본값(`/usr/share/gazebo-11`)에 덧붙이지 않고 **덮어씀**. ament 인덱스에 잡히는 무관한 서드파티 패키지(`gazebo_planar_move_plugin`) 하나가 기본 경로를 밀어내면 OGRE가 `media/materials`를 못 찾아 렌더링이 죽고 **카메라 센서만 에러 없이 사라진다**(라이다는 레이캐스팅이라 멀쩡해 원인 파악이 어렵다). `gazebo.launch.py`에 `SetEnvironmentVariable`로 기본 경로를 다시 붙여 우회함 — 단 `gazebo` include보다 **먼저** 배치해야 한다. 이슈 #3과 같은 `GazeboRosPaths` 계열 함정이며, 새 gazebo 런치 파일을 추가하면 그 파일에서 재발한다 | 🟡 열림 |

---

## 5. 검증 명령어

```bash
# 빌드
colcon build --packages-select firebot_description
source install/setup.bash

# URDF 문법·트리 검사 (xacro → urdf 변환 후)
xacro ros2_ws/src/firebot_description/urdf/firebot.urdf.xacro > /tmp/firebot.urdf
check_urdf /tmp/firebot.urdf

# RViz 시각화
ros2 launch firebot_description display.launch.py

# TF 트리 확인
ros2 run tf2_tools view_frames
```
