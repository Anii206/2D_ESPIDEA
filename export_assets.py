"""
ESPIDEA - Architectural Asset Export CLI Tool
"""

import sys
from espidea.data.first_floor import build_floor_data
from espidea.renderers.svg_exporter import export_svg

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

def main():
    print("Exporting ESPIDEA 2D Architectural Floor Plan Assets (Walls, Doors & Windows)...")
    walls, doors, windows, _ = build_floor_data()

    output_svg = "first_floor_architectural_plan.svg"
    export_svg(output_svg, walls=walls, doors=doors, windows=windows, b_width=30.0, b_height=20.0)
    print(f"✅ Successfully exported vector SVG plan: {output_svg}")

if __name__ == "__main__":
    main()
