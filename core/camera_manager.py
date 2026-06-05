from __future__ import annotations

import json
import threading
from dataclasses import asdict
from pathlib import Path
from typing import Optional

from core.camera import Camera


class CameraManager:
    """
    Thread-safe manager for Camera objects.

    Responsibilities:
    - Load camera definitions from JSON
    - Keep cameras in memory
    - Add / update / remove cameras safely
    - Persist changes back to disk
    """

    def __init__(self, storage_file: str = "cameras.json") -> None:
        self.storage_file = Path(storage_file)
        self._lock = threading.RLock()
        self.cameras: list[Camera] = []
        self.load()

    # ------------------------------------------------------------------
    # Read API
    # ------------------------------------------------------------------
    def count(self) -> int:
        with self._lock:
            return len(self.cameras)

    def get_all(self) -> list[Camera]:
        """
        Return a shallow copy of the camera list to prevent external mutation.
        """
        with self._lock:
            return list(self.cameras)

    def get_camera(self, index: int) -> Camera:
        with self._lock:
            if not 0 <= index < len(self.cameras):
                raise IndexError("Camera index out of range")
            return self.cameras[index]

    def get_by_ip(self, ip: str) -> Optional[Camera]:
        with self._lock:
            for cam in self.cameras:
                if cam.ip == ip:
                    return cam
        return None

    def get_by_name(self, name: str) -> Optional[Camera]:
        with self._lock:
            for cam in self.cameras:
                if cam.name == name:
                    return cam
        return None

    # ------------------------------------------------------------------
    # Validation
    # ------------------------------------------------------------------
    def _validate_camera(self, camera: Camera) -> None:
        if camera is None:
            raise ValueError("Camera cannot be None")

        if not getattr(camera, "name", "").strip():
            raise ValueError("Camera name is required")

        if not getattr(camera, "ip", "").strip():
            raise ValueError("Camera IP is required")

        if not getattr(camera, "rtsp", "").strip():
            raise ValueError("Camera RTSP URL is required")

    def _ensure_unique(self, camera: Camera, exclude_index: Optional[int] = None) -> None:
        """
        Prevent duplicate cameras by IP or name.
        """
        for idx, existing in enumerate(self.cameras):
            if exclude_index is not None and idx == exclude_index:
                continue

            if existing.ip == camera.ip:
                raise ValueError(f"Duplicate camera IP detected: {camera.ip}")

            if existing.name == camera.name:
                raise ValueError(f"Duplicate camera name detected: {camera.name}")

    # ------------------------------------------------------------------
    # Write API
    # ------------------------------------------------------------------
    def add_camera(self, camera: Camera) -> None:
        with self._lock:
            self._validate_camera(camera)
            self._ensure_unique(camera)
            self.cameras.append(camera)
            self.save()

    def update_camera(self, index: int, camera: Camera) -> None:
        with self._lock:
            if not 0 <= index < len(self.cameras):
                raise IndexError("Camera index out of range")

            self._validate_camera(camera)
            self._ensure_unique(camera, exclude_index=index)
            self.cameras[index] = camera
            self.save()

    def remove_camera(self, index: int) -> None:
        with self._lock:
            if not 0 <= index < len(self.cameras):
                raise IndexError("Camera index out of range")

            del self.cameras[index]
            self.save()

    # ------------------------------------------------------------------
    # Persistence
    # ------------------------------------------------------------------
    def save(self) -> None:
        """
        Save cameras to JSON using an atomic write pattern.
        """
        with self._lock:
            data: list[dict] = []

            for cam in self.cameras:
                data.append(
                    {
                        "name": getattr(cam, "name", ""),
                        "ip": getattr(cam, "ip", ""),
                        "rtsp": getattr(cam, "rtsp", ""),
                        "username": getattr(cam, "username", ""),
                        "password": getattr(cam, "password", ""),
                        "status": getattr(cam, "status", "unknown"),
                        "online": getattr(cam, "online", False),
                        "recording": getattr(cam, "recording", False),
                        "motion": getattr(cam, "motion", False),
                    }
                )

            tmp_file = self.storage_file.with_suffix(self.storage_file.suffix + ".tmp")
            tmp_file.write_text(json.dumps(data, indent=4, ensure_ascii=False), encoding="utf-8")
            tmp_file.replace(self.storage_file)

    def load(self) -> None:
        """
        Load cameras from JSON file.
        If file doesn't exist or is invalid, the manager starts empty.
        """
        with self._lock:
            if not self.storage_file.exists():
                self.cameras = []
                return

            try:
                raw = json.loads(self.storage_file.read_text(encoding="utf-8"))

                if not isinstance(raw, list):
                    raise ValueError("Invalid cameras.json format: expected a list")

                loaded: list[Camera] = []

                for item in raw:
                    if not isinstance(item, dict):
                        continue

                    cam = Camera(
                        name=item.get("name", ""),
                        ip=item.get("ip", ""),
                        rtsp=item.get("rtsp", ""),
                        username=item.get("username", ""),
                        password=item.get("password", ""),
                    )

                    cam.status = item.get("status", "unknown")
                    cam.online = item.get("online", False)
                    cam.recording = item.get("recording", False)
                    cam.motion = item.get("motion", False)

                    loaded.append(cam)

                self.cameras = loaded

            except (json.JSONDecodeError, OSError, ValueError) as exc:
                print(f"Error loading cameras.json: {exc}")
                self.cameras = []

    # ------------------------------------------------------------------
    # Utilities
    # ------------------------------------------------------------------
    def to_list(self) -> list[dict]:
        with self._lock:
            return [
                {
                    "name": cam.name,
                    "ip": cam.ip,
                    "rtsp": cam.rtsp,
                    "username": cam.username,
                    "password": cam.password,
                    "status": getattr(cam, "status", "unknown"),
                    "online": getattr(cam, "online", False),
                    "recording": getattr(cam, "recording", False),
                    "motion": getattr(cam, "motion", False),
                }
                for cam in self.cameras
            ]
