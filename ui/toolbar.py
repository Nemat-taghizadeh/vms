from PySide6.QtWidgets import QToolBar, QWidget, QHBoxLayout, QToolButton, QSizePolicy
from PySide6.QtGui import QAction, QIcon
from PySide6.QtCore import QSize, Qt


class Toolbar(QToolBar):
    def __init__(self, parent=None):
        super().__init__("Toolbar", parent)

        self.setMovable(False)
        self.setFloatable(False)
        self.setAllowedAreas(Qt.TopToolBarArea)
        self.setIconSize(QSize(22, 22))
        self.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
        self.setObjectName("MainToolbar")

        # container widget for cleaner commercial-style grouping
        self._container = QWidget(self)
        self._container_layout = QHBoxLayout(self._container)
        self._container_layout.setContentsMargins(10, 6, 10, 6)
        self._container_layout.setSpacing(8)

        self.addWidget(self._container)

        # -------- Left group: camera operations --------
        self._create_camera_actions()

        # -------- Middle separator visual group --------
        self._add_spacer(20)

        # -------- View/layout group --------
        self._create_layout_actions()

        # -------- Right group: session/view actions --------
        self._add_spacer(20)
        self._create_session_actions()

        # Apply polished commercial-style stylesheet
        self.setStyleSheet("""
            QToolBar#MainToolbar {
                background: #15181d;
                border: none;
                border-bottom: 1px solid #2a2f36;
                spacing: 6px;
                padding: 0px;
            }

            QToolButton {
                color: #e7e9ee;
                background: transparent;
                border: 1px solid transparent;
                border-radius: 8px;
                padding: 7px 10px;
                margin: 2px;
                font-size: 11px;
                min-width: 64px;
            }

            QToolButton:hover {
                background: #242932;
                border: 1px solid #3a404a;
            }

            QToolButton:pressed {
                background: #1f242c;
            }

            QToolButton:checked {
                background: #2d3642;
                border: 1px solid #4e5a6a;
                color: white;
            }

            QToolButton:disabled {
                color: #666b73;
                background: transparent;
                border: 1px solid transparent;
            }
        """)

    # ======================================================
    # UI builders
    # ======================================================

    def _create_camera_actions(self):
        self.add_camera = QAction(QIcon("icons/camera.svg"), "Add Camera", self)
        self.snapshot = QAction(QIcon("icons/snapshot.svg"), "Snapshot", self)

        self.add_camera_btn = self._make_button(self.add_camera)
        self.snapshot_btn = self._make_button(self.snapshot)

        self._container_layout.addWidget(self.add_camera_btn)
        self._container_layout.addWidget(self.snapshot_btn)

    def _create_layout_actions(self):
        self.layout1 = QAction(QIcon("icons/grid1.svg"), "1x1", self)
        self.layout2 = QAction(QIcon("icons/grid2.svg"), "2x2", self)
        self.layout3 = QAction(QIcon("icons/grid3.svg"), "3x3", self)
        self.layout4 = QAction(QIcon("icons/grid4.svg"), "4x4", self)

        self.layout1_btn = self._make_button(self.layout1, checkable=True)
        self.layout2_btn = self._make_button(self.layout2, checkable=True)
        self.layout3_btn = self._make_button(self.layout3, checkable=True)
        self.layout4_btn = self._make_button(self.layout4, checkable=True)

        self._container_layout.addWidget(self.layout1_btn)
        self._container_layout.addWidget(self.layout2_btn)
        self._container_layout.addWidget(self.layout3_btn)
        self._container_layout.addWidget(self.layout4_btn)

        # default active layout
        self.layout1_btn.setChecked(True)

    def _create_session_actions(self):
        self.record = QAction(QIcon("icons/record.svg"), "Record", self)
        self.record.setCheckable(True)

        self.fullscreen = QAction(QIcon("icons/fullscreen.svg"), "Fullscreen", self)

        self.record_btn = self._make_button(self.record, checkable=True)
        self.fullscreen_btn = self._make_button(self.fullscreen)

        self._container_layout.addWidget(self.record_btn)
        self._container_layout.addWidget(self.fullscreen_btn)

    # ======================================================
    # Helpers
    # ======================================================

    def _make_button(self, action: QAction, checkable: bool = False) -> QToolButton:
        btn = QToolButton(self)
        btn.setDefaultAction(action)
        btn.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
        btn.setAutoRaise(True)
        btn.setCheckable(checkable or action.isCheckable())
        btn.setCursor(Qt.PointingHandCursor)
        btn.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        btn.setMinimumWidth(72)
        btn.setIconSize(QSize(22, 22))
        return btn

    def _add_spacer(self, width: int):
        spacer = QWidget(self)
        spacer.setFixedWidth(width)
        self._container_layout.addWidget(spacer)
