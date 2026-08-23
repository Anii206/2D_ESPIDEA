"""
PyQt6 Architectural Canvas Engine - Walls, Doors & Windows
Renders High-DPI vector floor plans showing walls, doors, and windows.
"""

from PyQt6.QtCore import Qt, QPointF, QRectF, pyqtSignal
from PyQt6.QtGui import QPainter, QPen, QBrush, QColor
from PyQt6.QtWidgets import QWidget

class ArchitecturalCanvas(QWidget):
    elementSelected = pyqtSignal(object)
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

        self.sel_elem = None
        self.sel_room = None
        self.walls = []
        self.doors = []
        self.windows = []
        self.furniture = []
        self.rooms = []

        self.toggles = {
            "walls": True,
            "doors": True,
            "windows": True,
        }

        self.setMouseTracking(True)

    def set_data(self, walls, doors, windows, furniture=None):
        self.walls = walls
        self.doors = doors
        self.windows = windows
        self.furniture = furniture or []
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

        # ① Walls
        if self.toggles.get("walls", True):
            self._draw_walls(painter)

        # ② Doors & Swing Arcs
        if self.toggles.get("doors", True):
            self._draw_doors(painter)

        # ③ Windows
        if self.toggles.get("windows", True):
            self._draw_windows(painter)

    def _draw_walls(self, painter):
        for w in self.walls:
            x1, y1 = self.w2s(w.x1, w.y1)
            x2, y2 = self.w2s(w.x2, w.y2)
            is_selected = (w is self.sel_elem)
            color = QColor("#f59e0b" if is_selected else ("#0f172a" if w.wall_type == "exterior" else "#334155"))
            width = 4.5 if w.wall_type == "exterior" else 3.0
            pen = QPen(color, width)
            pen.setCapStyle(Qt.PenCapStyle.SquareCap)
            painter.setPen(pen)
            painter.drawLine(QPointF(x1, y1), QPointF(x2, y2))

    def _draw_doors(self, painter):
        for d in self.doors:
            dw = d.width * self.scale
            is_selected = (d is self.sel_elem)
            leaf_color = QColor("#f59e0b" if is_selected else "#ef4444")
            arc_color = QColor("#fde68a" if is_selected else "#fca5a5")
            bw = 3.5 if is_selected else 2.5

            if d.orientation == "h":
                hx, hy = self.w2s(d.x, d.y)
                ex, _  = self.w2s(d.x + d.width, d.y)

                # Wall opening gap
                painter.setPen(QPen(QColor("#f8fafc"), 6))
                painter.drawLine(QPointF(hx, hy), QPointF(ex, hy))

                # Door leaf
                painter.setPen(QPen(leaf_color, bw))
                painter.drawLine(QPointF(hx, hy), QPointF(ex, hy))

                # Arc
                pen = QPen(arc_color, 1.2, Qt.PenStyle.DashLine)
                painter.setPen(pen)
                painter.setBrush(Qt.BrushStyle.NoBrush)
                sd = d.swing_dir
                start_angle = 0 if sd > 0 else 90
                painter.drawArc(QRectF(hx - dw, hy - dw, dw * 2, dw * 2), start_angle * 16, 90 * 16)
            else:
                hx, hy = self.w2s(d.x, d.y)
                _,  ey = self.w2s(d.x, d.y - d.width)

                # Wall opening gap
                painter.setPen(QPen(QColor("#f8fafc"), 6))
                painter.drawLine(QPointF(hx, hy), QPointF(hx, ey))

                # Door leaf
                painter.setPen(QPen(leaf_color, bw))
                painter.drawLine(QPointF(hx, hy), QPointF(hx, ey))

                # Arc
                pen = QPen(arc_color, 1.2, Qt.PenStyle.DashLine)
                painter.setPen(pen)
                painter.setBrush(Qt.BrushStyle.NoBrush)
                sd = d.swing_dir
                start_angle = 270 if sd > 0 else 180
                painter.drawArc(QRectF(hx - dw, hy - dw, dw * 2, dw * 2), start_angle * 16, 90 * 16)

    def _draw_windows(self, painter):
        for w in self.windows:
            is_selected = (w is self.sel_elem)
            stroke_color = QColor("#f59e0b" if is_selected else "#0284c7")
            fill_color = QColor("#fef3c7" if is_selected else "#bae6fd")
            bw = 2.5 if is_selected else 2.0

            painter.setPen(QPen(stroke_color, bw))
            painter.setBrush(QBrush(fill_color))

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

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_start = event.position()
            wx, wy = self.s2w(event.position().x(), event.position().y())

            hit = None
            tol = 0.5
            for d in self.doors:
                if d.orientation == "h":
                    if (d.x - tol <= wx <= d.x + d.width + tol) and (d.y - tol <= wy <= d.y + tol):
                        hit = d
                        break
                else:
                    if (d.x - tol <= wx <= d.x + tol) and (d.y - d.width - tol <= wy <= d.y + tol):
                        hit = d
                        break

            if not hit:
                for w in self.windows:
                    if w.orientation == "h":
                        if (w.x - tol <= wx <= w.x + w.width + tol) and (w.y - tol <= wy <= w.y + tol):
                            hit = w
                            break
                    else:
                        if (w.x - tol <= wx <= w.x + tol) and (w.y - w.width - tol <= wy <= w.y + tol):
                            hit = w
                            break

            self.sel_elem = hit
            self.sel_room = hit
            self.elementSelected.emit(hit)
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
        self.sel_elem = None
        self.sel_room = None
        self.update()
