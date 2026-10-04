"""
SVG Vector Exporter Engine
Renders crisp vector SVG architectural plans with outer building boundary,
rooms, corridors, BLE beacon doors, sub-rooms, and dimensional labels.
"""

def export_svg(filepath, rooms, b_width=120.0, b_height=90.0, corridors=None, doors=None):
    corridors = corridors or []
    doors = doors or []

    scale = min(35, max(1, int(1400 / max(b_width, b_height))))
    margin = 50
    sw = int(b_width * scale + 2 * margin)
    sh = int(b_height * scale + 2 * margin + 40)

    def tp(x, y):
        return margin + x * scale, margin + (b_height - y) * scale

    total_area = sum(r.area for r in rooms) + sum(c.area for c in corridors)
    b_area = b_width * b_height
    area_str = f"{b_width:.1f}m x {b_height:.1f}m ({b_area:,.0f} m²)"

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {sw} {sh}"'
        f' width="{sw}" height="{sh}" style="background:#0f172a;font-family:Segoe UI,sans-serif;">',
        '<style>.rl{font-size:12px;font-weight:bold;fill:#0f172a;text-anchor:middle}'
        '.sl{font-size:9px;fill:#0369a1;text-anchor:middle}'
        '.dl{font-size:9px;fill:#475569;text-anchor:middle}'
        '.cl{font-size:10px;font-weight:bold;fill:#64748b;text-anchor:middle}'
        '.bl{font-size:8px;font-weight:bold;fill:#0284c7;text-anchor:middle}</style>',
        f'<text x="{sw//2}" y="26" style="font-size:16px;font-weight:800;fill:#38bdf8;text-anchor:middle">'
        f'ESPIDEA — 2D ARCHITECTURAL FLOOR PLAN & INDOOR POSITIONING MAP</text>',
        f'<text x="{sw//2}" y="42" style="font-size:11px;font-weight:600;fill:#94a3b8;text-anchor:middle">'
        f'Building: {area_str} | Rooms: {len(rooms)} | Corridors: {len(corridors)} | BLE Doors: {len(doors)}</text>',
    ]

    # Outer Building Interior Fill & Outer Boundary Wall
    bx, by = tp(0, b_height)
    bw, bh = b_width * scale, b_height * scale
    lines.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" '
                 f'fill="#f8fafc" stroke="#0d47a1" stroke-width="4" rx="2"/>')

    # Grid Lines (Light)
    max_dim = max(b_width, b_height)
    grid_step = 20 if max_dim > 200 else (10 if max_dim > 60 else 5)
    for gx in range(0, int(b_width) + 1, grid_step):
        gx1, gy1 = tp(gx, 0)
        gx2, gy2 = tp(gx, b_height)
        lines.append(f'<line x1="{gx1}" y1="{gy1}" x2="{gx2}" y2="{gy2}" stroke="#e2e8f0" stroke-width="0.8"/>')

    for gy in range(0, int(b_height) + 1, grid_step):
        gx1, gy1 = tp(0, gy)
        gx2, gy2 = tp(b_width, gy)
        lines.append(f'<line x1="{gx1}" y1="{gy1}" x2="{gx2}" y2="{gy2}" stroke="#e2e8f0" stroke-width="0.8"/>')

    # Corridors (Walkable Zones)
    for c in corridors:
        cx, cy = tp(c.x, c.y + c.height)
        cw, ch = c.width * scale, c.height * scale
        lines.append(f'<rect x="{cx}" y="{cy}" width="{cw}" height="{ch}" '
                     f'fill="#f3f4f6" stroke="#9ca3af" stroke-width="1.5" stroke-dasharray="4 2"/>')
        if cw >= 30 and ch >= 15:
            cid = getattr(c, "id", "")
            lines.append(f'<text x="{cx+cw/2:.1f}" y="{cy+ch/2+4:.1f}" class="cl">🚶 [{cid}] {c.name}</text>')

    # Rooms
    for r in rooms:
        rx, ry = tp(r.x, r.y + r.height)
        rw, rh = r.width * scale, r.height * scale
        fill_col = getattr(r, "color", "#eff6ff")
        lines.append(f'<rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" '
                     f'fill="{fill_col}" stroke="#1e3a8a" stroke-width="2.5" rx="2"/>')
        for sr in getattr(r, "sub_rooms", []):
            sx, sy = tp(sr.x, sr.y + sr.height)
            sw2, sh2 = sr.width * scale, sr.height * scale
            lines.append(f'<rect x="{sx}" y="{sy}" width="{sw2}" height="{sh2}" '
                         f'fill="{sr.color}" stroke="#2563eb" stroke-width="1.2" '
                         f'stroke-dasharray="3 3"/>')
            if sw2 >= 30 and sh2 >= 15:
                lines.append(f'<text x="{sx+sw2/2:.1f}" y="{sy+sh2/2+3:.1f}" class="sl">'
                             f'{sr.name}</text>')

        rid = getattr(r, "id", "")
        r_title = f"[{rid}] {r.name}" if rid else r.name
        if rw >= 30 and rh >= 20:
            lines.append(f'<text x="{rx+rw/2:.1f}" y="{ry+rh/2-3:.1f}" class="rl">{r_title}</text>')
            lines.append(f'<text x="{rx+rw/2:.1f}" y="{ry+rh/2+9:.1f}" class="dl">'
                         f'{r.width:.1f}m x {r.height:.1f}m | {r.area:.1f} m²</text>')

    # Doors & BLE Beacons
    for d in doors:
        dx, dy = tp(d.x, d.y)
        dw = d.width * scale
        if getattr(d, "orientation", "h") == "h":
            lines.append(f'<line x1="{dx}" y1="{dy}" x2="{dx+dw}" y2="{dy}" stroke="#ef4444" stroke-width="3"/>')
        else:
            lines.append(f'<line x1="{dx}" y1="{dy}" x2="{dx}" y2="{dy+dw}" stroke="#ef4444" stroke-width="3"/>')

        # Beacon dot
        did = getattr(d, "id", "")
        lines.append(f'<circle cx="{dx+4}" cy="{dy-4}" r="3" fill="#0284c7"/>')
        if did:
            lines.append(f'<text x="{dx+12:.1f}" y="{dy-2:.1f}" class="bl">📡 {did}</text>')

    lines.append('</svg>')

    with open(filepath, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
