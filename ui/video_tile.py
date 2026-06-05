from PySide6.QtWidgets import (
    QFrame, QLabel, QWidget,
    QVBoxLayout, QHBoxLayout, QSizePolicy
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QMouseEvent

from core.video_player import VideoPlayer


class VideoTile(QFrame):
    clicked = Signal(object)
    double_clicked = Signal(object)

    def __init__(self, camera_name="Camera", parent=None):
        super().__init__(parent)

        self.camera_name = camera_name
        self._selected = False
        self._is_online = False
        self._is_recording = False
        self._has_motion = False
        self._rtsp_url = None

        self.setObjectName("VideoTile")
        self.setProperty("selected", False)
        self.setFrameShape(QFrame.NoFrame)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.setMinimumSize(220, 160)
        self.setMouseTracking(True)

        self._build_ui()
        self._apply_base_style()
        self._connect_signals()

    # ---------------------------------------------------------
    # UI
    # ---------------------------------------------------------

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        self.video_container = QFrame()
        self.video_container.setObjectName("VideoContainer")
        self.video_container.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        container_layout = QVBoxLayout(self.video_container)
        container_layout.setContentsMargins(0, 0, 0, 0)
        container_layout.setSpacing(0)

        # Real video player
        self.player = VideoPlayer(self.video_container)
        self.player.setObjectName("TileVideoPlayer")
        self.player.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)

        container_layout.addWidget(self.player)
        root.addWidget(self.video_container)

        # ---------- Top overlay ----------
        self.top_overlay = QWidget(self.video_container)
        self.top_overlay.setObjectName("TopOverlay")

        top_layout = QHBoxLayout(self.top_overlay)
        top_layout.setContentsMargins(10, 6, 10, 6)
        top_layout.setSpacing(8)

        self.name_label = QLabel(self.camera_name)
        self.name_label.setObjectName("CameraName")

        self.status_label = QLabel("● Offline")
        self.status_label.setObjectName("CameraStatus")

        top_layout.addWidget(self.name_label)
        top_layout.addStretch()
        top_layout.addWidget(self.status_label)

        # ---------- Bottom overlay ----------
        self.bottom_overlay = QWidget(self.video_container)
        self.bottom_overlay.setObjectName("BottomOverlay")

        bottom_layout = QHBoxLayout(self.bottom_overlay)
        bottom_layout.setContentsMargins(10, 6, 10, 6)
        bottom_layout.setSpacing(8)

        self.rec_label = QLabel("")
        self.rec_label.setObjectName("RecLabel")

        self.motion_label = QLabel("")
        self.motion_label.setObjectName("MotionLabel")

        self.info_label = QLabel("0 FPS | 0x0")
        self.info_label.setObjectName("InfoLabel")

        bottom_layout.addWidget(self.rec_label)
        bottom_layout.addWidget(self.motion_label)
        bottom_layout.addStretch()
        bottom_layout.addWidget(self.info_label)

        self._reposition_overlays()
        self.set_online(False)

    # ---------------------------------------------------------
    # Connections
    # ---------------------------------------------------------

    def _connect_signals(self):
        """
        Safe signal connections for compatibility with different VideoPlayer versions.
        """
        if hasattr(self.player, "signals"):
            sigs = self.player.signals

            if hasattr(sigs, "status_changed"):
                try:
                    sigs.status_changed.connect(self._on_player_status_changed)
                except Exception:
                    pass

            if hasattr(sigs, "stream_error"):
                try:
                    sigs.stream_error.connect(self._on_stream_error)
                except Exception:
                    pass

            if hasattr(sigs, "frame_ready"):
                try:
                    sigs.frame_ready.connect(self._on_frame_ready)
                except Exception:
                    pass

    # ---------------------------------------------------------
    # Styling
    # ---------------------------------------------------------

    def _apply_base_style(self):
        self.setStyleSheet("""
        QFrame#VideoTile {
            background-color: #111111;
            border: 1px solid #2b2b2b;
            border-radius: 8px;
        }

        QFrame#VideoTile[selected="true"] {
            border: 2px solid #2aa3ff;
            background-color: #10161d;
        }

        QFrame#VideoContainer {
            background-color: #000000;
            border-radius: 8px;
        }

        QLabel#TileVideoPlayer {
            background-color: #000000;
            color: #888888;
            border-radius: 8px;
        }

        QWidget#TopOverlay {
            background-color: rgba(0, 0, 0, 120);
            border-top-left-radius: 8px;
            border-top-right-radius: 8px;
        }

        QWidget#BottomOverlay {
            background-color: rgba(0, 0, 0, 120);
            border-bottom-left-radius: 8px;
            border-bottom-right-radius: 8px;
        }

        QLabel#CameraName {
            color: #ffffff;
            font-size: 13px;
            font-weight: 600;
        }

        QLabel#CameraStatus {
            color: #bbbbbb;
            font-size: 12px;
            font-weight: 600;
        }

        QLabel#RecLabel {
            color: #ff4d4f;
            font-size: 12px;
            font-weight: 700;
        }

        QLabel#MotionLabel {
            color: #ffb020;
            font-size: 12px;
            font-weight: 700;
        }

        QLabel#InfoLabel {
            color: #d0d0d0;
            font-size: 11px;
        }
        """)

    # ---------------------------------------------------------
    # Overlay geometry
    # ---------------------------------------------------------

    def _reposition_overlays(self):
        w = self.video_container.width()
        h = self.video_container.height()
        overlay_h = 32

        self.top_overlay.setGeometry(0, 0, w, overlay_h)
        self.bottom_overlay.setGeometry(0, max(0, h - overlay_h), w, overlay_h)

        self.top_overlay.raise_()
        self.bottom_overlay.raise_()

    # ---------------------------------------------------------
    # Player integration
    # ---------------------------------------------------------

    def start_stream(self, rtsp_url, test_only=False):
        self._rtsp_url = rtsp_url

        if not rtsp_url:
            self.set_no_signal()
            return False

        try:
            result = self.player.start(rtsp_url, test_only=test_only)
            if test_only:
                return bool(result)

            self.set_online(True)
            return True
        except Exception:
            self.set_no_signal()
            return False

    def stop_stream(self):
        try:
            if hasattr(self.player, "stop"):
                self.player.stop()
        except Exception:
            pass

        self.set_no_signal()

    def restart_stream(self):
        if not self._rtsp_url:
            return False

        self.stop_stream()
        return self.start_stream(self._rtsp_url)

    # ---------------------------------------------------------
    # Optional compatibility API
    # ---------------------------------------------------------

    def set_frame(self, image):
        """
        Compatibility method for old code paths.
        If older code still sends frames directly, forward them to player if possible.
        """
        try:
            if hasattr(self.player, "update_frame"):
                self.player.update_frame(image)
                self.set_online(True)
        except Exception:
            pass

    def clear_frame(self):
        try:
            self.player.clear()
        except Exception:
            pass

    def set_no_signal(self):
        try:
            self.player.clear()
            self.player.setText("No Signal")
        except Exception:
            pass

        self.set_online(False)

    # ---------------------------------------------------------
    # Camera state
    # ---------------------------------------------------------

    def set_camera_name(self, name):
        self.camera_name = name or "Camera"
        self.name_label.setText(self.camera_name)

    def set_online(self, online=True):
        self._is_online = bool(online)

        if self._is_online:
            self.status_label.setText("● Online")
            self.status_label.setStyleSheet("color:#4CAF50; font-weight:600;")
        else:
            self.status_label.setText("● Offline")
            self.status_label.setStyleSheet("color:#f44336; font-weight:600;")

    def set_recording(self, recording=True):
        self._is_recording = bool(recording)
        self.rec_label.setText("REC" if self._is_recording else "")

    def set_motion(self, motion=True):
        self._has_motion = bool(motion)
        self.motion_label.setText("MOTION" if self._has_motion else "")

    def update_info(self, fps, resolution):
        self.info_label.setText(f"{fps} FPS | {resolution}")

    def set_active(self, active=True):
        self._selected = bool(active)
        self.setProperty("selected", self._selected)
        self.style().unpolish(self)
        self.style().polish(self)
        self.update()

    # ---------------------------------------------------------
    # Player callbacks
    # ---------------------------------------------------------

    def _on_player_status_changed(self, status):
        status_text = str(status).upper()

        if "ONLINE" in status_text:
            self.set_online(True)
        elif "CONNECTING" in status_text:
            self.status_label.setText("● Connecting")
            self.status_label.setStyleSheet("color:#ffc107; font-weight:600;")
        elif "RECONNECT" in status_text:
            self.status_label.setText(f"● {status}")
            self.status_label.setStyleSheet("color:#ff9800; font-weight:600;")
        elif "ERROR" in status_text:
            self.status_label.setText("● Error")
            self.status_label.setStyleSheet("color:#f44336; font-weight:600;")
        else:
            self.status_label.setText(f"● {status}")

    def _on_stream_error(self, error_text):
        self.status_label.setText("● Stream Error")
        self.status_label.setStyleSheet("color:#f44336; font-weight:600;")

    def _on_frame_ready(self, qimg):
        try:
            resolution = f"{qimg.width()}x{qimg.height()}"
            current = self.info_label.text()

            if "|" in current:
                fps_text = current.split("|")[0].strip()
            else:
                fps_text = "Live"

            self.info_label.setText(f"{fps_text} | {resolution}")
            self.set_online(True)
        except Exception:
            pass

    # ---------------------------------------------------------
    # Qt events
    # ---------------------------------------------------------

    def resizeEvent(self, event):
        self._reposition_overlays()
        super().resizeEvent(event)

    def mousePressEvent(self, event: QMouseEvent):
        self.clicked.emit(self)
        super().mousePressEvent(event)

    def mouseDoubleClickEvent(self, event: QMouseEvent):
        self.double_clicked.emit(self)
        super().mouseDoubleClickEvent(event)
