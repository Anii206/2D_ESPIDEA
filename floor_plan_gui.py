"""
2D ESPIDEA - Extended First Floor Building Architect
Native Python Tkinter Desktop GUI Application
No web browser required!

Architectural Layout (Corrected & Extended):
  Building Footprint: 30.0m wide x 20.0m deep
  Total Gross Area: ~480 m²
  Wings:
    - Left Wing  (0 - 10m):  Master Suite, Bedroom 2, Gym
    - Centre     (10 - 20m): Grand Foyer, Living Room, Central Hall, Staircase, Powder Room
    - Right Wing (20 - 30m): Bedroom 3, Bedroom 4, Kids Room
    - Front Zone (y=0-5m):   Porch/Veranda, Garage, Utility
    - Rear Zone  (y=15-20m): Rear Terrace, Garden Storage

Coordinate System:
  X → East (right)
  Y → North (up on screen, inverted in canvas)
  Origin (0,0) = Bottom-Left corner of building
"""

import sys
import math
import ctypes
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

# Enable High DPI Awareness on Windows 11 / 10 to fix text & line blurriness
if sys.platform == "win32":
    try:
        # Per Monitor DPI Aware v2 (Windows 11 / Windows 10 Creators Update+)
        ctypes.windll.user32.SetProcessDpiAwarenessContext(-4)
    except Exception:
        try:
            # Per Monitor DPI Aware (Windows 8.1 / 10)
            ctypes.windll.shcore.SetProcessDpiAwareness(2)
        except Exception:
            try:
                # System DPI Aware (Windows 7 / 8)
                ctypes.windll.user32.SetProcessDPIAware()
            except Exception:
                pass

# ─────────────────────────────────────────────────────
#  DATA MODEL
# ─────────────────────────────────────────────────────

class SubRoom:
    def __init__(self, name, x, y, width, height, color="#e0f7fa", category="Sub-Room"):
        self.name     = name
        self.x        = float(x)
        self.y        = float(y)
        self.width    = float(width)
        self.height   = float(height)
        self.color    = color
        self.category = category

    @property
    def area(self):
        return round(self.width * self.height, 2)


class Room:
    def __init__(self, name, x, y, width, height,
                 color="#f8fafc", sub_rooms=None, category="Room"):
        self.name      = name
        self.x         = float(x)
        self.y         = float(y)
        self.width     = float(width)
        self.height    = float(height)
        self.color     = color
        self.category  = category
        self.sub_rooms = sub_rooms if sub_rooms else []

    @property
    def area(self):
        return round(self.width * self.height, 2)


class Door:
    """A door gap + quarter-circle swing arc."""
    def __init__(self, x, y, width, orientation="h", swing_dir=1):
        self.x           = float(x)
        self.y           = float(y)
        self.width       = float(width)
        self.orientation = orientation   # 'h' = horizontal wall, 'v' = vertical wall
        self.swing_dir   = swing_dir     # +1 or -1 controls arc side


class WindowSegment:
    def __init__(self, x, y, width, orientation="h"):
        self.x           = float(x)
        self.y           = float(y)
        self.width       = float(width)
        self.orientation = orientation


class Furniture:
    def __init__(self, name, x, y, w, h, color="#8d6e63", shape="rect"):
        self.name  = name
        self.x     = float(x)
        self.y     = float(y)
        self.w     = float(w)
        self.h     = float(h)
        self.color = color
        self.shape = shape   # 'rect' or 'circle'


# ─────────────────────────────────────────────────────
#  BUILDING DATA  (Corrected & Extended)
# ─────────────────────────────────────────────────────

def build_floor_data():
    rooms     = []
    doors     = []
    windows   = []
    furniture = []

    # ═══════════════════════════════════════════
    # FRONT ZONE  y = 0 → 5  (South face)
    # ═══════════════════════════════════════════

    # [F1] Front Covered Verandah  (full-width, shallow)
    verandah = Room("Front Verandah", 0.0, 0.0, 30.0, 2.5,
                    color="#e8f5e9", category="Outdoor")
    rooms.append(verandah)

    # [F2] Double Garage  (left side of front)
    garage = Room("Double Garage", 0.0, 2.5, 8.0, 4.5,
                  color="#eceff1", category="Garage")
    rooms.append(garage)
    windows += [WindowSegment(0.0, 4.5, 2.5, "v"),
                WindowSegment(0.0, 6.0, 2.5, "v")]
    doors.append(Door(4.0, 2.5, 1.2, "h", 1))   # Garage main gate gap

    # [F3] Laundry / Utility Room  (beside garage)
    utility = Room("Laundry & Utility", 8.0, 2.5, 4.0, 4.5,
                   color="#f3e5f5", category="Utility",
                   sub_rooms=[
                       SubRoom("Linen Closet", 8.0, 4.5, 2.0, 2.5, "#fce4ec", "Closet"),
                   ])
    rooms.append(utility)
    doors.append(Door(10.0, 2.5, 0.9, "h", 1))

    # [F4] Grand Entry Foyer  (centre front)
    foyer = Room("Grand Entry Foyer", 12.0, 2.5, 6.0, 4.5,
                 color="#fff9c4", category="Foyer",
                 sub_rooms=[
                     SubRoom("Coat Closet", 17.5, 3.5, 1.5, 1.5, "#ffe0b2", "Closet"),
                 ])
    rooms.append(foyer)
    windows += [WindowSegment(13.5, 2.5, 2.0, "h"),
                WindowSegment(15.5, 2.5, 1.5, "h")]
    doors.append(Door(14.5, 2.5, 1.2, "h", 1))  # Main entrance door

    # [F5] Home Theatre / Media Room  (right front)
    media_wc = SubRoom("Media WC", 26.0, 5.0, 2.0, 2.0, "#e0f7fa", "Toilet")
    media = Room("Home Theatre & Media Room", 20.0, 2.5, 10.0, 4.5,
                 color="#e8eaf6", category="Entertainment",
                 sub_rooms=[media_wc])
    rooms.append(media)
    windows += [WindowSegment(24.0, 2.5, 2.0, "h"),
                WindowSegment(30.0, 3.0, 2.0, "v")]
    doors.append(Door(20.0, 4.5, 0.9, "v", 1))

    # ═══════════════════════════════════════════
    # MIDDLE ZONE  y = 5 → 13
    # ═══════════════════════════════════════════

    # ── LEFT WING ──

    # [L1] Master Bedroom Suite
    master_ensuite  = SubRoom("Master Ensuite Bath", 0.0, 5.0,  3.5, 3.5, "#e0f7fa", "Ensuite Bath")
    master_walkin   = SubRoom("Walk-in Wardrobe",    0.0, 8.5,  3.5, 3.0, "#f3e5f5", "Wardrobe")
    master_sitting  = SubRoom("Sitting Alcove",      3.5, 5.0,  2.0, 2.0, "#fff8e1", "Sitting")
    master = Room("Master Bedroom Suite", 0.0, 5.0, 10.0, 8.0,
                  color="#fff8e1", category="Master Bedroom",
                  sub_rooms=[master_ensuite, master_walkin, master_sitting])
    rooms.append(master)
    windows += [WindowSegment(0.0, 8.0, 1.8, "v"),
                WindowSegment(0.0, 10.5, 1.8, "v"),
                WindowSegment(3.0, 13.0, 2.0, "h")]
    doors.append(Door(5.5, 5.0, 0.9, "h", 1))   # Master suite entry
    doors.append(Door(1.5, 8.5, 0.8, "h", -1))  # Ensuite door
    doors.append(Door(1.5, 8.5, 0.8, "h",  1))  # Walk-in door

    # ── CENTRAL HALL ──

    # [C1] Living & Dining Open Plan
    kitchen_island = SubRoom("Kitchen Island",     14.0, 10.5, 2.5, 1.2, "#fff9c4", "Kitchen Feature")
    kitchen_pantry = SubRoom("Walk-in Pantry",     19.5, 9.5,  2.5, 2.5, "#ffe0b2", "Pantry")
    dining_bay     = SubRoom("Dining Bay Window",  12.5, 7.0,  3.0, 2.5, "#f1f8e9", "Dining Area")
    open_plan = Room("Open-Plan Living & Kitchen", 10.0, 5.0, 12.0, 8.0,
                     color="#fafafa", category="Living/Kitchen",
                     sub_rooms=[kitchen_island, kitchen_pantry, dining_bay])
    rooms.append(open_plan)
    windows += [WindowSegment(12.0, 13.0, 2.5, "h"),
                WindowSegment(16.0, 13.0, 2.5, "h"),
                WindowSegment(10.0, 7.0,  2.0, "v"),
                WindowSegment(10.0, 10.0, 2.0, "v")]
    doors.append(Door(10.0, 6.5, 0.9, "v", 1))   # Living to Left Wing
    doors.append(Door(22.0, 5.0, 0.9, "h", 1))   # Living to Right Wing

    # ── RIGHT WING ──

    # [R1] Bedroom 3 (Junior Master)
    bed3_ensuite = SubRoom("Ensuite Bath 3", 22.0, 5.0, 3.0, 3.0, "#e0f7fa", "Ensuite Bath")
    bed3_wardrobe = SubRoom("Built-in Wardrobe", 25.0, 5.0, 2.0, 3.0, "#f3e5f5", "Wardrobe")
    bed3 = Room("Bedroom 3 (Junior Master)", 22.0, 5.0, 8.0, 4.0,
                color="#fff3e0", category="Bedroom",
                sub_rooms=[bed3_ensuite, bed3_wardrobe])
    rooms.append(bed3)
    windows += [WindowSegment(30.0, 6.5, 2.0, "v"),
                WindowSegment(24.5, 9.0, 2.0, "h")]
    doors.append(Door(29.5, 9.0, 0.8, "h", -1))
    doors.append(Door(29.5, 9.0, 0.8, "h",  1))

    # [R2] Bedroom 4
    bed4_wardrobe = SubRoom("Built-in Wardrobe", 25.5, 9.0, 2.0, 2.5, "#f3e5f5", "Wardrobe")
    bed4 = Room("Bedroom 4", 22.0, 9.0, 8.0, 4.0,
                color="#f3e5f5", category="Bedroom",
                sub_rooms=[bed4_wardrobe])
    rooms.append(bed4)
    windows += [WindowSegment(30.0, 10.0, 2.0, "v")]
    doors.append(Door(22.0, 10.5, 0.9, "v", 1))

    # ═══════════════════════════════════════════
    # REAR ZONE  y = 13 → 20
    # ═══════════════════════════════════════════

    # [B1] Home Gym
    gym_shower = SubRoom("Gym Shower Room", 0.0, 13.0, 2.5, 2.5, "#e0f7fa", "Shower")
    gym = Room("Home Gym & Fitness Room", 0.0, 13.0, 10.0, 5.0,
               color="#e8f5e9", category="Gym",
               sub_rooms=[gym_shower])
    rooms.append(gym)
    windows += [WindowSegment(1.5, 18.0, 2.5, "h"),
                WindowSegment(5.0, 18.0, 2.5, "h"),
                WindowSegment(0.0, 14.5, 1.8, "v")]
    doors.append(Door(5.5, 13.0, 0.9, "h", 1))

    # [B2] Central Corridor & Staircase Hub
    stair_core  = SubRoom("Staircase Core",  11.0, 14.5, 4.0, 4.0, "#b0bec5", "Stairs")
    guest_wc    = SubRoom("Guest Cloakroom",  15.5, 14.0, 2.5, 2.0, "#e0f7fa", "WC")
    central_cor = Room("Central Corridor & Stair Hub", 10.0, 13.0, 12.0, 5.0,
                       color="#ede7f6", category="Hallway",
                       sub_rooms=[stair_core, guest_wc])
    rooms.append(central_cor)
    windows += [WindowSegment(12.0, 18.0, 2.5, "h")]
    doors.append(Door(10.0, 13.0, 0.9, "v", 1))
    doors.append(Door(22.0, 13.0, 0.9, "v", -1))

    # [B3] Kids Playroom / Study Room
    kids_storage = SubRoom("Kids Storage & Toy Room", 25.0, 15.0, 3.0, 3.0, "#fff9c4", "Storage")
    kids_reading = SubRoom("Reading Nook", 22.0, 16.0, 2.5, 2.0, "#fce4ec", "Reading")
    kids = Room("Kids Playroom & Study", 22.0, 13.0, 8.0, 5.0,
                color="#fce4ec", category="Playroom",
                sub_rooms=[kids_storage, kids_reading])
    rooms.append(kids)
    windows += [WindowSegment(23.5, 18.0, 2.5, "h"),
                WindowSegment(27.0, 18.0, 2.0, "h"),
                WindowSegment(30.0, 14.5, 2.0, "v")]
    doors.append(Door(24.0, 13.0, 0.9, "h", 1))

    # [B4] Rear Open Terrace (full width)
    terrace_bbq = SubRoom("BBQ & Outdoor Kitchen", 10.0, 18.0, 5.0, 2.0, "#c8e6c9", "BBQ")
    terrace_sit = SubRoom("Terrace Sitting Lounge",  0.0, 18.0, 8.0, 2.0, "#e8f5e9", "Sitting")
    terrace = Room("Rear Covered Terrace & Garden", 0.0, 18.0, 30.0, 2.0,
                   color="#e8f5e9", category="Outdoor",
                   sub_rooms=[terrace_bbq, terrace_sit])
    rooms.append(terrace)

    # ═══════════════════════════════════════════
    # FURNITURE
    # ═══════════════════════════════════════════
    furniture += [
        # Master Suite
        Furniture("King Bed",        1.5,  10.0, 2.2, 2.0, "#3f51b5"),
        Furniture("Nightstand L",    0.8,  10.0, 0.5, 0.5, "#5d4037"),
        Furniture("Nightstand R",    3.9,  10.0, 0.5, 0.5, "#5d4037"),
        Furniture("Dressing Table",  5.5,   5.2, 1.5, 0.7, "#8d6e63"),
        Furniture("Bathtub",         0.3,   5.2, 1.5, 0.8, "#00acc1"),
        Furniture("Vanity",          2.2,   5.2, 1.0, 0.5, "#b2ebf2"),

        # Open-Plan Living / Kitchen
        Furniture("3-Seat Sofa",    10.5,   7.0, 3.0, 1.2, "#7b1fa2"),
        Furniture("Armchair L",     10.5,   5.5, 1.0, 1.0, "#9c27b0"),
        Furniture("Armchair R",     13.0,   5.5, 1.0, 1.0, "#9c27b0"),
        Furniture("Coffee Table",   11.8,   6.2, 1.5, 0.8, "#a1887f"),
        Furniture("TV Unit",        14.5,   5.2, 3.5, 0.5, "#263238"),
        Furniture("Dining Table",   13.0,   8.5, 3.5, 1.5, "#5d4037"),
        Furniture("Chair x6",       12.5,   8.0, 4.5, 0.5, "#6d4c41"),
        Furniture("Kitchen Counter",17.5,   5.2, 4.0, 0.8, "#78909c"),
        Furniture("Fridge",         21.5,   5.2, 0.8, 0.9, "#546e7a"),
        Furniture("Microwave/Oven", 21.5,   6.5, 0.8, 0.8, "#607d8b"),

        # Bedroom 3
        Furniture("Double Bed",     23.5,   6.5, 1.8, 1.8, "#00897b"),
        Furniture("Wardrobe B3",    27.5,   5.2, 2.0, 0.6, "#4e342e"),

        # Bedroom 4
        Furniture("Single Bed 4",   23.5,  10.5, 1.6, 2.0, "#1976d2"),
        Furniture("Desk B4",        27.5,   9.2, 2.0, 0.8, "#37474f"),

        # Gym
        Furniture("Treadmill",       0.5,  13.3, 0.8, 1.8, "#455a64"),
        Furniture("Weight Bench",    2.5,  13.3, 1.5, 0.7, "#37474f"),
        Furniture("Yoga Mat Area",   4.0,  15.5, 3.5, 2.5, "#81c784"),

        # Foyer
        Furniture("Hall Console",   12.5,   3.5, 2.0, 0.5, "#8d6e63"),
        Furniture("Entry Bench",    15.5,   3.0, 1.5, 0.5, "#6d4c41"),

        # Garage
        Furniture("Car 1",           0.5,   3.0, 2.2, 4.0, "#90a4ae"),
        Furniture("Car 2",           3.5,   3.0, 2.2, 4.0, "#b0bec5"),

        # Kids Room
        Furniture("Bunk Bed",       22.5,  13.3, 1.5, 2.5, "#ef5350"),
        Furniture("Kids Desk",      27.5,  13.3, 2.0, 0.8, "#ff8a65"),

        # Terrace
        Furniture("Outdoor Sofa",    1.0,  18.2, 3.0, 1.2, "#66bb6a"),
        Furniture("BBQ Grill",      10.5,  18.2, 1.2, 0.8, "#455a64"),
        Furniture("Garden Table",   16.0,  18.2, 2.5, 1.0, "#8d6e63"),
    ]

    # ═══════════════════════════════════════════
    # EXTRA WINDOWS (perimeter)
    # ═══════════════════════════════════════════
    windows += [
        # South (front) face
        WindowSegment( 1.5,  0.0, 4.0, "h"),
        WindowSegment( 9.0,  0.0, 3.0, "h"),
        WindowSegment(17.0,  0.0, 4.0, "h"),
        WindowSegment(23.0,  0.0, 5.0, "h"),
        # North (rear) face — already added per room above
        # East face
        WindowSegment(30.0,  2.5, 2.0, "v"),
        WindowSegment(30.0, 16.0, 2.0, "v"),
        # West face
        WindowSegment( 0.0,  3.5, 2.0, "v"),
        WindowSegment( 0.0, 16.0, 2.0, "v"),
    ]

    return rooms, doors, windows, furniture


# ─────────────────────────────────────────────────────
#  GUI APPLICATION
# ─────────────────────────────────────────────────────

class FloorPlanApp:
    B_WIDTH  = 30.0
    B_HEIGHT = 20.0

    # category → (bg color, border color)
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

    def __init__(self, root):
        self.root   = root
        self.root.title("2D ESPIDEA — Extended First Floor Building Architect")
        self.root.geometry("1440x860")
        self.root.minsize(1100, 720)
        self.root.configure(bg="#0f172a")

        # View state
        self.scale   = 38.0
        self.pan_x   = 360.0
        self.pan_y   = 30.0
        self._drag   = None
        self.sel_room = None

        # Toggles
        self.show_grid    = tk.BooleanVar(value=True)
        self.show_sub     = tk.BooleanVar(value=True)
        self.show_furn    = tk.BooleanVar(value=True)
        self.show_labels  = tk.BooleanVar(value=True)
        self.show_dims    = tk.BooleanVar(value=True)
        self.show_doors   = tk.BooleanVar(value=True)
        self.show_windows = tk.BooleanVar(value=True)

        # Load data
        self.rooms, self.doors, self.windows, self.furniture = build_floor_data()

        self._setup_styles()
        self._build_ui()
        self._populate_tree()
        self.draw()

    # ── UI Construction ──────────────────────────────

    def _setup_styles(self):
        s = ttk.Style()
        s.theme_use("clam")
        s.configure("Dark.TFrame",      background="#1e293b")
        s.configure("Dark.TLabel",      background="#1e293b", foreground="#f8fafc",
                                        font=("Segoe UI", 9))
        s.configure("H1.TLabel",        background="#1e293b", foreground="#38bdf8",
                                        font=("Segoe UI", 13, "bold"))
        s.configure("H2.TLabel",        background="#1e293b", foreground="#cbd5e1",
                                        font=("Segoe UI", 10, "bold"))
        s.configure("Muted.TLabel",     background="#1e293b", foreground="#94a3b8",
                                        font=("Segoe UI", 8))
        s.configure("Dark.TCheckbutton",background="#1e293b", foreground="#e2e8f0",
                                        font=("Segoe UI", 9))
        s.map("Dark.TCheckbutton",      background=[("active", "#334155")])
        s.configure("Blue.TButton",     background="#0284c7", foreground="#ffffff",
                                        font=("Segoe UI", 9, "bold"))
        s.map("Blue.TButton",           background=[("active", "#0369a1")])
        s.configure("Slate.TButton",    background="#475569", foreground="#ffffff",
                                        font=("Segoe UI", 9, "bold"))
        s.map("Slate.TButton",          background=[("active", "#334155")])
        s.configure("Dark.Treeview",    background="#0f172a", foreground="#e2e8f0",
                                        fieldbackground="#0f172a", rowheight=22,
                                        font=("Segoe UI", 9))
        s.configure("Dark.Treeview.Heading", background="#1e3a8a", foreground="#f8fafc",
                                             font=("Segoe UI", 9, "bold"))
        s.map("Dark.Treeview",          background=[("selected", "#0369a1")])

    def _build_ui(self):
        # ── Top-level panes ──
        paned = tk.PanedWindow(self.root, orient=tk.HORIZONTAL,
                               bg="#0f172a", sashwidth=4, sashrelief=tk.FLAT)
        paned.pack(fill=tk.BOTH, expand=True)

        # LEFT SIDEBAR
        sidebar = ttk.Frame(paned, width=320, style="Dark.TFrame", padding=14)
        paned.add(sidebar, minsize=260)

        # RIGHT CANVAS PANEL
        right = ttk.Frame(paned, style="Dark.TFrame")
        paned.add(right, minsize=600)

        # ── Sidebar contents ──────────────────────
        ttk.Label(sidebar, text="2D ESPIDEA ARCHITECT", style="H1.TLabel").pack(anchor="w")
        ttk.Label(sidebar, text="Extended First Floor Building Inspector",
                  style="Muted.TLabel").pack(anchor="w", pady=(2, 12))

        # Metrics card
        card = tk.Frame(sidebar, bg="#0f172a", padx=12, pady=10)
        card.pack(fill=tk.X, pady=(0, 12))

        total_rooms = len(self.rooms)
        total_sub   = sum(len(r.sub_rooms) for r in self.rooms)
        total_area  = round(sum(r.area for r in self.rooms), 1)
        sqft        = round(total_area * 10.7639, 0)

        tk.Label(card, text="Building Metrics", bg="#0f172a", fg="#f8fafc",
                 font=("Segoe UI", 10, "bold")).pack(anchor="w")
        tk.Label(card,
                 text=(f"Footprint : {self.B_WIDTH} m x {self.B_HEIGHT} m\n"
                       f"Gross Area: {total_area} m²  ({sqft:,.0f} sq ft)\n"
                       f"Main Rooms: {total_rooms}     Sub-Rooms: {total_sub}"),
                 bg="#0f172a", fg="#94a3b8",
                 font=("Segoe UI", 8), justify=tk.LEFT).pack(anchor="w", pady=(4, 0))

        # Legend
        self._build_legend(sidebar)

        # Layer toggles
        ttk.Label(sidebar, text="Display Layers", style="H2.TLabel").pack(anchor="w", pady=(12, 4))
        for text, var in [
            ("Grid Lines",       self.show_grid),
            ("Nested Sub-Rooms", self.show_sub),
            ("Furniture",        self.show_furn),
            ("Room Labels",      self.show_labels),
            ("Dimensions",       self.show_dims),
            ("Doors & Swings",   self.show_doors),
            ("Windows",          self.show_windows),
        ]:
            ttk.Checkbutton(sidebar, text=text, variable=var,
                            style="Dark.TCheckbutton",
                            command=self.draw).pack(anchor="w", pady=1)

        # Buttons
        btns = ttk.Frame(sidebar, style="Dark.TFrame")
        btns.pack(fill=tk.X, pady=(12, 8))
        ttk.Button(btns, text="+ Add Room",  style="Blue.TButton",
                   command=self._add_room_dialog).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(0, 3))
        ttk.Button(btns, text="Export SVG",  style="Blue.TButton",
                   command=self._export_svg).pack(side=tk.LEFT, expand=True, fill=tk.X, padx=(3, 0))
        ttk.Button(btns, text="Reset View",  style="Slate.TButton",
                   command=self._reset_view).pack(fill=tk.X, pady=(3, 0))

        # Room tree
        ttk.Label(sidebar, text="Room Tree", style="H2.TLabel").pack(anchor="w", pady=(8, 4))

        tree_frame = ttk.Frame(sidebar, style="Dark.TFrame")
        tree_frame.pack(fill=tk.BOTH, expand=True)

        self.tree = ttk.Treeview(tree_frame, columns=("Cat", "Area"),
                                  show="tree headings",
                                  style="Dark.Treeview", height=14)
        self.tree.heading("#0",    text="Room Name",    anchor="w")
        self.tree.heading("Cat",   text="Type",         anchor="center")
        self.tree.heading("Area",  text="Area m²",      anchor="center")
        self.tree.column("#0",   width=140, minwidth=100)
        self.tree.column("Cat",  width=80,  anchor="center")
        self.tree.column("Area", width=60,  anchor="center")

        vsb = ttk.Scrollbar(tree_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        vsb.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.pack(fill=tk.BOTH, expand=True)
        self.tree.bind("<<TreeviewSelect>>", self._on_tree_sel)

        # ── Canvas toolbar ────────────────────────
        toolbar = tk.Frame(right, bg="#0f172a", height=40)
        toolbar.pack(fill=tk.X, side=tk.TOP)
        toolbar.pack_propagate(False)

        tk.Label(toolbar, text="2D ARCHITECTURAL CANVAS  |  Scroll to Zoom  |  Drag to Pan",
                 bg="#0f172a", fg="#94a3b8",
                 font=("Segoe UI", 8)).pack(side=tk.LEFT, padx=14, pady=10)

        for txt, cmd in [("Zoom In", self._zoom_in),
                         ("Zoom Out", self._zoom_out),
                         ("Fit View", self._fit_view)]:
            tk.Button(toolbar, text=txt, bg="#0284c7", fg="white", bd=0, padx=10,
                      font=("Segoe UI", 8, "bold"), command=cmd,
                      relief=tk.FLAT, cursor="hand2").pack(side=tk.RIGHT, padx=4, pady=7)

        # Status bar
        self.status_var = tk.StringVar(value="Click a room to inspect it.")
        status = tk.Label(right, textvariable=self.status_var,
                          bg="#0f172a", fg="#64748b",
                          font=("Segoe UI", 8), anchor="w", padx=10)
        status.pack(fill=tk.X, side=tk.BOTTOM)

        # Canvas
        self.canvas = tk.Canvas(right, bg="#f8fafc", highlightthickness=0)
        self.canvas.pack(fill=tk.BOTH, expand=True)

        self.canvas.bind("<ButtonPress-1>",   self._on_press)
        self.canvas.bind("<B1-Motion>",       self._on_drag)
        self.canvas.bind("<ButtonRelease-1>", self._on_release)
        self.canvas.bind("<MouseWheel>",      self._on_wheel)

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

    # ── Coordinate helpers ───────────────────────────

    def w2s(self, x, y):
        """World (meters) → Screen (pixels)."""
        sx = self.pan_x + x * self.scale
        sy = self.pan_y + (self.B_HEIGHT - y) * self.scale
        return sx, sy

    def s2w(self, sx, sy):
        """Screen → World."""
        wx = (sx - self.pan_x) / self.scale
        wy = self.B_HEIGHT - (sy - self.pan_y) / self.scale
        return wx, wy

    # ── Drawing ──────────────────────────────────────

    def draw(self):
        c = self.canvas
        c.delete("all")

        # ① Grid
        if self.show_grid.get():
            for gx in range(int(self.B_WIDTH) + 1):
                x1, y1 = self.w2s(gx, 0)
                x2, y2 = self.w2s(gx, self.B_HEIGHT)
                major = (gx % 5 == 0)
                c.create_line(x1, y1, x2, y2,
                              fill="#dde1e7" if major else "#f0f2f5",
                              width=1.5 if major else 0.8)

            for gy in range(int(self.B_HEIGHT) + 1):
                x1, y1 = self.w2s(0, gy)
                x2, y2 = self.w2s(self.B_WIDTH, gy)
                major = (gy % 5 == 0)
                c.create_line(x1, y1, x2, y2,
                              fill="#dde1e7" if major else "#f0f2f5",
                              width=1.5 if major else 0.8)

            # Axis labels every 5m
            for gx in range(0, int(self.B_WIDTH) + 1, 5):
                x, y = self.w2s(gx, 0)
                c.create_text(x, y + 12, text=f"{gx}m",
                              fill="#94a3b8", font=("Segoe UI", 7))
            for gy in range(0, int(self.B_HEIGHT) + 1, 5):
                x, y = self.w2s(0, gy)
                c.create_text(x - 16, y, text=f"{gy}m",
                              fill="#94a3b8", font=("Segoe UI", 7))

        # ② Main Rooms & Sub-Rooms
        for r in self.rooms:
            cat = r.category
            _, border = self.CAT_COLORS.get(cat, ("#f8fafc", "#1e3a8a"))

            if r is self.sel_room:
                fill_color = "#dbeafe"
                border_color = "#1d4ed8"
                bw = 4
            else:
                fill_color = r.color
                border_color = border
                bw = 2.5

            x1, y1 = self.w2s(r.x, r.y + r.height)
            x2, y2 = self.w2s(r.x + r.width, r.y)
            c.create_rectangle(x1, y1, x2, y2,
                               fill=fill_color, outline=border_color, width=bw)

            # Sub-rooms
            if self.show_sub.get():
                for sr in r.sub_rooms:
                    sx1, sy1 = self.w2s(sr.x, sr.y + sr.height)
                    sx2, sy2 = self.w2s(sr.x + sr.width, sr.y)
                    c.create_rectangle(sx1, sy1, sx2, sy2,
                                       fill=sr.color, outline="#2563eb",
                                       width=1.5, dash=(5, 3))
                    if self.show_labels.get():
                        mx = (sx1 + sx2) / 2
                        my = (sy1 + sy2) / 2
                        c.create_text(mx, my - 5, text=sr.name,
                                      fill="#0369a1", font=("Segoe UI", 8, "bold"),
                                      width=int(sx2 - sx1) - 4)
                        if self.show_dims.get():
                            c.create_text(mx, my + 8,
                                          text=f"{sr.area} m²",
                                          fill="#64748b", font=("Segoe UI", 7),
                                          width=int(sx2 - sx1) - 4)

            # Room label
            if self.show_labels.get():
                cx = (x1 + x2) / 2
                base_y = y1 + (y2 - y1) * (0.3 if (r.sub_rooms and self.show_sub.get()) else 0.5)
                c.create_text(cx, base_y - 7, text=r.name,
                              fill="#0f172a", font=("Segoe UI", 10, "bold"),
                              width=int(x2 - x1) - 6)
                if self.show_dims.get():
                    c.create_text(cx, base_y + 9,
                                  text=f"{r.width}m x {r.height}m  |  {r.area} m²",
                                  fill="#475569", font=("Segoe UI", 8),
                                  width=int(x2 - x1) - 6)

        # ③ Windows
        if self.show_windows.get():
            for w in self.windows:
                self._draw_window(w)

        # ④ Doors
        if self.show_doors.get():
            for d in self.doors:
                self._draw_door(d)

        # ⑤ Furniture
        if self.show_furn.get():
            for f in self.furniture:
                self._draw_furniture(f)

        # ⑥ Outer boundary
        bx1, by1 = self.w2s(0, self.B_HEIGHT)
        bx2, by2 = self.w2s(self.B_WIDTH, 0)
        c.create_rectangle(bx1, by1, bx2, by2,
                           outline="#0d47a1", width=5, fill="")

        # ⑦ Compass rose
        self._draw_compass()

        # ⑧ Scale bar
        self._draw_scale_bar()

    def _draw_window(self, w):
        c = self.canvas
        if w.orientation == "h":
            x1, y = self.w2s(w.x, w.y)
            x2, _  = self.w2s(w.x + w.width, w.y)
            c.create_rectangle(x1, y - 4, x2, y + 4,
                               fill="#bae6fd", outline="#0284c7", width=2)
            c.create_line(x1, y, x2, y, fill="#0284c7", width=1)
        else:
            x, y1 = self.w2s(w.x, w.y)
            _,  y2 = self.w2s(w.x, w.y - w.width)
            c.create_rectangle(x - 4, y1, x + 4, y2,
                               fill="#bae6fd", outline="#0284c7", width=2)
            c.create_line(x, y1, x, y2, fill="#0284c7", width=1)

    def _draw_door(self, d):
        c = self.canvas
        dw = d.width * self.scale  # door leaf length in pixels

        if d.orientation == "h":
            hx, hy = self.w2s(d.x, d.y)
            ex, _  = self.w2s(d.x + d.width, d.y)
            # White out wall segment
            c.create_line(hx, hy, ex, hy, fill="#f8fafc", width=8)
            # Door leaf
            c.create_line(hx, hy, ex, hy, fill="#ef4444", width=3)
            # Quarter-circle swing
            sd = d.swing_dir
            c.create_arc(hx - dw, hy - dw, hx + dw, hy + dw,
                         start=0 if sd > 0 else 90,
                         extent=90,
                         style=tk.ARC, outline="#fca5a5", width=1.5, dash=(4, 3))
        else:
            hx, hy = self.w2s(d.x, d.y)
            _,  ey = self.w2s(d.x, d.y - d.width)
            c.create_line(hx, hy, hx, ey, fill="#f8fafc", width=8)
            c.create_line(hx, hy, hx, ey, fill="#ef4444", width=3)
            sd = d.swing_dir
            c.create_arc(hx - dw, hy - dw, hx + dw, hy + dw,
                         start=270 if sd > 0 else 180,
                         extent=90,
                         style=tk.ARC, outline="#fca5a5", width=1.5, dash=(4, 3))

    def _draw_furniture(self, f):
        c = self.canvas
        fx1, fy1 = self.w2s(f.x, f.y + f.h)
        fx2, fy2 = self.w2s(f.x + f.w, f.y)
        c.create_rectangle(fx1, fy1, fx2, fy2,
                           fill=f.color, outline="#1e293b", width=1.2)
        if self.show_labels.get():
            mx = (fx1 + fx2) / 2
            my = (fy1 + fy2) / 2
            c.create_text(mx, my, text=f.name,
                          fill="#ffffff", font=("Segoe UI", 7, "bold"),
                          width=int(fx2 - fx1) - 2)

    def _draw_compass(self):
        c  = self.canvas
        cx = 55
        cy = 55
        r  = 22
        c.create_oval(cx - r, cy - r, cx + r, cy + r,
                      fill="#1e293b", outline="#475569", width=2)
        # N arrow
        c.create_polygon(cx, cy - r + 4, cx - 5, cy + 6, cx + 5, cy + 6,
                         fill="#ef4444", outline="")
        c.create_polygon(cx, cy + r - 4, cx - 5, cy - 6, cx + 5, cy - 6,
                         fill="#94a3b8", outline="")
        c.create_text(cx, cy - r - 9, text="N", fill="#f8fafc",
                      font=("Segoe UI", 9, "bold"))

    def _draw_scale_bar(self):
        c  = self.canvas
        bar_m   = 5          # represents 5 metres
        bar_px  = bar_m * self.scale
        cx, cy  = 130, 30
        c.create_line(cx, cy, cx + bar_px, cy, fill="#1e293b", width=3)
        c.create_line(cx, cy - 5, cx, cy + 5, fill="#1e293b", width=2)
        c.create_line(cx + bar_px, cy - 5, cx + bar_px, cy + 5, fill="#1e293b", width=2)
        c.create_text(cx + bar_px / 2, cy - 10, text=f"{bar_m} m",
                      fill="#1e293b", font=("Segoe UI", 8, "bold"))

    # ── Interaction ──────────────────────────────────

    def _on_press(self, e):
        self._drag = (e.x, e.y)
        wx, wy = self.s2w(e.x, e.y)
        hit = None
        for r in reversed(self.rooms):
            if r.x <= wx <= r.x + r.width and r.y <= wy <= r.y + r.height:
                hit = r
                break
        if hit is not self.sel_room:
            self.sel_room = hit
            self.draw()
            if hit:
                self.status_var.set(
                    f"Selected: {hit.name}  |  {hit.width}m x {hit.height}m  |  Area: {hit.area} m²"
                    f"  ({round(hit.area * 10.7639, 1)} sq ft)  |  Category: {hit.category}"
                )
            else:
                self.status_var.set("Click a room to inspect it.")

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
        # Zoom towards mouse pointer
        wx, wy = self.s2w(e.x, e.y)
        self.scale *= factor
        self.scale  = max(8, min(200, self.scale))
        # Re-anchor so mouse world point stays fixed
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
        self.sel_room = None
        self.draw()

    # ── Tree ─────────────────────────────────────────

    def _populate_tree(self):
        self.tree.delete(*self.tree.get_children())
        for idx, r in enumerate(self.rooms):
            pid = self.tree.insert("", "end", iid=f"r_{idx}",
                                   text=r.name,
                                   values=(r.category, f"{r.area}"))
            for si, sr in enumerate(r.sub_rooms):
                self.tree.insert(pid, "end", iid=f"sr_{idx}_{si}",
                                 text=f"  ↳ {sr.name}",
                                 values=(sr.category, f"{sr.area}"))

    def _on_tree_sel(self, _event):
        sel = self.tree.selection()
        if not sel:
            return
        iid = sel[0]
        if iid.startswith("r_"):
            idx = int(iid.split("_")[1])
            self.sel_room = self.rooms[idx]
            r = self.sel_room
            self.status_var.set(
                f"{r.name}  |  {r.width}m x {r.height}m  |  {r.area} m²"
                f"  ({round(r.area * 10.7639, 1)} sq ft)"
            )
            self.draw()

    # ── Dialogs ──────────────────────────────────────

    def _add_room_dialog(self):
        dlg = tk.Toplevel(self.root)
        dlg.title("Add Custom Room")
        dlg.geometry("360x440")
        dlg.configure(bg="#1e293b")
        dlg.grab_set()

        fields = [
            ("Room Name",   "New Room"),
            ("X (m)",       "0.0"),
            ("Y (m)",       "0.0"),
            ("Width (m)",   "4.0"),
            ("Height (m)",  "3.0"),
            ("Category",    "Room"),
        ]
        entries = {}
        for i, (lbl, default) in enumerate(fields):
            tk.Label(dlg, text=lbl, bg="#1e293b", fg="#e2e8f0",
                     font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=20, pady=(10 if i == 0 else 4, 1))
            e = ttk.Entry(dlg)
            e.insert(0, default)
            e.pack(fill=tk.X, padx=20)
            entries[lbl] = e

        def save():
            try:
                name = entries["Room Name"].get().strip() or "New Room"
                rx   = float(entries["X (m)"].get())
                ry   = float(entries["Y (m)"].get())
                rw   = float(entries["Width (m)"].get())
                rh   = float(entries["Height (m)"].get())
                cat  = entries["Category"].get().strip() or "Room"
                _, border = self.CAT_COLORS.get(cat, ("#f8fafc", "#1e3a8a"))
                nr = Room(name, rx, ry, rw, rh, color="#dbeafe", category=cat)
                self.rooms.append(nr)
                self._populate_tree()
                self.draw()
                dlg.destroy()
                messagebox.showinfo("Added", f"'{name}' added to the floor plan.")
            except ValueError:
                messagebox.showerror("Error", "Please enter valid numeric values.")

        ttk.Button(dlg, text="Create Room", style="Blue.TButton",
                   command=save).pack(fill=tk.X, padx=20, pady=18)

    # ── Export ───────────────────────────────────────

    def _export_svg(self):
        path = filedialog.asksaveasfilename(
            defaultextension=".svg",
            filetypes=[("SVG Vector", "*.svg"), ("All Files", "*.*")],
            title="Export Floor Plan as SVG"
        )
        if not path:
            return

        sc = 45
        mg = 60
        sw = int(self.B_WIDTH  * sc + 2 * mg)
        sh = int(self.B_HEIGHT * sc + 2 * mg + 30)

        def tp(x, y):
            return mg + x * sc, mg + (self.B_HEIGHT - y) * sc

        lines = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {sw} {sh}"'
            f' width="{sw}" height="{sh}" style="background:#f8fafc;font-family:Segoe UI,sans-serif;">',
            '<style>.rl{font-size:14px;font-weight:bold;fill:#0f172a;text-anchor:middle}'
            '.sl{font-size:11px;fill:#0369a1;text-anchor:middle}'
            '.dl{font-size:11px;fill:#475569;text-anchor:middle}</style>',
            f'<text x="{sw//2}" y="28" style="font-size:20px;font-weight:800;fill:#0d47a1;text-anchor:middle">'
            f'FIRST FLOOR PLAN — 2D ESPIDEA</text>',
        ]

        for r in self.rooms:
            rx, ry = tp(r.x, r.y + r.height)
            rw, rh = r.width * sc, r.height * sc
            lines.append(f'<rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" '
                         f'fill="{r.color}" stroke="#1e3a8a" stroke-width="3" rx="2"/>')
            for sr in r.sub_rooms:
                sx, sy = tp(sr.x, sr.y + sr.height)
                sw2, sh2 = sr.width * sc, sr.height * sc
                lines.append(f'<rect x="{sx}" y="{sy}" width="{sw2}" height="{sh2}" '
                             f'fill="{sr.color}" stroke="#2563eb" stroke-width="1.5" '
                             f'stroke-dasharray="4 4"/>')
                lines.append(f'<text x="{sx+sw2/2:.1f}" y="{sy+sh2/2:.1f}" class="sl">'
                             f'{sr.name}</text>')
            lines.append(f'<text x="{rx+rw/2:.1f}" y="{ry+rh/2-6:.1f}" class="rl">{r.name}</text>')
            lines.append(f'<text x="{rx+rw/2:.1f}" y="{ry+rh/2+12:.1f}" class="dl">'
                         f'{r.width}m x {r.height}m  |  {r.area} m²</text>')

        lines.append('</svg>')

        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))
        messagebox.showinfo("Exported", f"SVG saved to:\n{path}")


# ─────────────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────────────

def main():
    root = tk.Tk()

    # Query & Set DPI scaling factor for crisp high-DPI font & vector rendering on Windows 11
    if sys.platform == "win32":
        try:
            hdc = ctypes.windll.user32.GetDC(0)
            dpi = ctypes.windll.gdi32.GetDeviceCaps(hdc, 88)  # LOGPIXELSX
            ctypes.windll.user32.ReleaseDC(0, hdc)
            if dpi > 0:
                root.tk.call('tk', 'scaling', dpi / 72.0)
        except Exception:
            pass

    try:
        root.state("zoomed")          # start maximised on Windows
    except Exception:
        pass
    app = FloorPlanApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
