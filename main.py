"""
ESPIDEA - 2D Architectural Desktop Studio Entry Point
Supports PyQt6 / PySide6 with seamless native Tkinter fallback.
"""

import sys
import ctypes

from espidea import enable_high_dpi

# Attempt Qt6 imports (PyQt6 or PySide6)
USE_QT = False
try:
    from PyQt6.QtWidgets import QApplication
    from espidea.gui.pyqt_app import PyQtFloorPlanApp
    USE_QT = True
except ImportError:
    try:
        from PySide6.QtWidgets import QApplication
        from espidea.gui.pyqt_app import PyQtFloorPlanApp
        USE_QT = True
    except ImportError:
        import tkinter as tk
        from espidea.gui.app import FloorPlanApp

def main():
    enable_high_dpi()

    if USE_QT:
        app = QApplication(sys.argv)
        app.setStyle("Fusion")

        window = PyQtFloorPlanApp()
        window.showMaximized()

        sys.exit(app.exec())
    else:
        root = tk.Tk()
        if sys.platform == "win32":
            try:
                hdc = ctypes.windll.user32.GetDC(0)
                dpi = ctypes.windll.gdi32.GetDeviceCaps(hdc, 88)
                ctypes.windll.user32.ReleaseDC(0, hdc)
                if dpi > 0:
                    root.tk.call('tk', 'scaling', dpi / 72.0)
            except Exception:
                pass
        try:
            root.state("zoomed")
        except Exception:
            pass

        app = FloorPlanApp(root)
        root.mainloop()

if __name__ == "__main__":
    main()
