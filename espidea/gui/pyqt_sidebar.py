"""
PyQt6 Sidebar Component (Metrics, Legend, Layer Toggles, TreeWidget)
"""

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QCheckBox, QPushButton,
    QTreeWidget, QTreeWidgetItem, QHeaderView, QWidget
)

class PyQtSidebar(QFrame):
    layerToggled = pyqtSignal(str, bool)
    addRoomRequested = pyqtSignal()
    exportSvgRequested = pyqtSignal()
    resetViewRequested = pyqtSignal()
    roomSelected = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(320)
        self.setStyleSheet("""
            QFrame {
                background-color: #1e293b;
                color: #f8fafc;
                border: none;
            }
            QLabel {
                color: #f8fafc;
                font-family: 'Segoe UI';
            }
            QCheckBox {
                color: #e2e8f0;
                font-size: 13px;
                padding: 2px 0px;
            }
            QCheckBox::indicator {
                width: 16px;
                height: 16px;
            }
            QPushButton {
                background-color: #0284c7;
                color: white;
                font-weight: bold;
                border-radius: 6px;
                padding: 8px;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #0369a1;
            }
            QPushButton#secondary {
                background-color: #475569;
            }
            QPushButton#secondary:hover {
                background-color: #334155;
            }
            QTreeWidget {
                background-color: #0f172a;
                color: #e2e8f0;
                border: 1px solid #334155;
                border-radius: 6px;
                font-size: 12px;
            }
            QTreeWidget::item:selected {
                background-color: #0369a1;
                color: white;
            }
            QHeaderView::section {
                background-color: #1e3a8a;
                color: white;
                font-weight: bold;
                padding: 4px;
                border: none;
            }
        """)

        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.setSpacing(10)

        # Header
        title = QLabel("2D ESPIDEA ARCHITECT")
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #38bdf8;")
        layout.addWidget(title)

        subtitle = QLabel("PyQt6 Extended First Floor Building Inspector")
        subtitle.setStyleSheet("font-size: 11px; color: #94a3b8;")
        layout.addWidget(subtitle)

        # Metrics Card
        self.card = QFrame()
        self.card.setStyleSheet("background-color: #0f172a; border-radius: 8px; padding: 8px;")
        card_layout = QVBoxLayout(self.card)
        card_title = QLabel("Building Metrics")
        card_title.setStyleSheet("font-size: 13px; font-weight: bold; color: #f8fafc;")
        card_layout.addWidget(card_title)

        self.metrics_lbl = QLabel("")
        self.metrics_lbl.setStyleSheet("font-size: 11px; color: #94a3b8;")
        card_layout.addWidget(self.metrics_lbl)
        layout.addWidget(self.card)

        # Layer Toggles
        toggles_title = QLabel("Display Layers")
        toggles_title.setStyleSheet("font-size: 13px; font-weight: bold; color: #cbd5e1;")
        layout.addWidget(toggles_title)

        self.cb_map = {}
        layers = [
            ("Grid Lines",       "grid"),
            ("Nested Sub-Rooms", "sub"),
            ("Furniture",        "furn"),
            ("Room Labels",      "labels"),
            ("Dimensions",       "dims"),
            ("Doors & Swings",   "doors"),
            ("Windows",          "windows"),
        ]
        for label_text, key in layers:
            cb = QCheckBox(label_text)
            cb.setChecked(True)
            cb.toggled.connect(lambda checked, k=key: self.layerToggled.emit(k, checked))
            layout.addWidget(cb)
            self.cb_map[key] = cb

        # Buttons
        btn_layout = QHBoxLayout()
        add_btn = QPushButton("+ Add Room")
        add_btn.clicked.connect(self.addRoomRequested.emit)
        btn_layout.addWidget(add_btn)

        svg_btn = QPushButton("Export SVG")
        svg_btn.clicked.connect(self.exportSvgRequested.emit)
        btn_layout.addWidget(svg_btn)

        layout.addLayout(btn_layout)

        reset_btn = QPushButton("Reset View")
        reset_btn.setObjectName("secondary")
        reset_btn.clicked.connect(self.resetViewRequested.emit)
        layout.addWidget(reset_btn)

        # Tree Widget
        tree_title = QLabel("Room Tree")
        tree_title.setStyleSheet("font-size: 13px; font-weight: bold; color: #cbd5e1;")
        layout.addWidget(tree_title)

        self.tree = QTreeWidget()
        self.tree.setHeaderLabels(["Room Name", "Type", "Area m²"])
        self.tree.header().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.tree.header().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.tree.header().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.tree.itemSelectionChanged.connect(self._on_tree_sel)
        layout.addWidget(self.tree)

    def update_metrics(self, b_width, b_height, rooms):
        total_rooms = len(rooms)
        total_sub   = sum(len(r.sub_rooms) for r in rooms)
        total_area  = round(sum(r.area for r in rooms), 1)
        sqft        = round(total_area * 10.7639, 0)
        self.metrics_lbl.setText(
            f"Footprint : {b_width} m x {b_height} m\n"
            f"Gross Area: {total_area} m² ({sqft:,.0f} sq ft)\n"
            f"Main Rooms: {total_rooms} | Sub-Rooms: {total_sub}"
        )

    def populate_tree(self, rooms):
        self.tree.clear()
        for idx, r in enumerate(rooms):
            item = QTreeWidgetItem(self.tree, [r.name, r.category, str(r.area)])
            item.setData(0, Qt.ItemDataRole.UserRole, idx)
            for sr in r.sub_rooms:
                sub_item = QTreeWidgetItem(item, [f"↳ {sr.name}", sr.category, str(sr.area)])
                sub_item.setData(0, Qt.ItemDataRole.UserRole, idx)
        self.tree.expandAll()

    def _on_tree_sel(self):
        items = self.tree.selectedItems()
        if items:
            idx = items[0].data(0, Qt.ItemDataRole.UserRole)
            if idx is not None:
                self.roomSelected.emit(idx)
