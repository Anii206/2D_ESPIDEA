"""
PyQt6 Interactive Sidebar Component
Includes Tool Modes (Select, Draw Room, Draw Corridor, Draw Partition, Door, Window),
Active Category / Room Type Selector (12 Standard Types), Building Footprint Settings (120x90m),
Layer Toggles (Grid, Labels, Dims, Doors, Minimap, Guides), Room Types Legend, and Real-Time Tree Inspection.
"""

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QCheckBox, QPushButton,
    QTreeWidget, QTreeWidgetItem, QHeaderView, QComboBox, QButtonGroup, QRadioButton,
    QDoubleSpinBox, QScrollArea, QWidget
)
from ..models.room import ROOM_TYPES, CAT_COLORS
from .pyqt_legend import PyQtLegendPanel


class PyQtSidebar(QFrame):
    layerToggled = pyqtSignal(str, bool)
    toolModeChanged = pyqtSignal(str)
    categoryChanged = pyqtSignal(str)
    snapChanged = pyqtSignal(float)
    buildingSizeRequested = pyqtSignal()
    buildingSizeChanged = pyqtSignal(float, float)
    addRoomRequested = pyqtSignal()
    addDoorRequested = pyqtSignal()
    editRoomRequested = pyqtSignal()
    deleteRoomRequested = pyqtSignal()
    saveProjectRequested = pyqtSignal()
    loadProjectRequested = pyqtSignal()
    clearProjectRequested = pyqtSignal()
    exportSvgRequested = pyqtSignal()
    validateRequested = pyqtSignal()
    resetViewRequested = pyqtSignal()
    roomSelected = pyqtSignal(int, str)  # (index, item_type: "room" or "corridor")

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(330)
        self.setStyleSheet("""
            QFrame#sidebar_root {
                background-color: #1e293b;
                color: #f8fafc;
                border-right: 1px solid #334155;
            }
            QLabel {
                color: #f8fafc;
                font-family: 'Segoe UI', sans-serif;
            }
            QDoubleSpinBox {
                background-color: #0f172a;
                color: #38bdf8;
                border: 1px solid #334155;
                border-radius: 4px;
                padding: 3px 5px;
                font-size: 11px;
                font-weight: bold;
                font-family: 'Segoe UI';
            }
            QRadioButton {
                color: #e2e8f0;
                font-size: 11px;
                padding: 2px 0px;
                font-weight: 600;
            }
            QRadioButton::indicator {
                width: 13px;
                height: 13px;
            }
            QCheckBox {
                color: #cbd5e1;
                font-size: 11px;
                padding: 1px 0px;
            }
            QCheckBox::indicator {
                width: 13px;
                height: 13px;
            }
            QComboBox {
                background-color: #0f172a;
                color: #f8fafc;
                border: 1px solid #334155;
                border-radius: 5px;
                padding: 4px 6px;
                font-size: 11px;
                font-weight: bold;
            }
            QPushButton {
                background-color: #0284c7;
                color: white;
                font-weight: bold;
                border-radius: 5px;
                padding: 5px 8px;
                font-size: 11px;
                font-family: 'Segoe UI', sans-serif;
            }
            QPushButton:hover {
                background-color: #0369a1;
            }
            QPushButton#danger {
                background-color: #dc2626;
            }
            QPushButton#danger:hover {
                background-color: #b91c1c;
            }
            QPushButton#secondary {
                background-color: #334155;
            }
            QPushButton#secondary:hover {
                background-color: #475569;
            }
            QPushButton#action_gold {
                background-color: #d97706;
            }
            QPushButton#action_gold:hover {
                background-color: #b45309;
            }
            QPushButton#action_emerald {
                background-color: #059669;
            }
            QPushButton#action_emerald:hover {
                background-color: #047857;
            }
            QPushButton#action_indigo {
                background-color: #4f46e5;
            }
            QPushButton#action_indigo:hover {
                background-color: #4338ca;
            }
            QTreeWidget {
                background-color: #0f172a;
                color: #e2e8f0;
                border: 1px solid #334155;
                border-radius: 6px;
                font-size: 11px;
            }
            QTreeWidget::item:selected {
                background-color: #0369a1;
                color: white;
            }
            QHeaderView::section {
                background-color: #1e3a8a;
                color: white;
                font-weight: bold;
                padding: 3px;
                border: none;
            }
        """)
        self.setObjectName("sidebar_root")
        self._build_ui()

    def _build_ui(self):
        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("background: transparent; border: none;")

        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(6)

        # Header
        title = QLabel("2D ARCHITECT STUDIO")
        title.setStyleSheet("font-size: 14px; font-weight: bold; color: #38bdf8;")
        layout.addWidget(title)

        subtitle = QLabel("Indoor Positioning & BLE Floor Plan Engine")
        subtitle.setStyleSheet("font-size: 10px; color: #94a3b8;")
        layout.addWidget(subtitle)

        # Metrics Card
        self.card = QFrame()
        self.card.setStyleSheet("background-color: #0f172a; border-radius: 6px; padding: 5px;")
        card_layout = QVBoxLayout(self.card)
        card_layout.setContentsMargins(7, 5, 7, 5)
        card_layout.setSpacing(3)

        card_title = QLabel("Building Footprint (Ground Floor)")
        card_title.setStyleSheet("font-size: 11px; font-weight: bold; color: #f8fafc;")
        card_layout.addWidget(card_title)

        size_row = QHBoxLayout()
        w_lbl = QLabel("Width:")
        w_lbl.setStyleSheet("font-size: 10px; color: #94a3b8; font-weight: bold;")
        self.w_spin = QDoubleSpinBox()
        self.w_spin.setRange(5.0, 10000.0)
        self.w_spin.setSingleStep(5.0)
        self.w_spin.setSuffix(" m")
        self.w_spin.setValue(120.0)
        self.w_spin.valueChanged.connect(self._on_spin_size_changed)

        h_lbl = QLabel("Depth:")
        h_lbl.setStyleSheet("font-size: 10px; color: #94a3b8; font-weight: bold;")
        self.h_spin = QDoubleSpinBox()
        self.h_spin.setRange(5.0, 10000.0)
        self.h_spin.setSingleStep(5.0)
        self.h_spin.setSuffix(" m")
        self.h_spin.setValue(90.0)
        self.h_spin.valueChanged.connect(self._on_spin_size_changed)

        size_row.addWidget(w_lbl)
        size_row.addWidget(self.w_spin)
        size_row.addWidget(h_lbl)
        size_row.addWidget(self.h_spin)
        card_layout.addLayout(size_row)

        self.metrics_lbl = QLabel("")
        self.metrics_lbl.setStyleSheet("font-size: 10px; color: #94a3b8;")
        card_layout.addWidget(self.metrics_lbl)

        layout.addWidget(self.card)

        # Drawing Tool Mode Section
        tools_title = QLabel("Interactive Drafting Tools")
        tools_title.setStyleSheet("font-size: 11px; font-weight: bold; color: #cbd5e1;")
        layout.addWidget(tools_title)

        self.mode_group = QButtonGroup(self)
        tool_modes = [
            ("👆 Select / Inspect / Move", "select"),
            ("✏️ Draw Room (Drag Canvas)", "draw_room"),
            ("🚶 Draw Corridor (Walkable Zone)", "draw_corridor"),
            ("🧱 Draw Partition Sub-Zone", "draw_subroom"),
            ("🚪 Place Door & Beacon", "door"),
            ("🪟 Place Window", "window"),
        ]
        for idx, (label_text, mode_id) in enumerate(tool_modes):
            rb = QRadioButton(label_text)
            if mode_id == "select":
                rb.setChecked(True)
            self.mode_group.addButton(rb, idx)
            rb.toggled.connect(lambda checked, m=mode_id: self._on_mode_toggled(checked, m))
            layout.addWidget(rb)

        # Active Category Selector
        cat_layout = QHBoxLayout()
        cat_lbl = QLabel("Room Type:")
        cat_lbl.setStyleSheet("font-size: 10px; color: #94a3b8; font-weight: bold;")
        cat_layout.addWidget(cat_lbl)

        self.cat_combo = QComboBox()
        for cat_name in ROOM_TYPES:
            self.cat_combo.addItem(cat_name)
        self.cat_combo.currentTextChanged.connect(self.categoryChanged.emit)
        cat_layout.addWidget(self.cat_combo)
        layout.addLayout(cat_layout)

        # Snap Grid Selector
        snap_layout = QHBoxLayout()
        snap_lbl = QLabel("Grid Snap:")
        snap_lbl.setStyleSheet("font-size: 10px; color: #94a3b8; font-weight: bold;")
        snap_layout.addWidget(snap_lbl)

        self.snap_combo = QComboBox()
        self.snap_combo.addItem("1.0m (Standard)", 1.0)
        self.snap_combo.addItem("0.5m (Fine)", 0.5)
        self.snap_combo.addItem("2.0m", 2.0)
        self.snap_combo.addItem("5.0m (Large)", 5.0)
        self.snap_combo.addItem("Free (0.1m)", 0.1)
        self.snap_combo.currentIndexChanged.connect(self._on_snap_changed)
        snap_layout.addWidget(self.snap_combo)
        layout.addLayout(snap_layout)

        # Primary Action Buttons
        btn_grid1 = QHBoxLayout()
        border_btn = QPushButton("📐 Outer Border")
        border_btn.setObjectName("action_gold")
        border_btn.clicked.connect(self.buildingSizeRequested.emit)
        btn_grid1.addWidget(border_btn)

        add_btn = QPushButton("➕ Add Room")
        add_btn.clicked.connect(self.addRoomRequested.emit)
        btn_grid1.addWidget(add_btn)

        door_btn = QPushButton("🚪 Add Door")
        door_btn.clicked.connect(self.addDoorRequested.emit)
        btn_grid1.addWidget(door_btn)
        layout.addLayout(btn_grid1)

        btn_grid2 = QHBoxLayout()
        edit_btn = QPushButton("✏️ Edit Selected")
        edit_btn.setObjectName("secondary")
        edit_btn.clicked.connect(self.editRoomRequested.emit)
        btn_grid2.addWidget(edit_btn)

        del_btn = QPushButton("🗑️ Delete")
        del_btn.setObjectName("danger")
        del_btn.clicked.connect(self.deleteRoomRequested.emit)
        btn_grid2.addWidget(del_btn)
        layout.addLayout(btn_grid2)

        # Save, Open, Validate
        btn_grid3 = QHBoxLayout()
        save_btn = QPushButton("💾 Save JSON")
        save_btn.setObjectName("action_emerald")
        save_btn.clicked.connect(self.saveProjectRequested.emit)
        btn_grid3.addWidget(save_btn)

        open_btn = QPushButton("📂 Open JSON")
        open_btn.setObjectName("secondary")
        open_btn.clicked.connect(self.loadProjectRequested.emit)
        btn_grid3.addWidget(open_btn)

        validate_btn = QPushButton("🛡️ Validate")
        validate_btn.setObjectName("action_indigo")
        validate_btn.clicked.connect(self.validateRequested.emit)
        btn_grid3.addWidget(validate_btn)
        layout.addLayout(btn_grid3)

        # Display Layer Toggles
        toggles_title = QLabel("Display Layers & HUD")
        toggles_title.setStyleSheet("font-size: 11px; font-weight: bold; color: #94a3b8;")
        layout.addWidget(toggles_title)

        tog_row1 = QHBoxLayout()
        self.cb_grid = QCheckBox("Grid")
        self.cb_grid.setChecked(True)
        self.cb_grid.toggled.connect(lambda v: self.layerToggled.emit("grid", v))
        tog_row1.addWidget(self.cb_grid)

        self.cb_labels = QCheckBox("Labels")
        self.cb_labels.setChecked(True)
        self.cb_labels.toggled.connect(lambda v: self.layerToggled.emit("labels", v))
        tog_row1.addWidget(self.cb_labels)

        self.cb_dims = QCheckBox("Dims")
        self.cb_dims.setChecked(True)
        self.cb_dims.toggled.connect(lambda v: self.layerToggled.emit("dims", v))
        tog_row1.addWidget(self.cb_dims)
        layout.addLayout(tog_row1)

        tog_row2 = QHBoxLayout()
        self.cb_doors = QCheckBox("Doors")
        self.cb_doors.setChecked(True)
        self.cb_doors.toggled.connect(lambda v: self.layerToggled.emit("doors", v))
        tog_row2.addWidget(self.cb_doors)

        self.cb_minimap = QCheckBox("Minimap")
        self.cb_minimap.setChecked(True)
        self.cb_minimap.toggled.connect(lambda v: self.layerToggled.emit("minimap", v))
        tog_row2.addWidget(self.cb_minimap)

        self.cb_guides = QCheckBox("Guides")
        self.cb_guides.setChecked(True)
        self.cb_guides.toggled.connect(lambda v: self.layerToggled.emit("snap_guides", v))
        tog_row2.addWidget(self.cb_guides)
        layout.addLayout(tog_row2)

        # Legend Panel
        self.legend = PyQtLegendPanel()
        layout.addWidget(self.legend)

        # Room Tree
        tree_title = QLabel("Rooms, Corridors & BLE Doors")
        tree_title.setStyleSheet("font-size: 11px; font-weight: bold; color: #cbd5e1;")
        layout.addWidget(tree_title)

        self.tree = QTreeWidget()
        self.tree.setHeaderLabels(["ID / Name", "Type", "Area"])
        self.tree.setMinimumHeight(180)
        self.tree.header().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.tree.header().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.tree.header().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.tree.itemSelectionChanged.connect(self._on_tree_sel)
        layout.addWidget(self.tree)

        # Bottom Utilities
        bottom_row = QHBoxLayout()
        svg_btn = QPushButton("Export SVG")
        svg_btn.clicked.connect(self.exportSvgRequested.emit)
        bottom_row.addWidget(svg_btn)

        reset_btn = QPushButton("🔍 Fit View")
        reset_btn.setObjectName("secondary")
        reset_btn.clicked.connect(self.resetViewRequested.emit)
        bottom_row.addWidget(reset_btn)
        layout.addLayout(bottom_row)

        scroll.setWidget(container)
        root_layout.addWidget(scroll)

    def _on_mode_toggled(self, checked, mode_id):
        if checked:
            self.toolModeChanged.emit(mode_id)

    def _on_snap_changed(self, idx):
        val = self.snap_combo.currentData()
        if val is not None:
            self.snapChanged.emit(float(val))

    def _on_spin_size_changed(self):
        w = self.w_spin.value()
        h = self.h_spin.value()
        self.buildingSizeChanged.emit(w, h)

    def update_metrics(self, b_width, b_height, rooms, corridors=None, doors=None):
        corridors = corridors or []
        doors = doors or []

        self.w_spin.blockSignals(True)
        self.h_spin.blockSignals(True)
        self.w_spin.setValue(float(b_width))
        self.h_spin.setValue(float(b_height))
        self.w_spin.blockSignals(False)
        self.h_spin.blockSignals(False)

        total_rooms = len(rooms)
        total_corridors = len(corridors)
        total_doors = len(doors)
        total_area = round(sum(r.area for r in rooms) + sum(c.area for c in corridors), 1)
        b_area = round(b_width * b_height, 1)
        pct = (total_area / max(1.0, b_area)) * 100.0

        self.metrics_lbl.setText(
            f"Building: {b_width:,.1f}m x {b_height:,.1f}m ({b_area:,.0f} m²)\n"
            f"Rooms: {total_rooms} | Corridors: {total_corridors} | Doors: {total_doors}\n"
            f"Floor Coverage: {total_area:,.1f} m² ({pct:.1f}%)"
        )

    def populate_tree(self, rooms, corridors=None, doors=None):
        corridors = corridors or []
        doors = doors or []

        self.tree.clear()

        # 1. Rooms
        for idx, r in enumerate(rooms):
            rid = getattr(r, "id", "")
            r_title = f"[{rid}] {r.name}" if rid else r.name
            cat = getattr(r, "category", "Classroom")
            item = QTreeWidgetItem(self.tree, [r_title, cat, f"{r.area:.1f}m²"])
            item.setData(0, Qt.ItemDataRole.UserRole, (idx, "room"))

            for sr in getattr(r, "sub_rooms", []):
                sub_item = QTreeWidgetItem(item, [f"↳ {sr.name}", sr.category, f"{sr.area:.1f}m²"])
                sub_item.setData(0, Qt.ItemDataRole.UserRole, (idx, "room"))

            room_doors = [d for d in doors if (hasattr(d, "room_id") and d.room_id and (d.room_id == rid or d.room_id == r.name))]
            for d in room_doors:
                d_item = QTreeWidgetItem(item, [f"🚪 [{d.id}] Door ({d.side.upper()})", "BLE Beacon", f"{d.width:.1f}m"])
                d_item.setData(0, Qt.ItemDataRole.UserRole, (idx, "room"))

        # 2. Corridors
        for c_idx, c in enumerate(corridors):
            cid = getattr(c, "id", "")
            c_title = f"🚶 [{cid}] {c.name}" if cid else f"🚶 {c.name}"
            c_item = QTreeWidgetItem(self.tree, [c_title, "Corridor", f"{c.area:.1f}m²"])
            c_item.setData(0, Qt.ItemDataRole.UserRole, (c_idx, "corridor"))

        self.tree.expandAll()

    def _on_tree_sel(self):
        items = self.tree.selectedItems()
        if items:
            data = items[0].data(0, Qt.ItemDataRole.UserRole)
            if data is not None and isinstance(data, tuple):
                idx, itype = data
                self.roomSelected.emit(idx, itype)
