import cv2

from PySide6.QtCore import QThread, Signal
from PySide6.QtGui import QImage


class RTSPPlayer(QThread):

    frame_received = Signal(QImage)
    connection_lost = Signal()

    def __init__(self, rtsp_url):
        super().__init__()
        self.rtsp_url = rtsp_url
        self.running = True

    def run(self):

        cap = cv2.VideoCapture(self.rtsp_url, cv2.CAP_FFMPEG)

        if not cap.isOpened():
            self.connection_lost.emit()
            return

        while self.running:

            ret, frame = cap.read()

            if not ret:
                self.connection_lost.emit()
                break

            frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            h, w, ch = frame.shape
            bytes_per_line = ch * w

            image = QImage(
                frame.data,
                w,
                h,
                bytes_per_line,
                QImage.Format_RGB888
            )

            self.frame_received.emit(image)

        cap.release()

    def stop(self):
        self.running = False
        self.wait()
