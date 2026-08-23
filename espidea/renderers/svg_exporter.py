"""
SVG Vector Exporter Module - Doors & Windows Only
"""

from ..models.elements import Door, WindowSegment

def export_svg(filepath, rooms=None, b_width=30.0, b_height=20.0, doors=None, windows=None):
    """
    Export floor plan as SVG vector graphic containing only doors and windows.
    Supports flexible arguments for backward compatibility.
    """
    # If doors or windows were passed as positional args in custom orders
    if doors is None and isinstance(rooms, list):
        # Check if rooms actually contains Door or WindowSegment instances
        actual_doors = [x for x in rooms if isinstance(x, Door)]
        actual_windows = [x for x in rooms if isinstance(x, WindowSegment)]
        if actual_doors or actual_windows:
            doors = actual_doors
            windows = actual_windows
    
    if doors is None:
        doors = []
    if windows is None:
        windows = []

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

    # Render Windows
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

    # Render Doors
    for d in doors:
        dw = d.width * scale
        if d.orientation == "h":
            hx, hy = tp(d.x, d.y)
            ex = hx + dw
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

    lines.append('</svg>')

    with open(filepath, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
