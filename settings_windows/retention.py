import tkinter as tk
from tkinter import ttk
from utils.styles import COLORS


def retention_settings(parent):
    win = tk.Toplevel(parent)
    win.title("Retention Settings")
    win.geometry("360x320")
    win.config(bg=COLORS["panel"])
    win.grab_set()

    title = tk.Label(win, text="Retention Policy", fg="white",
                     bg=COLORS["panel"], font=("Arial", 12))
    title.pack(pady=10)

    frame = tk.Frame(win, bg=COLORS["panel"])
    frame.pack(padx=10, pady=10)

    tk.Label(frame, text="Camera:", fg="white", bg=COLORS["panel"]).grid(row=0, column=0, sticky="w")
    combo_cam = ttk.Combobox(frame, values=[f"Camera {i}" for i in range(1, 9)])
    combo_cam.grid(row=0, column=1, padx=10, pady=3)

    tk.Label(frame, text="Retention (Days):", fg="white", bg=COLORS["panel"]).grid(row=1, column=0, sticky="w")
    entry_days = tk.Entry(frame, bg=COLORS["input"], fg="white")
    entry_days.grid(row=1, column=1, padx=10, pady=3)

    tk.Button(win, text="Save", bg=COLORS["button"], fg="white").pack(pady=15)
    tk.Button(win, text="Close", bg=COLORS["button"], fg="white",
              command=win.destroy).pack()
