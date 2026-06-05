:::writing

VMS (Video Management System)
A lightweight desktop Video Management System built with Python, PySide6, and OpenCV.

This project provides a modular architecture for managing IP cameras, displaying live streams, and handling recording features.

Features
Multi‑camera live view
RTSP stream support
Grid video layout
Camera management
Recorder support
Modular architecture (core / ui / utils)
Project Structure
text
vms/
│
├── core/
│   ├── camera.py
│   ├── camera_manager.py
│   ├── rtsp_client.py
│   ├── rtsp_player.py
│   └── video_player.py
│
├── ui/
│   ├── main_window.py
│   ├── video_grid.py
│   ├── video_tile.py
│   ├── sidebar.py
│   └── toolbar.py
│
├── settings_windows/
│
├── utils/
│
├── cameras.json
├── main.py
└── requirements.txt
Installation
Clone the repository:

text
git clone https://github.com/Nemat-taghizadeh/vms.git
cd vms
Create virtual environment:

text
python -m venv .venv
Activate it:

Windows

text
.venv\Scripts\activate
Install dependencies:

text
pip install -r requirements.txt
Run the application:

text
python main.py
Technologies
Python
PySide6 (Qt UI)
OpenCV
RTSP streaming
Future Improvements
Video recording manager
Motion detection
Playback timeline
User permissions
Storage management
License
MIT License

:::