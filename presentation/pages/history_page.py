from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QMenu
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from database.supabase_db import SupabaseDB

class LoadHistoryThread(QThread):
    data_signal = pyqtSignal(list)
    error_signal = pyqtSignal(str)

    def run(self):
        try:
            supabase = SupabaseDB()
            # list of (id, name, class, time)
            raw_data = supabase.get_attendance_history()

            formatted = []
            for student_id, name, class_name, time in raw_data:
                formatted_time = time.strftime('%H:%M:%S %d/%m/%Y') if hasattr(time, 'strftime') else str(time)
                formatted.append((student_id, name, class_name, formatted_time))

            self.data_signal.emit(formatted)
        except Exception as e:
            self.error_signal.emit(str(e))

class HistoryPage(QWidget):
    def __init__(self):
        super().__init__()
        self._init_ui()
        self.load_history()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        # Tiêu đề
        title = QLabel('Lịch sử chấm công')
        title.setStyleSheet('font-size: 18px; font-weight: bold;')
        layout.addWidget(title)

        # Toolbar
        layout.addWidget(self._create_toolbar())

        # Bảng lịch sử
        layout.addWidget(self._create_table())

    def _create_toolbar(self):
        widget = QWidget()
        layout = QHBoxLayout(widget)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(10)

        # Nút Lọc
        self.btn_filter = QPushButton('🔽  Lọc')
        self.btn_filter.setFixedHeight(40)
        self.btn_filter.setFixedWidth(120)
        self.btn_filter.setStyleSheet('''
            QPushButton {
                background-color: #3498db;
                color: white;
                border-radius: 6px;
                font-size: 13px;
            }
            QPushButton:hover { background-color: #2980b9; }
        ''')
        self.btn_filter.clicked.connect(self._show_filter_menu)
        layout.addWidget(self.btn_filter)

        # Nút Làm mới
        self.btn_refresh = QPushButton('🔄  Làm mới')
        self.btn_refresh.setFixedHeight(40)
        self.btn_refresh.setFixedWidth(130)
        self.btn_refresh.setStyleSheet('''
            QPushButton {
                background-color: #f39c12;
                color: white;
                border-radius: 6px;
                font-size: 13px;
            }
            QPushButton:hover { background-color: #d68910; }
            QPushButton:disabled { background-color: #bdc3c7; }
        ''')
        self.btn_refresh.clicked.connect(self.load_history)
        layout.addWidget(self.btn_refresh)

        # Nút Xuất báo cáo
        self.btn_export = QPushButton('📤  Xuất báo cáo')
        self.btn_export.setFixedHeight(40)
        self.btn_export.setFixedWidth(150)
        self.btn_export.setStyleSheet('''
            QPushButton {
                background-color: #2ecc71;
                color: white;
                border-radius: 6px;
                font-size: 13px;
            }
            QPushButton:hover { background-color: #27ae60; }
        ''')
        layout.addWidget(self.btn_export)

        layout.addStretch()

        self.status_label = QLabel('')
        self.status_label.setStyleSheet('font-size: 13px; color: #7f8c8d;')
        layout.addWidget(self.status_label)

        return widget

    def _create_table(self):
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels([
            'STT', 'Mã SV', 'Họ tên', 'Lớp', 'Thời gian'
        ])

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

        # Style bảng
        self.table.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.table.setAlternatingRowColors(True)
        self.table.verticalHeader().setVisible(False)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)

        return self.table

    def _show_filter_menu(self):
        menu = QMenu(self)
        menu.setStyleSheet('''
            QMenu {
                background-color: rgb(41,128,185);
                border: 1px solid #dee2e6;
                border-radius: 6px;
                padding: 5px;
            }
            QMenu::item {
                padding: 8px 20px;
                font-size: 13px;
            }
            QMenu::item:selected {
                background-color: #3498db;
                color: white;
                border-radius: 4px;
            }
        ''')

        action_date = menu.addAction('📅  Lọc theo ngày')
        action_class = menu.addAction('🏫  Lọc theo lớp')
        action_name = menu.addAction('👤  Lọc theo tên/mã SV')

        # Hiện menu ngay dưới nút Lọc
        menu.exec(self.btn_filter.mapToGlobal(
            self.btn_filter.rect().bottomLeft()
        ))

    def load_history(self):
        self.btn_refresh.setEnabled(False)
        self.status_label.setText('Đang tải dữ liệu...')

        self.load_history_thread = LoadHistoryThread()
        self.load_history_thread.data_signal.connect(self._on_history_loaded)
        self.load_history_thread.error_signal.connect(self._on_history_error)
        self.load_history_thread.start()

    def _on_history_loaded(self, records):
        self.update_table(records)
        self.btn_refresh.setEnabled(True)
        self.status_label.setText(f'Đã tải {len(records)} bản ghi')

    def _on_history_error(self, error_message):
        self.btn_refresh.setEnabled(True)
        self.status_label.setText('❌ Lỗi tải dữ liệu')
        print(f'Lỗi khi tải lịch sử điểm danh: {error_message}')

    def update_table(self, records):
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

    def closeEvent(self, event):
        if hasattr(self, 'load_thread') and self.load_thread.isRunning():
            self.load_thread.quit()
            self.load_thread.wait()
        event.accept()