from services.register_service import RegisterService
from services.attendance_service import AttendanceService

def main() -> None:
    print('=== Face Attendance System ===')
    print('1. Đăng ký sinh viên')
    print('2. Chấm công')
    print('3. Thoát')

    choice = int(input('Chọn chức năng: '))

    if choice == 1:
        service = RegisterService()
        service.start()

        student_id = input('Nhập mã sinh viên: ')
        name = input('Nhập họ tên: ')
        class_name = input('Nhập lớp: ')

        service.register(student_id, name, class_name)

    elif choice == 2:
        service = AttendanceService()
        service.start()
        service.attend()

    elif choice == 3:
        print('Thoát chương trình!')

if __name__ == '__main__':
    main()