"""
PyQt6 Custom Room Dialog Window
"""

from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QFormLayout, QLineEdit, QPushButton, QMessageBox
)
from ..models.room import Room

class PyQtAddRoomDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Add Custom Room")
        self.setFixedSize(340, 360)
        self.setStyleSheet("""
            QDialog {
                background-color: #1e293b;
                color: #f8fafc;
            }
            QLabel {
                color: #e2e8f0;
                font-weight: bold;
                font-size: 12px;
            }
            QLineEdit {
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
                padding: 8px;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: #0369a1;
            }
        """)

        self.created_room = None
        self._build_ui()

    def _build_ui(self):
        layout = QVBoxLayout(self)
        form = QFormLayout()

        self.name_ent = QLineEdit("New Room")
        self.x_ent = QLineEdit("0.0")
        self.y_ent = QLineEdit("0.0")
        self.w_ent = QLineEdit("4.0")
        self.h_ent = QLineEdit("3.0")
        self.cat_ent = QLineEdit("Room")

        form.addRow("Room Name:", self.name_ent)
        form.addRow("X Position (m):", self.x_ent)
        form.addRow("Y Position (m):", self.y_ent)
        form.addRow("Width (m):", self.w_ent)
        form.addRow("Height (m):", self.h_ent)
        form.addRow("Category:", self.cat_ent)

        layout.addLayout(form)

        save_btn = QPushButton("Create Room")
        save_btn.clicked.connect(self._save)
        layout.addWidget(save_btn)

    def _save(self):
        try:
            name = self.name_ent.text().strip() or "New Room"
            rx = float(self.x_ent.text())
            ry = float(self.y_ent.text())
            rw = float(self.w_ent.text())
            rh = float(self.h_ent.text())
            cat = self.cat_ent.text().strip() or "Room"

            self.created_room = Room(name, rx, ry, rw, rh, color="#dbeafe", category=cat)
            self.accept()
        except ValueError:
            QMessageBox.critical(self, "Input Error", "Please enter valid numeric values for dimensions and positions.")
