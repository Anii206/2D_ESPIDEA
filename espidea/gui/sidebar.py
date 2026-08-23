"""
Sidebar Component (Metrics, Legend, Layer Toggles, Elements Treeview) - Walls, Doors & Windows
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

        ttk.Label(sb, text="2D ESPIDEA ARCHITECT", style="H1.TLabel").pack(anchor="w")
        ttk.Label(sb, text="Walls, Doors & Windows Inspector", style="Muted.TLabel").pack(anchor="w", pady=(2, 12))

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
            ("Structural Walls", "show_walls"),
            ("Doors & Swings",   "show_doors"),
            ("Windows",          "show_windows"),
        ]:
            if var_name in self.vars:
                ttk.Checkbutton(sb, text=text, variable=self.vars[var_name],
                                style="Dark.TCheckbutton",
                                command=self.handlers["draw"]).pack(anchor="w", pady=2)

        # Buttons
        btns = ttk.Frame(sb, style="Dark.TFrame")
        btns.pack(fill=tk.X, pady=(12, 8))
        ttk.Button(btns, text="Export SVG", style="Blue.TButton",
                   command=self.handlers["export_svg"]).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 3))
        ttk.Button(btns, text="Reset View", style="Slate.TButton",
                   command=self.handlers["reset_view"]).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(3, 0))

        # Elements tree
        ttk.Label(sb, text="Architectural Elements", style="H2.TLabel").pack(anchor="w", pady=(8, 4))

        tree_frame = ttk.Frame(sb, style="Dark.TFrame")
        tree_frame.pack(fill=tk.BOTH, expand=True)

        self.tree = ttk.Treeview(tree_frame, columns=("Pos", "Width"),
                                  show="tree headings",
                                  style="Dark.Treeview", height=14)
        self.tree.heading("#0",   text="Element", anchor="w")
        self.tree.heading("Pos",  text="Position", anchor="center")
        self.tree.heading("Width", text="Span / Width", anchor="center")
        self.tree.column("#0",   width=130, minwidth=90)
        self.tree.column("Pos",  width=90,  anchor="center")
        self.tree.column("Width", width=70,  anchor="center")

        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.pack(fill=tk.BOTH, expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.handlers["on_tree_select"])

    def update_metrics(self, b_width, b_height, walls, doors, windows):
        total_walls = len(walls)
        total_doors = len(doors)
        total_windows = len(windows)
        self.metrics_lbl.config(
            text=(f"Footprint: {b_width} m x {b_height} m\n"
                  f"Structural Walls: {total_walls}\n"
                  f"Doors: {total_doors} | Windows: {total_windows}")
        )

    def populate_tree(self, walls, doors, windows):
        self.tree.delete(*self.tree.get_children())

        # Walls group
        walls_node = self.tree.insert("", "end", iid="group_walls", text=f"Walls ({len(walls)})", values=("", ""))
        for idx, w in enumerate(walls):
            w_type = "Ext" if w.wall_type == "exterior" else "Int"
            span = round(((w.x2 - w.x1)**2 + (w.y2 - w.y1)**2)**0.5, 1)
            self.tree.insert(walls_node, "end", iid=f"wall_{idx}",
                             text=f"Wall #{idx+1} ({w_type})",
                             values=(f"({w.x1:.1f},{w.y1:.1f})", f"{span}m"))

        # Doors group
        doors_node = self.tree.insert("", "end", iid="group_doors", text=f"Doors ({len(doors)})", values=("", ""))
        for idx, d in enumerate(doors):
            orient_str = "H" if d.orientation == "h" else "V"
            self.tree.insert(doors_node, "end", iid=f"door_{idx}",
                             text=f"Door #{idx+1} ({orient_str})",
                             values=(f"({d.x:.1f},{d.y:.1f})", f"{d.width}m"))

        # Windows group
        win_node = self.tree.insert("", "end", iid="group_windows", text=f"Windows ({len(windows)})", values=("", ""))
        for idx, w in enumerate(windows):
            orient_str = "H" if w.orientation == "h" else "V"
            self.tree.insert(win_node, "end", iid=f"win_{idx}",
                             text=f"Window #{idx+1} ({orient_str})",
                             values=(f"({w.x:.1f},{w.y:.1f})", f"{w.width}m"))

    def _build_legend(self, parent):
        leg = tk.Frame(parent, bg="#0f172a")
        leg.pack(fill=tk.X, pady=(6, 0))
        tk.Label(leg, text="Legend", bg="#0f172a", fg="#94a3b8",
                 font=("Segoe UI", 8, "bold")).grid(row=0, column=0, columnspan=4, sticky="w")

        items = [
            ("#334155", "Walls"),
            ("#ef4444", "Doors & Swings"),
            ("#0284c7", "Windows"),
        ]
        for i, (color, label) in enumerate(items):
            col = i % 2
            row = 1 + i // 2
            box = tk.Frame(leg, bg=color, width=12, height=12)
            box.grid(row=row, column=col*2, padx=(0, 4), pady=3, sticky="w")
            tk.Label(leg, text=label, bg="#0f172a", fg="#94a3b8",
                     font=("Segoe UI", 8)).grid(row=row, column=col*2+1, sticky="w", padx=(0, 8))
