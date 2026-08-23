"""
Standalone Asset Generator CLI Tool
"""

import sys
import os

from espidea.data.first_floor import build_floor_data
from espidea.renderers.svg_exporter import export_svg

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

def main():
    print("Generating 2D ESPIDEA First Floor Assets...")
    rooms, doors, windows, furniture = build_floor_data()

    svg_file = "first_floor_plan.svg"
    export_svg(svg_file, rooms, b_width=30.0, b_height=20.0)
    print(f"Exported SVG floor plan: {svg_file}")
    print("All floor plan assets generated successfully!")

if __name__ == "__main__":
    main()
