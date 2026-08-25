import pandas as pd
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QHeaderView, QMenu, 
    QDialog, QRadioButton, QLineEdit, QFrame,
    QMessageBox, QFileDialog
)
from PyQt6.QtCore import Qt, pyqtSignal

class FileExportDialog(QDialog):
    def __init__(self, data = None):
        super().__init__()

        self.data = data if data is not None else []

        self.setWindowTitle('Xuất File báo cáo')
        self.setFixedSize(420,260)
        layout = QVBoxLayout()
        layout.setSpacing(12)

        title = QLabel("TÙY CHỌN XUẤT BÁO CÁO")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 14px; font-weight: bold; color: #1e3a8a;")
        layout.addWidget(title)

        format = QLabel("1. Chọn định dạng file:")
        format.setStyleSheet("font-weight: bold;")
        layout.addWidget(format)

        option = QHBoxLayout()
        self.excel = QRadioButton("Excel (.xlsx)")
        self.csv = QRadioButton("CSV (.csv)")
        self.excel.setChecked(True)  # Mặc định chọn Excel
        
        option.addWidget(self.excel)
        option.addWidget(self.csv)
        option.addStretch()
        layout.addLayout(option)

        path_label = QLabel("2. Chọn nơi lưu file:")
        path_label.setStyleSheet("font-weight: bold;")
        layout.addWidget(path_label)
        
        path_layout = QHBoxLayout()
        self.txt_path = QLineEdit()
        self.txt_path.setPlaceholderText("Chưa chọn đường dẫn...")
        self.txt_path.setReadOnly(True)  # Không cho gõ tay, bắt buộc bấm chọn
        
        self.btn_browse = QPushButton("Chọn nơi lưu...")
        self.btn_browse.clicked.connect(self.select_save_path)
        
        path_layout.addWidget(self.txt_path)
        path_layout.addWidget(self.btn_browse)
        layout.addLayout(path_layout)

        # Đường kẻ ngang trang trí
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setFrameShadow(QFrame.Shadow.Sunken)
        layout.addWidget(line)

        # 4. Nút bấm Xuất & Hủy
        btn_layout = QHBoxLayout()
        self.btn_export = QPushButton("Xuất Báo Cáo")
        self.btn_cancel = QPushButton("Hủy")
        
        # Nút xuất làm nổi bật bằng màu xanh
        self.btn_export.setStyleSheet("background-color: #2563eb; color: white; font-weight: bold; padding: 6px 12px;")
        self.btn_cancel.setStyleSheet("padding: 6px 12px;")
        
        self.btn_export.clicked.connect(self.execute_export)
        self.btn_cancel.clicked.connect(self.reject)  # Đóng cửa sổ khi bấm Hủy
        
        btn_layout.addStretch()
        btn_layout.addWidget(self.btn_export)
        btn_layout.addWidget(self.btn_cancel)
        layout.addLayout(btn_layout)
        
        self.setLayout(layout)

    def select_save_path(self):
        if self.excel.isChecked():
            file_filter = "Excel Files (*.xlsx)"
            default_name = "bao_cao.xlsx"
        else:
            file_filter = "CSV Files (*.csv)"
            default_name = "bao_cao.csv"

        file_path, _ = QFileDialog.getSaveFileName(
            self, "Chọn nơi lưu file", default_name, file_filter
        )
        if file_path:
            self.txt_path.setText(file_path)

    def execute_export(self):
        file_path = self.txt_path.text().strip()
        
        if not file_path:
            QMessageBox.warning(self, "Cảnh báo", "Vui lòng chọn nơi lưu file trước khi xuất!")
            return
        
        try:
            df = pd.DataFrame(self.data, columns=['Mã sv', 'Họ tên', 'Lớp', 'Thời gian điểm danh'])
            df.insert(loc=0, column='STT', value=range(1, len(df)+1))
            if self.excel.isChecked():
                if not file_path.endswith('.xlsx'):
                    file_path += '.xlsx'
                df.to_excel(file_path, index=False)
            else:
                if not file_path.endswith('.csv'):
                    file_path += '.csv'
                # encoding='utf-8-sig' để mở file CSV trên Excel không bị lỗi phông tiếng Việt
                df.to_csv(file_path, index=False, encoding='utf-8-sig')
                
            QMessageBox.information(
                self, 
                "Thành công", 
                f"Xuất báo cáo thành công!"
            )
            self.accept()  # Đóng cửa sổ con sau khi hoàn tất
            
        except Exception as e:
            QMessageBox.critical(
                self, 
                "Lỗi Xuất File", 
                f"Không thể xuất file báo cáo!\n\nChi tiết lỗi: {str(e)}"
            )

class HistoryPage(QWidget):
    refresh_requested = pyqtSignal()

    def __init__(self):
        super().__init__()
        self._init_ui()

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
        self.btn_refresh.clicked.connect(self.refresh_requested.emit)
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
        self.btn_export.clicked.connect(self.on_export)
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

    def update_table(self, records):
        self.data = records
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

    def on_export(self):
        dialog = FileExportDialog(self.data)
        dialog.exec()