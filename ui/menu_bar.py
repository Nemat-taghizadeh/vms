from PySide6.QtWidgets import QMenuBar, QMenu
from PySide6.QtGui import QAction


class MenuBar(QMenuBar):

    def __init__(self, parent=None):
        super().__init__(parent)

        self.create_file_menu()
        self.create_view_menu()
        self.create_camera_menu()
        self.create_recording_menu()
        self.create_tools_menu()
        self.create_help_menu()

    def create_file_menu(self):
        file_menu = self.addMenu("File")

        self.new_project = QAction("New Project", self)
        self.open_project = QAction("Open Project", self)
        self.save_project = QAction("Save Project", self)
        self.exit_action = QAction("Exit", self)

        file_menu.addAction(self.new_project)
        file_menu.addAction(self.open_project)
        file_menu.addAction(self.save_project)
        file_menu.addSeparator()
        file_menu.addAction(self.exit_action)

    def create_view_menu(self):
        view_menu = self.addMenu("View")

        self.live_view = QAction("Live View", self)
        self.playback = QAction("Playback", self)
        self.fullscreen = QAction("Fullscreen", self)

        view_menu.addAction(self.live_view)
        view_menu.addAction(self.playback)
        view_menu.addSeparator()
        view_menu.addAction(self.fullscreen)

    def create_camera_menu(self):
        camera_menu = self.addMenu("Cameras")

        self.add_camera = QAction("Add Camera", self)
        self.edit_camera = QAction("Edit Camera", self)
        self.remove_camera = QAction("Remove Camera", self)

        camera_menu.addAction(self.add_camera)
        camera_menu.addAction(self.edit_camera)
        camera_menu.addAction(self.remove_camera)

    def create_recording_menu(self):
        rec_menu = self.addMenu("Recording")

        self.start_record = QAction("Start Recording", self)
        self.stop_record = QAction("Stop Recording", self)
        self.storage_settings = QAction("Storage Settings", self)

        rec_menu.addAction(self.start_record)
        rec_menu.addAction(self.stop_record)
        rec_menu.addSeparator()
        rec_menu.addAction(self.storage_settings)

    def create_tools_menu(self):
        tools_menu = self.addMenu("Tools")

        self.event_log = QAction("Event Log", self)
        self.system_info = QAction("System Info", self)
        self.settings_action = QAction("Settings", self)    # <-- اضافه شد

        tools_menu.addAction(self.event_log)
        tools_menu.addAction(self.system_info)
        tools_menu.addSeparator()
        tools_menu.addAction(self.settings_action)          # <-- اضافه شد

    def create_help_menu(self):
        help_menu = self.addMenu("Help")

        self.about = QAction("About", self)

        help_menu.addAction(self.about)
