from core.face_recognizer import FaceRecognizer

class AttendanceService:
    def __init__(self):
        self.recognizer = FaceRecognizer()

    def start(self):
        self.recognizer.start()
        print('AttendanceService đã khởi động!')

    def attend(self, frame):
        faces = self.recognizer.get(frame)
        return faces