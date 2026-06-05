import tkinter as tk
from tkinter import ttk, messagebox
from typing import Optional

from utils.styles import COLORS


class StorageSettingsWindow:
    """
    Storage settings window for managing recording drives/volumes.
    """

    DRIVE_TYPES = ["HDD", "SSD", "NAS", "Network Storage"]

    def __init__(self, parent: Optional[tk.Widget] = None) -> None:
        self.parent = parent
        self.window = tk.Toplevel(parent)
        self.window.title("Storage Settings")
        self.window.geometry("700x520")
        self.window.configure(bg=COLORS.get("panel", "#1e1e1e"))
        self.window.resizable(False, False)
        self.window.grab_set()

        self.tree: ttk.Treeview
        self.entry_path: ttk.Entry
        self.combo_type: ttk.Combobox
        self.entry_max_size: ttk.Entry
        self.recording_enabled_var = tk.BooleanVar(value=True)
        self.delete_oldest_var = tk.BooleanVar(value=True)

        self._build_ui()
        self._load_sample_data()

    # ------------------------------------------------------------------
    # UI Construction
    # ------------------------------------------------------------------
    def _build_ui(self) -> None:
        title = tk.Label(
            self.window,
            text="Storage Settings",
            font=("Arial", 14, "bold"),
            bg=COLORS.get("panel", "#1e1e1e"),
            fg=COLORS.get("text", "#ffffff"),
            pady=12,
        )
        title.pack(fill="x")

        content = tk.Frame(self.window, bg=COLORS.get("panel", "#1e1e1e"))
        content.pack(fill="both", expand=True, padx=12, pady=8)

        self._build_drive_list(content)
        self._build_details_panel(content)
        self._build_actions(content)

    def _build_drive_list(self, parent: tk.Widget) -> None:
        frame = tk.LabelFrame(
            parent,
            text="Available Storage Volumes",
            bg=COLORS.get("panel", "#1e1e1e"),
            fg=COLORS.get("text", "#ffffff"),
            padx=10,
            pady=8,
        )
        frame.pack(fill="both", expand=True, pady=(0, 10))

        columns = ("path", "type", "total", "free", "usage")
        self.tree = ttk.Treeview(frame, columns=columns, show="headings", height=8)

        headings = {
            "path": "Path",
            "type": "Type",
            "total": "Total Size",
            "free": "Free Space",
            "usage": "Usage",
        }

        widths = {
            "path": 220,
            "type": 100,
            "total": 100,
            "free": 100,
            "usage": 80,
        }

        for col in columns:
            self.tree.heading(col, text=headings[col])
            self.tree.column(col, width=widths[col], anchor="center")

        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tree.bind("<<TreeviewSelect>>", self._on_tree_select)

    def _build_details_panel(self, parent: tk.Widget) -> None:
        details = tk.LabelFrame(
            parent,
            text="Selected Volume Details",
            bg=COLORS.get("panel", "#1e1e1e"),
            fg=COLORS.get("text", "#ffffff"),
            padx=12,
            pady=10,
        )
        details.pack(fill="x", pady=(0, 10))

        tk.Label(
            details,
            text="Path:",
            bg=COLORS.get("panel", "#1e1e1e"),
            fg=COLORS.get("text", "#ffffff"),
        ).grid(row=0, column=0, sticky="w", pady=5)

        self.entry_path = ttk.Entry(details, width=50)
        self.entry_path.grid(row=0, column=1, sticky="ew", pady=5, padx=8)

        tk.Label(
            details,
            text="Type:",
            bg=COLORS.get("panel", "#1e1e1e"),
            fg=COLORS.get("text", "#ffffff"),
        ).grid(row=1, column=0, sticky="w", pady=5)

        self.combo_type = ttk.Combobox(details, values=self.DRIVE_TYPES, state="readonly", width=47)
        self.combo_type.grid(row=1, column=1, sticky="ew", pady=5, padx=8)

        tk.Label(
            details,
            text="Max Size (GB):",
            bg=COLORS.get("panel", "#1e1e1e"),
            fg=COLORS.get("text", "#ffffff"),
        ).grid(row=2, column=0, sticky="w", pady=5)

        self.entry_max_size = ttk.Entry(details, width=50)
        self.entry_max_size.grid(row=2, column=1, sticky="ew", pady=5, padx=8)

        ttk.Checkbutton(
            details,
            text="Enable recording on this storage",
            variable=self.recording_enabled_var,
        ).grid(row=3, column=1, sticky="w", pady=5)

        ttk.Checkbutton(
            details,
            text="Delete oldest recordings when full",
            variable=self.delete_oldest_var,
        ).grid(row=4, column=1, sticky="w", pady=5)

        details.columnconfigure(1, weight=1)

    def _build_actions(self, parent: tk.Widget) -> None:
        actions = tk.Frame(parent, bg=COLORS.get("panel", "#1e1e1e"))
        actions.pack(fill="x", pady=(4, 0))

        ttk.Button(actions, text="Add Volume", command=self.add_volume).pack(side="left", padx=4)
        ttk.Button(actions, text="Remove Selected", command=self.remove_selected).pack(side="left", padx=4)
        ttk.Button(actions, text="Save Changes", command=self.save_changes).pack(side="right", padx=4)
        ttk.Button(actions, text="Close", command=self.window.destroy).pack(side="right", padx=4)

    # ------------------------------------------------------------------
    # Data / Behavior
    # ------------------------------------------------------------------
    def _load_sample_data(self) -> None:
        """
        Temporary sample data.
        Replace this with real storage discovery or config loading.
        """
        sample_rows = [
            ("/media/storage1", "HDD", "2000 GB", "900 GB", "55%"),
            ("/media/storage2", "SSD", "1000 GB", "500 GB", "50%"),
        ]

        for row in sample_rows:
            self.tree.insert("", "end", values=row)

    def _on_tree_select(self, event=None) -> None:
        selected = self.tree.selection()
        if not selected:
            return

        item = self.tree.item(selected[0], "values")
        if not item:
            return

        path, drive_type, total, free, usage = item

        self.entry_path.delete(0, tk.END)
        self.entry_path.insert(0, path)

        self.combo_type.set(drive_type)

        self.entry_max_size.delete(0, tk.END)

        # Try to extract a numeric approximation from total size
        total_value = str(total).replace("GB", "").replace("TB", "").strip()
        self.entry_max_size.insert(0, total_value)

    def add_volume(self) -> None:
        path = self.entry_path.get().strip()
        drive_type = self.combo_type.get().strip()
        max_size = self.entry_max_size.get().strip()

        if not path:
            messagebox.showwarning("Validation Error", "Storage path is required.")
            return

        if not drive_type:
            messagebox.showwarning("Validation Error", "Storage type is required.")
            return

        if not max_size:
            messagebox.showwarning("Validation Error", "Maximum size is required.")
            return

        values = (path, drive_type, f"{max_size} GB", "0 GB", "0%")
        self.tree.insert("", "end", values=values)
        self._clear_form()

    def remove_selected(self) -> None:
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Remove Volume", "Please select a volume to remove.")
            return

        for item in selected:
            self.tree.delete(item)

        self._clear_form()

    def save_changes(self) -> None:
        """
        Placeholder for persistence.
        In the next phase this should be connected to config/database storage.
        """
        all_items = []
        for item_id in self.tree.get_children():
            all_items.append(self.tree.item(item_id, "values"))

        messagebox.showinfo(
            "Storage Settings",
            f"{len(all_items)} storage volume(s) saved successfully."
        )

    def _clear_form(self) -> None:
        self.entry_path.delete(0, tk.END)
        self.combo_type.set("")
        self.entry_max_size.delete(0, tk.END)
        self.recording_enabled_var.set(True)
        self.delete_oldest_var.set(True)


def storage_settings(parent: Optional[tk.Widget] = None) -> StorageSettingsWindow:
    """
    Open the storage settings window and return its controller instance.
    """
    return StorageSettingsWindow(parent)
