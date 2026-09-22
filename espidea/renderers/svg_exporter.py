"""
SVG Vector Exporter Engine
Renders crisp vector SVG architectural plans with outer building boundary,
rooms, sub-rooms, and dimensional labels.
"""

def export_svg(filepath, rooms, b_width=160.0, b_height=100.0):
    scale = min(35, max(1, int(1400 / max(b_width, b_height))))
    margin = 50
    sw = int(b_width * scale + 2 * margin)
    sh = int(b_height * scale + 2 * margin + 40)

    def tp(x, y):
        return margin + x * scale, margin + (b_height - y) * scale

    total_area = sum(r.area for r in rooms)
    b_area = b_width * b_height
    b_sqft = b_area * 10.7639
    b_ha = b_area / 10000.0
    b_acres = b_area / 4046.86

    if b_area >= 10000:
        area_str = f"{b_width:.1f}m x {b_height:.1f}m ({b_area:,.0f} m² / {b_ha:.2f} ha / {b_acres:.1f} acres)"
    else:
        area_str = f"{b_width:.1f}m x {b_height:.1f}m ({b_area:,.0f} m² / {b_sqft:,.0f} sq ft)"

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {sw} {sh}"'
        f' width="{sw}" height="{sh}" style="background:#0f172a;font-family:Segoe UI,sans-serif;">',
        '<style>.rl{font-size:12px;font-weight:bold;fill:#0f172a;text-anchor:middle}'
        '.sl{font-size:9px;fill:#0369a1;text-anchor:middle}'
        '.dl{font-size:9px;fill:#475569;text-anchor:middle}</style>',
        f'<text x="{sw//2}" y="26" style="font-size:16px;font-weight:800;fill:#38bdf8;text-anchor:middle">'
        f'ESPIDEA — 2D ARCHITECTURAL FLOOR PLAN & MASTER PLAN</text>',
        f'<text x="{sw//2}" y="42" style="font-size:11px;font-weight:600;fill:#94a3b8;text-anchor:middle">'
        f'Outer Boundary: {area_str} | Built Rooms: {len(rooms)}</text>',
    ]

    # Outer Building Interior Fill & Thick Outer Wall
    bx, by = tp(0, b_height)
    bw, bh = b_width * scale, b_height * scale
    lines.append(f'<rect x="{bx}" y="{by}" width="{bw}" height="{bh}" '
                 f'fill="#f8fafc" stroke="#0d47a1" stroke-width="4" rx="2"/>')

    # Grid Lines (Light)
    max_dim = max(b_width, b_height)
    grid_step = 25 if max_dim > 300 else (10 if max_dim > 100 else (5 if max_dim > 40 else 1))
    for gx in range(0, int(b_width) + 1, grid_step):
        gx1, gy1 = tp(gx, 0)
        gx2, gy2 = tp(gx, b_height)
        lines.append(f'<line x1="{gx1}" y1="{gy1}" x2="{gx2}" y2="{gy2}" stroke="#e2e8f0" stroke-width="0.8"/>')

    for gy in range(0, int(b_height) + 1, grid_step):
        gx1, gy1 = tp(0, gy)
        gx2, gy2 = tp(b_width, gy)
        lines.append(f'<line x1="{gx1}" y1="{gy1}" x2="{gx2}" y2="{gy2}" stroke="#e2e8f0" stroke-width="0.8"/>')

    # Rooms
    for r in rooms:
        rx, ry = tp(r.x, r.y + r.height)
        rw, rh = r.width * scale, r.height * scale
        lines.append(f'<rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" '
                     f'fill="{r.color}" stroke="#1e3a8a" stroke-width="2.5" rx="2"/>')
        for sr in r.sub_rooms:
            sx, sy = tp(sr.x, sr.y + sr.height)
            sw2, sh2 = sr.width * scale, sr.height * scale
            lines.append(f'<rect x="{sx}" y="{sy}" width="{sw2}" height="{sh2}" '
                         f'fill="{sr.color}" stroke="#2563eb" stroke-width="1.2" '
                         f'stroke-dasharray="3 3"/>')
            if sw2 >= 30 and sh2 >= 15:
                lines.append(f'<text x="{sx+sw2/2:.1f}" y="{sy+sh2/2+3:.1f}" class="sl">'
                             f'{sr.name}</text>')
        if rw >= 30 and rh >= 20:
            lines.append(f'<text x="{rx+rw/2:.1f}" y="{ry+rh/2-3:.1f}" class="rl">{r.name}</text>')
            lines.append(f'<text x="{rx+rw/2:.1f}" y="{ry+rh/2+9:.1f}" class="dl">'
                         f'{r.width:.1f}m x {r.height:.1f}m  |  {r.area:.1f} m²</text>')

    lines.append('</svg>')

    with open(filepath, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
