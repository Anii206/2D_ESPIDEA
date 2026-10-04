"""
ESPIDEA - Architectural Asset Export CLI Tool
"""

import sys
from espidea.data.first_floor import build_floor_data, CAMPUS_WIDTH, CAMPUS_HEIGHT
from espidea.renderers.svg_exporter import export_svg

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

def main():
    print("Exporting ESPIDEA 2D Architectural Floor Plan Assets...")
    rooms, doors, windows, furniture = build_floor_data()

    output_svg = "first_floor_architectural_plan.svg"
    export_svg(output_svg, rooms, b_width=CAMPUS_WIDTH, b_height=CAMPUS_HEIGHT)
    print(f"✅ Successfully exported vector SVG plan: {output_svg}")

if __name__ == "__main__":
    main()
