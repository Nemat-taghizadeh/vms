import sys
from PySide6.QtWidgets import QApplication

from ui.main_window import MainWindow

try:
    from utils.styles import DARK_STYLE
except Exception:
    DARK_STYLE = ""


def main():
    app = QApplication(sys.argv)

    app.setApplicationName("NasimCompany")
    if DARK_STYLE:
        app.setStyleSheet(DARK_STYLE)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()
