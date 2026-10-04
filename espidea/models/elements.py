"""
Architectural Elements (Doors, Windows, Walls, Furniture) Data Models
Includes door ID, room association, wall side, and BLE beacon attributes.
"""

def generate_unique_door_id(existing_doors, prefix="D"):
    """Generates next unique door ID like D101, D102, etc."""
    existing_ids = set()
    for d in existing_doors:
        if hasattr(d, "id") and d.id:
            existing_ids.add(d.id.strip().upper())
        elif isinstance(d, dict) and "id" in d:
            existing_ids.add(str(d["id"]).strip().upper())

    num = 101
    while f"{prefix}{num}" in existing_ids:
        num += 1
    return f"{prefix}{num}"


class Wall:
    """Architectural wall segment."""
    def __init__(self, x1, y1, x2, y2, material="brick", wall_type="interior"):
        self.x1        = float(x1)
        self.y1        = float(y1)
        self.x2        = float(x2)
        self.y2        = float(y2)
        self.material  = material
        self.wall_type = wall_type  # 'exterior' or 'interior'

    def to_dict(self):
        return {
            "x1": round(self.x1, 2),
            "y1": round(self.y1, 2),
            "x2": round(self.x2, 2),
            "y2": round(self.y2, 2),
            "material": self.material
        }

    @classmethod
    def from_dict(cls, d):
        return cls(
            x1=d.get("x1", 0.0),
            y1=d.get("y1", 0.0),
            x2=d.get("x2", 0.0),
            y2=d.get("y2", 0.0),
            material=d.get("material", "brick"),
            wall_type=d.get("wall_type", "interior")
        )


class Door:
    """
    A door gap with BLE beacon mounting point, swing arc, and room connection.
    Side: 'north', 'south', 'east', 'west'
    """
    def __init__(self, x, y, width=1.0, side="south", room_id="", door_id=None,
                 orientation="h", swing_dir=1):
        self.id          = str(door_id).strip() if door_id else ""
        self.room_id     = str(room_id).strip() if room_id else ""
        self.x           = float(x)
        self.y           = float(y)
        self.width       = float(width)
        self.side        = side.lower() if side else "south"
        self.swing_dir   = int(swing_dir)  # +1 or -1

        # Derive or synchronize orientation ('h' or 'v')
        if self.side in ("north", "south"):
            self.orientation = "h"
        elif self.side in ("east", "west"):
            self.orientation = "v"
        else:
            self.orientation = orientation or "h"

    @property
    def room(self):
        return self.room_id

    @room.setter
    def room(self, val):
        self.room_id = str(val).strip()

    def to_dict(self):
        return {
            "id": self.id,
            "room": self.room_id,
            "room_id": self.room_id,
            "x": round(self.x, 2),
            "y": round(self.y, 2),
            "side": self.side,
            "width": round(self.width, 2),
            "orientation": self.orientation,
            "swing_dir": self.swing_dir
        }

    @classmethod
    def from_dict(cls, d, auto_id_existing=None):
        door_id = d.get("id")
        if not door_id and auto_id_existing is not None:
            door_id = generate_unique_door_id(auto_id_existing)
        elif not door_id:
            door_id = ""

        room_id = d.get("room", d.get("room_id", ""))
        side = d.get("side", "")
        orient = d.get("orientation", "h")

        if not side:
            side = "south" if orient == "h" else "west"

        return cls(
            x=d.get("x", 0.0),
            y=d.get("y", 0.0),
            width=d.get("width", 1.0),
            side=side,
            room_id=room_id,
            door_id=door_id,
            orientation=orient,
            swing_dir=d.get("swing_dir", 1)
        )


class WindowSegment:
    """Architectural window segment on walls."""
    def __init__(self, x, y, width=2.0, orientation="h"):
        self.x           = float(x)
        self.y           = float(y)
        self.width       = float(width)
        self.orientation = orientation

    def to_dict(self):
        return {
            "x": round(self.x, 2),
            "y": round(self.y, 2),
            "width": round(self.width, 2),
            "orientation": self.orientation
        }

    @classmethod
    def from_dict(cls, d):
        return cls(d.get("x", 0.0), d.get("y", 0.0), d.get("width", 2.0), d.get("orientation", "h"))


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
            "name": self.name,
            "x": round(self.x, 2),
            "y": round(self.y, 2),
            "w": round(self.w, 2),
            "h": round(self.h, 2),
            "color": self.color,
            "shape": self.shape
        }

    @classmethod
    def from_dict(cls, d):
        return cls(
            d.get("name", "Furniture"),
            d.get("x", 0.0),
            d.get("y", 0.0),
            d.get("w", 1.0),
            d.get("h", 1.0),
            d.get("color", "#8d6e63"),
            d.get("shape", "rect")
        )
