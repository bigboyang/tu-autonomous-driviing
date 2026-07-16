"""firebot YOLO 사람탐지 노드.

USB 웹캠(/image_raw) 프레임을 받아 YOLOv5 로 객체를 탐지하고
vision_msgs/Detection2DArray 로 결과를, 선택적으로 오버레이 이미지를 발행한다.

- ~/ros2_ws 의 yolov5_ros2 에 의존하지 않는 독립 구현이다.
- yolov5/torch 는 프로젝트 전용 venv(.venv) 에 설치돼 있어야 하며,
  cv_bridge(numpy 1.x) 호환을 위해 반드시 venv python 으로 실행한다. (README 참고)
"""
import os

# torch 2.6+ 는 torch.load 기본이 weights_only=True 라 구형 yolov5 .pt 로딩이 막힌다.
# 모델은 신뢰된 로컬/공식 배포본이므로 로드 전에 해제한다. (import 보다 먼저 설정해야 함)
os.environ.setdefault("TORCH_FORCE_NO_WEIGHTS_ONLY_LOAD", "1")

import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data

from sensor_msgs.msg import Image
from vision_msgs.msg import Detection2D, Detection2DArray, ObjectHypothesisWithPose
from cv_bridge import CvBridge

from yolov5 import YOLOv5


class YoloDetector(Node):
    def __init__(self):
        super().__init__("yolo_detector")

        # 파라미터: device 는 'cuda:0' / 'cpu', model_path 는 .pt 경로(없으면 자동 다운로드)
        self.declare_parameter("device", "cuda:0")
        self.declare_parameter("model_path", "yolov5s.pt")
        self.declare_parameter("image_topic", "/image_raw")
        self.declare_parameter("conf_thres", 0.25)
        self.declare_parameter("pub_result_img", True)

        device = self.get_parameter("device").value
        model_path = self.get_parameter("model_path").value
        image_topic = self.get_parameter("image_topic").value
        conf_thres = float(self.get_parameter("conf_thres").value)
        self.pub_result_img = bool(self.get_parameter("pub_result_img").value)

        self.get_logger().info(f"YOLO 모델 로딩: {model_path} (device={device})")
        self.model = YOLOv5(model_path, device=device)
        self.model.conf = conf_thres

        self.bridge = CvBridge()
        self.det_pub = self.create_publisher(Detection2DArray, "~/yolo_result", 10)
        self.img_pub = (
            self.create_publisher(Image, "~/result_img", 10)
            if self.pub_result_img
            else None
        )

        # 센서 스트림은 SensorDataQoS(best-effort) 로 구독 → reliable 발행자와도 호환
        self.create_subscription(
            Image, image_topic, self.on_image, qos_profile_sensor_data
        )
        self.get_logger().info(f"구독 시작: {image_topic}")

    def on_image(self, msg: Image):
        frame = self.bridge.imgmsg_to_cv2(msg, "rgb8")
        results = self.model.predict(frame)

        out = Detection2DArray()
        out.header = msg.header
        preds = results.pred[0]  # 텐서 [n, 6]: x1, y1, x2, y2, conf, cls
        names = results.names
        for x1, y1, x2, y2, conf, cls in preds.tolist():
            det = Detection2D()
            det.bbox.center.position.x = (x1 + x2) / 2.0
            det.bbox.center.position.y = (y1 + y2) / 2.0
            det.bbox.size_x = x2 - x1
            det.bbox.size_y = y2 - y1
            hyp = ObjectHypothesisWithPose()
            hyp.hypothesis.class_id = str(names[int(cls)])
            hyp.hypothesis.score = float(conf)
            det.results.append(hyp)
            out.detections.append(det)
        self.det_pub.publish(out)

        if self.img_pub is not None:
            results.render()  # results.ims 에 바운딩박스 오버레이
            img_msg = self.bridge.cv2_to_imgmsg(results.ims[0], "rgb8")
            img_msg.header = msg.header
            self.img_pub.publish(img_msg)


def main(args=None):
    rclpy.init(args=args)
    node = YoloDetector()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
