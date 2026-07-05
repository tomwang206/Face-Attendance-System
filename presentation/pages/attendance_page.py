from PyQt6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout,
    QLabel, QPushButton, QFormLayout
)
from PyQt6.QtCore import Qt

class AttendancePage(QWidget):
    def __init__(self):
        super().__init__()
        self._init_ui()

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
        self.btn_toggle = QPushButton('▶  Bắt đầu chấm công')
        self.btn_toggle.setFixedHeight(50)
        self.btn_toggle.setStyleSheet('''
            QPushButton {
                background-color: #2ecc71;
                color: white;
                border-radius: 8px;
                font-size: 14px;
            }
            QPushButton:hover { background-color: #27ae60; }
        ''')
        layout.addWidget(self.btn_toggle)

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

        layout.addStretch()
        return widget

    def update_info(self, student_id, name, class_name):
        self.value_id.setText(student_id)
        self.value_name.setText(name)
        self.value_class.setText(class_name)

    def clear_info(self):
        self.value_id.setText('—')
        self.value_name.setText('—')
        self.value_class.setText('—')