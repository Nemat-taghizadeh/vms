import tkinter as tk
from datetime import datetime


class EventLog(tk.Frame):
    """
    ویجت رسمی نمایش لاگ‌های سیستم برای VMS
    ظاهر تیره، دارای مهر زمانی و قابلیت اسکرول خودکار
    """

    def __init__(self, master=None, **kwargs):
        super().__init__(master, bg="#1a1a1a", **kwargs)

        # هدر بخش لاگ
        self.header = tk.Label(
            self,
            text="System Event Log",
            bg="#1a1a1a",
            fg="#888888",
            font=("Segoe UI", 9, "bold")
        )
        self.header.pack(anchor="nw", padx=15, pady=(5, 2))

        # کانتینر متن و اسکرول‌بار
        self.text_frame = tk.Frame(self, bg="#1a1a1a")
        self.text_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        self.text_area = tk.Text(
            self.text_frame,
            height=6,
            bg="#252526",  # رنگ پس‌زمینه کادر متن (خاکستری تیره)
            fg="#dcdcdc",  # رنگ متن
            font=("Consolas", 9),
            relief="flat",
            padx=10,
            pady=5,
            state="disabled"  # غیرقابل ویرایش توسط کاربر
        )

        self.scrollbar = tk.Scrollbar(self.text_frame, command=self.text_area.yview)
        self.text_area.config(yscrollcommand=self.scrollbar.set)

        self.scrollbar.pack(side="right", fill="y")
        self.text_area.pack(side="left", fill="both", expand=True)

    def add_event(self, message: str, level: str = "INFO"):
        """
        افزودن لاگ جدید با فرمت [زمان] [سطح] پیام
        """
        self.text_area.config(state="normal")
        timestamp = datetime.now().strftime("%H:%M:%S")
        log_entry = f"[{timestamp}] [{level}] {message}\n"

        self.text_area.insert("end", log_entry)
        self.text_area.see("end")  # اسکرول خودکار به انتهای لیست
        self.text_area.config(state="disabled")

    def clear_logs(self):
        """پاک کردن تمام لاگ‌ها"""
        self.text_area.config(state="normal")
        self.text_area.delete("1.0", "end")
        self.text_area.config(state="disabled")
