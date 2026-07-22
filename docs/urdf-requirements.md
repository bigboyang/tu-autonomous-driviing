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
| 센서 4종 장착 위치·자세 | 미정 (아래 표 참고) | 기계 + 임베디드 | ⬜ |
| IMU 모델 | 미정 | 임베디드 | ⬜ |

### 센서 구성 (모델 확정)

| 센서 | 모델 | URDF 프레임 | 인터페이스 | URDF에 필요한 정보 |
|---|---|---|---|---|
| 2D LiDAR | RPLIDAR C1 (360°, 12m, IP54) | `lidar_link` | USB (UART 어댑터) | 장착 xyz, 0° 방향이 로봇 전방과 이루는 yaw |
| RGB 카메라 | Logitech C920 | `camera_link` | USB | 장착 xyz, pitch(하향각) |
| 열화상 카메라 | MLX90640 (32×24) | `thermal_link` | **I2C** | 장착 xyz, pitch, C920과의 상대 위치 |
| IMU | 미정 | `imu_link` | 미정 | 장착 xyz, 축 방향(rpy) |

> 📌 `lidar_link`·`camera_link` 등은 **REP-103 광학 규약**을 따른다.
> 카메라는 관례상 `camera_link`(x 전방) 외에 `camera_optical_frame`(z 전방, x 우측)을 따로 두며,
> 이미지 처리 노드는 optical frame을 쓴다. 이 둘을 헷갈리면 탐지 결과가 90° 돌아간 위치로 나온다.

> ⚠️ 위 임시값은 **RViz에서 형태를 확인하기 위한 자리표시자**다.
> Gazebo 물리 검증이나 Nav2 footprint 튜닝에 그대로 쓰면 안 된다.

### 향후 확장 (지금은 만들지 않음)
- 투척형 소화기 발사 모듈 — 자율주행 완성 후 별도 링크/조인트로 추가.
  URDF는 `base_link` 아래에 마운트 링크 하나를 추가하는 형태로 확장 가능하게 설계해 둔다.

---

## 2. 설계 결정

- **궤도는 URDF에 "궤도"로 표현할 수 없다.** URDF/SDF에 연속 벨트 프리미티브가 없으므로,
  각 궤도를 하나의 등가 바퀴(`continuous` 조인트)로 모델링하고 차동구동으로 제어한다.
  → 이유·대안은 Notion 학습 페이지 "궤도 로봇의 함정" 절 참고.
- **xacro를 처음부터 사용한다.** 순수 URDF는 좌/우 궤도 정의가 통째로 중복되고,
  치수가 확정되면 여러 곳을 손으로 고쳐야 한다.
- **좌표계는 REP-103 준수.** x 전방, y 좌측, z 상방. 단위는 m, rad, kg.
- **프레임 이름은 REP-105 준수.** `map` → `odom` → `base_footprint` → `base_link` → 센서 프레임.

---

## 3. 작업 단계

- [x] 1. `firebot_description/urdf/firebot.urdf.xacro` — `base_link` 박스 하나만 *(2026-07-20)*
- [x] 2. `display.launch.py` + 육안 확인 *(2026-07-22, 원격이라 RViz 대신 Foxglove로 확인. viewer 인자로 rviz/foxglove 택일)*
- [x] 3. `base_footprint` 추가, TF 트리 확인 *(2026-07-22, base_footprint→base_link z=0.15, check_urdf 통과)*
- [x] 4. 좌/우 궤도 링크 + `continuous` 조인트 (xacro 매크로로 좌우 공통화) *(2026-07-22, 등가 바퀴 실린더 radius=0.10, track_wheel 매크로로 좌우 공통)*
- [x] 5. `inertial` 채우기 (30kg 배분, 박스 관성 모멘트) *(2026-07-22, collision도 함께. 본체20+궤도5/5, box/cylinder_inertial 매크로로 수식 계산)*
- [x] 6. 센서 링크 4종(`lidar_link`/`camera_link`/`thermal_link`/`imu_link`) `fixed` 조인트로 부착 *(2026-07-22, 위치·자세는 임시값·미정)*
      - [x] 카메라 2종은 `*_optical_frame` 자식 링크까지 추가 *(REP-103, rpy=-90 0 -90 확인)*
- [ ] 7. Gazebo 플러그인(`gazebo_ros2_control` 또는 `diff_drive`) 연결 → 시뮬 주행 ← **다음 작업**
- [ ] 8. CAD 확정 후 임시 치수 일괄 교체 + 재검증

각 단계 완료 기준: `check_urdf`로 파싱 통과 + RViz에서 형상/TF 확인.

---

## 3-1. 현재 진행 상황 (2026-07-20 기준)

### 만들어진 파일

| 파일 | 상태 | 역할 |
|---|---|---|
| `urdf/firebot.urdf.xacro` | 신규 | `base_link` 박스 1개. 치수는 파일 상단 `xacro:property` 3개로 관리 |
| `launch/display.launch.py` | 신규 | `robot_state_publisher` + `joint_state_publisher_gui` + `rviz2` |
| `rviz/firebot.rviz` | 신규 | Fixed Frame을 `base_link`로 고정 (기본값 `map`이면 아무것도 안 보임) |
| `package.xml` | 수정 | `exec_depend` 4개 추가 (xacro, robot_state_publisher, joint_state_publisher_gui, rviz2) |
| `CMakeLists.txt` | 수정 | `install(DIRECTORY ...)`에 `rviz` 추가 |

### 검증 결과

| 항목 | 결과 |
|---|---|
| `colcon build --packages-select firebot_description` | ✅ 통과 (0.86s) |
| `xacro` 변환 | ✅ `${body_length}` → `0.7` 치환 확인 |
| `check_urdf` | ✅ `root Link: base_link has 0 child(ren)` |
| `ros2 launch display.launch.py` | ✅ `robot_state_publisher` 기동, `/robot_description` 발행, TF 조회 성공 |
| **RViz 육안 확인** | ⬜ **미완** — 작업 환경에 `DISPLAY`가 없어 창을 못 띄움. 데스크탑에서 직접 확인 필요 |

### 다음 세션에서 이어갈 것

1. RViz로 상자가 보이는지 육안 확인 (위 표 마지막 줄)
2. **3단계: `base_footprint` 추가** — 현재 상자 중심이 원점이라 **절반이 바닥 아래에 묻혀 있다.**
   `base_footprint`(z=0, 바닥 투영점)를 부모로 두고 `base_link`를 `body_height/2`만큼 띄우면 해결된다.
3. 커밋 아직 안 함. 브랜치 `feat/urdf-robot-description`에 워킹 트리 상태로만 존재.

### 지금 URDF 구조

```
base_footprint            (순수 프레임, z=0 바닥 투영점 · TF 루트)
└─ base_link  (fixed, z+0.15)          (0.7 × 0.5 × 0.3 박스)
   ├─ left_track_link  (continuous, y+0.25, z-0.05)  (등가 바퀴 실린더 r0.10 × w0.15)
   ├─ right_track_link (continuous, y-0.25, z-0.05)
   ├─ lidar_link   (fixed, 본체 상단 중앙)      RPLIDAR C1
   ├─ camera_link  (fixed, 앞면, pitch↓)  └─ camera_optical_frame   Logitech C920
   ├─ thermal_link (fixed, 앞면 옆)        └─ thermal_optical_frame  MLX90640
   └─ imu_link     (fixed, 본체 내부)
```
> 센서 위치·자세는 전부 임시값(미정). 카메라 2종은 이미지 처리용 optical frame
> (z전방·x우측·y하방, REP-103) 자식 링크를 별도로 둔다.

각 링크에 `collision`·`inertial`이 채워졌다 (5단계 완료). 총 질량 30kg
(본체 20 + 궤도 5/5), 관성은 box/cylinder_inertial 매크로가 치수·질량에서
수식으로 계산한다. 궤도가 `continuous` 조인트라 `/joint_states`에
`left/right_track_joint`가 나오고 `/tf`에 바퀴 변환이 동적 발행된다.
뷰어의 고정 프레임은 `base_footprint`를 쓴다.

---

## 4. 이슈 로그

| # | 날짜 | 내용 | 상태 |
|---|---|---|---|
| 1 | 2026-07-20 | 기구 CAD 미확정 → URDF 치수 전부 임시값. CAD 나오면 일괄 교체 필요 | 🟡 열림 |
| 2 | 2026-07-20 | 궤도 로봇의 스키드 스티어는 제자리 회전 시 미끄러짐이 커서 오도메트리 오차가 큼. 시뮬-실차 차이 검증 필요 | 🟡 열림 |
| 3 | 2026-07-20 | RPLIDAR C1은 360° 스캔인데 본체·카메라 마운트가 시야를 가리면 그 각도가 통째로 무효. 마운트를 본체 최상단에 올리거나, 가려지는 각도를 `angle_min/max`로 잘라내야 함. **기구 설계에 반영 필요** | 🟡 열림 |
| 4 | 2026-07-20 | MLX90640은 I2C라 배선 길이 제약이 있음(수십 cm). 라이다·C920처럼 자유롭게 위치를 못 잡을 수 있어 Pi5 위치와 함께 결정해야 함 | 🟡 열림 |
| 5 | 2026-07-20 | 열화상(32×24)과 RGB(1920×1080)를 겹쳐 쓰려면 두 카메라의 상대 위치(extrinsic)가 정확해야 함. URDF 값이 곧 정합 기준이 되므로 **실측 필요**. 해상도 차가 커서 캘리브레이션도 별도 과제 | 🟡 열림 |
| 6 | 2026-07-20 | C1 측정거리 12m는 실내 기준. 연기 환경에서 라이다 성능 저하 가능성 — 열화상 의존도가 올라갈 수 있음 (URDF 외 이슈, 센서 배치 우선순위에 영향) | 🟡 열림 |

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
