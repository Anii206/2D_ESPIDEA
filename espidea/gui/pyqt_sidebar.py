"""
PyQt6 Interactive Sidebar Component
Includes Tool Modes (Select, Draw Room, Draw Partition, Door, Window),
Active Category / Color Selector, Outer Building Border Settings,
Project Save/Load, Layer Toggles, and Real-Time Tree Inspection.
"""

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QCheckBox, QPushButton,
    QTreeWidget, QTreeWidgetItem, QHeaderView, QComboBox, QButtonGroup, QRadioButton,
    QDoubleSpinBox
)

class PyQtSidebar(QFrame):
    layerToggled = pyqtSignal(str, bool)
    toolModeChanged = pyqtSignal(str)
    categoryChanged = pyqtSignal(str)
    snapChanged = pyqtSignal(float)
    buildingSizeRequested = pyqtSignal()
    buildingSizeChanged = pyqtSignal(float, float)
    addRoomRequested = pyqtSignal()
    editRoomRequested = pyqtSignal()
    deleteRoomRequested = pyqtSignal()
    saveProjectRequested = pyqtSignal()
    loadProjectRequested = pyqtSignal()
    clearProjectRequested = pyqtSignal()
    exportSvgRequested = pyqtSignal()
    resetViewRequested = pyqtSignal()
    roomSelected = pyqtSignal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(330)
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
                font-size: 12px;
                padding: 3px 0px;
                font-weight: 600;
            }
            QRadioButton::indicator {
                width: 14px;
                height: 14px;
            }
            QCheckBox {
                color: #cbd5e1;
                font-size: 12px;
                padding: 1px 0px;
            }
            QCheckBox::indicator {
                width: 14px;
                height: 14px;
            }
            QComboBox {
                background-color: #0f172a;
                color: #f8fafc;
                border: 1px solid #334155;
                border-radius: 5px;
                padding: 5px;
                font-size: 12px;
                font-weight: bold;
            }
            QPushButton {
                background-color: #0284c7;
                color: white;
                font-weight: bold;
                border-radius: 5px;
                padding: 6px;
                font-size: 12px;
            }
            QPushButton:hover {
                background-color: #0369a1;
            }
            QPushButton#tool_btn {
                background-color: #334155;
                text-align: left;
                padding-left: 10px;
            }
            QPushButton#tool_btn:hover {
                background-color: #475569;
            }
            QPushButton#danger {
                background-color: #dc2626;
            }
            QPushButton#danger:hover {
                background-color: #b91c1c;
            }
            QPushButton#secondary {
                background-color: #475569;
            }
            QPushButton#secondary:hover {
                background-color: #334155;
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

        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 10, 12, 10)
        layout.setSpacing(7)

        # Header
        title = QLabel("2D ARCHITECT STUDIO")
        title.setStyleSheet("font-size: 15px; font-weight: bold; color: #38bdf8;")
        layout.addWidget(title)

        subtitle = QLabel("Interactive Architectural Design & Floor Plan Builder")
        subtitle.setStyleSheet("font-size: 10px; color: #94a3b8;")
        layout.addWidget(subtitle)

        # Metrics Card (Footprint & Outer Boundary)
        self.card = QFrame()
        self.card.setStyleSheet("background-color: #0f172a; border-radius: 6px; padding: 6px;")
        card_layout = QVBoxLayout(self.card)
        card_layout.setContentsMargins(8, 6, 8, 6)
        card_layout.setSpacing(4)

        card_title = QLabel("Building Footprint & Area")
        card_title.setStyleSheet("font-size: 11px; font-weight: bold; color: #f8fafc;")
        card_layout.addWidget(card_title)

        # Direct Length / Width Adjustment Controls
        size_row = QHBoxLayout()
        w_lbl = QLabel("Width:")
        w_lbl.setStyleSheet("font-size: 10px; color: #94a3b8; font-weight: bold;")
        self.w_spin = QDoubleSpinBox()
        self.w_spin.setRange(5.0, 10000.0)
        self.w_spin.setSingleStep(5.0)
        self.w_spin.setSuffix(" m")
        self.w_spin.setValue(160.0)
        self.w_spin.valueChanged.connect(self._on_spin_size_changed)

        h_lbl = QLabel("Depth:")
        h_lbl.setStyleSheet("font-size: 10px; color: #94a3b8; font-weight: bold;")
        self.h_spin = QDoubleSpinBox()
        self.h_spin.setRange(5.0, 10000.0)
        self.h_spin.setSingleStep(5.0)
        self.h_spin.setSuffix(" m")
        self.h_spin.setValue(100.0)
        self.h_spin.valueChanged.connect(self._on_spin_size_changed)

        size_row.addWidget(w_lbl)
        size_row.addWidget(self.w_spin)
        size_row.addWidget(h_lbl)
        size_row.addWidget(self.h_spin)
        card_layout.addLayout(size_row)

        self.metrics_lbl = QLabel("")
        self.metrics_lbl.setStyleSheet("font-size: 10px; color: #94a3b8;")
        card_layout.addWidget(self.metrics_lbl)

        drag_hint = QLabel("💡 Tip: Drag the blue boundary handles on canvas to resize area anytime.")
        drag_hint.setStyleSheet("font-size: 9px; color: #38bdf8; font-style: italic;")
        card_layout.addWidget(drag_hint)

        layout.addWidget(self.card)

        # Drawing Tool Mode Section
        tools_title = QLabel("Interactive Drawing Tools")
        tools_title.setStyleSheet("font-size: 12px; font-weight: bold; color: #cbd5e1;")
        layout.addWidget(tools_title)

        self.mode_group = QButtonGroup(self)
        tool_modes = [
            ("👆 Select / Move / Inspect", "select"),
            ("✏️ Draw Room (Drag on Canvas)", "draw_room"),
            ("🧱 Draw Sub-Room Partition", "draw_subroom"),
            ("🚪 Place Door (Click Wall)", "door"),
            ("🪟 Place Window (Click Wall)", "window"),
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
        cat_lbl.setStyleSheet("font-size: 11px; color: #94a3b8; font-weight: bold;")
        cat_layout.addWidget(cat_lbl)

        self.cat_combo = QComboBox()
        for cat_name in ["Classroom", "Lecture Hall", "Laboratory", "Faculty", "Administration", "Library", "Concourse", "Foyer", "Amenities", "Outdoor", "Room"]:
            self.cat_combo.addItem(cat_name)
        self.cat_combo.currentTextChanged.connect(self.categoryChanged.emit)
        cat_layout.addWidget(self.cat_combo)
        layout.addLayout(cat_layout)

        # Snap Grid Selector for scale precision
        snap_layout = QHBoxLayout()
        snap_lbl = QLabel("Grid Snap:")
        snap_lbl.setStyleSheet("font-size: 11px; color: #94a3b8; font-weight: bold;")
        snap_layout.addWidget(snap_lbl)

        self.snap_combo = QComboBox()
        self.snap_combo.addItem("1.0m (Standard)", 1.0)
        self.snap_combo.addItem("0.5m (Fine)", 0.5)
        self.snap_combo.addItem("2.0m", 2.0)
        self.snap_combo.addItem("5.0m (Large)", 5.0)
        self.snap_combo.addItem("10.0m (Masterplan)", 10.0)
        self.snap_combo.addItem("Free / Off (0.1m)", 0.1)
        self.snap_combo.currentIndexChanged.connect(self._on_snap_changed)
        snap_layout.addWidget(self.snap_combo)
        layout.addLayout(snap_layout)

        # Primary Action Buttons
        btn_grid1 = QHBoxLayout()
        border_btn = QPushButton("📐 Outer Border")
        border_btn.setObjectName("action_gold")
        border_btn.clicked.connect(self.buildingSizeRequested.emit)
        btn_grid1.addWidget(border_btn)

        add_btn = QPushButton("+ Add Room")
        add_btn.clicked.connect(self.addRoomRequested.emit)
        btn_grid1.addWidget(add_btn)
        layout.addLayout(btn_grid1)

        btn_grid2 = QHBoxLayout()
        edit_btn = QPushButton("✏️ Edit Room")
        edit_btn.setObjectName("secondary")
        edit_btn.clicked.connect(self.editRoomRequested.emit)
        btn_grid2.addWidget(edit_btn)

        del_btn = QPushButton("🗑️ Delete")
        del_btn.setObjectName("danger")
        del_btn.clicked.connect(self.deleteRoomRequested.emit)
        btn_grid2.addWidget(del_btn)
        layout.addLayout(btn_grid2)

        # Save & Open & SVG Buttons
        btn_grid3 = QHBoxLayout()
        save_btn = QPushButton("💾 Save JSON")
        save_btn.setObjectName("action_emerald")
        save_btn.clicked.connect(self.saveProjectRequested.emit)
        btn_grid3.addWidget(save_btn)

        open_btn = QPushButton("📂 Open JSON")
        open_btn.setObjectName("secondary")
        open_btn.clicked.connect(self.loadProjectRequested.emit)
        btn_grid3.addWidget(open_btn)

        svg_btn = QPushButton("Export SVG")
        svg_btn.clicked.connect(self.exportSvgRequested.emit)
        btn_grid3.addWidget(svg_btn)
        layout.addLayout(btn_grid3)

        # Display Layer Toggles (Collapsible or Compact)
        toggles_title = QLabel("Display Layers")
        toggles_title.setStyleSheet("font-size: 11px; font-weight: bold; color: #94a3b8;")
        layout.addWidget(toggles_title)

        tog_layout = QHBoxLayout()
        self.cb_grid = QCheckBox("Grid")
        self.cb_grid.setChecked(True)
        self.cb_grid.toggled.connect(lambda v: self.layerToggled.emit("grid", v))
        tog_layout.addWidget(self.cb_grid)

        self.cb_labels = QCheckBox("Labels")
        self.cb_labels.setChecked(True)
        self.cb_labels.toggled.connect(lambda v: self.layerToggled.emit("labels", v))
        tog_layout.addWidget(self.cb_labels)

        self.cb_dims = QCheckBox("Dimensions")
        self.cb_dims.setChecked(True)
        self.cb_dims.toggled.connect(lambda v: self.layerToggled.emit("dims", v))
        tog_layout.addWidget(self.cb_dims)
        layout.addLayout(tog_layout)

        # Room Tree
        tree_title = QLabel("Rooms & Partitions List")
        tree_title.setStyleSheet("font-size: 11px; font-weight: bold; color: #cbd5e1;")
        layout.addWidget(tree_title)

        self.tree = QTreeWidget()
        self.tree.setHeaderLabels(["Name", "Type", "Area m²"])
        self.tree.header().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.tree.header().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.tree.header().setSectionResizeMode(2, QHeaderView.ResizeMode.ResizeToContents)
        self.tree.itemSelectionChanged.connect(self._on_tree_sel)
        layout.addWidget(self.tree)

        # Reset & Clear
        reset_btn = QPushButton("🔍 Fit View / Reset")
        reset_btn.setObjectName("secondary")
        reset_btn.clicked.connect(self.resetViewRequested.emit)
        layout.addWidget(reset_btn)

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

    def update_metrics(self, b_width, b_height, rooms):
        # Update spinboxes without feedback loop
        self.w_spin.blockSignals(True)
        self.h_spin.blockSignals(True)
        self.w_spin.setValue(float(b_width))
        self.h_spin.setValue(float(b_height))
        self.w_spin.blockSignals(False)
        self.h_spin.blockSignals(False)

        total_rooms = len(rooms)
        total_sub   = sum(len(r.sub_rooms) for r in rooms)
        total_area  = round(sum(r.area for r in rooms), 1)
        b_area      = round(b_width * b_height, 1)
        b_sqft      = round(b_area * 10.7639, 0)
        area_ha     = b_area / 10000.0
        area_acres  = b_area / 4046.86

        if b_area >= 10000:
            area_str = f"{b_area:,.0f} m² ({area_ha:.2f} ha / {area_acres:.1f} acres)"
        else:
            area_str = f"{b_area:,.0f} m² ({b_sqft:,.0f} sq ft)"

        pct = (total_area / max(1.0, b_area)) * 100.0

        self.metrics_lbl.setText(
            f"Boundary: {b_width:,.1f}m x {b_height:,.1f}m\n"
            f"Total Area: {area_str}\n"
            f"Built Rooms: {total_rooms} | Partitions: {total_sub}\n"
            f"Occupied Coverage: {total_area:,.1f} m² ({pct:.1f}%)"
        )

    def populate_tree(self, rooms):
        self.tree.clear()
        for idx, r in enumerate(rooms):
            item = QTreeWidgetItem(self.tree, [r.name, r.category, f"{r.area:.1f}"])
            item.setData(0, Qt.ItemDataRole.UserRole, idx)
            for sr in r.sub_rooms:
                sub_item = QTreeWidgetItem(item, [f"↳ {sr.name}", sr.category, f"{sr.area:.1f}"])
                sub_item.setData(0, Qt.ItemDataRole.UserRole, idx)
        self.tree.expandAll()

    def _on_tree_sel(self):
        items = self.tree.selectedItems()
        if items:
            idx = items[0].data(0, Qt.ItemDataRole.UserRole)
            if idx is not None:
                self.roomSelected.emit(idx)
