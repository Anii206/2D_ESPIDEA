"""
Room and SubRoom Data Models
"""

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


class Room:
    def __init__(self, name, x, y, width, height,
                 color="#f8fafc", sub_rooms=None, category="Room"):
        self.name      = name
        self.x         = float(x)
        self.y         = float(y)
        self.width     = float(width)
        self.height    = float(height)
        self.color     = color
        self.category  = category
        self.sub_rooms = sub_rooms if sub_rooms else []

    @property
    def area(self):
        return round(self.width * self.height, 2)

    def add_sub_room(self, sub_room):
        self.sub_rooms.append(sub_room)

    def to_dict(self):
        return {
            "name": self.name,
            "x": self.x,
            "y": self.y,
            "width": self.width,
            "height": self.height,
            "area": self.area,
            "color": self.color,
            "category": self.category,
            "sub_rooms": [sr.to_dict() for sr in self.sub_rooms]
        }
