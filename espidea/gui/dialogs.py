"""
GUI Dialog Windows (Add Room Dialog)
"""

import tkinter as tk
from tkinter import ttk, messagebox
from ..models.room import Room

CAT_COLORS = {
    "Master Bedroom": ("#fff8e1", "#f9a825"),
    "Bedroom":        ("#fff3e0", "#fb8c00"),
    "Living/Kitchen": ("#fafafa", "#1565c0"),
    "Foyer":          ("#fff9c4", "#f57f17"),
    "Hallway":        ("#ede7f6", "#6a1b9a"),
    "Gym":            ("#e8f5e9", "#2e7d32"),
    "Garage":         ("#eceff1", "#546e7a"),
    "Utility":        ("#f3e5f5", "#8e24aa"),
    "Entertainment":  ("#e8eaf6", "#3949ab"),
    "Playroom":       ("#fce4ec", "#c62828"),
    "Outdoor":        ("#e8f5e9", "#388e3c"),
    "Room":           ("#f8fafc", "#1e3a8a"),
}

class AddRoomDialog:
    def __init__(self, parent_root, on_add_callback):
        self.root = parent_root
        self.on_add_callback = on_add_callback

        self.dlg = tk.Toplevel(self.root)
        self.dlg.title("Add Custom Room")
        self.dlg.geometry("360x440")
        self.dlg.configure(bg="#1e293b")
        self.dlg.grab_set()

        fields = [
            ("Room Name",   "New Room"),
            ("X (m)",       "0.0"),
            ("Y (m)",       "0.0"),
            ("Width (m)",   "4.0"),
            ("Height (m)",  "3.0"),
            ("Category",    "Room"),
        ]
        self.entries = {}
        for i, (lbl, default) in enumerate(fields):
            tk.Label(self.dlg, text=lbl, bg="#1e293b", fg="#e2e8f0",
                     font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=20, pady=(10 if i == 0 else 4, 1))
            e = ttk.Entry(self.dlg)
            e.insert(0, default)
            e.pack(fill=tk.X, padx=20)
            self.entries[lbl] = e

        ttk.Button(self.dlg, text="Create Room", style="Blue.TButton",
                   command=self.save).pack(fill=tk.X, padx=20, pady=18)

    def save(self):
        try:
            name = self.entries["Room Name"].get().strip() or "New Room"
            rx   = float(self.entries["X (m)"].get())
            ry   = float(self.entries["Y (m)"].get())
            rw   = float(self.entries["Width (m)"].get())
            rh   = float(self.entries["Height (m)"].get())
            cat  = self.entries["Category"].get().strip() or "Room"

            nr = Room(name, rx, ry, rw, rh, color="#dbeafe", category=cat)
            self.on_add_callback(nr)
            self.dlg.destroy()
            messagebox.showinfo("Added", f"'{name}' added to the floor plan.")
        except ValueError:
            messagebox.showerror("Error", "Please enter valid numeric values.")
