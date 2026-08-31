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
    statusMessage = pyqtSignal(str)

    def __init__(self, parent=None, b_width=40.0, b_height=30.0):
        super().__init__(parent)
        self.b_width = b_width
        self.b_height = b_height

        self.scale = 18.0
        self.pan_x = 40.0
        self.pan_y = 40.0

        # Interactive state
        self.tool_mode = "select"  # "select", "draw_room", "draw_subroom", "door", "window"
        self.active_category = "Classroom"
        self.active_color = "#eff6ff"
        self.snap_grid = 1.0       # Snap to 1.0 meter by default

        self.sel_room = None
        self._drag_start = None
        self._draw_start_w = None
        self._draw_curr_w = None
        self._moving_room = None
        self._move_offset_w = None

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

    def set_building_size(self, width, height):
        self.b_width = float(width)
        self.b_height = float(height)
        self.fit_view()

    def set_tool_mode(self, mode):
        self.tool_mode = mode
        if mode == "select":
            self.setCursor(Qt.CursorShape.ArrowCursor)
            self.statusMessage.emit("Select Mode: Click any room to inspect, drag to move, or press Delete to remove.")
        elif mode == "draw_room":
            self.setCursor(Qt.CursorShape.CrossCursor)
            self.statusMessage.emit("Draw Room Tool: Click and drag on the canvas to draw a new room.")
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

    def w2s(self, x, y):
        """World (meters) -> Screen (pixels)."""
        sx = self.pan_x + x * self.scale
        sy = self.pan_y + (self.b_height - y) * self.scale
        return sx, sy

    def s2w(self, sx, sy):
        """Screen (pixels) -> World (meters)."""
        wx = (sx - self.pan_x) / self.scale
        wy = self.b_height - (sy - self.pan_y) / self.scale
        return wx, wy

    def snap(self, val):
        if self.snap_grid > 0:
            return round(val / self.snap_grid) * self.snap_grid
        return val

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)

        # 1. Background
        painter.fillRect(self.rect(), QColor("#0f172a"))

        # 2. Outer Building Footprint Interior (Fill)
        bx1, by1 = self.w2s(0, self.b_height)
        bx2, by2 = self.w2s(self.b_width, 0)
        building_rect = QRectF(bx1, by1, bx2 - bx1, by2 - by1)
        painter.fillRect(building_rect, QColor("#f8fafc"))

        # 3. Grid Lines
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

        # 8. Outer Building Border (Thick double-line architectural boundary)
        self._draw_outer_border(painter, building_rect)

        # 9. Live Interactive Draw Preview
        if self._draw_start_w and self._draw_curr_w and self.tool_mode in ("draw_room", "draw_subroom"):
            self._draw_live_preview(painter)

        # 10. Compass & Scale Bar
        self._draw_compass(painter)
        self._draw_scale_bar(painter)

    def _draw_outer_border(self, painter, rect):
        # Outer Border Wall
        pen_outer = QPen(QColor("#0d47a1"), 4)
        painter.setPen(pen_outer)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRect(rect)

        # Corner Boundary Accent Markers
        corner_size = 12
        pen_accent = QPen(QColor("#0284c7"), 3)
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

        # Boundary Dimension Label
        area_sqm = self.b_width * self.b_height
        area_sqft = area_sqm * 10.7639
        lbl = f"OUTER BUILDING BORDER: {self.b_width:.1f}m WIDE x {self.b_height:.1f}m DEEP ({area_sqm:,.0f} m² / {area_sqft:,.0f} sq ft)"
        painter.setPen(QColor("#38bdf8"))
        painter.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
        painter.drawText(int(rect.left()) + 8, int(rect.bottom()) + 18, lbl)

    def _draw_grid(self, painter):
        step = 5 if max(self.b_width, self.b_height) > 60 else 1
        major_step = 20 if max(self.b_width, self.b_height) > 60 else 5

        for gx in range(0, int(self.b_width) + 1, step):
            x1, y1 = self.w2s(gx, 0)
            x2, y2 = self.w2s(gx, self.b_height)
            major = (gx % major_step == 0)
            pen = QPen(QColor("#cbd5e1" if major else "#f1f5f9"), 1.2 if major else 0.6)
            painter.setPen(pen)
            painter.drawLine(QPointF(x1, y1), QPointF(x2, y2))

            if major:
                painter.setPen(QColor("#64748b"))
                painter.setFont(QFont("Segoe UI", 7))
                painter.drawText(int(x1) - 10, int(y1) + 14, f"{gx}m")

        for gy in range(0, int(self.b_height) + 1, step):
            x1, y1 = self.w2s(0, gy)
            x2, y2 = self.w2s(self.b_width, gy)
            major = (gy % major_step == 0)
            pen = QPen(QColor("#cbd5e1" if major else "#f1f5f9"), 1.2 if major else 0.6)
            painter.setPen(pen)
            painter.drawLine(QPointF(x1, y1), QPointF(x2, y2))

            if major:
                painter.setPen(QColor("#64748b"))
                painter.setFont(QFont("Segoe UI", 7))
                painter.drawText(int(x1) - 26, int(y1) + 4, f"{gy}m")

    def _draw_rooms(self, painter):
        for r in self.rooms:
            cat = r.category
            _, border = CAT_COLORS.get(cat, ("#f8fafc", "#1e3a8a"))

            if r is self.sel_room:
                fill_color = QColor("#dbeafe")
                border_color = QColor("#1d4ed8")
                bw = 3.5
            else:
                fill_color = QColor(r.color)
                border_color = QColor(border)
                bw = 2.0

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

                    pen = QPen(QColor("#2563eb"), 1.5, Qt.PenStyle.DashLine)
                    painter.setPen(pen)
                    painter.setBrush(QBrush(QColor(sr.color)))
                    painter.drawRect(sr_rect)

                    if self.toggles["labels"] and (sx2 - sx1) >= 20 and (sy2 - sy1) >= 12:
                        painter.setPen(QColor("#0369a1"))
                        painter.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
                        painter.drawText(sr_rect, Qt.AlignmentFlag.AlignCenter, sr.name)

            # Room Label
            if self.toggles["labels"] and (x2 - x1) >= 25 and (y2 - y1) >= 15:
                painter.setPen(QColor("#0f172a"))
                painter.setFont(QFont("Segoe UI", 9, QFont.Weight.Bold))
                label_rect = QRectF(x1, y1 + (y2 - y1) * 0.2, x2 - x1, (y2 - y1) * 0.6)
                text = r.name
                if self.toggles["dims"]:
                    text += f"\n{r.width:.1f}m x {r.height:.1f}m ({r.area:.1f} m²)"
                painter.drawText(label_rect, Qt.AlignmentFlag.AlignCenter, text)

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
        pen = QPen(QColor("#0284c7"), 2.0, Qt.PenStyle.DashLine)
        painter.setPen(pen)
        painter.setBrush(QBrush(QColor(2, 132, 199, 45)))
        painter.drawRect(rect)

        # Dimension Badge
        badge_text = f"{rw:.1f}m x {rh:.1f}m  |  {rw*rh:.1f} m²"
        painter.setPen(QColor("#ffffff"))
        painter.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        painter.fillRect(int(sx1), int(sy1) - 20, int(len(badge_text) * 7.5), 18, QColor("#0f172a"))
        painter.drawText(int(sx1) + 4, int(sy1) - 6, badge_text)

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
            rect = QRectF(fx1, fy1, fx2 - fx1, fy2 - fy1)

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
        bar_m  = 10 if max(self.b_width, self.b_height) <= 60 else 25
        bar_px = bar_m * self.scale
        cx, cy = 130, 30
        painter.setPen(QPen(QColor("#38bdf8"), 3))
        painter.drawLine(QPointF(cx, cy), QPointF(cx + bar_px, cy))
        painter.setPen(QPen(QColor("#38bdf8"), 2))
        painter.drawLine(QPointF(cx, cy - 5), QPointF(cx, cy + 5))
        painter.drawLine(QPointF(cx + bar_px, cy - 5), QPointF(cx + bar_px, cy + 5))

        painter.setPen(QColor("#38bdf8"))
        painter.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        painter.drawText(int(cx + bar_px / 2) - 14, cy - 10, f"{bar_m} m")

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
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

        # Live Coordinate Readout in status
        self.statusMessage.emit(f"Cursor: X={wx:.1f}m, Y={wy:.1f}m  |  Mode: {self.tool_mode.upper()}  |  Active Category: {self.active_category}")

        if self.tool_mode in ("draw_room", "draw_subroom") and self._draw_start_w:
            self._draw_curr_w = (self.snap(wx), self.snap(wy))
            self.update()
        elif self.tool_mode == "select" and (event.buttons() & Qt.MouseButton.LeftButton):
            if self._moving_room and self._move_offset_w:
                # Drag-move room
                new_x = self.snap(wx - self._move_offset_w[0])
                new_y = self.snap(wy - self._move_offset_w[1])
                self._moving_room.x = max(0.0, min(self.b_width - self._moving_room.width, new_x))
                self._moving_room.y = max(0.0, min(self.b_height - self._moving_room.height, new_y))
                self.roomModified.emit(self._moving_room)
                self.update()
            elif self._drag_start:
                # Canvas Pan
                delta = event.position() - self._drag_start
                self.pan_x += delta.x()
                self.pan_y += delta.y()
                self._drag_start = event.position()
                self.update()

    def mouseReleaseEvent(self, event):
        if self.tool_mode == "draw_room" and self._draw_start_w and self._draw_curr_w:
            x1_w, y1_w = self._draw_start_w
            x2_w, y2_w = self._draw_curr_w

            rx = min(x1_w, x2_w)
            ry = min(y1_w, y2_w)
            rw = abs(x2_w - x1_w)
            rh = abs(y2_w - y1_w)

            if rw >= 1.0 and rh >= 1.0:
                from ..models.room import Room
                room_num = len(self.rooms) + 1
                color, _ = CAT_COLORS.get(self.active_category, ("#f8fafc", "#1e3a8a"))
                new_room = Room(f"Room {room_num}", rx, ry, rw, rh, color=color, category=self.active_category)
                self.rooms.append(new_room)
                self.sel_room = new_room
                self.roomCreated.emit(new_room)
                self.statusMessage.emit(f"Created '{new_room.name}' ({rw:.1f}m x {rh:.1f}m | {rw*rh:.1f} m²)")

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
        factor = 1.12 if event.angleDelta().y() > 0 else (1 / 1.12)
        m_pos = event.position()
        wx, wy = self.s2w(m_pos.x(), m_pos.y())
        self.scale *= factor
        self.scale = max(1.5, min(80.0, self.scale))
        self.pan_x = m_pos.x() - wx * self.scale
        self.pan_y = m_pos.y() - (self.b_height - wy) * self.scale
        self.update()

    def zoom_in(self):
        self.scale = min(80.0, self.scale * 1.2)
        self.update()

    def zoom_out(self):
        self.scale = max(1.5, self.scale / 1.2)
        self.update()

    def fit_view(self):
        w = self.width() or 900
        h = self.height() or 720
        sx = (w - 80) / self.b_width
        sy = (h - 80) / self.b_height
        self.scale = min(sx, sy)
        self.pan_x = 40.0
        self.pan_y = 40.0
        self.update()

    def reset_view(self):
        self.fit_view()
        self.sel_room = None
        self.update()
