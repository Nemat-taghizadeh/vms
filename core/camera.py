from __future__ import annotations


class Camera:
    """
    A clean, extendable data model for representing a single network camera.
    Compatible with CameraManager and all UI settings dialogs.
    """

    def __init__(
        self,
        name: str,
        ip: str,
        rtsp: str = "",
        username: str = "",
        password: str = "",
        rtsp_path: str = "",
    ):

        self.name = name.strip()
        self.ip = ip.strip()

        self.rtsp = rtsp.strip()
        self.username = username.strip()
        self.password = password.strip()
        self.rtsp_path = rtsp_path.strip()

        # Runtime flags
        self.status = "unknown"
        self.online = False
        self.recording = False
        self.motion = False

        self._validate()

    # --------------------------------------------------------
    # Compatibility layer with old code (rtsp_url)
    # --------------------------------------------------------

    @property
    def rtsp_url(self):
        return self.rtsp

    @rtsp_url.setter
    def rtsp_url(self, value):
        self.rtsp = value.strip()

    # --------------------------------------------------------
    # Validation
    # --------------------------------------------------------

    def _validate(self):

        if not self.name:
            raise ValueError("Camera name cannot be empty")

        if not self.ip:
            raise ValueError("Camera IP cannot be empty")

    # --------------------------------------------------------
    # Utility: Build RTSP if not explicitly provided
    # --------------------------------------------------------

    def effective_rtsp(self) -> str:

        if self.rtsp:
            return self.rtsp

        path = self.rtsp_path if self.rtsp_path else "/stream1"

        if self.username and self.password:
            return f"rtsp://{self.username}:{self.password}@{self.ip}{path}"

        return f"rtsp://{self.ip}{path}"

    # --------------------------------------------------------
    # Representation
    # --------------------------------------------------------

    def __repr__(self):
        return f"<Camera name={self.name} ip={self.ip} rtsp={self.effective_rtsp()}>"
