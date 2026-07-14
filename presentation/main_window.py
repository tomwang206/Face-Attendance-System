from PyQt6.QtWidgets import (
    QMainWindow, QWidget,
    QHBoxLayout, QVBoxLayout, QPushButton,
    QStackedWidget, QLabel
)
from database.supabase_db import SupabaseDB
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from presentation.pages.home_page import HomePage
from presentation.pages.register_page import RegisterPage
from presentation.pages.attendance_page import AttendancePage
from presentation.pages.history_page import HistoryPage
from presentation.pages.statistics_page import StatisticsPage

class LoadHistoryThread(QThread):
    data_signal = pyqtSignal(list)
   
    def run(self):
        supabase = SupabaseDB()
        # list of (id, name, class, time)
        raw_data = supabase.get_attendance_history()

        formatted = []
        for student_id, name, class_name, time in raw_data:
            formatted_time = time.strftime('%H:%M:%S %d/%m/%Y') if hasattr(time, 'strftime') else str(time)
            formatted.append((student_id, name, class_name, formatted_time))

        self.data_signal.emit(formatted)
        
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

        self._load_shared_history()
        self.history_page.refresh_requested.connect(self._refresh_history)
        self.register_page.data_changed_signal.connect(self._load_shared_history)
        self.attendance_page.data_changed_signal.connect(self._load_shared_history)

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

    def _load_shared_history(self):
        self.shared_load_thread = LoadHistoryThread()
        self.shared_load_thread.data_signal.connect(self._on_shared_history_loaded)
        self.shared_load_thread.start()

    def _on_shared_history_loaded(self, records):
        self.home_page.update_recent_table(records[:8])
        self.history_page.update_table(records)
    
    def _refresh_history(self):
        self.history_page.btn_refresh.setEnabled(False)
        self.history_page.status_label.setText('Đang tải dữ liệu...')
        self.shared_load_thread = LoadHistoryThread()
        self.shared_load_thread.data_signal.connect(self._on_refresh_history)
        self.shared_load_thread.start()
    
    def _on_refresh_history(self, records):
        self.history_page.update_table(records)
        self.history_page.btn_refresh.setEnabled(True)
        self.history_page.status_label.setText(f'Đã tải {len(records)} bản ghi')
    