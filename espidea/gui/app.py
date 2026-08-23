"""
FloorPlanApp Main Application Controller - Walls, Doors & Windows
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox

from ..data.first_floor import build_floor_data
from ..renderers.canvas_renderer import CanvasRenderer
from ..renderers.svg_exporter import export_svg
from .sidebar import SidebarComponent
from .toolbar import ToolbarComponent
from ..models.elements import Wall, Door, WindowSegment

class FloorPlanApp:
    B_WIDTH  = 30.0
    B_HEIGHT = 20.0

    def __init__(self, root):
        self.root = root
        self.root.title("2D ESPIDEA — Architectural Studio (Walls, Doors & Windows)")
        self.root.geometry("1440x860")
        self.root.minsize(1100, 720)
        self.root.configure(bg="#0f172a")

        # View State
        self.scale    = 38.0
        self.pan_x    = 360.0
        self.pan_y    = 30.0
        self._drag    = None
        self.sel_elem = None

        # Display Toggles
        self.vars = {
            "show_walls":   tk.BooleanVar(value=True),
            "show_doors":   tk.BooleanVar(value=True),
            "show_windows": tk.BooleanVar(value=True),
        }

        # Load Layout Data
        self.walls, self.doors, self.windows, self.furniture = build_floor_data()

        self._setup_styles()
        self._build_ui()

        # Canvas Renderer Instance
        self.renderer = CanvasRenderer(self.canvas, self.B_WIDTH, self.B_HEIGHT)

        self.sidebar_comp.update_metrics(self.B_WIDTH, self.B_HEIGHT, self.walls, self.doors, self.windows)
        self.sidebar_comp.populate_tree(self.walls, self.doors, self.windows)
        self.draw()

    def _setup_styles(self):
        s = ttk.Style()
        s.theme_use("clam")
        s.configure("Dark.TFrame",           background="#1e293b")
        s.configure("Dark.TLabel",           background="#1e293b", foreground="#f8fafc", font=("Segoe UI", 9))
        s.configure("H1.TLabel",             background="#1e293b", foreground="#38bdf8", font=("Segoe UI", 13, "bold"))
        s.configure("H2.TLabel",             background="#1e293b", foreground="#cbd5e1", font=("Segoe UI", 10, "bold"))
        s.configure("Muted.TLabel",          background="#1e293b", foreground="#94a3b8", font=("Segoe UI", 8))
        s.configure("Dark.TCheckbutton",     background="#1e293b", foreground="#e2e8f0", font=("Segoe UI", 9))
        s.map("Dark.TCheckbutton",           background=[("active", "#334155")])
        s.configure("Blue.TButton",          background="#0284c7", foreground="#ffffff", font=("Segoe UI", 9, "bold"))
        s.map("Blue.TButton",                background=[("active", "#0369a1")])
        s.configure("Slate.TButton",         background="#475569", foreground="#ffffff", font=("Segoe UI", 9, "bold"))
        s.map("Slate.TButton",               background=[("active", "#334155")])
        s.configure("Dark.Treeview",         background="#0f172a", foreground="#e2e8f0", fieldbackground="#0f172a", rowheight=22, font=("Segoe UI", 9))
        s.configure("Dark.Treeview.Heading", background="#1e3a8a", foreground="#f8fafc", font=("Segoe UI", 9, "bold"))
        s.map("Dark.Treeview",               background=[("selected", "#0369a1")])

    def _build_ui(self):
        paned = tk.PanedWindow(self.root, orient=tk.HORIZONTAL, bg="#0f172a", sashwidth=4, sashrelief=tk.FLAT)
        paned.pack(fill=tk.BOTH, expand=True)

        # Left Sidebar
        sidebar_frame = ttk.Frame(paned, width=320, style="Dark.TFrame", padding=14)
        paned.add(sidebar_frame, minsize=260)

        # Right Canvas Panel
        right_frame = ttk.Frame(paned, style="Dark.TFrame")
        paned.add(right_frame, minsize=600)

        # Build Toolbar
        handlers_tb = {
            "zoom_in":  self._zoom_in,
            "zoom_out": self._zoom_out,
            "fit_view": self._fit_view,
        }
        self.toolbar_comp = ToolbarComponent(right_frame, handlers_tb)

        # Canvas
        self.canvas = tk.Canvas(right_frame, bg="#f8fafc", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)

        self.canvas.bind("<ButtonPress-1>",   self._on_press)
        self.canvas.bind("<B1-Motion>",       self._on_drag)
        self.canvas.bind("<ButtonRelease-1>", self._on_release)
        self.canvas.bind("<MouseWheel>",      self._on_wheel)

        # Build Sidebar
        handlers_sb = {
            "draw":           self.draw,
            "export_svg":     self._export_svg,
            "reset_view":     self._reset_view,
            "on_tree_select": self._on_tree_sel,
        }
        self.sidebar_comp = SidebarComponent(sidebar_frame, handlers_sb, self.vars)

    def draw(self):
        app_state = {
            "scale":        self.scale,
            "pan_x":        self.pan_x,
            "pan_y":        self.pan_y,
            "sel_elem":     self.sel_elem,
            "walls":        self.walls,
            "doors":        self.doors,
            "windows":      self.windows,
            "show_walls":   self.vars["show_walls"].get(),
            "show_doors":   self.vars["show_doors"].get(),
            "show_windows": self.vars["show_windows"].get(),
        }
        self.renderer.render(app_state)

    def s2w(self, sx, sy):
        wx = (sx - self.pan_x) / self.scale
        wy = self.B_HEIGHT - (sy - self.pan_y) / self.scale
        return wx, wy

    def _on_press(self, e):
        self._drag = (e.x, e.y)
        wx, wy = self.s2w(e.x, e.y)
        hit = None
        tol = 0.6  # hit detection tolerance in meters

        for d in self.doors:
            if d.orientation == "h":
                if (d.x - tol <= wx <= d.x + d.width + tol) and (d.y - tol <= wy <= d.y + tol):
                    hit = d
                    break
            else:
                if (d.x - tol <= wx <= d.x + tol) and (d.y - d.width - tol <= wy <= d.y + tol):
                    hit = d
                    break

        if not hit:
            for w in self.windows:
                if w.orientation == "h":
                    if (w.x - tol <= wx <= w.x + w.width + tol) and (w.y - tol <= wy <= w.y + tol):
                        hit = w
                        break
                else:
                    if (w.x - tol <= wx <= w.x + tol) and (w.y - w.width - tol <= wy <= w.y + tol):
                        hit = w
                        break

        if not hit:
            for wl in self.walls:
                min_x, max_x = min(wl.x1, wl.x2) - tol, max(wl.x1, wl.x2) + tol
                min_y, max_y = min(wl.y1, wl.y2) - tol, max(wl.y1, wl.y2) + tol
                if min_x <= wx <= max_x and min_y <= wy <= max_y:
                    hit = wl
                    break

        if hit is not self.sel_elem:
            self.sel_elem = hit
            self.draw()
            if isinstance(hit, Door):
                orient_str = "Horizontal" if hit.orientation == "h" else "Vertical"
                self.toolbar_comp.set_status(
                    f"Selected: Door @ ({hit.x:.1f}m, {hit.y:.1f}m)  |  Width: {hit.width}m  |  Orientation: {orient_str}"
                )
            elif isinstance(hit, WindowSegment):
                orient_str = "Horizontal" if hit.orientation == "h" else "Vertical"
                self.toolbar_comp.set_status(
                    f"Selected: Window @ ({hit.x:.1f}m, {hit.y:.1f}m)  |  Width: {hit.width}m  |  Orientation: {orient_str}"
                )
            elif isinstance(hit, Wall):
                w_type = "Exterior Wall" if hit.wall_type == "exterior" else "Interior Wall"
                self.toolbar_comp.set_status(
                    f"Selected: {w_type} from ({hit.x1:.1f}m, {hit.y1:.1f}m) to ({hit.x2:.1f}m, {hit.y2:.1f}m)"
                )
            else:
                self.toolbar_comp.set_status("Click an element to inspect its properties.")

    def _on_drag(self, e):
        if self._drag:
            dx = e.x - self._drag[0]
            dy = e.y - self._drag[1]
            self.pan_x += dx
            self.pan_y += dy
            self._drag = (e.x, e.y)
            self.draw()

    def _on_release(self, e):
        self._drag = None

    def _on_wheel(self, e):
        factor = 1.12 if e.delta > 0 else (1 / 1.12)
        wx, wy = self.s2w(e.x, e.y)
        self.scale *= factor
        self.scale  = max(8, min(200, self.scale))
        self.pan_x  = e.x - wx * self.scale
        self.pan_y  = e.y - (self.B_HEIGHT - wy) * self.scale
        self.draw()

    def _zoom_in(self):
        self.scale = min(200, self.scale * 1.2)
        self.draw()

    def _zoom_out(self):
        self.scale = max(8, self.scale / 1.2)
        self.draw()

    def _fit_view(self):
        cw = self.canvas.winfo_width()  or 900
        ch = self.canvas.winfo_height() or 720
        sx = (cw - 80) / self.B_WIDTH
        sy = (ch - 80) / self.B_HEIGHT
        self.scale = min(sx, sy)
        self.pan_x = 40
        self.pan_y = 40
        self.draw()

    def _reset_view(self):
        self.scale    = 38.0
        self.pan_x    = 360.0
        self.pan_y    = 30.0
        self.sel_elem = None
        self.draw()

    def _on_tree_sel(self, _event):
        tree = self.sidebar_comp.tree
        sel = tree.selection()
        if not sel:
            return
        iid = sel[0]
        if iid.startswith("wall_"):
            idx = int(iid.split("_")[1])
            if 0 <= idx < len(self.walls):
                self.sel_elem = self.walls[idx]
                w = self.sel_elem
                w_type = "Exterior Wall" if w.wall_type == "exterior" else "Interior Wall"
                self.toolbar_comp.set_status(f"{w_type} #{idx+1} from ({w.x1:.1f}m,{w.y1:.1f}m) to ({w.x2:.1f}m,{w.y2:.1f}m)")
                self.draw()
        elif iid.startswith("door_"):
            idx = int(iid.split("_")[1])
            if 0 <= idx < len(self.doors):
                self.sel_elem = self.doors[idx]
                d = self.sel_elem
                orient_str = "Horizontal" if d.orientation == "h" else "Vertical"
                self.toolbar_comp.set_status(f"Door #{idx+1} @ ({d.x:.1f}m, {d.y:.1f}m)  |  Width: {d.width}m  |  Orientation: {orient_str}")
                self.draw()
        elif iid.startswith("win_"):
            idx = int(iid.split("_")[1])
            if 0 <= idx < len(self.windows):
                self.sel_elem = self.windows[idx]
                w = self.sel_elem
                orient_str = "Horizontal" if w.orientation == "h" else "Vertical"
                self.toolbar_comp.set_status(f"Window #{idx+1} @ ({w.x:.1f}m, {w.y:.1f}m)  |  Width: {w.width}m  |  Orientation: {orient_str}")
                self.draw()

    def _export_svg(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".svg",
            filetypes=[("SVG Vector", "*.svg"), ("All Files", "*.*")],
            title="Export Floor Plan as SVG"
        )
        if not path:
            return
        export_svg(path, walls=self.walls, doors=self.doors, windows=self.windows, b_width=self.B_WIDTH, b_height=self.B_HEIGHT)
        messagebox.showinfo("Exported", f"SVG saved to:\n{path}")
