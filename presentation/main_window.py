import httpx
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
    error_signal = pyqtSignal(str)
   
    def run(self):
        try:
            response = httpx.get('http://127.0.0.1:8000/attendance/history', timeout=10)
            response.raise_for_status()  
            raw_records = response.json()   
            records = [
                (record['student_id'], record['name'], record['cl'], record['time'])
                for record in raw_records
            ]

            self.data_signal.emit(records)
        
        except httpx.HTTPError as e:
            self.error_signal.emit(f'Lỗi kết nối API: {e}')

class LoadStatsThread(QThread):
    data_signal = pyqtSignal(dict)
    error_signal = pyqtSignal(str)

    def run(self):
        try:
            response = httpx.get('http://127.0.0.1:8000/statistics', timeout=10)
            response.raise_for_status()
            stats = response.json()
            self.data_signal.emit(stats)

        except httpx.HTTPError as e:
            self.error_signal.emit(f'Lỗi kết nối API: {e}')

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle('Face Attendance System')
        self.setFixedSize(1200, 700)
        self.buttons = []
        self.init_load_history = True
        self.init_load_stats = True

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

        self._init_load()
        self.register_page.data_changed_signal.connect(self._init_load)
        self.attendance_page.data_changed_signal.connect(self._init_load)
        
        self.statistic_page.refresh_requested.connect(self._refresh_stats)
        self.history_page.refresh_requested.connect(self._refresh_history)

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

    def _load_history(self):
        self.load_history_thread = LoadHistoryThread()
        self.load_history_thread.data_signal.connect(self._on_load_history)
        self.load_history_thread.error_signal.connect(self._on_load_error) 
        self.load_history_thread.start()

    def _on_load_history(self, records):
        if self.init_load_history:
            self.history_page.update_table(records)
            self.init_load_history = False

        self.home_page.update_recent_table(records[:8])
    
    def _refresh_history(self):
        self.history_page.btn_refresh.setEnabled(False)
        self.history_page.status_label.setText('Đang tải dữ liệu...')
        self.refresh_history_thread = LoadHistoryThread()
        self.refresh_history_thread.data_signal.connect(self._on_refresh_history)
        self.refresh_history_thread.start()
    
    def _on_refresh_history(self, records):
        self.history_page.update_table(records)
        self.history_page.btn_refresh.setEnabled(True)
        self.history_page.status_label.setText(f'Đã tải {len(records)} bản ghi')
    
    def _load_stats(self):
        self.load_stats_thread = LoadStatsThread()
        self.load_stats_thread.data_signal.connect(self._on_load_stats)
        self.load_stats_thread.error_signal.connect(self._on_load_error)
        self.load_stats_thread.start()

    def _on_load_stats(self, stats):
        if self.init_load_stats:
            self.statistic_page.on_stats_loaded(stats)
            self.init_load_stats = False

        total = stats['total_students']
        attended = stats['today_attended']
        not_attended = stats['not_attended']
        self.home_page.update_stats(total, attended, not_attended)

    def _refresh_stats(self):
        self.statistic_page.btn_refresh.setEnabled(False)
        self.refresh_stats_thread = LoadStatsThread()
        self.refresh_stats_thread.data_signal.connect(self._on_refresh_stats)
        self.refresh_stats_thread.start()

    def _on_refresh_stats(self, stats):
        self.statistic_page.on_stats_loaded(stats)
        self.statistic_page.btn_refresh.setEnabled(True)

    def _init_load(self):
        self._load_stats()
        self._load_history()

    def _on_load_error(self, mess):
            print(f'Lỗi: {mess}')
    

