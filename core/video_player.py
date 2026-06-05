from __future__ import annotations

import threading
import time

import cv2
from PySide6.QtCore import QObject, Qt, Signal
from PySide6.QtGui import QImage, QPixmap
from PySide6.QtWidgets import QLabel, QSizePolicy


class PlayerSignals(QObject):
    frame_ready = Signal(QImage)
    frame_captured = Signal(object)   # raw BGR frame for recorder
    status_changed = Signal(str)
    stream_error = Signal(str)


class VideoPlayer(QLabel):
    """
    Highly-stable VMS RTSP Player:
    - Auto reconnect
    - Freeze detection
    - Threaded decode
    - Force RTSP over TCP
    - Recover from H265 decode issues
    """

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet("background-color: black;")
        self.setAlignment(Qt.AlignCenter)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.setMinimumSize(1, 1)

        self.signals = PlayerSignals()
        self.signals.frame_ready.connect(self.update_frame)

        self._thread = None
        self._running = False
        self._rtsp_url = None
        self._current_qimage = None
        self._freeze_timeout = 4.0
        self._retry_delays = [3, 5, 10, 30]

    # --------------------------- PUBLIC API --------------------------- #
    def start(self, rtsp_url, test_only=False):
        self._rtsp_url = rtsp_url
        self._running = True

        if test_only:
            return self._test_rtsp(rtsp_url)

        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()
        return True

    def stop(self):
        self._running = False

    # ----------------------------- LOOP ------------------------------- #
    def _run(self):
        delay_idx = 0

        while self._running:
            self.signals.status_changed.emit("CONNECTING")
            cap = self._open_rtsp(self._rtsp_url)

            if cap is None:
                delay = self._retry_delays[min(delay_idx, len(self._retry_delays) - 1)]
                self.signals.status_changed.emit(f"RECONNECT ({delay}s)")
                time.sleep(delay)
                delay_idx += 1
                continue

            delay_idx = 0
            self.signals.status_changed.emit("ONLINE")
            last_ok = time.time()

            while self._running:
                ok, frame = cap.read()

                if not ok or frame is None:
                    self.signals.stream_error.emit("Frame read failed")
                    break

                now = time.time()
                if now - last_ok > self._freeze_timeout:
                    self.signals.stream_error.emit("Freeze detected")
                    break

                last_ok = now

                # raw frame for recording
                try:
                    self.signals.frame_captured.emit(frame.copy())
                except Exception:
                    pass

                # UI frame
                try:
                    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    h, w, ch = rgb.shape
                    bytes_per_line = ch * w
                    qimg = QImage(
                        rgb.data,
                        w,
                        h,
                        bytes_per_line,
                        QImage.Format_RGB888,
                    ).copy()
                    self.signals.frame_ready.emit(qimg)
                except Exception as e:
                    self.signals.stream_error.emit(f"Decode error: {e}")
                    break

            try:
                cap.release()
            except Exception:
                pass

            if not self._running:
                break

            self.signals.status_changed.emit("RECONNECT")
            time.sleep(1)

    def _open_rtsp(self, url):
        if "?rtsp_transport=tcp" not in url:
            sep = "&" if "?" in url else "?"
            full_url = (
                f"{url}{sep}"
                "rtsp_transport=tcp&"
                "buff_size=65536&"
                "stimeout=2000000"
            )
        else:
            full_url = url

        cap = cv2.VideoCapture(full_url, cv2.CAP_FFMPEG)
        if not cap.isOpened():
            return None

        ok, _ = cap.read()
        if not ok:
            cap.release()
            return None

        return cap

    def _test_rtsp(self, url):
        cap = cv2.VideoCapture(url, cv2.CAP_FFMPEG)
        if not cap.isOpened():
            return False
        ok, _ = cap.read()
        cap.release()
        return ok

    # --------------------------- RENDER ------------------------------- #
    def _render_current_frame(self):
        if self._current_qimage is None:
            return

        pixmap = QPixmap.fromImage(self._current_qimage)
        scaled = pixmap.scaled(
            self.size(),
            Qt.KeepAspectRatioByExpanding,
            Qt.SmoothTransformation,
        )
        self.setPixmap(scaled)

    def update_frame(self, qimg):
        self._current_qimage = qimg
        self._render_current_frame()

    def resizeEvent(self, event):
        self._render_current_frame()
        super().resizeEvent(event)
