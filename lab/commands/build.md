---
description: colcon으로 워크스페이스(또는 지정 패키지)를 빌드하고 결과를 검증한다
---

`colcon build --symlink-install`로 워크스페이스를 빌드해줘.

- 인자로 패키지명이 주어지면 `--packages-select <pkg>`로 해당 패키지만 빌드한다: $ARGUMENTS
- 빌드 실패 시 로그를 분석해 원인(누락 의존성 / CMake 오류 / include 경로 등)을 짚고 수정안을 제시한다.
- 빌드 성공 후 `source install/setup.bash`가 필요함을 안내한다.
- `build/`, `install/`, `log/`는 커밋 대상이 아님을 유지한다.
