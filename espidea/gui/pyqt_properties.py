"""
PyQt6 Right-Side Properties Inspector Panel
Allows live editing of selected Room or Corridor properties (ID, Name, Type, Coordinates,
Dimensions, Oversize warnings) and inspection of connected BLE Doors.
"""

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QComboBox,
    QDoubleSpinBox, QPushButton, QScrollArea, QWidget, QMessageBox
)
from ..models.room import Room, Corridor, ROOM_TYPES, CAT_COLORS
from ..models.elements import Door, generate_unique_door_id


class PyQtPropertiesPanel(QFrame):
    propertyChanged = pyqtSignal(object)
    doorAdded = pyqtSignal(object)
    doorDeleted = pyqtSignal(object)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(300)
        self.setStyleSheet("""
            QFrame#prop_root {
                background-color: #1e293b;
                color: #f8fafc;
                border-left: 1px solid #334155;
            }
            QLabel {
                color: #cbd5e1;
                font-family: 'Segoe UI', sans-serif;
                font-size: 11px;
                font-weight: 600;
            }
            QLabel#header {
                color: #38bdf8;
                font-size: 13px;
                font-weight: bold;
            }
            QLabel#badge {
                background-color: #0f172a;
                color: #38bdf8;
                border: 1px solid #334155;
                border-radius: 4px;
                padding: 4px 8px;
                font-size: 11px;
                font-weight: bold;
            }
            QLabel#warn_badge {
                background-color: #450a0a;
                color: #f87171;
                border: 1px solid #ef4444;
                border-radius: 4px;
                padding: 4px 8px;
                font-size: 10px;
                font-weight: bold;
            }
            QLineEdit, QComboBox, QDoubleSpinBox {
                background-color: #0f172a;
                color: #f8fafc;
                border: 1px solid #334155;
                border-radius: 4px;
                padding: 4px 6px;
                font-size: 11px;
                font-family: 'Segoe UI', sans-serif;
            }
            QLineEdit:focus, QComboBox:focus, QDoubleSpinBox:focus {
                border: 1px solid #0284c7;
            }
            QPushButton {
                background-color: #0284c7;
                color: white;
                font-weight: bold;
                border-radius: 4px;
                padding: 5px 10px;
                font-size: 11px;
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
        """)
        self.setObjectName("prop_root")

        self.current_item = None
        self.all_rooms = []
        self.all_doors = []

        self._build_ui()
        self.set_item(None)

    def _build_ui(self):
        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(10, 8, 10, 8)
        root_layout.setSpacing(6)

        header_lbl = QLabel("PROPERTIES INSPECTOR")
        header_lbl.setObjectName("header")
        root_layout.addWidget(header_lbl)

        # Scroll area for smooth responsiveness
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("background: transparent; border: none;")

        container = QWidget()
        self.layout = QVBoxLayout(container)
        self.layout.setContentsMargins(0, 0, 0, 0)
        self.layout.setSpacing(8)

        # Item Type Title
        self.title_lbl = QLabel("No Selection")
        self.title_lbl.setStyleSheet("font-size: 12px; font-weight: bold; color: #f8fafc;")
        self.layout.addWidget(self.title_lbl)

        # Oversize Warning Badge
        self.warn_lbl = QLabel("⚠️ Size exceeds 20.0m on side!")
        self.warn_lbl.setObjectName("warn_badge")
        self.warn_lbl.setVisible(False)
        self.layout.addWidget(self.warn_lbl)

        # ID Row
        self.id_layout = QVBoxLayout()
        self.id_lbl = QLabel("Unique ID:")
        self.id_ent = QLineEdit()
        self.id_ent.editingFinished.connect(self._on_id_changed)
        self.id_layout.addWidget(self.id_lbl)
        self.id_layout.addWidget(self.id_ent)
        self.layout.addLayout(self.id_layout)

        # Name Row
        self.name_layout = QVBoxLayout()
        self.name_lbl = QLabel("Name / Label:")
        self.name_ent = QLineEdit()
        self.name_ent.textChanged.connect(self._on_name_changed)
        self.name_layout.addWidget(self.name_lbl)
        self.name_layout.addWidget(self.name_ent)
        self.layout.addLayout(self.name_layout)

        # Category / Room Type Row
        self.cat_layout = QVBoxLayout()
        self.cat_lbl = QLabel("Room Type:")
        self.cat_cb = QComboBox()
        for t in ROOM_TYPES:
            self.cat_cb.addItem(t)
        self.cat_cb.currentTextChanged.connect(self._on_type_changed)
        self.cat_layout.addWidget(self.cat_lbl)
        self.cat_layout.addWidget(self.cat_cb)
        self.layout.addLayout(self.cat_layout)

        # Coordinates Group
        pos_title = QLabel("Position (Meters):")
        pos_title.setStyleSheet("font-size: 10px; color: #94a3b8; font-weight: bold; margin-top: 4px;")
        self.layout.addWidget(pos_title)

        pos_row = QHBoxLayout()
        x_col = QVBoxLayout()
        x_lbl = QLabel("X (Left):")
        self.x_spin = QDoubleSpinBox()
        self.x_spin.setRange(0.0, 10000.0)
        self.x_spin.setSingleStep(0.5)
        self.x_spin.setSuffix(" m")
        self.x_spin.valueChanged.connect(self._on_geometry_changed)
        x_col.addWidget(x_lbl)
        x_col.addWidget(self.x_spin)

        y_col = QVBoxLayout()
        y_lbl = QLabel("Y (Bottom):")
        self.y_spin = QDoubleSpinBox()
        self.y_spin.setRange(0.0, 10000.0)
        self.y_spin.setSingleStep(0.5)
        self.y_spin.setSuffix(" m")
        self.y_spin.valueChanged.connect(self._on_geometry_changed)
        y_col.addWidget(y_lbl)
        y_col.addWidget(self.y_spin)

        pos_row.addLayout(x_col)
        pos_row.addLayout(y_col)
        self.layout.addLayout(pos_row)

        # Dimensions Group
        dim_title = QLabel("Dimensions (Meters):")
        dim_title.setStyleSheet("font-size: 10px; color: #94a3b8; font-weight: bold; margin-top: 4px;")
        self.layout.addWidget(dim_title)

        dim_row = QHBoxLayout()
        w_col = QVBoxLayout()
        w_lbl = QLabel("Width:")
        self.w_spin = QDoubleSpinBox()
        self.w_spin.setRange(0.5, 10000.0)
        self.w_spin.setSingleStep(0.5)
        self.w_spin.setSuffix(" m")
        self.w_spin.valueChanged.connect(self._on_geometry_changed)
        w_col.addWidget(w_lbl)
        w_col.addWidget(self.w_spin)

        h_col = QVBoxLayout()
        h_lbl = QLabel("Height:")
        self.h_spin = QDoubleSpinBox()
        self.h_spin.setRange(0.5, 10000.0)
        self.h_spin.setSingleStep(0.5)
        self.h_spin.setSuffix(" m")
        self.h_spin.valueChanged.connect(self._on_geometry_changed)
        h_col.addWidget(h_lbl)
        h_col.addWidget(self.h_spin)

        dim_row.addLayout(w_col)
        dim_row.addLayout(h_col)
        self.layout.addLayout(dim_row)

        # Area Info Badge
        self.area_badge = QLabel("Area: 0.0 m² (0.0 sq ft)")
        self.area_badge.setObjectName("badge")
        self.layout.addWidget(self.area_badge)

        # Connected BLE Doors List & Quick Add
        self.door_section_lbl = QLabel("Connected BLE Doors:")
        self.door_section_lbl.setStyleSheet("font-size: 11px; font-weight: bold; color: #38bdf8; margin-top: 6px;")
        self.layout.addWidget(self.door_section_lbl)

        self.doors_container = QVBoxLayout()
        self.layout.addLayout(self.doors_container)

        self.add_door_btn = QPushButton("➕ Add Door to Wall")
        self.add_door_btn.clicked.connect(self._on_add_door_to_room)
        self.layout.addWidget(self.add_door_btn)

        self.layout.addStretch()
        scroll.setWidget(container)
        root_layout.addWidget(scroll)

    def set_context(self, all_rooms, all_doors):
        self.all_rooms = all_rooms
        self.all_doors = all_doors

    def set_item(self, item):
        self.current_item = item

        if not item:
            self.title_lbl.setText("💡 Select a room, corridor or door to inspect properties.")
            self.title_lbl.setStyleSheet("font-size: 11px; color: #94a3b8; font-style: italic;")
            self.warn_lbl.setVisible(False)
            self._set_fields_enabled(False)
            self._clear_doors_list()
            return

        self._set_fields_enabled(True)
        is_room = isinstance(item, Room)
        is_corr = isinstance(item, Corridor)

        item_id = getattr(item, "id", "")
        item_name = getattr(item, "name", "")
        cat = getattr(item, "category", "Room")

        if is_room:
            self.title_lbl.setText(f"🏢 Room: [{item_id}] {item_name}")
            self.cat_cb.setVisible(True)
            self.cat_lbl.setVisible(True)
            idx = self.cat_cb.findText(cat)
            if idx >= 0:
                self.cat_cb.blockSignals(True)
                self.cat_cb.setCurrentIndex(idx)
                self.cat_cb.blockSignals(False)
        elif is_corr:
            self.title_lbl.setText(f"🚶 Corridor: [{item_id}] {item_name}")
            self.cat_cb.setVisible(False)
            self.cat_lbl.setVisible(False)
        else:
            self.title_lbl.setText(f"Item: {item_name}")

        self.title_lbl.setStyleSheet("font-size: 12px; font-weight: bold; color: #f8fafc;")

        # Populate Inputs
        self.id_ent.blockSignals(True)
        self.id_ent.setText(item_id)
        self.id_ent.blockSignals(False)

        self.name_ent.blockSignals(True)
        self.name_ent.setText(item_name)
        self.name_ent.blockSignals(False)

        self.x_spin.blockSignals(True)
        self.y_spin.blockSignals(True)
        self.w_spin.blockSignals(True)
        self.h_spin.blockSignals(True)

        self.x_spin.setValue(float(item.x))
        self.y_spin.setValue(float(item.y))
        self.w_spin.setValue(float(item.width))
        self.h_spin.setValue(float(item.height))

        self.x_spin.blockSignals(False)
        self.y_spin.blockSignals(False)
        self.w_spin.blockSignals(False)
        self.h_spin.blockSignals(False)

        self._update_metrics_view()
        self._refresh_doors_list()

    def _set_fields_enabled(self, enabled):
        self.id_ent.setEnabled(enabled)
        self.name_ent.setEnabled(enabled)
        self.cat_cb.setEnabled(enabled)
        self.x_spin.setEnabled(enabled)
        self.y_spin.setEnabled(enabled)
        self.w_spin.setEnabled(enabled)
        self.h_spin.setEnabled(enabled)
        self.add_door_btn.setEnabled(enabled)
        self.area_badge.setVisible(enabled)
        self.door_section_lbl.setVisible(enabled)

    def _update_metrics_view(self):
        if not self.current_item:
            return
        w = self.current_item.width
        h = self.current_item.height
        area = round(w * h, 1)
        sqft = round(area * 10.7639, 1)
        self.area_badge.setText(f"Area: {area:,.1f} m² ({sqft:,.0f} sq ft)")

        # Check oversize
        is_oversized = (w > 20.0 or h > 20.0)
        self.warn_lbl.setVisible(is_oversized)

    def _on_id_changed(self):
        if not self.current_item:
            return
        new_id = self.id_ent.text().strip().upper()
        if not new_id:
            self.id_ent.setText(getattr(self.current_item, "id", ""))
            return

        # Check duplicate
        for r in self.all_rooms:
            if r is not self.current_item and getattr(r, "id", "").strip().upper() == new_id:
                QMessageBox.warning(self, "Duplicate ID", f"ID '{new_id}' is already in use by another room.")
                self.id_ent.setText(getattr(self.current_item, "id", ""))
                return

        old_id = getattr(self.current_item, "id", "")
        self.current_item.id = new_id

        # Update connected doors references
        for d in self.all_doors:
            if getattr(d, "room_id", "") == old_id:
                d.room_id = new_id

        self.propertyChanged.emit(self.current_item)

    def _on_name_changed(self, text):
        if not self.current_item:
            return
        self.current_item.name = text.strip() or f"Room {getattr(self.current_item, 'id', '')}"
        self.propertyChanged.emit(self.current_item)

    def _on_type_changed(self, cat):
        if not self.current_item or not isinstance(self.current_item, Room):
            return
        self.current_item.category = cat
        fill_col, _ = CAT_COLORS.get(cat, ("#eff6ff", "#2563eb"))
        self.current_item.color = fill_col
        self.propertyChanged.emit(self.current_item)

    def _on_geometry_changed(self):
        if not self.current_item:
            return
        old_x, old_y = self.current_item.x, self.current_item.y
        new_x = self.x_spin.value()
        new_y = self.y_spin.value()
        new_w = self.w_spin.value()
        new_h = self.h_spin.value()

        dx = new_x - old_x
        dy = new_y - old_y

        self.current_item.x = new_x
        self.current_item.y = new_y
        self.current_item.width = new_w
        self.current_item.height = new_h

        # Shift sub-rooms
        for sr in getattr(self.current_item, "sub_rooms", []):
            sr.x += dx
            sr.y += dy

        self._update_metrics_view()
        self.propertyChanged.emit(self.current_item)

    def _clear_doors_list(self):
        while self.doors_container.count() > 0:
            item = self.doors_container.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

    def _refresh_doors_list(self):
        self._clear_doors_list()
        if not self.current_item:
            return

        r_id = getattr(self.current_item, "id", "")
        room_doors = [d for d in self.all_doors if (getattr(d, "room_id", "") and d.room_id.upper() == r_id.upper())]

        if not room_doors:
            no_door_lbl = QLabel("No doors connected to this room.")
            no_door_lbl.setStyleSheet("font-size: 10px; color: #94a3b8; font-style: italic;")
            self.doors_container.addWidget(no_door_lbl)
            return

        for d in room_doors:
            card = QFrame()
            card.setStyleSheet("background-color: #0f172a; border-radius: 4px; padding: 4px;")
            c_layout = QHBoxLayout(card)
            c_layout.setContentsMargins(4, 2, 4, 2)

            d_lbl = QLabel(f"🚪 [{d.id}] {d.side.upper()} ({d.width:.1f}m)")
            d_lbl.setStyleSheet("font-size: 10px; font-weight: bold; color: #38bdf8;")
            c_layout.addWidget(d_lbl, stretch=1)

            del_btn = QPushButton("✕")
            del_btn.setObjectName("danger")
            del_btn.setFixedSize(20, 20)
            del_btn.setToolTip("Remove Door")
            del_btn.clicked.connect(lambda checked, door=d: self._on_delete_door(door))
            c_layout.addWidget(del_btn)

            self.doors_container.addWidget(card)

    def _on_add_door_to_room(self):
        if not self.current_item:
            return
        r = self.current_item
        did = generate_unique_door_id(self.all_doors)
        # Default place on south wall center
        door_x = round(r.x + (r.width - 1.0) / 2.0, 1)
        door_y = round(r.y, 1)
        door = Door(door_x, door_y, 1.0, side="south", room_id=getattr(r, "id", ""), door_id=did)
        self.doorAdded.emit(door)
        self._refresh_doors_list()

    def _on_delete_door(self, door):
        self.doorDeleted.emit(door)
        self._refresh_doors_list()
