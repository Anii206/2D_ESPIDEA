"""
PyQt6 Architectural Dialog Windows
Supports adding and editing rooms (with unique ID validation & 20m limit warnings),
corridors, doors (with BLE beacon / room association), windows, and building boundary settings.
"""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QLineEdit, QPushButton,
    QMessageBox, QComboBox, QLabel, QDoubleSpinBox
)
from ..models.room import (
    Room, SubRoom, Corridor, ROOM_TYPES, CAT_COLORS,
    generate_unique_room_id, generate_unique_corridor_id
)
from ..models.elements import Door, WindowSegment, Furniture, generate_unique_door_id

DIALOG_STYLE = """
    QDialog {
        background-color: #1e293b;
        color: #f8fafc;
        border: 1px solid #334155;
    }
    QLabel {
        color: #e2e8f0;
        font-weight: 600;
        font-size: 12px;
        font-family: 'Segoe UI', sans-serif;
    }
    QLineEdit, QComboBox, QDoubleSpinBox {
        background-color: #0f172a;
        color: #f8fafc;
        border: 1px solid #334155;
        border-radius: 4px;
        padding: 6px 8px;
        font-size: 12px;
        font-family: 'Segoe UI', sans-serif;
    }
    QLineEdit:focus, QComboBox:focus, QDoubleSpinBox:focus {
        border: 1px solid #0284c7;
    }
    QPushButton {
        background-color: #0284c7;
        color: white;
        font-weight: bold;
        border-radius: 5px;
        padding: 7px 14px;
        font-size: 12px;
        font-family: 'Segoe UI', sans-serif;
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
"""


class PyQtAddRoomDialog(QDialog):
    """Dialog to create a new room with custom ID, name, dimensions, category & color."""
    def __init__(self, parent=None, existing_rooms=None, default_x=0.0, default_y=0.0,
                 default_w=10.0, default_h=8.0, initial_category="Classroom"):
        super().__init__(parent)
        self.existing_rooms = existing_rooms or []
        self.setWindowTitle("Add Room")
        self.setFixedSize(380, 430)
        self.setStyleSheet(DIALOG_STYLE)

        self.default_x = default_x
        self.default_y = default_y
        self.default_w = default_w
        self.default_h = default_h
        self.initial_category = initial_category if initial_category in ROOM_TYPES else "Classroom"
        self.created_room = None
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        form = QFormLayout()

        auto_id = generate_unique_room_id(self.existing_rooms)
        self.id_ent = QLineEdit(auto_id)
        self.name_ent = QLineEdit(f"{self.initial_category} {auto_id}")
        self.x_ent = QLineEdit(f"{self.default_x:.1f}")
        self.y_ent = QLineEdit(f"{self.default_y:.1f}")
        self.w_ent = QLineEdit(f"{self.default_w:.1f}")
        self.h_ent = QLineEdit(f"{self.default_h:.1f}")

        self.cat_cb = QComboBox()
        for cat_name in ROOM_TYPES:
            self.cat_cb.addItem(cat_name)
        idx = self.cat_cb.findText(self.initial_category)
        if idx >= 0:
            self.cat_cb.setCurrentIndex(idx)
        self.cat_cb.currentTextChanged.connect(self._on_type_changed)

        form.addRow("Room ID (Unique):", self.id_ent)
        form.addRow("Room Name:", self.name_ent)
        form.addRow("Room Type:", self.cat_cb)
        form.addRow("X Position (m):", self.x_ent)
        form.addRow("Y Position (m):", self.y_ent)
        form.addRow("Width (m):", self.w_ent)
        form.addRow("Height (m):", self.h_ent)

        layout.addLayout(form)

        tip = QLabel("Note: Standard rooms should not exceed 20m on any side.")
        tip.setStyleSheet("font-size: 10px; color: #94a3b8; font-style: italic;")
        layout.addWidget(tip)

        btn_layout = QHBoxLayout()
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setObjectName("secondary")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)

        save_btn = QPushButton("Create Room")
        save_btn.clicked.connect(self._save)
        btn_layout.addWidget(save_btn)

        layout.addLayout(btn_layout)

    def _on_type_changed(self, cat):
        # Update name preview if user hasn't heavily customized it
        rid = self.id_ent.text().strip()
        curr_name = self.name_ent.text().strip()
        for t in ROOM_TYPES:
            if curr_name == f"{t} {rid}" or curr_name == f"Room {rid}" or not curr_name:
                self.name_ent.setText(f"{cat} {rid}")
                break

    def _save(self):
        try:
            rid = self.id_ent.text().strip().upper()
            if not rid:
                QMessageBox.warning(self, "Invalid ID", "Room ID cannot be empty.")
                return

            # Check duplicate ID
            for r in self.existing_rooms:
                if hasattr(r, "id") and r.id.strip().upper() == rid:
                    QMessageBox.warning(self, "Duplicate ID", f"A room with ID '{rid}' already exists. Please choose a unique ID.")
                    return

            name = self.name_ent.text().strip() or f"Room {rid}"
            rx = float(self.x_ent.text())
            ry = float(self.y_ent.text())
            rw = float(self.w_ent.text())
            rh = float(self.h_ent.text())
            cat = self.cat_cb.currentText()

            if rw <= 0 or rh <= 0:
                QMessageBox.warning(self, "Invalid Size", "Room width and height must be greater than 0.")
                return

            fill_col, _ = CAT_COLORS.get(cat, ("#eff6ff", "#2563eb"))

            # Warning if > 20m
            if rw > 20.0 or rh > 20.0:
                reply = QMessageBox.warning(
                    self, "Large Room Warning",
                    f"Room dimension ({rw:.1f}m x {rh:.1f}m) exceeds 20.0 m on a side.\nDo you want to proceed with this size?",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                    QMessageBox.StandardButton.Yes
                )
                if reply != QMessageBox.StandardButton.Yes:
                    return

            self.created_room = Room(name, rx, ry, rw, rh, color=fill_col, category=cat, room_id=rid)
            self.accept()
        except ValueError:
            QMessageBox.critical(self, "Input Error", "Please enter valid numeric values for dimensions and positions.")


class PyQtEditRoomDialog(QDialog):
    """Dialog to edit an existing room's ID, name, dimensions, position, and type."""
    def __init__(self, room, existing_rooms=None, parent=None):
        super().__init__(parent)
        self.room = room
        self.existing_rooms = existing_rooms or []
        self.setWindowTitle(f"Edit Room: {room.name} ({room.id})")
        self.setFixedSize(380, 430)
        self.setStyleSheet(DIALOG_STYLE)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.id_ent = QLineEdit(self.room.id or "")
        self.name_ent = QLineEdit(self.room.name)
        self.x_ent = QLineEdit(f"{self.room.x:.1f}")
        self.y_ent = QLineEdit(f"{self.room.y:.1f}")
        self.w_ent = QLineEdit(f"{self.room.width:.1f}")
        self.h_ent = QLineEdit(f"{self.room.height:.1f}")

        self.cat_cb = QComboBox()
        for cat_name in ROOM_TYPES:
            self.cat_cb.addItem(cat_name)
        idx = self.cat_cb.findText(self.room.category)
        if idx >= 0:
            self.cat_cb.setCurrentIndex(idx)

        form.addRow("Room ID (Unique):", self.id_ent)
        form.addRow("Room Name:", self.name_ent)
        form.addRow("Room Type:", self.cat_cb)
        form.addRow("X Position (m):", self.x_ent)
        form.addRow("Y Position (m):", self.y_ent)
        form.addRow("Width (m):", self.w_ent)
        form.addRow("Height (m):", self.h_ent)

        layout.addLayout(form)

        btn_layout = QHBoxLayout()
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setObjectName("secondary")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)

        save_btn = QPushButton("Save Changes")
        save_btn.clicked.connect(self._save)
        btn_layout.addWidget(save_btn)

        layout.addLayout(btn_layout)

    def _save(self):
        try:
            new_id = self.id_ent.text().strip().upper()
            if not new_id:
                QMessageBox.warning(self, "Invalid ID", "Room ID cannot be empty.")
                return

            # Check duplicate ID against other rooms
            for r in self.existing_rooms:
                if r is not self.room and hasattr(r, "id") and r.id.strip().upper() == new_id:
                    QMessageBox.warning(self, "Duplicate ID", f"A room with ID '{new_id}' already exists. Please choose a unique ID.")
                    return

            rx = float(self.x_ent.text())
            ry = float(self.y_ent.text())
            rw = float(self.w_ent.text())
            rh = float(self.h_ent.text())

            if rw <= 0 or rh <= 0:
                QMessageBox.warning(self, "Invalid Size", "Room width and height must be greater than 0.")
                return

            if (rw > 20.0 or rh > 20.0) and not self.room.is_oversized:
                reply = QMessageBox.warning(
                    self, "Large Room Warning",
                    f"Room dimension ({rw:.1f}m x {rh:.1f}m) exceeds 20.0 m on a side.\nDo you want to proceed with this size?",
                    QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                    QMessageBox.StandardButton.Yes
                )
                if reply != QMessageBox.StandardButton.Yes:
                    return

            self.room.id = new_id
            self.room.name = self.name_ent.text().strip() or self.room.name
            self.room.x = rx
            self.room.y = ry
            self.room.width = rw
            self.room.height = rh
            self.room.category = self.cat_cb.currentText()

            fill_col, _ = CAT_COLORS.get(self.room.category, ("#eff6ff", "#2563eb"))
            self.room.color = fill_col

            self.accept()
        except ValueError:
            QMessageBox.critical(self, "Input Error", "Please enter valid numeric values.")


class PyQtBuildingBorderDialog(QDialog):
    """Dialog to customize the outer building shell dimensions and border footprint."""
    def __init__(self, current_w=120.0, current_h=90.0, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Building Footprint & Outer Border Settings")
        self.setFixedSize(420, 370)
        self.setStyleSheet(DIALOG_STYLE)

        self.new_w = float(current_w)
        self.new_h = float(current_h)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)

        info = QLabel("Configure the total ground floor outer building footprint dimensions.\nRealistic ground floor default is 120.0m x 90.0m.")
        info.setStyleSheet("color: #94a3b8; font-size: 11px; margin-bottom: 8px;")
        layout.addWidget(info)

        form = QFormLayout()

        self.w_ent = QLineEdit(f"{self.new_w:.1f}")
        self.h_ent = QLineEdit(f"{self.new_h:.1f}")

        self.preset_cb = QComboBox()
        self.preset_cb.addItem("Custom Size")
        self.preset_cb.addItem("Ground Floor (120.0m x 90.0m = 10,800 m²) [Default]")
        self.preset_cb.addItem("Standard Academic Block (80.0m x 60.0m = 4,800 m²)")
        self.preset_cb.addItem("Medium Complex (50.0m x 35.0m = 1,750 m²)")
        self.preset_cb.addItem("Small Building (30.0m x 20.0m = 600 m²)")
        self.preset_cb.addItem("Large Campus Footprint (160.0m x 100.0m = 16,000 m²)")
        self.preset_cb.addItem("Mega Campus Block (300.0m x 200.0m = 60,000 m²)")
        self.preset_cb.currentIndexChanged.connect(self._on_preset_change)

        form.addRow("Preset Footprint:", self.preset_cb)
        form.addRow("Building Width (m):", self.w_ent)
        form.addRow("Building Depth/Height (m):", self.h_ent)

        layout.addLayout(form)

        btn_layout = QHBoxLayout()
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setObjectName("secondary")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)

        save_btn = QPushButton("Apply Building Border")
        save_btn.clicked.connect(self._save)
        btn_layout.addWidget(save_btn)

        layout.addLayout(btn_layout)

    def _on_preset_change(self, idx):
        presets = [
            None,
            (120.0, 90.0),
            (80.0, 60.0),
            (50.0, 35.0),
            (30.0, 20.0),
            (160.0, 100.0),
            (300.0, 200.0),
        ]
        if 0 < idx < len(presets) and presets[idx]:
            w, h = presets[idx]
            self.w_ent.setText(f"{w:.1f}")
            self.h_ent.setText(f"{h:.1f}")

    def _save(self):
        try:
            w = float(self.w_ent.text())
            h = float(self.h_ent.text())
            if w < 5.0 or h < 5.0:
                QMessageBox.warning(self, "Invalid Size", "Building footprint must be at least 5.0m x 5.0m.")
                return
            self.new_w = w
            self.new_h = h
            self.accept()
        except ValueError:
            QMessageBox.critical(self, "Input Error", "Please enter valid numeric values for dimensions.")


class PyQtAddDoorDialog(QDialog):
    """Dialog to place a door with BLE beacon mapping, room connection, and wall side."""
    def __init__(self, rooms=None, existing_doors=None, parent=None, default_x=0.0, default_y=0.0,
                 default_room_id="", default_side="south"):
        super().__init__(parent)
        self.rooms = rooms or []
        self.existing_doors = existing_doors or []
        self.setWindowTitle("Place Door & BLE Beacon")
        self.setFixedSize(360, 350)
        self.setStyleSheet(DIALOG_STYLE)
        self.default_x = default_x
        self.default_y = default_y
        self.default_room_id = default_room_id
        self.default_side = default_side
        self.created_door = None
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        form = QFormLayout()

        auto_id = generate_unique_door_id(self.existing_doors)
        self.id_ent = QLineEdit(auto_id)
        self.x_ent = QLineEdit(f"{self.default_x:.1f}")
        self.y_ent = QLineEdit(f"{self.default_y:.1f}")
        self.w_ent = QLineEdit("1.0")

        # Room combo
        self.room_cb = QComboBox()
        self.room_cb.addItem("(None / Direct Corridor)", "")
        for r in self.rooms:
            r_id = getattr(r, "id", "")
            r_label = f"{r_id} - {r.name}" if r_id else r.name
            self.room_cb.addItem(r_label, r_id or r.name)

        if self.default_room_id:
            idx = self.room_cb.findData(self.default_room_id)
            if idx >= 0:
                self.room_cb.setCurrentIndex(idx)

        # Wall Side combo
        self.side_cb = QComboBox()
        self.side_cb.addItem("South Wall (Bottom)", "south")
        self.side_cb.addItem("North Wall (Top)", "north")
        self.side_cb.addItem("West Wall (Left)", "west")
        self.side_cb.addItem("East Wall (Right)", "east")

        side_idx = self.side_cb.findData(self.default_side)
        if side_idx >= 0:
            self.side_cb.setCurrentIndex(side_idx)

        form.addRow("Door ID (Unique):", self.id_ent)
        form.addRow("Connected Room:", self.room_cb)
        form.addRow("Wall Side:", self.side_cb)
        form.addRow("Door Width (m):", self.w_ent)
        form.addRow("X Position (m):", self.x_ent)
        form.addRow("Y Position (m):", self.y_ent)

        layout.addLayout(form)

        info = QLabel("💡 A BLE beacon will be assigned to this Door ID for offline navigation.")
        info.setStyleSheet("font-size: 10px; color: #38bdf8; font-style: italic;")
        layout.addWidget(info)

        btn_layout = QHBoxLayout()
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setObjectName("secondary")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)

        save_btn = QPushButton("Place Door")
        save_btn.clicked.connect(self._save)
        btn_layout.addWidget(save_btn)

        layout.addLayout(btn_layout)

    def _save(self):
        try:
            door_id = self.id_ent.text().strip().upper()
            if not door_id:
                QMessageBox.warning(self, "Invalid ID", "Door ID cannot be empty.")
                return

            for d in self.existing_doors:
                if hasattr(d, "id") and d.id.strip().upper() == door_id:
                    QMessageBox.warning(self, "Duplicate ID", f"A door with ID '{door_id}' already exists.")
                    return

            x = float(self.x_ent.text())
            y = float(self.y_ent.text())
            w = float(self.w_ent.text())
            room_id = self.room_cb.currentData() or ""
            side = self.side_cb.currentData() or "south"

            self.created_door = Door(x, y, w, side=side, room_id=room_id, door_id=door_id)
            self.accept()
        except ValueError:
            QMessageBox.critical(self, "Input Error", "Please enter valid numeric values.")


class PyQtAddSubRoomDialog(QDialog):
    """Dialog to add a sub-room partition inside an existing room."""
    def __init__(self, room, parent=None):
        super().__init__(parent)
        self.room = room
        self.setWindowTitle(f"Add Sub-Room Partition in '{room.name}'")
        self.setFixedSize(360, 380)
        self.setStyleSheet(DIALOG_STYLE)

        self.created_subroom = None
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.name_ent = QLineEdit("Partition / Sub-Zone")
        self.x_ent = QLineEdit(f"{self.room.x:.1f}")
        self.y_ent = QLineEdit(f"{self.room.y:.1f}")
        self.w_ent = QLineEdit(f"{min(self.room.width, 3.0):.1f}")
        self.h_ent = QLineEdit(f"{min(self.room.height, 2.5):.1f}")
        self.cat_ent = QLineEdit("Partition")

        form.addRow("Sub-Room Name:", self.name_ent)
        form.addRow("Type / Function:", self.cat_ent)
        form.addRow("X Position (m):", self.x_ent)
        form.addRow("Y Position (m):", self.y_ent)
        form.addRow("Width (m):", self.w_ent)
        form.addRow("Height (m):", self.h_ent)

        layout.addLayout(form)

        btn_layout = QHBoxLayout()
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setObjectName("secondary")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)

        save_btn = QPushButton("Add Partition")
        save_btn.clicked.connect(self._save)
        btn_layout.addWidget(save_btn)

        layout.addLayout(btn_layout)

    def _save(self):
        try:
            name = self.name_ent.text().strip() or "Partition"
            x = float(self.x_ent.text())
            y = float(self.y_ent.text())
            w = float(self.w_ent.text())
            h = float(self.h_ent.text())
            cat = self.cat_ent.text().strip() or "Partition"

            self.created_subroom = SubRoom(name, x, y, w, h, color="#e0f7fa", category=cat)
            self.accept()
        except ValueError:
            QMessageBox.critical(self, "Input Error", "Please enter valid numeric values.")


class PyQtAddWindowDialog(QDialog):
    """Dialog to place a window."""
    def __init__(self, parent=None, default_x=0.0, default_y=0.0):
        super().__init__(parent)
        self.setWindowTitle("Place Window")
        self.setFixedSize(320, 280)
        self.setStyleSheet(DIALOG_STYLE)
        self.default_x = default_x
        self.default_y = default_y
        self.created_window = None
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.x_ent = QLineEdit(f"{self.default_x:.1f}")
        self.y_ent = QLineEdit(f"{self.default_y:.1f}")
        self.w_ent = QLineEdit("2.0")
        self.orient_cb = QComboBox()
        self.orient_cb.addItem("Horizontal Wall ('h')", "h")
        self.orient_cb.addItem("Vertical Wall ('v')", "v")

        form.addRow("X Position (m):", self.x_ent)
        form.addRow("Y Position (m):", self.y_ent)
        form.addRow("Window Width (m):", self.w_ent)
        form.addRow("Wall Orientation:", self.orient_cb)

        layout.addLayout(form)

        btn_layout = QHBoxLayout()
        cancel_btn = QPushButton("Cancel")
        cancel_btn.setObjectName("secondary")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)

        save_btn = QPushButton("Place Window")
        save_btn.clicked.connect(self._save)
        btn_layout.addWidget(save_btn)

        layout.addLayout(btn_layout)

    def _save(self):
        try:
            x = float(self.x_ent.text())
            y = float(self.y_ent.text())
            w = float(self.w_ent.text())
            orient = self.orient_cb.currentData()
            self.created_window = WindowSegment(x, y, w, orientation=orient)
            self.accept()
        except ValueError:
            QMessageBox.critical(self, "Input Error", "Please enter valid numeric values.")
