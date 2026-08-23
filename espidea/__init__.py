"""
ESPIDEA - 2D First Floor Architectural Package
"""

import sys
import ctypes

__version__ = "2.0.0"

def enable_high_dpi():
    """Enable Windows 11 / 10 Per-Monitor High DPI Awareness for crisp text and graphics."""
    if sys.platform == "win32":
        try:
            # Per Monitor DPI Aware v2 (Windows 11 / Windows 10 Creators Update+)
            ctypes.windll.user32.SetProcessDpiAwarenessContext(-4)
        except Exception:
            try:
                # Per Monitor DPI Aware (Windows 8.1 / 10)
                ctypes.windll.shcore.SetProcessDpiAwareness(2)
            except Exception:
                try:
                    # System DPI Aware (Windows 7 / 8)
                    ctypes.windll.user32.SetProcessDPIAware()
                except Exception:
                    pass
