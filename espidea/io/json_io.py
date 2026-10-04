"""
JSON Export and Import Engine for ESPIDEA Floor Plan Studio
Strictly supports Phase 2 schema while ensuring backward compatibility with v1 layouts.
"""

import json
from ..models.room import (
    Room, Corridor, SubRoom, ROOM_TYPES, CAT_COLORS,
    generate_unique_room_id, generate_unique_corridor_id
)
from ..models.elements import (
    Door, Wall, WindowSegment, Furniture, generate_unique_door_id
)


def export_json(filepath, rooms, corridors, doors, walls=None, windows=None,
                furniture=None, width=120.0, depth=90.0, floor=0, unit="m"):
    """
    Exports floor plan data to a clean, machine-readable JSON file conforming to Schema v2.
    """
    walls = walls or []
    windows = windows or []
    furniture = furniture or []

    # If walls list is empty, generate outer boundary walls for machine-readability
    if not walls:
        walls = [
            Wall(0.0, 0.0, width, 0.0, material="concrete", wall_type="exterior"),
            Wall(width, 0.0, width, depth, material="concrete", wall_type="exterior"),
            Wall(width, depth, 0.0, depth, material="concrete", wall_type="exterior"),
            Wall(0.0, depth, 0.0, 0.0, material="concrete", wall_type="exterior"),
        ]

    data = {
        "version": 2,
        "floor": int(floor),
        "width": round(float(width), 2),
        "depth": round(float(depth), 2),
        "unit": str(unit),
        # Legacy compatibility keys
        "building_width": round(float(width), 2),
        "building_height": round(float(depth), 2),
        "rooms": [
            {
                "id": str(getattr(r, "id", f"R{i+101}")).strip().upper(),
                "name": str(r.name).strip(),
                "type": getattr(r, "category", "Classroom"),
                "x": round(float(r.x), 2),
                "y": round(float(r.y), 2),
                "w": round(float(r.width), 2),
                "h": round(float(r.height), 2),
                # Auxiliary rendering metadata
                "width": round(float(r.width), 2),
                "height": round(float(r.height), 2),
                "color": getattr(r, "color", "#eff6ff"),
                "category": getattr(r, "category", "Classroom"),
                "sub_rooms": [sr.to_dict() for sr in getattr(r, "sub_rooms", [])]
            }
            for i, r in enumerate(rooms)
        ],
        "corridors": [
            {
                "id": str(getattr(c, "id", f"C{i+101}")).strip().upper(),
                "x": round(float(c.x), 2),
                "y": round(float(c.y), 2),
                "w": round(float(c.width), 2),
                "h": round(float(c.height), 2),
                "name": getattr(c, "name", f"Corridor {getattr(c, 'id', '')}"),
                "type": "Corridor"
            }
            for i, c in enumerate(corridors)
        ],
        "doors": [
            {
                "id": str(getattr(d, "id", f"D{i+101}")).strip().upper(),
                "room": str(getattr(d, "room_id", "")).strip().upper(),
                "x": round(float(d.x), 2),
                "y": round(float(d.y), 2),
                "side": str(getattr(d, "side", "south")).lower(),
                "width": round(float(d.width), 2),
                "orientation": getattr(d, "orientation", "h"),
                "swing_dir": getattr(d, "swing_dir", 1)
            }
            for i, d in enumerate(doors)
        ],
        "walls": [
            {
                "x1": round(float(w.x1), 2),
                "y1": round(float(w.y1), 2),
                "x2": round(float(w.x2), 2),
                "y2": round(float(w.y2), 2),
                "material": str(getattr(w, "material", "brick"))
            }
            for w in walls
        ],
        "windows": [w.to_dict() for w in windows],
        "furniture": [f.to_dict() for f in furniture]
    }

    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

    return data


def load_json(filepath):
    """
    Loads JSON floor plan file (supporting both v1 and v2 schemas).
    Returns parsed dictionary with instantiated model objects.
    """
    with open(filepath, "r", encoding="utf-8") as f:
        data = json.load(f)

    version = int(data.get("version", 1))
    floor = int(data.get("floor", 0))
    unit = str(data.get("unit", "m"))
    width = float(data.get("width", data.get("building_width", 120.0)))
    depth = float(data.get("depth", data.get("building_height", 90.0)))

    # Parse rooms & auto-assign clean unique IDs if missing or duplicate
    loaded_rooms = []
    assigned_room_ids = set()
    for idx, r_data in enumerate(data.get("rooms", [])):
        rid = str(r_data.get("id", "")).strip().upper()
        if not rid or rid in assigned_room_ids:
            num = 101 + idx
            while f"R{num}" in assigned_room_ids:
                num += 1
            rid = f"R{num}"
        assigned_room_ids.add(rid)

        cat = r_data.get("type", r_data.get("category", "Classroom"))
        if cat not in ROOM_TYPES:
            cat = "Classroom"

        raw_name = r_data.get("name", "").strip()
        if raw_name in ("Room 1", "Room", ""):
            raw_name = f"{cat} {rid}"

        rw = float(r_data.get("w", r_data.get("width", 8.0)))
        rh = float(r_data.get("h", r_data.get("height", 6.0)))
        rx = float(r_data.get("x", 0.0))
        ry = float(r_data.get("y", 0.0))

        fill_col, _ = CAT_COLORS.get(cat, ("#eff6ff", "#2563eb"))

        sub_rooms = [SubRoom.from_dict(sr) for sr in r_data.get("sub_rooms", [])]

        room = Room(
            name=raw_name,
            x=rx,
            y=ry,
            width=rw,
            height=rh,
            color=fill_col,
            sub_rooms=sub_rooms,
            category=cat,
            room_id=rid
        )
        loaded_rooms.append(room)

    # Parse corridors
    loaded_corridors = []
    assigned_corridor_ids = set()
    for idx, c_data in enumerate(data.get("corridors", [])):
        cid = str(c_data.get("id", "")).strip().upper()
        if not cid or cid in assigned_corridor_ids:
            num = 101 + idx
            while f"C{num}" in assigned_corridor_ids:
                num += 1
            cid = f"C{num}"
        assigned_corridor_ids.add(cid)

        cw = float(c_data.get("w", c_data.get("width", 10.0)))
        ch = float(c_data.get("h", c_data.get("height", 3.0)))
        cx = float(c_data.get("x", 0.0))
        cy = float(c_data.get("y", 0.0))
        cname = c_data.get("name", f"Corridor {cid}")

        corridor = Corridor(
            x=cx,
            y=cy,
            width=cw,
            height=ch,
            corridor_id=cid,
            name=cname
        )
        loaded_corridors.append(corridor)

    # Separate any rooms that were classified as Corridor in v1 files
    for r in list(loaded_rooms):
        if r.category == "Corridor":
            loaded_rooms.remove(r)
            cid = r.id or generate_unique_corridor_id(loaded_corridors)
            loaded_corridors.append(Corridor(r.x, r.y, r.width, r.height, corridor_id=cid, name=r.name))

    # Parse doors
    loaded_doors = []
    assigned_door_ids = set()
    for idx, d_data in enumerate(data.get("doors", [])):
        did = str(d_data.get("id", "")).strip().upper()
        if not did or did in assigned_door_ids:
            num = 101 + idx
            while f"D{num}" in assigned_door_ids:
                num += 1
            did = f"D{num}"
        assigned_door_ids.add(did)

        room_ref = str(d_data.get("room", d_data.get("room_id", ""))).strip().upper()
        dx = float(d_data.get("x", 0.0))
        dy = float(d_data.get("y", 0.0))
        dw = float(d_data.get("width", 1.0))
        side = str(d_data.get("side", "")).lower()
        orient = d_data.get("orientation", "h")
        if not side:
            side = "south" if orient == "h" else "west"

        door = Door(
            x=dx,
            y=dy,
            width=dw,
            side=side,
            room_id=room_ref,
            door_id=did,
            orientation=orient,
            swing_dir=d_data.get("swing_dir", 1)
        )
        loaded_doors.append(door)

    # Parse walls
    loaded_walls = [Wall.from_dict(w) for w in data.get("walls", [])]

    # Parse windows and furniture
    loaded_windows = [WindowSegment.from_dict(w) for w in data.get("windows", [])]
    loaded_furniture = [Furniture.from_dict(f) for f in data.get("furniture", [])]

    return {
        "version": version,
        "floor": floor,
        "width": width,
        "depth": depth,
        "unit": unit,
        "rooms": loaded_rooms,
        "corridors": loaded_corridors,
        "doors": loaded_doors,
        "walls": loaded_walls,
        "windows": loaded_windows,
        "furniture": loaded_furniture
    }
