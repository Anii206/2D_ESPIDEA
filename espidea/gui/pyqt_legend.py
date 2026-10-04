"""
PyQt6 Architectural Room Types Legend Panel
Displays color swatches and symbols for all 12 room categories.
"""

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QGridLayout, QWidget
)
from ..models.room import ROOM_TYPES, CAT_COLORS


class PyQtLegendPanel(QFrame):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setStyleSheet("""
            QFrame#legend_card {
                background-color: #0f172a;
                border: 1px solid #334155;
                border-radius: 6px;
                padding: 6px;
            }
            QLabel {
                color: #cbd5e1;
                font-family: 'Segoe UI', sans-serif;
                font-size: 10px;
                font-weight: 600;
            }
        """)
        self.setObjectName("legend_card")
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 6, 8, 6)
        layout.setSpacing(4)

        title = QLabel("🎨 Room Types & Legend")
        title.setStyleSheet("font-size: 11px; font-weight: bold; color: #38bdf8;")
        layout.addWidget(title)

        grid = QGridLayout()
        grid.setContentsMargins(0, 0, 0, 0)
        grid.setSpacing(4)

        for idx, cat_name in enumerate(ROOM_TYPES):
            fill_col, border_col = CAT_COLORS.get(cat_name, ("#eff6ff", "#2563eb"))
            row = idx // 2
            col = (idx % 2) * 2

            swatch = QFrame()
            swatch.setFixedSize(12, 12)
            swatch.setStyleSheet(f"background-color: {fill_col}; border: 1.5px solid {border_col}; border-radius: 2px;")

            lbl = QLabel(cat_name)

            grid.addWidget(swatch, row, col)
            grid.addWidget(lbl, row, col + 1)

        layout.addLayout(grid)
