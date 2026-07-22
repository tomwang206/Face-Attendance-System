import httpx
import cv2 as cv
import numpy as np
from core.webcam import Camera
from services.register_service import RegisterService
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QImage, QPixmap
from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout,
    QLabel, QPushButton, QLineEdit,
    QFormLayout, QMessageBox
)

class WebcamThread(QThread):
    frame_signal = pyqtSignal(object)
    status_signal = pyqtSignal(int)
    error_signal = pyqtSignal(str)
    
    def __init__(self, student_id, name, cl):
        super().__init__()
        self.running = False
        self.camera = Camera()
        self.service = RegisterService()
        self.embeddings = []
        self.student_id = student_id
        self.name = name
        self.cl = cl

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
                
                frame, embedding = self.service.register(frame)
                self.frame_signal.emit(frame)
                if embedding is not None:
                    self.embeddings.append(embedding)
                    self.status_signal.emit(2)

                else:
                    self.status_signal.emit(0)

                if self.service.count >= 30: break
                self.msleep(30)
    
            if self.running and self.service.count >= 30:
                avg_embedding = np.mean(self.embeddings, axis=0)
                avg_embedding = avg_embedding / np.linalg.norm(avg_embedding)
                try:
                    response = httpx.post(
                        'http://127.0.0.1:8000/students',
                        json={
                            'id': self.student_id,
                            'name': self.name,
                            'cl': self.cl,
                            'embedding': avg_embedding.tolist()   # numpy -> list để gửi JSON
                        },
                        timeout=10
                    )
                    if response.status_code == 200:
                        self.status_signal.emit(1)    # thành công
                    else:
                        self.error_signal.emit(f'Lỗi không xác định, mã trạng thái: {response.status_code}')    # lỗi khác

                except httpx.HTTPError as e:
                    self.error_signal.emit(f'Lỗi kết nối API: {e}')
        
        finally:
            self.camera.stop()
            self.running = False
            self.frame_signal.emit(None)
        
    def stop(self):
        self.running = False
        self.wait()

class CheckIDThread(QThread):
    status_signal = pyqtSignal(bool)
    error_signal = pyqtSignal(str)
    
    def __init__(self, id):
        super().__init__()
        self.student_id = id

    def run(self):
        try:
            response = httpx.get(f'http://127.0.0.1:8000/students/{self.student_id}', timeout=10)

            if response.status_code == 200:
                self.status_signal.emit(True) 
            elif response.status_code == 404:
                self.status_signal.emit(False)
            else:
                self.error_signal.emit(f'Lỗi không xác định, mã trạng thái: {response.status_code}')

        except httpx.HTTPError as e:
            self.error_signal.emit(f'Lỗi kết nối API: {e}')
            
class RegisterPage(QWidget):
    data_changed_signal = pyqtSignal()
    def __init__(self):
        super().__init__()
        self._init_ui()

    def _init_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(30)

        # Bên trái: form
        layout.addWidget(self._create_form(), stretch=1)

        # Bên phải: camera
        layout.addWidget(self._create_camera(), stretch=2)

    def _create_form(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(20)

        # Tiêu đề
        title = QLabel('Thông tin đăng kí')
        title.setStyleSheet('font-size: 18px; font-weight: bold;')
        layout.addWidget(title)

        # Form nhập thông tin
        form = QFormLayout()
        form.setSpacing(15)

        self.input_id = QLineEdit()
        self.input_id.setPlaceholderText('Ví dụ: 2021001234')
        self.input_id.setFixedHeight(40)

        self.input_name = QLineEdit()
        self.input_name.setPlaceholderText('Ví dụ: Nguyen Van A')
        self.input_name.setFixedHeight(40)

        self.input_class = QLineEdit()
        self.input_class.setPlaceholderText('Ví dụ: KHMT K10')
        self.input_class.setFixedHeight(40)

        form.addRow('Mã sinh viên:', self.input_id)
        form.addRow('Họ tên:', self.input_name)
        form.addRow('Lớp:', self.input_class)
        layout.addLayout(form)

        # Thông báo trạng thái
        self.status_title = QLabel('Trạng thái')
        self.status_title.setStyleSheet('font-size: 18px; font-weight: bold;')
        layout.addWidget(self.status_title)

        self.status_label = QLabel('None')
        self.status_label.setStyleSheet('font-size: 14px; font-weight: bold;')
        layout.addWidget(self.status_label)

        layout.addStretch()

        # Nút đăng ký
        self.btn_register = QPushButton('📷 Bắt đầu đăng ký')
        self.btn_register.setFixedHeight(50)
        self.btn_register.setStyleSheet('''
            QPushButton {
                background-color: #3498db;
                color: white;
                border-radius: 8px;
                font-size: 14px;
            }
            QPushButton:hover { background-color: #2980b9; }
            QPushButton:disabled { background-color: #bdc3c7; }
        ''')

        self.btn_register.clicked.connect(self.on_regist)
        layout.addWidget(self.btn_register)
        return widget

    def _create_camera(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)

        # Tiêu đề
        title = QLabel('Camera đăng ký')
        title.setStyleSheet('font-size: 18px; font-weight: bold;')
        layout.addWidget(title)

        # Khung hiển thị camera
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
        layout.addStretch()

        return widget
    
    def on_regist(self):
        id = self.input_id.text()
        name = self.input_name.text()
        cl = self.input_class.text()

        if not id or not name or not cl:
            QMessageBox.warning(self, 'Cảnh báo', 'Không được để trống thông tin')
            return
        
        self._pending_id = id
        self._pending_name = name
        self._pending_cl = cl

        self.btn_register.setEnabled(False)
        self.status_label.setText('Đang kiểm tra mã sinh viên...')
        self.check_id_thread = CheckIDThread(id)
        self.check_id_thread.status_signal.connect(self.on_check_id_result)
        self.check_id_thread.start()

    def on_check_id_result(self, exists):
        if exists:
            self.btn_register.setEnabled(True)
            QMessageBox.warning(self, 'Cảnh báo', 'Mã sinh viên đã được đăng kí')
            self.status_label.setText('None')
            return
        
        self.camera_label.setText('Đang khởi động camera...')

        self.webcam_thread = WebcamThread(self._pending_id, self._pending_name, self._pending_cl)
        self.webcam_thread.frame_signal.connect(self.on_frame)
        self.webcam_thread.status_signal.connect(self.show_status)
        self.webcam_thread.start()

    def on_frame(self, frame):
        if frame is None:
            self.camera_label.clear()
            self.camera_label.setText('Camera chưa được bật')
            self.btn_register.setEnabled(True)
            return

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
        if status == 1:
            self.status_label.setText('✅ Đăng ký thành công !')
            self.input_id.clear()
            self.input_name.clear()
            self.input_class.clear()
            self.data_changed_signal.emit()
        elif status == 0:
            self.status_label.setText('❌ Không tìm thấy khuôn mặt !')
        elif status == 2:
            self.status_label.setText('⌛ Đang thu thập dữ liệu...')

    def closeEvent(self, event):
        if hasattr(self, 'webcam_thread'):
            self.webcam_thread.stop()
        event.accept()