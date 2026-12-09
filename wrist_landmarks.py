import threading
from pathlib import Path

import cv2
import mediapipe as mp
import numpy as np
from PIL import Image


MODEL = Path(__file__).with_name("data") / "hand_landmarker.task"


class WristLandmarker:
    def __init__(self):
        options = mp.tasks.vision.HandLandmarkerOptions(
            base_options=mp.tasks.BaseOptions(model_asset_buffer=MODEL.read_bytes()),
            num_hands=2,
        )
        self.detector = mp.tasks.vision.HandLandmarker.create_from_options(options)
        self.lock = threading.Lock()

    def close(self):
        with self.lock:
            self.detector.close()

    def mark(self, image, palm_visible):
        preview = image.copy()
        preview.thumbnail((1600, 1600))
        frame = mp.Image(image_format=mp.ImageFormat.SRGB, data=np.array(preview))
        with self.lock:
            hands = self.detector.detect(frame).hand_landmarks
        if len(hands) != 1:
            message = "未找到清晰的手部，请露出手掌和手腕。" if not hands else "请只拍一只手。"
            return image, message

        width, height = image.size
        wrist, thumb, index, middle, pinky = np.array([
            (hands[0][i].x * width, hands[0][i].y * height) for i in (0, 2, 5, 9, 17)
        ])
        rgb = np.array(image)
        stroke = max(2, min(width, height) // 260)
        for point in (wrist, thumb, index, middle, pinky):
            cv2.circle(rgb, tuple(np.rint(point).astype(int)), 2 * stroke, (87, 201, 255), -1)

        palm_direction = (index + middle + pinky) / 3 - wrist
        palm_length = np.linalg.norm(palm_direction)
        palm_width = np.linalg.norm(index - pinky)
        if not palm_visible:
            return Image.fromarray(rgb), "已标出手腕和掌根。确认照片露出掌侧后可计算候选区。"
        if palm_width < 12 or palm_length < 12:
            return Image.fromarray(rgb), "手掌太小或角度过斜，无法计算候选区。"

        forward = palm_direction / palm_length
        radial = np.array((forward[1], -forward[0]))
        index_side = np.dot(index - pinky, radial)
        if abs(index_side) < 0.5 * palm_width:
            return Image.fromarray(rgb), "拇指侧方向不清楚，无法计算候选区。"
        if index_side < 0:
            radial = -radial
        center = wrist - 0.15 * palm_width * forward + 0.23 * palm_width * radial
        depth = 0.13 * palm_width * forward
        spread = 0.12 * palm_width * radial
        corners = np.array((
            center + depth + spread, center + depth - spread,
            center - depth - spread, center - depth + spread,
        ))
        if np.any(corners < 0) or np.any(corners >= (width, height)):
            return Image.fromarray(rgb), "候选区超出照片，请多拍入一段前臂。"
        cv2.polylines(rgb, [np.rint(corners).astype(np.int32)], True, (255, 152, 0), stroke)
        return Image.fromarray(rgb), "橙框为桡动脉候选区。"
