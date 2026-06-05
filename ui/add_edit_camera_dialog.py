import os
import cv2

from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QFormLayout,
    QLineEdit,
    QPushButton,
    QHBoxLayout,
    QMessageBox,
)

from core.camera import Camera


# بهتر برای اتصال پایدار RTSP
os.environ["OPENCV_FFMPEG_CAPTURE_OPTIONS"] = "rtsp_transport;tcp"


class AddEditCameraDialog(QDialog):

    def __init__(self, camera=None, parent=None):
        super().__init__(parent)

        self.camera = camera
        self.setWindowTitle("Add Camera" if camera is None else "Edit Camera")
        self.resize(420, 240)

        self._build_ui()

        if camera:
            self._populate(camera)

    # ---------------------------------------------------------
    # UI
    # ---------------------------------------------------------

    def _build_ui(self):

        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.name_edit = QLineEdit()
        self.ip_edit = QLineEdit()
        self.username_edit = QLineEdit()
        self.password_edit = QLineEdit()
        self.password_edit.setEchoMode(QLineEdit.Password)

        self.rtsp_edit = QLineEdit()
        self.path_edit = QLineEdit()

        form.addRow("Name", self.name_edit)
        form.addRow("IP Address", self.ip_edit)
        form.addRow("Username", self.username_edit)
        form.addRow("Password", self.password_edit)
        form.addRow("RTSP URL", self.rtsp_edit)
        form.addRow("RTSP Path", self.path_edit)

        layout.addLayout(form)

        button_layout = QHBoxLayout()

        self.test_btn = QPushButton("Test RTSP")
        self.save_btn = QPushButton("Save")
        self.cancel_btn = QPushButton("Cancel")

        button_layout.addWidget(self.test_btn)
        button_layout.addStretch()
        button_layout.addWidget(self.save_btn)
        button_layout.addWidget(self.cancel_btn)

        layout.addLayout(button_layout)

        self.test_btn.clicked.connect(self._test_rtsp)
        self.save_btn.clicked.connect(self._save)
        self.cancel_btn.clicked.connect(self.reject)

    # ---------------------------------------------------------
    # Populate for Edit Mode
    # ---------------------------------------------------------

    def _populate(self, cam: Camera):

        self.name_edit.setText(cam.name)
        self.ip_edit.setText(cam.ip or "")
        self.username_edit.setText(cam.username or "")
        self.password_edit.setText(cam.password or "")
        self.rtsp_edit.setText(cam.rtsp or "")
        self.path_edit.setText(cam.rtsp_path or "")

    # ---------------------------------------------------------
    # Validation
    # ---------------------------------------------------------

    def _validate(self):

        if not self.name_edit.text().strip():
            QMessageBox.warning(self, "Validation", "Camera name required")
            return False

        if not self.ip_edit.text().strip():
            QMessageBox.warning(self, "Validation", "Camera IP required")
            return False

        return True

    # ---------------------------------------------------------
    # Build Camera Object
    # ---------------------------------------------------------

    def get_camera_data(self) -> Camera:

        cam = Camera(
            name=self.name_edit.text().strip(),
            ip=self.ip_edit.text().strip(),
            username=self.username_edit.text().strip(),
            password=self.password_edit.text().strip(),
            rtsp=self.rtsp_edit.text().strip(),
            rtsp_path=self.path_edit.text().strip(),
        )

        return cam

    # ---------------------------------------------------------
    # Save camera
    # ---------------------------------------------------------

    def _save(self):

        if not self._validate():
            return

        self.accept()

    # ---------------------------------------------------------
    # RTSP Connection Test
    # ---------------------------------------------------------

    def _test_rtsp(self):

        cam = self.get_camera_data()
        url = cam.effective_rtsp()

        if not url:
            QMessageBox.warning(self, "RTSP Test", "RTSP URL is empty.")
            return

        try:
            cap = cv2.VideoCapture(url)

            if not cap.isOpened():
                QMessageBox.critical(
                    self,
                    "RTSP Test Failed",
                    "Cannot connect to camera.\nCheck IP or RTSP port."
                )
                return

            ret, frame = cap.read()
            cap.release()

            if not ret or frame is None:
                QMessageBox.critical(
                    self,
                    "Authentication Failed",
                    "Connection established but no video frame received.\n"
                    "Username or password may be incorrect."
                )
                return

            QMessageBox.information(
                self,
                "RTSP Test",
                "Connection successful."
            )

        except Exception as e:
            QMessageBox.critical(
                self,
                "RTSP Test Error",
                str(e)
            )
