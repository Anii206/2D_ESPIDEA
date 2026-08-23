"""
Toolbar & Status Bar Components
"""

import tkinter as tk

class ToolbarComponent:
    def __init__(self, parent_frame, handlers):
        self.frame = parent_frame
        self.handlers = handlers

        self.toolbar = tk.Frame(self.frame, bg="#0f172a", height=40)
        self.toolbar.pack(fill=tk.X, side=tk.TOP)
        self.toolbar.pack_propagate(False)

        tk.Label(self.toolbar, text="2D ARCHITECTURAL CANVAS  |  Scroll to Zoom  |  Drag to Pan",
                 bg="#0f172a", fg="#94a3b8",
                 font=("Segoe UI", 8)).pack(side=tk.LEFT, padx=14, pady=10)

        for txt, cmd in [("Zoom In", self.handlers["zoom_in"]),
                         ("Zoom Out", self.handlers["zoom_out"]),
                         ("Fit View", self.handlers["fit_view"])]:
            tk.Button(self.toolbar, text=txt, bg="#0284c7", fg="white", bd=0, padx=10,
                      font=("Segoe UI", 8, "bold"), command=cmd,
                      relief=tk.FLAT, cursor="hand2").pack(side=tk.RIGHT, padx=4, pady=7)

        # Status Bar
        self.status_var = tk.StringVar(value="Click a room to inspect it.")
        self.status = tk.Label(self.frame, textvariable=self.status_var,
                               bg="#0f172a", fg="#64748b",
                               font=("Segoe UI", 8), anchor="w", padx=10)
        self.status.pack(fill=tk.X, side=tk.BOTTOM)

    def set_status(self, text):
        self.status_var.set(text)
