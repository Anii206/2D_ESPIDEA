"""
Sidebar Component (Metrics, Legend, Layer Toggles, Treeview)
"""

import tkinter as tk
from tkinter import ttk

class SidebarComponent:
    def __init__(self, parent_frame, app_handlers, vars_dict):
        self.frame = parent_frame
        self.handlers = app_handlers
        self.vars = vars_dict

        self._build_sidebar()

    def _build_sidebar(self):
        sb = self.frame

        ttk.Label(sb, text="MARWADI UNIVERSITY ARCHITECT", style="H1.TLabel").pack(anchor="w")
        ttk.Label(sb, text="60-Acre Campus Master Plan Inspector", style="Muted.TLabel").pack(anchor="w", pady=(2, 12))

        # Metrics Card
        self.metrics_card = tk.Frame(sb, bg="#0f172a", padx=12, pady=10)
        self.metrics_card.pack(fill=tk.X, pady=(0, 12))

        tk.Label(self.metrics_card, text="Building Metrics", bg="#0f172a", fg="#f8fafc",
                 font=("Segoe UI", 10, "bold")).pack(anchor="w")
        self.metrics_lbl = tk.Label(self.metrics_card, text="", bg="#0f172a", fg="#94a3b8",
                                    font=("Segoe UI", 8), justify=tk.LEFT)
        self.metrics_lbl.pack(anchor="w", pady=(4, 0))

        # Legend
        self._build_legend(sb)

        # Layer Toggles
        ttk.Label(sb, text="Display Layers", style="H2.TLabel").pack(anchor="w", pady=(12, 4))
        for text, var_name in [
            ("Grid Lines",       "show_grid"),
            ("Nested Sub-Rooms", "show_sub"),
            ("Furniture",        "show_furn"),
            ("Room Labels",      "show_labels"),
            ("Dimensions",       "show_dims"),
            ("Doors & Swings",   "show_doors"),
            ("Windows",          "show_windows"),
        ]:
            ttk.Checkbutton(sb, text=text, variable=self.vars[var_name],
                            style="Dark.TCheckbutton",
                            command=self.handlers["draw"]).pack(anchor="w", pady=1)

        # Buttons
        btns = ttk.Frame(sb, style="Dark.TFrame")
        btns.pack(fill=tk.X, pady=(12, 8))
        ttk.Button(btns, text="+ Add Room", style="Blue.TButton",
                   command=self.handlers["add_room"]).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 3))
        ttk.Button(btns, text="Export SVG", style="Blue.TButton",
                   command=self.handlers["export_svg"]).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(3, 0))
        ttk.Button(btns, text="Reset View", style="Slate.TButton",
                   command=self.handlers["reset_view"]).pack(fill=tk.X, pady=(3, 0))

        # Room tree
        ttk.Label(sb, text="Room Tree", style="H2.TLabel").pack(anchor="w", pady=(8, 4))

        tree_frame = ttk.Frame(sb, style="Dark.TFrame")
        tree_frame.pack(fill=tk.BOTH, expand=True)

        self.tree = ttk.Treeview(tree_frame, columns=("Cat", "Area"),
                                  show="tree headings",
                                  style="Dark.Treeview", height=14)
        self.tree.heading("#0",   text="Room Name", anchor="w")
        self.tree.heading("Cat",  text="Type",      anchor="center")
        self.tree.heading("Area", text="Area m²",   anchor="center")
        self.tree.column("#0",   width=140, minwidth=100)
        self.tree.column("Cat",  width=80,  anchor="center")
        self.tree.column("Area", width=60,  anchor="center")

        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.pack(fill=tk.BOTH, expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.handlers["on_tree_select"])

    def update_metrics(self, b_width, b_height, rooms):
        total_rooms = len(rooms)
        total_sub   = sum(len(r.sub_rooms) for r in rooms)
        total_area  = round(sum(r.area for r in rooms), 1)
        sqft        = round(total_area * 10.7639, 0)
        self.metrics_lbl.config(
            text=(f"Footprint : {b_width} m x {b_height} m\n"
                  f"Gross Area: {total_area} m²  ({sqft:,.0f} sq ft)\n"
                  f"Main Rooms: {total_rooms}     Sub-Rooms: {total_sub}")
        )

    def populate_tree(self, rooms):
        self.tree.delete(*self.tree.get_children())
        for idx, r in enumerate(rooms):
            pid = self.tree.insert("", "end", iid=f"r_{idx}",
                                   text=r.name,
                                   values=(r.category, f"{r.area}"))
            for si, sr in enumerate(r.sub_rooms):
                self.tree.insert(pid, "end", iid=f"sr_{idx}_{si}",
                                 text=f"  ↳ {sr.name}",
                                 values=(sr.category, f"{sr.area}"))

    def _build_legend(self, parent):
        leg = tk.Frame(parent, bg="#0f172a")
        leg.pack(fill=tk.X, pady=(6, 0))
        tk.Label(leg, text="Legend", bg="#0f172a", fg="#94a3b8",
                 font=("Segoe UI", 8, "bold")).grid(row=0, column=0, columnspan=4, sticky="w")

        items = [
            ("#3f51b5", "Furniture"),
            ("#ef4444", "Doors"),
            ("#0284c7", "Windows"),
            ("#b0bec5", "Stairs"),
        ]
        for i, (color, label) in enumerate(items):
            col = i % 2
            row = 1 + i // 2
            box = tk.Frame(leg, bg=color, width=12, height=12)
            box.grid(row=row, column=col*2, padx=(0, 3), pady=2, sticky="w")
            tk.Label(leg, text=label, bg="#0f172a", fg="#94a3b8",
                     font=("Segoe UI", 8)).grid(row=row, column=col*2+1, sticky="w")
