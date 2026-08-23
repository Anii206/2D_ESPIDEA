# 2D ESPIDEA - Architectural Floor Plan GUI & Package

A modular, High-DPI 2D First Floor Building Layout Generator & Desktop GUI application written in Python.

---

## 🌟 Quick Start (Windows)
Double-click `start.bat` or run:
```cmd
start.bat
```
or run directly via Python:
```bash
py main.py
```

---

## 📁 Modular Folder Structure
```
2D_ESPIDEA/
├── espidea/                     # Core Python Architectural Package
│   ├── __init__.py              # Package init & Windows 11 High-DPI awareness
│   ├── models/                  # Architectural Data Models
│   │   ├── room.py              # Room & SubRoom classes
│   │   └── elements.py          # Door, WindowSegment, Furniture classes
│   ├── data/                    # Building Layout Definitions
│   │   └── first_floor.py       # 30x20m First Floor layout builder
│   ├── renderers/               # Drawing & Export Engines
│   │   ├── canvas_renderer.py   # High-DPI Tkinter Canvas renderer
│   │   └── svg_exporter.py      # Vector SVG exporter
│   └── gui/                     # Desktop GUI Subsystem
│       ├── app.py               # Main Tkinter App controller
│       ├── sidebar.py           # Metrics, layer toggles, legend & treeview
│       ├── toolbar.py           # Top navigation toolbar & status bar
│       └── dialogs.py           # Custom Room creation dialog
├── main.py                      # Application entry point
├── generate_floor_plan.py       # Standalone CLI asset generator
├── start.bat                    # Windows 1-click launcher
└── README.md                    # Project documentation
```

---

## 🏛️ Building Layout Specifications (30m x 20m = 480 m²)
- **Front Zone**: Verandah, Double Garage, Laundry & Utility, Grand Entry Foyer, Home Theatre.
- **Left Wing**: Master Bedroom Suite (Ensuite, Walk-in Closet, Sitting Alcove).
- **Centre**: Open-Plan Living & Kitchen (Island, Pantry, Dining Bay).
- **Right Wing**: Bedroom 3 Junior Master (Ensuite, Wardrobe), Bedroom 4 (Wardrobe).
- **Rear Zone**: Home Gym (Shower), Central Corridor & Stair Hub (Stairs, Guest WC), Kids Playroom (Storage, Reading Nook), Rear Terrace (BBQ, Outdoor Lounge).
