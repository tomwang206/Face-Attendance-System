from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton
)
from PyQt6.QtCore import Qt, QThread, pyqtSignal
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.patches as mpatches
from datetime import datetime, timedelta
from database.supabase_db import SupabaseDB

class LoadStatsThread(QThread):
    data_signal = pyqtSignal(dict)
    error_signal = pyqtSignal(str)

    def run(self):
        try:
            supabase = SupabaseDB()
            stats = supabase.get_statistics()
            self.data_signal.emit(stats)
        except Exception as e:
            self.error_signal.emit(str(e))

class StatisticsPage(QWidget):
    def __init__(self):
        super().__init__()
        self._init_ui()
        self.load_stats()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        # Tiêu đề + nút làm mới
        header = QHBoxLayout()
        title = QLabel('Thống kê dữ liệu chấm công')
        title.setStyleSheet('font-size: 18px; font-weight: bold;')
        header.addWidget(title)
        header.addStretch()

        self.btn_refresh = QPushButton('🔄  Làm mới')
        self.btn_refresh.setFixedHeight(36)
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
        self.btn_refresh.clicked.connect(self.load_stats)
        header.addWidget(self.btn_refresh)
        layout.addLayout(header)

        # Phần trên: 2 biểu đồ
        layout.addWidget(self._create_charts(), stretch=2)

        # Phần dưới: 3 stat card
        layout.addWidget(self._create_stats(), stretch=1)

    def _create_charts(self):
        widget = QWidget()
        layout = QHBoxLayout(widget)
        layout.setSpacing(20)

        layout.addWidget(self._create_pie_chart())
        layout.addWidget(self._create_bar_chart())

        return widget

    def _create_pie_chart(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)

        title = QLabel('Tỉ lệ điểm danh hôm nay')
        title.setStyleSheet('font-size: 14px; font-weight: bold;')
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        self.pie_figure = Figure(figsize=(4, 3), facecolor='white')
        self.pie_canvas = FigureCanvas(self.pie_figure)
        layout.addWidget(self.pie_canvas)

        self._draw_pie(attended=0, not_attended=0)

        return widget
    
    def _draw_pie(self, attended, not_attended):
        self.pie_figure.clear()
        ax = self.pie_figure.add_subplot(111)

        if attended == 0 and not_attended == 0:
            ax.pie([1], colors=['#dee2e6'])
            legend_patches = [mpatches.Patch(color='#dee2e6', label='Chưa có dữ liệu')]

        else:
            all_data = [attended, not_attended]
            all_colors = ['#2ecc71', '#e74c3c']

            data = [v for v in all_data if v > 0]
            colors = [c for v, c in zip(all_data, all_colors) if v > 0]

            if len(data) == 1:
                # Chỉ có 1 màu (100% hoặc 0%) -> tự vẽ số ở chính giữa tâm
                ax.pie(data, colors=colors, startangle=90)
                percent = 100.0
                ax.text(
                    0, 0, f'{percent:.1f}%',
                    ha='center', va='center',
                    fontsize=16, fontweight='bold', color='white'
                )
            else:
                # Có đủ 2 màu -> giữ autopct mặc định, tự nằm giữa mỗi lát cắt
                ax.pie(
                    data,
                    colors=colors,
                    autopct='%1.1f%%',
                    startangle=90,
                    textprops={'color': 'white', 'fontweight': 'bold'}
                )

            legend_patches = [
                mpatches.Patch(color='#2ecc71', label='Đã điểm danh'),
                mpatches.Patch(color='#e74c3c', label='Chưa điểm danh'),
            ]

        ax.legend(
            handles=legend_patches,
            loc='lower right',
            bbox_to_anchor=(1.3, -0.1),
            fontsize=9,
            frameon=False
        )

        self.pie_canvas.draw()

    def _create_bar_chart(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)

        title = QLabel('Điểm danh theo ngày trong tuần')
        title.setStyleSheet('font-size: 14px; font-weight: bold;')
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        self.bar_figure = Figure(figsize=(4, 3), facecolor='white')
        self.bar_canvas = FigureCanvas(self.bar_figure)
        layout.addWidget(self.bar_canvas)

        self._draw_bar([0, 0, 0, 0, 0, 0, 0])

        return widget

    def _draw_bar(self, data):
        self.bar_figure.clear()
        ax = self.bar_figure.add_subplot(111)

        days = ['T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'CN']
        bars = ax.bar(days, data, color='#3498db', edgecolor='white')

        ax.set_xlabel('Ngày trong tuần')
        ax.set_ylabel('Số người')
        ax.set_ylim(0, max(data) + 5 if max(data) > 0 else 10)

        for bar, value in zip(bars, data):
            if value > 0:
                ax.text(
                    bar.get_x() + bar.get_width() / 2,
                    bar.get_height() + 0.2,
                    str(value),
                    ha='center', va='bottom', fontsize=9
                )

        self.bar_figure.tight_layout()
        self.bar_canvas.draw()

    def _create_stats(self):
        widget = QWidget()
        layout = QHBoxLayout(widget)
        layout.setSpacing(20)

        # Lưu lại reference tới value_label để update sau này
        self.stat_cards = {}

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
        value_label.setStyleSheet('color: white; font-size: 28px; font-weight: bold;')
        value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        title_label = QLabel(title)
        title_label.setStyleSheet('color: white; font-size: 13px;')
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(value_label)
        layout.addWidget(title_label)
        return card, value_label

    def load_stats(self):
        self.btn_refresh.setEnabled(False)

        self.load_thread = LoadStatsThread()
        self.load_thread.data_signal.connect(self._on_stats_loaded)
        self.load_thread.error_signal.connect(self._on_stats_error)
        self.load_thread.start()

    def _on_stats_loaded(self, stats):
        total = stats['total_students']
        attended = stats['today_attended']
        not_attended = max(total - attended, 0)

        # Cập nhật pie chart + stat card
        self._draw_pie(attended, not_attended)
        self.stat_cards['total'].setText(str(total))
        self.stat_cards['attended'].setText(str(attended))
        self.stat_cards['not_attended'].setText(str(not_attended))

        # Cập nhật bar chart theo tuần
        week_counts = self._map_week_data(stats['week_rows'])
        self._draw_bar(week_counts)

        self.btn_refresh.setEnabled(True)

    def _on_stats_error(self, error_message):
        self.btn_refresh.setEnabled(True)
        print(f'Lỗi khi tải thống kê: {error_message}')

    def _map_week_data(self, week_rows):
        """Chuyển list (date, count) từ DB thành mảng 7 phần tử theo thứ tự T2->CN"""
        # Tính ngày thứ 2 của tuần hiện tại (giờ local máy chạy app)
        today = datetime.now().date()
        monday = today - timedelta(days=today.weekday())

        counts = [0] * 7
        row_dict = {row[0]: row[1] for row in week_rows}

        for i in range(7):
            day = monday + timedelta(days=i)
            counts[i] = row_dict.get(day, 0)

        return counts