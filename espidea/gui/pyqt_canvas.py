"""
PyQt6 Interactive Architectural Canvas Engine — High Performance & Simulation Edition
Features:
- Live BLE Positioning Simulation (Virtual Phone, Trilateration Estimation, Beacons & Coverage)
- A* Autonomous Navigation Route Rendering with Destination Highlighting
- Cached QPixmap Grid & Viewport Culling (60fps with 300+ rooms)
- Smooth Pan (Middle Mouse, Right Mouse, Spacebar+Drag) & Cursor-Centered Zoom
- Multi-Selection Marquee Drag Box
- Copy / Paste / Duplicate (Ctrl+C, Ctrl+V, Ctrl+D)
- Arrow-Key Precision Nudge (with Shift for 0.1m / 4m in simulation)
- Smart Auto-Fitting Labels & Hover HUD
- Snap Alignment Guides & Corner Minimap
"""

import math
from PyQt6.QtCore import Qt, QPointF, QRectF, pyqtSignal
from PyQt6.QtGui import (
    QPainter, QPen, QBrush, QColor, QFont, QFontMetrics, QPainterPath, QPixmap
)
from PyQt6.QtWidgets import QWidget

from ..models.room import (
    Room, SubRoom, Corridor, ROOM_TYPES, CAT_COLORS,
    generate_unique_room_id, generate_unique_corridor_id
)
from ..models.elements import Door, WindowSegment, Furniture, generate_unique_door_id


class ArchitecturalCanvas(QWidget):
    roomSelected = pyqtSignal(object)
    selectionChanged = pyqtSignal(list)
    roomCreated = pyqtSignal(object)
    roomModified = pyqtSignal(object)
    roomModifiedDone = pyqtSignal(object)
    buildingResized = pyqtSignal(float, float)
    statusMessage = pyqtSignal(str)
    cursorMoved = pyqtSignal(float, float)
    stateChanged = pyqtSignal()
    phoneMoved = pyqtSignal(float, float)  # Emitted when virtual phone position changes

    def __init__(self, parent=None, b_width=120.0, b_height=90.0):
        super().__init__(parent)
        self.b_width = float(b_width)
        self.b_height = float(b_height)

        self.scale = 8.0
        self.pan_x = 60.0
        self.pan_y = 60.0
        self._initial_fit_done = False

        # Grid Cache
        self._grid_cache = None
        self._grid_cache_key = None

        # Interactive state
        self.tool_mode = "select"
        self.active_category = "Classroom"
        self.active_color = "#eff6ff"
        self.snap_grid = 1.0

        # Simulation Mode State
        self.sim_mode = False
        self.phone_pos = (self.b_width / 2.0, self.b_height / 2.0)
        self.est_pos = None
        self.show_beacon_range = False
        self.beacon_range_radius = 17.4  # meters
        self.nav_route = []              # list of (x, y) waypoints
        self.nav_dest_room = None
        self._dragging_phone = False

        self.sel_room = None
        self.selected_items = []
        self._clipboard = []

        self._hovered_room = None
        self._hover_pos_s = None
        self._drag_start = None
        self._pan_start = None
        self._is_panning = False
        self._space_held = False
        self._draw_start_w = None
        self._draw_curr_w = None
        self._moving_room = None
        self._move_offset_w = None
        self._moving_group_offsets = []

        # Multi-select drag box
        self._marquee_start_s = None
        self._marquee_curr_s = None

        # Resize handles state
        self._resizing_target = None
        self._resizing_handle = None
        self._resizing_press_pos = None
        self._orig_b_width = None
        self._orig_b_height = None
        self._orig_pan_x = None
        self._orig_pan_y = None
        self._orig_room_state = None
        self._orig_rooms_pos = None
        self._orig_doors_pos = None
        self._orig_windows_pos = None
        self._orig_furniture_pos = None

        self.rooms = []
        self.corridors = []
        self.doors = []
        self.windows = []
        self.furniture = []

        self.toggles = {
            "grid": True,
            "sub": True,
            "furn": True,
            "labels": True,
            "dims": True,
            "doors": True,
            "windows": True,
            "corridors": True,
            "minimap": True,
            "snap_guides": True,
        }

        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

    def set_data(self, rooms, doors, windows, furniture, corridors=None):
        self.rooms = rooms
        self.doors = doors
        self.windows = windows
        self.furniture = furniture
        self.corridors = corridors if corridors is not None else []
        self.sel_room = None
        self.selected_items.clear()
        self._hovered_room = None
        self.phone_pos = (self.b_width / 2.0, self.b_height / 2.0)
        self._invalidate_grid_cache()
        self.update()

    def set_building_size(self, width, height, auto_fit=False):
        old_h = self.b_height
        self.b_width = max(5.0, float(width))
        self.b_height = max(5.0, float(height))
        self._invalidate_grid_cache()
        if auto_fit:
            self.fit_view()
        else:
            self.pan_y -= (self.b_height - old_h) * self.scale
            self.update()

    def set_snap_grid(self, snap_val):
        self.snap_grid = float(snap_val)
        self._invalidate_grid_cache()
        self.update()

    def set_tool_mode(self, mode):
        self.tool_mode = mode
        if self.sim_mode:
            self.setCursor(Qt.CursorShape.PointingHandCursor)
            return

        if mode == "select":
            self.setCursor(Qt.CursorShape.ArrowCursor)
            self.statusMessage.emit("Select Mode: Click/marquee drag to select. Middle/Right/Space-drag to Pan.")
        elif mode == "draw_room":
            self.setCursor(Qt.CursorShape.CrossCursor)
            self.statusMessage.emit("Draw Room Tool: Drag on canvas to create a new room.")
        elif mode == "draw_corridor":
            self.setCursor(Qt.CursorShape.CrossCursor)
            self.statusMessage.emit("Draw Corridor Tool: Drag on canvas to create walkable corridor zones.")
        elif mode == "draw_subroom":
            self.setCursor(Qt.CursorShape.CrossCursor)
            self.statusMessage.emit("Draw Partition Tool: Drag inside a room to add a sub-room partition.")
        elif mode == "door":
            self.setCursor(Qt.CursorShape.PointingHandCursor)
            self.statusMessage.emit("Door Tool: Click on a wall to place a door and assign a BLE beacon.")
        elif mode == "window":
            self.setCursor(Qt.CursorShape.PointingHandCursor)
            self.statusMessage.emit("Window Tool: Click on a wall to place a window.")
        self.update()

    def set_sim_mode(self, enabled):
        self.sim_mode = bool(enabled)
        self.sel_room = None
        self.selected_items.clear()
        if self.sim_mode:
            self.setCursor(Qt.CursorShape.PointingHandCursor)
            self.statusMessage.emit("🎮 SIMULATION ACTIVE: Walk virtual phone with Arrow Keys or Drag with Mouse.")
        else:
            self.set_tool_mode(self.tool_mode)
        self.update()

    def set_simulation_telemetry(self, phone_pos, est_pos, range_radius=None, nav_route=None, dest_room=None):
        self.phone_pos = phone_pos
        self.est_pos = est_pos
        if range_radius is not None:
            self.beacon_range_radius = range_radius
        if nav_route is not None:
            self.nav_route = nav_route
        self.nav_dest_room = dest_room
        self.update()

    def set_toggle(self, key, value):
        self.toggles[key] = bool(value)
        if key == "grid":
            self._invalidate_grid_cache()
        self.update()

    def _invalidate_grid_cache(self):
        self._grid_cache = None
        self._grid_cache_key = None

    def showEvent(self, event):
        super().showEvent(event)
        if not self._initial_fit_done:
            self.fit_view()
            self._initial_fit_done = True

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._invalidate_grid_cache()

    def w2s(self, x, y):
        """World (meters) -> Screen (pixels)."""
        sx = self.pan_x + x * self.scale
        sy = self.pan_y + (self.b_height - y) * self.scale
        return sx, sy

    def s2w(self, sx, sy):
        """Screen (pixels) -> World (meters)."""
        wx = (sx - self.pan_x) / max(0.0001, self.scale)
        wy = self.b_height - (sy - self.pan_y) / max(0.0001, self.scale)
        return wx, wy

    def snap(self, val):
        if self.snap_grid > 0:
            return round(val / self.snap_grid) * self.snap_grid
        return val

    def get_overlapping_rooms(self):
        overlapping = set()
        all_items = list(self.rooms) + list(self.corridors)
        for i, r1 in enumerate(all_items):
            for j, r2 in enumerate(all_items):
                if i >= j:
                    continue
                if (r1.x < r2.x + r2.width - 0.05 and r1.x + r1.width > r2.x + 0.05 and
                    r1.y < r2.y + r2.height - 0.05 and r1.y + r1.height > r2.y + 0.05):
                    overlapping.add(r1)
                    overlapping.add(r2)
        return overlapping

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)

        # 1. Canvas Background
        painter.fillRect(self.rect(), QColor("#090d16"))

        # 2. Outer Building Footprint Interior (Fill)
        bx1, by1 = self.w2s(0, self.b_height)
        bx2, by2 = self.w2s(self.b_width, 0)
        building_rect = QRectF(bx1, by1, bx2 - bx1, by2 - by1)
        painter.fillRect(building_rect, QColor("#f8fafc"))

        # 3. Cached Grid Lines
        if self.toggles["grid"]:
            self._render_cached_grid(painter)

        # 4. Snap Alignment Guide Lines (Edit mode only)
        if not self.sim_mode and self.toggles["snap_guides"] and (self._moving_room or self._draw_start_w):
            self._draw_snap_guides(painter)

        # 5. Walkable Corridors
        if self.toggles.get("corridors", True):
            self._draw_corridors(painter)

        # 6. Destination Room Highlight (Sim mode)
        if self.sim_mode and self.nav_dest_room:
            self._draw_dest_room_highlight(painter)

        # 7. Rooms & Sub-Rooms (with Viewport Culling & Auto-Fitting)
        self._draw_rooms(painter)

        # 8. Windows
        if self.toggles["windows"]:
            self._draw_windows(painter)

        # 9. Doors, Swing Arcs & BLE Beacon Indicators / Coverage Ranges
        if self.toggles["doors"]:
            self._draw_doors(painter)

        # 10. Furniture
        if self.toggles["furn"]:
            self._draw_furniture(painter)

        # 11. Navigation Route Polyline (Sim mode)
        if self.sim_mode and self.nav_route:
            self._draw_nav_route(painter)

        # 12. Virtual Phone & Estimated Position Rings (Sim mode)
        if self.sim_mode:
            self._draw_simulation_nodes(painter)

        # 13. Outer Building Border (Architectural Boundary)
        self._draw_outer_border(painter, building_rect)

        # 14. Live Interactive Draw Preview (Edit mode)
        if not self.sim_mode and self._draw_start_w and self._draw_curr_w and self.tool_mode in ("draw_room", "draw_corridor", "draw_subroom"):
            self._draw_live_preview(painter)

        # 15. Multi-Select Marquee Box (Edit mode)
        if not self.sim_mode and self._marquee_start_s and self._marquee_curr_s:
            self._draw_marquee_box(painter)

        # 16. Floating Hover Tooltip HUD (Edit mode)
        if not self.sim_mode and self._hovered_room and self._hover_pos_s and not self._moving_room and not self._is_panning and not self._marquee_start_s:
            self._draw_hover_tooltip(painter)

        # 17. Minimap HUD
        if self.toggles.get("minimap", True):
            self._draw_minimap(painter)

        # 18. Compass & Scale Bar
        self._draw_compass(painter)
        self._draw_scale_bar(painter)

    def _render_cached_grid(self, painter):
        key = (self.width(), self.height(), round(self.scale, 3), round(self.pan_x, 1), round(self.pan_y, 1), self.b_width, self.b_height)
        if self._grid_cache is None or self._grid_cache_key != key:
            pixmap = QPixmap(self.width(), self.height())
            pixmap.fill(Qt.GlobalColor.transparent)
            p_cache = QPainter(pixmap)
            p_cache.setRenderHint(QPainter.RenderHint.Antialiasing, False)
            self._draw_grid_lines(p_cache)
            p_cache.end()
            self._grid_cache = pixmap
            self._grid_cache_key = key

        painter.drawPixmap(0, 0, self._grid_cache)

    def _draw_grid_lines(self, painter):
        px_per_m = max(0.0001, self.scale)
        raw_step = 10.0 / px_per_m

        nice_steps = [0.1, 0.2, 0.5, 1.0, 2.0, 2.5, 5.0, 10.0, 20.0, 25.0, 50.0, 100.0, 200.0]
        step = nice_steps[-1]
        for s in nice_steps:
            if s >= raw_step:
                step = s
                break

        major_step = step * 5
        if step in (2.0, 20.0):
            major_step = step * 5
        elif step in (2.5, 25.0):
            major_step = step * 4

        curr_x = 0.0
        while curr_x <= self.b_width + 0.0001:
            x1, y1 = self.w2s(curr_x, 0)
            x2, y2 = self.w2s(curr_x, self.b_height)

            is_major = (abs(round(curr_x / major_step) * major_step - curr_x) < 1e-4) or (curr_x == 0.0) or (abs(curr_x - self.b_width) < 1e-4)
            pen = QPen(QColor("#cbd5e1" if is_major else "#f1f5f9"), 1.0 if is_major else 0.5)
            painter.setPen(pen)
            painter.drawLine(QPointF(x1, y1), QPointF(x2, y2))

            if is_major and -50 <= x1 <= self.width() + 50:
                painter.setPen(QColor("#64748b"))
                painter.setFont(QFont("Segoe UI", 7))
                painter.drawText(int(x1) - 10, int(y1) + 14, f"{curr_x:g}m")

            curr_x += step

        curr_y = 0.0
        while curr_y <= self.b_height + 0.0001:
            x1, y1 = self.w2s(0, curr_y)
            x2, y2 = self.w2s(self.b_width, curr_y)

            is_major = (abs(round(curr_y / major_step) * major_step - curr_y) < 1e-4) or (curr_y == 0.0) or (abs(curr_y - self.b_height) < 1e-4)
            pen = QPen(QColor("#cbd5e1" if is_major else "#f1f5f9"), 1.0 if is_major else 0.5)
            painter.setPen(pen)
            painter.drawLine(QPointF(x1, y1), QPointF(x2, y2))

            if is_major and -50 <= y1 <= self.height() + 50:
                painter.setPen(QColor("#64748b"))
                painter.setFont(QFont("Segoe UI", 7))
                painter.drawText(int(x1) - 34, int(y1) + 4, f"{curr_y:g}m")

            curr_y += step

    def _draw_snap_guides(self, painter):
        pen = QPen(QColor("#06b6d4"), 1.0, Qt.PenStyle.DashLine)
        painter.setPen(pen)

        target_x = None
        target_y = None
        if self._moving_room:
            target_x = (self._moving_room.x, self._moving_room.x + self._moving_room.width)
            target_y = (self._moving_room.y, self._moving_room.y + self._moving_room.height)

        if target_x and target_y:
            for r in self.rooms:
                if r is self._moving_room:
                    continue
                for tx in target_x:
                    if abs(r.x - tx) < 0.2:
                        sx, _ = self.w2s(r.x, 0)
                        painter.drawLine(QPointF(sx, 0), QPointF(sx, self.height()))
                    if abs((r.x + r.width) - tx) < 0.2:
                        sx, _ = self.w2s(r.x + r.width, 0)
                        painter.drawLine(QPointF(sx, 0), QPointF(sx, self.height()))
                for ty in target_y:
                    if abs(r.y - ty) < 0.2:
                        _, sy = self.w2s(0, r.y)
                        painter.drawLine(QPointF(0, sy), QPointF(self.width(), sy))
                    if abs((r.y + r.height) - ty) < 0.2:
                        _, sy = self.w2s(0, r.y + r.height)
                        painter.drawLine(QPointF(0, sy), QPointF(self.width(), sy))

    def _draw_corridors(self, painter):
        view_rect = QRectF(0, 0, self.width(), self.height())
        for c in self.corridors:
            x1, y1 = self.w2s(c.x, c.y + c.height)
            x2, y2 = self.w2s(c.x + c.width, c.y)
            rect = QRectF(x1, y1, x2 - x1, y2 - y1)

            if not rect.intersects(view_rect):
                continue

            is_sel = (c is self.sel_room or c in self.selected_items)
            painter.setPen(QPen(QColor("#0284c7" if is_sel else "#94a3b8"), 2.0 if is_sel else 1.2, Qt.PenStyle.DashLine))
            painter.setBrush(QBrush(QColor("#f3f4f6")))
            painter.drawRect(rect)

            if self.toggles["labels"] and (x2 - x1) >= 28 and (y2 - y1) >= 12:
                painter.setPen(QColor("#475569"))
                c_lbl = f"🚶 {c.name or 'Corridor'}"
                if getattr(c, "id", None):
                    c_lbl = f"🚶 [{c.id}] {c.name}"
                self._draw_fitted_text(painter, rect, c_lbl, max_pt=8, min_pt=6)

    def _draw_dest_room_highlight(self, painter):
        r = self.nav_dest_room
        if not r:
            return
        x1, y1 = self.w2s(r.x, r.y + r.height)
        x2, y2 = self.w2s(r.x + r.width, r.y)
        rect = QRectF(x1, y1, x2 - x1, y2 - y1)

        painter.setPen(QPen(QColor("#059669"), 3.0, Qt.PenStyle.SolidLine))
        painter.setBrush(QBrush(QColor(16, 185, 129, 75)))
        painter.drawRect(rect)

        # Destination badge
        painter.setPen(QColor("#065f46"))
        painter.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, f"🎯 DESTINATION\n[{getattr(r, 'id', '')}] {r.name}")

    def _draw_rooms(self, painter):
        overlapping = self.get_overlapping_rooms()
        view_rect = QRectF(0, 0, self.width(), self.height())

        for r in self.rooms:
            # Skip fill if it's highlighted destination in sim mode
            if self.sim_mode and r is self.nav_dest_room:
                continue

            x1, y1 = self.w2s(r.x, r.y + r.height)
            x2, y2 = self.w2s(r.x + r.width, r.y)
            rect = QRectF(x1, y1, x2 - x1, y2 - y1)

            if not rect.intersects(view_rect):
                continue

            cat = getattr(r, "category", "Classroom")
            fill_default, border_default = CAT_COLORS.get(cat, ("#eff6ff", "#2563eb"))

            is_sel = (r is self.sel_room or r in self.selected_items)
            is_overlap = (r in overlapping)
            is_oversized = getattr(r, "is_oversized", False) or (r.width > 20.0 or r.height > 20.0)

            if is_overlap:
                border_color = QColor("#dc2626")
                fill_color = QColor("#fee2e2")
                bw = 2.5
            elif is_sel and not self.sim_mode:
                border_color = QColor("#1d4ed8")
                fill_color = QColor("#dbeafe")
                bw = 2.0
            else:
                fill_color = QColor(getattr(r, "color", fill_default) or fill_default)
                border_color = QColor(border_default)
                bw = 1.2

            painter.setPen(QPen(border_color, bw, Qt.PenStyle.SolidLine if not is_overlap else Qt.PenStyle.DashLine))
            painter.setBrush(QBrush(fill_color))
            painter.drawRect(rect)

            # Sub-rooms
            if self.toggles["sub"]:
                for sr in getattr(r, "sub_rooms", []):
                    sx1, sy1 = self.w2s(sr.x, sr.y + sr.height)
                    sx2, sy2 = self.w2s(sr.x + sr.width, sr.y)
                    sr_rect = QRectF(sx1, sy1, sx2 - sx1, sy2 - sy1)

                    pen = QPen(QColor("#2563eb"), 1.0, Qt.PenStyle.DashLine)
                    painter.setPen(pen)
                    painter.setBrush(QBrush(QColor(sr.color)))
                    painter.drawRect(sr_rect)

                    if self.toggles["labels"]:
                        self._draw_fitted_text(painter, sr_rect, sr.name, max_pt=7, min_pt=6, color=QColor("#0369a1"))

            # Room Labels
            if self.toggles["labels"]:
                r_id = getattr(r, "id", "")
                text = f"[{r_id}] {r.name}" if r_id else r.name

                if is_overlap:
                    text += "\n⚠️ OVERLAP"
                elif is_oversized:
                    text += "\n⚠️ >20m Side"

                if self.toggles["dims"] and (rect.height() >= 30 and rect.width() >= 35):
                    text += f"\n{r.width:.1f}m x {r.height:.1f}m ({r.area:,.1f} m²)"

                txt_color = QColor("#dc2626" if is_overlap else "#0f172a")
                self._draw_fitted_text(painter, rect, text, max_pt=9, min_pt=6, color=txt_color)

            # Selection Handles (Edit mode only)
            if not self.sim_mode and r is self.sel_room:
                room_handles = self._get_room_handles()
                r_handle_size = 7.0
                for rh_id, (rx, ry, _) in room_handles.items():
                    is_active = (self._resizing_handle == rh_id)
                    rh_rect = QRectF(rx - r_handle_size / 2, ry - r_handle_size / 2, r_handle_size, r_handle_size)
                    painter.setPen(QPen(QColor("#1d4ed8"), 1.5))
                    painter.setBrush(QBrush(QColor("#fef08a" if is_active else "#ffffff")))
                    painter.drawRect(rh_rect)

    def _draw_fitted_text(self, painter, rect, text, max_pt=9, min_pt=6, color=None):
        w = rect.width()
        h = rect.height()
        if w < 18 or h < 10:
            return False

        if color:
            painter.setPen(color)

        for pt in range(max_pt, min_pt - 1, -1):
            font = QFont("Segoe UI", pt, QFont.Weight.Bold)
            fm = QFontMetrics(font)
            lines = text.split("\n")
            max_line_w = max(fm.horizontalAdvance(line) for line in lines)
            total_text_h = fm.height() * len(lines)

            if max_line_w <= w - 4 and total_text_h <= h - 2:
                painter.setFont(font)
                painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, text)
                return True

        font = QFont("Segoe UI", min_pt, QFont.Weight.Bold)
        fm = QFontMetrics(font)
        first_line = text.split("\n")[0]
        if fm.horizontalAdvance(first_line) <= w - 2 and fm.height() <= h:
            painter.setFont(font)
            painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, first_line)
            return True

        return False

    def _draw_outer_border(self, painter, rect):
        pen_outer = QPen(QColor("#0d47a1"), 3.5)
        painter.setPen(pen_outer)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRect(rect)

        corner_size = 14
        pen_accent = QPen(QColor("#0284c7"), 2.5)
        painter.setPen(pen_accent)
        painter.drawLine(int(rect.left()), int(rect.top()), int(rect.left() + corner_size), int(rect.top()))
        painter.drawLine(int(rect.left()), int(rect.top()), int(rect.left()), int(rect.top() + corner_size))
        painter.drawLine(int(rect.right()), int(rect.top()), int(rect.right() - corner_size), int(rect.top()))
        painter.drawLine(int(rect.right()), int(rect.top()), int(rect.right()), int(rect.top() + corner_size))
        painter.drawLine(int(rect.left()), int(rect.bottom()), int(rect.left() + corner_size), int(rect.bottom()))
        painter.drawLine(int(rect.left()), int(rect.bottom()), int(rect.left()), int(rect.bottom() - corner_size))
        painter.drawLine(int(rect.right()), int(rect.bottom()), int(rect.right() - corner_size), int(rect.bottom()))
        painter.drawLine(int(rect.right()), int(rect.bottom()), int(rect.right()), int(rect.bottom() - corner_size))

        if not self.sim_mode:
            handles = self._get_border_handles()
            handle_size = 10.0
            for hid, (hx, hy, _, _) in handles.items():
                is_active = (self._resizing_handle == hid)
                h_rect = QRectF(hx - handle_size / 2, hy - handle_size / 2, handle_size, handle_size)
                painter.setPen(QPen(QColor("#b45309" if is_active else "#0284c7"), 1.8))
                painter.setBrush(QBrush(QColor("#fef08a" if is_active else "#ffffff")))
                painter.drawRect(h_rect)

        area_sqm = self.b_width * self.b_height
        lbl = f"OUTER BOUNDARY: {self.b_width:,.1f}m WIDE x {self.b_height:,.1f}m DEEP ({area_sqm:,.0f} m²)"

        painter.setPen(QColor("#38bdf8"))
        painter.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        painter.drawText(int(rect.left()) + 8, int(rect.bottom()) + 18, lbl)

    def _draw_doors(self, painter):
        for d in self.doors:
            dw = d.width * self.scale
            painter.setPen(QPen(QColor("#f8fafc"), 6))

            hx, hy = self.w2s(d.x, d.y)

            if d.orientation == "h":
                ex, _  = self.w2s(d.x + d.width, d.y)
                painter.drawLine(QPointF(hx, hy), QPointF(ex, hy))

                painter.setPen(QPen(QColor("#ef4444"), 2.5))
                painter.drawLine(QPointF(hx, hy), QPointF(ex, hy))

                pen = QPen(QColor("#fca5a5"), 1.2, Qt.PenStyle.DashLine)
                painter.setPen(pen)
                painter.setBrush(Qt.BrushStyle.NoBrush)
                sd = getattr(d, "swing_dir", 1)
                start_angle = 0 if sd > 0 else 90
                painter.drawArc(QRectF(hx - dw, hy - dw, dw * 2, dw * 2), start_angle * 16, 90 * 16)
            else:
                _,  ey = self.w2s(d.x, d.y - d.width)
                painter.drawLine(QPointF(hx, hy), QPointF(hx, ey))

                painter.setPen(QPen(QColor("#ef4444"), 2.5))
                painter.drawLine(QPointF(hx, hy), QPointF(hx, ey))

                pen = QPen(QColor("#fca5a5"), 1.2, Qt.PenStyle.DashLine)
                painter.setPen(pen)
                painter.setBrush(Qt.BrushStyle.NoBrush)
                sd = getattr(d, "swing_dir", 1)
                start_angle = 270 if sd > 0 else 180
                painter.drawArc(QRectF(hx - dw, hy - dw, dw * 2, dw * 2), start_angle * 16, 90 * 16)

            # Amber Beacon Dot (In Sim mode) or Blue Beacon Dot (In Edit mode)
            beacon_x = hx + (dw / 2.0 if d.orientation == "h" else 0.0)
            beacon_y = hy - (0.0 if d.orientation == "h" else dw / 2.0)

            dot_color = QColor("#f59e0b") if self.sim_mode else QColor("#0284c7")
            core_color = QColor("#fbbf24") if self.sim_mode else QColor("#38bdf8")

            # Beacon Coverage Range Circle (Optional)
            if self.sim_mode and self.show_beacon_range:
                r_px = self.beacon_range_radius * self.scale
                painter.setPen(QPen(QColor(245, 158, 11, 80), 1.0, Qt.PenStyle.DashLine))
                painter.setBrush(QBrush(QColor(245, 158, 11, 15)))
                painter.drawEllipse(QPointF(beacon_x, beacon_y), r_px, r_px)

            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QBrush(dot_color))
            painter.drawEllipse(QPointF(beacon_x, beacon_y), 5, 5)
            painter.setBrush(QBrush(core_color))
            painter.drawEllipse(QPointF(beacon_x, beacon_y), 2.5, 2.5)

            d_id = getattr(d, "id", "")
            if d_id and self.toggles["labels"]:
                painter.setPen(QColor("#d97706" if self.sim_mode else "#0369a1"))
                painter.setFont(QFont("Segoe UI", 7, QFont.Weight.Bold))
                painter.drawText(int(beacon_x) + 7, int(beacon_y) + 3, f"📡 {d_id}")

    def _draw_nav_route(self, painter):
        """Renders green glowing A* navigation route polyline."""
        if len(self.nav_route) < 2:
            return

        # Glow line
        glow_pen = QPen(QColor(16, 185, 129, 90), 6.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
        painter.setPen(glow_pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)

        path = QPainterPath()
        sx, sy = self.w2s(self.nav_route[0][0], self.nav_route[0][1])
        path.moveTo(sx, sy)
        for pt in self.nav_route[1:]:
            psx, psy = self.w2s(pt[0], pt[1])
            path.lineTo(psx, psy)
        painter.drawPath(path)

        # Core sharp line
        core_pen = QPen(QColor("#10b981"), 3.0, Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
        painter.setPen(core_pen)
        painter.drawPath(path)

        # Draw waypoint beads
        painter.setPen(QPen(QColor("#ffffff"), 1.0))
        painter.setBrush(QBrush(QColor("#059669")))
        for pt in self.nav_route[1:-1]:
            psx, psy = self.w2s(pt[0], pt[1])
            painter.drawEllipse(QPointF(psx, psy), 3, 3)

    def _draw_simulation_nodes(self, painter):
        """Draws virtual phone (blue dot) and estimated position (pink ring + tether)."""
        px, py = self.phone_pos
        psx, psy = self.w2s(px, py)

        # 1. Estimated Position & Tether
        if self.est_pos:
            ex, ey = self.est_pos
            esx, esy = self.w2s(ex, ey)

            # Tether line from phone to estimate
            tether_pen = QPen(QColor("#f43f5e"), 1.5, Qt.PenStyle.DashLine)
            painter.setPen(tether_pen)
            painter.drawLine(QPointF(psx, psy), QPointF(esx, esy))

            # Pink Ring
            painter.setPen(QPen(QColor("#ec4899"), 2.5))
            painter.setBrush(QBrush(QColor(236, 72, 153, 50)))
            painter.drawEllipse(QPointF(esx, esy), 9, 9)

            # Center target cross
            painter.setPen(QPen(QColor("#f43f5e"), 1.5))
            painter.drawLine(QPointF(esx - 4, esy), QPointF(esx + 4, esy))
            painter.drawLine(QPointF(esx, esy - 4), QPointF(esx, esy + 4))

            # Label
            painter.setFont(QFont("Segoe UI", 7, QFont.Weight.Bold))
            painter.drawText(int(esx) + 12, int(esy) + 4, "📍 ESTIMATED")
        else:
            painter.setPen(QColor("#f87171"))
            painter.setFont(QFont("Segoe UI", 7, QFont.Weight.Bold))
            painter.drawText(int(psx) + 12, int(psy) - 8, "❌ NO SIGNAL")

        # 2. Virtual Phone (Blue dot with white outline)
        # Outer pulse aura
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(QColor(59, 130, 246, 70)))
        painter.drawEllipse(QPointF(psx, psy), 13, 13)

        # Blue circle with bold white border
        painter.setPen(QPen(QColor("#ffffff"), 2.5))
        painter.setBrush(QBrush(QColor("#2563eb")))
        painter.drawEllipse(QPointF(psx, psy), 7, 7)

        # Inner white center
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(QColor("#ffffff")))
        painter.drawEllipse(QPointF(psx, psy), 2.5, 2.5)

        # Phone label
        painter.setPen(QColor("#ffffff"))
        painter.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        painter.drawText(int(psx) + 12, int(psy) + 14, "📱 YOU")

    def _draw_live_preview(self, painter):
        x1_w, y1_w = self._draw_start_w
        x2_w, y2_w = self._draw_curr_w

        rx = min(x1_w, x2_w)
        ry = min(y1_w, y2_w)
        rw = abs(x2_w - x1_w)
        rh = abs(y2_w - y1_w)

        rx = max(0.0, min(self.b_width - 0.5, rx))
        ry = max(0.0, min(self.b_height - 0.5, ry))
        rw = min(self.b_width - rx, rw)
        rh = min(self.b_height - ry, rh)

        sx1, sy1 = self.w2s(rx, ry + rh)
        sx2, sy2 = self.w2s(rx + rw, ry)
        rect = QRectF(sx1, sy1, sx2 - sx1, sy2 - sy1)

        is_oversized = (rw > 20.0 or rh > 20.0)
        color = QColor("#ef4444" if is_oversized else "#0284c7")

        pen = QPen(color, 1.5, Qt.PenStyle.DashLine)
        painter.setPen(pen)
        painter.setBrush(QBrush(QColor(color.red(), color.green(), color.blue(), 45)))
        painter.drawRect(rect)

        badge_text = f"{rw:.1f}m x {rh:.1f}m | {rw*rh:,.1f} m²"
        if is_oversized:
            badge_text += " (⚠️ >20m)"
        painter.setPen(QColor("#ffffff"))
        painter.setFont(QFont("Segoe UI", 7, QFont.Weight.Bold))
        badge_w = int(len(badge_text) * 6.8)
        painter.fillRect(int(sx1), int(sy1) - 17, badge_w, 15, QColor("#0f172a"))
        painter.drawText(int(sx1) + 3, int(sy1) - 5, badge_text)

    def _draw_marquee_box(self, painter):
        p1 = self._marquee_start_s
        p2 = self._marquee_curr_s
        left = min(p1.x(), p2.x())
        top = min(p1.y(), p2.y())
        w = abs(p2.x() - p1.x())
        h = abs(p2.y() - p1.y())
        rect = QRectF(left, top, w, h)

        painter.setPen(QPen(QColor("#38bdf8"), 1.2, Qt.PenStyle.DashLine))
        painter.setBrush(QBrush(QColor(56, 189, 248, 35)))
        painter.drawRect(rect)

    def _draw_hover_tooltip(self, painter):
        r = self._hovered_room
        if not r:
            return

        rid = getattr(r, "id", "")
        cat = getattr(r, "category", "Room")
        area = getattr(r, "area", 0.0)
        sqft = round(area * 10.7639, 0)

        lines = [
            f"🏢 [{rid}] {r.name}",
            f"Type: {cat} | Area: {area:.1f} m² ({sqft:,.0f} sq ft)",
            f"Size: {r.width:.1f}m W x {r.height:.1f}m H | Pos: ({r.x:.1f}m, {r.y:.1f}m)"
        ]
        if getattr(r, "is_oversized", False) or (r.width > 20.0 or r.height > 20.0):
            lines.append("⚠️ Warning: Dimension exceeds 20m")

        font = QFont("Segoe UI", 8, QFont.Weight.Bold)
        fm = QFontMetrics(font)
        card_w = max(fm.horizontalAdvance(l) for l in lines) + 20
        card_h = len(lines) * 16 + 12

        pos = self._hover_pos_s
        cx = min(self.width() - card_w - 10, max(10, pos.x() + 15))
        cy = min(self.height() - card_h - 10, max(10, pos.y() + 15))

        card_rect = QRectF(cx, cy, card_w, card_h)

        painter.setPen(QPen(QColor("#0284c7"), 1.5))
        painter.setBrush(QBrush(QColor("#0f172a")))
        painter.drawRoundedRect(card_rect, 6, 6)

        painter.setFont(font)
        for idx, line in enumerate(lines):
            col = QColor("#38bdf8") if idx == 0 else (QColor("#f87171") if "Warning" in line else QColor("#e2e8f0"))
            painter.setPen(col)
            painter.drawText(int(cx + 10), int(cy + 18 + idx * 16), line)

    def _draw_minimap(self, painter):
        mw = 180.0
        mh = 130.0
        mx = self.width() - mw - 15.0
        my = self.height() - mh - 15.0

        painter.setPen(QPen(QColor("#334155"), 1.5))
        painter.setBrush(QBrush(QColor("#0f172a")))
        painter.drawRoundedRect(QRectF(mx, my, mw, mh), 6, 6)

        painter.setPen(QColor("#94a3b8"))
        painter.setFont(QFont("Segoe UI", 7, QFont.Weight.Bold))
        painter.drawText(int(mx) + 6, int(my) + 12, "🗺️ Minimap (Masterplan)")

        pad = 16.0
        avail_w = mw - 2 * pad
        avail_h = mh - 2 * pad - 8
        scale_mini = min(avail_w / max(1.0, self.b_width), avail_h / max(1.0, self.b_height))

        base_x = mx + pad + (avail_w - self.b_width * scale_mini) / 2.0
        base_y = my + pad + 10 + (avail_h - self.b_height * scale_mini) / 2.0

        # Boundary
        painter.setPen(QPen(QColor("#0284c7"), 1.0))
        painter.setBrush(QBrush(QColor("#1e293b")))
        painter.drawRect(QRectF(base_x, base_y, self.b_width * scale_mini, self.b_height * scale_mini))

        # Rooms
        for r in self.rooms:
            rx = base_x + r.x * scale_mini
            ry = base_y + (self.b_height - (r.y + r.height)) * scale_mini
            rw = r.width * scale_mini
            rh = r.height * scale_mini
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QBrush(QColor("#38bdf8" if (r is self.sel_room or r in self.selected_items) else "#64748b")))
            painter.drawRect(QRectF(rx, ry, max(1.0, rw), max(1.0, rh)))

        # Phone dot on minimap (Sim mode)
        if self.sim_mode:
            mpx = base_x + self.phone_pos[0] * scale_mini
            mpy = base_y + (self.b_height - self.phone_pos[1]) * scale_mini
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QBrush(QColor("#38bdf8")))
            painter.drawEllipse(QPointF(mpx, mpy), 3, 3)

        # Viewport rectangle
        v_w1, v_h1 = self.s2w(0, self.height())
        v_w2, v_h2 = self.s2w(self.width(), 0)
        vx = base_x + v_w1 * scale_mini
        vy = base_y + (self.b_height - v_h2) * scale_mini
        vw = (v_w2 - v_w1) * scale_mini
        vh = (v_h2 - v_h1) * scale_mini

        painter.setPen(QPen(QColor("#f59e0b"), 1.5))
        painter.setBrush(QBrush(QColor(245, 158, 11, 35)))
        painter.drawRect(QRectF(vx, vy, vw, vh))

    def _draw_windows(self, painter):
        for w in self.windows:
            painter.setPen(QPen(QColor("#0284c7"), 2))
            painter.setBrush(QBrush(QColor("#bae6fd")))

            if w.orientation == "h":
                x1, y = self.w2s(w.x, w.y)
                x2, _ = self.w2s(w.x + w.width, w.y)
                rect = QRectF(x1, y - 4, x2 - x1, 8)
                painter.drawRect(rect)
                painter.drawLine(QPointF(x1, y), QPointF(x2, y))
            else:
                x, y1 = self.w2s(w.x, w.y)
                _, y2 = self.w2s(w.x, w.y - w.width)
                rect = QRectF(x - 4, y1, 8, y2 - y1)
                painter.drawRect(rect)
                painter.drawLine(QPointF(x, y1), QPointF(x, y2))

    def _draw_furniture(self, painter):
        for f in self.furniture:
            fx1, fy1 = self.w2s(f.x, f.y + f.h)
            fx2, fy2 = self.w2s(f.x + f.w, f.y)
            rect = QRectF(fx1, fy1, fx2 - fx1, fy2 - fx1)

            painter.setPen(QPen(QColor("#1e293b"), 1.0))
            painter.setBrush(QBrush(QColor(f.color)))
            painter.drawRoundedRect(rect, 3, 3)

            if self.toggles["labels"] and (fx2 - fx1) >= 20 and (fy2 - fy1) >= 10:
                painter.setPen(QColor("#ffffff"))
                painter.setFont(QFont("Segoe UI", 7, QFont.Weight.Bold))
                painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, f.name)

    def _draw_compass(self, painter):
        cx, cy, r = 55, 55, 22
        painter.setPen(QPen(QColor("#475569"), 2))
        painter.setBrush(QBrush(QColor("#1e293b")))
        painter.drawEllipse(QPointF(cx, cy), r, r)

        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(QColor("#ef4444")))
        n_arrow = QPainterPath()
        n_arrow.moveTo(cx, cy - r + 4)
        n_arrow.lineTo(cx - 5, cy + 6)
        n_arrow.lineTo(cx + 5, cy + 6)
        n_arrow.closeSubpath()
        painter.drawPath(n_arrow)

        painter.setBrush(QBrush(QColor("#94a3b8")))
        s_arrow = QPainterPath()
        s_arrow.moveTo(cx, cy + r - 4)
        s_arrow.lineTo(cx - 5, cy - 6)
        s_arrow.lineTo(cx + 5, cy - 6)
        s_arrow.closeSubpath()
        painter.drawPath(s_arrow)

        painter.setPen(QColor("#f8fafc"))
        painter.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        painter.drawText(cx - 6, cy - r - 6, "N")

    def _draw_scale_bar(self, painter):
        candidate_bars = [100, 50, 25, 20, 10, 5, 2, 1]
        bar_m = 10
        for b in candidate_bars:
            px = b * self.scale
            if 40 <= px <= 250:
                bar_m = b
                break

        bar_px = bar_m * self.scale
        cx, cy = 130, 30
        painter.setPen(QPen(QColor("#38bdf8"), 3))
        painter.drawLine(QPointF(cx, cy), QPointF(cx + bar_px, cy))
        painter.setPen(QPen(QColor("#38bdf8"), 2))
        painter.drawLine(QPointF(cx, cy - 5), QPointF(cx, cy + 5))
        painter.drawLine(QPointF(cx + bar_px, cy - 5), QPointF(cx + bar_px, cy + 5))

        painter.setPen(QColor("#38bdf8"))
        painter.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        painter.drawText(int(cx + bar_px / 2) - 18, cy - 8, f"{bar_m} m")

    def _get_border_handles(self):
        bx1, by1 = self.w2s(0, self.b_height)
        bx2, by2 = self.w2s(self.b_width, 0)
        left, top, right, bottom = min(bx1, bx2), min(by1, by2), max(bx1, bx2), max(by1, by2)
        mid_x, mid_y = (left + right) / 2.0, (top + bottom) / 2.0

        return {
            "border_r":  (right, mid_y, Qt.CursorShape.SizeHorCursor, "Adjust Boundary Width"),
            "border_t":  (mid_x, top,   Qt.CursorShape.SizeVerCursor, "Adjust Boundary Depth"),
            "border_tr": (right, top,   Qt.CursorShape.SizeFDiagCursor, "Adjust Boundary Area"),
            "border_br": (right, bottom,Qt.CursorShape.SizeBDiagCursor, "Adjust Boundary Width"),
            "border_tl": (left, top,    Qt.CursorShape.SizeBDiagCursor, "Adjust Boundary Depth"),
            "border_b":  (mid_x, bottom,Qt.CursorShape.SizeVerCursor, "Adjust Boundary Depth (Bottom)"),
            "border_l":  (left, mid_y,  Qt.CursorShape.SizeHorCursor, "Adjust Boundary Width (Left)"),
            "border_bl": (left, bottom, Qt.CursorShape.SizeFDiagCursor, "Adjust Boundary Area"),
        }

    def _get_room_handles(self):
        if not self.sel_room:
            return {}
        r = self.sel_room
        rx1, ry1 = self.w2s(r.x, r.y + r.height)
        rx2, ry2 = self.w2s(r.x + r.width, r.y)
        left, top, right, bottom = min(rx1, rx2), min(ry1, ry2), max(rx1, rx2), max(ry1, ry2)
        mid_x, mid_y = (left + right) / 2.0, (top + bottom) / 2.0

        return {
            "room_r":  (right, mid_y,  Qt.CursorShape.SizeHorCursor),
            "room_l":  (left, mid_y,   Qt.CursorShape.SizeHorCursor),
            "room_t":  (mid_x, top,    Qt.CursorShape.SizeVerCursor),
            "room_b":  (mid_x, bottom, Qt.CursorShape.SizeVerCursor),
            "room_tr": (right, top,    Qt.CursorShape.SizeFDiagCursor),
            "room_tl": (left, top,     Qt.CursorShape.SizeBDiagCursor),
            "room_br": (right, bottom, Qt.CursorShape.SizeBDiagCursor),
            "room_bl": (left, bottom,  Qt.CursorShape.SizeFDiagCursor),
        }

    def _hit_test_handles(self, pos):
        if self.tool_mode != "select" or self.sim_mode:
            return None, None, None

        px, py = pos.x(), pos.y()

        if self.sel_room:
            for hid, (hx, hy, cursor) in self._get_room_handles().items():
                if abs(px - hx) <= 8 and abs(py - hy) <= 8:
                    return "room", hid, cursor

        for hid, (hx, hy, cursor, _) in self._get_border_handles().items():
            if abs(px - hx) <= 10 and abs(py - hy) <= 10:
                return "border", hid, cursor

        bx1, by1 = self.w2s(0, self.b_height)
        bx2, by2 = self.w2s(self.b_width, 0)
        left, top, right, bottom = min(bx1, bx2), min(by1, by2), max(bx1, bx2), max(by1, by2)

        if abs(px - right) <= 5 and top <= py <= bottom:
            return "border", "border_r", Qt.CursorShape.SizeHorCursor
        if abs(py - top) <= 5 and left <= px <= right:
            return "border", "border_t", Qt.CursorShape.SizeVerCursor
        if abs(px - left) <= 5 and top <= py <= bottom:
            return "border", "border_l", Qt.CursorShape.SizeHorCursor
        if abs(py - bottom) <= 5 and left <= px <= right:
            return "border", "border_b", Qt.CursorShape.SizeVerCursor

        return None, None, None

    def _snap_door_to_room_wall(self, wx, wy):
        best_dist = float("inf")
        best_res = (wx, wy, "south", "")

        all_rooms = list(self.rooms) + list(self.corridors)
        for r in all_rooms:
            if r.x <= wx <= r.x + r.width:
                d = abs(wy - r.y)
                if d < best_dist:
                    best_dist = d
                    best_res = (min(r.x + r.width - 1.0, max(r.x, wx)), r.y, "south", getattr(r, "id", ""))

            if r.x <= wx <= r.x + r.width:
                d = abs(wy - (r.y + r.height))
                if d < best_dist:
                    best_dist = d
                    best_res = (min(r.x + r.width - 1.0, max(r.x, wx)), r.y + r.height, "north", getattr(r, "id", ""))

            if r.y <= wy <= r.y + r.height:
                d = abs(wx - r.x)
                if d < best_dist:
                    best_dist = d
                    best_res = (r.x, min(r.y + r.height, max(r.y + 1.0, wy)), "west", getattr(r, "id", ""))

            if r.y <= wy <= r.y + r.height:
                d = abs(wx - (r.x + r.width))
                if d < best_dist:
                    best_dist = d
                    best_res = (r.x + r.width, min(r.y + r.height, max(r.y + 1.0, wy)), "east", getattr(r, "id", ""))

        return best_res

    def mousePressEvent(self, event):
        # Middle / Right / Spacebar Pan
        if event.button() in (Qt.MouseButton.RightButton, Qt.MouseButton.MiddleButton) or (event.button() == Qt.MouseButton.LeftButton and self._space_held):
            self._pan_start = event.position()
            self._is_panning = True
            self.setCursor(Qt.CursorShape.ClosedHandCursor)
            return

        # SIMULATION MODE INTERACTION: Drag virtual phone
        if self.sim_mode and event.button() == Qt.MouseButton.LeftButton:
            wx, wy = self.s2w(event.position().x(), event.position().y())
            clamped_x = max(0.0, min(self.b_width, wx))
            clamped_y = max(0.0, min(self.b_height, wy))
            self.phone_pos = (clamped_x, clamped_y)
            self._dragging_phone = True
            self.phoneMoved.emit(clamped_x, clamped_y)
            self.update()
            return

        # EDIT MODE INTERACTION
        if event.button() == Qt.MouseButton.LeftButton:
            if self.tool_mode == "select":
                target, handle, cursor = self._hit_test_handles(event.position())
                if target:
                    self._resizing_target = target
                    self._resizing_handle = handle
                    self._resizing_press_pos = event.position()
                    self._orig_b_width = self.b_width
                    self._orig_b_height = self.b_height
                    self._orig_pan_x = self.pan_x
                    self._orig_pan_y = self.pan_y
                    if target == "border":
                        self._orig_rooms_pos = [(r, r.x, r.y, [(sr, sr.x, sr.y) for sr in getattr(r, "sub_rooms", [])]) for r in self.rooms]
                        self._orig_doors_pos = [(d, d.x, d.y) for d in self.doors]
                        self._orig_windows_pos = [(w, w.x, w.y) for w in self.windows]
                        self._orig_furniture_pos = [(f, f.x, f.y) for f in self.furniture]
                    elif target == "room" and self.sel_room:
                        self._orig_room_state = (self.sel_room.x, self.sel_room.y, self.sel_room.width, self.sel_room.height)
                    self.update()
                    return

            wx, wy = self.s2w(event.position().x(), event.position().y())
            snapped_w = (self.snap(wx), self.snap(wy))

            if self.tool_mode in ("draw_room", "draw_corridor", "draw_subroom"):
                self._draw_start_w = snapped_w
                self._draw_curr_w = snapped_w
                self.update()
            elif self.tool_mode == "select":
                hit = None
                for r in reversed(self.rooms):
                    if r.x <= wx <= r.x + r.width and r.y <= wy <= r.y + r.height:
                        hit = r
                        break
                if not hit:
                    for c in reversed(self.corridors):
                        if c.x <= wx <= c.x + c.width and c.y <= wy <= c.y + c.height:
                            hit = c
                            break

                if hit:
                    if event.modifiers() & Qt.KeyboardModifier.ShiftModifier:
                        if hit in self.selected_items:
                            self.selected_items.remove(hit)
                            if self.sel_room == hit:
                                self.sel_room = self.selected_items[0] if self.selected_items else None
                        else:
                            self.selected_items.append(hit)
                            self.sel_room = hit
                    else:
                        if hit not in self.selected_items:
                            self.selected_items = [hit]
                        self.sel_room = hit

                    self._moving_room = hit
                    self._move_offset_w = (wx - hit.x, wy - hit.y)
                    self._moving_group_offsets = [(item, wx - item.x, wy - item.y) for item in self.selected_items]

                    self.roomSelected.emit(self.sel_room)
                    self.selectionChanged.emit(self.selected_items)
                    self.update()
                else:
                    if not (event.modifiers() & Qt.KeyboardModifier.ShiftModifier):
                        self.selected_items.clear()
                        self.sel_room = None
                        self.roomSelected.emit(None)
                        self.selectionChanged.emit([])

                    self._marquee_start_s = event.position()
                    self._marquee_curr_s = event.position()
                    self.update()
            elif self.tool_mode == "door":
                door_x, door_y, side, room_id = self._snap_door_to_room_wall(snapped_w[0], snapped_w[1])
                door_id = generate_unique_door_id(self.doors)
                door = Door(door_x, door_y, 1.0, side=side, room_id=room_id, door_id=door_id)
                self.doors.append(door)
                self.stateChanged.emit()
                self.update()
                msg = f"Placed Door [{door.id}] on {side.upper()} wall of Room {room_id or 'Corridor'}"
                self.statusMessage.emit(msg)
            elif self.tool_mode == "window":
                win = WindowSegment(snapped_w[0], snapped_w[1], 2.0, orientation="h")
                self.windows.append(win)
                self.stateChanged.emit()
                self.update()
                self.statusMessage.emit(f"Placed Window at ({win.x:.1f}m, {win.y:.1f}m)")

    def mouseMoveEvent(self, event):
        wx, wy = self.s2w(event.position().x(), event.position().y())
        self.cursorMoved.emit(wx, wy)

        # 1. Panning
        if self._is_panning and self._pan_start:
            delta = event.position() - self._pan_start
            self.pan_x += delta.x()
            self.pan_y += delta.y()
            self._pan_start = event.position()
            self._invalidate_grid_cache()
            self.update()
            return

        # 2. Virtual Phone Dragging in Sim Mode
        if self.sim_mode and self._dragging_phone:
            clamped_x = max(0.0, min(self.b_width, wx))
            clamped_y = max(0.0, min(self.b_height, wy))
            self.phone_pos = (clamped_x, clamped_y)
            self.phoneMoved.emit(clamped_x, clamped_y)
            self.update()
            return

        # 3. Resizing Outer Building Boundary
        if not self.sim_mode and self._resizing_target == "border" and self._resizing_press_pos:
            dx_px = event.position().x() - self._resizing_press_pos.x()
            dy_px = event.position().y() - self._resizing_press_pos.y()
            dx_m = dx_px / max(0.0001, self.scale)
            dy_m = -dy_px / max(0.0001, self.scale)
            h = self._resizing_handle

            new_w = self._orig_b_width
            new_h = self._orig_b_height
            new_pan_x = self._orig_pan_x
            new_pan_y = self._orig_pan_y
            shift_x = 0.0
            shift_y = 0.0

            if "r" in h:
                new_w = max(5.0, self.snap(self._orig_b_width + dx_m))
            elif "l" in h:
                new_w = max(5.0, self.snap(self._orig_b_width - dx_m))
                shift_x = new_w - self._orig_b_width
                new_pan_x = self._orig_pan_x - shift_x * self.scale

            if "t" in h:
                new_h = max(5.0, self.snap(self._orig_b_height + dy_m))
                new_pan_y = self._orig_pan_y - (new_h - self._orig_b_height) * self.scale
            elif "b" in h:
                new_h = max(5.0, self.snap(self._orig_b_height - dy_m))
                shift_y = new_h - self._orig_b_height

            self.b_width = new_w
            self.b_height = new_h
            self.pan_x = new_pan_x
            self.pan_y = new_pan_y
            self._invalidate_grid_cache()

            if self._orig_rooms_pos:
                for r, ox, oy, sub_list in self._orig_rooms_pos:
                    r.x = ox + shift_x
                    r.y = oy + shift_y
                    for sr, sox, soy in sub_list:
                        sr.x = sox + shift_x
                        sr.y = soy + shift_y

            if self._orig_doors_pos:
                for d, dox, doy in self._orig_doors_pos:
                    d.x = dox + shift_x
                    d.y = doy + shift_y

            if self._orig_windows_pos:
                for w, wox, woy in self._orig_windows_pos:
                    w.x = wox + shift_x
                    w.y = woy + shift_y

            if self._orig_furniture_pos:
                for f, fox, foy in self._orig_furniture_pos:
                    f.x = fox + shift_x
                    f.y = foy + shift_y

            area = self.b_width * self.b_height
            msg = f"Adjusting Boundary: {self.b_width:,.1f}m x {self.b_height:,.1f}m | Total Area={area:,.0f} m²"
            self.statusMessage.emit(msg)
            self.buildingResized.emit(self.b_width, self.b_height)
            self.update()
            return

        # 4. Resizing Selected Room Box
        elif not self.sim_mode and self._resizing_target == "room" and self.sel_room and self._orig_room_state and self._resizing_press_pos:
            ox, oy, ow, oh = self._orig_room_state
            dx_px = event.position().x() - self._resizing_press_pos.x()
            dy_px = event.position().y() - self._resizing_press_pos.y()
            dx_m = dx_px / max(0.0001, self.scale)
            dy_m = -dy_px / max(0.0001, self.scale)
            h = self._resizing_handle
            r = self.sel_room

            if "r" in h:
                r.width = max(0.5, min(self.b_width - ox, self.snap(ow + dx_m)))
            elif "l" in h:
                new_x = max(0.0, min(ox + ow - 0.5, self.snap(ox + dx_m)))
                r.x = new_x
                r.width = (ox + ow) - new_x

            if "t" in h:
                r.height = max(0.5, min(self.b_height - oy, self.snap(oh + dy_m)))
            elif "b" in h:
                new_y = max(0.0, min(oy + oh - 0.5, self.snap(oy + dy_m)))
                r.y = new_y
                r.height = (oy + oh) - new_y

            oversize_warn = " (⚠️ >20m on side!)" if (r.width > 20.0 or r.height > 20.0) else ""
            msg = f"Resizing '{r.name}': {r.width:.1f}m x {r.height:.1f}m | Area={r.area:,.1f} m²{oversize_warn}"
            self.statusMessage.emit(msg)
            self.roomModified.emit(r)
            self.update()
            return

        # 5. Drawing Preview
        if not self.sim_mode and self.tool_mode in ("draw_room", "draw_corridor", "draw_subroom") and self._draw_start_w:
            self._draw_curr_w = (self.snap(wx), self.snap(wy))
            self.update()
            return

        # 6. Marquee Box Multi-Select
        if not self.sim_mode and self._marquee_start_s:
            self._marquee_curr_s = event.position()
            self.update()
            return

        # 7. Moving Selected Items
        elif not self.sim_mode and self.tool_mode == "select" and (event.buttons() & Qt.MouseButton.LeftButton):
            if self._moving_room and self._move_offset_w:
                if len(self._moving_group_offsets) > 1:
                    base_item, bx_off, by_off = self._moving_group_offsets[0]
                    target_base_x = self.snap(wx - bx_off)
                    target_base_y = self.snap(wy - by_off)
                    delta_x = target_base_x - base_item.x
                    delta_y = target_base_y - base_item.y

                    if abs(delta_x) > 0.001 or abs(delta_y) > 0.001:
                        for itm, _, _ in self._moving_group_offsets:
                            itm.x = max(0.0, min(self.b_width - itm.width, itm.x + delta_x))
                            itm.y = max(0.0, min(self.b_height - itm.height, itm.y + delta_y))
                            for sr in getattr(itm, "sub_rooms", []):
                                sr.x += delta_x
                                sr.y += delta_y
                        self.roomModified.emit(self.sel_room)
                        self.update()
                else:
                    old_x, old_y = self._moving_room.x, self._moving_room.y
                    new_x = self.snap(wx - self._move_offset_w[0])
                    new_y = self.snap(wy - self._move_offset_w[1])
                    clamped_x = max(0.0, min(self.b_width - self._moving_room.width, new_x))
                    clamped_y = max(0.0, min(self.b_height - self._moving_room.height, new_y))
                    dx = clamped_x - old_x
                    dy = clamped_y - old_y
                    self._moving_room.x = clamped_x
                    self._moving_room.y = clamped_y
                    for sr in getattr(self._moving_room, "sub_rooms", []):
                        sr.x += dx
                        sr.y += dy
                    self.roomModified.emit(self._moving_room)
                    self.update()
                return

        # 8. Hovering
        hit_hover = None
        for r in reversed(self.rooms):
            if r.x <= wx <= r.x + r.width and r.y <= wy <= r.y + r.height:
                hit_hover = r
                break
        if not hit_hover:
            for c in reversed(self.corridors):
                if c.x <= wx <= c.x + c.width and c.y <= wy <= c.y + c.height:
                    hit_hover = c
                    break

        if hit_hover != self._hovered_room or (hit_hover and self._hover_pos_s != event.position()):
            self._hovered_room = hit_hover
            self._hover_pos_s = event.position() if hit_hover else None
            self.update()

        target, handle, cursor = self._hit_test_handles(event.position())
        if target and cursor and not self.sim_mode:
            self.setCursor(cursor)
            desc = "Drag handle to adjust boundary" if target == "border" else f"Drag handle to resize '{self.sel_room.name}'"
            self.statusMessage.emit(f"{desc} | Cursor: X={wx:,.1f}m, Y={wy:,.1f}m")
        else:
            if self._space_held:
                self.setCursor(Qt.CursorShape.OpenHandCursor)
            elif self.sim_mode:
                self.setCursor(Qt.CursorShape.PointingHandCursor)
            elif self.tool_mode == "select":
                self.setCursor(Qt.CursorShape.ArrowCursor)
            elif self.tool_mode in ("draw_room", "draw_corridor", "draw_subroom"):
                self.setCursor(Qt.CursorShape.CrossCursor)
            else:
                self.setCursor(Qt.CursorShape.PointingHandCursor)
            self.statusMessage.emit(f"Cursor: X={wx:,.1f}m, Y={wy:,.1f}m | Scale: 1m={self.scale:.1f}px")

    def mouseReleaseEvent(self, event):
        if event.button() in (Qt.MouseButton.RightButton, Qt.MouseButton.MiddleButton) or (event.button() == Qt.MouseButton.LeftButton and self._space_held):
            self._is_panning = False
            self._pan_start = None
            if self._space_held:
                self.setCursor(Qt.CursorShape.OpenHandCursor)
            return

        if self.sim_mode and self._dragging_phone:
            self._dragging_phone = False
            return

        if self._resizing_target:
            if self._resizing_target == "border":
                self.buildingResized.emit(self.b_width, self.b_height)
                self.stateChanged.emit()
                self.statusMessage.emit(f"Outer Boundary adjusted to {self.b_width:.1f}m x {self.b_height:.1f}m.")
            elif self._resizing_target == "room" and self.sel_room:
                self.roomModified.emit(self.sel_room)
                self.roomModifiedDone.emit(self.sel_room)
                self.stateChanged.emit()
                self.statusMessage.emit(f"Room '{self.sel_room.name}' resized to {self.sel_room.width:.1f}m x {self.sel_room.height:.1f}m.")
            self._resizing_target = None
            self._resizing_handle = None
            self._resizing_press_pos = None
            self._orig_room_state = None
            self._orig_rooms_pos = None
            self._orig_doors_pos = None
            self._orig_windows_pos = None
            self._orig_furniture_pos = None
            self.update()
            return

        if self._moving_room:
            self.roomModifiedDone.emit(self._moving_room)
            self.stateChanged.emit()
            self._moving_room = None
            self._move_offset_w = None
            self._moving_group_offsets.clear()

        if self._marquee_start_s and self._marquee_curr_s:
            p1 = self._marquee_start_s
            p2 = self._marquee_curr_s
            left = min(p1.x(), p2.x())
            top = min(p1.y(), p2.y())
            w = abs(p2.x() - p1.x())
            h = abs(p2.y() - p1.y())

            if w > 4 and h > 4:
                selected = []
                for r in self.rooms:
                    rx1, ry1 = self.w2s(r.x, r.y + r.height)
                    rx2, ry2 = self.w2s(r.x + r.width, r.y)
                    r_rect = QRectF(min(rx1, rx2), min(ry1, ry2), abs(rx2 - rx1), abs(ry2 - ry1))
                    if r_rect.intersects(QRectF(left, top, w, h)):
                        selected.append(r)

                for c in self.corridors:
                    cx1, cy1 = self.w2s(c.x, c.y + c.height)
                    cx2, cy2 = self.w2s(c.x + c.width, c.y)
                    c_rect = QRectF(min(cx1, cx2), min(cy1, cy2), abs(cx2 - cx1), abs(cy2 - cy1))
                    if c_rect.intersects(QRectF(left, top, w, h)):
                        selected.append(c)

                self.selected_items = selected
                self.sel_room = selected[0] if selected else None
                self.roomSelected.emit(self.sel_room)
                self.selectionChanged.emit(self.selected_items)
                self.statusMessage.emit(f"Selected {len(selected)} items.")

            self._marquee_start_s = None
            self._marquee_curr_s = None
            self.update()
            return

        if self.tool_mode == "draw_room" and self._draw_start_w and self._draw_curr_w:
            x1_w, y1_w = self._draw_start_w
            x2_w, y2_w = self._draw_curr_w

            rx = min(x1_w, x2_w)
            ry = min(y1_w, y2_w)
            rw = abs(x2_w - x1_w)
            rh = abs(y2_w - y1_w)

            rx = max(0.0, min(self.b_width - 0.5, rx))
            ry = max(0.0, min(self.b_height - 0.5, ry))
            rw = min(self.b_width - rx, rw)
            rh = min(self.b_height - ry, rh)

            if rw >= 0.5 and rh >= 0.5:
                rid = generate_unique_room_id(self.rooms)
                cat = self.active_category if self.active_category in ROOM_TYPES else "Classroom"
                color, _ = CAT_COLORS.get(cat, ("#eff6ff", "#2563eb"))
                name = f"{cat} {rid}"
                new_room = Room(name, rx, ry, rw, rh, color=color, category=cat, room_id=rid)
                self.rooms.append(new_room)
                self.sel_room = new_room
                self.selected_items = [new_room]
                self.stateChanged.emit()
                self.roomCreated.emit(new_room)
                msg = f"Created [{rid}] {name} ({rw:.1f}m x {rh:.1f}m)"
                if rw > 20.0 or rh > 20.0:
                    msg += " ⚠️ Warning: Side > 20m!"
                self.statusMessage.emit(msg)

            self._draw_start_w = None
            self._draw_curr_w = None
            self.update()

        elif self.tool_mode == "draw_corridor" and self._draw_start_w and self._draw_curr_w:
            x1_w, y1_w = self._draw_start_w
            x2_w, y2_w = self._draw_curr_w

            rx = min(x1_w, x2_w)
            ry = min(y1_w, y2_w)
            rw = abs(x2_w - x1_w)
            rh = abs(y2_w - y1_w)

            rx = max(0.0, min(self.b_width - 0.5, rx))
            ry = max(0.0, min(self.b_height - 0.5, ry))
            rw = min(self.b_width - rx, rw)
            rh = min(self.b_height - ry, rh)

            if rw >= 0.5 and rh >= 0.5:
                cid = generate_unique_corridor_id(self.corridors)
                corr = Corridor(rx, ry, rw, rh, corridor_id=cid, name=f"Corridor {cid}")
                self.corridors.append(corr)
                self.sel_room = corr
                self.selected_items = [corr]
                self.stateChanged.emit()
                self.roomCreated.emit(corr)
                self.statusMessage.emit(f"Created Walkable Corridor [{cid}] ({rw:.1f}m x {rh:.1f}m)")

            self._draw_start_w = None
            self._draw_curr_w = None
            self.update()

        elif self.tool_mode == "draw_subroom" and self._draw_start_w and self._draw_curr_w:
            x1_w, y1_w = self._draw_start_w
            x2_w, y2_w = self._draw_curr_w

            rx = min(x1_w, x2_w)
            ry = min(y1_w, y2_w)
            rw = abs(x2_w - x1_w)
            rh = abs(y2_w - y1_w)

            if rw >= 0.5 and rh >= 0.5 and self.sel_room and hasattr(self.sel_room, "add_sub_room"):
                sr = SubRoom(f"Sub-Room {len(self.sel_room.sub_rooms)+1}", rx, ry, rw, rh, color="#e0f7fa", category="Partition")
                self.sel_room.add_sub_room(sr)
                self.stateChanged.emit()
                self.roomModified.emit(self.sel_room)
                self.roomModifiedDone.emit(self.sel_room)
                self.statusMessage.emit(f"Added partition '{sr.name}' inside '{self.sel_room.name}'")

            self._draw_start_w = None
            self._draw_curr_w = None
            self.update()

        self._drag_start = None
        self._moving_room = None
        self._move_offset_w = None
        self._moving_group_offsets.clear()

    def mouseDoubleClickEvent(self, event):
        if not self.sim_mode and self.sel_room:
            from .pyqt_dialogs import PyQtEditRoomDialog
            if isinstance(self.sel_room, Room):
                dialog = PyQtEditRoomDialog(self.sel_room, self.rooms, self)
                if dialog.exec() == PyQtEditRoomDialog.DialogCode.Accepted:
                    self.stateChanged.emit()
                    self.roomModified.emit(self.sel_room)
                    self.roomModifiedDone.emit(self.sel_room)
                    self.update()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key.Key_Space and not self._space_held:
            self._space_held = True
            self.setCursor(Qt.CursorShape.OpenHandCursor)
            return

        # SIMULATION MODE: Walk virtual phone with Arrow keys
        if self.sim_mode:
            step = 4.0 if (event.modifiers() & Qt.KeyboardModifier.ShiftModifier) else 1.0
            px, py = self.phone_pos
            moved = False

            if event.key() == Qt.Key.Key_Left:
                px = max(0.0, px - step)
                moved = True
            elif event.key() == Qt.Key.Key_Right:
                px = min(self.b_width, px + step)
                moved = True
            elif event.key() == Qt.Key.Key_Up:
                py = min(self.b_height, py + step)
                moved = True
            elif event.key() == Qt.Key.Key_Down:
                py = max(0.0, py - step)
                moved = True

            if moved:
                self.phone_pos = (px, py)
                self.phoneMoved.emit(px, py)
                self.update()
                return

        # EDIT MODE: Nudge selected items with Arrow keys
        if not self.sim_mode and (self.sel_room or self.selected_items):
            step = 0.1 if (event.modifiers() & Qt.KeyboardModifier.ShiftModifier) else self.snap_grid
            items = self.selected_items if self.selected_items else [self.sel_room]
            nudged = False

            if event.key() == Qt.Key.Key_Left:
                for itm in items:
                    itm.x = max(0.0, round(itm.x - step, 2))
                nudged = True
            elif event.key() == Qt.Key.Key_Right:
                for itm in items:
                    itm.x = min(self.b_width - itm.width, round(itm.x + step, 2))
                nudged = True
            elif event.key() == Qt.Key.Key_Up:
                for itm in items:
                    itm.y = min(self.b_height - itm.height, round(itm.y + step, 2))
                nudged = True
            elif event.key() == Qt.Key.Key_Down:
                for itm in items:
                    itm.y = max(0.0, round(itm.y - step, 2))
                nudged = True

            if nudged:
                self.roomModified.emit(self.sel_room)
                self.roomModifiedDone.emit(self.sel_room)
                self.stateChanged.emit()
                self.update()
                return

        # Shortcuts
        if not self.sim_mode and (event.modifiers() & Qt.KeyboardModifier.ControlModifier):
            if event.key() == Qt.Key.Key_C:
                self.copy_selection()
                return
            elif event.key() == Qt.Key.Key_V:
                self.paste_selection()
                return
            elif event.key() == Qt.Key.Key_D:
                self.duplicate_selection()
                return

        if not self.sim_mode and event.key() in (Qt.Key.Key_Delete, Qt.Key.Key_Backspace):
            self.delete_selected()
        elif event.key() == Qt.Key.Key_Escape:
            self.set_tool_mode("select")
            self.selected_items.clear()
            self.sel_room = None
            self.roomSelected.emit(None)
            self.update()
        else:
            super().keyPressEvent(event)

    def keyReleaseEvent(self, event):
        if event.key() == Qt.Key.Key_Space:
            self._space_held = False
            self.setCursor(Qt.CursorShape.PointingHandCursor if self.sim_mode else (Qt.CursorShape.ArrowCursor if self.tool_mode == "select" else Qt.CursorShape.CrossCursor))
        else:
            super().keyReleaseEvent(event)

    def copy_selection(self):
        items = self.selected_items if self.selected_items else ([self.sel_room] if self.sel_room else [])
        if not items:
            return
        self._clipboard = [r.to_dict() for r in items if isinstance(r, Room)]
        self.statusMessage.emit(f"Copied {len(self._clipboard)} room(s) to clipboard.")

    def paste_selection(self):
        if not self._clipboard:
            return
        pasted = []
        for r_dict in self._clipboard:
            rid = generate_unique_room_id(self.rooms)
            rx = min(self.b_width - r_dict["width"], r_dict["x"] + 2.0)
            ry = min(self.b_height - r_dict["height"], r_dict["y"] + 2.0)
            name = f"{r_dict.get('category', 'Room')} {rid}"
            new_r = Room(
                name=name,
                x=rx,
                y=ry,
                width=r_dict["width"],
                height=r_dict["height"],
                color=r_dict.get("color", "#eff6ff"),
                category=r_dict.get("category", "Classroom"),
                room_id=rid
            )
            self.rooms.append(new_r)
            pasted.append(new_r)

        self.selected_items = pasted
        self.sel_room = pasted[0] if pasted else None
        self.stateChanged.emit()
        self.roomSelected.emit(self.sel_room)
        self.selectionChanged.emit(self.selected_items)
        self.update()
        self.statusMessage.emit(f"Pasted {len(pasted)} room(s).")

    def duplicate_selection(self):
        self.copy_selection()
        self.paste_selection()

    def delete_selected(self):
        items = list(self.selected_items) if self.selected_items else ([self.sel_room] if self.sel_room else [])
        if not items:
            return

        count = 0
        for itm in items:
            if itm in self.rooms:
                self.rooms.remove(itm)
                count += 1
            elif itm in self.corridors:
                self.corridors.remove(itm)
                count += 1

        self.sel_room = None
        self.selected_items.clear()
        self.stateChanged.emit()
        self.roomSelected.emit(None)
        self.selectionChanged.emit([])
        self.update()
        self.statusMessage.emit(f"Deleted {count} item(s).")

    def wheelEvent(self, event):
        factor = 1.15 if event.angleDelta().y() > 0 else (1.0 / 1.15)
        m_pos = event.position()
        wx, wy = self.s2w(m_pos.x(), m_pos.y())
        new_scale = max(0.02, min(150.0, self.scale * factor))
        self.scale = new_scale
        self.pan_x = m_pos.x() - wx * self.scale
        self.pan_y = m_pos.y() - (self.b_height - wy) * self.scale
        self._invalidate_grid_cache()
        self.update()

    def zoom_in(self):
        cx = self.width() / 2.0
        cy = self.height() / 2.0
        wx, wy = self.s2w(cx, cy)
        self.scale = min(150.0, self.scale * 1.25)
        self.pan_x = cx - wx * self.scale
        self.pan_y = cy - (self.b_height - wy) * self.scale
        self._invalidate_grid_cache()
        self.update()

    def zoom_out(self):
        cx = self.width() / 2.0
        cy = self.height() / 2.0
        wx, wy = self.s2w(cx, cy)
        self.scale = max(0.02, self.scale / 1.25)
        self.pan_x = cx - wx * self.scale
        self.pan_y = cy - (self.b_height - wy) * self.scale
        self._invalidate_grid_cache()
        self.update()

    def fit_view(self):
        w = max(400, self.width() or 1000)
        h = max(300, self.height() or 750)
        pad = 70.0
        sx = (w - 2 * pad) / max(1.0, self.b_width)
        sy = (h - 2 * pad) / max(1.0, self.b_height)
        self.scale = max(0.02, min(150.0, min(sx, sy) * 0.88))
        self.pan_x = (w - self.b_width * self.scale) / 2.0
        self.pan_y = (h - self.b_height * self.scale) / 2.0
        self._invalidate_grid_cache()
        self.update()

    def reset_view(self):
        self.fit_view()
        self.sel_room = None
        self.selected_items.clear()
        self.update()
