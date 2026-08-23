"""
SVG Vector Exporter Module
"""

def export_svg(filepath, rooms, b_width=30.0, b_height=20.0):
    scale = 45
    margin = 60
    sw = int(b_width * scale + 2 * margin)
    sh = int(b_height * scale + 2 * margin + 30)

    def tp(x, y):
        return margin + x * scale, margin + (b_height - y) * scale

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {sw} {sh}"'
        f' width="{sw}" height="{sh}" style="background:#f8fafc;font-family:Segoe UI,sans-serif;">',
        '<style>.rl{font-size:14px;font-weight:bold;fill:#0f172a;text-anchor:middle}'
        '.sl{font-size:11px;fill:#0369a1;text-anchor:middle}'
        '.dl{font-size:11px;fill:#475569;text-anchor:middle}</style>',
        f'<text x="{sw//2}" y="28" style="font-size:20px;font-weight:800;fill:#0d47a1;text-anchor:middle">'
        f'FIRST FLOOR PLAN — 2D ESPIDEA</text>',
    ]

    for r in rooms:
        rx, ry = tp(r.x, r.y + r.height)
        rw, rh = r.width * scale, r.height * scale
        lines.append(f'<rect x="{rx}" y="{ry}" width="{rw}" height="{rh}" '
                     f'fill="{r.color}" stroke="#1e3a8a" stroke-width="3" rx="2"/>')
        for sr in r.sub_rooms:
            sx, sy = tp(sr.x, sr.y + sr.height)
            sw2, sh2 = sr.width * scale, sr.height * scale
            lines.append(f'<rect x="{sx}" y="{sy}" width="{sw2}" height="{sh2}" '
                         f'fill="{sr.color}" stroke="#2563eb" stroke-width="1.5" '
                         f'stroke-dasharray="4 4"/>')
            lines.append(f'<text x="{sx+sw2/2:.1f}" y="{sy+sh2/2:.1f}" class="sl">'
                         f'{sr.name}</text>')
        lines.append(f'<text x="{rx+rw/2:.1f}" y="{ry+rh/2-6:.1f}" class="rl">{r.name}</text>')
        lines.append(f'<text x="{rx+rw/2:.1f}" y="{ry+rh/2+12:.1f}" class="dl">'
                     f'{r.width}m x {r.height}m  |  {r.area} m²</text>')

    lines.append('</svg>')

    with open(filepath, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
