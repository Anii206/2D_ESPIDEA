# ESPIDEA — Architectural Floor Plan Studio

A professional High-DPI 2D Architectural Floor Plan Studio and Desktop Application built with Python and Tkinter.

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
│   └── gui/                             # Application GUI Subsystem
├── main.py                              # Desktop Application Entry Point
├── export_assets.py                     # Asset Export CLI Tool
├── first_floor_architectural_plan.svg   # Exported Vector Architectural Plan
├── launch.bat                           # Windows 1-Click Studio Launcher
├── .gitignore                           # Git ignore rules
└── README.md                            # Studio Documentation
```
