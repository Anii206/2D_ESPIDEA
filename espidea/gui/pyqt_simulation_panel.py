"""
PyQt6 Live Simulation & Navigation Sidebar Panel
Controls signal model parameters (n, sigma, wall_loss), telemetry readouts,
error metrics, destination routing, and beacon coverage toggles.
"""

from PyQt6.QtCore import Qt, pyqtSignal
from PyQt6.QtWidgets import (
    QFrame, QVBoxLayout, QHBoxLayout, QLabel, QDoubleSpinBox,
    QPushButton, QCheckBox, QComboBox, QScrollArea, QWidget
)


class PyQtSimulationPanel(QFrame):
    paramsChanged = pyqtSignal(float, float, float)  # n, sigma, wall_loss
    showRangeToggled = pyqtSignal(bool)
    routeRequested = pyqtSignal(object)              # target room object or ID
    routeCleared = pyqtSignal()
    statsResetRequested = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedWidth(330)
        self.setStyleSheet("""
            QFrame#sim_root {
                background-color: #1e293b;
                color: #f8fafc;
                border-right: 1px solid #334155;
            }
            QLabel {
                color: #f8fafc;
                font-family: 'Segoe UI', sans-serif;
            }
            QLabel#telemetry_lbl {
                color: #94a3b8;
                font-size: 11px;
                font-weight: 600;
            }
            QLabel#telemetry_val {
                color: #38bdf8;
                font-size: 11px;
                font-weight: bold;
            }
            QLabel#alert_val {
                color: #f43f5e;
                font-size: 11px;
                font-weight: bold;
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
            QComboBox {
                background-color: #0f172a;
                color: #f8fafc;
                border: 1px solid #334155;
                border-radius: 5px;
                padding: 5px 8px;
                font-size: 11px;
                font-weight: bold;
            }
            QCheckBox {
                color: #cbd5e1;
                font-size: 11px;
                padding: 1px 0px;
                font-weight: 600;
            }
            QCheckBox::indicator {
                width: 14px;
                height: 14px;
            }
            QPushButton {
                background-color: #0284c7;
                color: white;
                font-weight: bold;
                border-radius: 5px;
                padding: 6px 10px;
                font-size: 11px;
                font-family: 'Segoe UI', sans-serif;
            }
            QPushButton:hover {
                background-color: #0369a1;
            }
            QPushButton#action_emerald {
                background-color: #059669;
            }
            QPushButton#action_emerald:hover {
                background-color: #047857;
            }
            QPushButton#secondary {
                background-color: #334155;
            }
            QPushButton#secondary:hover {
                background-color: #475569;
            }
            QPushButton#danger {
                background-color: #dc2626;
            }
            QPushButton#danger:hover {
                background-color: #b91c1c;
            }
        """)
        self.setObjectName("sim_root")
        self.rooms = []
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
        layout.setSpacing(7)

        # Header
        title = QLabel("📡 INDOOR POSITIONING SIMULATOR")
        title.setStyleSheet("font-size: 13px; font-weight: bold; color: #38bdf8;")
        layout.addWidget(title)

        subtitle = QLabel("BLE Beacon RSSI Signal Model & Live Navigation")
        subtitle.setStyleSheet("font-size: 10px; color: #94a3b8;")
        layout.addWidget(subtitle)

        # Signal Model Parameters Card
        param_card = QFrame()
        param_card.setStyleSheet("background-color: #0f172a; border-radius: 6px; padding: 6px;")
        param_layout = QVBoxLayout(param_card)
        param_layout.setContentsMargins(7, 5, 7, 5)
        param_layout.setSpacing(4)

        param_title = QLabel("Signal Model Parameters")
        param_title.setStyleSheet("font-size: 11px; font-weight: bold; color: #f8fafc;")
        param_layout.addWidget(param_title)

        # 1. Path Loss n
        n_row = QHBoxLayout()
        n_lbl = QLabel("Path-Loss Exponent (n):")
        n_lbl.setStyleSheet("font-size: 10px; color: #94a3b8; font-weight: bold;")
        self.n_spin = QDoubleSpinBox()
        self.n_spin.setRange(1.5, 4.0)
        self.n_spin.setSingleStep(0.1)
        self.n_spin.setValue(2.5)
        self.n_spin.valueChanged.connect(self._on_param_changed)
        n_row.addWidget(n_lbl, stretch=1)
        n_row.addWidget(self.n_spin)
        param_layout.addLayout(n_row)

        # 2. Noise sigma
        sigma_row = QHBoxLayout()
        sigma_lbl = QLabel("Gaussian Noise (σ):")
        sigma_lbl.setStyleSheet("font-size: 10px; color: #94a3b8; font-weight: bold;")
        self.sigma_spin = QDoubleSpinBox()
        self.sigma_spin.setRange(0.0, 10.0)
        self.sigma_spin.setSingleStep(0.5)
        self.sigma_spin.setSuffix(" dB")
        self.sigma_spin.setValue(3.0)
        self.sigma_spin.valueChanged.connect(self._on_param_changed)
        sigma_row.addWidget(sigma_lbl, stretch=1)
        sigma_row.addWidget(self.sigma_spin)
        param_layout.addLayout(sigma_row)

        # 3. Loss per wall
        wall_row = QHBoxLayout()
        wall_lbl = QLabel("Attenuation per Wall:")
        wall_lbl.setStyleSheet("font-size: 10px; color: #94a3b8; font-weight: bold;")
        self.wall_spin = QDoubleSpinBox()
        self.wall_spin.setRange(0.0, 10.0)
        self.wall_spin.setSingleStep(0.5)
        self.wall_spin.setSuffix(" dB")
        self.wall_spin.setValue(4.0)
        self.wall_spin.valueChanged.connect(self._on_param_changed)
        wall_row.addWidget(wall_lbl, stretch=1)
        wall_row.addWidget(self.wall_spin)
        param_layout.addLayout(wall_row)

        # Range Checkbox
        self.cb_range = QCheckBox("Show Beacon Coverage Range (r)")
        self.cb_range.setChecked(False)
        self.cb_range.toggled.connect(self.showRangeToggled.emit)
        param_layout.addWidget(self.cb_range)

        layout.addWidget(param_card)

        # Live Positioning Telemetry Card
        telem_card = QFrame()
        telem_card.setStyleSheet("background-color: #0f172a; border-radius: 6px; padding: 6px;")
        telem_layout = QVBoxLayout(telem_card)
        telem_layout.setContentsMargins(7, 5, 7, 5)
        telem_layout.setSpacing(4)

        telem_title = QLabel("Real-Time Telemetry & Error")
        telem_title.setStyleSheet("font-size: 11px; font-weight: bold; color: #f8fafc;")
        telem_layout.addWidget(telem_title)

        # True Pos
        t_row = QHBoxLayout()
        t_lbl = QLabel("True Position:")
        t_lbl.setObjectName("telemetry_lbl")
        self.true_val = QLabel("(60.0m, 45.0m)")
        self.true_val.setObjectName("telemetry_val")
        t_row.addWidget(t_lbl, stretch=1)
        t_row.addWidget(self.true_val)
        telem_layout.addLayout(t_row)

        # Estimated Pos
        e_row = QHBoxLayout()
        e_lbl = QLabel("Estimated Position:")
        e_lbl.setObjectName("telemetry_lbl")
        self.est_val = QLabel("(60.0m, 45.0m)")
        self.est_val.setObjectName("telemetry_val")
        e_row.addWidget(e_lbl, stretch=1)
        e_row.addWidget(self.est_val)
        telem_layout.addLayout(e_row)

        # Error Readout
        err_row = QHBoxLayout()
        err_lbl = QLabel("Positioning Error:")
        err_lbl.setObjectName("telemetry_lbl")
        self.err_val = QLabel("0.0 m")
        self.err_val.setObjectName("telemetry_val")
        err_row.addWidget(err_lbl, stretch=1)
        err_row.addWidget(self.err_val)
        telem_layout.addLayout(err_row)

        # Avg Error
        avg_row = QHBoxLayout()
        avg_lbl = QLabel("Avg Error (Last 300):")
        avg_lbl.setObjectName("telemetry_lbl")
        self.avg_val = QLabel("0.0 m")
        self.avg_val.setObjectName("telemetry_val")
        avg_row.addWidget(avg_lbl, stretch=1)
        avg_row.addWidget(self.avg_val)
        telem_layout.addLayout(avg_row)

        # Beacons Heard
        b_row = QHBoxLayout()
        b_lbl = QLabel("Beacons Heard:")
        b_lbl.setObjectName("telemetry_lbl")
        self.beacons_val = QLabel("0 of 0")
        self.beacons_val.setObjectName("telemetry_val")
        b_row.addWidget(b_lbl, stretch=1)
        b_row.addWidget(self.beacons_val)
        telem_layout.addLayout(b_row)

        # Nearest Room / Zone
        near_row = QHBoxLayout()
        near_lbl = QLabel("You are near:")
        near_lbl.setObjectName("telemetry_lbl")
        self.near_val = QLabel("Central Corridor")
        self.near_val.setObjectName("telemetry_val")
        near_row.addWidget(near_lbl, stretch=1)
        near_row.addWidget(self.near_val)
        telem_layout.addLayout(near_row)

        reset_btn = QPushButton("🔄 Reset Statistics")
        reset_btn.setObjectName("secondary")
        reset_btn.clicked.connect(self.statsResetRequested.emit)
        telem_layout.addWidget(reset_btn)

        layout.addWidget(telem_card)

        # Autonomous Indoor Navigation Card
        nav_card = QFrame()
        nav_card.setStyleSheet("background-color: #0f172a; border-radius: 6px; padding: 6px;")
        nav_layout = QVBoxLayout(nav_card)
        nav_layout.setContentsMargins(7, 5, 7, 5)
        nav_layout.setSpacing(5)

        nav_title = QLabel("A* Offline Path Navigation")
        nav_title.setStyleSheet("font-size: 11px; font-weight: bold; color: #10b981;")
        nav_layout.addWidget(nav_title)

        dest_lbl = QLabel("Destination Room:")
        dest_lbl.setStyleSheet("font-size: 10px; color: #94a3b8; font-weight: bold;")
        nav_layout.addWidget(dest_lbl)

        self.dest_combo = QComboBox()
        nav_layout.addWidget(self.dest_combo)

        btn_row = QHBoxLayout()
        self.route_btn = QPushButton("🚀 Show Route")
        self.route_btn.setObjectName("action_emerald")
        self.route_btn.clicked.connect(self._on_route_clicked)
        btn_row.addWidget(self.route_btn)

        clear_btn = QPushButton("✕ Clear Route")
        clear_btn.setObjectName("secondary")
        clear_btn.clicked.connect(self._on_clear_route_clicked)
        btn_row.addWidget(clear_btn)
        nav_layout.addLayout(btn_row)

        self.route_len_lbl = QLabel("Route Distance: --")
        self.route_len_lbl.setStyleSheet("font-size: 11px; font-weight: bold; color: #38bdf8;")
        nav_layout.addWidget(self.route_len_lbl)

        layout.addWidget(nav_card)

        # Controls Hint Card
        hint_card = QFrame()
        hint_card.setStyleSheet("background-color: #0f172a; border-radius: 6px; padding: 6px;")
        hint_layout = QVBoxLayout(hint_card)
        hint_layout.setContentsMargins(6, 4, 6, 4)
        hint_layout.setSpacing(2)

        h_title = QLabel("🎮 Virtual Phone Controls:")
        h_title.setStyleSheet("font-size: 10px; font-weight: bold; color: #f59e0b;")
        hint_layout.addWidget(h_title)

        h1 = QLabel("• Drag the blue phone dot with mouse anywhere on map.")
        h1.setStyleSheet("font-size: 9px; color: #94a3b8;")
        h2 = QLabel("• Arrow keys (↑, ↓, ←, →): Walk 1 m per press.")
        h2.setStyleSheet("font-size: 9px; color: #94a3b8;")
        h3 = QLabel("• Shift + Arrow keys: Sprint 4 m per press.")
        h3.setStyleSheet("font-size: 9px; color: #94a3b8;")
        hint_layout.addWidget(h1)
        hint_layout.addWidget(h2)
        hint_layout.addWidget(h3)

        layout.addWidget(hint_card)
        layout.addStretch()

        scroll.setWidget(container)
        root_layout.addWidget(scroll)

    def populate_destinations(self, rooms):
        self.rooms = rooms
        self.dest_combo.clear()
        for r in rooms:
            rid = getattr(r, "id", "")
            label = f"[{rid}] {r.name}" if rid else r.name
            self.dest_combo.addItem(label, r)

    def _on_param_changed(self):
        n = self.n_spin.value()
        sigma = self.sigma_spin.value()
        wall_loss = self.wall_spin.value()
        self.paramsChanged.emit(n, sigma, wall_loss)

    def _on_route_clicked(self):
        dest_room = self.dest_combo.currentData()
        if dest_room:
            self.routeRequested.emit(dest_room)

    def _on_clear_route_clicked(self):
        self.route_len_lbl.setText("Route Distance: --")
        self.routeCleared.emit()

    def update_telemetry(self, true_pos, est_pos, err_m, avg_err_m, heard_cnt, total_cnt, nearest_name, route_dist=None):
        self.true_val.setText(f"({true_pos[0]:.1f}m, {true_pos[1]:.1f}m)")

        if est_pos:
            self.est_val.setText(f"({est_pos[0]:.1f}m, {est_pos[1]:.1f}m)")
            self.err_val.setText(f"{err_m:.2f} m")
            self.avg_val.setText(f"{avg_err_m:.2f} m")
        else:
            self.est_val.setText("❌ No Signal")
            self.err_val.setText("--")
            self.avg_val.setText(f"{avg_err_m:.2f} m")

        self.beacons_val.setText(f"{heard_cnt} of {total_cnt}")
        self.near_val.setText(nearest_name or "Open Area")

        if route_dist is not None:
            if route_dist > 0:
                self.route_len_lbl.setText(f"Route Distance: {route_dist:.1f} m")
            else:
                self.route_len_lbl.setText("Route: No walkable path")
