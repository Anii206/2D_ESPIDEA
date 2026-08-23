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


class WindowSegment:
    """Architectural window segment on walls."""
    def __init__(self, x, y, width, orientation="h"):
        self.x           = float(x)
        self.y           = float(y)
        self.width       = float(width)
        self.orientation = orientation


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
