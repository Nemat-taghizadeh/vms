import tkinter as tk
from tkinter import ttk, messagebox
from utils.styles import COLORS


def users_window(parent):

    win = tk.Toplevel(parent)
    win.title("User Management")
    win.geometry("420x430")
    win.config(bg=COLORS["panel"])
    win.grab_set()  # modal

    title = tk.Label(win, text="User Accounts", fg="white",
                     bg=COLORS["panel"], font=("Arial", 12, "bold"))
    title.pack(pady=10)

    # --------------------------
    # USER LIST
    # --------------------------
    frame_list = tk.Frame(win, bg=COLORS["panel"])
    frame_list.pack(fill="both", padx=10, pady=5)

    columns = ("username", "role")
    tree = ttk.Treeview(frame_list, columns=columns, show="headings", height=8)
    tree.heading("username", text="Username")
    tree.heading("role", text="Role")
    tree.pack(side="left", fill="both", expand=True)

    scrollbar = ttk.Scrollbar(frame_list, command=tree.yview)
    scrollbar.pack(side="right", fill="y")
    tree.configure(yscrollcommand=scrollbar.set)

    # default users
    users = [
        ("admin", "Administrator"),
        ("operator", "Operator"),
        ("viewer", "Viewer")
    ]
    for u in users:
        tree.insert("", "end", values=u)

    # --------------------------
    # ADD USER FORM
    # --------------------------
    form = tk.Frame(win, bg=COLORS["panel"])
    form.pack(fill="x", padx=10, pady=10)

    tk.Label(form, text="Username:", fg="white", bg=COLORS["panel"]).grid(row=0, column=0, sticky="w")
    entry_user = tk.Entry(form, bg=COLORS["input"], fg="white")
    entry_user.grid(row=0, column=1, padx=10, pady=5)

    tk.Label(form, text="Role:", fg="white", bg=COLORS["panel"]).grid(row=1, column=0, sticky="w")
    combo_role = ttk.Combobox(form, values=["Administrator", "Operator", "Viewer"])
    combo_role.grid(row=1, column=1, padx=10, pady=5)

    # --------------------------
    # BUTTONS
    # --------------------------
    def add_user():
        u = entry_user.get().strip()
        r = combo_role.get().strip()

        if not u:
            return messagebox.showwarning("Warning", "Username cannot be empty")

        tree.insert("", "end", values=(u, r))
        entry_user.delete(0, "end")

    def delete_user():
        sel = tree.selection()
        if not sel:
            return
        tree.delete(sel)

    tk.Button(win, text="Add User", bg=COLORS["button"], fg="white",
              command=add_user).pack(pady=3)

    tk.Button(win, text="Delete Selected", bg=COLORS["button"], fg="white",
              command=delete_user).pack(pady=3)

    tk.Button(win, text="Save Changes", bg=COLORS["button"], fg="white").pack(pady=10)

    tk.Button(win, text="Close", bg=COLORS["button"], fg="white",
              command=win.destroy).pack(pady=5)
