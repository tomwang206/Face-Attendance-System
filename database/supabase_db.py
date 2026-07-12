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
        
    def get_statistics(self):
        with self.engine.connect() as connect:
            total_students = connect.execute(text('SELECT COUNT(*) FROM student')).scalar()

            today_attended = connect.execute(text('''
                SELECT COUNT(DISTINCT student_id) FROM attendance
                WHERE DATE(time) = (now() AT TIME ZONE 'Asia/Ho_Chi_Minh')::date
            ''')).scalar()

            # Số lượt điểm danh theo từng ngày trong TUẦN NÀY (thứ 2 -> chủ nhật)
            week_rows = connect.execute(text('''
                SELECT DATE(time) AS day, COUNT(DISTINCT student_id) AS cnt
                FROM attendance
                WHERE time >= date_trunc('week', now() AT TIME ZONE 'Asia/Ho_Chi_Minh')
                GROUP BY DATE(time)
                ORDER BY day
            ''')).fetchall()

            return {
                'total_students': total_students or 0,
                'today_attended': today_attended or 0,
                'week_rows': week_rows  # list of (date, count)
            }