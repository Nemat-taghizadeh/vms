from __future__ import annotations

import os
import time
import queue
import threading
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional

import cv2

# تنظیمات لاگر برای عیب‌یابی راحت‌تر
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("Recorder")


class CameraRecorder:
    """
    Production-ready Camera Recorder with File Rotation and Error Handling.
    """

    def __init__(
            self,
            camera_name: str,
            save_path: str,
            fps: int = 25,
            codec: str = "mp4v",
            max_queue_size: int = 100,
            max_segment_duration: int = 300,  # ثانیه (مثلاً 5 دقیقه)
    ) -> None:
        self.camera_name = self._sanitize_name(camera_name or "camera")
        self.save_path = Path(save_path)
        self.fps = int(fps)
        self.codec = codec
        self.max_queue_size = max_queue_size
        self.max_segment_duration = max_segment_duration

        self.is_recording: bool = False
        self._queue: queue.Queue = queue.Queue(maxsize=self.max_queue_size)
        self._stop_event = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self._writer: Optional[cv2.VideoWriter] = None
        self._frame_size: Optional[tuple[int, int]] = None
        self._last_rotation_time: float = 0

        self.save_path.mkdir(parents=True, exist_ok=True)

    def start(self, first_frame) -> bool:
        if self.is_recording:
            return True

        if first_frame is None:
            return False

        h, w = first_frame.shape[:2]
        self._frame_size = (w, h)

        # پیش‌تست برای اطمینان از سلامت انکودر
        if not self._open_new_writer():
            logger.error(f"Failed to initialize VideoWriter for {self.camera_name}")
            return False

        self._stop_event.clear()
        self._queue = queue.Queue(maxsize=self.max_queue_size)
        self._thread = threading.Thread(target=self._worker, daemon=True, name=f"Recorder_{self.camera_name}")
        self.is_recording = True
        self._thread.start()

        self.write(first_frame)
        logger.info(f"Recording started for {self.camera_name}")
        return True

    def write(self, frame) -> bool:
        if not self.is_recording:
            return False

        try:
            # Drop frame if queue is full to prevent memory explosion
            if self._queue.full():
                try:
                    self._queue.get_nowait()  # Drop oldest
                except queue.Empty:
                    pass

            self._queue.put_nowait(frame.copy())
            return True
        except Exception as e:
            logger.error(f"Write error: {e}")
            return False

    def stop(self) -> None:
        if not self.is_recording:
            return

        self.is_recording = False
        self._stop_event.set()

        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=3.0)

        self._release_writer()
        logger.info(f"Recording stopped for {self.camera_name}")

    def _worker(self) -> None:
        self._last_rotation_time = time.time()

        while not self._stop_event.is_set() or not self._queue.empty():
            try:
                # اگر در حال توقف هستیم، Queue را سریع خالی کن (بدون Timeout طولانی)
                timeout = 0.1 if self._stop_event.is_set() else 0.5
                frame = self._queue.get(timeout=timeout)
            except queue.Empty:
                continue

            # چک کردن نیاز به چرخش فایل (Rotation)
            if time.time() - self._last_rotation_time > self.max_segment_duration:
                self._release_writer()
                self._open_new_writer()

            try:
                if self._writer is not None:
                    self._writer.write(frame)
            except Exception as e:
                logger.error(f"Worker write error: {e}")
                self._stop_event.set()  # توقف در صورت خرابی دیسک
            finally:
                self._queue.task_done()

    def _open_new_writer(self) -> bool:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{self.camera_name}_{ts}.mp4"
        output_path = self.save_path / filename

        fourcc = cv2.VideoWriter_fourcc(*self.codec)
        self._writer = cv2.VideoWriter(
            str(output_path),
            fourcc,
            float(self.fps),
            self._frame_size,
        )

        if self._writer.isOpened():
            self._last_rotation_time = time.time()
            logger.info(f"New segment created: {filename}")
            return True

        self._writer = None
        return False

    def _release_writer(self) -> None:
        if self._writer:
            self._writer.release()
            self._writer = None

    def _sanitize_name(self, name: str) -> str:
        return "".join([c if c.isalnum() else "_" for c in name]).strip("_")
