---
description: 지정 패키지의 colcon 테스트를 실행하고 결과를 요약한다
---

지정한 패키지의 테스트를 실행하고 결과를 근거로 보고해줘.

- 대상 패키지: $ARGUMENTS (없으면 변경된 파일이 속한 패키지를 추론)
- 실행: `colcon test --packages-select <pkg>` 후 `colcon test-result --verbose`
- 실패한 테스트는 이름·원인·관련 소스 위치(`file:line`)를 함께 제시한다.
- "통과했다"는 실제 test-result 출력이 있을 때만 말한다. 실패하면 출력과 함께 보고한다.
