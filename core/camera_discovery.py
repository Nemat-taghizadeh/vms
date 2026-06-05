import socket
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from core.camera import Camera


# اگر نیاز به تست RTSP واقعی داری، OpenCV را ایمپورت کن (اختیاری)
# import cv2

class CameraDiscoveryPro:
    def __init__(self, timeout=0.3):
        self.timeout = timeout
        self._stop_event = threading.Event()
        # پورت‌های رایج دوربین‌های مداربسته
        self.ports_to_check = [80, 554, 8554, 8080]

    def stop(self):
        """متوقف کردن عملیات اسکن."""
        self._stop_event.set()

    def _is_port_open(self, ip, port):
        """بررسی باز بودن یک پورت خاص روی یک IP."""
        if self._stop_event.is_set():
            return False

        try:
            with socket.create_connection((ip, port), timeout=self.timeout):
                return True
        except (socket.timeout, OSError):
            return False

    def _probe_camera(self, ip):
        """بررسی اینکه آیا IP یک دوربین است یا خیر."""
        if self._stop_event.is_set():
            return None

        # مرحله ۱: چک کردن پورت‌ها
        is_active = False
        for port in self.ports_to_check:
            if self._is_port_open(ip, port):
                is_active = True
                break

        if not is_active:
            return None

        # مرحله ۲: ساخت آبجکت دوربین (می‌توان اینجا نام‌گذاری هوشمند یا تشخیص برند اضافه کرد)
        # برای شروع، یک آبجکت Camera می‌سازیم
        default_rtsp = f"rtsp://{ip}:554/stream"  # پیش‌فرض

        # نکته: اگر برند خاصی داری، اینجا می‌توانی مسیر RTSP را حدس بزنی
        return Camera(
            name=f"Camera {ip.split('.')[-1]}",
            ip=ip,
            rtsp=default_rtsp
        )

    def scan_subnet_fast(self, base_ip, start=1, end=254, workers=64):
        """
        اسکن سریع ساب‌نت و بازگرداندن لیستی از اشیاء Camera.
        """
        self._stop_event.clear()
        found_cameras = []

        # تولید لیست IPها
        ip_list = [f"{base_ip}.{i}" for i in range(start, end + 1)]

        with ThreadPoolExecutor(max_workers=workers) as executor:
            # دیکشنری برای نگاشت تسک‌ها به IP
            future_to_ip = {executor.submit(self._probe_camera, ip): ip for ip in ip_list}

            for future in as_completed(future_to_ip):
                if self._stop_event.is_set():
                    break

                try:
                    camera = future.result()
                    if camera:
                        found_cameras.append(camera)
                except Exception:
                    continue

        # مرتب‌سازی بر اساس آخرین بخش IP
        found_cameras.sort(key=lambda x: int(x.ip.split('.')[-1]))
        return found_cameras
