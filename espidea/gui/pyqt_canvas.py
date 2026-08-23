"""
PyQt6 Architectural Canvas Engine
Renders High-DPI vector floor plans with crisp anti-aliasing, pan & zoom, and interactive room selection.
"""

import math
from PyQt6.QtCore import Qt, QPointF, QRectF, pyqtSignal
from PyQt6.QtGui import QPainter, QPen, QBrush, QColor, QFont, QPainterPath
from PyQt6.QtWidgets import QWidget

CAT_COLORS = {
    "Master Bedroom": ("#fff8e1", "#f9a825"),
    "Bedroom":        ("#fff3e0", "#fb8c00"),
    "Living/Kitchen": ("#fafafa", "#1565c0"),
    "Foyer":          ("#fff9c4", "#f57f17"),
    "Hallway":        ("#ede7f6", "#6a1b9a"),
    "Gym":            ("#e8f5e9", "#2e7d32"),
    "Garage":         ("#eceff1", "#546e7a"),
    "Utility":        ("#f3e5f5", "#8e24aa"),
    "Entertainment":  ("#e8eaf6", "#3949ab"),
    "Playroom":       ("#fce4ec", "#c62828"),
    "Outdoor":        ("#e8f5e9", "#388e3c"),
    "Room":           ("#f8fafc", "#1e3a8a"),
}

class ArchitecturalCanvas(QWidget):
    roomSelected = pyqtSignal(object)
    statusMessage = pyqtSignal(str)

    def __init__(self, parent=None, b_width=30.0, b_height=20.0):
        super().__init__(parent)
        self.b_width = b_width
        self.b_height = b_height

        self.scale = 38.0
        self.pan_x = 360.0
        self.pan_y = 30.0
        self._drag_start = None

        self.sel_room = None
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

    def set_data(self, rooms, doors, windows, furniture):
        self.rooms = rooms
        self.doors = doors
        self.windows = windows
        self.furniture = furniture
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

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing, True)
        painter.setRenderHint(QPainter.RenderHint.TextAntialiasing, True)

        # Background
        painter.fillRect(self.rect(), QColor("#f8fafc"))

        # ① Grid Lines
        if self.toggles["grid"]:
            self._draw_grid(painter)

        # ② Rooms & Sub-Rooms
        self._draw_rooms(painter)

        # ③ Windows
        if self.toggles["windows"]:
            self._draw_windows(painter)

        # ④ Doors & Swing Arcs
        if self.toggles["doors"]:
            self._draw_doors(painter)

        # ⑤ Furniture
        if self.toggles["furn"]:
            self._draw_furniture(painter)

        # ⑥ Outer Building Boundary
        bx1, by1 = self.w2s(0, self.b_height)
        bx2, by2 = self.w2s(self.b_width, 0)
        pen = QPen(QColor("#0d47a1"), 4)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawRect(QRectF(bx1, by1, bx2 - bx1, by2 - by1))

        # ⑦ Compass & Scale Bar
        self._draw_compass(painter)
        self._draw_scale_bar(painter)

    def _draw_grid(self, painter):
        for gx in range(int(self.b_width) + 1):
            x1, y1 = self.w2s(gx, 0)
            x2, y2 = self.w2s(gx, self.b_height)
            major = (gx % 5 == 0)
            pen = QPen(QColor("#dde1e7" if major else "#f0f2f5"), 1.5 if major else 0.8)
            painter.setPen(pen)
            painter.drawLine(QPointF(x1, y1), QPointF(x2, y2))

            if major:
                painter.setPen(QColor("#94a3b8"))
                painter.setFont(QFont("Segoe UI", 7))
                painter.drawText(int(x1) - 10, int(y1) + 14, f"{gx}m")

        for gy in range(int(self.b_height) + 1):
            x1, y1 = self.w2s(0, gy)
            x2, y2 = self.w2s(self.b_width, gy)
            major = (gy % 5 == 0)
            pen = QPen(QColor("#dde1e7" if major else "#f0f2f5"), 1.5 if major else 0.8)
            painter.setPen(pen)
            painter.drawLine(QPointF(x1, y1), QPointF(x2, y2))

            if major:
                painter.setPen(QColor("#94a3b8"))
                painter.setFont(QFont("Segoe UI", 7))
                painter.drawText(int(x1) - 22, int(y1) + 4, f"{gy}m")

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

                    if self.toggles["labels"]:
                        painter.setPen(QColor("#0369a1"))
                        painter.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
                        painter.drawText(sr_rect, Qt.AlignmentFlag.AlignCenter, sr.name)

            # Room Label
            if self.toggles["labels"]:
                painter.setPen(QColor("#0f172a"))
                painter.setFont(QFont("Segoe UI", 10, QFont.Weight.Bold))
                label_rect = QRectF(x1, y1 + (y2 - y1) * 0.25, x2 - x1, (y2 - y1) * 0.5)
                text = r.name
                if self.toggles["dims"]:
                    text += f"\n{r.width}m x {r.height}m ({r.area} m²)"
                painter.drawText(label_rect, Qt.AlignmentFlag.AlignCenter, text)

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
                painter.drawLine(QPointF(hx, hy), QPointF(ex, hy)) # wall gap

                painter.setPen(QPen(QColor("#ef4444"), 2.5))
                painter.drawLine(QPointF(hx, hy), QPointF(ex, hy)) # door leaf

                # Arc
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

            if self.toggles["labels"]:
                painter.setPen(QColor("#ffffff"))
                painter.setFont(QFont("Segoe UI", 7, QFont.Weight.Bold))
                painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, f.name)

    def _draw_compass(self, painter):
        cx, cy, r = 55, 55, 22
        painter.setPen(QPen(QColor("#475569"), 2))
        painter.setBrush(QBrush(QColor("#1e293b")))
        painter.drawEllipse(QPointF(cx, cy), r, r)

        # N arrow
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
        bar_m  = 5
        bar_px = bar_m * self.scale
        cx, cy = 130, 30
        painter.setPen(QPen(QColor("#1e293b"), 3))
        painter.drawLine(QPointF(cx, cy), QPointF(cx + bar_px, cy))
        painter.setPen(QPen(QColor("#1e293b"), 2))
        painter.drawLine(QPointF(cx, cy - 5), QPointF(cx, cy + 5))
        painter.drawLine(QPointF(cx + bar_px, cy - 5), QPointF(cx + bar_px, cy + 5))

        painter.setPen(QColor("#1e293b"))
        painter.setFont(QFont("Segoe UI", 8, QFont.Weight.Bold))
        painter.drawText(int(cx + bar_px / 2) - 10, cy - 10, f"{bar_m} m")

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_start = event.position()
            wx, wy = self.s2w(event.position().x(), event.position().y())
            hit = None
            for r in reversed(self.rooms):
                if r.x <= wx <= r.x + r.width and r.y <= wy <= r.y + r.height:
                    hit = r
                    break
            self.sel_room = hit
            self.roomSelected.emit(hit)
            self.update()

    def mouseMoveEvent(self, event):
        if self._drag_start and (event.buttons() & Qt.MouseButton.LeftButton):
            delta = event.position() - self._drag_start
            self.pan_x += delta.x()
            self.pan_y += delta.y()
            self._drag_start = event.position()
            self.update()

    def mouseReleaseEvent(self, event):
        self._drag_start = None

    def wheelEvent(self, event):
        factor = 1.12 if event.angleDelta().y() > 0 else (1 / 1.12)
        m_pos = event.position()
        wx, wy = self.s2w(m_pos.x(), m_pos.y())
        self.scale *= factor
        self.scale = max(8.0, min(200.0, self.scale))
        self.pan_x = m_pos.x() - wx * self.scale
        self.pan_y = m_pos.y() - (self.b_height - wy) * self.scale
        self.update()

    def zoom_in(self):
        self.scale = min(200.0, self.scale * 1.2)
        self.update()

    def zoom_out(self):
        self.scale = max(8.0, self.scale / 1.2)
        self.update()

    def fit_view(self):
        w = self.width() or 900
        h = self.height() or 720
        sx = (w - 80) / self.b_width
        sy = (h - 80) / self.b_height
        self.scale = min(sx, sy)
        self.pan_x = 40
        self.pan_y = 40
        self.update()

    def reset_view(self):
        self.scale = 38.0
        self.pan_x = 360.0
        self.pan_y = 30.0
        self.sel_room = None
        self.update()
