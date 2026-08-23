"""
PyQt6 Sidebar Component (Metrics, Legend, Layer Toggles, TreeWidget) - Doors & Windows Only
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
    elementSelected = pyqtSignal(object)
    roomSelected = pyqtSignal(object)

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

        subtitle = QLabel("Doors & Windows Inspector")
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
            ("Doors & Swings", "doors"),
            ("Windows",        "windows"),
        ]
        for label_text, key in layers:
            cb = QCheckBox(label_text)
            cb.setChecked(True)
            cb.toggled.connect(lambda checked, k=key: self.layerToggled.emit(k, checked))
            layout.addWidget(cb)
            self.cb_map[key] = cb

        # Buttons
        btn_layout = QHBoxLayout()
        svg_btn = QPushButton("Export SVG")
        svg_btn.clicked.connect(self.exportSvgRequested.emit)
        btn_layout.addWidget(svg_btn)

        reset_btn = QPushButton("Reset View")
        reset_btn.setObjectName("secondary")
        reset_btn.clicked.connect(self.resetViewRequested.emit)
        btn_layout.addWidget(reset_btn)

        layout.addLayout(btn_layout)

        # Tree Widget
        tree_title = QLabel("Architectural Elements")
        tree_title.setStyleSheet("font-size: 13px; font-weight: bold; color: #cbd5e1;")
        layout.addWidget(tree_title)

        self.tree = QTreeWidget()
        self.tree.setHeaderLabels(["Element", "Position", "Width"])
        self.tree.header().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.tree.header().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.tree.header().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.tree.itemSelectionChanged.connect(self._on_tree_sel)
        layout.addWidget(self.tree)

    def update_metrics(self, b_width, b_height, doors, windows=None):
        if windows is None and isinstance(doors, list):
            # rooms passed
            windows = []
        total_doors = len(doors) if doors else 0
        total_windows = len(windows) if windows else 0
        self.metrics_lbl.setText(
            f"Footprint: {b_width} m x {b_height} m\n"
            f"Total Doors: {total_doors}\n"
            f"Total Windows: {total_windows}"
        )

    def populate_tree(self, doors, windows=None):
        if windows is None:
            windows = []
        self.tree.clear()

        # Doors group
        doors_item = QTreeWidgetItem(self.tree, [f"Doors ({len(doors)})", "", ""])
        for idx, d in enumerate(doors):
            orient_str = "H" if d.orientation == "h" else "V"
            child = QTreeWidgetItem(doors_item, [f"Door #{idx+1} ({orient_str})", f"({d.x:.1f}, {d.y:.1f})", f"{d.width}m"])
            child.setData(0, Qt.ItemDataRole.UserRole, d)

        # Windows group
        win_item = QTreeWidgetItem(self.tree, [f"Windows ({len(windows)})", "", ""])
        for idx, w in enumerate(windows):
            orient_str = "H" if w.orientation == "h" else "V"
            child = QTreeWidgetItem(win_item, [f"Window #{idx+1} ({orient_str})", f"({w.x:.1f}, {w.y:.1f})", f"{w.width}m"])
            child.setData(0, Qt.ItemDataRole.UserRole, w)

        self.tree.expandAll()

    def _on_tree_sel(self):
        items = self.tree.selectedItems()
        if items:
            elem = items[0].data(0, Qt.ItemDataRole.UserRole)
            if elem is not None:
                self.elementSelected.emit(elem)
                self.roomSelected.emit(elem)
