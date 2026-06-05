from __future__ import annotations

import os
from functools import partial
from typing import Optional

from PySide6.QtCore import Slot
from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QVBoxLayout,
    QWidget,
)

from core.camera_manager import CameraManager
from core.video_player import VideoPlayer
from core.recorder import CameraRecorder
from ui.sidebar import Sidebar
from ui.timeline import Timeline
from ui.toolbar import Toolbar
from ui.video_grid import VideoGrid

try:
    from ui.menu_bar import MenuBar
except ImportError:
    MenuBar = None  # type: ignore

try:
    from ui.add_camera_dialog import AddCameraDialog
except ImportError:
    AddCameraDialog = None  # type: ignore

try:
    from ui.settings_dialog import SettingsDialog
except ImportError:
    SettingsDialog = None  # type: ignore

try:
    from settings_windows.recording import RecordingSettingsDialog
except ImportError:
    RecordingSettingsDialog = None  # type: ignore


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()

        self.camera_manager = CameraManager()

        # key = id(tile)
        self.tile_players = {}
        self.tile_recorders = {}

        self.is_recording: bool = False
        self.recording_output_dir = os.path.join(os.getcwd(), "recordings")

        self.menu_bar: Optional[QWidget] = None
        self.sidebar: Optional[Sidebar] = None
        self.toolbar: Optional[Toolbar] = None
        self.video_grid: Optional[VideoGrid] = None
        self.timeline: Optional[QWidget] = None

        self._setup_ui()
        self._setup_connections_safe()
        self.load_all_cameras()

    # --------------------------------------------------
    # UI setup
    # --------------------------------------------------
    def _setup_ui(self) -> None:
        self.setWindowTitle("NasimRayane")
        self.resize(1400, 900)

        self._create_menu_bar()
        self._create_widgets()
        self._create_layout()

    def _create_menu_bar(self) -> None:
        if MenuBar is None:
            return

        try:
            self.menu_bar = MenuBar(self)
            self.setMenuBar(self.menu_bar)
        except RuntimeError as exc:
            self.menu_bar = None
            QMessageBox.warning(
                self,
                "Menu Bar",
                f"Menu bar could not be initialized:\n{exc}",
            )

    def _create_widgets(self) -> None:
        self.sidebar = Sidebar()
        self.toolbar = Toolbar()
        self.video_grid = VideoGrid()

        try:
            self.timeline = Timeline()
        except RuntimeError:
            self.timeline = QLabel("Timeline")
            self.timeline.setFixedHeight(120)

    def _create_layout(self) -> None:
        if (
            self.sidebar is None
            or self.toolbar is None
            or self.video_grid is None
            or self.timeline is None
        ):
            raise RuntimeError("Main window widgets are not initialized correctly.")

        main_widget = QWidget(self)
        self.setCentralWidget(main_widget)

        root_layout = QHBoxLayout(main_widget)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        right_widget = QWidget(main_widget)
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(0)

        right_layout.addWidget(self.toolbar)
        right_layout.addWidget(self.video_grid, 1)
        right_layout.addWidget(self.timeline)

        root_layout.addWidget(self.sidebar)
        root_layout.addWidget(right_widget, 1)

    # --------------------------------------------------
    # Safe connect helper
    # --------------------------------------------------
    def _safe_connect(self, obj, signal_name: str, handler) -> bool:
        if obj is None:
            return False

        sig = getattr(obj, signal_name, None)
        if sig is None:
            return False

        try:
            sig.connect(handler)
            return True
        except (TypeError, RuntimeError):
            return False

    # --------------------------------------------------
    # Helpers
    # --------------------------------------------------
    def _camera_name(self, camera) -> str:
        if camera is None:
            return "camera"
        return getattr(camera, "name", None) or getattr(camera, "title", None) or "camera"

    def _camera_rtsp(self, camera) -> str:
        if camera is None:
            return ""

        method = getattr(camera, "effective_rtsp", None)
        if callable(method):
            try:
                return method()
            except (AttributeError, TypeError, ValueError):
                pass

        return getattr(camera, "rtsp_url", "") or getattr(camera, "rtsp", "")

    def _tile_key(self, tile) -> int:
        return id(tile)

    def _ensure_recorder_for_tile(self, tile, camera) -> CameraRecorder:
        key = self._tile_key(tile)
        recorder = self.tile_recorders.get(key)

        if recorder is None:
            recorder = CameraRecorder(
                camera_name=self._camera_name(camera),
                save_path=self.recording_output_dir,
            )
            self.tile_recorders[key] = recorder

        return recorder

    def _on_player_frame_for_recording(self, tile, camera, frame) -> None:
        if not self.is_recording or tile is None:
            return

        recorder = self._ensure_recorder_for_tile(tile, camera)

        try:
            if not recorder.is_recording:
                ok = recorder.start(frame)
                if not ok:
                    return
            recorder.write(frame)
        except Exception:
            pass

    def _stop_and_delete_player(self, tile) -> None:
        if tile is None:
            return

        key = self._tile_key(tile)

        player = self.tile_players.pop(key, None)
        if player is not None:
            try:
                player.stop()
            except Exception:
                pass

            try:
                player.deleteLater()
            except Exception:
                pass

        recorder = self.tile_recorders.pop(key, None)
        if recorder is not None:
            try:
                recorder.stop()
            except Exception:
                pass

        try:
            tile.player = None
        except Exception:
            pass

    def _attach_player_to_tile(self, tile, player: VideoPlayer) -> None:
        if tile is None or player is None:
            return

        layout = tile.layout()
        if layout is None:
            player.setParent(tile)
            player.show()
            return

        placeholder = getattr(tile, "video_label", None)
        if placeholder is not None:
            try:
                layout.replaceWidget(placeholder, player)
                placeholder.deleteLater()
                tile.video_label = None
                return
            except Exception:
                pass

        try:
            layout.addWidget(player)
        except Exception:
            player.setParent(tile)
            player.show()

    # --------------------------------------------------
    # Connections
    # --------------------------------------------------
    def _setup_connections_safe(self) -> None:
        if self.toolbar is None or self.sidebar is None:
            return

        for n in (1, 2, 3, 4):
            action = getattr(self.toolbar, f"layout_{n}", None)
            if action is not None:
                self._safe_connect(
                    action,
                    "triggered",
                    lambda _checked=False, k=n: self._set_grid_safe(k),
                )

        for n in (1, 2, 3, 4):
            action = getattr(self.toolbar, f"layout{n}", None)
            if action is not None:
                self._safe_connect(
                    action,
                    "triggered",
                    lambda _checked=False, k=n: self._set_grid_safe(k),
                )

        self._safe_connect(
            getattr(self.toolbar, "add_camera_btn", None),
            "clicked",
            self.open_add_camera,
        )
        self._safe_connect(
            getattr(self.toolbar, "add_camera", None),
            "triggered",
            self.open_add_camera,
        )

        self._safe_connect(
            getattr(self.toolbar, "snapshot_btn", None),
            "clicked",
            self.take_snapshot,
        )

        self._safe_connect(
            getattr(self.toolbar, "record", None),
            "toggled",
            self.toggle_recording,
        )

        self._safe_connect(
            getattr(self.toolbar, "fullscreen_btn", None),
            "clicked",
            self.toggle_fullscreen,
        )

        if self.menu_bar is not None:
            self._safe_connect(
                getattr(self.menu_bar, "exit_action", None),
                "triggered",
                self.close,
            )
            self._safe_connect(
                getattr(self.menu_bar, "settings_action", None),
                "triggered",
                self.open_settings,
            )
            self._safe_connect(
                getattr(self.menu_bar, "start_record", None),
                "triggered",
                self.start_recording,
            )
            self._safe_connect(
                getattr(self.menu_bar, "stop_record", None),
                "triggered",
                self.stop_recording,
            )
            self._safe_connect(
                getattr(self.menu_bar, "storage_settings", None),
                "triggered",
                self.open_recording_settings,
            )

        self._safe_connect(
            self.sidebar,
            "camera_selected",
            self.on_sidebar_camera_clicked,
        )

    def _set_grid_safe(self, count: int) -> None:
        if self.video_grid is None:
            return

        try:
            self.video_grid.set_grid(count)
        except (AttributeError, TypeError, RuntimeError) as exc:
            QMessageBox.warning(
                self,
                "Grid Layout",
                f"Unable to change grid layout:\n{exc}",
            )

    @Slot()
    def toggle_fullscreen(self) -> None:
        if self.isFullScreen():
            self.showNormal()
        else:
            self.showFullScreen()

    @Slot()
    def take_snapshot(self) -> None:
        if self.video_grid is None:
            return

        for method_name in ("snapshot_current", "take_snapshot", "capture_snapshot"):
            method = getattr(self.video_grid, method_name, None)
            if callable(method):
                try:
                    method()
                    return
                except (RuntimeError, OSError) as exc:
                    QMessageBox.warning(self, "Snapshot", f"Snapshot failed:\n{exc}")
                    return

        QMessageBox.information(
            self,
            "Snapshot",
            "Snapshot handler is not available in this build.",
        )

    @Slot(bool)
    def toggle_recording(self, checked: bool) -> None:
        if checked:
            self.start_recording()
        else:
            self.stop_recording()

    @Slot()
    def start_recording(self) -> None:
        self.is_recording = True

        if self.toolbar is not None and hasattr(self.toolbar, "record"):
            try:
                if not self.toolbar.record.isChecked():
                    self.toolbar.record.setChecked(True)
            except Exception:
                pass

    @Slot()
    def stop_recording(self) -> None:
        self.is_recording = False

        if self.toolbar is not None and hasattr(self.toolbar, "record"):
            try:
                if self.toolbar.record.isChecked():
                    self.toolbar.record.setChecked(False)
            except Exception:
                pass

        for recorder in list(self.tile_recorders.values()):
            try:
                recorder.stop()
            except Exception:
                pass

    @Slot()
    def open_recording_settings(self) -> None:
        if RecordingSettingsDialog is None:
            QMessageBox.information(
                self,
                "Recording Settings",
                "Recording settings dialog is not available in this build.",
            )
            return

        try:
            dlg = RecordingSettingsDialog(self)
            dlg.exec()
        except RuntimeError as exc:
            QMessageBox.warning(
                self,
                "Recording Settings",
                f"Could not open recording settings:\n{exc}",
            )

    @Slot()
    def open_settings(self) -> None:
        if SettingsDialog is None:
            QMessageBox.information(
                self,
                "Settings",
                "Settings dialog is not available in this build.",
            )
            return

        try:
            dlg = SettingsDialog(self.camera_manager, self)
        except TypeError:
            dlg = SettingsDialog(self)

        if hasattr(dlg, "cameras_changed"):
            try:
                dlg.cameras_changed.connect(self.on_cameras_changed)
            except (TypeError, RuntimeError):
                pass

        dlg.exec()

    @Slot()
    def on_cameras_changed(self) -> None:
        if self.video_grid is not None:
            try:
                self.video_grid.clear_all()
            except (AttributeError, RuntimeError):
                pass

        self.load_all_cameras()

    @Slot()
    def open_add_camera(self) -> None:
        if AddCameraDialog is None:
            QMessageBox.information(
                self,
                "Add Camera",
                "AddCameraDialog is not available in this build.",
            )
            return

        try:
            dialog = AddCameraDialog(self.camera_manager, self)
        except TypeError:
            dialog = AddCameraDialog(self)

        if dialog.exec():
            self.load_last_camera()

    def load_last_camera(self) -> None:
        index = self.camera_manager.count() - 1
        if index >= 0:
            self.load_camera(index)
            self.refresh_sidebar()

    def load_all_cameras(self) -> None:
        cameras = []
        for i in range(self.camera_manager.count()):
            try:
                cam = self.camera_manager.get_camera(i)
            except (IndexError, AttributeError):
                continue

            if cam:
                cameras.append(cam)
                self.load_camera(i)

        if self.sidebar is not None and hasattr(self.sidebar, "set_cameras"):
            try:
                self.sidebar.set_cameras(cameras)
            except (TypeError, RuntimeError):
                pass

    def refresh_sidebar(self) -> None:
        cameras = []
        for i in range(self.camera_manager.count()):
            try:
                cam = self.camera_manager.get_camera(i)
            except (IndexError, AttributeError):
                continue

            if cam:
                cameras.append(cam)

        if self.sidebar is not None and hasattr(self.sidebar, "set_cameras"):
            try:
                self.sidebar.set_cameras(cameras)
            except (TypeError, RuntimeError):
                pass

    def load_camera(self, index: int) -> None:
        if self.video_grid is None:
            return

        try:
            camera = self.camera_manager.get_camera(index)
            tile = self.video_grid.get_tile(index)
        except (IndexError, AttributeError, RuntimeError):
            return

        if camera is None or tile is None:
            return

        self._stop_and_delete_player(tile)

        player = VideoPlayer()
        key = self._tile_key(tile)
        self.tile_players[key] = player
        tile.player = player

        try:
            player.signals.frame_captured.connect(
                partial(self._on_player_frame_for_recording, tile, camera)
            )
        except Exception:
            pass

        rtsp = self._camera_rtsp(camera)

        try:
            player.start(rtsp)
        except TypeError:
            try:
                player.start()
            except RuntimeError:
                return
        except RuntimeError:
            return

        self._attach_player_to_tile(tile, player)

    @Slot(object)
    def on_sidebar_camera_clicked(self, camera) -> None:
        if camera is None or self.video_grid is None:
            return

        try:
            tile = self.video_grid.get_tile(0)
        except (AttributeError, RuntimeError):
            return

        if tile is None:
            return

        self._stop_and_delete_player(tile)

        player = VideoPlayer()
        key = self._tile_key(tile)
        self.tile_players[key] = player
        tile.player = player

        try:
            player.signals.frame_captured.connect(
                partial(self._on_player_frame_for_recording, tile, camera)
            )
        except Exception:
            pass

        rtsp = self._camera_rtsp(camera)

        try:
            player.start(rtsp)
        except RuntimeError:
            return

        self._attach_player_to_tile(tile, player)

    def test_rtsp_url(self, url: str) -> None:
        test_player = VideoPlayer()
        ok = False

        try:
            ok = bool(test_player.start(url, test_only=True))
        except TypeError:
            try:
                test_player.start(url)
                ok = True
            except RuntimeError:
                ok = False
        except RuntimeError:
            ok = False

        if ok:
            QMessageBox.information(self, "RTSP Test", "Connection OK.")
        else:
            QMessageBox.warning(self, "RTSP Test", "Failed to connect.")

        try:
            test_player.stop()
        except Exception:
            pass

        try:
            test_player.deleteLater()
        except Exception:
            pass

    def closeEvent(self, event) -> None:
        if self.video_grid is not None:
            for i in range(64):
                try:
                    tile = self.video_grid.get_tile(i)
                except (AttributeError, RuntimeError, IndexError):
                    break

                if tile is None:
                    break

                self._stop_and_delete_player(tile)

        for recorder in list(self.tile_recorders.values()):
            try:
                recorder.stop()
            except Exception:
                pass

        self.tile_recorders.clear()
        self.tile_players.clear()

        super().closeEvent(event)
