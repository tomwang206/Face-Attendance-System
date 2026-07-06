from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout,
    QLabel, QPushButton, QLineEdit,
    QFormLayout, QProgressBar
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from PyQt6.QtGui import QImage, QPixmap
from core.webcam import Camera
from insightface.app import FaceAnalysis
import cv2 as cv

class WebcamThread(QThread):
    frame_signal = pyqtSignal(object)
    
    def __init__(self):
        super().__init__()
        self.camera = Camera()
        self.running = False

    def run(self):
        self.running = True
        app = FaceAnalysis(
            name = 'buffalo_l', 
            allowed_modules = ['detection'],
            providers = ['CPUExecutionProvider']
            )
        app.prepare(ctx_id = 0, det_size = (640, 640), det_thresh= 0.6)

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
                
                faces = app.get(frame)
                for face in faces:
                    bbox = face.bbox.astype(int)
                    x1, y1, x2, y2 = bbox
                    score = face.det_score * 100
                    cv.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                    cv.putText(frame, f'Detect: {int(score)}%', (x1, y1 - 10), 
                                cv.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                
                self.frame_signal.emit(frame)
                self.msleep(30)

        finally:
            self.camera.stop()
            self.running = False
        
    def stop(self):
        self.running = False
        self.wait()
            
class RegisterPage(QWidget):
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

        # Progress bar
        self.progress = QProgressBar()
        self.progress.setMaximum(30)
        self.progress.setValue(0)
        self.progress.setVisible(False)
        layout.addWidget(self.progress)

        # Thông báo trạng thái
        self.status_label = QLabel('')
        self.status_label.setWordWrap(True)
        self.status_label.setStyleSheet('color: gray; font-size: 13px;')
        layout.addWidget(self.status_label)

        layout.addStretch()

        # Nút đăng ký
        self.btn_register = QPushButton('📝  Bắt đầu đăng ký')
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

        self.btn_register.clicked.connect(self.on_detect)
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
    
    def on_detect(self):
        self.btn_register.setEnabled(False)
        self.progress.setValue(0)
        self.progress.setVisible(True)
        self.status_label.setText('Đang khởi động camera...')

        self.webcam_thread = WebcamThread()
        self.webcam_thread.frame_signal.connect(self.on_frame)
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

    def closeEvent(self, event):
        if hasattr(self, 'webcam_thread'):
            self.webcam_thread.stop()
        event.accept()