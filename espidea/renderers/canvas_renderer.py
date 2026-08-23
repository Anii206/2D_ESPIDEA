"""
Tkinter Canvas Renderer Engine - Architectural Walls, Doors & Windows
"""

import tkinter as tk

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

        scale        = app_state.get("scale", 38.0)
        pan_x        = app_state.get("pan_x", 360.0)
        pan_y        = app_state.get("pan_y", 30.0)
        sel_elem     = app_state.get("sel_elem")
        walls        = app_state.get("walls", [])
        doors        = app_state.get("doors", [])
        windows      = app_state.get("windows", [])
        show_walls   = app_state.get("show_walls", True)
        show_doors   = app_state.get("show_doors", True)
        show_windows = app_state.get("show_windows", True)

        # ① Walls (Exterior & Interior)
        if show_walls:
            for w in walls:
                x1, y1 = self.w2s(w.x1, w.y1, pan_x, pan_y, scale)
                x2, y2 = self.w2s(w.x2, w.y2, pan_x, pan_y, scale)
                is_selected = (w is sel_elem)
                wall_color = "#f59e0b" if is_selected else ("#0f172a" if w.wall_type == "exterior" else "#334155")
                wall_width = 4.5 if w.wall_type == "exterior" else 3.0
                c.create_line(x1, y1, x2, y2, fill=wall_color, width=wall_width, capstyle=tk.PROJECTING)

        # ② Doors & Swing Arcs
        if show_doors:
            for d in doors:
                dw = d.width * scale
                is_selected = (d is sel_elem)
                leaf_color = "#f59e0b" if is_selected else "#ef4444"
                arc_color = "#fde68a" if is_selected else "#fca5a5"
                leaf_width = 3.5 if is_selected else 2.5

                if d.orientation == "h":
                    hx, hy = self.w2s(d.x, d.y, pan_x, pan_y, scale)
                    ex, _  = self.w2s(d.x + d.width, d.y, pan_x, pan_y, scale)
                    # Wall opening gap
                    c.create_line(hx, hy, ex, hy, fill="#f8fafc", width=6)
                    # Door leaf
                    c.create_line(hx, hy, ex, hy, fill=leaf_color, width=leaf_width)
                    # Swing arc
                    sd = d.swing_dir
                    c.create_arc(hx - dw, hy - dw, hx + dw, hy + dw,
                                 start=0 if sd > 0 else 90, extent=90,
                                 style=tk.ARC, outline=arc_color, width=1.5, dash=(4, 3))
                else:
                    hx, hy = self.w2s(d.x, d.y, pan_x, pan_y, scale)
                    _,  ey = self.w2s(d.x, d.y - d.width, pan_x, pan_y, scale)
                    # Wall opening gap
                    c.create_line(hx, hy, hx, ey, fill="#f8fafc", width=6)
                    # Door leaf
                    c.create_line(hx, hy, hx, ey, fill=leaf_color, width=leaf_width)
                    # Swing arc
                    sd = d.swing_dir
                    c.create_arc(hx - dw, hy - dw, hx + dw, hy + dw,
                                 start=270 if sd > 0 else 180, extent=90,
                                 style=tk.ARC, outline=arc_color, width=1.5, dash=(4, 3))

        # ③ Windows
        if show_windows:
            for w in windows:
                is_selected = (w is sel_elem)
                outline_color = "#f59e0b" if is_selected else "#0284c7"
                fill_color = "#fef3c7" if is_selected else "#bae6fd"
                line_width = 2.5 if is_selected else 2.0

                if w.orientation == "h":
                    x1, y = self.w2s(w.x, w.y, pan_x, pan_y, scale)
                    x2, _ = self.w2s(w.x + w.width, w.y, pan_x, pan_y, scale)
                    c.create_rectangle(x1, y - 4, x2, y + 4, fill=fill_color, outline=outline_color, width=line_width)
                    c.create_line(x1, y, x2, y, fill=outline_color, width=1)
                else:
                    x, y1 = self.w2s(w.x, w.y, pan_x, pan_y, scale)
                    _, y2 = self.w2s(w.x, w.y - w.width, pan_x, pan_y, scale)
                    c.create_rectangle(x - 4, y1, x + 4, y2, fill=fill_color, outline=outline_color, width=line_width)
                    c.create_line(x, y1, x, y2, fill=outline_color, width=1)
