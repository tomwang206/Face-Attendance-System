from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView
)
from PyQt6.QtCore import Qt, QTimer, QDateTime
from PyQt6.QtGui import QFont

class HomePage(QWidget):
    def __init__(self, on_register=None, on_attendance=None):
        super().__init__()
        self.on_register = on_register
        self.on_attendance = on_attendance
        self._init_ui()
        self._start_clock()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        # Header
        layout.addWidget(self._create_header())

        # 3 thẻ thống kê
        layout.addWidget(self._create_stats())

        # Bảng điểm danh gần đây
        layout.addWidget(self._create_recent_table())

        # 2 nút quick action
        layout.addWidget(self._create_actions())

    def _create_header(self):
        widget = QWidget()
        layout = QHBoxLayout(widget)

        # Tiêu đề + ngày
        left = QVBoxLayout()
        title = QLabel('Face Attendance System')
        title.setFont(QFont('Arial', 20, QFont.Weight.Bold))
        subtitle = QLabel('Hệ thống điểm danh khuôn mặt')
        subtitle.setStyleSheet('color: gray;')
        left.addWidget(title)
        left.addWidget(subtitle)

        # Đồng hồ
        self.clock_label = QLabel()
        self.clock_label.setFont(QFont('Arial', 14))
        self.clock_label.setAlignment(Qt.AlignmentFlag.AlignRight)

        layout.addLayout(left)
        layout.addStretch()
        layout.addWidget(self.clock_label)
        return widget

    def _create_stats(self):
        widget = QWidget()
        layout = QHBoxLayout(widget)
        layout.setSpacing(20)

        self.stat_cards = {}   # thêm dict lưu reference

        stats = [
            ('total', '👥 Tổng sinh viên', '0', '#3498db'),
            ('attended', '✅ Đã chấm công', '0', '#2ecc71'),
            ('not_attended', '❌ Chưa chấm công', '0', '#e74c3c'),
        ]

        for key, title, value, color in stats:
            card, value_label = self._create_stat_card(title, value, color)
            self.stat_cards[key] = value_label
            layout.addWidget(card)

        return widget

    def _create_stat_card(self, title, value, color):
        card = QWidget()
        card.setFixedHeight(100)
        card.setStyleSheet(f'''
            QWidget {{
                background-color: {color};
                border-radius: 10px;
            }}
        ''')
        layout = QVBoxLayout(card)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        value_label = QLabel(value)
        value_label.setFont(QFont('Arial', 28, QFont.Weight.Bold))
        value_label.setStyleSheet('color: white;')
        value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        title_label = QLabel(title)
        title_label.setStyleSheet('color: white; font-size: 13px;')
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(value_label)
        layout.addWidget(title_label)
        return card, value_label 

    def _create_recent_table(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)

        label = QLabel('📋 Điểm danh gần đây')
        label.setFont(QFont('Arial', 13, QFont.Weight.Bold))
        layout.addWidget(label)

        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(['STT', 'Mã SV', 'Họ tên', 'Lớp', 'Thời gian'])
        
        # Stretch các cột
        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.Fixed)  # STT
        header.setSectionResizeMode(1, QHeaderView.ResizeMode.Fixed)  # Mã SV
        header.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)  # Họ tên
        header.setSectionResizeMode(3, QHeaderView.ResizeMode.Fixed)  # Lớp
        header.setSectionResizeMode(4, QHeaderView.ResizeMode.Fixed)  # Thời gian

        # Đặt width cố định
        self.table.setColumnWidth(0, 60)   
        self.table.setColumnWidth(1, 200)
        self.table.setColumnWidth(3, 200)
        self.table.setColumnWidth(4, 200)  

        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionMode(QTableWidget.SelectionMode.NoSelection)

        layout.addWidget(self.table)

        return widget

    def _create_actions(self):
        widget = QWidget()
        layout = QHBoxLayout(widget)
        layout.setSpacing(20)

        btn_register = QPushButton('📝  Đăng ký sinh viên')
        btn_register.setFixedHeight(50)
        btn_register.setStyleSheet('''
            QPushButton {
                background-color: #3498db;
                color: white;
                border-radius: 8px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #2980b9;
            }
        ''')
        btn_register.clicked.connect(lambda: self.on_register() if self.on_register else None)

        btn_attendance = QPushButton('📷  Chấm công ngay')
        btn_attendance.setFixedHeight(50)
        btn_attendance.setStyleSheet('''
            QPushButton {
                background-color: #2ecc71;
                color: white;
                border-radius: 8px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #27ae60;
            }
        ''')
        btn_attendance.clicked.connect(lambda: self.on_attendance() if self.on_attendance else None)

        layout.addWidget(btn_register)
        layout.addWidget(btn_attendance)
        return widget

    def _start_clock(self):
        self.timer = QTimer()
        self.timer.timeout.connect(self._update_clock)
        self.timer.start(1000)
        self._update_clock()

    def _update_clock(self):
        now = QDateTime.currentDateTime()
        self.clock_label.setText(now.toString('dd/MM/yyyy  hh:mm:ss'))

    def update_stats(self, total, attended, not_attended):
        self.stat_cards['total'].setText(str(total))
        self.stat_cards['attended'].setText(str(attended))
        self.stat_cards['not_attended'].setText(str(not_attended))

    def update_recent_table(self, records):
        self.table.setRowCount(len(records))
        for row, record in enumerate(records):
            # Cột 0: STT tự sinh
            stt_item = QTableWidgetItem(str(row + 1))
            stt_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.table.setItem(row, 0, stt_item)

            # Cột 1-4: dữ liệu thật
            for col, value in enumerate(record, start=1):
                item = QTableWidgetItem(str(value))
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.table.setItem(row, col, item)
