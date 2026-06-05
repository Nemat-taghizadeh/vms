import tkinter as tk
from utils.styles import COLORS


def system_info(parent):
    win = tk.Toplevel(parent)
    win.title("System Info")
    win.geometry("350x260")
    win.config(bg=COLORS["panel"])
    win.grab_set()

    title = tk.Label(
        win,
        text="System Information",
        fg="white",
        bg=COLORS["panel"],
        font=("Arial", 12, "bold")
    )
    title.pack(pady=10)

    info = [
        "Version: 1.0.0",
        "CPU: 4 Cores",
        "RAM: 8 GB",
        "OS: Linux/Windows",
        "Uptime: 02:13:44"
    ]

    for i in info:
        tk.Label(win, text=i, fg="white", bg=COLORS["panel"],
                 font=("Arial", 10)).pack(anchor="w", padx=20, pady=3)

    tk.Button(win, text="Close", bg=COLORS["button"], fg="white",
              command=win.destroy).pack(pady=15)
