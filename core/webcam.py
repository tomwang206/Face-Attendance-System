import cv2 as cv
import numpy as np

class Camera:
    def __init__(self, camera_id=0):
        self.camera_id = camera_id
        self.cam = None

    def start(self) -> None:
        self.cam = cv.VideoCapture(self.camera_id)
        if not self.cam.isOpened():
            raise RuntimeError('Lỗi: Không mở được camera!')
        print('Đang mở camera...')

    def read_frame(self) -> np.ndarray | None:
        res, frame = self.cam.read()
        if not res:
            raise RuntimeError('Lỗi: Không thể nhận dữ liệu từ camera!')
        frame = cv.flip(frame, 1)
        return frame

    def stop(self) -> None:
        if self.cam:
            self.cam.release()
        cv.destroyAllWindows()
        print('Camera đã đóng an toàn!')