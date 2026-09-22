"""
ESPIDEA - Clean Slate Building Structure Data Builder
Starting state: Single outer building rectangular shell with no pre-filled rooms,
ready for interactive user creation and architectural drafting.
"""

from ..models.room import Room, SubRoom
from ..models.elements import Door, WindowSegment, Furniture

CAMPUS_WIDTH  = 160.0
CAMPUS_HEIGHT = 100.0

def build_floor_data():
    """
    Returns empty room and element lists for a clean blank canvas.
    Users can interactively draw, partition, and design their own rooms and layout.
    """
    rooms     = []
    doors     = []
    windows   = []
    furniture = []

    return rooms, doors, windows, furniture
