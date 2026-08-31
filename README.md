# ESPIDEA — Interactive 2D Architectural Drafting & Floor Plan Studio (PyQt6)

A professional High-DPI 2D Architectural Studio and Desktop Application built with Python and **PyQt6**.
Start from a clean slate outer building shell, set custom building boundaries, interactively drag-and-draw rooms with live dimensions, create sub-room partitions, place doors and windows, and save/load your designs.

---

## 🚀 Getting Started

### 1. Launch Desktop Application (Windows)
Double-click `launch.bat` or execute in terminal:
```cmd
launch.bat
```
Alternatively, launch directly via Python:
```bash
py main.py
```

### 2. Export Architectural Vector Assets
Run the asset export tool to generate SVG architectural plans:
```bash
py export_assets.py
```

---

## 📁 Repository Structure
```
2D_ESPIDEA/
├── espidea/                             # Core Architectural Package
│   ├── models/                          # Data Models (Room, SubRoom, Elements)
│   ├── data/                            # Architectural Layout Definitions
│   ├── renderers/                       # High-DPI Canvas & SVG Export Engines
│   └── gui/                             # PyQt6 GUI Application Subsystem
│       ├── pyqt_app.py                  # PyQt6 QMainWindow Controller
│       ├── pyqt_canvas.py               # QWidget Anti-Aliased Vector Canvas
│       ├── pyqt_sidebar.py              # PyQt6 QFrame Sidebar & QTreeWidget
│       └── pyqt_dialogs.py              # Custom Room QDialog
├── main.py                              # Desktop Application Entry Point (PyQt6)
├── export_assets.py                     # Asset Export CLI Tool
├── first_floor_architectural_plan.svg   # Exported Vector Architectural Plan
├── launch.bat                           # Windows 1-Click Studio Launcher
├── .gitignore                           # Git ignore rules
└── README.md                            # Studio Documentation
```
