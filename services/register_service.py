import cv2 as cv
import numpy as np
from core.webcam import Camera
from core.face_recognizer import FaceRecognizer
from database.qdrant_db import QdrantDB
from database.supabase_db import SupabaseDB

class RegisterService:
    def __init__(self):
        self.camera = Camera()
        self.recognizer = FaceRecognizer()
        self.qdrant = QdrantDB()
        self.supabase = SupabaseDB()

    def start(self) -> None:
        self.recognizer.start()
        print('RegisterService đã khởi động!')

    def register(self, student_id, name, class_name) -> None:
        embeddings = []
        count = 0
        TOTAL = 30

        try:
            self.camera.start()
            print(f'Chuẩn bị đăng ký, vui lòng nhìn thẳng vào camera...')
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

                if len(faces) == 1:
                    face, embedding = faces[0]
                    x1, y1, x2, y2 = face.bbox.astype(int)
                    embeddings.append(embedding)
                    count += 1
                    cv.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                    cv.putText(frame, f'Capturing: {count}/{TOTAL}', (x1, y1 - 10),
                       cv.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)


                elif len(faces) == 0:
                    cv.putText(frame, 'Khong thay khuon mat!', (30, 50),
                               cv.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)

                elif len(faces) > 1:
                    cv.putText(frame, 'Chi de 1 nguoi truoc camera!', (30, 50),
                               cv.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)

                cv.imshow('Register-Face', frame)

                if count >= TOTAL: break
                
                key = cv.waitKey(1) & 0xFF 
                if key == ord('q') or key == ord('Q'): break

        finally:
            self.camera.stop()

        if count < TOTAL:
            print('Đăng ký thất bại, không đủ frame!')
            return

        avg_embedding = np.mean(embeddings, axis=0)
        avg_embedding = avg_embedding / np.linalg.norm(avg_embedding)

        self.supabase.save_student(student_id, name, class_name)

        self.qdrant.save_embedding(student_id, avg_embedding)

        print(f'Đăng ký thành công: {name} ({student_id})')