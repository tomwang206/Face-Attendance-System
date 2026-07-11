import os
from dotenv import load_dotenv
from sqlalchemy import create_engine, text

load_dotenv()

DATABASE_URL = os.getenv('SUPABASE_URL')

class SupabaseDB:
    def __init__(self):
        self.engine = create_engine(DATABASE_URL)

    def save_student(self, student_id, name, class_name):
        with self.engine.connect() as connect:
            connect.execute(text('''
                INSERT INTO student (id, name, class)
                VALUES (:id, :name, :class)
            '''), {
                'id': student_id,
                'name': name,
                'class': class_name
            })
            connect.commit()
        print(f'Đã lưu sinh viên: {student_id} - {name}!')

    def get_student(self, student_id):
        with self.engine.connect() as connect:
            result = connect.execute(text('''
                SELECT * FROM student WHERE id = :id
            '''), {'id': student_id})

            return result.fetchone()

    def save_attendance(self, student_id):
        with self.engine.connect() as connect:
            # Kiểm tra hôm nay đã điểm danh chưa
            result = connect.execute(text('''
                SELECT id FROM attendance
                WHERE student_id = :student_id
                AND DATE(time) = (now() AT TIME ZONE 'Asia/Ho_Chi_Minh')::date
            '''), {'student_id': student_id})

            if result.fetchone():
                print('Đã điểm danh hôm nay rồi!')
                return False

            # Chưa điểm danh → insert
            connect.execute(text('''
                INSERT INTO attendance (student_id, time)
                VALUES (:student_id, now() AT TIME ZONE 'Asia/Ho_Chi_Minh')
            '''), {'student_id': student_id})
            connect.commit()
            print(f'Điểm danh thành công: {student_id}')
            return True

    def get_attendance_history(self):
        with self.engine.connect() as connect:
            result = connect.execute(text('''
                SELECT student.id, student.name, student.class, attendance.time
                FROM attendance
                JOIN student ON attendance.student_id = student.id
                ORDER BY attendance.time DESC
            '''))
            return result.fetchall()