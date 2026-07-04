# tu-autonomous-driving — 에이전트 공용 프로젝트 규칙

ROS2 기반 YOLO 자율주행 프로젝트. 이 파일은 팀 전체가 공유하는 프로젝트 지침이다.
`CLAUDE.md`를 원본으로 유지하고 `AGENTS.md`는 이 파일을 가리키는 심링크로 관리한다.
개인 전역 설정보다 이 프로젝트 규칙이 우선한다.

## 에이전트 적용 범위
- Claude Code와 Codex가 공통으로 따라야 하는 저장소 규칙이다.
- 에이전트별 설정이 추가로 있더라도, 이 문서와 충돌하면 이 문서를 우선한다.

## 기술 스택
- **미들웨어**: ROS2 (Humble 기준 / 노드·토픽·서비스·액션)
- **언어**: C++ (실시간 제어·센서 드라이버), Python (인지·추론·프로토타이핑)
- **인지**: YOLO 기반 객체 탐지 (차선·차량·보행자·표지판)
- **빌드**: colcon + ament (`ament_cmake`, `ament_python`)

## 워크스페이스 구조 (표준)
```
src/            # ROS2 패키지들 (패키지당 한 디렉터리)
  <pkg>/
    package.xml
    CMakeLists.txt | setup.py
    src/ | <pkg>/  # C++ 소스 | Python 모듈
    launch/        # 런치 파일
    config/        # 파라미터 YAML
build/  install/  log/   # colcon 산출물 — 커밋 금지
```

## 명령어
- 빌드: `colcon build --symlink-install`
- 특정 패키지만: `colcon build --packages-select <pkg>`
- 테스트: `colcon test --packages-select <pkg> && colcon test-result --verbose`
- 환경 로드: `source install/setup.bash`
- 실행: `ros2 launch <pkg> <launch_file>`
- 린트: C++ `ament_cpplint` / `ament_uncrustify`, Python `ament_flake8` / `black`

## 코딩 컨벤션
- **C++**: ROS2 스타일 가이드 준수. 노드는 `rclcpp::Node` 상속, 콜백은 짧게, 무거운 연산은 콜백 밖으로.
- **Python**: PEP8 + `black`. 노드는 `rclcpp` 대응 `rclpy` 사용.
- **토픽/파라미터 이름**: `snake_case`, 네임스페이스로 노드 구분.
- **QoS**: 센서 스트림은 `SensorDataQoS`(best-effort), 제어 명령은 reliable 사용.
- **좌표계·단위**: SI 단위(m, rad, m/s), REP-103/REP-105 프레임 규칙 준수.

## 안전 규칙 (자율주행 특성상 필수)
- 제어 명령(`cmd_vel` 등)을 바꾸는 변경은 반드시 **시뮬레이션에서 먼저 검증** 후 실차 적용.
- 실차/하드웨어에 명령을 보내는 코드는 사람 승인 없이 실행하지 않는다.
- 타이밍·주기(control loop rate)를 바꾸는 변경은 diff에 근거를 남긴다.

## 작업 원칙
- "됐다"가 아니라 **근거로 말한다**: 실제 diff / colcon test 결과 / 실행 로그로 확인.
- 커밋·push·머지는 사람 승인. 커밋 메시지는 conventional-commit 규칙.
- `build/`, `install/`, `log/`, 모델 가중치(`*.pt`, `*.onnx`) 대용량 파일은 커밋하지 않는다.
- `AGENTS.md`를 별도로 수정하지 않는다. 프로젝트 에이전트 규칙 변경은 항상 `CLAUDE.md`에서 한다.
