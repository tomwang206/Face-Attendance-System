import sys
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget,
    QHBoxLayout, QVBoxLayout, QPushButton,
    QStackedWidget, QLabel
)
from PyQt6.QtCore import Qt

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Face Attendance System')
        self.setFixedSize(1200, 700)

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
        self.home_page = QLabel('Trang chủ')
        self.register_page = QLabel('Đăng ký')
        self.attendance_page = QLabel('Chấm công')
        self.history_page = QLabel('Lịch sử')
        self.statistic_page = QLabel('Thống kê')

        self.stack.addWidget(self.home_page)
        self.stack.addWidget(self.register_page)
        self.stack.addWidget(self.attendance_page)
        self.stack.addWidget(self.history_page)
        self.stack.addWidget(self.statistic_page)

        # Mặc định hiện trang chủ
        self.stack.setCurrentIndex(0)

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

            btn.clicked.connect(lambda checked, i=index: self.stack.setCurrentIndex(i))
            layout.addWidget(btn)

        layout.addStretch()  # đẩy các nút lên trên
        return sidebar


if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())