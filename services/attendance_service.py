from core.face_recognizer import FaceRecognizer

class AttendanceService:
    def __init__(self):
        self.recognizer = FaceRecognizer()

    def start(self) -> None:
        self.recognizer.start()
        print('AttendanceService đã khởi động!')

    def attend(self, frame) -> list[tuple]:
        faces = self.recognizer.get(frame)
        return faces