import sys
from PyQt6.QtWidgets import (
    QMainWindow, QWidget,
    QHBoxLayout, QVBoxLayout, QPushButton,
    QStackedWidget, QLabel
)
from PyQt6.QtCore import Qt
from presentation.pages.home_page import HomePage
from presentation.pages.register_page import RegisterPage
from presentation.pages.attendance_page import AttendancePage
from presentation.pages.history_page import HistoryPage
from presentation.pages.statistics_page import StatisticsPage

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Face Attendance System')
        self.setFixedSize(1200, 700)
        self.buttons = []

        # Central widget
        central = QWidget()
        self.setCentralWidget(central)

        # Layout chính: sidebar + content
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Sidebar
        sidebar = self._create_sidebar()
        main_layout.addWidget(sidebar)

        # Content area
        self.stack = QStackedWidget()
        main_layout.addWidget(self.stack)

        # Thêm các trang vào stack
        self.home_page = HomePage(
                        on_register=lambda: self._switch_page(1),
                        on_attendance=lambda: self._switch_page(2)
                        )
        self.register_page = RegisterPage()
        self.attendance_page = AttendancePage()
        self.history_page = HistoryPage()
        self.statistic_page = StatisticsPage()

        self.stack.addWidget(self.home_page)
        self.stack.addWidget(self.register_page)
        self.stack.addWidget(self.attendance_page)
        self.stack.addWidget(self.history_page)
        self.stack.addWidget(self.statistic_page)

        # Mặc định hiện trang chủ
        self._switch_page(0)

    def _create_sidebar(self):
        sidebar = QWidget()
        sidebar.setFixedWidth(200)
        sidebar.setStyleSheet('background-color: #2c3e50;')

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Logo/title
        title = QLabel('FAS')
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setFixedHeight(80)
        title.setStyleSheet('color: white; font-size: 24px; font-weight: bold;')
        layout.addWidget(title)

        # Các nút sidebar
        buttons = [
            ('🏠  Trang chủ', 0),
            ('📝  Đăng ký', 1),
            ('📷  Chấm công', 2),
            ('📊  Lịch sử', 3),
            ('📈  Thống kê', 4),
        ]

        for text, index in buttons:
            btn = QPushButton(text)
            btn.setFixedHeight(50)
            btn.clicked.connect(lambda checked, i=index: self._switch_page(i))
            self.buttons.append(btn)
            layout.addWidget(btn)

        layout.addStretch()  # đẩy các nút lên trên
        return sidebar
    
    def _switch_page(self, index):
        self.stack.setCurrentIndex(index)
        self._update_buttons(index)

    def _update_buttons(self, active_index):
        for i, btn in enumerate(self.buttons):
            if i == active_index:
                btn.setStyleSheet('''
                    QPushButton {
                        color: white;
                        background-color: #2980b9;
                        border: none;
                        text-align: left;
                        padding-left: 20px;
                        font-size: 14px;
                    }
                ''')
            else:
                btn.setStyleSheet('''
                    QPushButton {
                        color: white;
                        background-color: transparent;
                        border: none;
                        text-align: left;
                        padding-left: 20px;
                        font-size: 14px;
                    }
                    QPushButton:hover {
                        background-color: #34495e;
                    }
                ''')
    
    