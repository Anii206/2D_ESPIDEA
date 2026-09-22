import os
import json
from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QToolBar, QFileDialog, QMessageBox, QStatusBar
)
from PyQt6.QtGui import QAction, QKeySequence

from ..data.first_floor import build_floor_data
from ..renderers.svg_exporter import export_svg
from ..models.room import Room
from ..models.elements import Door, WindowSegment, Furniture
from .pyqt_canvas import ArchitecturalCanvas, CAT_COLORS
from .pyqt_sidebar import PyQtSidebar
from .pyqt_dialogs import (
    PyQtAddRoomDialog, PyQtEditRoomDialog, PyQtBuildingBorderDialog,
    PyQtAddSubRoomDialog, PyQtAddDoorDialog, PyQtAddWindowDialog
)

class PyQtFloorPlanApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ESPIDEA — Architectural Floor Plan Studio (Interactive Builder)")
        self.resize(1440, 860)
        self.setMinimumSize(1100, 720)

        # Build UI layout
        self._build_ui()
        self._connect_signals()

        # Load Saved Layout if available, otherwise blank clean slate
        if os.path.exists("my_building_layout.json"):
            try:
                with open("my_building_layout.json", "r", encoding="utf-8") as f:
                    data = json.load(f)
                self.canvas.b_width = float(data.get("building_width", 160.0))
                self.canvas.b_height = float(data.get("building_height", 100.0))
                self.rooms = [Room.from_dict(r) for r in data.get("rooms", [])]
                self.doors = [Door.from_dict(d) for d in data.get("doors", [])]
                self.windows = [WindowSegment.from_dict(w) for w in data.get("windows", [])]
                self.furniture = [Furniture.from_dict(f) for f in data.get("furniture", [])]
            except Exception:
                self.rooms, self.doors, self.windows, self.furniture = build_floor_data()
        else:
            self.rooms, self.doors, self.windows, self.furniture = build_floor_data()

        # Pass data to canvas & sidebar
        self.canvas.set_data(self.rooms, self.doors, self.windows, self.furniture)
        self._refresh_ui_state()

    def _build_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # Sidebar
        self.sidebar = PyQtSidebar()
        main_layout.addWidget(self.sidebar)

        # Canvas (Default large scale masterplan: 160.0m x 100.0m)
        self.canvas = ArchitecturalCanvas(b_width=160.0, b_height=100.0)
        main_layout.addWidget(self.canvas, stretch=1)

        # Toolbar
        toolbar = QToolBar("Studio Controls")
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

        # Mode Shortcuts on Toolbar
        select_act = QAction(" 👆 Select ", self)
        select_act.triggered.connect(lambda: self._set_mode("select"))
        toolbar.addAction(select_act)

        draw_act = QAction(" ✏️ Draw Room ", self)
        draw_act.triggered.connect(lambda: self._set_mode("draw_room"))
        toolbar.addAction(draw_act)

        border_act = QAction(" 📐 Outer Border ", self)
        border_act.triggered.connect(self._change_building_border)
        toolbar.addAction(border_act)

        add_room_act = QAction(" ➕ Add Room ", self)
        add_room_act.triggered.connect(self._add_room_dialog)
        toolbar.addAction(add_room_act)

        save_act = QAction(" 💾 Save JSON ", self)
        save_act.setShortcut(QKeySequence.StandardKey.Save)
        save_act.triggered.connect(self._save_project)
        toolbar.addAction(save_act)

        open_act = QAction(" 📂 Open JSON ", self)
        open_act.setShortcut(QKeySequence.StandardKey.Open)
        open_act.triggered.connect(self._load_project)
        toolbar.addAction(open_act)

        toolbar.addSeparator()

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
        self.status_bar.showMessage("Click 'Draw Room' to drag-and-draw rooms on the canvas, or 'Outer Border' to set building size.")

    def _connect_signals(self):
        # Sidebar Signals
        self.sidebar.layerToggled.connect(self.canvas.set_toggle)
        self.sidebar.toolModeChanged.connect(self.canvas.set_tool_mode)
        self.sidebar.categoryChanged.connect(self._on_category_changed)
        self.sidebar.snapChanged.connect(self.canvas.set_snap_grid)
        self.sidebar.buildingSizeRequested.connect(self._change_building_border)
        self.sidebar.buildingSizeChanged.connect(self._on_sidebar_building_size_changed)
        self.sidebar.addRoomRequested.connect(self._add_room_dialog)
        self.sidebar.editRoomRequested.connect(self._edit_selected_room)
        self.sidebar.deleteRoomRequested.connect(self.canvas.delete_selected)
        self.sidebar.saveProjectRequested.connect(self._save_project)
        self.sidebar.loadProjectRequested.connect(self._load_project)
        self.sidebar.exportSvgRequested.connect(self._export_svg)
        self.sidebar.resetViewRequested.connect(self.canvas.reset_view)
        self.sidebar.roomSelected.connect(self._on_sidebar_room_selected)

        # Canvas Signals
        self.canvas.roomSelected.connect(self._on_canvas_room_selected)
        self.canvas.roomCreated.connect(self._on_canvas_room_created)
        self.canvas.roomModified.connect(self._on_canvas_room_modified)
        self.canvas.roomModifiedDone.connect(self._on_canvas_room_modified_done)
        self.canvas.buildingResized.connect(self._on_canvas_building_resized)
        self.canvas.statusMessage.connect(self.status_bar.showMessage)

    def _set_mode(self, mode):
        self.canvas.set_tool_mode(mode)
        # Update sidebar radio
        for btn in self.sidebar.mode_group.buttons():
            if (mode == "select" and "Select" in btn.text()) or \
               (mode == "draw_room" and "Draw Room" in btn.text()):
                btn.setChecked(True)
                break

    def _on_category_changed(self, cat):
        self.canvas.active_category = cat
        color, _ = CAT_COLORS.get(cat, ("#f8fafc", "#1e3a8a"))
        self.canvas.active_color = color

    def _refresh_ui_state(self):
        self.sidebar.update_metrics(self.canvas.b_width, self.canvas.b_height, self.rooms)
        self.sidebar.populate_tree(self.rooms)

    def _on_canvas_building_resized(self, w, h):
        self.sidebar.update_metrics(w, h, self.rooms)

    def _on_sidebar_building_size_changed(self, w, h):
        self.canvas.set_building_size(w, h, auto_fit=False)
        self.sidebar.update_metrics(w, h, self.rooms)

    def _on_canvas_room_selected(self, room):
        if room:
            sqft = round(room.area * 10.7639, 1)
            msg = f"Selected: {room.name}  |  Position: ({room.x:.1f}m, {room.y:.1f}m)  |  Size: {room.width:.1f}m x {room.height:.1f}m  |  Area: {room.area} m² ({sqft} sq ft)  |  Category: {room.category}"
            self.status_bar.showMessage(msg)
            # Sync sidebar tree selection without emitting recursive signals
            if room in self.rooms:
                idx = self.rooms.index(room)
                self.sidebar.tree.blockSignals(True)
                item = self.sidebar.tree.topLevelItem(idx)
                if item:
                    self.sidebar.tree.setCurrentItem(item)
                self.sidebar.tree.blockSignals(False)
        else:
            self.status_bar.showMessage("Clean Canvas Ready. Drag to draw rooms, or click 'Outer Border' to configure building size.")

    def _on_canvas_room_created(self, room):
        self._refresh_ui_state()
        self._on_canvas_room_selected(room)

    def _on_canvas_room_modified(self, room):
        # Ultra-smooth live metric update during drag (does not rebuild tree mid-drag)
        self.sidebar.update_metrics(self.canvas.b_width, self.canvas.b_height, self.rooms)
        if room:
            sqft = round(room.area * 10.7639, 1)
            msg = f"Selected: {room.name}  |  Position: ({room.x:.1f}m, {room.y:.1f}m)  |  Size: {room.width:.1f}m x {room.height:.1f}m  |  Area: {room.area} m² ({sqft} sq ft)  |  Category: {room.category}"
            self.status_bar.showMessage(msg)

    def _on_canvas_room_modified_done(self, room):
        # Refresh tree only when drag/resize is finished
        self._refresh_ui_state()
        if room:
            self._on_canvas_room_selected(room)

    def _on_sidebar_room_selected(self, idx):
        if 0 <= idx < len(self.rooms):
            room = self.rooms[idx]
            self.canvas.sel_room = room
            self.canvas.update()
            self._on_canvas_room_selected(room)

    def _change_building_border(self):
        dialog = PyQtBuildingBorderDialog(self.canvas.b_width, self.canvas.b_height, self)
        if dialog.exec() == PyQtBuildingBorderDialog.DialogCode.Accepted:
            self.canvas.set_building_size(dialog.new_w, dialog.new_h)
            self._refresh_ui_state()
            QMessageBox.information(self, "Building Border Updated",
                                    f"Building footprint resized to {dialog.new_w:.1f}m wide x {dialog.new_h:.1f}m deep ({dialog.new_w*dialog.new_h:,.0f} m²).")

    def _add_room_dialog(self):
        dialog = PyQtAddRoomDialog(self, default_w=min(self.canvas.b_width, 6.0), default_h=min(self.canvas.b_height, 5.0))
        if dialog.exec() == PyQtAddRoomDialog.DialogCode.Accepted and dialog.created_room:
            self.rooms.append(dialog.created_room)
            self.canvas.sel_room = dialog.created_room
            self.canvas.update()
            self._refresh_ui_state()
            self._on_canvas_room_selected(dialog.created_room)

    def _edit_selected_room(self):
        if self.canvas.sel_room:
            dialog = PyQtEditRoomDialog(self.canvas.sel_room, self)
            if dialog.exec() == PyQtEditRoomDialog.DialogCode.Accepted:
                self.canvas.update()
                self._refresh_ui_state()
                self._on_canvas_room_selected(self.canvas.sel_room)
        else:
            QMessageBox.information(self, "No Room Selected", "Please select a room on the canvas or room list to edit.")

    def _save_project(self):
        filepath, _ = QFileDialog.getSaveFileName(
            self, "Save Architectural Project", "my_building_layout.json", "JSON Files (*.json)"
        )
        if filepath:
            data = {
                "building_width": self.canvas.b_width,
                "building_height": self.canvas.b_height,
                "rooms": [r.to_dict() for r in self.rooms],
                "doors": [d.to_dict() for d in self.doors],
                "windows": [w.to_dict() for w in self.windows],
                "furniture": [f.to_dict() for f in self.furniture],
            }
            with open(filepath, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
            QMessageBox.information(self, "Project Saved", f"Successfully saved architectural layout to:\n{filepath}")

    def _load_project(self):
        filepath, _ = QFileDialog.getOpenFileName(
            self, "Open Architectural Project", "", "JSON Files (*.json)"
        )
        if filepath:
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    data = json.load(f)

                self.canvas.b_width = float(data.get("building_width", 40.0))
                self.canvas.b_height = float(data.get("building_height", 30.0))
                self.rooms = [Room.from_dict(r) for r in data.get("rooms", [])]
                self.doors = [Door.from_dict(d) for d in data.get("doors", [])]
                self.windows = [WindowSegment.from_dict(w) for w in data.get("windows", [])]
                self.furniture = [Furniture.from_dict(f) for f in data.get("furniture", [])]

                self.canvas.set_data(self.rooms, self.doors, self.windows, self.furniture)
                self.canvas.fit_view()
                self._refresh_ui_state()
                QMessageBox.information(self, "Project Loaded", f"Loaded project with {len(self.rooms)} rooms.")
            except Exception as e:
                QMessageBox.critical(self, "Load Error", f"Failed to load project file:\n{str(e)}")

    def _export_svg(self):
        filepath, _ = QFileDialog.getSaveFileName(
            self, "Export Architectural SVG Plan", "custom_architectural_plan.svg", "SVG Files (*.svg)"
        )
        if filepath:
            export_svg(filepath, self.rooms, self.canvas.b_width, self.canvas.b_height)
            QMessageBox.information(self, "SVG Exported", f"Successfully exported architectural SVG to:\n{filepath}")
