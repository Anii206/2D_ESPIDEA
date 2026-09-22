"""
PyQt6 Interactive Architectural Canvas Engine
Supports live interactive room drawing (click-and-drag), grid snapping,
outer building border customization, visual dimension previews, and element manipulation.
"""

import math
from PyQt6.QtCore import Qt, QPointF, QRectF, pyqtSignal
from PyQt6.QtGui import QPainter, QPen, QBrush, QColor, QFont, QPainterPath
from PyQt6.QtWidgets import QWidget

CAT_COLORS = {
    "Lecture Hall":   ("#f5f3ff", "#7c3aed"),
    "Laboratory":     ("#f0f9ff", "#0284c7"),
    "Faculty":        ("#fffbeb", "#d97706"),
    "Administration": ("#f1f5f9", "#475569"),
    "Library":        ("#ecfdf5", "#059669"),
    "Classroom":      ("#eff6ff", "#2563eb"),
    "Concourse":      ("#f8fafc", "#3b82f6"),
    "Foyer":          ("#fffbeb", "#f59e0b"),
    "Amenities":      ("#fce7f3", "#db2777"),
    "Outdoor":        ("#f0fdf4", "#16a34a"),
    "Room":           ("#f8fafc", "#1e3a8a"),
}

class ArchitecturalCanvas(QWidget):
    roomSelected = pyqtSignal(object)
    roomCreated = pyqtSignal(object)
    roomModified = pyqtSignal(object)
    roomModifiedDone = pyqtSignal(object)
    buildingResized = pyqtSignal(float, float)
    statusMessage = pyqtSignal(str)

    def __init__(self, parent=None, b_width=160.0, b_height=100.0):
        super().__init__(parent)
        self.b_width = float(b_width)
        self.b_height = float(b_height)

        self.scale = 7.0
        self.pan_x = 50.0
        self.pan_y = 50.0
        self._initial_fit_done = False

        # Interactive state
        self.tool_mode = "select"  # "select", "draw_room", "draw_subroom", "door", "window"
        self.active_category = "Classroom"
        self.active_color = "#eff6ff"
        self.snap_grid = 1.0       # Snap to 1.0 meter by default

        self.sel_room = None
        self._drag_start = None
        self._pan_start = None
        self._is_panning = False
        self._draw_start_w = None
        self._draw_curr_w = None
        self._moving_room = None
        self._move_offset_w = None

        # Interactive Boundary & Room Resizing State
        self._resizing_target = None     # "border" or "room"
        self._resizing_handle = None     # "border_r", "border_t", "room_br", etc.
        self._resizing_press_pos = None  # QPointF screen position at press
        self._orig_b_width = None
        self._orig_b_height = None
        self._orig_pan_x = None
        self._orig_pan_y = None
        self._orig_room_state = None     # (x, y, w, h)
        self._orig_rooms_pos = None
        self._orig_doors_pos = None
        self._orig_windows_pos = None
        self._orig_furniture_pos = None

        self.rooms = []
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
        }

        self.setMouseTracking(True)
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)

    def set_data(self, rooms, doors, windows, furniture):
        self.rooms = rooms
        self.doors = doors
        self.windows = windows
        self.furniture = furniture
        self.sel_room = None
        self.update()

    def set_building_size(self, width, height, auto_fit=False):
        old_h = self.b_height
        self.b_width = max(5.0, float(width))
        self.b_height = max(5.0, float(height))
        if auto_fit:
            self.fit_view()
        else:
            # Shift pan_y so world origin (0, 0) and existing rooms remain at the exact same screen location
            self.pan_y -= (self.b_height - old_h) * self.scale
            self.update()

    def set_snap_grid(self, snap_val):
        self.snap_grid = float(snap_val)
        self.update()

    def set_tool_mode(self, mode):
        self.tool_mode = mode
        if mode == "select":
            self.setCursor(Qt.CursorShape.ArrowCursor)
            self.statusMessage.emit("Select Mode: Click room to inspect/drag to move. Right-click or middle-click drag anywhere to Pan.")
        elif mode == "draw_room":
            self.setCursor(Qt.CursorShape.CrossCursor)
            self.statusMessage.emit("Draw Room Tool: Click and drag on the canvas to draw a new room/building.")
        elif mode == "draw_subroom":
            self.setCursor(Qt.CursorShape.CrossCursor)
            self.statusMessage.emit("Draw Partition Tool: Click and drag inside a room to add a sub-room partition.")
        elif mode == "door":
            self.setCursor(Qt.CursorShape.PointingHandCursor)
            self.statusMessage.emit("Door Tool: Click on a wall to place a door.")
        elif mode == "window":
            self.setCursor(Qt.CursorShape.PointingHandCursor)
            self.statusMessage.emit("Window Tool: Click on a wall to place a window.")
        self.update()

    def set_toggle(self, key, value):
        self.toggles[key] = bool(value)
        self.update()

    def showEvent(self, event):
        super().showEvent(event)
        if not self._initial_fit_done:
            self.fit_view()
            self._initial_fit_done = True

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

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)

        # 1. Canvas Deep Background
        painter.fillRect(self.rect(), QColor("#0f172a"))

        # 2. Outer Building Footprint Interior (Fill)
        bx1, by1 = self.w2s(0, self.b_height)
        bx2, by2 = self.w2s(self.b_width, 0)
        building_rect = QRectF(bx1, by1, bx2 - bx1, by2 - by1)
        painter.fillRect(building_rect, QColor("#f8fafc"))

        # 3. Dynamic Multi-Scale Grid Lines
        if self.toggles["grid"]:
            self._draw_grid(painter)

        # 4. Rooms & Sub-Rooms
        self._draw_rooms(painter)

        # 5. Windows
        if self.toggles["windows"]:
            self._draw_windows(painter)

        # 6. Doors & Swing Arcs
        if self.toggles["doors"]:
            self._draw_doors(painter)

        # 7. Furniture
        if self.toggles["furn"]:
            self._draw_furniture(painter)

        # 8. Outer Building Border (Architectural Boundary)
        self._draw_outer_border(painter, building_rect)

        # 9. Live Interactive Draw Preview
        if self._draw_start_w and self._draw_curr_w and self.tool_mode in ("draw_room", "draw_subroom"):
            self._draw_live_preview(painter)

        # 10. Compass & Scale Bar
        self._draw_compass(painter)
        self._draw_scale_bar(painter)

    def _get_border_handles(self):
        """Returns dict of handle_id -> (screen_x, screen_y, cursor, description) for the outer boundary."""
        bx1, by1 = self.w2s(0, self.b_height)
        bx2, by2 = self.w2s(self.b_width, 0)
        left, top, right, bottom = min(bx1, bx2), min(by1, by2), max(bx1, bx2), max(by1, by2)
        mid_x, mid_y = (left + right) / 2.0, (top + bottom) / 2.0

        return {
            "border_r":  (right, mid_y, Qt.CursorShape.SizeHorCursor, "Adjust Boundary Width / Length"),
            "border_t":  (mid_x, top,   Qt.CursorShape.SizeVerCursor, "Adjust Boundary Depth / Height"),
            "border_tr": (right, top,   Qt.CursorShape.SizeFDiagCursor, "Adjust Boundary Area (Length & Depth)"),
            "border_br": (right, bottom,Qt.CursorShape.SizeBDiagCursor, "Adjust Boundary Width"),
            "border_tl": (left, top,    Qt.CursorShape.SizeBDiagCursor, "Adjust Boundary Depth"),
            "border_b":  (mid_x, bottom,Qt.CursorShape.SizeVerCursor, "Adjust Boundary Depth (Bottom)"),
            "border_l":  (left, mid_y,  Qt.CursorShape.SizeHorCursor, "Adjust Boundary Width (Left)"),
            "border_bl": (left, bottom, Qt.CursorShape.SizeFDiagCursor, "Adjust Boundary Area"),
        }

    def _get_room_handles(self):
        """Returns dict of handle_id -> (screen_x, screen_y, cursor) for currently selected room."""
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
        """Checks if screen pos (QPointF) is on a resize handle or outer border edge in select mode."""
        if self.tool_mode != "select":
            return None, None, None

        px, py = pos.x(), pos.y()

        # 1. Check selected room handles first
        if self.sel_room:
            for hid, (hx, hy, cursor) in self._get_room_handles().items():
                if abs(px - hx) <= 8 and abs(py - hy) <= 8:
                    return "room", hid, cursor

        # 2. Check outer boundary handles
        for hid, (hx, hy, cursor, _) in self._get_border_handles().items():
            if abs(px - hx) <= 10 and abs(py - hy) <= 10:
                return "border", hid, cursor

        # 3. Check outer boundary edges (proximity <= 5px)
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

    def _draw_outer_border(self, painter, rect):
        # Outer Border Wall
        pen_outer = QPen(QColor("#0d47a1"), 3.5)
        painter.setPen(pen_outer)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRect(rect)

        # Corner Boundary Accent Markers
        corner_size = 14
        pen_accent = QPen(QColor("#0284c7"), 2.5)
        painter.setPen(pen_accent)
        # Top-Left
        painter.drawLine(int(rect.left()), int(rect.top()), int(rect.left() + corner_size), int(rect.top()))
        painter.drawLine(int(rect.left()), int(rect.top()), int(rect.left()), int(rect.top() + corner_size))
        # Top-Right
        painter.drawLine(int(rect.right()), int(rect.top()), int(rect.right() - corner_size), int(rect.top()))
        painter.drawLine(int(rect.right()), int(rect.top()), int(rect.right()), int(rect.top() + corner_size))
        # Bottom-Left
        painter.drawLine(int(rect.left()), int(rect.bottom()), int(rect.left() + corner_size), int(rect.bottom()))
        painter.drawLine(int(rect.left()), int(rect.bottom()), int(rect.left()), int(rect.bottom() - corner_size))
        # Bottom-Right
        painter.drawLine(int(rect.right()), int(rect.bottom()), int(rect.right() - corner_size), int(rect.bottom()))
        painter.drawLine(int(rect.right()), int(rect.bottom()), int(rect.right()), int(rect.bottom() - corner_size))

        # Interactive Boundary Resize Grip Handles (White Box boundary adjusters)
        handles = self._get_border_handles()
        handle_size = 10.0
        for hid, (hx, hy, _, _) in handles.items():
            is_active = (self._resizing_handle == hid)
            h_rect = QRectF(hx - handle_size / 2, hy - handle_size / 2, handle_size, handle_size)
            painter.setPen(QPen(QColor("#b45309" if is_active else "#0284c7"), 1.8))
            painter.setBrush(QBrush(QColor("#fef08a" if is_active else "#ffffff")))
            painter.drawRect(h_rect)

        # Boundary Dimension Label
        area_sqm = self.b_width * self.b_height
        area_sqft = area_sqm * 10.7639
        area_ha = area_sqm / 10000.0
        area_acres = area_sqm / 4046.86

        if area_sqm >= 10000:
            lbl = f"OUTER BOUNDARY: {self.b_width:,.1f}m WIDE x {self.b_height:,.1f}m DEEP ({area_sqm:,.0f} m² / {area_ha:.2f} ha / {area_acres:.2f} acres)"
        else:
            lbl = f"OUTER BOUNDARY: {self.b_width:,.1f}m WIDE x {self.b_height:,.1f}m DEEP ({area_sqm:,.0f} m² / {area_sqft:,.0f} sq ft)"

        painter.setPen(QColor("#38bdf8"))
        painter.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        painter.drawText(int(rect.left()) + 8, int(rect.bottom()) + 18, lbl)

    def _draw_grid(self, painter):
        # Adaptive level-of-detail grid with finer subdivisions (smaller grid boxes)
        px_per_m = max(0.0001, self.scale)
        raw_step = 10.0 / px_per_m

        nice_steps = [0.1, 0.2, 0.5, 1.0, 2.0, 2.5, 5.0, 10.0, 20.0, 25.0, 50.0, 100.0, 200.0, 500.0]
        step = nice_steps[-1]
        for s in nice_steps:
            if s >= raw_step:
                step = s
                break

        major_step = step * 5
        if step in (2.0, 20.0, 200.0):
            major_step = step * 5
        elif step in (2.5, 25.0):
            major_step = step * 4

        # Vertical grid lines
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
                lbl_str = f"{curr_x:g}m"
                painter.drawText(int(x1) - 10, int(y1) + 14, lbl_str)

            curr_x += step

        # Horizontal grid lines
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
                lbl_str = f"{curr_y:g}m"
                painter.drawText(int(x1) - 34, int(y1) + 4, lbl_str)

            curr_y += step

    def _draw_rooms(self, painter):
        for r in self.rooms:
            cat = r.category
            _, border = CAT_COLORS.get(cat, ("#f8fafc", "#1e3a8a"))

            if r is self.sel_room:
                fill_color = QColor("#dbeafe")
                border_color = QColor("#1d4ed8")
                bw = 2.0
            else:
                fill_color = QColor(r.color)
                border_color = QColor(border)
                bw = 1.2

            x1, y1 = self.w2s(r.x, r.y + r.height)
            x2, y2 = self.w2s(r.x + r.width, r.y)
            rect = QRectF(x1, y1, x2 - x1, y2 - y1)

            painter.setPen(QPen(border_color, bw))
            painter.setBrush(QBrush(fill_color))
            painter.drawRect(rect)

            # Sub-rooms
            if self.toggles["sub"]:
                for sr in r.sub_rooms:
                    sx1, sy1 = self.w2s(sr.x, sr.y + sr.height)
                    sx2, sy2 = self.w2s(sr.x + sr.width, sr.y)
                    sr_rect = QRectF(sx1, sy1, sx2 - sx1, sy2 - sy1)

                    pen = QPen(QColor("#2563eb"), 1.0, Qt.PenStyle.DashLine)
                    painter.setPen(pen)
                    painter.setBrush(QBrush(QColor(sr.color)))
                    painter.drawRect(sr_rect)

                    if self.toggles["labels"] and (sx2 - sx1) >= 22 and (sy2 - sy1) >= 10:
                        painter.setPen(QColor("#0369a1"))
                        painter.setFont(QFont("Segoe UI", 7, QFont.Weight.Bold))
                        painter.drawText(sr_rect, Qt.AlignmentFlag.AlignCenter, sr.name)

            # Room Label
            if self.toggles["labels"] and (x2 - x1) >= 18 and (y2 - y1) >= 10:
                painter.setPen(QColor("#0f172a"))
                painter.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
                label_rect = QRectF(x1, y1 + (y2 - y1) * 0.15, x2 - x1, (y2 - y1) * 0.7)
                text = r.name
                if self.toggles["dims"] and (y2 - y1) >= 24 and (x2 - x1) >= 28:
                    text += f"\n{r.width:.1f}m x {r.height:.1f}m ({r.area:,.1f} m²)"
                painter.drawText(label_rect, Qt.AlignmentFlag.AlignCenter, text)

            # Draw Room Resize Handles for Selected Room
            if r is self.sel_room:
                room_handles = self._get_room_handles()
                r_handle_size = 7.0
                for rh_id, (rx, ry, _) in room_handles.items():
                    is_active = (self._resizing_handle == rh_id)
                    rh_rect = QRectF(rx - r_handle_size / 2, ry - r_handle_size / 2, r_handle_size, r_handle_size)
                    painter.setPen(QPen(QColor("#1d4ed8"), 1.5))
                    painter.setBrush(QBrush(QColor("#fef08a" if is_active else "#ffffff")))
                    painter.drawRect(rh_rect)

    def _draw_live_preview(self, painter):
        x1_w, y1_w = self._draw_start_w
        x2_w, y2_w = self._draw_curr_w

        rx = min(x1_w, x2_w)
        ry = min(y1_w, y2_w)
        rw = abs(x2_w - x1_w)
        rh = abs(y2_w - y1_w)

        sx1, sy1 = self.w2s(rx, ry + rh)
        sx2, sy2 = self.w2s(rx + rw, ry)
        rect = QRectF(sx1, sy1, sx2 - sx1, sy2 - sy1)

        # Semi-transparent dashed preview
        pen = QPen(QColor("#0284c7"), 1.5, Qt.PenStyle.DashLine)
        painter.setPen(pen)
        painter.setBrush(QBrush(QColor(2, 132, 199, 45)))
        painter.drawRect(rect)

        # Dimension Badge
        badge_text = f"{rw:.1f}m x {rh:.1f}m  |  {rw*rh:,.1f} m²"
        painter.setPen(QColor("#ffffff"))
        painter.setFont(QFont("Segoe UI", 7, QFont.Weight.Bold))
        badge_w = int(len(badge_text) * 6.5)
        painter.fillRect(int(sx1), int(sy1) - 17, badge_w, 15, QColor("#0f172a"))
        painter.drawText(int(sx1) + 3, int(sy1) - 5, badge_text)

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

    def _draw_doors(self, painter):
        for d in self.doors:
            dw = d.width * self.scale
            painter.setPen(QPen(QColor("#f8fafc"), 6))

            if d.orientation == "h":
                hx, hy = self.w2s(d.x, d.y)
                ex, _  = self.w2s(d.x + d.width, d.y)
                painter.drawLine(QPointF(hx, hy), QPointF(ex, hy))

                painter.setPen(QPen(QColor("#ef4444"), 2.5))
                painter.drawLine(QPointF(hx, hy), QPointF(ex, hy))

                pen = QPen(QColor("#fca5a5"), 1.2, Qt.PenStyle.DashLine)
                painter.setPen(pen)
                painter.setBrush(Qt.BrushStyle.NoBrush)
                sd = d.swing_dir
                start_angle = 0 if sd > 0 else 90
                painter.drawArc(QRectF(hx - dw, hy - dw, dw * 2, dw * 2), start_angle * 16, 90 * 16)
            else:
                hx, hy = self.w2s(d.x, d.y)
                _,  ey = self.w2s(d.x, d.y - d.width)
                painter.drawLine(QPointF(hx, hy), QPointF(hx, ey))

                painter.setPen(QPen(QColor("#ef4444"), 2.5))
                painter.drawLine(QPointF(hx, hy), QPointF(hx, ey))

                pen = QPen(QColor("#fca5a5"), 1.2, Qt.PenStyle.DashLine)
                painter.setPen(pen)
                painter.setBrush(Qt.BrushStyle.NoBrush)
                sd = d.swing_dir
                start_angle = 270 if sd > 0 else 180
                painter.drawArc(QRectF(hx - dw, hy - dw, dw * 2, dw * 2), start_angle * 16, 90 * 16)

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
        candidate_bars = [500, 200, 100, 50, 25, 20, 10, 5, 2, 1]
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

    def mousePressEvent(self, event):
        # Middle click or Right click pan anywhere
        if event.button() in (Qt.MouseButton.RightButton, Qt.MouseButton.MiddleButton):
            self._pan_start = event.position()
            self._is_panning = True
            return

        if event.button() == Qt.MouseButton.LeftButton:
            # Check interactive resize handles first in select mode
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
                        self._orig_rooms_pos = [(r, r.x, r.y, [(sr, sr.x, sr.y) for sr in r.sub_rooms]) for r in self.rooms]
                        self._orig_doors_pos = [(d, d.x, d.y) for d in self.doors]
                        self._orig_windows_pos = [(w, w.x, w.y) for w in self.windows]
                        self._orig_furniture_pos = [(f, f.x, f.y) for f in self.furniture]
                    elif target == "room" and self.sel_room:
                        self._orig_room_state = (self.sel_room.x, self.sel_room.y, self.sel_room.width, self.sel_room.height)
                    self.update()
                    return

            wx, wy = self.s2w(event.position().x(), event.position().y())
            snapped_w = (self.snap(wx), self.snap(wy))

            if self.tool_mode in ("draw_room", "draw_subroom"):
                self._draw_start_w = snapped_w
                self._draw_curr_w = snapped_w
                self.update()
            elif self.tool_mode == "select":
                self._drag_start = event.position()
                hit = None
                for r in reversed(self.rooms):
                    if r.x <= wx <= r.x + r.width and r.y <= wy <= r.y + r.height:
                        hit = r
                        break
                self.sel_room = hit
                if hit:
                    self._moving_room = hit
                    self._move_offset_w = (wx - hit.x, wy - hit.y)
                self.roomSelected.emit(hit)
                self.update()
            elif self.tool_mode == "door":
                from ..models.elements import Door
                door = Door(snapped_w[0], snapped_w[1], 1.2, orientation="h")
                self.doors.append(door)
                self.update()
                self.statusMessage.emit(f"Placed Door at ({door.x:.1f}m, {door.y:.1f}m)")
            elif self.tool_mode == "window":
                from ..models.elements import WindowSegment
                win = WindowSegment(snapped_w[0], snapped_w[1], 2.0, orientation="h")
                self.windows.append(win)
                self.update()
                self.statusMessage.emit(f"Placed Window at ({win.x:.1f}m, {win.y:.1f}m)")

    def mouseMoveEvent(self, event):
        wx, wy = self.s2w(event.position().x(), event.position().y())

        # 1. Panning with Middle or Right button
        if self._is_panning and self._pan_start:
            delta = event.position() - self._pan_start
            self.pan_x += delta.x()
            self.pan_y += delta.y()
            self._pan_start = event.position()
            self.update()
            return

        # 2. Resizing Outer Building Boundary (White Box) - Zero Glitch Delta Math
        if self._resizing_target == "border" and self._resizing_press_pos:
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

            # Width adjustments (Right / Left)
            if "r" in h:
                new_w = max(5.0, self.snap(self._orig_b_width + dx_m))
            elif "l" in h:
                new_w = max(5.0, self.snap(self._orig_b_width - dx_m))
                shift_x = new_w - self._orig_b_width
                new_pan_x = self._orig_pan_x - shift_x * self.scale

            # Height adjustments (Top / Bottom)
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

            # Update coordinates of all existing elements relative to new origin so they remain anchored on screen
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
            ha = area / 10000.0
            acres = area / 4046.86
            msg = f"Adjusting Outer Boundary: Width={self.b_width:,.1f}m x Depth={self.b_height:,.1f}m  |  Total Area={area:,.0f} m² ({ha:.2f} ha / {acres:.1f} acres)"
            self.statusMessage.emit(msg)
            self.buildingResized.emit(self.b_width, self.b_height)
            self.update()
            return

        # 3. Resizing Selected Room Box - Zero Glitch Delta Math
        elif self._resizing_target == "room" and self.sel_room and self._orig_room_state and self._resizing_press_pos:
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

            msg = f"Adjusting Room '{r.name}': {r.width:.1f}m x {r.height:.1f}m  |  Area={r.area:,.1f} m²"
            self.statusMessage.emit(msg)
            self.roomModified.emit(r)
            self.update()
            return

        # 4. Drawing Preview
        if self.tool_mode in ("draw_room", "draw_subroom") and self._draw_start_w:
            self._draw_curr_w = (self.snap(wx), self.snap(wy))
            self.update()
            return

        # 5. Moving Rooms or Left-Click Canvas Pan
        elif self.tool_mode == "select" and (event.buttons() & Qt.MouseButton.LeftButton):
            if self._moving_room and self._move_offset_w:
                old_x, old_y = self._moving_room.x, self._moving_room.y
                new_x = self.snap(wx - self._move_offset_w[0])
                new_y = self.snap(wy - self._move_offset_w[1])
                clamped_x = max(0.0, min(self.b_width - self._moving_room.width, new_x))
                clamped_y = max(0.0, min(self.b_height - self._moving_room.height, new_y))
                dx = clamped_x - old_x
                dy = clamped_y - old_y
                self._moving_room.x = clamped_x
                self._moving_room.y = clamped_y
                for sr in self._moving_room.sub_rooms:
                    sr.x += dx
                    sr.y += dy
                self.roomModified.emit(self._moving_room)
                self.update()
                return
            elif self._drag_start:
                # Canvas Left-Click Pan in select mode
                delta = event.position() - self._drag_start
                self.pan_x += delta.x()
                self.pan_y += delta.y()
                self._drag_start = event.position()
                self.update()
                return

        # 6. Hovering / Cursor update
        target, handle, cursor = self._hit_test_handles(event.position())
        if target and cursor:
            self.setCursor(cursor)
            if target == "border":
                desc = "Drag handle to adjust outer boundary area"
            else:
                desc = f"Drag handle to resize room '{self.sel_room.name}'"
            self.statusMessage.emit(f"{desc}  |  Cursor: X={wx:,.1f}m, Y={wy:,.1f}m")
        else:
            if self.tool_mode == "select":
                self.setCursor(Qt.CursorShape.ArrowCursor)
            elif self.tool_mode in ("draw_room", "draw_subroom"):
                self.setCursor(Qt.CursorShape.CrossCursor)
            else:
                self.setCursor(Qt.CursorShape.PointingHandCursor)
            self.statusMessage.emit(f"Cursor: X={wx:,.1f}m, Y={wy:,.1f}m  |  Zoom: 1m={self.scale:.1f}px  |  Boundary: {self.b_width:.1f}m x {self.b_height:.1f}m ({self.b_width*self.b_height:,.0f} m²)")

    def mouseReleaseEvent(self, event):
        if event.button() in (Qt.MouseButton.RightButton, Qt.MouseButton.MiddleButton):
            self._is_panning = False
            self._pan_start = None
            return

        if self._resizing_target:
            if self._resizing_target == "border":
                self.buildingResized.emit(self.b_width, self.b_height)
                self.statusMessage.emit(f"Outer Boundary adjusted to {self.b_width:.1f}m x {self.b_height:.1f}m ({self.b_width*self.b_height:,.0f} m²).")
            elif self._resizing_target == "room" and self.sel_room:
                self.roomModified.emit(self.sel_room)
                self.roomModifiedDone.emit(self.sel_room)
                self.statusMessage.emit(f"Room '{self.sel_room.name}' resized to {self.sel_room.width:.1f}m x {self.sel_room.height:.1f}m ({self.sel_room.area:,.1f} m²).")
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
            self._moving_room = None
            self._move_offset_w = None

        if self.tool_mode == "draw_room" and self._draw_start_w and self._draw_curr_w:
            x1_w, y1_w = self._draw_start_w
            x2_w, y2_w = self._draw_curr_w

            rx = min(x1_w, x2_w)
            ry = min(y1_w, y2_w)
            rw = abs(x2_w - x1_w)
            rh = abs(y2_w - y1_w)

            if rw >= 0.5 and rh >= 0.5:
                from ..models.room import Room
                room_num = len(self.rooms) + 1
                color, _ = CAT_COLORS.get(self.active_category, ("#f8fafc", "#1e3a8a"))
                new_room = Room(f"Room {room_num}", rx, ry, rw, rh, color=color, category=self.active_category)
                self.rooms.append(new_room)
                self.sel_room = new_room
                self.roomCreated.emit(new_room)
                self.statusMessage.emit(f"Created '{new_room.name}' ({rw:.1f}m x {rh:.1f}m | {rw*rh:,.1f} m²)")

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

            if rw >= 0.5 and rh >= 0.5 and self.sel_room:
                from ..models.room import SubRoom
                sr = SubRoom(f"Sub-Room {len(self.sel_room.sub_rooms)+1}", rx, ry, rw, rh, color="#e0f7fa", category="Partition")
                self.sel_room.add_sub_room(sr)
                self.roomModified.emit(self.sel_room)
                self.roomModifiedDone.emit(self.sel_room)
                self.statusMessage.emit(f"Added partition '{sr.name}' inside '{self.sel_room.name}'")

            self._draw_start_w = None
            self._draw_curr_w = None
            self.update()

        self._drag_start = None
        self._moving_room = None
        self._move_offset_w = None

    def mouseDoubleClickEvent(self, event):
        if self.sel_room:
            from .pyqt_dialogs import PyQtEditRoomDialog
            dialog = PyQtEditRoomDialog(self.sel_room, self)
            if dialog.exec() == PyQtEditRoomDialog.DialogCode.Accepted:
                self.roomModified.emit(self.sel_room)
                self.update()

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Delete, Qt.Key.Key_Backspace):
            self.delete_selected()
        elif event.key() == Qt.Key.Key_Escape:
            self.set_tool_mode("select")
        else:
            super().keyPressEvent(event)

    def delete_selected(self):
        if self.sel_room and self.sel_room in self.rooms:
            name = self.sel_room.name
            self.rooms.remove(self.sel_room)
            self.sel_room = None
            self.roomSelected.emit(None)
            self.roomModified.emit(None)
            self.update()
            self.statusMessage.emit(f"Deleted room '{name}'.")

    def wheelEvent(self, event):
        factor = 1.15 if event.angleDelta().y() > 0 else (1.0 / 1.15)
        m_pos = event.position()
        wx, wy = self.s2w(m_pos.x(), m_pos.y())
        new_scale = max(0.02, min(150.0, self.scale * factor))
        self.scale = new_scale
        self.pan_x = m_pos.x() - wx * self.scale
        self.pan_y = m_pos.y() - (self.b_height - wy) * self.scale
        self.update()

    def zoom_in(self):
        cx = self.width() / 2.0
        cy = self.height() / 2.0
        wx, wy = self.s2w(cx, cy)
        self.scale = min(150.0, self.scale * 1.25)
        self.pan_x = cx - wx * self.scale
        self.pan_y = cy - (self.b_height - wy) * self.scale
        self.update()

    def zoom_out(self):
        cx = self.width() / 2.0
        cy = self.height() / 2.0
        wx, wy = self.s2w(cx, cy)
        self.scale = max(0.02, self.scale / 1.25)
        self.pan_x = cx - wx * self.scale
        self.pan_y = cy - (self.b_height - wy) * self.scale
        self.update()

    def fit_view(self):
        w = max(400, self.width() or 1000)
        h = max(300, self.height() or 750)
        pad = 80.0
        sx = (w - 2 * pad) / max(1.0, self.b_width)
        sy = (h - 2 * pad) / max(1.0, self.b_height)
        self.scale = max(0.02, min(150.0, min(sx, sy) * 0.85))
        self.pan_x = (w - self.b_width * self.scale) / 2.0
        self.pan_y = (h - self.b_height * self.scale) / 2.0
        self.update()

    def reset_view(self):
        self.fit_view()
        self.sel_room = None
        self.update()
