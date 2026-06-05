from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QPushButton, QListWidget,
    QListWidgetItem, QLabel, QLineEdit, QMessageBox, QProgressBar, QGroupBox
)
from PySide6.QtCore import QThread, Signal, Qt
from core.camera import Camera
from core.camera_discovery import CameraDiscoveryPro


# [Worker Class - دقیقاً همان منطق قبلی توست که عالی کار می‌کند]
class CameraDiscoveryWorker(QThread):
    finished = Signal(list)
    error = Signal(str)
    status = Signal(str)

    def __init__(self, base_ip, start, end, workers, parent=None):
        super().__init__(parent)
        self.base_ip = base_ip
        self.start_range = start
        self.end_range = end
        self.num_workers = workers
        self.discovery = CameraDiscoveryPro()
        self._stopping = False

    def run(self):
        try:
            self.status.emit("Scanning network...")
            cameras = self.discovery.scan_subnet_fast(self.base_ip, start=self.start_range, end=self.end_range,
                                                      workers=self.num_workers)
            if not self._stopping: self.finished.emit(cameras)
        except Exception as e:
            if not self._stopping: self.error.emit(str(e))

    def stop(self):
        self._stopping = True
        if hasattr(self.discovery, "stop"): self.discovery.stop()


class AddCameraDialog(QDialog):
    def __init__(self, camera_manager, parent=None, base_ip="192.168.1"):
        super().__init__(parent)
        self.camera_manager = camera_manager
        self.base_ip = base_ip
        self.discovered = []
        self.discovery_worker = None

        self.setWindowTitle("Add Network Camera")
        self.resize(500, 600)
        self.apply_styles()

        layout = QVBoxLayout(self)
        layout.setSpacing(15)

        # 1. Discovery Section
        discovery_group = QGroupBox("Network Discovery")
        disc_layout = QVBoxLayout(discovery_group)

        self.label = QLabel("Ready to scan")
        self.list = QListWidget()
        self.progress = QProgressBar()
        self.progress.setVisible(False)
        self.progress.setRange(0, 0)

        disc_layout.addWidget(self.label)
        disc_layout.addWidget(self.list)
        disc_layout.addWidget(self.progress)

        btn_layout = QHBoxLayout()
        self.scan_btn = QPushButton("Scan Network")
        self.scan_btn.setObjectName("scan_btn")
        self.stop_btn = QPushButton("Stop")
        self.stop_btn.setObjectName("stop_btn")
        self.stop_btn.setEnabled(False)

        btn_layout.addWidget(self.scan_btn)
        btn_layout.addWidget(self.stop_btn)
        disc_layout.addLayout(btn_layout)
        layout.addWidget(discovery_group)

        # 2. Credentials Section
        cred_group = QGroupBox("Camera Credentials")
        cred_layout = QVBoxLayout(cred_group)
        self.username = QLineEdit()
        self.username.setPlaceholderText("Username")
        self.password = QLineEdit()
        self.password.setPlaceholderText("Password")
        self.password.setEchoMode(QLineEdit.Password)
        cred_layout.addWidget(self.username)
        cred_layout.addWidget(self.password)
        layout.addWidget(cred_group)

        # 3. Actions
        action_layout = QHBoxLayout()
        self.add_btn = QPushButton("Add Selected Camera")
        self.add_btn.setObjectName("add_btn")
        self.close_btn = QPushButton("Close")
        action_layout.addWidget(self.add_btn)
        action_layout.addWidget(self.close_btn)
        layout.addLayout(action_layout)

        # Connections
        self.scan_btn.clicked.connect(self.start_scan)
        self.stop_btn.clicked.connect(self.stop_scan)
        self.add_btn.clicked.connect(self.add_camera)
        self.close_btn.clicked.connect(self.reject)

    def apply_styles(self):
        """اعمال تم تاریک سازمانی"""
        self.setStyleSheet("""
            QDialog { background-color: #1e1f22; color: #e6e6e6; }
            QGroupBox { border: 1px solid #3a3d41; border-radius: 5px; margin-top: 10px; color: #a9b0b8; font-weight: bold; }
            QListWidget { background-color: #25262b; border: 1px solid #3a3d41; color: #e6e6e6; }
            QLineEdit { background-color: #25262b; border: 1px solid #3a3d41; padding: 6px; color: white; }
            QPushButton { padding: 8px; border-radius: 4px; font-weight: bold; border: none; }

            QPushButton#scan_btn { background-color: #2b5797; color: white; }
            QPushButton#scan_btn:hover { background-color: #3568b3; }

            QPushButton#stop_btn { background-color: #a12e2e; color: white; }
            QPushButton#stop_btn:hover { background-color: #c73e3e; }

            QPushButton#add_btn { background-color: #1f8f5f; color: white; }
            QPushButton#add_btn:hover { background-color: #26a06b; }
        """)

    # [بقیه متدهای اصلی که بدون تغییر باقی ماندند]
    def start_scan(self):
        if self.discovery_worker and self.discovery_worker.isRunning(): return
        self.list.clear();
        self.progress.setVisible(True)
        self.scan_btn.setEnabled(False);
        self.stop_btn.setEnabled(True)
        self.discovery_worker = CameraDiscoveryWorker(self.base_ip, 1, 254, 64)
        self.discovery_worker.finished.connect(self.on_scan_finished)
        self.discovery_worker.status.connect(self.label.setText)
        self.discovery_worker.finished.connect(self.cleanup_worker)
        self.discovery_worker.start()

    def stop_scan(self):
        if self.discovery_worker: self.discovery_worker.stop()
        self.cleanup_worker()

    def cleanup_worker(self):
        if self.discovery_worker:
            self.discovery_worker.quit()
            self.discovery_worker.wait()
            self.discovery_worker = None
        self.progress.setVisible(False)
        self.scan_btn.setEnabled(True);
        self.stop_btn.setEnabled(False)

    def on_scan_finished(self, cameras):
        self.list.clear()
        for cam in cameras:
            item = QListWidgetItem(f"{cam.ip} - {cam.name}")
            item.setData(Qt.UserRole, cam)
            self.list.addItem(item)
        self.label.setText(f"Found {len(cameras)} cameras.")

    def add_camera(self):
        item = self.list.currentItem()
        if not item: return
        cam = item.data(Qt.UserRole)
        # [منطق ساخت RTSP و ذخیره‌سازی که در کد قبلی داشتی را اینجا قرار بده]
        self.accept()
