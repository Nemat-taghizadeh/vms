import cv2
import threading
import time


class RTSPClient:
    """
    یک RTSP Client ساده که:
    - استریم باز می‌کند
    - در صورت قطع شدن reconnect می‌شود
    - فریم خام به درخواست کننده تحویل می‌دهد
    """

    def __init__(self, url: str, reconnect_interval=3, health_timeout=5):
        self.url = url
        self.cap = None

        self.running = False
        self.last_frame_time = 0

        self.reconnect_interval = reconnect_interval
        self.health_timeout = health_timeout

        self.frame = None

        self.thread = None

    # ---------------------------------------------------------
    #   PUBLIC API
    # ---------------------------------------------------------

    def start(self):
        """
        شروع thread دریافت فریم
        """
        if self.running:
            return

        self.running = True
        self.thread = threading.Thread(target=self._run, daemon=True)
        self.thread.start()

    def stop(self):
        """
        توقف کامل اتصال
        """
        self.running = False
        time.sleep(0.1)

        if self.cap:
            self.cap.release()
            self.cap = None

    def get_latest_frame(self):
        """
        آخرین فریم خام خوانده شده
        برای استفاده VideoPlayer
        """
        return self.frame

    # ---------------------------------------------------------
    #   INTERNAL LOOP
    # ---------------------------------------------------------

    def _run(self):
        """
        حلقه اصلی دریافت فریم + مدیریت reconnect
        """
        while self.running:

            if not self.cap or not self.cap.isOpened():
                self._connect()

            ret, frame = (False, None)

            if self.cap and self.cap.isOpened():
                ret, frame = self.cap.read()

            if ret:
                self.frame = frame
                self.last_frame_time = time.time()

            else:
                # بدون فریم → احتمال قطع شدن
                if time.time() - self.last_frame_time > self.health_timeout:
                    self._reconnect()

            time.sleep(0.01)  # جلوگیری از مصرف CPU بالا

    # ---------------------------------------------------------
    #   CONNECTION MANAGEMENT
    # ---------------------------------------------------------

    def _connect(self):
        """
        اتصال اولیه
        """
        try:
            self.cap = cv2.VideoCapture(self.url)
            if not self.cap.isOpened():
                time.sleep(self.reconnect_interval)
        except:
            time.sleep(self.reconnect_interval)

    def _reconnect(self):
        """
        reconnect در صورت health failure
        """
        if self.cap:
            self.cap.release()
            self.cap = None

        time.sleep(self.reconnect_interval)
        self._connect()
