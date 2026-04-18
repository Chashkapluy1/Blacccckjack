import sys
import random
from PyQt6.QtWidgets import QApplication, QMainWindow, QLabel, QVBoxLayout, QWidget, QHBoxLayout
from PyQt6.QtCore import Qt, pyqtSignal, QObject
from PyQt6.QtGui import QFont, QColor
import keyboard
import config

class OverlaySignals(QObject):
    update_data = pyqtSignal(dict)
    reset_hotkey = pyqtSignal()

class AegisOverlay(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("AEGIS DOMINATOR V4.2")
        
        self.setWindowFlags(
            Qt.WindowType.WindowStaysOnTopHint | 
            Qt.WindowType.FramelessWindowHint | 
            Qt.WindowType.WindowTransparentForInput | 
            Qt.WindowType.Tool
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        
        screen = QApplication.primaryScreen().geometry()
        self.screen_w = screen.width()
        self.screen_h = screen.height()
        self.setGeometry(0, 0, self.screen_w, self.screen_h)

        self.signals = OverlaySignals()
        self.signals.update_data.connect(self._refresh_hud)
        
        self._init_ui()
        self._setup_hotkeys()

    def _init_ui(self):
        self.master_widget = QWidget()
        self.setCentralWidget(self.master_widget)
        self.layout = QVBoxLayout(self.master_widget)
        self.layout.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)

        # 1. Count Panel
        self.count_lbl = QLabel("ИС: 0.00 | ТС: 0")
        self.count_lbl.setFont(QFont("Segoe UI", 24, QFont.Weight.Bold))
        self.count_lbl.setStyleSheet("color: #ffffff; background-color: rgba(0,0,0,0.5); border-radius: 5px; padding: 5px;")
        self.layout.addWidget(self.count_lbl)

        # 2. ЖУРНАЛ КАРТ (Live Audit Trail) - НОВОЕ
        self.log_lbl = QLabel("ЖУРНАЛ: [ ОЖИДАНИЕ ]")
        self.log_lbl.setFont(QFont("Consolas", 14, QFont.Weight.Bold))
        self.log_lbl.setStyleSheet("color: #00ffcc; background-color: rgba(0,0,0,0.4); padding: 5px; border-left: 4px solid #00ffcc;")
        self.layout.addWidget(self.log_lbl)

        # 3. Seat & Stats Panel
        self.stats_layout = QHBoxLayout()
        self.seat_lbl = QLabel(f"МЕСТО: {config.DEFAULT_TARGET_SEAT}")
        self.seat_lbl.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        self.seat_lbl.setStyleSheet("color: #ffaa00; background-color: rgba(0,0,0,0.3); padding: 3px; border-radius: 3px;")
        
        self.stats_lbl = QLabel("СТАВКА: -- | ПЕРЕБОР: 0%")
        self.stats_lbl.setFont(QFont("Segoe UI", 16))
        self.stats_lbl.setStyleSheet("color: #ffffff; padding-left: 10px;")
        
        self.stats_layout.addWidget(self.seat_lbl)
        self.stats_layout.addWidget(self.stats_lbl)
        self.stats_layout.addStretch()
        self.layout.addLayout(self.stats_layout)

        # 4. Advice
        self.advice_lbl = QLabel("ЖДИТЕ...")
        self.advice_lbl.setFont(QFont("Arial Black", 85))
        self.advice_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.advice_lbl.setStyleSheet("color: #00ff00; margin-top: 15%;")
        self.layout.addWidget(self.advice_lbl)

    def _setup_hotkeys(self):
        keyboard.add_hotkey('ctrl+r', lambda: self.signals.reset_hotkey.emit())

    def _refresh_hud(self, data: dict):
        tc = data.get("true_count", 0.0)
        rc = data.get("running_count", 0)
        advice = data.get("advice", "---")
        bet = data.get("bet", "---")
        bust = data.get("bust", 0)
        seat = data.get("target_seat", "?")
        history = data.get("history", [])
        
        # Проверка наличия своих карт (если p_total нет в данных, можно было бы передавать, 
        # но мы можем косвенно понять по тексту совета "ЖДУ КАРТ...")
        is_waiting = "ЖДУ" in advice.upper()

        # Jitter
        if config.HUD_JITTER_ENABLED:
            jx = random.randint(-config.HUD_JITTER_PIXELS, config.HUD_JITTER_PIXELS)
            jy = random.randint(-config.HUD_JITTER_PIXELS, config.HUD_JITTER_PIXELS)
            self.master_widget.setContentsMargins(jx, jy, 0, 0)

        # Update Count
        tc_color = "#00ff88" if tc >= 2 else "#ff4444" if tc <= -1 else "#ffffff"
        self.count_lbl.setText(f"ИС: {tc:.2f} | ТС: {rc}")
        self.count_lbl.setStyleSheet(f"color: {tc_color}; background-color: rgba(0,0,0,0.5);")

        # Update History Log
        hist_str = " ".join(history[-12:])
        self.log_lbl.setText(f"КАРТЫ: {hist_str}")

        self.seat_lbl.setText(f"МЕСТО: {seat}")
        self.stats_lbl.setText(f"СТАВКА: {bet} | ПЕРЕБОР: {int(bust * 100)}%")
        
        # entry Point Alert (Снайпер)
        if is_waiting:
            if tc >= 2.0:
                self.advice_lbl.setText("🔥 ПОРА ЗАХОДИТЬ! 🔥")
                self.advice_lbl.setStyleSheet("color: #ff0000; font-size: 60pt; margin-top: 15%;")
            else:
                self.advice_lbl.setText("ЖДУ МОМЕНТА...")
                self.advice_lbl.setStyleSheet("color: #555555; margin-top: 15%;")
        else:
            self.advice_lbl.setText(advice.upper())
            # Advice Highlighting
            if "ХВАТИТ" in advice.upper(): self.advice_lbl.setStyleSheet("color: #ffcc00; margin-top: 15%;")
            elif "ЕЩЁ" in advice.upper(): self.advice_lbl.setStyleSheet("color: #00ff00; margin-top: 15%;")
            elif "СТРАХОВКА" in advice.upper(): self.advice_lbl.setStyleSheet("color: #ff00ff; margin-top: 15%;")
            else: self.advice_lbl.setStyleSheet("color: #00ffcc; margin-top: 15%;")
