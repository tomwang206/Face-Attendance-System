from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout,
    QLabel, QPushButton, QLineEdit,
    QFormLayout, QProgressBar
)
from PyQt6.QtCore import Qt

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