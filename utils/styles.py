DARK_STYLE = """
QMainWindow {
    background-color: #1e1f22;
}

/* Menu Bar */
QMenuBar {
    background-color: #2b2d30;
    color: #e6e6e6;
}

QMenuBar::item:selected {
    background-color: #3a3d41;
}

QMenu {
    background-color: #2b2d30;
    color: #e6e6e6;
    border: 1px solid #3a3d41;
}

QMenu::item:selected {
    background-color: #3a3d41;
}

/* Toolbar */
QToolBar {
    background: #2b2d30;
    border-bottom: 1px solid #3a3d41;
    spacing: 6px;
}

QToolButton {
    background: transparent;
    border: none;
    padding: 6px;
}

QToolButton:hover {
    background-color: #3a3d41;
    border-radius: 4px;
}

QToolButton:pressed {
    background-color: #4b6eaf;
}

/* Sidebar */
QWidget#Sidebar {
    background-color: #252526;
    border-right: 1px solid #3a3d41;
}

QPushButton {
    background-color: transparent;
    color: #e6e6e6;
    text-align: left;
    padding: 8px 12px;
    border: none;
}

QPushButton:hover {
    background-color: #3a3d41;
}

QPushButton:checked {
    background-color: #4b6eaf;
}

/* Video tiles */
QFrame#VideoTile {
    background-color: #111;
    border: 1px solid #2d2d2d;
}

QFrame#VideoTile[selected="true"] {
    border: 2px solid #4b6eaf;
}

/* Labels */
QLabel {
    color: #e6e6e6;
}

/* Scrollbars */
QScrollBar:vertical {
    background: #2b2d30;
    width: 10px;
}

QScrollBar::handle:vertical {
    background: #3a3d41;
    border-radius: 5px;
}

QScrollBar::handle:vertical:hover {
    background: #4b6eaf;
}
"""
