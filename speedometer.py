import sys
import math
import multiprocessing
from PyQt6.QtWidgets import QApplication, QWidget
from PyQt6.QtGui import QPainter, QPen, QFont, QColor, QLinearGradient, QBrush
from PyQt6.QtCore import Qt, QTimer

class Speedometer(QWidget):
    def __init__(self, shared_data):
        super().__init__()
        self.shared_data = shared_data  # Get shared memory
        self.speed = 0
        self.target_speed = 0
        self.helmet_detected = True  # Default: Helmet detected

        self.setWindowTitle("Speedometer")
        self.setGeometry(300, 100, 500, 500)

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.smooth_speed_update)
        self.timer.start(30)  # Update every 30ms

        self.update_timer = QTimer(self)
        self.update_timer.timeout.connect(self.update_speed_from_shared_data)
        self.update_timer.start(100)  # Check for updates every 100ms

    def smooth_speed_update(self):
        """Smoothly animate the speedometer needle."""
        if self.speed < self.target_speed:
            self.speed += 1
        elif self.speed > self.target_speed:
            self.speed -= 1
        self.update()

    def update_speed_from_shared_data(self):
        """Fetch speed and helmet status from shared memory."""
        self.target_speed = self.shared_data["speed"]
        self.helmet_detected = self.shared_data["helmet"]
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        center_x, center_y = self.width() // 2, self.height() // 2
        radius = 180  

        # Background Gradient
        gradient = QLinearGradient(0, 0, 0, self.height())
        gradient.setColorAt(0, QColor("#141E30"))  
        gradient.setColorAt(1, QColor("#243B55"))  
        painter.setBrush(QBrush(gradient))
        painter.drawRect(0, 0, self.width(), self.height())

        # Speedometer Outer Circle
        painter.setPen(QPen(QColor("#00FFFF"), 6))  
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawEllipse(center_x - radius, center_y - radius, radius * 2, radius * 2)

        # Speedometer Scale
        for i in range(0, 110, 10):  
            angle = 225 - (i / 100) * 270
            radian = math.radians(angle)
            x1 = center_x + math.cos(radian) * (radius - 20)
            y1 = center_y - math.sin(radian) * (radius - 20)
            x2 = center_x + math.cos(radian) * (radius - 40)
            y2 = center_y - math.sin(radian) * (radius - 40)
            painter.setPen(QPen(QColor("#FFFFFF"), 3))
            painter.drawLine(int(x1), int(y1), int(x2), int(y2))

            text_x = center_x + math.cos(radian) * (radius - 60)
            text_y = center_y - math.sin(radian) * (radius - 60)
            painter.setFont(QFont("Arial", 12, QFont.Weight.Bold))
            painter.setPen(QColor("#00FFFF"))
            painter.drawText(int(text_x) - 10, int(text_y) + 5, f"{i}")

        # Needle
        needle_angle = 225 - (self.speed / 100) * 270
        radian = math.radians(needle_angle)
        x_needle = center_x + math.cos(radian) * (radius - 50)
        y_needle = center_y - math.sin(radian) * (radius - 50)
        painter.setPen(QPen(QColor("#FF4500"), 6))
        painter.drawLine(center_x, center_y, int(x_needle), int(y_needle))

        # Speed Text (Centered)
        speed_text = f"{self.speed} km/h"
        font = QFont("Arial", 24, QFont.Weight.Bold)
        painter.setFont(font)
        painter.setPen(QColor("#00FFFF"))

        text_width = painter.fontMetrics().horizontalAdvance(speed_text)
        painter.drawText(center_x - text_width // 2, center_y + 100, speed_text)  # Centered

        # Helmet Status Text (Below Speed)
        painter.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        painter.setPen(QColor("#FFFFFF"))
        helmet_status = "Helmet" if self.helmet_detected else "No Helmet"
        text_width = painter.fontMetrics().horizontalAdvance(helmet_status)
        painter.drawText(center_x - text_width // 2, center_y + 140, helmet_status)  # Centered below speed

if __name__ == "__main__":
    app = QApplication(sys.argv)
    shared_data = {"speed": 0, "helmet": True}  
    window = Speedometer(shared_data)
    window.show()
    sys.exit(app.exec())  
