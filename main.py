"""
2D ESPIDEA - Architectural Floor Plan GUI App Entry Point
"""

import sys
import ctypes
import tkinter as tk

from espidea import enable_high_dpi
from espidea.gui.app import FloorPlanApp

def main():
    enable_high_dpi()

    root = tk.Tk()

    # Query & Set DPI scaling factor for crisp high-DPI font & vector rendering on Windows 11
    if sys.platform == "win32":
        try:
            hdc = ctypes.windll.user32.GetDC(0)
            dpi = ctypes.windll.gdi32.GetDeviceCaps(hdc, 88)  # LOGPIXELSX
            ctypes.windll.user32.ReleaseDC(0, hdc)
            if dpi > 0:
                root.tk.call('tk', 'scaling', dpi / 72.0)
        except Exception:
            pass

    try:
        root.state("zoomed")  # Start maximised on Windows
    except Exception:
        pass

    app = FloorPlanApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
