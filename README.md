# 2D ESPIDEA - First Floor Architectural Building Generator & GUI

A 2D First Floor Building Layout Generator & Interactive Desktop GUI built in Python.

## 🌟 Quick Start (Windows)
Double-click `start.bat` or run in terminal:
```cmd
start.bat
```

---

## 🚀 Features
- **Native Python Desktop GUI (`floor_plan_gui.py`)**: Built with standard Python `tkinter` (no browser required).
- **Rooms & Nested Sub-Rooms Architecture**:
  - **Master Bedroom Suite**: Includes Master Ensuite Bathroom & Walk-in Closet.
  - **Bedroom 2 (Guest Suite)**: Includes Attached Bathroom.
  - **Living Room & Reception**: Includes Entrance Foyer & Front Covered Balcony.
  - **Kitchen & Dining Zone**: Includes Pantry & Utility Room.
  - **Study & Home Office**: Includes Archive / Storage Room.
  - **Central Hallway & Staircase**: Includes Guest Powder Room.
- **Interactive Controls**:
  - Zoom in/out, pan around 2D building canvas.
  - Click any room to highlight and inspect area (m² / sq ft) & dimensions.
  - Toggle Furniture, Sub-Rooms, Grid Lines, Room Labels & Dimensions.
  - Add custom rooms dynamically.
  - Export vector plans to **SVG**.

---

## 🛠️ Repository Structure
- `start.bat` - Windows 1-click launcher script.
- `floor_plan_gui.py` - Desktop GUI application.
- `generate_floor_plan.py` - Floor plan builder & SVG exporter.
- `first_floor_plan.svg` - Vector architectural plan output.
