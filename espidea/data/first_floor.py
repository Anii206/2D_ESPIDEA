"""
ESPIDEA - Clean Slate Building Structure Data Builder
Starting state: Realistic 120.0m x 90.0m ground floor outer building shell,
ready for interactive room drawing, corridor placement, and BLE beacon door mapping.
"""

CAMPUS_WIDTH  = 120.0
CAMPUS_HEIGHT = 90.0

def build_floor_data():
    """
    Returns initial collections for a clean blank canvas.
    Users can interactively draw rooms, corridors, partitions, and doors.
    """
    rooms     = []
    doors     = []
    windows   = []
    furniture = []

    return rooms, doors, windows, furniture
