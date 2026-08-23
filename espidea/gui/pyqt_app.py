"""
PyQt6 Main Window Controller - Walls, Doors & Windows
"""

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QToolBar, QFileDialog, QMessageBox, QStatusBar
)
from PyQt6.QtGui import QAction

from ..data.first_floor import build_floor_data
from ..renderers.svg_exporter import export_svg
from .pyqt_canvas import ArchitecturalCanvas
from .pyqt_sidebar import PyQtSidebar
from ..models.elements import Wall, Door, WindowSegment

class PyQtFloorPlanApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ESPIDEA — 2D Architectural Studio (Walls, Doors & Windows)")
        self.resize(1440, 860)
        self.setMinimumSize(1100, 720)

        # Load Data
        self.walls, self.doors, self.windows, self.furniture = build_floor_data()

        self._build_ui()
        self._connect_signals()

        # Pass data to canvas & sidebar
        self.canvas.set_data(self.walls, self.doors, self.windows, self.furniture)
        self.sidebar.update_metrics(self.canvas.b_width, self.canvas.b_height, self.walls, self.doors, self.windows)
        self.sidebar.populate_tree(self.walls, self.doors, self.windows)

    def _build_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Sidebar
        self.sidebar = PyQtSidebar()
        main_layout.addWidget(self.sidebar)

        # Canvas
        self.canvas = ArchitecturalCanvas(b_width=30.0, b_height=20.0)
        main_layout.addWidget(self.canvas, stretch=1)

        # Toolbar
        toolbar = QToolBar("Navigation Controls")
        toolbar.setStyleSheet("""
            QToolBar {
                background-color: #0f172a;
                border-bottom: 1px solid #334155;
                padding: 4px;
                color: white;
            }
            QToolButton {
                background-color: #0284c7;
                color: white;
                font-weight: bold;
                border-radius: 4px;
                padding: 6px 12px;
                margin: 2px;
            }
            QToolButton:hover {
                background-color: #0369a1;
            }
        """)
        self.addToolBar(toolbar)

        zoom_in_act = QAction(" ➕ Zoom In ", self)
        zoom_in_act.triggered.connect(self.canvas.zoom_in)
        toolbar.addAction(zoom_in_act)

        zoom_out_act = QAction(" ➖ Zoom Out ", self)
        zoom_out_act.triggered.connect(self.canvas.zoom_out)
        toolbar.addAction(zoom_out_act)

        fit_view_act = QAction(" 🔍 Fit View ", self)
        fit_view_act.triggered.connect(self.canvas.fit_view)
        toolbar.addAction(fit_view_act)

        # Status Bar
        self.status_bar = QStatusBar()
        self.status_bar.setStyleSheet("background-color: #0f172a; color: #94a3b8; font-size: 12px;")
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Click any wall, door, or window on the canvas to inspect properties.")

    def _connect_signals(self):
        self.sidebar.layerToggled.connect(self.canvas.set_toggle)
        self.sidebar.exportSvgRequested.connect(self._export_svg)
        self.sidebar.resetViewRequested.connect(self.canvas.reset_view)
        self.sidebar.elementSelected.connect(self._on_element_selected)

        self.canvas.elementSelected.connect(self._on_element_selected)

    def _on_element_selected(self, elem):
        self.canvas.sel_elem = elem
        self.canvas.update()
        if isinstance(elem, Door):
            orient_str = "Horizontal" if elem.orientation == "h" else "Vertical"
            msg = f"Selected: Door @ ({elem.x:.1f}m, {elem.y:.1f}m)  |  Width: {elem.width}m  |  Orientation: {orient_str}"
            self.status_bar.showMessage(msg)
        elif isinstance(elem, WindowSegment):
            orient_str = "Horizontal" if elem.orientation == "h" else "Vertical"
            msg = f"Selected: Window @ ({elem.x:.1f}m, {elem.y:.1f}m)  |  Width: {elem.width}m  |  Orientation: {orient_str}"
            self.status_bar.showMessage(msg)
        elif isinstance(elem, Wall):
            w_type = "Exterior Wall" if elem.wall_type == "exterior" else "Interior Wall"
            msg = f"Selected: {w_type} from ({elem.x1:.1f}m, {elem.y1:.1f}m) to ({elem.x2:.1f}m, {elem.y2:.1f}m)"
            self.status_bar.showMessage(msg)
        else:
            self.status_bar.showMessage("Click any wall, door, or window on the canvas to inspect properties.")

    def _export_svg(self):
        filepath, _ = QFileDialog.getSaveFileName(
            self, "Export Architectural SVG Plan", "first_floor_architectural_plan.svg", "SVG Files (*.svg)"
        )
        if filepath:
            export_svg(filepath, walls=self.walls, doors=self.doors, windows=self.windows, b_width=self.canvas.b_width, b_height=self.canvas.b_height)
            QMessageBox.information(self, "SVG Exported", f"Successfully exported architectural SVG to:\n{filepath}")
