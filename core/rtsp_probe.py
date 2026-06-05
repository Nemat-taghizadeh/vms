import socket
import time
from urllib.parse import urlparse


def test_rtsp(rtsp_url, timeout=4):
    """
    Returns:
        (ok: bool, reason: str)
    """

    parsed = urlparse(rtsp_url)

    if not parsed.hostname:
        return False, "RTSP URL نامعتبر است"

    host = parsed.hostname
    port = parsed.port or 554

    try:
        sock = socket.create_connection((host, port), timeout=timeout)

        # RTSP OPTIONS
        req = (
            f"OPTIONS {rtsp_url} RTSP/1.0\r\n"
            f"CSeq: 1\r\n\r\n"
        )

        sock.sendall(req.encode())
        data = sock.recv(1024).decode(errors="ignore")

        sock.close()

        if "401 Unauthorized" in data:
            return False, "یوزرنیم یا پسورد اشتباه است"

        if "RTSP/1.0 200" in data:
            return True, "اتصال موفق"

        return False, "دوربین پاسخ معتبر نداد"

    except socket.timeout:
        return False, "Timeout – دوربین در دسترس نیست"

    except ConnectionRefusedError:
        return False, "RTSP فعال نیست"

    except Exception as e:
        return False, f"خطای شبکه: {e}"
