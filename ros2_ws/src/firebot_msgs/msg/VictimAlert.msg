# 요구조자 탐지 경보 (RGB 사람탐지 + 열화상 발열 융합 결과)
std_msgs/Header header
geometry_msgs/Point position   # base_link 기준 추정 위치 (m, REP-103)
float32 confidence             # 0.0~1.0 융합 신뢰도
float32 max_temperature        # 해당 영역 최고 온도 (섭씨)
bool thermal_confirmed         # 열화상 발열로 재확인되었는지
