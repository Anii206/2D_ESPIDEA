"""
First Floor Architectural Layout Data Builder - Walls, Doors, and Windows
Building Footprint: 30.0m wide x 20.0m deep
"""

from ..models.elements import Wall, Door, WindowSegment

def build_floor_data():
    # ═══════════════════════════════════════════
    # WALLS (Exterior & Interior Structural Walls)
    # ═══════════════════════════════════════════
    walls = [
        # Exterior Boundary Walls (Perimeter)
        Wall(0.0,  0.0, 30.0,  0.0, "exterior"),
        Wall(30.0, 0.0, 30.0, 20.0, "exterior"),
        Wall(30.0, 20.0, 0.0, 20.0, "exterior"),
        Wall(0.0, 20.0,  0.0,  0.0, "exterior"),

        # Front Zone Interior Walls
        Wall(0.0,  2.5, 30.0,  2.5, "interior"),
        Wall(8.0,  2.5,  8.0,  5.0, "interior"),
        Wall(12.0, 2.5, 12.0,  5.0, "interior"),
        Wall(20.0, 2.5, 20.0,  5.0, "interior"),

        # Zone Divider y = 5.0 (Front to Middle Zone)
        Wall(0.0,  5.0, 30.0,  5.0, "interior"),

        # Middle Zone Interior Walls
        Wall(10.0,  5.0, 10.0, 13.0, "interior"),
        Wall(22.0,  5.0, 22.0, 13.0, "interior"),
        Wall(22.0,  9.0, 30.0,  9.0, "interior"),
        Wall(0.0,   8.5,  3.5,  8.5, "interior"),
        Wall(3.5,   5.0,  3.5,  8.5, "interior"),

        # Zone Divider y = 13.0 (Middle to Rear Zone)
        Wall(0.0,  13.0, 30.0, 13.0, "interior"),

        # Rear Zone Interior Walls
        Wall(10.0, 13.0, 10.0, 18.0, "interior"),
        Wall(22.0, 13.0, 22.0, 18.0, "interior"),

        # Rear Terrace Divider Wall y = 18.0
        Wall(0.0,  18.0, 30.0, 18.0, "interior"),
    ]

    # ═══════════════════════════════════════════
    # DOORS
    # ═══════════════════════════════════════════
    doors = [
        # Front Zone
        Door(4.0,  2.5, 1.2, "h",  1),   # Garage main gate
        Door(10.0, 2.5, 0.9, "h",  1),   # Laundry / Utility
        Door(14.5, 2.5, 1.2, "h",  1),   # Main entrance door
        Door(20.0, 4.5, 0.9, "v",  1),   # Media Room

        # Middle Zone
        Door(5.5,   5.0, 0.9, "h",  1),  # Master suite entry
        Door(1.5,   8.5, 0.8, "h", -1),  # Master ensuite door
        Door(1.5,   8.5, 0.8, "h",  1),  # Master walk-in door
        Door(10.0,  6.5, 0.9, "v",  1),  # Living to Left Wing
        Door(22.0,  5.0, 0.9, "h",  1),  # Living to Right Wing
        Door(29.5,  9.0, 0.8, "h", -1),  # Bedroom 3 Ensuite
        Door(29.5,  9.0, 0.8, "h",  1),  # Bedroom 3 Wardrobe
        Door(22.0, 10.5, 0.9, "v",  1),  # Bedroom 4

        # Rear Zone
        Door(5.5,  13.0, 0.9, "h",  1),  # Home Gym
        Door(10.0, 13.0, 0.9, "v",  1),  # Central Hallway Left
        Door(22.0, 13.0, 0.9, "v", -1),  # Central Hallway Right
        Door(24.0, 13.0, 0.9, "h",  1),  # Kids Playroom
    ]

    # ═══════════════════════════════════════════
    # WINDOWS
    # ═══════════════════════════════════════════
    windows = [
        # Front Exterior & Zone Windows
        WindowSegment( 1.5,  0.0, 4.0, "h"),
        WindowSegment( 9.0,  0.0, 3.0, "h"),
        WindowSegment(17.0,  0.0, 4.0, "h"),
        WindowSegment(23.0,  0.0, 5.0, "h"),
        WindowSegment( 0.0,  4.5, 2.5, "v"),
        WindowSegment( 0.0,  6.0, 2.5, "v"),
        WindowSegment(13.5,  2.5, 2.0, "h"),
        WindowSegment(15.5,  2.5, 1.5, "h"),
        WindowSegment(24.0,  2.5, 2.0, "h"),
        WindowSegment(30.0,  2.5, 2.0, "v"),
        WindowSegment(30.0,  3.0, 2.0, "v"),
        WindowSegment( 0.0,  3.5, 2.0, "v"),

        # Middle Zone Windows
        WindowSegment( 0.0,  8.0, 1.8, "v"),
        WindowSegment( 0.0, 10.5, 1.8, "v"),
        WindowSegment( 3.0, 13.0, 2.0, "h"),
        WindowSegment(10.0,  7.0, 2.0, "v"),
        WindowSegment(10.0, 10.0, 2.0, "v"),
        WindowSegment(12.0, 13.0, 2.5, "h"),
        WindowSegment(16.0, 13.0, 2.5, "h"),
        WindowSegment(30.0,  6.5, 2.0, "v"),
        WindowSegment(24.5,  9.0, 2.0, "h"),
        WindowSegment(30.0, 10.0, 2.0, "v"),

        # Rear Zone Windows
        WindowSegment( 0.0, 14.5, 1.8, "v"),
        WindowSegment( 0.0, 16.0, 2.0, "v"),
        WindowSegment( 1.5, 18.0, 2.5, "h"),
        WindowSegment( 5.0, 18.0, 2.5, "h"),
        WindowSegment(12.0, 18.0, 2.5, "h"),
        WindowSegment(23.5, 18.0, 2.5, "h"),
        WindowSegment(27.0, 18.0, 2.0, "h"),
        WindowSegment(30.0, 14.5, 2.0, "v"),
        WindowSegment(30.0, 16.0, 2.0, "v"),
    ]

    furniture = []
    return walls, doors, windows, furniture
