import cv2 as cv
from core.webcam import Camera
from services.attendance_service import AttendanceService
from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout,
    QLabel, QPushButton, QFormLayout
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QImage, QPixmap
from core.webcam import Camera

class WebcamThread(QThread):
    frame_signal = pyqtSignal(object)
    attendance_signal = pyqtSignal(int)
    info_signal = pyqtSignal(str, str, str)

    def __init__(self):
        super().__init__()
        self.running = False
        self.camera = Camera()
        self.service = AttendanceService()

    def run(self):
        self.running = True
        self.service.start()
        try:
            self.camera.start()
            print(f'Chuẩn bị mở camera, vui lòng nhìn thẳng vào camera...')
        except RuntimeError as e:
            print(f'Lỗi: {e}')
            return

        try: 
            while self.running:
                try: 
                    frame = self.camera.read_frame()
                except RuntimeError as e:
                        print(f'Lỗi: {e}')
                        break

                res_frame, status, info_pack = self.service.attend(frame)
                self.frame_signal.emit(res_frame)
                self.attendance_signal.emit(status)
                student_id, name, cl = info_pack
                self.info_signal.emit(student_id, name, cl)
                self.msleep(30)
        finally:
            self.camera.stop()
            self.running = False

    def stop(self):
        self.running = False
        self.wait()

class AttendancePage(QWidget):
    data_changed_signal = pyqtSignal()
    def __init__(self):
        super().__init__()
        self._init_ui()
        self.status_signal = None
        self.check_info = False
        self.check_id = None

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(30)

        # Phần giữa: camera + thông tin
        middle = QHBoxLayout()
        middle.setSpacing(30)
        middle.addWidget(self._create_info(), stretch=1)
        middle.addWidget(self._create_camera(), stretch=2)
        layout.addLayout(middle)

        # Nút toggle
        self.btn_on_attend = QPushButton('📷 Bắt đầu chấm công')
        self.btn_on_attend.setFixedHeight(50)
        self.btn_on_attend.setStyleSheet('''
            QPushButton {
                background-color: #2ecc71;
                color: white;
                border-radius: 8px;
                font-size: 14px;
            }
            QPushButton:hover { background-color: #27ae60; }
            QPushButton:disabled { background-color: #bdc3c7; }
        ''')

        self.btn_off_attend = QPushButton('🚫 Kết thúc chấm công')
        self.btn_off_attend.setFixedHeight(50)
        self.btn_off_attend.setStyleSheet('''
            QPushButton {
                background-color: #2ecc71;
                color: white;
                border-radius: 8px;
                font-size: 14px;
            }
            QPushButton:hover { background-color: #27ae60; }
            QPushButton:disabled { background-color: #bdc3c7; }
        ''')

        self.btn_on_attend.clicked.connect(self.on_attend)
        self.btn_off_attend.clicked.connect(self.off_attend)

        self.btn_off_attend.setEnabled(False)
        layout.addWidget(self.btn_on_attend)
        layout.addWidget(self.btn_off_attend)

    def _create_camera(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)

        title = QLabel('Camera chấm công')
        title.setStyleSheet('font-size: 18px; font-weight: bold;')
        layout.addWidget(title)

        self.camera_label = QLabel()
        self.camera_label.setFixedSize(640, 480)
        self.camera_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.camera_label.setStyleSheet('''
            background-color: #2c3e50;
            border-radius: 8px;
            color: white;
            font-size: 16px;
        ''')
        self.camera_label.setText('Camera chưa được bật')
        layout.addWidget(self.camera_label)

        return widget

    def _create_info(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(20)

        # Tiêu đề giống register
        title = QLabel('Thông tin chấm công')
        title.setStyleSheet('font-size: 18px; font-weight: bold; margin-top: 10px')
        layout.setContentsMargins(0, 15, 0, 0)
        layout.addWidget(title)

        # Các trường thông tin dùng QFormLayout giống register
        form = QFormLayout()
        form.setSpacing(15)

        self.value_id = QLabel('—')
        self.value_id.setFixedHeight(40)
        self.value_id.setStyleSheet('font-size: 14px; padding-left: 5px;')

        self.value_name = QLabel('—')
        self.value_name.setFixedHeight(40)
        self.value_name.setStyleSheet('font-size: 14px; padding-left: 5px;')

        self.value_class = QLabel('—')
        self.value_class.setFixedHeight(40)
        self.value_class.setStyleSheet('font-size: 14px; padding-left: 5px;')

        form.addRow('Mã sinh viên:', self.value_id)
        form.addRow('Họ tên:', self.value_name)
        form.addRow('Lớp:', self.value_class)
        layout.addLayout(form)

        self.title_status_label = QLabel('Trạng thái: ')
        self.title_status_label.setStyleSheet('font-size: 18px; font-weight: bold; margin-top: 10px')
        layout.addWidget(self.title_status_label)

        self.status_label = QLabel('None')
        self.status_label.setFixedHeight(30)
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet('font-size: 14px; font-weight: bold;')
        layout.addWidget(self.status_label)

        layout.addStretch()
        return widget

    def update_info(self, student_id, name, class_name):
        if not self.check_info:
            if student_id != '—':
                self.value_id.setText(student_id)
                self.value_name.setText(name)
                self.value_class.setText(class_name)
                self.check_id = student_id
                self.check_info = True
        elif self.check_id != student_id:
            self.value_id.setText(student_id)
            self.value_name.setText(name)
            self.value_class.setText(class_name)
            self.check_id = student_id

    def clear_info(self):
        self.check_info = False
        self.check_id = None
        self.value_id.setText('—')
        self.value_name.setText('—')
        self.value_class.setText('—')

    def on_attend(self):
        self.btn_on_attend.setEnabled(False)
        self.btn_off_attend.setEnabled(True)
        self.camera_label.setText('Đang khởi động camera...')

        self.webcam_thread = WebcamThread()
        self.webcam_thread.frame_signal.connect(self.on_frame)
        self.webcam_thread.attendance_signal.connect(self.show_status)
        self.webcam_thread.info_signal.connect(self.update_info)
        self.webcam_thread.start()

    def on_frame(self, frame):
         # Convert frame → QPixmap → hiển thị lên QLabel
        frame_rgb = cv.cvtColor(frame, cv.COLOR_BGR2RGB)
        h, w, ch = frame_rgb.shape
        qt_image = QImage(frame_rgb.data, w, h, ch * w, QImage.Format.Format_RGB888)
        pixmap = QPixmap.fromImage(qt_image)
        self.camera_label.setPixmap(
            pixmap.scaled(self.camera_label.size(),
                          Qt.AspectRatioMode.KeepAspectRatio)
        )

    def show_status(self, status):
        if self.status_label.text() == 'None':
            if status == 0:
                self.status_label.setText('❌ Không nhận diện được !')
            elif status == 1:
                self.status_label.setText('✅ Chấm công thành công !')
                self.data_changed_signal.emit()
            elif status == 2:
                self.status_label.setText('ℹ️ Đã chấm công hôm nay rồi !')
            elif status == -1:
                self.status_label.setText('⚠️ Không tìm thấy khuôn mặt !')
            self.status_signal = status
        else: 
            if (status == 0) and (status != self.status_signal):
                self.status_label.setText('❌ Không nhận diện được !')
                self.status_signal = status
            elif (status == 1) and (status != self.status_signal):
                self.status_label.setText('✅ Chấm công thành công !')
                self.status_signal = status
                self.data_changed_signal.emit()
            elif (status == 2) and (status != self.status_signal):
                self.status_label.setText('ℹ️ Đã chấm công hôm nay rồi !')
                self.status_signal = status
            elif (status == -1) and (status != self.status_signal):
                self.status_label.setText('⚠️ Không tìm thấy khuôn mặt !')
                self.status_signal = status

    def off_attend(self):
        self.btn_off_attend.setEnabled(False)
        self.btn_on_attend.setEnabled(True)

        self.webcam_thread.frame_signal.disconnect(self.on_frame)
        self.webcam_thread.attendance_signal.disconnect(self.show_status)
        self.webcam_thread.info_signal.disconnect(self.update_info)
        self.webcam_thread.stop()
        self.status_label.setText('None')
        self.status_signal = None
        self.camera_label.setPixmap(QPixmap())
        self.camera_label.setText('Camera chưa được bật')
        self.clear_info()

    def closeEvent(self, event):
        if hasattr(self, 'webcam_thread'):
            self.webcam_thread.stop()
        event.accept()


