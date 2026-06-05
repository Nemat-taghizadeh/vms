from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QHBoxLayout,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QMessageBox,
    QAbstractItemView,
    QHeaderView
)

from PySide6.QtCore import Qt, Signal

from .add_edit_camera_dialog import AddEditCameraDialog


class SettingsDialog(QDialog):

    cameras_changed = Signal()

    def __init__(self, camera_manager, parent=None):
        super().__init__(parent)

        self.cm = camera_manager

        self.setWindowTitle("Camera Settings")
        self.resize(700, 400)

        self._build_ui()
        self._connect_signals()
        self.load_cameras()

    def _build_ui(self):

        main_layout = QVBoxLayout(self)

        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels([
            "Name",
            "IP",
            "RTSP",
            "Status"
        ])

        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

        main_layout.addWidget(self.table)

        button_layout = QHBoxLayout()

        self.add_btn = QPushButton("Add")
        self.edit_btn = QPushButton("Edit")
        self.remove_btn = QPushButton("Remove")
        self.refresh_btn = QPushButton("Refresh")
        self.close_btn = QPushButton("Close")

        button_layout.addWidget(self.add_btn)
        button_layout.addWidget(self.edit_btn)
        button_layout.addWidget(self.remove_btn)
        button_layout.addStretch()
        button_layout.addWidget(self.refresh_btn)
        button_layout.addWidget(self.close_btn)

        main_layout.addLayout(button_layout)

    def _connect_signals(self):

        self.add_btn.clicked.connect(self.add_camera)
        self.edit_btn.clicked.connect(self.edit_camera)
        self.remove_btn.clicked.connect(self.remove_camera)
        self.refresh_btn.clicked.connect(self.load_cameras)
        self.close_btn.clicked.connect(self.close)

        self.table.doubleClicked.connect(self.edit_camera)

    def load_cameras(self):

        cameras = getattr(self.cm, "cameras", [])

        self.table.setRowCount(len(cameras))

        for row, cam in enumerate(cameras):

            name = getattr(cam, "name", "")
            ip = getattr(cam, "ip", "")
            rtsp = getattr(cam, "rtsp", "")
            status = getattr(cam, "status", "Unknown")

            self.table.setItem(row, 0, QTableWidgetItem(str(name)))
            self.table.setItem(row, 1, QTableWidgetItem(str(ip)))
            self.table.setItem(row, 2, QTableWidgetItem(str(rtsp)))
            self.table.setItem(row, 3, QTableWidgetItem(str(status)))

    def get_selected_index(self):

        rows = self.table.selectionModel().selectedRows()

        if not rows:
            return None

        return rows[0].row()

    def add_camera(self):

        dialog = AddEditCameraDialog(parent=self)

        if dialog.exec():

            camera = dialog.get_camera_data()

            try:
                self.cm.add_camera(camera)
                self.load_cameras()
                self.cameras_changed.emit()

            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))

    def edit_camera(self):

        idx = self.get_selected_index()

        if idx is None:
            QMessageBox.warning(self, "Select Camera", "Please select a camera to edit.")
            return

        camera = self.cm.get_camera(idx)

        dialog = AddEditCameraDialog(camera=camera, parent=self)

        if dialog.exec():

            updated = dialog.get_camera_data()

            try:
                if hasattr(self.cm, "update_camera"):
                    self.cm.update_camera(idx, updated)
                else:
                    self.cm.cameras[idx] = updated

                self.load_cameras()
                self.cameras_changed.emit()

            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))

    def remove_camera(self):

        idx = self.get_selected_index()

        if idx is None:
            QMessageBox.warning(self, "Select Camera", "Please select a camera to remove.")
            return

        reply = QMessageBox.question(
            self,
            "Remove Camera",
            "Are you sure you want to remove this camera?",
            QMessageBox.Yes | QMessageBox.No
        )

        if reply != QMessageBox.Yes:
            return

        try:

            if hasattr(self.cm, "remove_camera"):
                self.cm.remove_camera(idx)
            else:
                del self.cm.cameras[idx]

            self.load_cameras()
            self.cameras_changed.emit()

        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
