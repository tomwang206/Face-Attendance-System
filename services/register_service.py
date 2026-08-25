import cv2 as cv
import numpy as np
from core.face_recognizer import FaceRecognizer

class RegisterService:
    def __init__(self):
        self.recognizer = FaceRecognizer()
        self.count = 0
        
    def start(self) -> None:
        self.recognizer.start()
        print('RegisterService đã khởi động!')

    def register(self, frame) -> tuple[np.ndarray, np.ndarray | None] | None:
        try:
            faces = self.recognizer.get(frame)
        except RuntimeError as e:
            print(f'Lỗi: {e}')
            return frame, None

        embedding = None
        if len(faces) == 1:
            self.count += 1
            face, embedding = faces[0]
            x1, y1, x2, y2 = face.bbox.astype(int)
            cv.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
            cv.putText(frame, f'Capturing: {self.count}/{30}', (x1, y1 - 10),
                cv.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

        elif len(faces) == 0:
            cv.putText(frame, 'Face not found!', (30, 50),
                        cv.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)

        elif len(faces) > 1:
            cv.putText(frame, 'Just 1 face in camera !', (30, 50),
                        cv.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)

        return frame, embedding

       