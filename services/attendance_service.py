import cv2 as cv
from core.face_recognizer import FaceRecognizer
from database.qdrant_db import QdrantDB
from database.supabase_db import SupabaseDB

class AttendanceService:
    def __init__(self):
        self.recognizer = FaceRecognizer()
        self.qdrant = QdrantDB()
        self.supabase = SupabaseDB()

        self.student_cache = {}
        self.frame_cnt = 0
        self.last_res = []
        self.attended_today = {}
        self.status = None

    def start(self):
        self.recognizer.start()
        print('AttendanceService đã khởi động!')

    def attend(self, frame):
        faces = self.recognizer.get(frame)
        if not faces: 
            self.status = -1
            return frame, self.status, ('—', '—', '—')

        self.frame_cnt += 1
        if self.frame_cnt % 5 == 0 or not self.last_res:
            current_res = []
            for face, embedding in faces:
                student_id, score = self.qdrant.search(embedding)
                x1, y1, x2, y2 = face.bbox.astype(int)
                current_res.append((student_id, score, (x1, y1, x2, y2)))
            self.last_res = current_res

        student = None
        for student_id, score, (x1, y1, x2, y2) in self.last_res:
            if student_id is None:
                cv.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 2)
                cv.putText(frame, f'Unknown - {score:.2f}', (x1, y1 - 10),
                            cv.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
                self.status = 0
            else:
                if student_id not in self.student_cache:
                    self.student_cache[student_id] = self.supabase.get_student(student_id)
                student = self.student_cache[student_id]

                if student_id not in self.attended_today:
                    if self.supabase.save_attendance(student_id):
                        self.status = 1
                        self.attended_today[student_id] = 1
                        cv.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                        cv.putText(frame, f'Success: {student[1]} - {score:.2f}', (x1, y1 - 10),
                                cv.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                    else: 
                        self.status = 2
                        cv.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                        cv.putText(frame, f'Alreaddy: {student[1]} - {score:.2f}', (x1, y1 - 10),
                                cv.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                    
                else:
                    if self.status == 1: 
                        cv.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                        cv.putText(frame, f'Success: {student[1]} - {score:.2f}', (x1, y1 - 10),
                                cv.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

                    elif (self.status == 0 or self.status == -1) and self.attended_today[student_id] == 1:
                        self.status = 2
                        cv.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                        cv.putText(frame, f'Alreaddy: {student[1]} - {score:.2f}', (x1, y1 - 10),
                                cv.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)

                    elif self.status == 2:
                        cv.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                        cv.putText(frame, f'Alreaddy: {student[1]} - {score:.2f}', (x1, y1 - 10),
                                cv.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
        
        if student is None:
            return frame, self.status, ('—', '—', '—')
        return frame, self.status, (student[0], student[1], student[2])