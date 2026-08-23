"""
PyQt6 Main Window Controller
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
from .pyqt_dialogs import PyQtAddRoomDialog

class PyQtFloorPlanApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ESPIDEA — 2D Architectural Floor Plan Studio (PyQt6)")
        self.resize(1440, 860)
        self.setMinimumSize(1100, 720)

        # Load Data
        self.rooms, self.doors, self.windows, self.furniture = build_floor_data()

        self._build_ui()
        self._connect_signals()

        # Pass data to canvas & sidebar
        self.canvas.set_data(self.rooms, self.doors, self.windows, self.furniture)
        self.sidebar.update_metrics(self.canvas.b_width, self.canvas.b_height, self.rooms)
        self.sidebar.populate_tree(self.rooms)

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
        self.status_bar.showMessage("Click any room on the canvas to inspect dimensions & square footage.")

    def _connect_signals(self):
        self.sidebar.layerToggled.connect(self.canvas.set_toggle)
        self.sidebar.addRoomRequested.connect(self._add_room_dialog)
        self.sidebar.exportSvgRequested.connect(self._export_svg)
        self.sidebar.resetViewRequested.connect(self.canvas.reset_view)
        self.sidebar.roomSelected.connect(self._on_sidebar_room_selected)

        self.canvas.roomSelected.connect(self._on_canvas_room_selected)

    def _on_canvas_room_selected(self, room):
        if room:
            sqft = round(room.area * 10.7639, 1)
            msg = f"Selected: {room.name}  |  Dimensions: {room.width}m x {room.height}m  |  Area: {room.area} m² ({sqft} sq ft)  |  Category: {room.category}"
            self.status_bar.showMessage(msg)
        else:
            self.status_bar.showMessage("Click any room on the canvas to inspect dimensions & square footage.")

    def _on_sidebar_room_selected(self, idx):
        if 0 <= idx < len(self.rooms):
            room = self.rooms[idx]
            self.canvas.sel_room = room
            self.canvas.update()
            self._on_canvas_room_selected(room)

    def _add_room_dialog(self):
        dialog = PyQtAddRoomDialog(self)
        if dialog.exec() == PyQtAddRoomDialog.DialogCode.Accepted and dialog.created_room:
            self.rooms.append(dialog.created_room)
            self.canvas.set_data(self.rooms, self.doors, self.windows, self.furniture)
            self.sidebar.update_metrics(self.canvas.b_width, self.canvas.b_height, self.rooms)
            self.sidebar.populate_tree(self.rooms)
            QMessageBox.information(self, "Room Added", f"Added '{dialog.created_room.name}' to the floor plan.")

    def _export_svg(self):
        filepath, _ = QFileDialog.getSaveFileName(
            self, "Export Architectural SVG Plan", "first_floor_architectural_plan.svg", "SVG Files (*.svg)"
        )
        if filepath:
            export_svg(filepath, self.rooms, self.canvas.b_width, self.canvas.b_height)
            QMessageBox.information(self, "SVG Exported", f"Successfully exported architectural SVG to:\n{filepath}")
