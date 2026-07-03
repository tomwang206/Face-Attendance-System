import cv2 as cv
from core.webcam import Camera
from core.face_recognizer import FaceRecognizer
from database.qdrant_db import QdrantDB
from database.supabase_db import SupabaseDB

class AttendanceService:
    def __init__(self):
        self.camera = Camera()
        self.recognizer = FaceRecognizer()
        self.qdrant = QdrantDB()
        self.supabase = SupabaseDB()

    def start(self):
        self.recognizer.start()
        print('AttendanceService đã khởi động!')

    def attend(self):
        attended_today = set()
        try:
            self.camera.start()
            print('Chuẩn bị chấm công, vui lòng nhìn thẳng vào camera...')
        except RuntimeError as e:
            print(f'Lỗi: {e}')
            return

        try:
            while True:
                try:
                    frame = self.camera.read_frame()
                    faces = self.recognizer.get(frame)
                except RuntimeError as e:
                    print(f'Lỗi: {e}')
                    break

                for face, embedding in faces:
                    student_id, score = self.qdrant.search(embedding)
                    x1, y1, x2, y2 = face.bbox.astype(int)
                            
                    if student_id is None:
                        cv.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
                        cv.putText(frame, f'Unknown - {score:.2f}', (x1, y1 - 10),
                                   cv.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
                    else:
                        student = self.supabase.get_student(student_id)
                        if student_id not in attended_today:
                            attend = self.supabase.save_attendance(student_id)
                            if attend:
                                attended_today.add(student_id)
                                
                        cv.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                        cv.putText(frame, f'Success: {student[1]} - {score:.2f}', (x1, y1 - 10),
                                cv.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

                cv.imshow('Attendance-Face', frame)

                key = cv.waitKey(1) & 0xFF 
                if key == ord('q') or key == ord('Q'): break

        finally:
            self.camera.stop()