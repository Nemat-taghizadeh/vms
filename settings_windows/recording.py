from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QGroupBox, QLabel,
    QCheckBox, QComboBox, QSpinBox, QLineEdit, QPushButton,
    QFileDialog, QMessageBox, QFormLayout
)
from PySide6.QtCore import Qt


class RecordingSettingsDialog(QDialog):
    """
    Dialog for configuring recording settings in VMS.
    Stores settings in a dictionary passed from parent or loads defaults.
    """

    def __init__(self, parent=None, settings=None):
        super().__init__(parent)
        self.settings = settings if settings is not None else {}

        self.setWindowTitle("Recording Settings")
        self.resize(560, 420)
        self.setMinimumSize(520, 400)
        self.setLayoutDirection(Qt.RightToLeft)

        self._build_ui()
        self._load_settings()
        self._apply_styles()

    def _build_ui(self):
        main_layout = QVBoxLayout(self)
        main_layout.setSpacing(12)

        # --- Recording options ---
        recording_group = QGroupBox("Recording Options")
        recording_form = QFormLayout(recording_group)

        self.enable_recording = QCheckBox("Enable recording")
        self.record_mode = QComboBox()
        self.record_mode.addItems([
            "Continuous",
            "Motion Detection",
            "Scheduled"
        ])

        self.quality_combo = QComboBox()
        self.quality_combo.addItems([
            "Low",
            "Medium",
            "High",
            "Ultra"
        ])

        self.fps_spin = QSpinBox()
        self.fps_spin.setRange(1, 120)
        self.fps_spin.setValue(25)

        self.bitrate_spin = QSpinBox()
        self.bitrate_spin.setRange(256, 50000)
        self.bitrate_spin.setSuffix(" kbps")
        self.bitrate_spin.setValue(4000)

        recording_form.addRow("Enable:", self.enable_recording)
        recording_form.addRow("Mode:", self.record_mode)
        recording_form.addRow("Quality:", self.quality_combo)
        recording_form.addRow("FPS:", self.fps_spin)
        recording_form.addRow("Bitrate:", self.bitrate_spin)

        # --- Storage options ---
        storage_group = QGroupBox("Storage")
        storage_form = QFormLayout(storage_group)

        self.save_path = QLineEdit()
        self.save_path.setPlaceholderText("Choose a folder to store recordings...")

        browse_btn = QPushButton("Browse")
        browse_btn.clicked.connect(self.browse_path)

        path_layout = QHBoxLayout()
        path_layout.addWidget(self.save_path)
        path_layout.addWidget(browse_btn)

        self.keep_days_spin = QSpinBox()
        self.keep_days_spin.setRange(1, 3650)
        self.keep_days_spin.setSuffix(" days")
        self.keep_days_spin.setValue(7)

        self.split_files_check = QCheckBox("Split recordings into hourly files")
        self.auto_cleanup_check = QCheckBox("Auto delete old recordings")

        storage_form.addRow("Save Directory:", path_layout)
        storage_form.addRow("Retention:", self.keep_days_spin)
        storage_form.addRow(self.split_files_check)
        storage_form.addRow(self.auto_cleanup_check)

        # --- Actions ---
        actions_layout = QHBoxLayout()
        actions_layout.addStretch()

        self.save_btn = QPushButton("Save")
        self.cancel_btn = QPushButton("Cancel")

        self.save_btn.clicked.connect(self.save_settings)
        self.cancel_btn.clicked.connect(self.reject)

        actions_layout.addWidget(self.save_btn)
        actions_layout.addWidget(self.cancel_btn)

        main_layout.addWidget(recording_group)
        main_layout.addWidget(storage_group)
        main_layout.addLayout(actions_layout)

    def _load_settings(self):
        self.enable_recording.setChecked(self.settings.get("enable_recording", True))
        self.record_mode.setCurrentText(self.settings.get("record_mode", "Continuous"))
        self.quality_combo.setCurrentText(self.settings.get("quality", "High"))
        self.fps_spin.setValue(self.settings.get("fps", 25))
        self.bitrate_spin.setValue(self.settings.get("bitrate", 4000))
        self.save_path.setText(self.settings.get("save_path", "recordings"))
        self.keep_days_spin.setValue(self.settings.get("keep_days", 7))
        self.split_files_check.setChecked(self.settings.get("split_files", False))
        self.auto_cleanup_check.setChecked(self.settings.get("auto_cleanup", True))

    def _apply_styles(self):
        self.setStyleSheet("""
            QDialog {
                background-color: #1e1f22;
                color: #e6e6e6;
            }
            QGroupBox {
                border: 1px solid #3a3d41;
                border-radius: 6px;
                margin-top: 10px;
                padding: 10px;
                font-weight: bold;
                color: #a9b0b8;
            }
            QLineEdit, QComboBox, QSpinBox {
                background-color: #25262b;
                border: 1px solid #3a3d41;
                border-radius: 4px;
                padding: 5px;
                color: white;
            }
            QCheckBox {
                spacing: 8px;
            }
            QPushButton {
                background-color: #2b5797;
                color: white;
                border: none;
                padding: 8px 14px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #3568b3;
            }
            QPushButton:pressed {
                background-color: #20477f;
            }
        """)

    def browse_path(self):
        folder = QFileDialog.getExistingDirectory(self, "Select Recording Folder")
        if folder:
            self.save_path.setText(folder)

    def save_settings(self):
        if not self.save_path.text().strip():
            QMessageBox.warning(self, "Missing Path", "Please select a save directory.")
            return

        self.settings.update({
            "enable_recording": self.enable_recording.isChecked(),
            "record_mode": self.record_mode.currentText(),
            "quality": self.quality_combo.currentText(),
            "fps": self.fps_spin.value(),
            "bitrate": self.bitrate_spin.value(),
            "save_path": self.save_path.text().strip(),
            "keep_days": self.keep_days_spin.value(),
            "split_files": self.split_files_check.isChecked(),
            "auto_cleanup": self.auto_cleanup_check.isChecked(),
        })

        QMessageBox.information(self, "Saved", "Recording settings saved successfully.")
        self.accept()
