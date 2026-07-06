from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QLabel
)
from PyQt6.QtCore import Qt
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure


class StatisticsPage(QWidget):
    def __init__(self):
        super().__init__()
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        # Tiêu đề
        title = QLabel('Thống kê báo cáo')
        title.setStyleSheet('font-size: 18px; font-weight: bold;')
        layout.addWidget(title)

        # Phần trên: 2 biểu đồ
        layout.addWidget(self._create_charts(), stretch=2)

        # Phần dưới: 3 stat card
        layout.addWidget(self._create_stats(), stretch=1)

    def _create_charts(self):
        widget = QWidget()
        layout = QHBoxLayout(widget)
        layout.setSpacing(20)

        # Biểu đồ 1: Pie chart
        layout.addWidget(self._create_pie_chart())

        # Biểu đồ 2: Bar chart
        layout.addWidget(self._create_bar_chart())

        return widget

    def _create_pie_chart(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)

        title = QLabel('Tỉ lệ điểm danh')
        title.setStyleSheet('font-size: 14px; font-weight: bold;')
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        # Matplotlib figure
        self.pie_figure = Figure(figsize=(4, 3), facecolor='white')
        self.pie_canvas = FigureCanvas(self.pie_figure)
        layout.addWidget(self.pie_canvas)

        # Vẽ pie chart mặc định
        self._draw_pie(attended=0, not_attended=0)

        return widget

    def _create_bar_chart(self):
        widget = QWidget()
        layout = QVBoxLayout(widget)

        title = QLabel('Điểm danh theo ngày trong tuần')
        title.setStyleSheet('font-size: 14px; font-weight: bold;')
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        # Matplotlib figure
        self.bar_figure = Figure(figsize=(4, 3), facecolor='white')
        self.bar_canvas = FigureCanvas(self.bar_figure)
        layout.addWidget(self.bar_canvas)

        # Vẽ bar chart mặc định
        self._draw_bar([0, 0, 0, 0, 0, 0, 0])

        return widget

    def _draw_pie(self, attended, not_attended):
        self.pie_figure.clear()
        ax = self.pie_figure.add_subplot(111)

        if attended == 0 and not_attended == 0:
            ax.pie([1], colors=['#dee2e6'], labels=['Chưa có dữ liệu'])
        else:
            ax.pie(
                [attended, not_attended],
                labels=['Đã điểm danh', 'Chưa điểm danh'],
                colors=['#2ecc71', '#e74c3c'],
                autopct='%1.1f%%',
                startangle=90
            )

        self.pie_canvas.draw()

    def _draw_bar(self, data):
        self.bar_figure.clear()
        ax = self.bar_figure.add_subplot(111)

        days = ['T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'CN']
        bars = ax.bar(days, data, color='#3498db', edgecolor='white')

        ax.set_xlabel('Ngày trong tuần')
        ax.set_ylabel('Số người')
        ax.set_ylim(0, max(data) + 5 if max(data) > 0 else 10)

        # Hiện số trên mỗi cột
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

        stats = [
            ('👥 Tổng sinh viên', '0', '#3498db'),
            ('✅ Đã chấm công', '0', '#2ecc71'),
            ('❌ Chưa chấm công', '0', '#e74c3c'),
        ]

        for title, value, color in stats:
            layout.addWidget(self._create_stat_card(title, value, color))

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
        return card

    def update_stats(self, total, attended, not_attended):
        """Cập nhật số liệu từ bên ngoài"""
        self._draw_pie(attended, not_attended)
        # TODO: cập nhật bar chart và stat card khi có data thật