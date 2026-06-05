from PySide6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QPushButton,
    QListWidget,
    QListWidgetItem,
    QLabel,
    QFrame,
)
from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QIcon


class Sidebar(QWidget):
    """
    Commercial-style Sidebar:
      - Navigation section (Live/Playback/...)
      - Cameras section header
      - Camera list (two-line items)
    """

    camera_selected = Signal(object)  # Camera object

    def __init__(self, parent=None):
        super().__init__(parent)

        self.setObjectName("Sidebar")
        self.setFixedWidth(260)

        self._cameras = []
        self._active_nav = None  # currently active nav button

        self._build_ui()
        self._apply_styles()

        # default active section
        self.set_active_nav(self.live_btn)

    # --------------------------------------------------
    # UI
    # --------------------------------------------------

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(10)

        # -------- Brand / Title (optional) --------
        self.brand = QLabel("VMS")
        self.brand.setObjectName("SidebarBrand")
        self.brand.setAlignment(Qt.AlignLeft | Qt.AlignVCenter)
        layout.addWidget(self.brand)

        line = QFrame(self)
        line.setFrameShape(QFrame.HLine)
        line.setObjectName("SidebarLine")
        layout.addWidget(line)

        # -------- Navigation Buttons --------
        self.live_btn = self._nav_button("Live View", icon_path=None)
        self.playback_btn = self._nav_button("Playback", icon_path=None)
        self.cameras_btn = self._nav_button("Cameras", icon_path=None)
        self.recordings_btn = self._nav_button("Recordings", icon_path=None)
        self.events_btn = self._nav_button("Events", icon_path=None)
        self.settings_btn = self._nav_button("Settings", icon_path=None)

        for btn in (
            self.live_btn,
            self.playback_btn,
            self.cameras_btn,
            self.recordings_btn,
            self.events_btn,
            self.settings_btn,
        ):
            layout.addWidget(btn)
            btn.clicked.connect(lambda _=False, b=btn: self.set_active_nav(b))

        # -------- Cameras header --------
        header = QWidget(self)
        header_layout = QVBoxLayout(header)
        header_layout.setContentsMargins(0, 6, 0, 0)
        header_layout.setSpacing(6)

        self.camera_title = QLabel("Cameras")
        self.camera_title.setObjectName("SidebarSectionTitle")
        header_layout.addWidget(self.camera_title)

        self.camera_subtitle = QLabel("Select a camera to open in the grid")
        self.camera_subtitle.setObjectName("SidebarSectionSubtitle")
        header_layout.addWidget(self.camera_subtitle)

        layout.addWidget(header)

        # -------- Camera List --------
        self.camera_list = QListWidget(self)
        self.camera_list.setObjectName("CameraList")
        self.camera_list.setMinimumHeight(260)
        self.camera_list.setUniformItemSizes(True)
        self.camera_list.setSelectionMode(QListWidget.SingleSelection)
        self.camera_list.itemClicked.connect(self._on_camera_clicked)

        layout.addWidget(self.camera_list, 1)

    def _nav_button(self, text: str, icon_path: str | None) -> QPushButton:
        btn = QPushButton(text, self)
        btn.setObjectName("NavButton")
        btn.setCursor(Qt.PointingHandCursor)
        btn.setCheckable(True)
        btn.setAutoExclusive(True)
        btn.setMinimumHeight(40)

        if icon_path:
            btn.setIcon(QIcon(icon_path))
        return btn

    def _apply_styles(self):
        # A compact, commercial dark style for sidebar
        self.setStyleSheet("""
            QWidget#Sidebar {
                background: #12151a;
                border-right: 1px solid #2a2f36;
            }

            QLabel#SidebarBrand {
                color: #e7e9ee;
                font-size: 16px;
                font-weight: 700;
                padding: 2px 4px;
            }

            QFrame#SidebarLine {
                color: #2a2f36;
                background: #2a2f36;
                max-height: 1px;
            }

            QPushButton#NavButton {
                text-align: left;
                padding: 10px 12px;
                border-radius: 10px;
                border: 1px solid transparent;
                background: transparent;
                color: #d8dbe2;
                font-size: 12px;
            }

            QPushButton#NavButton:hover {
                background: #1d222b;
                border: 1px solid #303845;
            }

            QPushButton#NavButton:checked {
                background: #243042;
                border: 1px solid #3d506d;
                color: #ffffff;
            }

            QLabel#SidebarSectionTitle {
                color: #cfd3da;
                font-weight: 700;
                font-size: 12px;
                margin-top: 4px;
            }

            QLabel#SidebarSectionSubtitle {
                color: #8d95a3;
                font-size: 11px;
            }

            QListWidget#CameraList {
                background: #0f1216;
                border: 1px solid #2a2f36;
                border-radius: 10px;
                padding: 6px;
                color: #d8dbe2;
            }

            QListWidget#CameraList::item {
                background: transparent;
                border: 1px solid transparent;
                border-radius: 10px;
                padding: 10px;
                margin: 4px 2px;
            }

            QListWidget#CameraList::item:hover {
                background: #1b2028;
                border: 1px solid #2f3744;
            }

            QListWidget#CameraList::item:selected {
                background: #253347;
                border: 1px solid #3d506d;
                color: #ffffff;
            }
        """)

    # --------------------------------------------------
    # Public API
    # --------------------------------------------------

    def set_active_nav(self, button: QPushButton):
        """Visually mark current section (commercial feel)."""
        if button is None:
            return
        button.setChecked(True)
        self._active_nav = button

    # --------------------------------------------------
    # Camera Handling
    # --------------------------------------------------

    def set_cameras(self, cameras: list):
        """
        Populate camera list.
        Display format (two-line):
          Name
          IP | CHx
        """
        self._cameras = cameras or []
        self.camera_list.clear()

        for cam in self._cameras:
            channel = getattr(cam, "channel", 1)

            name = getattr(cam, "name", "Camera")
            ip = getattr(cam, "ip", "")
            status = getattr(cam, "status", None)  # optional

            # Two-line display
            text = f"{name}\n{ip}  |  CH{channel}"
            item = QListWidgetItem(text)
            item.setToolTip(ip)

            # Optional status icon (you can map real icons here)
            # Example:
            # if status == "online": item.setIcon(QIcon("icons/status_online.svg"))
            # else: item.setIcon(QIcon("icons/status_offline.svg"))

            self.camera_list.addItem(item)

    def _on_camera_clicked(self, item: QListWidgetItem):
        index = self.camera_list.currentRow()
        if 0 <= index < len(self._cameras):
            self.camera_selected.emit(self._cameras[index])
