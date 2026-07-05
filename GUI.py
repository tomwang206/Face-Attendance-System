import sys
from PyQt6.QtWidgets import QApplication, QMainWindow, QLabel

app = QApplication(sys.argv)

window = QMainWindow()
window.setWindowTitle('Face Attendance System')
window.setFixedSize(800, 600)

label = QLabel('Xin chào!', window)
label.move(350, 280)

window.show()
sys.exit(app.exec())