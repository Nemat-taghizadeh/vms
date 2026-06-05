from PySide6.QtWidgets import (
    QWidget,
    QHBoxLayout,
    QPushButton,
    QLabel,
    QSlider
)
from PySide6.QtCore import Qt


class Timeline(QWidget):
    """
    Timeline ساده برای کنترل Playback
    """

    def __init__(self):
        super().__init__()

        self.setFixedHeight(70)

        layout = QHBoxLayout()
        layout.setContentsMargins(10, 5, 10, 5)
        layout.setSpacing(10)

        # ----- Play / Pause -----
        self.play_btn = QPushButton("▶")
        self.play_btn.setCheckable(True)

        layout.addWidget(self.play_btn)

        # ----- Time Label -----
        self.time_label = QLabel("00:00:00")
        self.time_label.setMinimumWidth(80)

        layout.addWidget(self.time_label)

        # ----- Timeline Slider -----
        self.slider = QSlider(Qt.Orientation.Horizontal)
        self.slider.setMinimum(0)
        self.slider.setMaximum(24 * 60 * 60)  # یک روز

        layout.addWidget(self.slider)

        # ----- Zoom Controls -----
        self.zoom_out_btn = QPushButton("-")
        self.zoom_in_btn = QPushButton("+")

        layout.addWidget(self.zoom_out_btn)
        layout.addWidget(self.zoom_in_btn)

        self.setLayout(layout)

        # اتصال سیگنال‌ها
        self.slider.valueChanged.connect(self.update_time_label)

    # ------------------------------------------------

    def update_time_label(self, value):
        """
        تبدیل ثانیه به HH:MM:SS
        """
        h = value // 3600
        m = (value % 3600) // 60
        s = value % 60

        self.time_label.setText(f"{h:02}:{m:02}:{s:02}")
