"""
Floor Plan & BLE Indoor Positioning Map Topology Validator
Performs comprehensive validation for offline mobile navigation:
1. Duplicate IDs across rooms, corridors, and doors.
2. Rooms without connected doors / BLE beacons.
3. Doors not touching a walkable corridor.
4. Overlapping rooms / collision conflicts.
5. Rooms exceeding 20m side constraint.
6. Boundary containment checks.
"""

class ValidationResult:
    def __init__(self, errors=None, warnings=None, stats=None):
        self.errors = errors or []
        self.warnings = warnings or []
        self.stats = stats or {}

    @property
    def is_valid(self):
        return len(self.errors) == 0

    def summary_text(self):
        lines = []
        if self.is_valid and not self.warnings:
            lines.append("✅ ALL CHECKS PASSED (Map Ready for Indoor Positioning & Offline Navigation)")
            lines.append("")
        elif self.is_valid and self.warnings:
            lines.append("⚠️ VALID WITH WARNINGS")
            lines.append("")
        else:
            lines.append(f"❌ VALIDATION FAILED ({len(self.errors)} Errors, {len(self.warnings)} Warnings)")
            lines.append("")

        # Stats
        r_count = self.stats.get("rooms", 0)
        c_count = self.stats.get("corridors", 0)
        d_count = self.stats.get("doors", 0)
        cov = self.stats.get("coverage_pct", 0.0)
        lines.append(f"• Layout: {r_count} Rooms | {c_count} Corridors | {d_count} BLE Doors (Coverage: {cov:.1f}%)")
        lines.append("")

        if self.errors:
            lines.append("CRITICAL ERRORS:")
            for err in self.errors:
                lines.append(f"  ❌ {err}")
            lines.append("")

        if self.warnings:
            lines.append("WARNINGS:")
            for warn in self.warnings:
                lines.append(f"  ⚠️ {warn}")

        return "\n".join(lines)


def validate_floor_plan(rooms, corridors, doors, width=120.0, depth=90.0):
    """
    Validates the topology and positioning semantics of the floor plan.
    Returns a ValidationResult instance.
    """
    errors = []
    warnings = []

    # 1. Duplicate IDs Check
    seen_room_ids = {}
    for r in rooms:
        rid = getattr(r, "id", "").strip().upper()
        if not rid:
            errors.append(f"Room '{r.name}' has no unique ID assigned.")
        elif rid in seen_room_ids:
            errors.append(f"Duplicate Room ID '{rid}' detected on '{r.name}' and '{seen_room_ids[rid]}'.")
        else:
            seen_room_ids[rid] = r.name

    seen_corridor_ids = {}
    for c in corridors:
        cid = getattr(c, "id", "").strip().upper()
        if not cid:
            errors.append(f"Corridor '{c.name}' has no unique ID assigned.")
        elif cid in seen_corridor_ids:
            errors.append(f"Duplicate Corridor ID '{cid}' detected.")
        else:
            seen_corridor_ids[cid] = c.name

    seen_door_ids = set()
    for d in doors:
        did = getattr(d, "id", "").strip().upper()
        if not did:
            errors.append(f"Door at ({d.x:.1f}m, {d.y:.1f}m) has no unique Door ID assigned.")
        elif did in seen_door_ids:
            errors.append(f"Duplicate Door ID '{did}' detected.")
        else:
            seen_door_ids.add(did)

    # 2. Rooms without a door
    rooms_with_doors = set()
    for d in doors:
        ref = getattr(d, "room_id", "").strip().upper()
        if ref:
            rooms_with_doors.add(ref)

    for r in rooms:
        rid = getattr(r, "id", "").strip().upper()
        rname = getattr(r, "name", "").strip().upper()
        if rid not in rooms_with_doors and rname not in rooms_with_doors:
            # Check if any door is physically on the room wall
            has_touching_door = False
            for d in doors:
                # South or North wall
                if (r.x - 0.5 <= d.x <= r.x + r.width + 0.5) and (abs(d.y - r.y) <= 0.6 or abs(d.y - (r.y + r.height)) <= 0.6):
                    has_touching_door = True
                    break
                # West or East wall
                if (r.y - 0.5 <= d.y <= r.y + r.height + 0.5) and (abs(d.x - r.x) <= 0.6 or abs(d.x - (r.x + r.width)) <= 0.6):
                    has_touching_door = True
                    break

            if not has_touching_door:
                errors.append(f"Room [{rid}] '{r.name}' has NO connected door or BLE beacon.")

    # 3. Doors not touching a corridor
    all_walkable = list(corridors) + [r for r in rooms if getattr(r, "category", "") == "Corridor"]
    if not all_walkable:
        warnings.append("No walkable Corridors defined. Offline routing requires corridor navigation paths.")
    else:
        for d in doors:
            touches_corridor = False
            for c in all_walkable:
                # Proximity check (within 1.2m of corridor perimeter)
                if (c.x - 1.2 <= d.x <= c.x + c.width + 1.2) and (c.y - 1.2 <= d.y <= c.y + c.height + 1.2):
                    touches_corridor = True
                    break
            if not touches_corridor:
                warnings.append(f"Door [{d.id}] at ({d.x:.1f}m, {d.y:.1f}m) does not connect to any walkable Corridor.")

    # 4. Overlapping rooms / collisions
    all_rects = list(rooms) + list(corridors)
    for i, r1 in enumerate(all_rects):
        for j, r2 in enumerate(all_rects):
            if i >= j:
                continue
            if (r1.x < r2.x + r2.width - 0.05 and r1.x + r1.width > r2.x + 0.05 and
                r1.y < r2.y + r2.height - 0.05 and r1.y + r1.height > r2.y + 0.05):
                n1 = f"[{getattr(r1, 'id', '')}] {r1.name}"
                n2 = f"[{getattr(r2, 'id', '')}] {r2.name}"
                errors.append(f"Overlapping collision between '{n1}' and '{n2}'.")

    # 5. Oversized rooms (>20m side constraint)
    for r in rooms:
        if r.width > 20.0 or r.height > 20.0:
            warnings.append(f"Room [{r.id}] '{r.name}' side ({r.width:.1f}m x {r.height:.1f}m) exceeds standard 20m limit.")

    # 6. Boundary containment
    for r in rooms:
        if r.x < -0.01 or r.y < -0.01 or (r.x + r.width) > width + 0.01 or (r.y + r.height) > depth + 0.01:
            errors.append(f"Room [{r.id}] '{r.name}' extends beyond the {width:.1f}m x {depth:.1f}m outer building boundary.")

    # Calculate statistics
    total_area = sum(r.area for r in rooms) + sum(c.area for c in corridors)
    b_area = width * depth
    cov_pct = (total_area / max(1.0, b_area)) * 100.0

    stats = {
        "rooms": len(rooms),
        "corridors": len(corridors),
        "doors": len(doors),
        "total_area": round(total_area, 1),
        "building_area": round(b_area, 1),
        "coverage_pct": round(cov_pct, 1)
    }

    return ValidationResult(errors=errors, warnings=warnings, stats=stats)
