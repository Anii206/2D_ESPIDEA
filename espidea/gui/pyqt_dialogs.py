"""
PyQt6 Architectural Dialog Windows
Supports adding rooms, editing rooms, customizing building border/footprint,
adding sub-room partitions, doors, windows, and furniture.
"""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QLineEdit, QPushButton,
    QMessageBox, QComboBox, QLabel
)
from ..models.room import Room, SubRoom
from ..models.elements import Door, WindowSegment, Furniture

CATEGORIES = [
    ("Lecture Hall",   "#f5f3ff"),
    ("Laboratory",     "#f0f9ff"),
    ("Faculty",        "#fffbeb"),
    ("Administration", "#f1f5f9"),
    ("Library",        "#ecfdf5"),
    ("Classroom",      "#eff6ff"),
    ("Concourse",      "#f8fafc"),
    ("Foyer",          "#fffbeb"),
    ("Amenities",      "#fce7f3"),
    ("Outdoor",        "#f0fdf4"),
    ("Room",           "#f8fafc"),
]

DIALOG_STYLE = """
    QDialog {
        background-color: #1e293b;
        color: #f8fafc;
    }
    QLabel {
        color: #e2e8f0;
        font-weight: bold;
        font-size: 12px;
    }
    QLineEdit, QComboBox {
        background-color: #0f172a;
        color: #f8fafc;
        border: 1px solid #334155;
        border-radius: 4px;
        padding: 6px;
        font-size: 13px;
    }
    QPushButton {
        background-color: #0284c7;
        color: white;
        font-weight: bold;
        border-radius: 6px;
        padding: 8px 14px;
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
"""

class PyQtAddRoomDialog(QDialog):
    """Dialog to create a new room with custom dimensions, position, category & color."""
    def __init__(self, parent=None, default_x=0.0, default_y=0.0, default_w=6.0, default_h=5.0):
        super().__init__(parent)
        self.setWindowTitle("Add Room / Department")
        self.setFixedSize(360, 400)
        self.setStyleSheet(DIALOG_STYLE)

        self.default_x = default_x
        self.default_y = default_y
        self.default_w = default_w
        self.default_h = default_h
        self.created_room = None
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.name_ent = QLineEdit("Room 1")
        self.x_ent = QLineEdit(f"{self.default_x:.1f}")
        self.y_ent = QLineEdit(f"{self.default_y:.1f}")
        self.w_ent = QLineEdit(f"{self.default_w:.1f}")
        self.h_ent = QLineEdit(f"{self.default_h:.1f}")

        self.cat_cb = QComboBox()
        for cat_name, _ in CATEGORIES:
            self.cat_cb.addItem(cat_name)

        form.addRow("Room Name:", self.name_ent)
        form.addRow("Category / Function:", self.cat_cb)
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

        save_btn = QPushButton("Create Room")
        save_btn.clicked.connect(self._save)
        btn_layout.addWidget(save_btn)

        layout.addLayout(btn_layout)

    def _save(self):
        try:
            name = self.name_ent.text().strip() or "New Room"
            rx = float(self.x_ent.text())
            ry = float(self.y_ent.text())
            rw = float(self.w_ent.text())
            rh = float(self.h_ent.text())
            cat = self.cat_cb.currentText()

            color = "#f8fafc"
            for c_name, c_val in CATEGORIES:
                if c_name == cat:
                    color = c_val
                    break

            if rw <= 0 or rh <= 0:
                QMessageBox.warning(self, "Invalid Size", "Room width and height must be greater than 0.")
                return

            self.created_room = Room(name, rx, ry, rw, rh, color=color, category=cat)
            self.accept()
        except ValueError:
            QMessageBox.critical(self, "Input Error", "Please enter valid numeric values for dimensions and positions.")


class PyQtEditRoomDialog(QDialog):
    """Dialog to edit an existing room's name, dimensions, position, and category."""
    def __init__(self, room, parent=None):
        super().__init__(parent)
        self.room = room
        self.setWindowTitle(f"Edit Room: {room.name}")
        self.setFixedSize(360, 400)
        self.setStyleSheet(DIALOG_STYLE)
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.name_ent = QLineEdit(self.room.name)
        self.x_ent = QLineEdit(f"{self.room.x:.1f}")
        self.y_ent = QLineEdit(f"{self.room.y:.1f}")
        self.w_ent = QLineEdit(f"{self.room.width:.1f}")
        self.h_ent = QLineEdit(f"{self.room.height:.1f}")

        self.cat_cb = QComboBox()
        for cat_name, _ in CATEGORIES:
            self.cat_cb.addItem(cat_name)
        idx = self.cat_cb.findText(self.room.category)
        if idx >= 0:
            self.cat_cb.setCurrentIndex(idx)

        form.addRow("Room Name:", self.name_ent)
        form.addRow("Category / Function:", self.cat_cb)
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
            self.room.name = self.name_ent.text().strip() or self.room.name
            self.room.x = float(self.x_ent.text())
            self.room.y = float(self.y_ent.text())
            self.room.width = float(self.w_ent.text())
            self.room.height = float(self.h_ent.text())
            self.room.category = self.cat_cb.currentText()

            for c_name, c_val in CATEGORIES:
                if c_name == self.room.category:
                    self.room.color = c_val
                    break

            self.accept()
        except ValueError:
            QMessageBox.critical(self, "Input Error", "Please enter valid numeric values.")


class PyQtBuildingBorderDialog(QDialog):
    """Dialog to customize the outer building shell dimensions and border footprint."""
    def __init__(self, current_w, current_h, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Building Footprint & Outer Border Settings")
        self.setFixedSize(420, 360)
        self.setStyleSheet(DIALOG_STYLE)

        self.new_w = current_w
        self.new_h = current_h
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)

        info = QLabel("Configure the total outer building / campus footprint dimensions.\nSupports large-scale masterplans and campuses from 10m to 10,000m.")
        info.setStyleSheet("color: #94a3b8; font-size: 11px; margin-bottom: 8px;")
        layout.addWidget(info)

        form = QFormLayout()

        self.w_ent = QLineEdit(f"{self.new_w:.1f}")
        self.h_ent = QLineEdit(f"{self.new_h:.1f}")

        self.preset_cb = QComboBox()
        self.preset_cb.addItem("Custom Size")
        self.preset_cb.addItem("Campus Master Plan (160.0m x 100.0m = 16,000 m²)")
        self.preset_cb.addItem("Mega Campus Block (300.0m x 200.0m = 60,000 m² / 6.0 ha)")
        self.preset_cb.addItem("Regional Township Master Plan (500.0m x 350.0m = 175,000 m²)")
        self.preset_cb.addItem("Mega District Plan (1,000.0m x 800.0m = 800,000 m² / 80 ha)")
        self.preset_cb.addItem("Large Academic Complex (80.0m x 50.0m = 4,000 m²)")
        self.preset_cb.addItem("Medium Academic Complex (50.0m x 35.0m = 1,750 m²)")
        self.preset_cb.addItem("Standard Building (40.0m x 30.0m = 1,200 m²)")
        self.preset_cb.addItem("Small Building (30.0m x 20.0m = 600 m²)")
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
            (160.0, 100.0),
            (300.0, 200.0),
            (500.0, 350.0),
            (1000.0, 800.0),
            (80.0, 50.0),
            (50.0, 35.0),
            (40.0, 30.0),
            (30.0, 20.0),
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


class PyQtAddDoorDialog(QDialog):
    """Dialog to place a door."""
    def __init__(self, parent=None, default_x=0.0, default_y=0.0):
        super().__init__(parent)
        self.setWindowTitle("Place Door")
        self.setFixedSize(320, 280)
        self.setStyleSheet(DIALOG_STYLE)
        self.default_x = default_x
        self.default_y = default_y
        self.created_door = None
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.x_ent = QLineEdit(f"{self.default_x:.1f}")
        self.y_ent = QLineEdit(f"{self.default_y:.1f}")
        self.w_ent = QLineEdit("1.2")
        self.orient_cb = QComboBox()
        self.orient_cb.addItem("Horizontal Wall ('h')", "h")
        self.orient_cb.addItem("Vertical Wall ('v')", "v")

        form.addRow("X Position (m):", self.x_ent)
        form.addRow("Y Position (m):", self.y_ent)
        form.addRow("Door Width (m):", self.w_ent)
        form.addRow("Wall Orientation:", self.orient_cb)

        layout.addLayout(form)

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
            x = float(self.x_ent.text())
            y = float(self.y_ent.text())
            w = float(self.w_ent.text())
            orient = self.orient_cb.currentData()
            self.created_door = Door(x, y, w, orientation=orient)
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
