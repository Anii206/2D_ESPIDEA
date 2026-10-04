"""
Undo / Redo History Manager for ESPIDEA Studio
Maintains snapshot stack supporting Ctrl+Z and Ctrl+Y operations.
"""

import copy
from ..models.room import Room, Corridor, SubRoom
from ..models.elements import Door, Wall, WindowSegment, Furniture


class UndoManager:
    def __init__(self, max_history=50):
        self.max_history = max_history
        self.undo_stack = []
        self.redo_stack = []

    def clear(self):
        self.undo_stack.clear()
        self.redo_stack.clear()


    def _create_snapshot(self, rooms, corridors, doors, walls, windows, furniture, width, depth):
        return {
            "width": float(width),
            "depth": float(depth),
            "rooms": [r.to_dict() for r in rooms],
            "corridors": [c.to_dict() for c in corridors],
            "doors": [d.to_dict() for d in doors],
            "walls": [w.to_dict() for w in walls],
            "windows": [w.to_dict() for w in windows],
            "furniture": [f.to_dict() for f in furniture]
        }

    def push_state(self, rooms, corridors, doors, walls, windows, furniture, width, depth):
        """Pushes current layout state onto undo stack and clears redo stack."""
        snap = self._create_snapshot(rooms, corridors, doors, walls, windows, furniture, width, depth)
        self.undo_stack.append(snap)
        if len(self.undo_stack) > self.max_history:
            self.undo_stack.pop(0)
        self.redo_stack.clear()

    def can_undo(self):
        # We need at least 1 previous state to undo
        return len(self.undo_stack) > 1

    def can_redo(self):
        return len(self.redo_stack) > 0

    def undo(self, current_rooms, current_corridors, current_doors, current_walls,
             current_windows, current_furniture, current_width, current_depth):
        """Reverts to previous state."""
        if not self.can_undo():
            return None

        # Push current state to redo
        curr_snap = self._create_snapshot(
            current_rooms, current_corridors, current_doors, current_walls,
            current_windows, current_furniture, current_width, current_depth
        )
        self.redo_stack.append(curr_snap)

        # Pop previous state
        self.undo_stack.pop()  # Remove current
        prev_snap = self.undo_stack[-1]

        return self._restore_snapshot(prev_snap)

    def redo(self, current_rooms, current_corridors, current_doors, current_walls,
             current_windows, current_furniture, current_width, current_depth):
        """Reapplies next state."""
        if not self.can_redo():
            return None

        curr_snap = self._create_snapshot(
            current_rooms, current_corridors, current_doors, current_walls,
            current_windows, current_furniture, current_width, current_depth
        )
        self.undo_stack.append(curr_snap)

        next_snap = self.redo_stack.pop()
        return self._restore_snapshot(next_snap)

    def _restore_snapshot(self, snap):
        rooms = [Room.from_dict(r) for r in snap["rooms"]]
        corridors = [Corridor.from_dict(c) for c in snap["corridors"]]
        doors = [Door.from_dict(d) for d in snap["doors"]]
        walls = [Wall.from_dict(w) for w in snap["walls"]]
        windows = [WindowSegment.from_dict(w) for w in snap["windows"]]
        furniture = [Furniture.from_dict(f) for f in snap["furniture"]]

        return {
            "width": snap["width"],
            "depth": snap["depth"],
            "rooms": rooms,
            "corridors": corridors,
            "doors": doors,
            "walls": walls,
            "windows": windows,
            "furniture": furniture
        }
