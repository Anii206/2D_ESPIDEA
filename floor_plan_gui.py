"""
First Floor Building 2D Interactive Desktop GUI (Tkinter)
Native Python Desktop GUI application for viewing, inspecting, and customizing 2D building floor plans.
No web browser required!
"""

import sys
import json
import math
import tkinter as tk
from tkinter import ttk, messagebox, filedialog, colorchooser

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

class SubRoom:
    def __init__(self, name, x, y, width, height, color="#e0f7fa", category="Sub-Room"):
        self.name = name
        self.x = float(x)
        self.y = float(y)
        self.width = float(width)
        self.height = float(height)
        self.color = color
        self.category = category

    @property
    def area(self):
        return round(self.width * self.height, 2)

    def to_dict(self):
        return {
            "name": self.name,
            "x": self.x,
            "y": self.y,
            "width": self.width,
            "height": self.height,
            "area": self.area,
            "color": self.color,
            "category": self.category
        }

class Room:
    def __init__(self, name, x, y, width, height, color="#ffffff", sub_rooms=None, category="Main Room"):
        self.name = name
        self.x = float(x)
        self.y = float(y)
        self.width = float(width)
        self.height = float(height)
        self.color = color
        self.category = category
        self.sub_rooms = sub_rooms if sub_rooms else []

    @property
    def area(self):
        return round(self.width * self.height, 2)

    def add_sub_room(self, sub_room):
        self.sub_rooms.append(sub_room)

    def to_dict(self):
        return {
            "name": self.name,
            "x": self.x,
            "y": self.y,
            "width": self.width,
            "height": self.height,
            "area": self.area,
            "color": self.color,
            "category": self.category,
            "sub_rooms": [sr.to_dict() for sr in self.sub_rooms]
        }

class Door:
    def __init__(self, x, y, width, orientation="horizontal"):
        self.x = float(x)
        self.y = float(y)
        self.width = float(width)
        self.orientation = orientation

class Window:
    def __init__(self, x, y, width, orientation="horizontal"):
        self.x = float(x)
        self.y = float(y)
        self.width = float(width)
        self.orientation = orientation

class Furniture:
    def __init__(self, name, x, y, width, height, color="#8d6e63"):
        self.name = name
        self.x = float(x)
        self.y = float(y)
        self.width = float(width)
        self.height = float(height)
        self.color = color

class FirstFloorBuildingGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("2D First Floor Building Architect - Desktop GUI")
        self.root.geometry("1280x820")
        self.root.minsize(1024, 700)

        # Coordinate System & View Parameters
        self.b_width = 15.0   # Building Width in meters
        self.b_height = 12.0  # Building Depth in meters
        self.scale = 50.0     # Pixels per meter
        self.pan_x = 100.0
        self.pan_y = 60.0
        self.drag_start = None

        # Visibility Toggles
        self.show_furniture = tk.BooleanVar(value=True)
        self.show_sub_rooms = tk.BooleanVar(value=True)
        self.show_grid = tk.BooleanVar(value=True)
        self.show_labels = tk.BooleanVar(value=True)
        self.show_dimensions = tk.BooleanVar(value=True)

        self.selected_room = None

        # Build Building Model Data
        self.init_building_data()

        # Build GUI Components
        self.setup_styles()
        self.build_widgets()

        # Initial Draw
        self.draw_floor_plan()

    def init_building_data(self):
        self.rooms = []
        self.doors = []
        self.windows = []
        self.furniture = []

        # 1. Master Bedroom Suite
        master_bath = SubRoom("Master Ensuite Bath", 0.0, 5.0, 3.0, 2.5, color="#e0f7fa", category="Ensuite Bath")
        master_closet = SubRoom("Walk-in Closet", 3.0, 5.0, 3.0, 2.5, color="#f3e5f5", category="Closet")
        master_suite = Room(
            "Master Bedroom Suite", 0.0, 5.0, 6.0, 7.0, color="#fff8e1",
            sub_rooms=[master_bath, master_closet], category="Bedroom"
        )
        self.rooms.append(master_suite)

        # 2. Bedroom 2 Suite
        bed2_bath = SubRoom("Attached Bath 2", 12.0, 5.0, 3.0, 2.5, color="#e0f7fa", category="Ensuite Bath")
        bed2_suite = Room(
            "Bedroom 2 (Guest Suite)", 9.5, 5.0, 5.5, 7.0, color="#fff3e0",
            sub_rooms=[bed2_bath], category="Bedroom"
        )
        self.rooms.append(bed2_suite)

        # 3. Living Room & Entrance
        foyer = SubRoom("Entrance Foyer", 0.0, 0.0, 2.5, 2.0, color="#efebe9", category="Foyer")
        balcony = SubRoom("Front Covered Balcony", 0.0, -1.5, 6.0, 1.5, color="#e8f5e9", category="Balcony")
        living_room = Room(
            "Living Room & Reception", 0.0, 0.0, 6.0, 5.0, color="#fafafa",
            sub_rooms=[foyer, balcony], category="Living"
        )
        self.rooms.append(living_room)

        # 4. Kitchen & Dining Zone
        pantry = SubRoom("Pantry & Utility Room", 9.5, 2.5, 2.0, 2.5, color="#fff9c4", category="Utility")
        kitchen_dining = Room(
            "Kitchen & Dining Room", 6.0, 0.0, 5.5, 5.0, color="#fbe9e7",
            sub_rooms=[pantry], category="Dining/Kitchen"
        )
        self.rooms.append(kitchen_dining)

        # 5. Study & Home Office
        archive = SubRoom("Archive / Storage Room", 11.5, 3.2, 1.7, 1.8, color="#eceff1", category="Storage")
        study_room = Room(
            "Study & Home Office", 11.5, 0.0, 3.5, 5.0, color="#f1f8e9",
            sub_rooms=[archive], category="Office"
        )
        self.rooms.append(study_room)

        # 6. Central Corridor & Staircase
        powder = SubRoom("Guest Powder Room", 8.2, 6.5, 1.3, 1.5, color="#e0f7fa", category="Powder Room")
        central_hall = Room(
            "Central Hall & Staircase", 6.0, 5.0, 3.5, 7.0, color="#ede7f6",
            sub_rooms=[powder], category="Hallway"
        )
        self.rooms.append(central_hall)

        # Doors
        self.doors = [
            Door(2.5, 0.0, 0.9, "horizontal"), # Entrance Door
            Door(3.0, 5.0, 0.9, "horizontal"), # Living to Hall
            Door(6.0, 2.5, 0.9, "vertical"),   # Living to Dining
            Door(6.0, 6.0, 0.9, "vertical"),   # Hall to Master Bed
            Door(1.5, 5.0, 0.8, "horizontal"), # Master Bed to Bath
            Door(4.5, 5.0, 0.8, "horizontal"), # Master Bed to Closet
            Door(9.5, 6.0, 0.9, "vertical"),   # Hall to Bed 2
            Door(13.5, 5.0, 0.8, "horizontal"),# Bed 2 to Bath 2
            Door(11.5, 2.5, 0.9, "vertical"),  # Dining to Study
            Door(9.5, 3.75, 0.8, "vertical"),  # Kitchen to Pantry
            Door(11.5, 4.1, 0.8, "vertical"),  # Study to Storage
            Door(8.2, 7.25, 0.7, "vertical"),  # Hall to Powder Room
        ]

        # Windows
        self.windows = [
            Window(1.0, 12.0, 1.5, "horizontal"),
            Window(4.0, 12.0, 1.5, "horizontal"),
            Window(10.5, 12.0, 1.5, "horizontal"),
            Window(13.5, 12.0, 1.2, "horizontal"),
            Window(0.0, 2.5, 1.5, "vertical"),
            Window(0.0, 9.0, 1.2, "vertical"),
            Window(15.0, 2.5, 1.5, "vertical"),
            Window(15.0, 9.0, 1.2, "vertical"),
            Window(7.5, 0.0, 1.5, "horizontal"),
            Window(13.0, 0.0, 1.2, "horizontal"),
        ]

        # Furniture
        self.furniture = [
            Furniture("King Bed", 1.5, 9.0, 2.0, 2.0, "#3f51b5"),
            Furniture("Nightstand L", 0.8, 9.0, 0.5, 0.5, "#5d4037"),
            Furniture("Nightstand R", 3.7, 9.0, 0.5, 0.5, "#5d4037"),
            Furniture("TV Console", 1.5, 7.7, 2.0, 0.4, "#37474f"),
            Furniture("Queen Bed", 10.5, 9.0, 1.8, 1.9, "#00796b"),
            Furniture("Study Desk", 10.0, 5.3, 1.4, 0.7, "#6d4c41"),
            Furniture("L-Sofa", 1.0, 2.2, 2.8, 2.0, "#7b1fa2"),
            Furniture("Coffee Table", 2.2, 2.5, 1.2, 0.7, "#a1887f"),
            Furniture("Entertainment Unit", 5.4, 1.0, 0.5, 2.5, "#263238"),
            Furniture("Dining Table (6 Seater)", 6.8, 1.0, 2.2, 1.2, "#5d4037"),
            Furniture("Kitchen Counter", 6.2, 3.8, 3.0, 0.7, "#78909c"),
            Furniture("Fridge", 9.0, 4.0, 0.8, 0.8, "#546e7a"),
            Furniture("Executive Desk", 12.5, 1.5, 1.8, 0.9, "#4e342e"),
            Furniture("Bathtub", 0.2, 5.2, 1.4, 0.8, "#00acc1"),
            Furniture("Staircase Steps", 6.2, 8.5, 1.5, 3.0, "#78909c"),
        ]

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TFrame", background="#1e293b")
        style.configure("TLabel", background="#1e293b", foreground="#f8fafc", font=("Segoe UI", 10))
        style.configure("Header.TLabel", font=("Segoe UI", 13, "bold"), foreground="#38bdf8")
        style.configure("TButton", font=("Segoe UI", 9, "bold"), background="#0284c7", foreground="#ffffff")
        style.map("TButton", background=[("active", "#0369a1")])
        style.configure("TCheckbutton", background="#1e293b", foreground="#e2e8f0", font=("Segoe UI", 9))

    def build_widgets(self):
        # Main Layout: Sidebar (Left) + Canvas Area (Right)
        self.main_container = ttk.Frame(self.root)
        self.main_container.pack(fill=tk.BOTH, expand=True)

        # --- Sidebar ---
        self.sidebar = ttk.Frame(self.main_container, width=340, padding=16)
        self.sidebar.pack(side=tk.LEFT, fill=tk.Y)
        self.sidebar.pack_propagate(False)

        # App Header
        title_lbl = ttk.Label(self.sidebar, text="FIRST FLOOR BUILDER", style="Header.TLabel")
        title_lbl.pack(anchor="w", pady=(0, 2))

        subtitle_lbl = ttk.Label(self.sidebar, text="2D Architectural Layout & Room Inspector", font=("Segoe UI", 8), foreground="#94a3b8")
        subtitle_lbl.pack(anchor="w", pady=(0, 16))

        # Metrics Card
        metrics_frame = tk.Frame(self.sidebar, bg="#0f172a", bd=1, relief=tk.SOLID, padx=12, pady=10)
        metrics_frame.pack(fill=tk.X, pady=(0, 16))

        m_title = tk.Label(metrics_frame, text="Building Metrics", bg="#0f172a", fg="#f8fafc", font=("Segoe UI", 10, "bold"))
        m_title.pack(anchor="w")

        total_area = sum(r.area for r in self.rooms)
        m_detail = tk.Label(metrics_frame, text=f"Total Footprint: {self.b_width}m x {self.b_height}m\nGross Floor Area: {total_area} m² ({round(total_area * 10.7639, 1)} sq ft)\nRooms: {len(self.rooms)} Main | {sum(len(r.sub_rooms) for r in self.rooms)} Sub-Rooms", bg="#0f172a", fg="#94a3b8", font=("Segoe UI", 8), justify=tk.LEFT)
        m_detail.pack(anchor="w", pady=(4, 0))

        # Layer Visibility Controls
        controls_lbl = ttk.Label(self.sidebar, text="Display Layers", font=("Segoe UI", 10, "bold"), foreground="#cbd5e1")
        controls_lbl.pack(anchor="w", pady=(0, 6))

        cb_sub = ttk.Checkbutton(self.sidebar, text="Show Nested Sub-Rooms", variable=self.show_sub_rooms, command=self.draw_floor_plan)
        cb_sub.pack(anchor="w", pady=2)

        cb_furn = ttk.Checkbutton(self.sidebar, text="Show Furniture Layout", variable=self.show_furniture, command=self.draw_floor_plan)
        cb_furn.pack(anchor="w", pady=2)

        cb_grid = ttk.Checkbutton(self.sidebar, text="Show Grid Lines", variable=self.show_grid, command=self.draw_floor_plan)
        cb_grid.pack(anchor="w", pady=2)

        cb_lbl = ttk.Checkbutton(self.sidebar, text="Show Room Labels", variable=self.show_labels, command=self.draw_floor_plan)
        cb_lbl.pack(anchor="w", pady=2)

        cb_dim = ttk.Checkbutton(self.sidebar, text="Show Room Dimensions", variable=self.show_dimensions, command=self.draw_floor_plan)
        cb_dim.pack(anchor="w", pady=(2, 16))

        # Action Buttons
        btn_frame = ttk.Frame(self.sidebar)
        btn_frame.pack(fill=tk.X, pady=(0, 16))

        add_room_btn = ttk.Button(btn_frame, text="+ Add New Room", command=self.add_room_dialog)
        add_room_btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 4))

        export_svg_btn = ttk.Button(btn_frame, text="Export SVG", command=self.export_svg)
        export_svg_btn.pack(side=tk.RIGHT, fill=tk.X, expand=True, padx=(4, 0))

        # Room Inspector Treeview
        tree_lbl = ttk.Label(self.sidebar, text="Rooms & Sub-Rooms Tree", font=("Segoe UI", 10, "bold"), foreground="#cbd5e1")
        tree_lbl.pack(anchor="w", pady=(0, 6))

        self.tree = ttk.Treeview(self.sidebar, columns=("Area", "Dims"), show="tree headings", height=10)
        self.tree.heading("#0", text="Room / Zone", anchor="w")
        self.tree.heading("Area", text="Area (m²)", anchor="center")
        self.tree.column("#0", width=170)
        self.tree.column("Area", width=80, anchor="center")
        self.tree.pack(fill=tk.BOTH, expand=True, pady=(0, 8))

        self.populate_tree()
        self.tree.bind("<<TreeviewSelect>>", self.on_tree_select)

        # --- Canvas Area (Right) ---
        self.canvas_frame = ttk.Frame(self.main_container)
        self.canvas_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        # Canvas Toolbar
        self.toolbar = tk.Frame(self.canvas_frame, bg="#0f172a", height=42, padx=12)
        self.toolbar.pack(fill=tk.X, side=tk.TOP)

        tb_title = tk.Label(self.toolbar, text="2D ARCHITECTURAL CANVAS", bg="#0f172a", fg="#e2e8f0", font=("Segoe UI", 9, "bold"))
        tb_title.pack(side=tk.LEFT, pady=10)

        zoom_in_btn = tk.Button(self.toolbar, text=" ➕ Zoom In ", bg="#0284c7", fg="white", bd=0, font=("Segoe UI", 8, "bold"), command=self.zoom_in)
        zoom_in_btn.pack(side=tk.RIGHT, padx=4, pady=8)

        zoom_out_btn = tk.Button(self.toolbar, text=" ➖ Zoom Out ", bg="#0284c7", fg="white", bd=0, font=("Segoe UI", 8, "bold"), command=self.zoom_out)
        zoom_out_btn.pack(side=tk.RIGHT, padx=4, pady=8)

        reset_btn = tk.Button(self.toolbar, text=" 🔄 Reset View ", bg="#475569", fg="white", bd=0, font=("Segoe UI", 8, "bold"), command=self.reset_view)
        reset_btn.pack(side=tk.RIGHT, padx=4, pady=8)

        # Tkinter Canvas
        self.canvas = tk.Canvas(self.canvas_frame, bg="#ffffff", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)

        # Mouse Bindings for Pan & Room Selection
        self.canvas.bind("<ButtonPress-1>", self.on_canvas_press)
        self.canvas.bind("<B1-Motion>", self.on_canvas_drag)
        self.canvas.bind("<MouseWheel>", self.on_mouse_wheel)

    def populate_tree(self):
        self.tree.delete(*self.tree.get_children())
        for idx, r in enumerate(self.rooms):
            parent_id = self.tree.insert("", "end", iid=f"r_{idx}", text=r.name, values=(f"{r.area} m²",))
            for s_idx, sr in enumerate(r.sub_rooms):
                self.tree.insert(parent_id, "end", iid=f"sr_{idx}_{s_idx}", text=f"↳ {sr.name}", values=(f"{sr.area} m²",))

    def on_tree_select(self, event):
        selected_items = self.tree.selection()
        if not selected_items:
            return
        item_id = selected_items[0]
        if item_id.startswith("r_"):
            idx = int(item_id.split("_")[1])
            self.selected_room = self.rooms[idx]
            self.draw_floor_plan()

    def world_to_screen(self, x, y):
        sx = self.pan_x + x * self.scale
        sy = self.pan_y + (self.b_height - y) * self.scale
        return sx, sy

    def screen_to_world(self, sx, sy):
        wx = (sx - self.pan_x) / self.scale
        wy = self.b_height - ((sy - self.pan_y) / self.scale)
        return wx, wy

    def draw_floor_plan(self):
        self.canvas.delete("all")

        # 1. Grid
        if self.show_grid.get():
            grid_step = 1.0 # 1 meter grid lines
            for gx in range(int(self.b_width) + 1):
                x1, y1 = self.world_to_screen(gx, 0)
                x2, y2 = self.world_to_screen(gx, self.b_height)
                self.canvas.create_line(x1, y1, x2, y2, fill="#f1f5f9", width=1)

            for gy in range(int(self.b_height) + 1):
                x1, y1 = self.world_to_screen(0, gy)
                x2, y2 = self.world_to_screen(self.b_width, gy)
                self.canvas.create_line(x1, y1, x2, y2, fill="#f1f5f9", width=1)

        # 2. Main Rooms
        for r in self.rooms:
            x1, y1 = self.world_to_screen(r.x, r.y + r.height)
            x2, y2 = self.world_to_screen(r.x + r.width, r.y)

            bg_color = "#e0f2fe" if r == self.selected_room else r.color
            border_color = "#0284c7" if r == self.selected_room else "#1e3a8a"
            border_w = 4 if r == self.selected_room else 3

            self.canvas.create_rectangle(x1, y1, x2, y2, fill=bg_color, outline=border_color, width=border_w)

            # Draw Sub-Rooms inside main rooms
            if self.show_sub_rooms.get():
                for sr in r.sub_rooms:
                    sx1, sy1 = self.world_to_screen(sr.x, sr.y + sr.height)
                    sx2, sy2 = self.world_to_screen(sr.x + sr.width, sr.y)
                    self.canvas.create_rectangle(sx1, sy1, sx2, sy2, fill=sr.color, outline="#2563eb", width=2, dash=(4, 3))

                    # Sub-room label
                    if self.show_labels.get():
                        smx = (sx1 + sx2) / 2
                        smy = (sy1 + sy2) / 2
                        self.canvas.create_text(smx, smy - 6, text=sr.name, fill="#0369a1", font=("Segoe UI", 9, "bold"))
                        if self.show_dimensions.get():
                            self.canvas.create_text(smx, smy + 8, text=f"({sr.width}m x {sr.height}m)", fill="#64748b", font=("Segoe UI", 8))

            # Room Title Label
            if self.show_labels.get():
                rx_center = (x1 + x2) / 2
                ry_center = y1 + (y2 - y1) * (0.3 if r.sub_rooms and self.show_sub_rooms.get() else 0.5)
                self.canvas.create_text(rx_center, ry_center - 6, text=r.name, fill="#0f172a", font=("Segoe UI", 11, "bold"))

                if self.show_dimensions.get():
                    self.canvas.create_text(rx_center, ry_center + 10, text=f"{r.width}m x {r.height}m ({r.area} m²)", fill="#475569", font=("Segoe UI", 9))

        # 3. Furniture
        if self.show_furniture.get():
            for f in self.furniture:
                fx1, fy1 = self.world_to_screen(f.x, f.y + f.height)
                fx2, fy2 = self.world_to_screen(f.x + f.width, f.y)
                self.canvas.create_rectangle(fx1, fy1, fx2, fy2, fill=f.color, outline="#334155", width=1)
                fmx = (fx1 + fx2) / 2
                fmy = (fy1 + fy2) / 2
                self.canvas.create_text(fmx, fmy, text=f.name, fill="#ffffff", font=("Segoe UI", 7, "bold"))

        # 4. Windows
        for w in self.windows:
            wx1, wy1 = self.world_to_screen(w.x, w.y)
            if w.orientation == "horizontal":
                wx2, wy2 = self.world_to_screen(w.x + w.width, w.y)
                self.canvas.create_rectangle(wx1, wy1 - 4, wx2, wy1 + 4, fill="#e0f7fa", outline="#0288d1", width=2)
            else:
                wx2, wy2 = self.world_to_screen(w.x, w.y - w.width)
                self.canvas.create_rectangle(wx1 - 4, wy1, wx1 + 4, wy2, fill="#e0f7fa", outline="#0288d1", width=2)

        # 5. Doors & Swing Arcs
        for d in self.doors:
            dx1, dy1 = self.world_to_screen(d.x, d.y)
            if d.orientation == "horizontal":
                dx2, dy2 = self.world_to_screen(d.x + d.width, d.y)
                self.canvas.create_line(dx1, dy1, dx2, dy2, fill="#ffffff", width=6) # wall opening
                self.canvas.create_line(dx1, dy1, dx2, dy2, fill="#ef4444", width=3) # door leaf
                # Swing arc
                self.canvas.create_arc(dx1 - d.width*self.scale, dy1 - d.width*self.scale, dx1 + d.width*self.scale, dy1 + d.width*self.scale, start=0, extent=90, style=tk.ARC, outline="#f87171", width=1.5, dash=(3, 3))
            else:
                dx2, dy2 = self.world_to_screen(d.x, d.y - d.width)
                self.canvas.create_line(dx1, dy1, dx1, dy2, fill="#ffffff", width=6)
                self.canvas.create_line(dx1, dy1, dx1, dy2, fill="#ef4444", width=3)
                self.canvas.create_arc(dx1 - d.width*self.scale, dy1 - d.width*self.scale, dx1 + d.width*self.scale, dy1 + d.width*self.scale, start=270, extent=90, style=tk.ARC, outline="#f87171", width=1.5, dash=(3, 3))

        # 6. Building Exterior Boundary & Scale Bar
        bx1, by1 = self.world_to_screen(0, self.b_height)
        bx2, by2 = self.world_to_screen(self.b_width, 0)
        self.canvas.create_rectangle(bx1, by1, bx2, by2, outline="#0d47a1", width=5)

        # Dimension Legend Bar at Bottom
        dim_y = by2 + 35
        self.canvas.create_line(bx1, dim_y, bx2, dim_y, fill="#334155", width=2)
        self.canvas.create_line(bx1, dim_y - 6, bx1, dim_y + 6, fill="#334155", width=2)
        self.canvas.create_line(bx2, dim_y - 6, bx2, dim_y + 6, fill="#334155", width=2)
        self.canvas.create_text((bx1 + bx2)/2, dim_y + 16, text=f"Total Building Width: {self.b_width} Meters (49.2 ft)", fill="#1e293b", font=("Segoe UI", 10, "bold"))

    def on_canvas_press(self, event):
        self.drag_start = (event.x, event.y)

        # Check if clicked inside any room
        wx, wy = self.screen_to_world(event.x, event.y)
        clicked_room = None
        for r in self.rooms:
            if r.x <= wx <= r.x + r.width and r.y <= wy <= r.y + r.height:
                clicked_room = r
                break

        if clicked_room != self.selected_room:
            self.selected_room = clicked_room
            self.draw_floor_plan()

    def on_canvas_drag(self, event):
        if self.drag_start:
            dx = event.x - self.drag_start[0]
            dy = event.y - self.drag_start[1]
            self.pan_x += dx
            self.pan_y += dy
            self.drag_start = (event.x, event.y)
            self.draw_floor_plan()

    def on_mouse_wheel(self, event):
        if event.delta > 0:
            self.zoom_in()
        else:
            self.zoom_out()

    def zoom_in(self):
        self.scale *= 1.15
        self.draw_floor_plan()

    def zoom_out(self):
        self.scale /= 1.15
        self.draw_floor_plan()

    def reset_view(self):
        self.scale = 50.0
        self.pan_x = 100.0
        self.pan_y = 60.0
        self.selected_room = None
        self.draw_floor_plan()

    def add_room_dialog(self):
        dialog = tk.Toplevel(self.root)
        dialog.title("Add Custom Room")
        dialog.geometry("380x420")
        dialog.configure(bg="#1e293b")
        dialog.grab_set()

        lbl_style = {"bg": "#1e293b", "fg": "#f8fafc", "font": ("Segoe UI", 9, "bold")}

        tk.Label(dialog, text="Room Name:", **lbl_style).pack(anchor="w", padx=20, pady=(16, 2))
        name_ent = ttk.Entry(dialog)
        name_ent.insert(0, "New Bedroom")
        name_ent.pack(fill=tk.X, padx=20)

        tk.Label(dialog, text="X Position (m):", **lbl_style).pack(anchor="w", padx=20, pady=(10, 2))
        x_ent = ttk.Entry(dialog)
        x_ent.insert(0, "0.0")
        x_ent.pack(fill=tk.X, padx=20)

        tk.Label(dialog, text="Y Position (m):", **lbl_style).pack(anchor="w", padx=20, pady=(10, 2))
        y_ent = ttk.Entry(dialog)
        y_ent.insert(0, "0.0")
        y_ent.pack(fill=tk.X, padx=20)

        tk.Label(dialog, text="Width (m):", **lbl_style).pack(anchor="w", padx=20, pady=(10, 2))
        w_ent = ttk.Entry(dialog)
        w_ent.insert(0, "4.0")
        w_ent.pack(fill=tk.X, padx=20)

        tk.Label(dialog, text="Height (m):", **lbl_style).pack(anchor="w", padx=20, pady=(10, 2))
        h_ent = ttk.Entry(dialog)
        h_ent.insert(0, "3.5")
        h_ent.pack(fill=tk.X, padx=20)

        def save_room():
            try:
                name = name_ent.get().strip()
                rx = float(x_ent.get())
                ry = float(y_ent.get())
                rw = float(w_ent.get())
                rh = float(h_ent.get())

                new_r = Room(name, rx, ry, rw, rh, color="#e0f2fe")
                self.rooms.append(new_r)
                self.populate_tree()
                self.draw_floor_plan()
                dialog.destroy()
                messagebox.showinfo("Success", f"Added '{name}' to floor plan!")
            except ValueError:
                messagebox.showerror("Error", "Please enter valid numeric dimensions.")

        save_btn = ttk.Button(dialog, text="Create Room", command=save_room)
        save_btn.pack(pady=20, padx=20, fill=tk.X)

    def export_svg(self):
        filepath = filedialog.asksaveasfilename(defaultextension=".svg", filetypes=[("SVG Files", "*.svg")])
        if not filepath:
            return

        scale = 60
        margin = 100
        svg_w = int(self.b_width * scale + 2 * margin)
        svg_h = int((self.b_height + 2.0) * scale + 2 * margin)

        def to_px(x, y):
            px = margin + x * scale
            py = margin + (self.b_height - y) * scale
            return px, py

        svg = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {svg_w} {svg_h}" width="{svg_w}" height="{svg_h}" style="background-color:#ffffff;">']
        svg.append('<style>.r-lbl{font-size:16px;font-weight:bold;fill:#1e3a8a;text-anchor:middle;}.sr-lbl{font-size:12px;font-weight:bold;fill:#0369a1;text-anchor:middle;}</style>')

        for r in self.rooms:
            rx, ry = to_px(r.x, r.y + r.height)
            rw = r.width * scale
            rh = r.height * scale
            svg.append(f'<rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" fill="{r.color}" stroke="#1e3a8a" stroke-width="4" />')
            for sr in r.sub_rooms:
                srx, sry = to_px(sr.x, sr.y + sr.height)
                srw = sr.width * scale
                srh = sr.height * scale
                svg.append(f'<rect x="{srx}" y="{sry}" width="{srw}" height="{srh}" fill="{sr.color}" stroke="#2563eb" stroke-width="2" stroke-dasharray="4 4" />')
                svg.append(f'<text x="{srx+srw/2}" y="{sry+srh/2}" class="sr-lbl">{sr.name}</text>')

            svg.append(f'<text x="{rx+rw/2}" y="{ry+rh/2}" class="r-lbl">{r.name}</text>')

        svg.append('</svg>')

        with open(filepath, "w", encoding="utf-8") as f:
            f.write("\n".join(svg))
        messagebox.showinfo("Export Successful", f"Saved SVG floor plan to:\n{filepath}")


def launch_app():
    root = tk.Tk()
    app = FirstFloorBuildingGUI(root)
    root.mainloop()

if __name__ == "__main__":
    launch_app()
