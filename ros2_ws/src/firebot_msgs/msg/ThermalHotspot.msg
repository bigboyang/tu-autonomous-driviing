# 열화상에서 검출된 발열 영역
std_msgs/Header header
geometry_msgs/Point position   # 센서 프레임 기준 위치 (m)
float32 temperature            # 영역 최고 온도 (섭씨)
float32 area                   # 발열 영역 크기 (m^2 또는 픽셀 정규화값)
