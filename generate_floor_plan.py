"""
First Floor Building 2D Generator & Visualizer
Creates a complete 2D First Floor plan with rooms, sub-rooms (nested rooms), doors, windows, and furniture.
Outputs:
- SVG floor plan file (first_floor_plan.svg)
- PNG high-res image (first_floor_plan.png via Matplotlib)
- Interactive HTML viewer (first_floor_plan.html)
"""

import os
import json
import math

class SubRoom:
    def __init__(self, name, x, y, width, height, color="#e8f4f8", category="Sub-Room"):
        self.name = name
        self.x = x
        self.y = y
        self.width = width
        self.height = height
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
        self.x = x
        self.y = y
        self.width = width
        self.height = height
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
    def __init__(self, x, y, width, orientation="horizontal", swing="inward"):
        self.x = x
        self.y = y
        self.width = width
        self.orientation = orientation
        self.swing = swing

class Window:
    def __init__(self, x, y, width, orientation="horizontal"):
        self.x = x
        self.y = y
        self.width = width
        self.orientation = orientation

class Furniture:
    def __init__(self, name, x, y, width, height, shape="rect", color="#8d6e63"):
        self.name = name
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.shape = shape
        self.color = color

class FirstFloorBuilding:
    def __init__(self, width=15.0, height=12.0):
        self.width = width
        self.height = height
        self.rooms = []
        self.doors = []
        self.windows = []
        self.furniture = []
        self.build_first_floor()

    def build_first_floor(self):
        # 1. Master Bedroom Suite (Top Left)
        master_bath = SubRoom("Master Ensuite Bath", 0.0, 5.0, 3.0, 2.5, color="#e0f7fa", category="Ensuite Bath")
        master_closet = SubRoom("Walk-in Closet", 3.0, 5.0, 3.0, 2.5, color="#f3e5f5", category="Closet")
        master_suite = Room(
            "Master Bedroom Suite", 0.0, 5.0, 6.0, 7.0, color="#fff8e1",
            sub_rooms=[master_bath, master_closet], category="Bedroom"
        )
        self.rooms.append(master_suite)

        # 2. Bedroom 2 Suite (Top Right)
        bed2_bath = SubRoom("Attached Bath 2", 12.0, 5.0, 3.0, 2.5, color="#e0f7fa", category="Ensuite Bath")
        bed2_suite = Room(
            "Bedroom 2 (Guest Suite)", 9.5, 5.0, 5.5, 7.0, color="#fff3e0",
            sub_rooms=[bed2_bath], category="Bedroom"
        )
        self.rooms.append(bed2_suite)

        # 3. Living Room & Entrance (Bottom Left)
        foyer = SubRoom("Entrance Foyer", 0.0, 0.0, 2.5, 2.0, color="#efebe9", category="Foyer")
        balcony = SubRoom("Front Covered Balcony", 0.0, -1.5, 6.0, 1.5, color="#e8f5e9", category="Balcony")
        living_room = Room(
            "Living Room & Reception", 0.0, 0.0, 6.0, 5.0, color="#fafafa",
            sub_rooms=[foyer, balcony], category="Living"
        )
        self.rooms.append(living_room)

        # 4. Kitchen & Dining Zone (Bottom Center)
        pantry = SubRoom("Pantry & Utility Room", 9.5, 2.5, 2.0, 2.5, color="#fff9c4", category="Utility")
        kitchen_dining = Room(
            "Kitchen & Dining Room", 6.0, 0.0, 5.5, 5.0, color="#fbe9e7",
            sub_rooms=[pantry], category="Dining/Kitchen"
        )
        self.rooms.append(kitchen_dining)

        # 5. Study & Home Office (Bottom Right)
        archive = SubRoom("Archive / Storage Room", 11.5, 3.2, 1.7, 1.8, color="#eceff1", category="Storage")
        study_room = Room(
            "Study & Home Office", 11.5, 0.0, 3.5, 5.0, color="#f1f8e9",
            sub_rooms=[archive], category="Office"
        )
        self.rooms.append(study_room)

        # 6. Central Corridor & Stairwell (Center)
        powder = SubRoom("Guest Powder Room", 8.2, 6.5, 1.3, 1.5, color="#e0f7fa", category="Powder Room")
        central_hall = Room(
            "Central Hall & Staircase", 6.0, 5.0, 3.5, 7.0, color="#ede7f6",
            sub_rooms=[powder], category="Hallway"
        )
        self.rooms.append(central_hall)

        # --- Doors ---
        self.doors = [
            Door(2.5, 0.0, 0.9, "horizontal"), # Main Entrance Door
            Door(3.0, 5.0, 0.9, "horizontal"), # Living to Central Hall
            Door(6.0, 2.5, 0.9, "vertical"),   # Living to Dining
            Door(6.0, 6.0, 0.9, "vertical"),   # Hall to Master Suite
            Door(1.5, 5.0, 0.8, "horizontal"), # Master Bed to Bath
            Door(4.5, 5.0, 0.8, "horizontal"), # Master Bed to Closet
            Door(9.5, 6.0, 0.9, "vertical"),   # Hall to Bed 2
            Door(13.5, 5.0, 0.8, "horizontal"),# Bed 2 to Bath 2
            Door(11.5, 2.5, 0.9, "vertical"),  # Dining to Study
            Door(9.5, 3.75, 0.8, "vertical"),  # Kitchen to Pantry
            Door(11.5, 4.1, 0.8, "vertical"),  # Study to Storage
            Door(8.2, 7.25, 0.7, "vertical"),  # Hall to Powder Room
        ]

        # --- Windows ---
        self.windows = [
            Window(1.0, 12.0, 1.5, "horizontal"), # Master Bed Top Window
            Window(4.0, 12.0, 1.5, "horizontal"), # Master Bed Top Window 2
            Window(10.5, 12.0, 1.5, "horizontal"),# Bed 2 Top Window
            Window(13.5, 12.0, 1.2, "horizontal"),# Bed 2 Top Window 2
            Window(0.0, 2.5, 1.5, "vertical"),   # Living Room Left Window
            Window(0.0, 9.0, 1.2, "vertical"),   # Master Bath Window
            Window(15.0, 2.5, 1.5, "vertical"),  # Study Window
            Window(15.0, 9.0, 1.2, "vertical"),  # Bed 2 Bath Window
            Window(7.5, 0.0, 1.5, "horizontal"), # Dining Room Bottom Window
            Window(13.0, 0.0, 1.2, "horizontal"),# Study Bottom Window
        ]

        # --- Furniture Layout ---
        self.furniture = [
            # Master Bed (King Bed)
            Furniture("King Bed", 1.5, 9.0, 2.0, 2.0, "rect", "#5c6bc0"),
            Furniture("Nightstand L", 0.8, 9.0, 0.5, 0.5, "rect", "#795548"),
            Furniture("Nightstand R", 3.7, 9.0, 0.5, 0.5, "rect", "#795548"),
            Furniture("TV Console", 1.5, 7.7, 2.0, 0.4, "rect", "#424242"),

            # Bed 2 (Queen Bed)
            Furniture("Queen Bed", 10.5, 9.0, 1.8, 1.9, "rect", "#26a69a"),
            Furniture("Study Desk", 10.0, 5.3, 1.4, 0.7, "rect", "#8d6e63"),

            # Living Room
            Furniture("L-Sofa", 1.0, 2.2, 2.8, 2.0, "rect", "#ab47bc"),
            Furniture("Coffee Table", 2.2, 2.5, 1.2, 0.7, "rect", "#d7ccc8"),
            Furniture("Entertainment Unit", 5.4, 1.0, 0.5, 2.5, "rect", "#37474f"),

            # Dining Room
            Furniture("Dining Table (6 Seater)", 6.8, 1.0, 2.2, 1.2, "rect", "#8d6e63"),
            Furniture("Kitchen Counter", 6.2, 3.8, 3.0, 0.7, "rect", "#cfd8dc"),
            Furniture("Fridge", 9.0, 4.0, 0.8, 0.8, "rect", "#90a4ae"),

            # Study Office
            Furniture("Executive Desk", 12.5, 1.5, 1.8, 0.9, "rect", "#6d4c41"),
            Furniture("Bookshelf", 14.3, 0.2, 0.6, 2.0, "rect", "#4e342e"),

            # Master Bath Fixtures
            Furniture("Bathtub", 0.2, 5.2, 1.4, 0.8, "rect", "#80deea"),
            Furniture("Vanity Sink", 1.8, 5.2, 1.0, 0.5, "rect", "#b2ebf2"),

            # Bed 2 Bath Fixtures
            Furniture("Shower Enclosure", 13.8, 5.2, 1.0, 1.0, "rect", "#80deea"),

            # Staircase representation
            Furniture("Staircase Steps", 6.2, 8.5, 1.5, 3.0, "rect", "#b0bec5"),
        ]

    def export_svg(self, filename="first_floor_plan.svg"):
        scale = 60  # pixels per meter
        margin = 100
        svg_w = int(self.width * scale + 2 * margin)
        svg_h = int((self.height + 2.0) * scale + 2 * margin)  # includes balcony offset

        def to_px(x, y):
            # invert y for SVG coordinate system (origin at top-left)
            px = margin + x * scale
            py = margin + (self.height - y) * scale
            return px, py

        svg = []
        svg.append(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {svg_w} {svg_h}" width="{svg_w}" height="{svg_h}" style="background-color: #f4f6f9; font-family: system-ui, -apple-system, sans-serif;">')

        # Definitions
        svg.append('''<defs>
            <style>
                .wall { stroke: #1a237e; stroke-width: 6; stroke-linecap: round; }
                .sub-wall { stroke: #3f51b5; stroke-width: 3; stroke-dasharray: 6 3; }
                .room-label { font-size: 16px; font-weight: bold; fill: #1a237e; text-anchor: middle; }
                .sub-room-label { font-size: 12px; font-weight: 600; fill: #006064; text-anchor: middle; }
                .dim-label { font-size: 11px; fill: #546e7a; text-anchor: middle; }
                .door { stroke: #d32f2f; stroke-width: 3; fill: none; }
                .window { stroke: #0288d1; stroke-width: 5; fill: #e0f7fa; }
                .title { font-size: 24px; font-weight: 800; fill: #0d47a1; text-anchor: middle; }
                .subtitle { font-size: 14px; fill: #455a64; text-anchor: middle; }
            </style>
        </defs>''')

        # Header Title
        svg.append(f'<text x="{svg_w/2}" y="45" class="title">FIRST FLOOR BUILDING PLAN (2D)</text>')
        svg.append(f'<text x="{svg_w/2}" y="70" class="subtitle">Complete Architectural Layout with Rooms &amp; Nested Sub-Rooms | Total Area: 180 m² (1,937 sq ft)</text>')

        # Render Main Rooms & Sub-Rooms
        for room in self.rooms:
            rx, ry = to_px(room.x, room.y + room.height)
            rw = room.width * scale
            rh = room.height * scale
            svg.append(f'<rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" fill="{room.color}" stroke="#1a237e" stroke-width="4" rx="2" />')

            # Render Sub-rooms inside
            for sr in room.sub_rooms:
                srx, sry = to_px(sr.x, sr.y + sr.height)
                srw = sr.width * scale
                srh = sr.height * scale
                svg.append(f'<rect x="{srx}" y="{sry}" width="{srw}" height="{srh}" fill="{sr.color}" stroke="#3f51b5" stroke-width="2.5" stroke-dasharray="5 3" />')
                # Sub-room Label
                svg.append(f'<text x="{srx + srw/2}" y="{sry + srh/2 - 5}" class="sub-room-label">{sr.name}</text>')
                svg.append(f'<text x="{srx + srw/2}" y="{sry + srh/2 + 12}" class="dim-label">({sr.width}m x {sr.height}m | {sr.area}m²)</text>')

            # Room Label (offset if sub-rooms exist)
            label_y_offset = rh/3 if len(room.sub_rooms) > 0 else rh/2
            svg.append(f'<text x="{rx + rw/2}" y="{ry + label_y_offset - 8}" class="room-label">{room.name}</text>')
            svg.append(f'<text x="{rx + rw/2}" y="{ry + label_y_offset + 12}" class="dim-label">{room.width}m x {room.height}m ({room.area} m²)</text>')

        # Render Furniture
        for f in self.furniture:
            fx, fy = to_px(f.x, f.y + f.height)
            fw = f.width * scale
            fh = f.height * scale
            svg.append(f'<rect x="{fx}" y="{fy}" width="{fw}" height="{fh}" fill="{f.color}" stroke="#37474f" stroke-width="1.5" rx="4" opacity="0.85" />')
            svg.append(f'<text x="{fx + fw/2}" y="{fy + fh/2 + 4}" font-size="10px" fill="#ffffff" font-weight="bold" text-anchor="middle">{f.name}</text>')

        # Render Windows
        for w in self.windows:
            wx, wy = to_px(w.x, w.y)
            if w.orientation == "horizontal":
                ww = w.width * scale
                svg.append(f'<rect x="{wx}" y="{wy - 4}" width="{ww}" height="8" class="window" />')
                svg.append(f'<line x1="{wx}" y1="{wy}" x2="{wx+ww}" y2="{wy}" stroke="#0288d1" stroke-width="2"/>')
            else:
                wh = w.width * scale
                svg.append(f'<rect x="{wx - 4}" y="{wy - wh}" width="8" height="{wh}" class="window" />')
                svg.append(f'<line x1="{wx}" y1="{wy}" x2="{wx}" y2="{wy-wh}" stroke="#0288d1" stroke-width="2"/>')

        # Render Doors with swing arcs
        for d in self.doors:
            dx, dy = to_px(d.x, d.y)
            dw = d.width * scale
            if d.orientation == "horizontal":
                svg.append(f'<line x1="{dx}" y1="{dy}" x2="{dx + dw}" y2="{dy}" stroke="#ffffff" stroke-width="8" />')
                svg.append(f'<line x1="{dx}" y1="{dy}" x2="{dx + dw}" y2="{dy}" class="door" />')
                # Swing arc
                svg.append(f'<path d="M {dx+dw} {dy} A {dw} {dw} 0 0 1 {dx} {dy-dw}" fill="none" stroke="#e53935" stroke-width="1.5" stroke-dasharray="4 3" />')
            else:
                dh = d.width * scale
                svg.append(f'<line x1="{dx}" y1="{dy}" x2="{dx}" y2="{dy - dh}" stroke="#ffffff" stroke-width="8" />')
                svg.append(f'<line x1="{dx}" y1="{dy}" x2="{dx}" y2="{dy - dh}" class="door" />')
                # Swing arc
                svg.append(f'<path d="M {dx} {dy-dh} A {dh} {dh} 0 0 1 {dx+dh} {dy}" fill="none" stroke="#e53935" stroke-width="1.5" stroke-dasharray="4 3" />')

        # Outer Dimension Grid lines & Scale bar
        svg.append(f'<line x1="{margin}" y1="{svg_h - 40}" x2="{margin + self.width*scale}" y2="{svg_h - 40}" stroke="#37474f" stroke-width="2" />')
        svg.append(f'<text x="{margin + self.width*scale/2}" y="{svg_h - 20}" font-size="14px" font-weight="bold" fill="#37474f" text-anchor="middle">Building Width: {self.width} Meters (49.2 ft)</text>')

        svg.append('</svg>')

        with open(filename, "w", encoding="utf-8") as f:
            f.write("\n".join(svg))
        print(f"✅ Exported SVG floor plan: {filename}")

    def export_matplotlib_png(self, filename="first_floor_plan.png"):
        try:
            import matplotlib.pyplot as plt
            import matplotlib.patches as patches
        except ImportError:
            print("⚠️ Matplotlib not installed. Skipping PNG export.")
            return

        fig, ax = plt.subplots(figsize=(14, 11), dpi=200)
        ax.set_facecolor("#f4f6f9")

        # Plot Rooms & Sub-rooms
        for room in self.rooms:
            # Main room rectangle
            rect = patches.Rectangle(
                (room.x, room.y), room.width, room.height,
                linewidth=2.5, edgecolor="#1a237e", facecolor=room.color, zorder=1
            )
            ax.add_patch(rect)

            # Sub-rooms
            for sr in room.sub_rooms:
                sr_rect = patches.Rectangle(
                    (sr.x, sr.y), sr.width, sr.height,
                    linewidth=1.8, edgecolor="#3f51b5", linestyle="--", facecolor=sr.color, zorder=2
                )
                ax.add_patch(sr_rect)
                ax.text(
                    sr.x + sr.width/2, sr.y + sr.height/2,
                    f"{sr.name}\n({sr.area} m²)",
                    ha="center", va="center", fontsize=8, fontweight="bold", color="#006064", zorder=5
                )

            # Room Title
            y_pos = room.y + (room.height * 0.75 if room.sub_rooms else room.height / 2)
            ax.text(
                room.x + room.width/2, y_pos,
                f"{room.name}\n[{room.width}m x {room.height}m | {room.area} m²]",
                ha="center", va="center", fontsize=10, fontweight="bold", color="#1a237e", zorder=5
            )

        # Plot Furniture
        for f in self.furniture:
            f_rect = patches.Rectangle(
                (f.x, f.y), f.width, f.height,
                linewidth=1, edgecolor="#37474f", facecolor=f.color, alpha=0.8, zorder=3
            )
            ax.add_patch(f_rect)
            ax.text(
                f.x + f.width/2, f.y + f.height/2, f.name,
                ha="center", va="center", fontsize=7, color="#ffffff", fontweight="bold", zorder=6
            )

        # Plot Windows
        for w in self.windows:
            if w.orientation == "horizontal":
                ax.plot([w.x, w.x + w.width], [w.y, w.y], color="#0288d1", linewidth=5, zorder=4)
            else:
                ax.plot([w.x, w.x], [w.y, w.y - w.width], color="#0288d1", linewidth=5, zorder=4)

        # Plot Doors
        for d in self.doors:
            if d.orientation == "horizontal":
                ax.plot([d.x, d.x + d.width], [d.y, d.y], color="#d32f2f", linewidth=3, zorder=4)
                arc = patches.Arc((d.x, d.y), d.width*2, d.width*2, angle=0, theta1=0, theta2=90, color="#e53935", linestyle="--", linewidth=1.5, zorder=4)
                ax.add_patch(arc)
            else:
                ax.plot([d.x, d.x], [d.y, d.y - d.width], color="#d32f2f", linewidth=3, zorder=4)
                arc = patches.Arc((d.x, d.y), d.width*2, d.width*2, angle=0, theta1=270, theta2=360, color="#e53935", linestyle="--", linewidth=1.5, zorder=4)
                ax.add_patch(arc)

        ax.set_xlim(-2, self.width + 2)
        ax.set_ylim(-3, self.height + 2)
        ax.set_aspect("equal")
        ax.set_xlabel("Width (Meters)", fontsize=12, fontweight="bold")
        ax.set_ylabel("Depth (Meters)", fontsize=12, fontweight="bold")
        ax.set_title("FIRST FLOOR BUILDING PLAN (2D Architecture with Nested Rooms)", fontsize=14, fontweight="bold", pad=15, color="#0d47a1")
        plt.grid(True, linestyle=":", alpha=0.6)
        plt.tight_layout()
        plt.savefig(filename, dpi=200, bbox_inches="tight")
        plt.close()
        print(f"✅ Exported PNG floor plan image: {filename}")

    def export_interactive_html(self, filename="first_floor_plan.html"):
        rooms_json = json.dumps([r.to_dict() for r in self.rooms], indent=2)
        furniture_json = json.dumps([{"name": f.name, "x": f.x, "y": f.y, "w": f.width, "h": f.height, "color": f.color} for f in self.furniture])
        doors_json = json.dumps([{"x": d.x, "y": d.y, "w": d.width, "ori": d.orientation} for d in self.doors])
        windows_json = json.dumps([{"x": w.x, "y": w.y, "w": w.width, "ori": w.orientation} for w in self.windows])

        html_content = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>2D First Floor Building Explorer</title>
    <style>
        * {{ box-sizing: border-box; margin: 0; padding: 0; font-family: 'Segoe UI', Roboto, Helvetica, Arial, sans-serif; }}
        body {{ display: flex; height: 100vh; background-color: #0f172a; color: #f8fafc; overflow: hidden; }}
        #sidebar {{ width: 380px; background-color: #1e293b; padding: 24px; display: flex; flex-direction: column; gap: 20px; border-right: 1px solid #334155; overflow-y: auto; }}
        h1 {{ font-size: 1.4rem; color: #38bdf8; font-weight: 700; margin-bottom: 4px; }}
        p.sub {{ font-size: 0.85rem; color: #94a3b8; margin-bottom: 12px; }}
        .card {{ background: #0f172a; padding: 16px; border-radius: 12px; border: 1px solid #334155; }}
        .card h2 {{ font-size: 1rem; color: #f1f5f9; margin-bottom: 10px; display: flex; justify-content: space-between; align-items: center; }}
        .badge {{ background: #0284c7; color: white; padding: 3px 8px; border-radius: 6px; font-size: 0.75rem; font-weight: 600; }}
        .room-item {{ padding: 10px; margin-bottom: 8px; background: #1e293b; border-radius: 8px; cursor: pointer; transition: all 0.2s ease; border-left: 4px solid #38bdf8; }}
        .room-item:hover {{ background: #334155; transform: translateX(4px); }}
        .room-item h3 {{ font-size: 0.95rem; color: #e2e8f0; }}
        .room-item p {{ font-size: 0.8rem; color: #94a3b8; margin-top: 2px; }}
        .sub-tag {{ display: inline-block; background: #0e7490; color: #cff4fc; padding: 2px 6px; border-radius: 4px; font-size: 0.7rem; margin-top: 4px; margin-right: 4px; }}
        #canvas-container {{ flex: 1; position: relative; background: #0f172a; display: flex; justify-content: center; align-items: center; cursor: grab; }}
        #canvas-container:active {{ cursor: grabbing; }}
        canvas {{ background: #ffffff; border-radius: 12px; box-shadow: 0 20px 25px -5px rgba(0, 0, 0, 0.5); }}
        .toolbar {{ position: absolute; top: 20px; right: 20px; display: flex; gap: 10px; background: rgba(30, 41, 59, 0.9); padding: 8px 12px; border-radius: 10px; border: 1px solid #334155; backdrop-filter: blur(8px); }}
        .btn {{ background: #0284c7; color: white; border: none; padding: 8px 14px; border-radius: 6px; cursor: pointer; font-size: 0.85rem; font-weight: 600; transition: background 0.2s; }}
        .btn:hover {{ background: #0369a1; }}
    </style>
</head>
<body>
    <div id="sidebar">
        <div>
            <h1>FIRST FLOOR BUILDING PLAN</h1>
            <p class="sub">Interactive 2D Architectural Layout with Rooms &amp; Nested Rooms</p>
        </div>

        <div class="card">
            <h2>Building Metrics <span class="badge">180 m² Total</span></h2>
            <p style="font-size:0.85rem; color:#cbd5e1;">Width: 15.0m | Depth: 12.0m | 6 Main Zones</p>
            <p style="font-size:0.85rem; color:#cbd5e1; margin-top:4px;">Includes Ensuite Baths, Closets, Foyer &amp; Storage</p>
        </div>

        <div class="card">
            <h2>Rooms &amp; Sub-Rooms List</h2>
            <div id="rooms-list"></div>
        </div>
    </div>

    <div id="canvas-container">
        <div class="toolbar">
            <button class="btn" onclick="toggleFurniture()">Toggle Furniture</button>
            <button class="btn" onclick="toggleSubRooms()">Toggle Sub-Rooms</button>
            <button class="btn" onclick="resetView()">Reset View</button>
        </div>
        <canvas id="floorCanvas" width="950" height="800"></canvas>
    </div>

    <script>
        const roomsData = {rooms_json};
        const furnitureData = {furniture_json};
        const doorsData = {doors_json};
        const windowsData = {windows_json};

        const canvas = document.getElementById('floorCanvas');
        const ctx = canvas.getContext('2d');
        const scale = 50; // 50px per meter
        const offsetX = 80;
        const offsetY = 70;

        let showFurniture = true;
        let showSubRooms = true;
        let selectedRoom = null;

        function renderList() {{
            const listEl = document.getElementById('rooms-list');
            listEl.innerHTML = '';
            roomsData.forEach(r => {{
                const item = document.createElement('div');
                item.className = 'room-item';
                let subHtml = r.sub_rooms.map(s => `<span class="sub-tag">↳ ${{s.name}} (${{s.area}}m²)</span>`).join('');
                item.innerHTML = `<h3>${{r.name}}</h3><p>Area: ${{r.area}} m² | Dimensions: ${{r.width}}m x ${{r.height}}m</p>${{subHtml}}`;
                item.onclick = () => {{ selectedRoom = r; draw(); }};
                listEl.appendChild(item);
            }});
        }}

        function toPx(x, y, bHeight = 12.0) {{
            return {{
                px: offsetX + x * scale,
                py: offsetY + (bHeight - y) * scale
            }};
        }}

        function draw() {{
            ctx.clearRect(0, 0, canvas.width, canvas.height);

            // Draw Grid
            ctx.strokeStyle = '#f1f5f9';
            ctx.lineWidth = 1;
            for (let x = 0; x < canvas.width; x += 25) {{
                ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, canvas.height); ctx.stroke();
            }}
            for (let y = 0; y < canvas.height; y += 25) {{
                ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(canvas.width, y); ctx.stroke();
            }}

            // Draw Main Rooms
            roomsData.forEach(r => {{
                const p = toPx(r.x, r.y + r.height);
                const rw = r.width * scale;
                const rh = r.height * scale;

                ctx.fillStyle = (selectedRoom === r) ? '#e0f2fe' : r.color;
                ctx.fillRect(p.px, p.py, rw, rh);
                ctx.strokeStyle = '#1e3a8a';
                ctx.lineWidth = 4;
                ctx.strokeRect(p.px, p.py, rw, rh);

                // Draw Sub-rooms
                if (showSubRooms && r.sub_rooms) {{
                    r.sub_rooms.forEach(sr => {{
                        const sp = toPx(sr.x, sr.y + sr.height);
                        const srw = sr.width * scale;
                        const srh = sr.height * scale;
                        ctx.fillStyle = sr.color;
                        ctx.fillRect(sp.px, sp.py, srw, srh);
                        ctx.strokeStyle = '#2563eb';
                        ctx.lineWidth = 2;
                        ctx.setLineDash([4, 4]);
                        ctx.strokeRect(sp.px, sp.py, srw, srh);
                        ctx.setLineDash([]);

                        ctx.fillStyle = '#0369a1';
                        ctx.font = 'bold 11px sans-serif';
                        ctx.textAlign = 'center';
                        ctx.fillText(sr.name, sp.px + srw/2, sp.py + srh/2);
                        ctx.font = '10px sans-serif';
                        ctx.fillText(`(${{sr.area}} m²)`, sp.px + srw/2, sp.py + srh/2 + 14);
                    }});
                }}

                // Room Labels
                ctx.fillStyle = '#0f172a';
                ctx.font = 'bold 14px sans-serif';
                ctx.textAlign = 'center';
                const labelY = r.sub_rooms.length > 0 ? p.py + rh * 0.3 : p.py + rh / 2 - 6;
                ctx.fillText(r.name, p.px + rw/2, labelY);
                ctx.font = '12px sans-serif';
                ctx.fillStyle = '#475569';
                ctx.fillText(`${{r.width}}m x ${{r.height}}m (${{r.area}} m²)`, p.px + rw/2, labelY + 16);
            }});

            // Draw Furniture
            if (showFurniture) {{
                furnitureData.forEach(f => {{
                    const fp = toPx(f.x, f.y + f.h);
                    const fw = f.w * scale;
                    const fh = f.h * scale;
                    ctx.fillStyle = f.color;
                    ctx.globalAlpha = 0.85;
                    ctx.fillRect(fp.px, fp.py, fw, fh);
                    ctx.globalAlpha = 1.0;
                    ctx.strokeStyle = '#334155';
                    ctx.lineWidth = 1;
                    ctx.strokeRect(fp.px, fp.py, fw, fh);

                    ctx.fillStyle = '#ffffff';
                    ctx.font = '9px sans-serif';
                    ctx.textAlign = 'center';
                    ctx.fillText(f.name, fp.px + fw/2, fp.py + fh/2 + 3);
                }});
            }}

            // Draw Windows
            windowsData.forEach(w => {{
                const wp = toPx(w.x, w.y);
                ctx.fillStyle = '#e0f2fe';
                ctx.strokeStyle = '#0284c7';
                ctx.lineWidth = 4;
                if (w.ori === 'horizontal') {{
                    const ww = w.w * scale;
                    ctx.fillRect(wp.px, wp.py - 4, ww, 8);
                    ctx.strokeRect(wp.px, wp.py - 4, ww, 8);
                }} else {{
                    const wh = w.w * scale;
                    ctx.fillRect(wp.px - 4, wp.py - wh, 8, wh);
                    ctx.strokeRect(wp.px - 4, wp.py - wh, 8, wh);
                }}
            }});

            // Draw Doors
            doorsData.forEach(d => {{
                const dp = toPx(d.x, d.y);
                ctx.strokeStyle = '#ef4444';
                ctx.lineWidth = 3;
                if (d.ori === 'horizontal') {{
                    const dw = d.w * scale;
                    ctx.beginPath(); ctx.moveTo(dp.px, dp.py); ctx.lineTo(dp.px + dw, dp.py); ctx.stroke();
                }} else {{
                    const dh = d.w * scale;
                    ctx.beginPath(); ctx.moveTo(dp.px, dp.py); ctx.lineTo(dp.px, dp.py - dh); ctx.stroke();
                }}
            }});
        }}

        function toggleFurniture() {{ showFurniture = !showFurniture; draw(); }}
        function toggleSubRooms() {{ showSubRooms = !showSubRooms; draw(); }}
        function resetView() {{ selectedRoom = null; draw(); }}

        renderList();
        draw();
    </script>
</body>
</html>"""

        with open(filename, "w", encoding="utf-8") as f:
            f.write(html_content)
        print(f"✅ Exported Interactive HTML floor plan viewer: {filename}")


if __name__ == "__main__":
    import sys
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8')
    print("Generating First Floor Building Plan (2D)...")
    building = FirstFloorBuilding(width=15.0, height=12.0)

    building.export_svg("first_floor_plan.svg")
    building.export_matplotlib_png("first_floor_plan.png")
    building.export_interactive_html("first_floor_plan.html")

    print("All 2D First Floor exports created successfully!")
