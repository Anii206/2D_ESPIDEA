"""
SVG Vector Exporter Module - Walls, Doors & Windows
"""

from ..models.elements import Wall, Door, WindowSegment

def export_svg(filepath, walls=None, doors=None, windows=None, b_width=30.0, b_height=20.0, **kwargs):
    """
    Export floor plan as SVG vector graphic containing walls, doors, and windows.
    Supports flexible arguments for backward compatibility.
    """
    # Auto-detect if passed differently
    if walls is None:
        walls = []
    if doors is None:
        doors = []
    if windows is None:
        windows = []

    # If first argument passed was a list of elements
    if isinstance(walls, list):
        if any(isinstance(x, Door) for x in walls):
            doors = [x for x in walls if isinstance(x, Door)]
        if any(isinstance(x, WindowSegment) for x in walls):
            windows = [x for x in walls if isinstance(x, WindowSegment)]
        walls = [x for x in walls if isinstance(x, Wall)]

    scale = 45
    margin = 60
    sw = int(b_width * scale + 2 * margin)
    sh = int(b_height * scale + 2 * margin)

    def tp(x, y):
        return margin + x * scale, margin + (b_height - y) * scale

    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {sw} {sh}"'
        f' width="{sw}" height="{sh}" style="background:#f8fafc;font-family:Segoe UI,sans-serif;">',
    ]

    # ① Render Walls
    for w in walls:
        x1, y1 = tp(w.x1, w.y1)
        x2, y2 = tp(w.x2, w.y2)
        wall_color = "#0f172a" if w.wall_type == "exterior" else "#334155"
        stroke_w = 4.5 if w.wall_type == "exterior" else 3.0
        lines.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                     f'stroke="{wall_color}" stroke-width="{stroke_w}" stroke-linecap="square"/>')

    # ② Render Doors
    for d in doors:
        dw = d.width * scale
        if d.orientation == "h":
            hx, hy = tp(d.x, d.y)
            ex = hx + dw
            # Wall gap mask
            lines.append(f'<line x1="{hx:.1f}" y1="{hy:.1f}" x2="{ex:.1f}" y2="{hy:.1f}" '
                         f'stroke="#f8fafc" stroke-width="6"/>')
            # Door leaf
            lines.append(f'<line x1="{hx:.1f}" y1="{hy:.1f}" x2="{ex:.1f}" y2="{hy:.1f}" '
                         f'stroke="#ef4444" stroke-width="2.5"/>')
            sd = d.swing_dir
            if sd > 0:
                # Swing down
                lines.append(f'<path d="M {ex:.1f} {hy:.1f} A {dw:.1f} {dw:.1f} 0 0 1 {hx:.1f} {hy + dw:.1f}" '
                             f'stroke="#fca5a5" stroke-width="1.2" stroke-dasharray="4 3" fill="none"/>')
            else:
                # Swing up
                lines.append(f'<path d="M {ex:.1f} {hy:.1f} A {dw:.1f} {dw:.1f} 0 0 0 {hx:.1f} {hy - dw:.1f}" '
                             f'stroke="#fca5a5" stroke-width="1.2" stroke-dasharray="4 3" fill="none"/>')
        else:
            hx, hy = tp(d.x, d.y)
            ey = hy + dw
            # Wall gap mask
            lines.append(f'<line x1="{hx:.1f}" y1="{hy:.1f}" x2="{hx:.1f}" y2="{ey:.1f}" '
                         f'stroke="#f8fafc" stroke-width="6"/>')
            # Door leaf
            lines.append(f'<line x1="{hx:.1f}" y1="{hy:.1f}" x2="{hx:.1f}" y2="{ey:.1f}" '
                         f'stroke="#ef4444" stroke-width="2.5"/>')
            sd = d.swing_dir
            if sd > 0:
                # Swing right
                lines.append(f'<path d="M {hx:.1f} {ey:.1f} A {dw:.1f} {dw:.1f} 0 0 0 {hx + dw:.1f} {hy:.1f}" '
                             f'stroke="#fca5a5" stroke-width="1.2" stroke-dasharray="4 3" fill="none"/>')
            else:
                # Swing left
                lines.append(f'<path d="M {hx:.1f} {ey:.1f} A {dw:.1f} {dw:.1f} 0 0 1 {hx - dw:.1f} {hy:.1f}" '
                             f'stroke="#fca5a5" stroke-width="1.2" stroke-dasharray="4 3" fill="none"/>')

    # ③ Render Windows
    for w in windows:
        if w.orientation == "h":
            wx, wy = tp(w.x, w.y)
            ww = w.width * scale
            lines.append(f'<rect x="{wx:.1f}" y="{wy - 4:.1f}" width="{ww:.1f}" height="8" '
                         f'fill="#bae6fd" stroke="#0284c7" stroke-width="2" rx="1"/>')
            lines.append(f'<line x1="{wx:.1f}" y1="{wy:.1f}" x2="{wx + ww:.1f}" y2="{wy:.1f}" '
                         f'stroke="#0284c7" stroke-width="1"/>')
        else:
            wx, wy = tp(w.x, w.y)
            wh = w.width * scale
            lines.append(f'<rect x="{wx - 4:.1f}" y="{wy:.1f}" width="8" height="{wh:.1f}" '
                         f'fill="#bae6fd" stroke="#0284c7" stroke-width="2" rx="1"/>')
            lines.append(f'<line x1="{wx:.1f}" y1="{wy:.1f}" x2="{wx:.1f}" y2="{wy + wh:.1f}" '
                         f'stroke="#0284c7" stroke-width="1"/>')

    lines.append('</svg>')

    with open(filepath, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
