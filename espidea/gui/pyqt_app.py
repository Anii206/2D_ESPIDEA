"""
PyQt6 Main Window Controller for ESPIDEA Studio
Integrates Canvas, Sidebar, Properties Inspector, Undo/Redo Engine, 60s Autosave, JSON I/O, and Validation.
"""

import os
import time
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QHBoxLayout, QToolBar, QFileDialog, QMessageBox, QStatusBar
)
from PyQt6.QtGui import QAction, QKeySequence

from ..data.first_floor import build_floor_data, CAMPUS_WIDTH, CAMPUS_HEIGHT
from ..renderers.svg_exporter import export_svg
from ..models.room import Room, Corridor, ROOM_TYPES, CAT_COLORS, generate_unique_room_id
from ..models.elements import Door, WindowSegment, Furniture, Wall, generate_unique_door_id
from ..io import export_json, load_json, validate_floor_plan
from ..simulation import (
    build_wall_segments, calculate_rssi, estimate_position,
    build_walkable_grid, astar, distance
)
from .pyqt_canvas import ArchitecturalCanvas
from .pyqt_sidebar import PyQtSidebar
from .pyqt_simulation_panel import PyQtSimulationPanel
from .pyqt_properties import PyQtPropertiesPanel
from .undo_manager import UndoManager
from .pyqt_dialogs import (
    PyQtAddRoomDialog, PyQtEditRoomDialog, PyQtBuildingBorderDialog,
    PyQtAddSubRoomDialog, PyQtAddDoorDialog, PyQtAddWindowDialog
)


class PyQtFloorPlanApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ESPIDEA — Architectural Floor Plan & BLE Indoor Positioning Studio")
        self.resize(1480, 900)
        self.setMinimumSize(1150, 750)

        # Undo / Redo Manager
        self.undo_mgr = UndoManager()

        # Simulation Mode Engine State
        self.sim_n = 2.5
        self.sim_sigma = 3.0
        self.sim_wall_loss = 4.0
        self.sim_prev_est = None
        self.sim_error_history = []
        self.sim_wall_segments = []
        self.sim_grid = None
        self.sim_nav_dest_room = None
        self.sim_nav_route = []
        self.sim_route_dist = None

        self.sim_timer = QTimer(self)
        self.sim_timer.setInterval(200)  # 200 ms non-blocking GUI loop
        self.sim_timer.timeout.connect(self._sim_tick)

        # Build UI layout
        self._build_ui()
        self._connect_signals()

        self.corridors = []
        self.walls = []

        # Load Saved Layout if available, otherwise blank clean slate
        if os.path.exists("my_building_layout.json"):
            try:
                self._load_from_path("my_building_layout.json", is_initial=True)
            except Exception:
                self._load_blank_defaults()
        else:
            self._load_blank_defaults()

        self.canvas.set_data(self.rooms, self.doors, self.windows, self.furniture, self.corridors)
        self._record_undo_state()
        self._refresh_ui_state()

        # Setup 60-Second Autosave Timer
        self.autosave_timer = QTimer(self)
        self.autosave_timer.setInterval(60000)  # 60 seconds
        self.autosave_timer.timeout.connect(self._autosave_tick)
        self.autosave_timer.start()

    def _load_blank_defaults(self):
        self.canvas.b_width = float(CAMPUS_WIDTH)
        self.canvas.b_height = float(CAMPUS_HEIGHT)
        self.rooms, self.doors, self.windows, self.furniture = build_floor_data()
        self.corridors = []
        self.walls = []

    def _record_undo_state(self):
        self.undo_mgr.push_state(
            self.rooms, self.corridors, self.doors, self.walls,
            self.windows, self.furniture, self.canvas.b_width, self.canvas.b_height
        )

    def _undo(self):
        restored = self.undo_mgr.undo(
            self.rooms, self.corridors, self.doors, self.walls,
            self.windows, self.furniture, self.canvas.b_width, self.canvas.b_height
        )
        if restored:
            self._apply_restored_state(restored)
            self.status_bar.showMessage("Undo action applied.")

    def _redo(self):
        restored = self.undo_mgr.redo(
            self.rooms, self.corridors, self.doors, self.walls,
            self.windows, self.furniture, self.canvas.b_width, self.canvas.b_height
        )
        if restored:
            self._apply_restored_state(restored)
            self.status_bar.showMessage("Redo action applied.")

    def _apply_restored_state(self, restored):
        self.canvas.b_width = restored["width"]
        self.canvas.b_height = restored["depth"]
        self.rooms = restored["rooms"]
        self.corridors = restored["corridors"]
        self.doors = restored["doors"]
        self.walls = restored["walls"]
        self.windows = restored["windows"]
        self.furniture = restored["furniture"]
        self.canvas.set_data(self.rooms, self.doors, self.windows, self.furniture, self.corridors)
        self._refresh_ui_state()

    def _autosave_tick(self):
        """Autosaves layout to backup file every 60 seconds."""
        backup_file = "my_building_layout_backup.json"
        try:
            export_json(
                backup_file,
                rooms=self.rooms,
                corridors=self.corridors,
                doors=self.doors,
                walls=self.walls,
                windows=self.windows,
                furniture=self.furniture,
                width=self.canvas.b_width,
                depth=self.canvas.b_height
            )
            timestamp = time.strftime("%H:%M:%S")
            self.status_bar.showMessage(f"💾 Autosaved to backup at {timestamp}", 4000)
        except Exception:
            pass

    def _build_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # 1. Left Sidebar (Editing Mode)
        self.sidebar = PyQtSidebar()
        main_layout.addWidget(self.sidebar)

        # 1b. Left Simulation Panel (Simulation Mode - initially hidden)
        self.sim_panel = PyQtSimulationPanel()
        self.sim_panel.hide()
        main_layout.addWidget(self.sim_panel)

        # 2. Central Architectural Canvas
        self.canvas = ArchitecturalCanvas(b_width=120.0, b_height=90.0)
        main_layout.addWidget(self.canvas, stretch=1)

        # 3. Right Properties Panel
        self.props_panel = PyQtPropertiesPanel()
        main_layout.addWidget(self.props_panel)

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
                padding: 5px 11px;
                margin: 2px;
                font-size: 11px;
            }
            QToolButton:hover {
                background-color: #0369a1;
            }
            QToolButton:checked {
                background-color: #059669;
                border: 1px solid #34d399;
            }
            QToolButton:disabled {
                background-color: #334155;
                color: #64748b;
            }
        """)
        self.addToolBar(toolbar)

        # Undo / Redo Actions
        self.undo_act = QAction(" ↩️ Undo ", self)
        self.undo_act.setShortcut(QKeySequence.StandardKey.Undo)
        self.undo_act.triggered.connect(self._undo)
        toolbar.addAction(self.undo_act)

        self.redo_act = QAction(" ↪️ Redo ", self)
        self.redo_act.setShortcut(QKeySequence.StandardKey.Redo)
        self.redo_act.triggered.connect(self._redo)
        toolbar.addAction(self.redo_act)

        toolbar.addSeparator()

        # Mode Shortcuts on Toolbar
        self.select_act = QAction(" 👆 Select ", self)
        self.select_act.triggered.connect(lambda: self._set_mode("select"))
        toolbar.addAction(self.select_act)

        self.draw_act = QAction(" ✏️ Draw Room ", self)
        self.draw_act.triggered.connect(lambda: self._set_mode("draw_room"))
        toolbar.addAction(self.draw_act)

        self.corridor_act = QAction(" 🚶 Draw Corridor ", self)
        self.corridor_act.triggered.connect(lambda: self._set_mode("draw_corridor"))
        toolbar.addAction(self.corridor_act)

        self.door_act = QAction(" 🚪 Place Door ", self)
        self.door_act.triggered.connect(lambda: self._set_mode("door"))
        toolbar.addAction(self.door_act)

        self.border_act = QAction(" 📐 Outer Border ", self)
        self.border_act.triggered.connect(self._change_building_border)
        toolbar.addAction(self.border_act)

        self.add_room_act = QAction(" ➕ Add Room ", self)
        self.add_room_act.triggered.connect(self._add_room_dialog)
        toolbar.addAction(self.add_room_act)

        toolbar.addSeparator()

        # Simulation Mode Toggle Action
        self.sim_act = QAction(" 📡 Simulate ", self)
        self.sim_act.setCheckable(True)
        self.sim_act.setChecked(False)
        self.sim_act.toggled.connect(self._toggle_simulation_mode)
        toolbar.addAction(self.sim_act)

        toolbar.addSeparator()

        save_act = QAction(" 💾 Save JSON ", self)
        save_act.setShortcut(QKeySequence.StandardKey.Save)
        save_act.triggered.connect(self._save_project)
        toolbar.addAction(save_act)

        open_act = QAction(" 📂 Open JSON ", self)
        open_act.setShortcut(QKeySequence.StandardKey.Open)
        open_act.triggered.connect(self._load_project)
        toolbar.addAction(open_act)

        self.validate_act = QAction(" 🛡️ Validate Plan ", self)
        self.validate_act.triggered.connect(self._validate_floor_plan)
        toolbar.addAction(self.validate_act)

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
        self.status_bar.setStyleSheet("background-color: #0f172a; color: #94a3b8; font-size: 11px;")
        self.setStatusBar(self.status_bar)
        self.status_bar.showMessage("Ready. Select tool to draw rooms/corridors or place BLE beacon doors.")

    def _connect_signals(self):
        # Sidebar Signals
        self.sidebar.layerToggled.connect(self.canvas.set_toggle)
        self.sidebar.toolModeChanged.connect(self.canvas.set_tool_mode)
        self.sidebar.categoryChanged.connect(self._on_category_changed)
        self.sidebar.snapChanged.connect(self.canvas.set_snap_grid)
        self.sidebar.buildingSizeRequested.connect(self._change_building_border)
        self.sidebar.buildingSizeChanged.connect(self._on_sidebar_building_size_changed)
        self.sidebar.addRoomRequested.connect(self._add_room_dialog)
        self.sidebar.addDoorRequested.connect(self._add_door_dialog)
        self.sidebar.editRoomRequested.connect(self._edit_selected_item)
        self.sidebar.deleteRoomRequested.connect(self.canvas.delete_selected)
        self.sidebar.saveProjectRequested.connect(self._save_project)
        self.sidebar.loadProjectRequested.connect(self._load_project)
        self.sidebar.validateRequested.connect(self._validate_floor_plan)
        self.sidebar.exportSvgRequested.connect(self._export_svg)
        self.sidebar.resetViewRequested.connect(self.canvas.reset_view)
        self.sidebar.roomSelected.connect(self._on_sidebar_item_selected)

        # Simulation Panel Signals
        self.sim_panel.paramsChanged.connect(self._on_sim_params_changed)
        self.sim_panel.showRangeToggled.connect(self._on_sim_range_toggled)
        self.sim_panel.routeRequested.connect(self._on_sim_route_requested)
        self.sim_panel.routeCleared.connect(self._on_sim_route_cleared)
        self.sim_panel.statsResetRequested.connect(self._on_sim_stats_reset)
        self.canvas.phoneMoved.connect(self._on_phone_moved)

        # Canvas Signals
        self.canvas.roomSelected.connect(self._on_canvas_item_selected)
        self.canvas.selectionChanged.connect(self._on_canvas_selection_changed)
        self.canvas.roomCreated.connect(self._on_canvas_room_created)
        self.canvas.roomModified.connect(self._on_canvas_room_modified)
        self.canvas.roomModifiedDone.connect(self._on_canvas_room_modified_done)
        self.canvas.buildingResized.connect(self._on_canvas_building_resized)
        self.canvas.statusMessage.connect(self.status_bar.showMessage)
        self.canvas.stateChanged.connect(self._record_undo_state)

        # Properties Panel Signals
        self.props_panel.propertyChanged.connect(self._on_property_panel_changed)
        self.props_panel.doorAdded.connect(self._on_props_door_added)
        self.props_panel.doorDeleted.connect(self._on_props_door_deleted)

    def _set_mode(self, mode):
        self.canvas.set_tool_mode(mode)
        for btn in self.sidebar.mode_group.buttons():
            if (mode == "select" and "Select" in btn.text()) or \
               (mode == "draw_room" and "Draw Room" in btn.text()) or \
               (mode == "draw_corridor" and "Corridor" in btn.text()) or \
               (mode == "door" and "Door" in btn.text()):
                btn.setChecked(True)
                break

    def _on_category_changed(self, cat):
        self.canvas.active_category = cat
        color, _ = CAT_COLORS.get(cat, ("#eff6ff", "#2563eb"))
        self.canvas.active_color = color

    def _refresh_ui_state(self):
        self.sidebar.update_metrics(self.canvas.b_width, self.canvas.b_height, self.rooms, self.corridors, self.doors)
        self.sidebar.populate_tree(self.rooms, self.corridors, self.doors)
        self.props_panel.set_context(self.rooms, self.doors)

    def _on_canvas_building_resized(self, w, h):
        self.sidebar.update_metrics(w, h, self.rooms, self.corridors, self.doors)

    def _on_sidebar_building_size_changed(self, w, h):
        self.canvas.set_building_size(w, h, auto_fit=False)
        self.sidebar.update_metrics(w, h, self.rooms, self.corridors, self.doors)
        self._record_undo_state()

    def _on_canvas_item_selected(self, item):
        self.props_panel.set_context(self.rooms, self.doors)
        self.props_panel.set_item(item)

        if item:
            rid = getattr(item, "id", "")
            cat = getattr(item, "category", "Room")
            area = getattr(item, "area", 0.0)
            sqft = round(area * 10.7639, 1)
            msg = f"Selected: [{rid}] {item.name} | Pos: ({item.x:.1f}m, {item.y:.1f}m) | Size: {item.width:.1f}m x {item.height:.1f}m | Area: {area} m² ({sqft} sq ft) | Type: {cat}"
            if getattr(item, "is_oversized", False):
                msg += " | ⚠️ Warning: Side > 20m"
            self.status_bar.showMessage(msg)
        else:
            self.status_bar.showMessage("Canvas Ready. Draw rooms/corridors or place BLE beacon doors.")

    def _on_canvas_selection_changed(self, items):
        if len(items) > 1:
            self.status_bar.showMessage(f"Multi-selection: {len(items)} items selected. Drag or use arrow keys to move.")

    def _on_property_panel_changed(self, item):
        self.canvas.update()
        self._refresh_ui_state()
        self._record_undo_state()

    def _on_props_door_added(self, door):
        self.doors.append(door)
        self.canvas.update()
        self._refresh_ui_state()
        self._record_undo_state()
        self.status_bar.showMessage(f"Added Door [{door.id}] on {door.side.upper()} wall of Room {door.room_id}")

    def _on_props_door_deleted(self, door):
        if door in self.doors:
            self.doors.remove(door)
            self.canvas.update()
            self._refresh_ui_state()
            self._record_undo_state()
            self.status_bar.showMessage(f"Removed Door [{door.id}]")

    def _on_canvas_room_created(self, room):
        self._record_undo_state()
        self._refresh_ui_state()
        self._on_canvas_item_selected(room)

    def _on_canvas_room_modified(self, room):
        self.sidebar.update_metrics(self.canvas.b_width, self.canvas.b_height, self.rooms, self.corridors, self.doors)
        if room:
            self.props_panel.set_item(room)

    def _on_canvas_room_modified_done(self, room):
        self._record_undo_state()
        self._refresh_ui_state()
        if room:
            self._on_canvas_item_selected(room)

    def _on_sidebar_item_selected(self, idx, itype):
        if itype == "room" and 0 <= idx < len(self.rooms):
            item = self.rooms[idx]
        elif itype == "corridor" and 0 <= idx < len(self.corridors):
            item = self.corridors[idx]
        else:
            item = None

        if item:
            self.canvas.sel_room = item
            self.canvas.selected_items = [item]
            self.canvas.update()
            self._on_canvas_item_selected(item)

    def _change_building_border(self):
        dialog = PyQtBuildingBorderDialog(self.canvas.b_width, self.canvas.b_height, self)
        if dialog.exec() == PyQtBuildingBorderDialog.DialogCode.Accepted:
            self.canvas.set_building_size(dialog.new_w, dialog.new_h)
            self._record_undo_state()
            self._refresh_ui_state()
            QMessageBox.information(self, "Building Footprint Updated",
                                    f"Footprint resized to {dialog.new_w:.1f}m x {dialog.new_h:.1f}m ({dialog.new_w*dialog.new_h:,.0f} m²).")

    def _add_room_dialog(self):
        dialog = PyQtAddRoomDialog(
            self,
            existing_rooms=self.rooms,
            default_w=min(self.canvas.b_width, 10.0),
            default_h=min(self.canvas.b_height, 8.0),
            initial_category=self.canvas.active_category
        )
        if dialog.exec() == PyQtAddRoomDialog.DialogCode.Accepted and dialog.created_room:
            self.rooms.append(dialog.created_room)
            self.canvas.sel_room = dialog.created_room
            self.canvas.selected_items = [dialog.created_room]
            self.canvas.update()
            self._record_undo_state()
            self._refresh_ui_state()
            self._on_canvas_item_selected(dialog.created_room)

    def _add_door_dialog(self):
        dialog = PyQtAddDoorDialog(rooms=self.rooms, existing_doors=self.doors, parent=self)
        if dialog.exec() == PyQtAddDoorDialog.DialogCode.Accepted and dialog.created_door:
            self.doors.append(dialog.created_door)
            self.canvas.update()
            self._record_undo_state()
            self._refresh_ui_state()
            self.status_bar.showMessage(f"Placed Door [{dialog.created_door.id}] for Room {dialog.created_door.room_id or 'Corridor'}")

    def _edit_selected_item(self):
        if self.canvas.sel_room and isinstance(self.canvas.sel_room, Room):
            dialog = PyQtEditRoomDialog(self.canvas.sel_room, self.rooms, self)
            if dialog.exec() == PyQtEditRoomDialog.DialogCode.Accepted:
                self.canvas.update()
                self._record_undo_state()
                self._refresh_ui_state()
                self._on_canvas_item_selected(self.canvas.sel_room)
        elif self.canvas.sel_room:
            QMessageBox.information(self, "Item Info", f"Selected item: {self.canvas.sel_room.name}")
        else:
            QMessageBox.information(self, "No Room Selected", "Please select a room to edit.")

    def _validate_floor_plan(self):
        res = validate_floor_plan(
            self.rooms, self.corridors, self.doors,
            width=self.canvas.b_width, depth=self.canvas.b_height
        )

        if res.is_valid and not res.warnings:
            QMessageBox.information(self, "Floor Plan Validation PASSED", res.summary_text())
        elif res.is_valid:
            QMessageBox.warning(self, "Validation Completed with Warnings", res.summary_text())
        else:
            QMessageBox.critical(self, "Validation Issues Detected", res.summary_text())

    def _save_project(self):
        filepath, _ = QFileDialog.getSaveFileName(
            self, "Save Architectural Project", "my_building_layout.json", "JSON Files (*.json)"
        )
        if filepath:
            export_json(
                filepath,
                rooms=self.rooms,
                corridors=self.corridors,
                doors=self.doors,
                walls=self.walls,
                windows=self.windows,
                furniture=self.furniture,
                width=self.canvas.b_width,
                depth=self.canvas.b_height
            )
            QMessageBox.information(self, "Project Saved", f"Successfully saved clean floor plan schema to:\n{filepath}")

    def _load_from_path(self, filepath, is_initial=False):
        data = load_json(filepath)

        self.canvas.b_width = float(data["width"])
        self.canvas.b_height = float(data["depth"])
        self.rooms = data["rooms"]
        self.corridors = data["corridors"]
        self.doors = data["doors"]
        self.walls = data["walls"]
        self.windows = data["windows"]
        self.furniture = data["furniture"]

        self.canvas.set_data(self.rooms, self.doors, self.windows, self.furniture, self.corridors)
        self.canvas.fit_view()
        self._refresh_ui_state()

    def _load_project(self):
        filepath, _ = QFileDialog.getOpenFileName(
            self, "Open Architectural Project", "", "JSON Files (*.json)"
        )
        if filepath:
            try:
                self._load_from_path(filepath)
                self.undo_mgr.clear() if hasattr(self.undo_mgr, 'clear') else None
                self._record_undo_state()
                QMessageBox.information(self, "Project Loaded", f"Loaded layout with {len(self.rooms)} rooms, {len(self.corridors)} corridors, {len(self.doors)} doors.")
            except Exception as e:
                QMessageBox.critical(self, "Load Error", f"Failed to load project file:\n{str(e)}")

    def _export_svg(self):
        filepath, _ = QFileDialog.getSaveFileName(
            self, "Export Architectural SVG Plan", "custom_architectural_plan.svg", "SVG Files (*.svg)"
        )
        if filepath:
            export_svg(filepath, self.rooms, self.canvas.b_width, self.canvas.b_height, corridors=self.corridors, doors=self.doors)
            QMessageBox.information(self, "SVG Exported", f"Successfully exported architectural SVG to:\n{filepath}")

    # =========================================================================
    # SIMULATION MODE ENGINE & TELEMETRY
    # =========================================================================

    def _toggle_simulation_mode(self, enabled):
        if enabled:
            # 1. Switch sidebar to sim_panel
            self.sidebar.hide()
            self.sim_panel.show()
            self.props_panel.hide()

            # 2. Populate destinations & precompute data from in-memory map
            self.sim_panel.populate_destinations(self.rooms)
            self.sim_wall_segments = build_wall_segments(self.rooms, self.corridors)
            self.sim_grid = build_walkable_grid(self.rooms, self.canvas.b_width, self.canvas.b_height, cell_size=1.0)
            self.sim_prev_est = None
            self.sim_error_history.clear()
            self.sim_nav_dest_room = None
            self.sim_nav_route = []
            self.sim_route_dist = None

            # 3. Disable editing toolbar actions
            self._set_editing_tools_enabled(False)

            # 4. Canvas mode
            self.canvas.set_sim_mode(True)

            # 5. Start 200ms simulation timer
            self.sim_timer.start(200)
            self._sim_tick()
            self.status_bar.showMessage("📡 SIMULATION MODE ACTIVE — Drag virtual phone with mouse or walk with Arrow keys (Shift=Fast).")
        else:
            # 1. Stop simulation timer
            self.sim_timer.stop()

            # 2. Switch back to sidebar & properties panel
            self.sim_panel.hide()
            self.sidebar.show()
            self.props_panel.show()

            # 3. Enable editing toolbar actions
            self._set_editing_tools_enabled(True)

            # 4. Canvas mode
            self.canvas.set_sim_mode(False)
            self._refresh_ui_state()
            self.status_bar.showMessage("Editing Mode restored. Select tool to draw rooms/corridors or place doors.")

    def _set_editing_tools_enabled(self, enabled):
        for act in [self.undo_act, self.redo_act, self.select_act, self.draw_act,
                    self.corridor_act, self.door_act, self.border_act, self.add_room_act,
                    self.validate_act]:
            act.setEnabled(enabled)

    def _on_sim_params_changed(self, n, sigma, wall_loss):
        self.sim_n = n
        self.sim_sigma = sigma
        self.sim_wall_loss = wall_loss
        self.sim_error_history.clear()  # Reset error stats per spec
        r = 10.0 ** ((-59.0 + 90.0) / (10.0 * self.sim_n))
        self.canvas.beacon_range_radius = r
        if self.canvas.sim_mode:
            self._sim_tick()

    def _on_sim_range_toggled(self, enabled):
        self.canvas.show_beacon_range = enabled
        self.canvas.update()

    def _on_sim_route_requested(self, dest_room):
        self.sim_nav_dest_room = dest_room
        if self.canvas.sim_mode:
            self._sim_tick()

    def _on_sim_route_cleared(self):
        self.sim_nav_dest_room = None
        self.sim_nav_route = []
        self.sim_route_dist = None
        self.canvas.set_simulation_telemetry(
            self.canvas.phone_pos, self.sim_prev_est,
            nav_route=[], dest_room=None
        )

    def _on_sim_stats_reset(self):
        self.sim_error_history.clear()
        if self.canvas.sim_mode:
            self._sim_tick()

    def _on_phone_moved(self, x, y):
        if self.canvas.sim_mode:
            self._sim_tick()

    def _find_nearest_zone(self, phone_pos):
        px, py = phone_pos
        # 1. Inside any room
        for r in self.rooms:
            if r.x <= px <= r.x + r.width and r.y <= py <= r.y + r.height:
                rid = getattr(r, "id", "")
                return f"Inside [{rid}] {r.name}" if rid else f"Inside {r.name}"

        # 2. Inside any corridor
        for c in self.corridors:
            if c.x <= px <= c.x + c.width and c.y <= py <= c.y + c.height:
                cid = getattr(c, "id", "")
                return f"Inside Corridor {cid or c.name}"

        # 3. In open area, find closest room/corridor
        closest_room = None
        min_dist = float("inf")
        for r in list(self.rooms) + list(self.corridors):
            cx = r.x + r.width / 2.0
            cy = r.y + r.height / 2.0
            d = distance((px, py), (cx, cy))
            if d < min_dist:
                min_dist = d
                closest_room = r

        if closest_room:
            rid = getattr(closest_room, "id", "")
            return f"Near [{rid}] {closest_room.name}" if rid else f"Near {closest_room.name}"
        return "Open Space"

    def _get_destination_pos(self, dest_room, phone_pos):
        rid = getattr(dest_room, "id", None)
        room_doors = [d for d in self.doors if d.room_id and d.room_id == rid]
        if room_doors:
            best_door = None
            best_dist = float("inf")
            for d in room_doors:
                bx = d.x + (d.width / 2.0 if d.orientation == "h" else 0.0)
                by = d.y - (0.0 if d.orientation == "h" else d.width / 2.0)
                dist_to_phone = distance(phone_pos, (bx, by))
                if dist_to_phone < best_dist:
                    best_dist = dist_to_phone
                    best_door = (bx, by)
            if best_door:
                return best_door

        return (dest_room.x + dest_room.width / 2.0, dest_room.y + dest_room.height / 2.0)

    def _sim_tick(self):
        if not self.canvas.sim_mode:
            return

        phone_pos = self.canvas.phone_pos

        # 1. Calculate RSSI for all beacon doors
        heard_beacons = []
        for d in self.doors:
            bx = d.x + (d.width / 2.0 if d.orientation == "h" else 0.0)
            by = d.y - (0.0 if d.orientation == "h" else d.width / 2.0)
            rssi = calculate_rssi(
                phone_pos, (bx, by), self.sim_wall_segments,
                n=self.sim_n, sigma=self.sim_sigma, wall_loss=self.sim_wall_loss
            )
            if rssi is not None:
                heard_beacons.append({
                    "id": d.id,
                    "x": bx,
                    "y": by,
                    "rssi": rssi,
                    "room_id": d.room_id
                })

        # 2. Position Estimate using Weighted Centroid Trilateration + EMA smoothing
        est = estimate_position(heard_beacons, prev_est=self.sim_prev_est, n=self.sim_n, ema_alpha=0.35)
        self.sim_prev_est = est

        # 3. Positioning Error & Rolling Average (Last 300 samples)
        if est:
            err = distance(phone_pos, est)
            self.sim_error_history.append(err)
            if len(self.sim_error_history) > 300:
                self.sim_error_history.pop(0)
            avg_err = sum(self.sim_error_history) / len(self.sim_error_history)
        else:
            err = 0.0
            avg_err = (sum(self.sim_error_history) / len(self.sim_error_history)) if self.sim_error_history else 0.0

        # 4. Nearest Room / Corridor Zone
        nearest_name = self._find_nearest_zone(phone_pos)

        # 5. Live A* Navigation Route
        if self.sim_nav_dest_room:
            target_pos = self._get_destination_pos(self.sim_nav_dest_room, phone_pos)
            if self.sim_grid:
                route, dist = astar(phone_pos, target_pos, self.sim_grid)
                self.sim_nav_route = route
                self.sim_route_dist = dist
        else:
            self.sim_nav_route = []
            self.sim_route_dist = None

        # 6. Push telemetry to sidebar & canvas
        r_coverage = 10.0 ** ((-59.0 + 90.0) / (10.0 * self.sim_n))
        self.sim_panel.update_telemetry(
            phone_pos, est, err, avg_err,
            len(heard_beacons), len(self.doors),
            nearest_name, self.sim_route_dist
        )
        self.canvas.set_simulation_telemetry(
            phone_pos, est,
            range_radius=r_coverage,
            nav_route=self.sim_nav_route,
            dest_room=self.sim_nav_dest_room
        )

