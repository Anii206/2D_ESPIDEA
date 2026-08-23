"""
Tkinter Canvas Renderer Engine
"""

import tkinter as tk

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

class CanvasRenderer:
    def __init__(self, canvas, b_width=30.0, b_height=20.0):
        self.canvas   = canvas
        self.b_width  = b_width
        self.b_height = b_height

    def w2s(self, x, y, pan_x, pan_y, scale):
        """World (meters) -> Screen (pixels)."""
        sx = pan_x + x * scale
        sy = pan_y + (self.b_height - y) * scale
        return sx, sy

    def render(self, app_state):
        c = self.canvas
        c.delete("all")

        scale      = app_state["scale"]
        pan_x      = app_state["pan_x"]
        pan_y      = app_state["pan_y"]
        sel_room   = app_state["sel_room"]
        rooms      = app_state["rooms"]
        doors      = app_state["doors"]
        windows    = app_state["windows"]
        furniture  = app_state["furniture"]

        show_grid    = app_state["show_grid"]
        show_sub     = app_state["show_sub"]
        show_furn    = app_state["show_furn"]
        show_labels  = app_state["show_labels"]
        show_dims    = app_state["show_dims"]
        show_doors   = app_state["show_doors"]
        show_windows = app_state["show_windows"]

        # ① Grid
        if show_grid:
            for gx in range(int(self.b_width) + 1):
                x1, y1 = self.w2s(gx, 0, pan_x, pan_y, scale)
                x2, y2 = self.w2s(gx, self.b_height, pan_x, pan_y, scale)
                major = (gx % 5 == 0)
                c.create_line(x1, y1, x2, y2,
                              fill="#dde1e7" if major else "#f0f2f5",
                              width=1.5 if major else 0.8)

            for gy in range(int(self.b_height) + 1):
                x1, y1 = self.w2s(0, gy, pan_x, pan_y, scale)
                x2, y2 = self.w2s(self.b_width, gy, pan_x, pan_y, scale)
                major = (gy % 5 == 0)
                c.create_line(x1, y1, x2, y2,
                              fill="#dde1e7" if major else "#f0f2f5",
                              width=1.5 if major else 0.8)

            # Axis labels
            for gx in range(0, int(self.b_width) + 1, 5):
                x, y = self.w2s(gx, 0, pan_x, pan_y, scale)
                c.create_text(x, y + 12, text=f"{gx}m", fill="#94a3b8", font=("Segoe UI", 7))
            for gy in range(0, int(self.b_height) + 1, 5):
                x, y = self.w2s(0, gy, pan_x, pan_y, scale)
                c.create_text(x - 16, y, text=f"{gy}m", fill="#94a3b8", font=("Segoe UI", 7))

        # ② Main Rooms & Sub-Rooms
        for r in rooms:
            cat = r.category
            _, border = CAT_COLORS.get(cat, ("#f8fafc", "#1e3a8a"))

            if r is sel_room:
                fill_color = "#dbeafe"
                border_color = "#1d4ed8"
                bw = 4
            else:
                fill_color = r.color
                border_color = border
                bw = 2.5

            x1, y1 = self.w2s(r.x, r.y + r.height, pan_x, pan_y, scale)
            x2, y2 = self.w2s(r.x + r.width, r.y, pan_x, pan_y, scale)
            c.create_rectangle(x1, y1, x2, y2, fill=fill_color, outline=border_color, width=bw)

            # Sub-rooms
            if show_sub:
                for sr in r.sub_rooms:
                    sx1, sy1 = self.w2s(sr.x, sr.y + sr.height, pan_x, pan_y, scale)
                    sx2, sy2 = self.w2s(sr.x + sr.width, sr.y, pan_x, pan_y, scale)
                    c.create_rectangle(sx1, sy1, sx2, sy2, fill=sr.color, outline="#2563eb", width=1.5, dash=(5, 3))
                    if show_labels:
                        mx = (sx1 + sx2) / 2
                        my = (sy1 + sy2) / 2
                        c.create_text(mx, my - 5, text=sr.name, fill="#0369a1", font=("Segoe UI", 8, "bold"), width=int(sx2 - sx1) - 4)
                        if show_dims:
                            c.create_text(mx, my + 8, text=f"{sr.area} m²", fill="#64748b", font=("Segoe UI", 7), width=int(sx2 - sx1) - 4)

            # Room label
            if show_labels:
                cx = (x1 + x2) / 2
                base_y = y1 + (y2 - y1) * (0.3 if (r.sub_rooms and show_sub) else 0.5)
                c.create_text(cx, base_y - 7, text=r.name, fill="#0f172a", font=("Segoe UI", 10, "bold"), width=int(x2 - x1) - 6)
                if show_dims:
                    c.create_text(cx, base_y + 9, text=f"{r.width}m x {r.height}m  |  {r.area} m²", fill="#475569", font=("Segoe UI", 8), width=int(x2 - x1) - 6)

        # ③ Windows
        if show_windows:
            for w in windows:
                if w.orientation == "h":
                    x1, y = self.w2s(w.x, w.y, pan_x, pan_y, scale)
                    x2, _ = self.w2s(w.x + w.width, w.y, pan_x, pan_y, scale)
                    c.create_rectangle(x1, y - 4, x2, y + 4, fill="#bae6fd", outline="#0284c7", width=2)
                    c.create_line(x1, y, x2, y, fill="#0284c7", width=1)
                else:
                    x, y1 = self.w2s(w.x, w.y, pan_x, pan_y, scale)
                    _, y2 = self.w2s(w.x, w.y - w.width, pan_x, pan_y, scale)
                    c.create_rectangle(x - 4, y1, x + 4, y2, fill="#bae6fd", outline="#0284c7", width=2)
                    c.create_line(x, y1, x, y2, fill="#0284c7", width=1)

        # ④ Doors
        if show_doors:
            for d in doors:
                dw = d.width * scale
                if d.orientation == "h":
                    hx, hy = self.w2s(d.x, d.y, pan_x, pan_y, scale)
                    ex, _  = self.w2s(d.x + d.width, d.y, pan_x, pan_y, scale)
                    c.create_line(hx, hy, ex, hy, fill="#f8fafc", width=8)
                    c.create_line(hx, hy, ex, hy, fill="#ef4444", width=3)
                    sd = d.swing_dir
                    c.create_arc(hx - dw, hy - dw, hx + dw, hy + dw, start=0 if sd > 0 else 90, extent=90, style=tk.ARC, outline="#fca5a5", width=1.5, dash=(4, 3))
                else:
                    hx, hy = self.w2s(d.x, d.y, pan_x, pan_y, scale)
                    _,  ey = self.w2s(d.x, d.y - d.width, pan_x, pan_y, scale)
                    c.create_line(hx, hy, hx, ey, fill="#f8fafc", width=8)
                    c.create_line(hx, hy, hx, ey, fill="#ef4444", width=3)
                    sd = d.swing_dir
                    c.create_arc(hx - dw, hy - dw, hx + dw, hy + dw, start=270 if sd > 0 else 180, extent=90, style=tk.ARC, outline="#fca5a5", width=1.5, dash=(4, 3))

        # ⑤ Furniture
        if show_furn:
            for f in furniture:
                fx1, fy1 = self.w2s(f.x, f.y + f.h, pan_x, pan_y, scale)
                fx2, fy2 = self.w2s(f.x + f.w, f.y, pan_x, pan_y, scale)
                c.create_rectangle(fx1, fy1, fx2, fy2, fill=f.color, outline="#1e293b", width=1.2)
                if show_labels:
                    mx = (fx1 + fx2) / 2
                    my = (fy1 + fy2) / 2
                    c.create_text(mx, my, text=f.name, fill="#ffffff", font=("Segoe UI", 7, "bold"), width=int(fx2 - fx1) - 2)

        # ⑥ Outer boundary
        bx1, by1 = self.w2s(0, self.b_height, pan_x, pan_y, scale)
        bx2, by2 = self.w2s(self.b_width, 0, pan_x, pan_y, scale)
        c.create_rectangle(bx1, by1, bx2, by2, outline="#0d47a1", width=5, fill="")

        # ⑦ Compass & Scale bar
        self._draw_compass()
        self._draw_scale_bar(scale)

    def _draw_compass(self):
        c = self.canvas
        cx, cy, r = 55, 55, 22
        c.create_oval(cx - r, cy - r, cx + r, cy + r, fill="#1e293b", outline="#475569", width=2)
        c.create_polygon(cx, cy - r + 4, cx - 5, cy + 6, cx + 5, cy + 6, fill="#ef4444", outline="")
        c.create_polygon(cx, cy + r - 4, cx - 5, cy - 6, cx + 5, cy - 6, fill="#94a3b8", outline="")
        c.create_text(cx, cy - r - 9, text="N", fill="#f8fafc", font=("Segoe UI", 9, "bold"))

    def _draw_scale_bar(self, scale):
        c = self.canvas
        bar_m  = 5
        bar_px = bar_m * scale
        cx, cy = 130, 30
        c.create_line(cx, cy, cx + bar_px, cy, fill="#1e293b", width=3)
        c.create_line(cx, cy - 5, cx, cy + 5, fill="#1e293b", width=2)
        c.create_line(cx + bar_px, cy - 5, cx + bar_px, cy + 5, fill="#1e293b", width=2)
        c.create_text(cx + bar_px / 2, cy - 10, text=f"{bar_m} m", fill="#1e293b", font=("Segoe UI", 8, "bold"))
