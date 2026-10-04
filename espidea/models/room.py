ROOM_TYPES = [
    "Classroom",
    "Lab",
    "Office",
    "Library",
    "Lecture Hall",
    "Toilet",
    "Stairs",
    "Lift",
    "Entrance",
    "Canteen",
    "Storage",
    "Corridor",
]

# (fill_color, border_color) for each room category
CAT_COLORS = {
    "Classroom":    ("#eff6ff", "#2563eb"),  # Soft Blue
    "Lab":          ("#ecfeff", "#0891b2"),  # Cyan
    "Office":       ("#f8fafc", "#475569"),  # Slate
    "Library":      ("#ecfdf5", "#059669"),  # Emerald
    "Lecture Hall": ("#f5f3ff", "#7c3aed"),  # Violet
    "Toilet":       ("#fff1f2", "#e11d48"),  # Rose
    "Stairs":       ("#fef3c7", "#d97706"),  # Amber
    "Lift":         ("#fef9c3", "#ca8a04"),  # Yellow
    "Entrance":     ("#f0fdf4", "#16a34a"),  # Green
    "Canteen":      ("#fff7ed", "#ea580c"),  # Orange
    "Storage":      ("#f1f5f9", "#64748b"),  # Gray
    "Corridor":     ("#f3f4f6", "#9ca3af"),  # Neutral Gray
    "Room":         ("#f8fafc", "#3b82f6"),  # Default fallback
}


def generate_unique_room_id(existing_rooms, prefix="R"):
    """Generates next unique room ID like R101, R102, etc."""
    existing_ids = set()
    for r in existing_rooms:
        if hasattr(r, "id") and r.id:
            existing_ids.add(r.id.strip().upper())
        elif isinstance(r, dict) and "id" in r:
            existing_ids.add(str(r["id"]).strip().upper())

    num = 101
    while f"{prefix}{num}" in existing_ids:
        num += 1
    return f"{prefix}{num}"


def generate_unique_corridor_id(existing_corridors, prefix="C"):
    """Generates next unique corridor ID like C101, C102, etc."""
    existing_ids = set()
    for c in existing_corridors:
        if hasattr(c, "id") and c.id:
            existing_ids.add(c.id.strip().upper())
        elif isinstance(c, dict) and "id" in c:
            existing_ids.add(str(c["id"]).strip().upper())

    num = 101
    while f"{prefix}{num}" in existing_ids:
        num += 1
    return f"{prefix}{num}"


class SubRoom:
    def __init__(self, name, x, y, width, height, color="#e0f7fa", category="Sub-Room"):
        self.name     = name
        self.x        = float(x)
        self.y        = float(y)
        self.width    = float(width)
        self.height   = float(height)
        self.color    = color
        self.category = category

    @property
    def area(self):
        return round(self.width * self.height, 2)

    def to_dict(self):
        return {
            "name": self.name,
            "x": self.x,
            "y": self.y,
            "width": self.width,
            "height": self.height,
            "area": self.area,
            "color": self.color,
            "category": self.category
        }

    @classmethod
    def from_dict(cls, d):
        return cls(
            name=d.get("name", "Sub-Room"),
            x=d.get("x", 0.0),
            y=d.get("y", 0.0),
            width=d.get("width", d.get("w", 2.0)),
            height=d.get("height", d.get("h", 2.0)),
            color=d.get("color", "#e0f7fa"),
            category=d.get("category", "Sub-Room")
        )


class Room:
    def __init__(self, name, x, y, width, height,
                 color="#eff6ff", sub_rooms=None, category="Classroom", room_id=None):
        self.id        = str(room_id).strip() if room_id else ""
        self.name      = name
        self.x         = float(x)
        self.y         = float(y)
        self.width     = float(width)
        self.height    = float(height)
        self.color     = color
        self.category  = category
        self.sub_rooms = sub_rooms if sub_rooms else []

    @property
    def w(self):
        return self.width

    @w.setter
    def w(self, value):
        self.width = float(value)

    @property
    def h(self):
        return self.height

    @h.setter
    def h(self, value):
        self.height = float(value)

    @property
    def room_type(self):
        return self.category

    @room_type.setter
    def room_type(self, val):
        self.category = val

    @property
    def area(self):
        return round(self.width * self.height, 2)

    @property
    def is_oversized(self):
        """Returns True if any side is larger than 20.0m."""
        return self.width > 20.0 or self.height > 20.0

    def add_sub_room(self, sub_room):
        self.sub_rooms.append(sub_room)

    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "type": self.category,
            "category": self.category,
            "x": round(self.x, 2),
            "y": round(self.y, 2),
            "width": round(self.width, 2),
            "height": round(self.height, 2),
            "w": round(self.width, 2),
            "h": round(self.height, 2),
            "area": self.area,
            "color": self.color,
            "sub_rooms": [sr.to_dict() for sr in self.sub_rooms]
        }

    @classmethod
    def from_dict(cls, d, auto_id_existing=None):
        sub_rooms = [SubRoom.from_dict(sr) for sr in d.get("sub_rooms", [])]
        room_type = d.get("type", d.get("category", "Classroom"))
        room_id = d.get("id")
        if not room_id and auto_id_existing is not None:
            room_id = generate_unique_room_id(auto_id_existing)
        elif not room_id:
            room_id = ""

        width = float(d.get("w", d.get("width", 6.0)))
        height = float(d.get("h", d.get("height", 5.0)))
        name = d.get("name", f"Room {room_id}" if room_id else "Room")

        return cls(
            name=name,
            x=d.get("x", 0.0),
            y=d.get("y", 0.0),
            width=width,
            height=height,
            color=d.get("color", "#eff6ff"),
            sub_rooms=sub_rooms,
            category=room_type,
            room_id=room_id
        )


class Corridor:
    """Corridor shape marking walkable area."""
    def __init__(self, x, y, width, height, corridor_id=None, name=""):
        self.id     = str(corridor_id).strip() if corridor_id else ""
        self.name   = name or (f"Corridor {self.id}" if self.id else "Corridor")
        self.x      = float(x)
        self.y      = float(y)
        self.width  = float(width)
        self.height = float(height)
        self.color  = "#f3f4f6"
        self.category = "Corridor"

    @property
    def w(self):
        return self.width

    @w.setter
    def w(self, value):
        self.width = float(value)

    @property
    def h(self):
        return self.height

    @h.setter
    def h(self, value):
        self.height = float(value)

    @property
    def area(self):
        return round(self.width * self.height, 2)

    def to_dict(self):
        return {
            "id": self.id,
            "x": round(self.x, 2),
            "y": round(self.y, 2),
            "w": round(self.width, 2),
            "h": round(self.height, 2),
            "width": round(self.width, 2),
            "height": round(self.height, 2),
            "name": self.name,
            "type": "Corridor"
        }

    @classmethod
    def from_dict(cls, d, auto_id_existing=None):
        c_id = d.get("id")
        if not c_id and auto_id_existing is not None:
            c_id = generate_unique_corridor_id(auto_id_existing)
        elif not c_id:
            c_id = ""

        width = float(d.get("w", d.get("width", 10.0)))
        height = float(d.get("h", d.get("height", 3.0)))
        name = d.get("name", f"Corridor {c_id}" if c_id else "Corridor")

        return cls(
            x=d.get("x", 0.0),
            y=d.get("y", 0.0),
            width=width,
            height=height,
            corridor_id=c_id,
            name=name
        )
