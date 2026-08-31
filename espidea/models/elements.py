"""
Architectural Elements (Walls, Doors, Windows, Furniture) Data Models
"""

class Wall:
    """Architectural wall segment."""
    def __init__(self, x1, y1, x2, y2, wall_type="interior"):
        self.x1        = float(x1)
        self.y1        = float(y1)
        self.x2        = float(x2)
        self.y2        = float(y2)
        self.wall_type = wall_type  # 'exterior' or 'interior'


class Door:
    """A door gap + quarter-circle swing arc."""
    def __init__(self, x, y, width, orientation="h", swing_dir=1):
        self.x           = float(x)
        self.y           = float(y)
        self.width       = float(width)
        self.orientation = orientation   # 'h' = horizontal wall, 'v' = vertical wall
        self.swing_dir   = swing_dir     # +1 or -1 controls arc side

    def to_dict(self):
        return {
            "x": self.x, "y": self.y, "width": self.width,
            "orientation": self.orientation, "swing_dir": self.swing_dir
        }

    @classmethod
    def from_dict(cls, d):
        return cls(d["x"], d["y"], d["width"], d.get("orientation", "h"), d.get("swing_dir", 1))


class WindowSegment:
    """Architectural window segment on walls."""
    def __init__(self, x, y, width, orientation="h"):
        self.x           = float(x)
        self.y           = float(y)
        self.width       = float(width)
        self.orientation = orientation

    def to_dict(self):
        return {
            "x": self.x, "y": self.y, "width": self.width,
            "orientation": self.orientation
        }

    @classmethod
    def from_dict(cls, d):
        return cls(d["x"], d["y"], d["width"], d.get("orientation", "h"))


class Furniture:
    """Furniture item placement."""
    def __init__(self, name, x, y, w, h, color="#8d6e63", shape="rect"):
        self.name  = name
        self.x     = float(x)
        self.y     = float(y)
        self.w     = float(w)
        self.h     = float(h)
        self.color = color
        self.shape = shape   # 'rect' or 'circle'

    def to_dict(self):
        return {
            "name": self.name, "x": self.x, "y": self.y,
            "w": self.w, "h": self.h, "color": self.color, "shape": self.shape
        }

    @classmethod
    def from_dict(cls, d):
        return cls(d["name"], d["x"], d["y"], d["w"], d["h"], d.get("color", "#8d6e63"), d.get("shape", "rect"))
