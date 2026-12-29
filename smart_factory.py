import sys
import os
import random
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QWidget, QLabel, QPushButton,
    QLCDNumber, QVBoxLayout, QHBoxLayout, QGridLayout, QGroupBox, QFrame
)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont, QPixmap
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure


def load_pixmap(base_name, width, height):
    for ext in [".png", ".jpg", ".jpeg"]:
        path = base_name + ext
        if os.path.exists(path):
            return QPixmap(path).scaled(
                width, height, Qt.KeepAspectRatio, Qt.SmoothTransformation
            )
    return None


class SmartFactoryGUI(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Hệ thống Giám sát & Điều khiển Nhà xưởng - IoT")
        self.resize(1180, 700)
        self.setStyleSheet("background-color: #f4f6f9;")

        self.device_names = [
            "ĐÈN CHIẾU SÁNG XƯỞNG",
            "QUẠT THÔNG GIÓ",
            "MÁY BƠM LÀM MÁT",
            "CÒI CẢNH BÁO"
        ]
        self.device_img_keys = ["den", "quat", "bom", "coi"]
        self.device_states = [False, False, False, False]
        self.device_ui = []

        self.temp = 31.5
        self.hum = 62.0
        self.gas = 240.0
        self.step = 0

        self.x_data = []
        self.temp_data = []
        self.hum_data = []
        self.gas_data = []

        self.init_ui()

        self.timer = QTimer()
        self.timer.timeout.connect(self.update_simulation)
        self.timer.start(1000)

    def init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(15, 10, 15, 15)
        main_layout.setSpacing(12)

        main_layout.addWidget(self.create_header())

        body_layout = QHBoxLayout()
        body_layout.setSpacing(15)

        body_layout.addWidget(self.create_control_panel(), 3)
        body_layout.addWidget(self.create_sensor_panel(), 2)
        body_layout.addWidget(self.create_chart_panel(), 5)

        main_layout.addLayout(body_layout)

    def create_header(self):
        header_frame = QFrame()
        header_frame.setStyleSheet(
            "background-color: white; border: 1px solid #dcdcdc; border-radius: 8px;"
        )
        layout = QHBoxLayout(header_frame)
        layout.setContentsMargins(15, 10, 15, 10)

        logo_label = QLabel()
        logo_label.setFixedSize(85, 85)
        logo_label.setAlignment(Qt.AlignCenter)
        logo_pix = load_pixmap("logo_hcmute", 80, 80)
        if logo_pix:
            logo_label.setPixmap(logo_pix)
            logo_label.setStyleSheet("border: none;")
        else:
            logo_label.setText("HCMUTE")
            logo_label.setFont(QFont("Arial", 11, QFont.Bold))
            logo_label.setStyleSheet(
                "background-color: #004b8d; color: white; border-radius: 42px; border: none;"
            )

        title_layout = QVBoxLayout()
        lbl_school = QLabel("TRƯỜNG ĐẠI HỌC SƯ PHẠM KỸ THUẬT TP.HCM")
        lbl_school.setFont(QFont("Arial", 13, QFont.Bold))
        lbl_school.setStyleSheet("color: #004b8d; border: none;")
        lbl_school.setAlignment(Qt.AlignCenter)

        lbl_dept = QLabel("KHOA ĐIỆN - ĐIỆN TỬ  |  MÔN: CƠ SỞ VÀ ỨNG DỤNG IOT")
        lbl_dept.setFont(QFont("Arial", 10, QFont.Bold))
        lbl_dept.setStyleSheet("color: #333333; border: none;")
        lbl_dept.setAlignment(Qt.AlignCenter)

        lbl_topic = QLabel("GIAO DIỆN GIÁM SÁT & ĐIỀU KHIỂN NHÀ XƯỞNG THÔNG MINH")
        lbl_topic.setFont(QFont("Arial", 11, QFont.Bold))
        lbl_topic.setStyleSheet("color: #c0392b; border: none;")
        lbl_topic.setAlignment(Qt.AlignCenter)

        title_layout.addWidget(lbl_school)
        title_layout.addWidget(lbl_dept)
        title_layout.addWidget(lbl_topic)

        info_layout = QVBoxLayout()
        lbl_name = QLabel("SVTH: NGUYỄN SĨ QUỐC TUẤN")
        lbl_name.setFont(QFont("Arial", 10, QFont.Bold))
        lbl_name.setStyleSheet("color: #222222; border: none;")
        lbl_name.setAlignment(Qt.AlignRight | Qt.AlignVCenter)

        lbl_id = QLabel("MSSV: 25119175")
        lbl_id.setFont(QFont("Arial", 10, QFont.Bold))
        lbl_id.setStyleSheet("color: #555555; border: none;")
        lbl_id.setAlignment(Qt.AlignRight | Qt.AlignVCenter)

        info_layout.addWidget(lbl_name)
        info_layout.addWidget(lbl_id)

        avatar_label = QLabel()
        avatar_label.setFixedSize(75, 85)
        avatar_label.setAlignment(Qt.AlignCenter)
        avatar_pix = load_pixmap("avatar", 73, 83)
        if avatar_pix:
            avatar_label.setPixmap(avatar_pix)
            avatar_label.setStyleSheet("border: 1px solid #cccccc; border-radius: 4px;")
        else:
            avatar_label.setText("ẢNH\nSV")
            avatar_label.setFont(QFont("Arial", 9, QFont.Bold))
            avatar_label.setStyleSheet(
                "background-color: #e9ecef; color: #555555; border: 1px solid #cccccc; border-radius: 4px;"
            )

        layout.addWidget(logo_label)
        layout.addLayout(title_layout, 1)
        layout.addLayout(info_layout)
        layout.addSpacing(8)
        layout.addWidget(avatar_label)

        return header_frame

    def create_control_panel(self):
        group = QGroupBox("ĐIỀU KHIỂN THIẾT BỊ NHÀ XƯỞNG")
        group.setFont(QFont("Arial", 10, QFont.Bold))
        group.setStyleSheet(
            "QGroupBox { background-color: white; border: 1px solid #dcdcdc; border-radius: 8px; margin-top: 10px; padding-top: 15px; }"
            "QGroupBox::title { subcontrol-origin: margin; left: 12px; padding: 0 5px; color: #004b8d; }"
        )
        grid = QGridLayout(group)
        grid.setSpacing(12)
        grid.setContentsMargins(12, 15, 12, 12)

        for i, name in enumerate(self.device_names):
            card = QFrame()
            card.setStyleSheet(
                "background-color: #f9fafb; border: 1px solid #e0e0e0; border-radius: 6px;"
            )
            card_layout = QVBoxLayout(card)
            card_layout.setContentsMargins(10, 10, 10, 10)
            card_layout.setSpacing(8)

            lbl_name = QLabel(name)
            lbl_name.setFont(QFont("Arial", 9, QFont.Bold))
            lbl_name.setAlignment(Qt.AlignCenter)
            lbl_name.setWordWrap(True)
            lbl_name.setStyleSheet("color: #222222; border: none;")

            lbl_icon = QLabel()
            lbl_icon.setFixedHeight(75)
            lbl_icon.setAlignment(Qt.AlignCenter)
            lbl_icon.setStyleSheet("border: none;")

            lbl_status = QLabel("ĐANG TẮT")
            lbl_status.setFont(QFont("Arial", 9, QFont.Bold))
            lbl_status.setAlignment(Qt.AlignCenter)
            lbl_status.setFixedHeight(26)

            btn_layout = QHBoxLayout()
            btn_on = QPushButton("ON")
            btn_off = QPushButton("OFF")
            btn_on.setFont(QFont("Arial", 9, QFont.Bold))
            btn_off.setFont(QFont("Arial", 9, QFont.Bold))
            btn_on.setFixedHeight(32)
            btn_off.setFixedHeight(32)
            btn_on.setCursor(Qt.PointingHandCursor)
            btn_off.setCursor(Qt.PointingHandCursor)

            btn_on.clicked.connect(lambda _, idx=i: self.set_device(idx, True))
            btn_off.clicked.connect(lambda _, idx=i: self.set_device(idx, False))

            btn_layout.addWidget(btn_on)
            btn_layout.addWidget(btn_off)

            card_layout.addWidget(lbl_name)
            card_layout.addWidget(lbl_icon)
            card_layout.addWidget(lbl_status)
            card_layout.addLayout(btn_layout)

            self.device_ui.append((lbl_icon, lbl_status, btn_on, btn_off))
            self.refresh_device_style(i)

            row = i // 2
            col = i % 2
            grid.addWidget(card, row, col)

        return group

    def create_sensor_panel(self):
        group = QGroupBox("THÔNG SỐ CẢM BIẾN")
        group.setFont(QFont("Arial", 10, QFont.Bold))
        group.setStyleSheet(
            "QGroupBox { background-color: white; border: 1px solid #dcdcdc; border-radius: 8px; margin-top: 10px; padding-top: 15px; }"
            "QGroupBox::title { subcontrol-origin: margin; left: 12px; padding: 0 5px; color: #004b8d; }"
        )
        layout = QVBoxLayout(group)
        layout.setSpacing(15)
        layout.setContentsMargins(15, 15, 15, 15)

        self.lcd_temp = self.create_sensor_box(layout, "NHIỆT ĐỘ (°C)", "#e74c3c")
        self.lcd_hum = self.create_sensor_box(layout, "ĐỘ ẨM (%)", "#2980b9")
        self.lcd_gas = self.create_sensor_box(layout, "NỒNG ĐỘ GAS (ppm)", "#d35400")

        self.lbl_gas_alert = QLabel("Môi trường bình thường")
        self.lbl_gas_alert.setFont(QFont("Arial", 9, QFont.Bold))
        self.lbl_gas_alert.setAlignment(Qt.AlignCenter)
        self.lbl_gas_alert.setFixedHeight(32)
        self.lbl_gas_alert.setStyleSheet(
            "background-color: #d4edda; color: #155724; border-radius: 5px;"
        )
        layout.addWidget(self.lbl_gas_alert)

        return group

    def create_sensor_box(self, parent_layout, title, color):
        box = QFrame()
        box.setStyleSheet(
            "background-color: #f9fafb; border: 1px solid #e0e0e0; border-radius: 6px;"
        )
        vbox = QVBoxLayout(box)
        vbox.setContentsMargins(10, 8, 10, 10)

        lbl = QLabel(title)
        lbl.setFont(QFont("Arial", 9, QFont.Bold))
        lbl.setAlignment(Qt.AlignCenter)
        lbl.setStyleSheet(f"color: {color}; border: none;")

        lcd = QLCDNumber()
        lcd.setDigitCount(5)
        lcd.setSegmentStyle(QLCDNumber.Flat)
        lcd.setFixedHeight(55)
        lcd.setStyleSheet(
            f"background-color: white; color: {color}; border: 1px solid #cccccc; border-radius: 4px;"
        )

        vbox.addWidget(lbl)
        vbox.addWidget(lcd)
        parent_layout.addWidget(box)
        return lcd

    def create_chart_panel(self):
        group = QGroupBox("BIỂU ĐỒ GIÁM SÁT THỜI GIAN THỰC")
        group.setFont(QFont("Arial", 10, QFont.Bold))
        group.setStyleSheet(
            "QGroupBox { background-color: white; border: 1px solid #dcdcdc; border-radius: 8px; margin-top: 10px; padding-top: 15px; }"
            "QGroupBox::title { subcontrol-origin: margin; left: 12px; padding: 0 5px; color: #004b8d; }"
        )
        layout = QVBoxLayout(group)
        layout.setSpacing(8)
        layout.setContentsMargins(10, 12, 10, 10)

        self.fig1 = Figure(figsize=(5, 2.5), dpi=90)
        self.canvas1 = FigureCanvas(self.fig1)
        self.ax1 = self.fig1.add_subplot(111)

        self.fig2 = Figure(figsize=(5, 2.5), dpi=90)
        self.canvas2 = FigureCanvas(self.fig2)
        self.ax2 = self.fig2.add_subplot(111)

        layout.addWidget(self.canvas1)
        layout.addWidget(self.canvas2)

        return group

    def set_device(self, index, state):
        self.device_states[index] = state
        self.refresh_device_style(index)

    def refresh_device_style(self, index):
        lbl_icon, lbl_status, btn_on, btn_off = self.device_ui[index]
        key = self.device_img_keys[index]
        is_on = self.device_states[index]

        img_name = f"{key}_on" if is_on else f"{key}_off"
        pix = load_pixmap(img_name, 70, 70)
        if pix:
            lbl_icon.setPixmap(pix)
        else:
            lbl_icon.clear()
            lbl_icon.setText(f"[{img_name}]")
            lbl_icon.setFont(QFont("Arial", 8))

        if is_on:
            lbl_status.setText("ĐANG BẬT")
            lbl_status.setStyleSheet(
                "background-color: #d4edda; color: #155724; border-radius: 4px; border: none;"
            )
            btn_on.setStyleSheet(
                "background-color: #28a745; color: white; border-radius: 4px; border: none;"
            )
            btn_off.setStyleSheet(
                "background-color: #e0e0e0; color: #333333; border-radius: 4px; border: none;"
            )
        else:
            lbl_status.setText("ĐANG TẮT")
            lbl_status.setStyleSheet(
                "background-color: #e2e3e5; color: #383d41; border-radius: 4px; border: none;"
            )
            btn_on.setStyleSheet(
                "background-color: #e0e0e0; color: #333333; border-radius: 4px; border: none;"
            )
            btn_off.setStyleSheet(
                "background-color: #dc3545; color: white; border-radius: 4px; border: none;"
            )

    def update_simulation(self):
        self.step += 1

        if self.device_states[2]:
            self.temp += random.uniform(-0.8, 0.1)
        else:
            self.temp += random.uniform(-0.4, 0.6)
        self.temp = max(20.0, min(48.0, self.temp))

        self.hum += random.uniform(-1.2, 1.2)
        self.hum = max(35.0, min(85.0, self.hum))

        if self.device_states[1]:
            self.gas += random.uniform(-25.0, 5.0)
        else:
            self.gas += random.uniform(-10.0, 22.0)
        self.gas = max(120.0, min(550.0, self.gas))

        self.lcd_temp.display(f"{self.temp:.1f}")
        self.lcd_hum.display(f"{self.hum:.1f}")
        self.lcd_gas.display(f"{self.gas:.0f}")

        if self.gas >= 400:
            self.lbl_gas_alert.setText("CẢNH BÁO: RÒ RỈ KHÍ GAS!")
            self.lbl_gas_alert.setStyleSheet(
                "background-color: #f8d7da; color: #721c24; border-radius: 5px;"
            )
        else:
            self.lbl_gas_alert.setText("Môi trường bình thường")
            self.lbl_gas_alert.setStyleSheet(
                "background-color: #d4edda; color: #155724; border-radius: 5px;"
            )

        self.x_data.append(self.step)
        self.temp_data.append(self.temp)
        self.hum_data.append(self.hum)
        self.gas_data.append(self.gas)

        if len(self.x_data) > 20:
            self.x_data.pop(0)
            self.temp_data.pop(0)
            self.hum_data.pop(0)
            self.gas_data.pop(0)

        self.draw_charts()

    def draw_charts(self):
        self.ax1.clear()
        self.ax1.plot(self.x_data, self.temp_data, color="#e74c3c", marker="o", markersize=3, label="Nhiệt độ (°C)")
        self.ax1.plot(self.x_data, self.hum_data, color="#2980b9", marker="s", markersize=3, label="Độ ẩm (%)")
        self.ax1.set_title("Biểu đồ Nhiệt độ & Độ ẩm", fontsize=9, fontweight="bold")
        self.ax1.set_ylim(0, 100)
        self.ax1.grid(True, linestyle="--", alpha=0.5)
        self.ax1.legend(loc="upper right", fontsize=8)
        self.fig1.tight_layout()
        self.canvas1.draw()

        self.ax2.clear()
        self.ax2.plot(self.x_data, self.gas_data, color="#d35400", marker="^", markersize=3, label="Khí Gas (ppm)")
        self.ax2.axhline(400, color="red", linestyle="--", linewidth=1, label="Ngưỡng cảnh báo (400)")
        self.ax2.set_title("Biểu đồ Nồng độ Khí Gas", fontsize=9, fontweight="bold")
        self.ax2.set_ylim(0, 600)
        self.ax2.grid(True, linestyle="--", alpha=0.5)
        self.ax2.legend(loc="upper right", fontsize=8)
        self.fig2.tight_layout()
        self.canvas2.draw()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = SmartFactoryGUI()
    window.show()
    sys.exit(app.exec_())
