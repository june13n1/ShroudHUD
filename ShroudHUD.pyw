# -*- coding: utf-8 -*-
"""
Path of Exile 2 (1.0 - Conquerors of Wraeclast)
Shadow / Infiltrator Trapper — Ultimate Canlı Speedrun HUD & Companion Suite (v3.0)

%100 GGG Kurallarına Uygun (Sadece Client.txt, Ctrl+C Pano Metni ve Resmi .filter):
- Canlı Client.txt Bölge, Alan Seviyesi (XP Ceza Uyarıcısı), Seviye Kırılımı & Ölüm Takibi
- Boss Arena Otomatik Taktik Kartı (Direnç/Charm + Tek Atan Mekanik + Rotasyon)
- Ctrl+C Pano Eşya Analizörü (Tuzak Uyumsuzluk Uyarısı + Crimson Iron Fractured Aday Tespiti)
- Tek Tıkla Resmi PoE 2 .filter (Loot Filter) Kurucusu (Leveling / Atlas / Strict)
- Conquerors of Wraeclast 3 Commander & 8 Saat Faction Sayaçları + Birlik Eşleştirme
- Act 1–6 Split Süreleri, Ölüm Günlüğü, Çoklu Karakter/Build Profili, System Tray & Sesli Uyarı
- Global Kısayollar: F6 Eşya Analiz | F7 HUD↔Rehber | F8 Click-Through | F9 Dinamik Regex | F10 İleri
"""

import ctypes
import ctypes.wintypes
import json
import os
import re
import shutil
import sys
import threading
import time
from datetime import datetime
from pathlib import Path

from PyQt5.QtCore import QAbstractNativeEventFilter, QObject, Qt, QTimer, pyqtSignal
from PyQt5.QtGui import QIcon, QPixmap
from PyQt5.QtWidgets import (
    QAction,
    QApplication,
    QCheckBox,
    QComboBox,
    QDialog,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMenu,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QSlider,
    QSpinBox,
    QStackedWidget,
    QSystemTrayIcon,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from class_builds import get_build, list_all_builds, resolve_build_id
from i18n import (
    detect_default_language,
    localize_boss,
    localize_milestone,
    localize_step,
    localize_xp_delta,
    t,
)
from item_analyzer import analyze_poe_item, looks_like_poe_item
from loot_filter import get_poe2_filter_dir, install_class_filter
from speedrun_data import (
    CONQUERORS_MATCHUPS,
    LEVEL_MILESTONES,
    SPEEDRUN_STEPS,
    UNCUT_GEM_GUIDE,
    VENDOR_REGEX_FULL,
    VENDOR_REGEX_TRAPS,
    detect_client_txt_paths,
    evaluate_xp_delta,
    get_dynamic_vendor_regex,
    get_next_level_milestone,
    match_boss_for_zone,
    match_zone_to_step,
)

try:
    import winsound
except Exception:
    winsound = None

def _get_resource_dir() -> Path:
    """PyInstaller (--onefile) veya kaynak koddan çalışırken assets dizinini bulur."""
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent


def _get_data_dir() -> Path:
    """Kullanıcı profillerini ve ayarlarını yazılabilir %APPDATA%\\ShroudHUD klasöründe saklar."""
    appdata = os.environ.get("APPDATA")
    base = Path(appdata) / "ShroudHUD" if appdata else (Path.home() / ".shroudhud")
    base.mkdir(parents=True, exist_ok=True)
    # Eski sürüm yerel dosyalarını tek seferlik güvenle taşı
    local_dir = Path(__file__).resolve().parent
    for fname in ("profiles.json", "settings.json", "checklist_progress.json"):
        src = local_dir / fname
        dst = base / fname
        if src.exists() and not dst.exists():
            try:
                shutil.copy2(src, dst)
            except Exception:
                pass
    return base


RESOURCE_DIR = _get_resource_dir()
ASSETS_DIR = RESOURCE_DIR / "assets"
DATA_DIR = _get_data_dir()
PROFILES_FILE = DATA_DIR / "profiles.json"
SETTINGS_FILE = DATA_DIR / "settings.json"
LEGACY_PROGRESS_FILE = DATA_DIR / "checklist_progress.json"

# Windows API sabitleri
WM_HOTKEY = 0x0312
MOD_NOREPEAT = 0x4000
VK_F6 = 0x75
VK_F7 = 0x76
VK_F8 = 0x77
VK_F9 = 0x78
VK_F10 = 0x79
GWL_EXSTYLE = -20
WS_EX_LAYERED = 0x00080000
WS_EX_TRANSPARENT = 0x00000020

# Client.txt regex kalıpları
RE_ENTERED = re.compile(r"\[INFO Client \d+\]\s*:\s*You have entered\s+(.+?)\.?\s*$", re.IGNORECASE)
RE_LEVEL = re.compile(r"\[INFO Client \d+\]\s*:\s*(.+?)\s+is now level\s+(\d+)\s*$", re.IGNORECASE)
RE_GEN_AREA = re.compile(r'Generating level (\d+) area "([^"]+)"', re.IGNORECASE)
RE_SLAIN = re.compile(r"\[INFO Client \d+\]\s*:\s*(.+?)\s+has been slain\.?\s*$", re.IGNORECASE)


def play_chime_async(kind: str = "milestone"):
    """Arka planda hafif, rahatsız etmeyen bildirim sesi çalar (UI'yi bloklamaz)."""
    if winsound is None:
        return

    def _run():
        try:
            if kind == "milestone":
                winsound.Beep(660, 90)
                winsound.Beep(880, 130)
            elif kind == "warn":
                winsound.Beep(420, 140)
            else:
                winsound.Beep(740, 80)
        except Exception:
            pass

    threading.Thread(target=_run, daemon=True).start()


def format_hms(seconds: int) -> str:
    seconds = max(0, int(seconds))
    h = seconds // 3600
    m = (seconds % 3600) // 60
    s = seconds % 60
    return f"{h:02d}:{m:02d}:{s:02d}"


STYLESHEET = """
QMainWindow, QDialog {
    background-color: #0c0e13;
    color: #e5e7eb;
    font-family: "Segoe UI", "Trebuchet MS", sans-serif;
}
QWidget {
    color: #e5e7eb;
    font-family: "Segoe UI", "Trebuchet MS", sans-serif;
}
#HeaderBar {
    background-color: #11141c;
    border-bottom: 1px solid #2c261a;
}
#AppTitle {
    color: #e8c766;
    font-size: 15.5px;
    font-weight: 700;
    letter-spacing: 0.4px;
}
#AppSubtitle {
    color: #9ca3af;
    font-size: 11px;
}
#Sidebar {
    background-color: #10131a;
    border-right: 1px solid #232836;
}
QPushButton.NavButton {
    background-color: transparent;
    color: #b8c0cc;
    border: 1px solid transparent;
    border-radius: 7px;
    padding: 9px 12px;
    text-align: left;
    font-size: 12.5px;
    font-weight: 600;
}
QPushButton.NavButton:hover {
    background-color: #181d29;
    color: #f3e2a9;
    border: 1px solid #2e291e;
}
QPushButton.NavButton[active="true"] {
    background-color: #1d1a14;
    color: #f0cf70;
    border: 1px solid #8a6d2b;
}
QPushButton.ToolBtn {
    background-color: #181c26;
    color: #d1d5db;
    border: 1px solid #30374a;
    border-radius: 6px;
    padding: 6px 10px;
    font-size: 12px;
    font-weight: 600;
}
QPushButton.ToolBtn:hover {
    background-color: #222838;
    border-color: #8a6d2b;
    color: #f0cf70;
}
QPushButton.ToolBtn:checked {
    background-color: #2e2412;
    border-color: #d4af37;
    color: #f5d87a;
}
QPushButton.PrimaryGoldBtn {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #7c5c19, stop:1 #b68928);
    color: #0b0d12;
    border: 1px solid #f0cf70;
    border-radius: 8px;
    padding: 9px 15px;
    font-size: 13px;
    font-weight: 800;
}
QPushButton.PrimaryGoldBtn:hover {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #9a7320, stop:1 #d4a63a);
}
QPushButton.CopyBtn {
    background-color: #262013;
    color: #f0cf70;
    border: 1px solid #8a6d2b;
    border-radius: 6px;
    padding: 6px 12px;
    font-size: 12px;
    font-weight: 700;
}
QPushButton.CopyBtn:hover {
    background-color: #3a2f18;
    border-color: #d4af37;
}
QPushButton.GreenBtn {
    background-color: #133122;
    color: #6ee7b7;
    border: 1px solid #22c55e;
    border-radius: 6px;
    padding: 7px 14px;
    font-size: 12px;
    font-weight: 700;
}
QPushButton.GreenBtn:hover {
    background-color: #1b4630;
}
QPushButton.DangerBtn {
    background-color: #281619;
    color: #fca5a5;
    border: 1px solid #7f1d1d;
    border-radius: 6px;
    padding: 5px 11px;
    font-size: 12px;
    font-weight: 600;
}
QPushButton.DangerBtn:hover {
    background-color: #3f1d23;
    border-color: #ef4444;
}
QPushButton.RouteRowBtn {
    background-color: #141822;
    color: #d8dde6;
    border: 1px solid #242a38;
    border-radius: 7px;
    padding: 7px 11px;
    text-align: left;
    font-size: 12px;
}
QPushButton.RouteRowBtn:hover {
    background-color: #1b2130;
    border-color: #6b5422;
}
QPushButton.RouteRowBtn[current="true"] {
    background-color: #211c12;
    border: 1px solid #d4af37;
    color: #f6dc82;
    font-weight: 700;
}
QFrame.Card {
    background-color: #141822;
    border: 1px solid #242a38;
    border-radius: 10px;
}
QFrame.GoldCard {
    background-color: #171511;
    border: 1px solid #6b5422;
    border-radius: 10px;
}
QFrame.WarnCard {
    background-color: #1e1416;
    border: 1px solid #7f292f;
    border-radius: 10px;
}
QFrame.TipCard {
    background-color: #111b24;
    border: 1px solid #25567a;
    border-radius: 10px;
}
QFrame.StepCard {
    background-color: #161a24;
    border: 1px solid #383020;
    border-left: 4px solid #d4af37;
    border-radius: 8px;
}
QLabel.SectionTitle {
    color: #f0cf70;
    font-size: 18px;
    font-weight: 700;
    padding-bottom: 2px;
}
QLabel.CardTitle {
    color: #e8c766;
    font-size: 13.5px;
    font-weight: 700;
}
QLabel.BodyText {
    color: #d4d8e1;
    font-size: 12.8px;
}
QLabel.MutedText {
    color: #9ca3af;
    font-size: 11.8px;
}
QLineEdit, QTextEdit, QComboBox, QSpinBox {
    background-color: #0e1118;
    color: #f3f4f6;
    border: 1px solid #30374a;
    border-radius: 6px;
    padding: 6px 9px;
    font-size: 12.5px;
}
QLineEdit:focus, QTextEdit:focus, QComboBox:focus {
    border-color: #d4af37;
}
QComboBox::drop-down {
    border: none;
    width: 22px;
}
QComboBox QAbstractItemView {
    background-color: #141822;
    color: #f3f4f6;
    selection-background-color: #2e2412;
    selection-color: #f5d87a;
    border: 1px solid #6b5422;
}
QLineEdit.RegexBox {
    background-color: #0b0e14;
    color: #7dd3fc;
    border: 1px solid #2d4259;
    font-family: "Consolas", "Cascadia Code", monospace;
    font-size: 12px;
}
QCheckBox {
    spacing: 9px;
    color: #e2e8f0;
    font-size: 12.8px;
    padding: 4px 3px;
}
QCheckBox::indicator {
    width: 17px;
    height: 17px;
    border-radius: 4px;
    border: 1px solid #6b5422;
    background-color: #0e1118;
}
QCheckBox::indicator:hover {
    border-color: #e8c766;
}
QCheckBox::indicator:checked {
    background-color: #c89d32;
    border-color: #f5d87a;
}
QProgressBar {
    background-color: #0e1118;
    border: 1px solid #2e3445;
    border-radius: 6px;
    text-align: center;
    color: #f8fafc;
    font-weight: 700;
    font-size: 11px;
    min-height: 19px;
}
QProgressBar::chunk {
    background-color: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #8f6b1e, stop:1 #e8c766);
    border-radius: 5px;
}
QScrollArea {
    border: none;
    background-color: #0c0e13;
}
QScrollArea > QWidget > QWidget {
    background-color: #0c0e13;
}
QScrollBar:vertical {
    background: #0e1118;
    width: 10px;
}
QScrollBar::handle:vertical {
    background: #2b3142;
    min-height: 30px;
    border-radius: 5px;
}
QScrollBar::handle:vertical:hover {
    background: #6b5422;
}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0px;
}
QSlider::groove:horizontal {
    height: 5px;
    background: #252b3b;
    border-radius: 3px;
}
QSlider::handle:horizontal {
    background: #e8c766;
    border: 1px solid #7c5e18;
    width: 13px;
    margin: -4px 0;
    border-radius: 6px;
}
"""


# =============================================================================
# GLOBAL HOTKEYS (F6 - F10)
# =============================================================================
class GlobalHotkeyFilter(QAbstractNativeEventFilter):
    def __init__(self, callbacks: dict):
        super().__init__()
        self.callbacks = callbacks
        self.registered_ids = []

    def register_all(self):
        user32 = ctypes.windll.user32
        mapping = [
            (1, MOD_NOREPEAT, VK_F7),
            (2, MOD_NOREPEAT, VK_F8),
            (3, MOD_NOREPEAT, VK_F9),
            (4, MOD_NOREPEAT, VK_F10),
            (5, MOD_NOREPEAT, VK_F6),
        ]
        for hk_id, mod, vk in mapping:
            if user32.RegisterHotKey(None, hk_id, mod, vk):
                self.registered_ids.append(hk_id)

    def unregister_all(self):
        user32 = ctypes.windll.user32
        for hk_id in self.registered_ids:
            user32.UnregisterHotKey(None, hk_id)
        self.registered_ids.clear()

    def nativeEventFilter(self, eventType, message):
        if eventType in (b"windows_generic_MSG", b"windows_dispatcher_MSG"):
            try:
                msg = ctypes.wintypes.MSG.from_address(int(message))
                if msg.message == WM_HOTKEY:
                    cb = self.callbacks.get(msg.wParam)
                    if cb:
                        cb()
                        return True, 0
            except Exception:
                pass
        return False, 0


# =============================================================================
# CLIENT.TXT WATCHER v3.0 (Zone + Area Level + Level Up + Death Tracker)
# =============================================================================
class ClientTxtWatcher(QObject):
    zone_entered = pyqtSignal(str, int)
    level_up = pyqtSignal(str, int)
    player_died = pyqtSignal(str)
    status_changed = pyqtSignal(bool, str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.file_path = None
        self.offset = 0
        self.last_area_level = 0
        self.timer = QTimer(self)
        self.timer.setInterval(250)
        self.timer.timeout.connect(self._poll)

    def set_path(self, path_str: str):
        p = Path(path_str) if path_str else None
        if not p or not p.exists():
            self.file_path = None
            self.timer.stop()
            self.status_changed.emit(False, "Client.txt bulunamadı — oyun klasöründen seç.")
            return
        self.file_path = p
        self._scan_initial_tail()
        self.timer.start()
        self.status_changed.emit(True, f"Canlı izleniyor: {p}")

    def _scan_initial_tail(self):
        try:
            size = self.file_path.stat().st_size
            start = max(0, size - 131072)
            with open(self.file_path, "rb") as f:
                f.seek(start)
                raw = f.read()
                self.offset = f.tell()
            text = raw.decode("utf-8", errors="ignore")
            last_zone = None
            last_lvl = None
            last_char = ""
            for line in text.splitlines():
                m_gen = RE_GEN_AREA.search(line)
                if m_gen:
                    self.last_area_level = int(m_gen.group(1))
                m_zone = RE_ENTERED.search(line)
                if m_zone:
                    last_zone = m_zone.group(1).strip()
                m_lvl = RE_LEVEL.search(line)
                if m_lvl:
                    last_char = m_lvl.group(1).strip()
                    last_lvl = int(m_lvl.group(2))
            if last_lvl:
                self.level_up.emit(last_char, last_lvl)
            if last_zone:
                self.zone_entered.emit(last_zone, self.last_area_level)
        except Exception:
            self.offset = 0

    def _poll(self):
        if not self.file_path or not self.file_path.exists():
            return
        try:
            size = self.file_path.stat().st_size
            if size < self.offset:
                self.offset = 0
            if size == self.offset:
                return
            with open(self.file_path, "rb") as f:
                f.seek(self.offset)
                raw = f.read()
                self.offset = f.tell()
            text = raw.decode("utf-8", errors="ignore")
            for line in text.splitlines():
                m_gen = RE_GEN_AREA.search(line)
                if m_gen:
                    self.last_area_level = int(m_gen.group(1))
                m_zone = RE_ENTERED.search(line)
                if m_zone:
                    self.zone_entered.emit(m_zone.group(1).strip(), self.last_area_level)
                m_lvl = RE_LEVEL.search(line)
                if m_lvl:
                    self.level_up.emit(m_lvl.group(1).strip(), int(m_lvl.group(2)))
                m_die = RE_SLAIN.search(line)
                if m_die:
                    self.player_died.emit(m_die.group(1).strip())
        except Exception:
            pass


# =============================================================================
# LIVE IN-GAME SPEEDRUN HUD v3.0 (Boss Mode + XP Delta + Item Toast + Check!)
# =============================================================================
class LiveHudOverlay(QWidget):
    request_full_window = pyqtSignal()
    request_prev_step = pyqtSignal()
    request_next_step = pyqtSignal()
    request_copy_regex = pyqtSignal()
    request_toggle_clickthrough = pyqtSignal()
    request_toggle_timer = pyqtSignal()
    request_check_current = pyqtSignal()
    position_changed = pyqtSignal(int, int)

    def __init__(self):
        super().__init__(None)
        self.setWindowFlags(Qt.WindowStaysOnTopHint | Qt.FramelessWindowHint | Qt.Tool)
        self.setAttribute(Qt.WA_TranslucentBackground, True)
        self.setFixedWidth(515)

        self.click_through = False
        self._boss_active = False
        self._drag_pos = None

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        self.shell = QFrame()
        self.shell.setObjectName("HudShell")
        sl = QVBoxLayout(self.shell)
        sl.setContentsMargins(12, 10, 12, 10)
        sl.setSpacing(5)

        # Row 1: Badges + Timer + Lock
        top = QHBoxLayout()
        top.setSpacing(5)

        self.badge_lbl = QLabel("⚡ ACT 1 • LV 1")
        self.badge_lbl.setStyleSheet(
            "background-color:#261f12; color:#f4d474; border:1px solid #8a6d2b; "
            "border-radius:4px; padding:2px 6px; font-size:10.5px; font-weight:800;"
        )
        top.addWidget(self.badge_lbl)

        self.prio_lbl = QLabel("🔥 ZORUNLU")
        self.prio_lbl.setStyleSheet(
            "background-color:#3a2710; color:#fcd34d; border-radius:4px; "
            "padding:2px 6px; font-size:10px; font-weight:700;"
        )
        top.addWidget(self.prio_lbl)

        self.xp_lbl = QLabel("🟢 İDEAL")
        self.xp_lbl.setStyleSheet(
            "background-color:#122922; color:#6ee7b7; border-radius:4px; "
            "padding:2px 6px; font-size:10px; font-weight:700;"
        )
        top.addWidget(self.xp_lbl)

        top.addStretch(1)

        self.timer_lbl = QLabel("⏱ 00:00:00")
        self.timer_lbl.setStyleSheet(
            "color:#a7f3d0; font-family:'Consolas',monospace; font-size:11px; font-weight:700;"
        )
        top.addWidget(self.timer_lbl)

        self.lock_lbl = QLabel("🔓")
        self.lock_lbl.setStyleSheet("color:#9ca3af; font-size:11px;")
        top.addWidget(self.lock_lbl)
        sl.addLayout(top)

        # Row 2: Zone + Quick Check Button
        z_row = QHBoxLayout()
        z_row.setSpacing(6)
        self.zone_lbl = QLabel("📍 The Riverbank (Sahil)")
        self.zone_lbl.setStyleSheet("color:#f8fafc; font-size:14px; font-weight:800;")
        self.zone_lbl.setWordWrap(True)
        z_row.addWidget(self.zone_lbl, 1)

        self.quick_check_btn = QPushButton("✓ Ödülü Aldım")
        self.quick_check_btn.setStyleSheet(
            "QPushButton { background-color:#163826; color:#6ee7b7; border:1px solid #22c55e; "
            "border-radius:4px; padding:2px 7px; font-size:10.5px; font-weight:700; }"
            "QPushButton:hover { background-color:#1f5237; }"
        )
        self.quick_check_btn.setCursor(Qt.PointingHandCursor)
        self.quick_check_btn.setVisible(False)
        self.quick_check_btn.clicked.connect(self.request_check_current.emit)
        z_row.addWidget(self.quick_check_btn)
        sl.addLayout(z_row)

        # Row 3: Direction / Layout Compass
        self.dir_lbl = QLabel("")
        self.dir_lbl.setStyleSheet("color:#c4b5fd; font-size:11px; font-weight:600;")
        self.dir_lbl.setWordWrap(True)
        sl.addWidget(self.dir_lbl)

        # Row 4: Main Action Directive
        self.action_lbl = QLabel("")
        self.action_lbl.setStyleSheet(
            "background-color:rgba(24,29,42,225); color:#eef2f7; border-left:3px solid #e8c766; "
            "border-radius:4px; padding:5px 8px; font-size:12px;"
        )
        self.action_lbl.setWordWrap(True)
        sl.addWidget(self.action_lbl)

        # Row 5: AUTOMATIC BOSS ARENA CARD (hidden unless in a Boss zone!)
        self.boss_frame = QFrame()
        self.boss_frame.setStyleSheet(
            "QFrame { background-color:rgba(46, 15, 20, 235); border:1px solid #ef4444; border-radius:6px; }"
            "QLabel { border:none; background:transparent; }"
        )
        bf_lay = QVBoxLayout(self.boss_frame)
        bf_lay.setContentsMargins(8, 6, 8, 6)
        bf_lay.setSpacing(2)
        self.boss_title_lbl = QLabel("")
        self.boss_title_lbl.setStyleSheet("color:#fca5a5; font-size:11.5px; font-weight:800;")
        self.boss_body_lbl = QLabel("")
        self.boss_body_lbl.setStyleSheet("color:#fee2e2; font-size:11px;")
        self.boss_body_lbl.setWordWrap(True)
        bf_lay.addWidget(self.boss_title_lbl)
        bf_lay.addWidget(self.boss_body_lbl)
        self.boss_frame.setVisible(False)
        sl.addWidget(self.boss_frame)

        # Row 6: Skip & Next Exit
        self.skip_lbl = QLabel("")
        self.skip_lbl.setStyleSheet("color:#93c5fd; font-size:11px;")
        self.skip_lbl.setWordWrap(True)
        sl.addWidget(self.skip_lbl)

        self.next_lbl = QLabel("")
        self.next_lbl.setStyleSheet("color:#e8c766; font-size:11px; font-weight:700;")
        self.next_lbl.setWordWrap(True)
        sl.addWidget(self.next_lbl)

        # Row 7: Milestone Strip
        self.milestone_lbl = QLabel("")
        self.milestone_lbl.setStyleSheet(
            "background-color:rgba(36,28,14,225); color:#fde68a; border:1px solid #6b5422; "
            "border-radius:4px; padding:4px 7px; font-size:10.8px; font-weight:600;"
        )
        self.milestone_lbl.setWordWrap(True)
        sl.addWidget(self.milestone_lbl)

        # Row 8: Dynamic Toast (Ctrl+C Item Analysis / Milestone / Regex / Commander / Death Warn)
        self.toast_lbl = QLabel("")
        self.toast_lbl.setVisible(False)
        self.toast_lbl.setWordWrap(True)
        sl.addWidget(self.toast_lbl)
        self._toast_timer = QTimer(self)
        self._toast_timer.setSingleShot(True)
        self._toast_timer.timeout.connect(self._hide_toast)

        # Row 9: Quick Controls
        ctrl = QHBoxLayout()
        ctrl.setSpacing(4)
        btn_style = (
            "QPushButton { background-color:#191e2b; color:#cbd5e1; border:1px solid #323a4d; "
            "border-radius:4px; padding:3px 6px; font-size:10px; font-weight:700; }"
            "QPushButton:hover { border-color:#d4af37; color:#f5d87a; }"
        )
        self.ctrl_btns = {}
        for key, text, sig in [
            ("prev", "◀", self.request_prev_step),
            ("next", "▶ F10", self.request_next_step),
            ("regex", "📋 F9 Regex", self.request_copy_regex),
            ("timer", "⏱", self.request_toggle_timer),
            ("lock", "🔒 F8 Kilit", self.request_toggle_clickthrough),
            ("guide", "📖 F7 Rehber", self.request_full_window),
        ]:
            b = QPushButton(text)
            b.setStyleSheet(btn_style)
            b.setCursor(Qt.PointingHandCursor)
            b.clicked.connect(sig.emit)
            self.ctrl_btns[key] = b
            ctrl.addWidget(b)
        sl.addLayout(ctrl)

        self.status_footer = QLabel("")
        self.status_footer.setStyleSheet("color:#6b7280; font-size:9.8px;")
        sl.addWidget(self.status_footer)

        outer.addWidget(self.shell)
        self._apply_shell_style()

    def _hide_toast(self):
        self.toast_lbl.setVisible(False)
        self.adjustSize()

    def _apply_shell_style(self):
        if self.click_through:
            border = "#3b82f6"
            bg = "rgba(11, 13, 19, 195)"
        elif self._boss_active:
            border = "#ef4444"
            bg = "rgba(16, 12, 16, 236)"
        else:
            border = "#8a6d2b"
            bg = "rgba(12, 15, 22, 234)"
        self.shell.setStyleSheet(
            f"#HudShell {{ background-color: {bg}; border: 1.5px solid {border}; border-radius: 10px; }}"
        )

    def set_click_through(self, enabled: bool):
        self.click_through = enabled
        self._apply_shell_style()
        self.lock_lbl.setText("🔒 F8" if enabled else "🔓")
        self.lock_lbl.setStyleSheet(
            "color:#60a5fa; font-size:10.5px; font-weight:700;" if enabled else "color:#9ca3af; font-size:11px;"
        )
        try:
            hwnd = int(self.winId())
            user32 = ctypes.windll.user32
            ex_style = user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
            if enabled:
                ex_style |= WS_EX_LAYERED | WS_EX_TRANSPARENT
            else:
                ex_style &= ~WS_EX_TRANSPARENT
            user32.SetWindowLongW(hwnd, GWL_EXSTYLE, ex_style)
        except Exception:
            pass

    def update_view(
        self,
        step: dict,
        level: int,
        area_level: int,
        raw_zone: str,
        boss_card,
        show_quick_check: bool,
        live_status: str,
        build_mode: str = "shadow_infiltrator",
        lang: str = "tr",
    ):
        build = get_build(build_mode)
        loc_step = localize_step(step, lang)
        loc_boss = localize_boss(boss_card, lang)

        self.badge_lbl.setText(f"⚡ {build['class_name'].upper()} • {loc_step['act'].upper()} • LV {level}")
        prio_map = {
            "MUST": (t(lang, "prio_MUST"), "#3a2710", "#fcd34d"),
            "BOSS": (t(lang, "prio_BOSS"), "#3b151a", "#fca5a5"),
            "TOWN": (t(lang, "prio_TOWN"), "#12293b", "#7dd3fc"),
            "RUN": (t(lang, "prio_RUN"), "#123023", "#6ee7b7"),
        }
        p_txt, p_bg, p_fg = prio_map.get(loc_step["priority"], prio_map["RUN"])
        self.prio_lbl.setText(p_txt)
        self.prio_lbl.setStyleSheet(
            f"background-color:{p_bg}; color:{p_fg}; border-radius:4px; "
            "padding:2px 6px; font-size:10px; font-weight:700;"
        )

        # XP Delta Pill
        xp_code, xp_short, _ = evaluate_xp_delta(level, area_level)
        en_xp = localize_xp_delta(xp_code, level, area_level, lang)
        if en_xp:
            xp_short = en_xp[0]
        xp_colors = {
            "UNDER": ("#3f1518", "#fca5a5"),
            "OVER": ("#102f22", "#6ee7b7"),
            "IDEAL": ("#152536", "#93c5fd"),
            "NONE": ("#1b202c", "#9ca3af"),
        }
        xbg, xfg = xp_colors.get(xp_code, ("#1b202c", "#9ca3af"))
        self.xp_lbl.setText(xp_short)
        self.xp_lbl.setStyleSheet(
            f"background-color:{xbg}; color:{xfg}; border-radius:4px; "
            "padding:2px 6px; font-size:10px; font-weight:700;"
        )

        zone_line = f"📍 {loc_step['zone']}"
        if raw_zone and raw_zone.lower() not in loc_step["zone"].lower():
            zone_line += f" ({raw_zone})"
        self.zone_lbl.setText(zone_line)
        self.quick_check_btn.setText(t(lang, "hud_claimed"))
        self.quick_check_btn.setVisible(show_quick_check)

        direction = loc_step.get("direction", "")
        self.dir_lbl.setVisible(bool(direction))
        self.dir_lbl.setText(t(lang, "hud_dir") + direction)

        self.action_lbl.setText(loc_step["action"])
        self.skip_lbl.setText(t(lang, "hud_skip") + loc_step["skip"])
        self.next_lbl.setText(t(lang, "hud_next") + loc_step["next"])

        # Boss Arena Card
        self._boss_active = loc_boss is not None
        if loc_boss:
            rot = loc_boss["rotation"] if build["archetype"] == "trap" else build["boss_rot"]
            self.boss_title_lbl.setText(t(lang, "hud_boss_title") + loc_boss["boss"])
            self.boss_body_lbl.setText(
                f"{loc_boss['resist_charm']}\n"
                f"{t(lang, 'hud_boss_dodge')}{loc_boss['lethal']}\n"
                f"{t(lang, 'hud_boss_combo', cls=build['class_name'])}{rot}"
            )
            self.boss_frame.setVisible(True)
        else:
            self.boss_frame.setVisible(False)
        self._apply_shell_style()

        next_lv, ms_msg = get_next_level_milestone(level, build_mode)
        ms_msg = localize_milestone(next_lv, ms_msg, build_mode, lang)
        prefix = t(lang, "hud_ms_now") if level == next_lv else t(lang, "hud_ms_next", lv=next_lv)
        self.milestone_lbl.setText(prefix + ms_msg)

        self.ctrl_btns["regex"].setText(t(lang, "hud_btn_regex"))
        self.ctrl_btns["lock"].setText(t(lang, "hud_btn_lock"))
        self.ctrl_btns["guide"].setText(t(lang, "hud_btn_guide"))
        self.status_footer.setText(live_status)
        self.adjustSize()

    def show_toast(self, text: str, duration_ms: int = 4000, style: str = "green"):
        styles = {
            "green": "background-color:#143624; color:#6ee7b7; border:1px solid #22c55e;",
            "gold": "background-color:#3a2b0d; color:#fde68a; border:1px solid #f59e0b;",
            "red": "background-color:#3b151a; color:#fecaca; border:1px solid #ef4444;",
            "blue": "background-color:#132a3e; color:#bae6fd; border:1px solid #38bdf8;",
        }
        base = styles.get(style, styles["green"])
        self.toast_lbl.setStyleSheet(
            f"{base} border-radius:5px; padding:5px 8px; font-size:11.2px; font-weight:700;"
        )
        self.toast_lbl.setText(text)
        self.toast_lbl.setVisible(True)
        self.adjustSize()
        self._toast_timer.start(duration_ms)

    def mousePressEvent(self, event):
        if not self.click_through and event.button() == Qt.LeftButton:
            self._drag_pos = event.globalPos() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if not self.click_through and self._drag_pos is not None and event.buttons() & Qt.LeftButton:
            self.move(event.globalPos() - self._drag_pos)
            event.accept()

    def mouseReleaseEvent(self, event):
        if self._drag_pos is not None:
            self._drag_pos = None
            p = self.pos()
            self.position_changed.emit(p.x(), p.y())


# =============================================================================
# SHARED WIDGET HELPERS
# =============================================================================
class ImageLightbox(QDialog):
    def __init__(self, image_path: Path, title: str, parent=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.resize(1120, 680)
        layout = QVBoxLayout(self)
        lbl = QLabel()
        lbl.setAlignment(Qt.AlignCenter)
        pix = QPixmap(str(image_path))
        if not pix.isNull():
            lbl.setPixmap(pix.scaled(1080, 620, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        layout.addWidget(lbl)
        hint = QLabel("Kapatmak için ESC tuşuna basabilirsin.")
        hint.setAlignment(Qt.AlignCenter)
        hint.setProperty("class", "MutedText")
        layout.addWidget(hint)


class ClickableBanner(QLabel):
    def __init__(self, image_path: Path, caption: str, max_height: int = 310, parent=None):
        super().__init__(parent)
        self.image_path = image_path
        self.caption = caption
        self.max_height = max_height
        self.orig_pixmap = QPixmap(str(image_path))
        self.setAlignment(Qt.AlignCenter)
        self.setCursor(Qt.PointingHandCursor)
        self.setToolTip(f"{caption} — Büyütmek için tıkla")
        self.setStyleSheet(
            "background-color: #0a0c10; border: 1px solid #3c3320; border-radius: 8px; padding: 3px;"
        )
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setMinimumHeight(160)
        self._update_pixmap(820)

    def _update_pixmap(self, target_width: int):
        if self.orig_pixmap.isNull():
            self.setText(f"[Görsel bulunamadı: {self.image_path.name}]")
            return
        w = max(320, target_width - 12)
        scaled = self.orig_pixmap.scaled(w, self.max_height, Qt.KeepAspectRatio, Qt.SmoothTransformation)
        self.setPixmap(scaled)
        self.setFixedHeight(scaled.height() + 10)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._update_pixmap(event.size().width())

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton and not self.orig_pixmap.isNull():
            ImageLightbox(self.image_path, self.caption, self).exec_()


def make_card(card_class: str = "Card") -> tuple:
    frame = QFrame()
    frame.setProperty("class", card_class)
    layout = QVBoxLayout(frame)
    layout.setContentsMargins(15, 13, 15, 13)
    layout.setSpacing(8)
    return frame, layout


def make_label(text: str, css_class: str = "BodyText", rich: bool = True) -> QLabel:
    lbl = QLabel(text)
    lbl.setProperty("class", css_class)
    lbl.setWordWrap(True)
    if rich:
        lbl.setTextFormat(Qt.RichText)
        lbl.setTextInteractionFlags(Qt.TextSelectableByMouse)
    return lbl


def make_table_html(headers: list, rows: list) -> str:
    th_style = (
        "background-color:#1e1b13; color:#f0cf70; padding:6px 9px; "
        "text-align:left; border-bottom:1px solid #6b5422; font-weight:700;"
    )
    td_style = "padding:6px 9px; border-bottom:1px solid #232836; color:#d8dde6; vertical-align:top;"
    head_html = "".join(f"<th style='{th_style}'>{h}</th>" for h in headers)
    body_rows = []
    for idx, row in enumerate(rows):
        bg = "#131720" if idx % 2 == 0 else "#161b26"
        cells = "".join(f"<td style='{td_style} background-color:{bg};'>{c}</td>" for c in row)
        body_rows.append(f"<tr>{cells}</tr>")
    return (
        "<table width='100%' cellspacing='0' cellpadding='0' "
        "style='border-collapse:collapse; font-size:12.2px; border:1px solid #262c3a;'>"
        f"<thead><tr>{head_html}</tr></thead>"
        f"<tbody>{''.join(body_rows)}</tbody></table>"
    )


def wrap_scroll(content_widget: QWidget) -> QScrollArea:
    scroll = QScrollArea()
    scroll.setWidgetResizable(True)
    scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
    scroll.setWidget(content_widget)
    return scroll


def default_profile(name: str, build_mode: str = "shadow_infiltrator") -> dict:
    return {
        "name": name,
        "build_mode": resolve_build_id(build_mode),
        "level": 1,
        "step_idx": 0,
        "run_seconds": 0,
        "checklist": {},
        "act_splits": {},
        "deaths": [],
        "commanders": [
            {"name": "Commander 1", "end_ts": 0, "notified": True},
            {"name": "Commander 2", "end_ts": 0, "notified": True},
            {"name": "Commander 3", "end_ts": 0, "notified": True},
        ],
        "faction_cd_end": 0,
        "faction_notified": True,
    }


# =============================================================================
# MAIN APPLICATION WINDOW (v3.0)
# =============================================================================
class PoE2ShadowGuideWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ShroudHUD v4.0 — Path of Exile 2 (1.0) All-Class Speedrun Companion")
        self.resize(1300, 860)
        self.setMinimumSize(980, 650)

        self.app_icon = QIcon(str(ASSETS_DIR / "shadow_icon.ico")) if (ASSETS_DIR / "shadow_icon.ico").exists() else QIcon()
        if not self.app_icon.isNull():
            self.setWindowIcon(self.app_icon)

        self.settings = self._load_json(SETTINGS_FILE, {})
        self.profiles_store = self._load_profiles()
        self.active_profile_id = self.profiles_store["active"]
        self._really_quit = False

        # Runtime state
        self.area_level = 0
        self.raw_zone_name = ""
        self.zone_deaths = {}
        self.live_connected = False
        self.live_status_text = "🟡 Client.txt bekleniyor"
        self.sound_enabled = bool(self.settings.get("sound_enabled", True))
        self.auto_clipboard = bool(self.settings.get("auto_clipboard", True))
        self.lang = self.settings.get("lang") or detect_default_language()
        if self.lang not in ("en", "tr"):
            self.lang = "en"
        self._last_analyzed_clip = ""

        # Timers
        self.timer_running = False
        self.stopwatch = QTimer(self)
        self.stopwatch.setInterval(1000)
        self.stopwatch.timeout.connect(self._tick_second)

        self.bg_clock = QTimer(self)
        self.bg_clock.setInterval(1000)
        self.bg_clock.timeout.connect(self._tick_commanders)
        self.bg_clock.start()

        self.checkbox_map = {}
        self.route_buttons = []
        self.nav_buttons = []
        self.trouble_cards = []
        self.commander_labels = []

        # HUD Overlay
        self.hud = LiveHudOverlay()
        self.hud.request_full_window.connect(self.toggle_hud_mode)
        self.hud.request_prev_step.connect(lambda: self.step_delta(-1))
        self.hud.request_next_step.connect(lambda: self.step_delta(1))
        self.hud.request_copy_regex.connect(self.copy_vendor_regex_global)
        self.hud.request_toggle_clickthrough.connect(self.toggle_click_through)
        self.hud.request_toggle_timer.connect(self.toggle_stopwatch)
        self.hud.request_check_current.connect(self.mark_current_zone_checklist_done)
        self.hud.position_changed.connect(self._save_hud_pos)
        self._place_hud()

        # Client.txt watcher
        self.watcher = ClientTxtWatcher(self)
        self.watcher.zone_entered.connect(self._on_zone_entered)
        self.watcher.level_up.connect(self._on_level_up)
        self.watcher.player_died.connect(self._on_player_died)
        self.watcher.status_changed.connect(self._on_watcher_status)

        # Clipboard Auto-Listen (Ctrl+C Item Analyzer)
        QApplication.clipboard().dataChanged.connect(self._on_clipboard_changed)

        self._build_ui()
        self._setup_tray()
        self._switch_page(0)
        self._apply_language()
        self._load_active_profile_into_ui()
        self._init_client_txt()

    @property
    def prof(self) -> dict:
        return self.profiles_store["profiles"][self.active_profile_id]

    def _load_json(self, path: Path, default):
        if path.exists():
            try:
                return json.loads(path.read_text(encoding="utf-8"))
            except Exception:
                return default
        return default

    def _save_json(self, path: Path, data):
        try:
            path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
        except Exception:
            pass

    def _load_profiles(self) -> dict:
        data = self._load_json(PROFILES_FILE, None)
        if data and "profiles" in data and data.get("active") in data["profiles"]:
            return data

        # Migrate legacy v1/v2 checklist if present
        legacy_chk = self._load_json(LEGACY_PROGRESS_FILE, {})
        p1 = default_profile("Shadow — Infiltrator Trapper (Ana)", "infiltrator")
        p1["checklist"] = legacy_chk
        p1["level"] = int(self.settings.get("level", 1))
        p1["step_idx"] = int(self.settings.get("step_idx", 0))
        p1["run_seconds"] = int(self.settings.get("run_seconds", 0))

        p2 = default_profile("Shadow — Assassin Dagger (B Planı)", "assassin")
        store = {"active": "infiltrator_main", "profiles": {"infiltrator_main": p1, "assassin_alt": p2}}
        self._save_json(PROFILES_FILE, store)
        return store

    def _save_all(self):
        self.settings["sound_enabled"] = self.sound_enabled
        self.settings["auto_clipboard"] = self.auto_clipboard
        self.settings["lang"] = self.lang
        self._save_json(SETTINGS_FILE, self.settings)
        self._save_json(PROFILES_FILE, self.profiles_store)

    def _place_hud(self):
        if "hud_x" in self.settings and "hud_y" in self.settings:
            self.hud.move(int(self.settings["hud_x"]), int(self.settings["hud_y"]))
        else:
            screen = QApplication.primaryScreen()
            if screen:
                geo = screen.availableGeometry()
                self.hud.move(geo.right() - self.hud.width() - 18, geo.top() + 18)

    def _save_hud_pos(self, x: int, y: int):
        self.settings["hud_x"] = x
        self.settings["hud_y"] = y
        self._save_all()

    def _setup_tray(self):
        self.tray = QSystemTrayIcon(self)
        if not self.app_icon.isNull():
            self.tray.setIcon(self.app_icon)
        self.tray.setToolTip("ShroudHUD v4.0 — PoE 2 All-Class Companion (F6 Eşya • F7 HUD • F8 Kilit • F9 Regex)")
        menu = QMenu()
        a_hud = QAction("🚀 Canlı HUD ↔ Tam Rehber (F7)", self)
        a_hud.triggered.connect(self.toggle_hud_mode)
        a_lock = QAction("🔒 Click-Through Aç/Kapa (F8)", self)
        a_lock.triggered.connect(self.toggle_click_through)
        a_rx = QAction("📋 Dinamik Vendor Regex Kopyala (F9)", self)
        a_rx.triggered.connect(self.copy_vendor_regex_global)
        a_show = QAction("📖 Tam Rehber Penceresini Göster", self)
        a_show.triggered.connect(self._show_main_window)
        a_quit = QAction("❌ Çıkış", self)
        a_quit.triggered.connect(self._quit_app)
        for act in (a_hud, a_lock, a_rx, a_show):
            menu.addAction(act)
        menu.addSeparator()
        menu.addAction(a_quit)
        self.tray.setContextMenu(menu)
        self.tray.activated.connect(self._on_tray_activated)
        self.tray.show()

    def _on_tray_activated(self, reason):
        if reason in (QSystemTrayIcon.Trigger, QSystemTrayIcon.DoubleClick):
            self.toggle_hud_mode()

    def _show_main_window(self):
        self.hud.hide()
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def _quit_app(self):
        self._really_quit = True
        self._save_all()
        self.hud.close()
        self.tray.hide()
        QApplication.quit()

    def _init_client_txt(self):
        saved = self.settings.get("client_txt_path", "")
        if saved and Path(saved).exists():
            chosen = saved
        else:
            detected = detect_client_txt_paths()
            chosen = str(detected[0]) if detected else ""
        if chosen:
            self.settings["client_txt_path"] = chosen
            self._save_all()
            self.client_path_edit.setText(chosen)
            self.watcher.set_path(chosen)
        else:
            self._on_watcher_status(False, "PoE 2 Client.txt bulunamadı — 'Seç' butonuyla göster.")

    # =========================================================================
    # PROFILE MANAGEMENT
    # =========================================================================
    def _populate_profile_combo(self):
        self.profile_combo.blockSignals(True)
        self.profile_combo.clear()
        for pid, pdata in self.profiles_store["profiles"].items():
            self.profile_combo.addItem(pdata["name"], pid)
        idx = self.profile_combo.findData(self.active_profile_id)
        if idx >= 0:
            self.profile_combo.setCurrentIndex(idx)
        self.profile_combo.blockSignals(False)

    def _on_profile_changed(self, combo_idx: int):
        pid = self.profile_combo.itemData(combo_idx)
        if pid and pid in self.profiles_store["profiles"]:
            self.active_profile_id = pid
            self.profiles_store["active"] = pid
            self._save_all()
            self._load_active_profile_into_ui()

    def _populate_class_combo(self):
        if not hasattr(self, "class_combo"):
            return
        self.class_combo.blockSignals(True)
        if self.class_combo.count() == 0:
            for b in list_all_builds():
                self.class_combo.addItem(b["short_label"], b["id"])
        bid = resolve_build_id(self.prof.get("build_mode", "shadow_infiltrator"))
        idx = self.class_combo.findData(bid)
        if idx >= 0:
            self.class_combo.setCurrentIndex(idx)
        self.class_combo.blockSignals(False)

    def _on_class_changed(self, combo_idx: int):
        bid = self.class_combo.itemData(combo_idx)
        if bid:
            self.prof["build_mode"] = bid
            self._save_all()
            self._refresh_class_panels()
            self._refresh_speedrun_ui()

    def _add_new_profile(self):
        name, ok = QInputDialog.getText(self, "Yeni Karakter Profili", "Karakter / Profil adı:")
        if not ok or not name.strip():
            return
        builds = list_all_builds()
        labels = [b["short_label"] for b in builds]
        chosen_lbl, ok2 = QInputDialog.getItem(
            self,
            "Sınıf & Build Seç (10 Sınıf)",
            "Bu karakter hangi PoE 2 (1.0) sınıfını oynayacak?",
            labels,
            0,
            False,
        )
        if not ok2:
            return
        bmode = next((b["id"] for b in builds if b["short_label"] == chosen_lbl), "shadow_infiltrator")
        pid = f"prof_{int(time.time())}"
        self.profiles_store["profiles"][pid] = default_profile(name.strip(), bmode)
        self.active_profile_id = pid
        self.profiles_store["active"] = pid
        self._save_all()
        self._populate_profile_combo()
        self._load_active_profile_into_ui()

    def _load_active_profile_into_ui(self):
        self.prof["build_mode"] = resolve_build_id(self.prof.get("build_mode", "shadow_infiltrator"))
        self._populate_class_combo()
        chk = self.prof.get("checklist", {})
        for k, cb in self.checkbox_map.items():
            cb.blockSignals(True)
            cb.setChecked(bool(chk.get(k, False)))
            cb.blockSignals(False)
        self._update_checklist_stats()
        self._refresh_class_panels()
        self._refresh_speedrun_ui()
        self._refresh_splits_and_deaths()
        self._tick_commanders()

    # =========================================================================
    # LIVE TRACKING EVENTS
    # =========================================================================
    def _on_watcher_status(self, connected: bool, msg: str):
        self.live_connected = connected
        icon = "🟢" if connected else "🟡"
        self.live_status_text = f"{icon} {msg}"
        if hasattr(self, "live_status_lbl"):
            self.live_status_lbl.setText(self.live_status_text)
        self._refresh_speedrun_ui()

    def _on_zone_entered(self, zone_name: str, area_level: int):
        self.raw_zone_name = zone_name
        if area_level > 0:
            self.area_level = area_level
        if not self.timer_running and self.prof["run_seconds"] == 0:
            self.toggle_stopwatch()

        prev_act_num = SPEEDRUN_STEPS[self.prof["step_idx"]].get("act_num", 1)
        step, idx = match_zone_to_step(zone_name)
        if step is not None:
            self.prof["step_idx"] = idx
            new_act_num = step.get("act_num", 1)
            # Act geçişi olduysa otomatik Split kaydet!
            if new_act_num > prev_act_num:
                split_key = f"Act {prev_act_num} Bitiş"
                if split_key not in self.prof["act_splits"]:
                    self.prof["act_splits"][split_key] = self.prof["run_seconds"]
                    self._refresh_splits_and_deaths()
                    self.hud.show_toast(
                        f"🏁 {split_key} kaydedildi: {format_hms(self.prof['run_seconds'])}!",
                        4500,
                        "gold",
                    )
                    if self.sound_enabled:
                        play_chime_async("milestone")

            self._save_all()
            self._refresh_speedrun_ui()

            if step["priority"] == "MUST":
                self.hud.show_toast(f"🔥 {step['zone']}: Kalıcı ödül/görev bölgesi!", 4200, "gold")
            elif step["priority"] == "TOWN":
                self.hud.show_toast("🏘️ Şehir Pit-Stop! F9 → Seviyene özel Regex kopyala (maks 20 sn)!", 3600, "blue")
        else:
            self._refresh_speedrun_ui()

        if hasattr(self, "live_log_lbl"):
            lvl_str = f" (Alan Lv {self.area_level})" if self.area_level else ""
            self.live_log_lbl.setText(f"Son algılanan giriş: <b>{zone_name}</b>{lvl_str}")

    def _on_level_up(self, char_name: str, new_level: int):
        if new_level != self.prof["level"]:
            self.prof["level"] = new_level
            self._save_all()
            self._refresh_speedrun_ui()
            build = get_build(self.prof.get("build_mode", "shadow_infiltrator"))
            for lv, msg in build["milestones"]:
                if new_level == lv:
                    self.hud.show_toast(f"⚡ {msg}", 6500, "gold")
                    if self.sound_enabled:
                        play_chime_async("milestone")
                    break

    def _on_player_died(self, char_name: str):
        zone = self.raw_zone_name or SPEEDRUN_STEPS[self.prof["step_idx"]]["zone"]
        self.zone_deaths[zone] = self.zone_deaths.get(zone, 0) + 1
        entry = {
            "time": datetime.now().strftime("%H:%M:%S"),
            "zone": zone,
            "level": self.prof["level"],
        }
        self.prof["deaths"].append(entry)
        self.prof["deaths"] = self.prof["deaths"][-40:]
        self._save_all()
        self._refresh_splits_and_deaths()

        if self.zone_deaths[zone] >= 2:
            self.hud.show_toast(
                f"💀 {zone} bölgesinde {self.zone_deaths[zone]}. ölüm! Death Recap'e bak → Direnç/Charm/Cloak of Darkness kontrol et!",
                6000,
                "red",
            )
            if self.sound_enabled:
                play_chime_async("warn")

    def mark_current_zone_checklist_done(self):
        step = SPEEDRUN_STEPS[self.prof["step_idx"]]
        ck = step.get("checklist_key")
        if ck and ck in self.checkbox_map:
            self.checkbox_map[ck].setChecked(True)
            self.hud.show_toast(f"✓ '{step['zone']}' kalıcı ödülü işaretlendi!", 2500, "green")
            self._refresh_speedrun_ui()

    # =========================================================================
    # CTRL+C CLIPBOARD ITEM ANALYZER
    # =========================================================================
    def _on_clipboard_changed(self):
        if not self.auto_clipboard:
            return
        text = QApplication.clipboard().text()
        if not text or text == self._last_analyzed_clip:
            return
        if looks_like_poe_item(text):
            self._last_analyzed_clip = text
            self.analyze_item_text(text, from_hotkey=False)

    def analyze_clipboard_hotkey(self):
        text = QApplication.clipboard().text()
        if not looks_like_poe_item(text):
            if self.hud.isVisible():
                self.hud.show_toast("ℹ️ Panoda PoE 2 eşyası yok — oyunda eşya üstünde Ctrl+C yap!", 2800, "blue")
            return
        self._last_analyzed_clip = text
        self.analyze_item_text(text, from_hotkey=True)

    def analyze_item_text(self, text: str, from_hotkey: bool = False):
        res = analyze_poe_item(
            text,
            self.prof.get("build_mode", "shadow_infiltrator"),
            self.prof.get("level", 1),
            lang=self.lang,
        )
        if not res.is_poe_item:
            return
        # Update analyzer tab UI
        if hasattr(self, "item_input_box"):
            self.item_input_box.blockSignals(True)
            self.item_input_box.setPlainText(text)
            self.item_input_box.blockSignals(False)
            en = self.lang == "en"
            pros_lbl = "Pros:" if en else "Artılar:"
            warn_lbl = "Warnings:" if en else "Uyarılar:"
            craft_lbl = "Craft Tip:" if en else "Craft Önerisi:"
            no_pro = "<i>No major synergy mod detected.</i>" if en else "<i>Belirgin yüksek sinerji modu tespit edilmedi.</i>"
            sock_lbl = "Sockets" if en else "Soket"
            pros_html = "<br>".join(res.pros) if res.pros else no_pro
            warn_html = (
                f"<br><span style='color:#fca5a5;'><b>{warn_lbl}</b><br>" + "<br>".join(res.warnings) + "</span>"
                if res.warnings
                else ""
            )
            craft_html = (
                f"<br><span style='color:#fde68a;'><b>{craft_lbl}</b> {res.craft_hint}</span>"
                if res.craft_hint
                else ""
            )
            self.item_result_lbl.setText(
                f"<b>{res.verdict}</b><br>"
                f"<span style='color:#9ca3af;'>{res.name} • {res.item_class} • {res.rarity} • iLvl {res.item_level} • {sock_lbl}: {res.sockets}</span><br><br>"
                f"<b>{pros_lbl}</b><br>{pros_html}{warn_html}{craft_html}"
            )
        # Flash on Live HUD
        style_map = {"GREAT": "green", "GOOD": "green", "CRAFT": "gold", "WARN": "red", "BAD": "blue"}
        if self.hud.isVisible() or from_hotkey:
            self.hud.show_toast(res.hud_summary, 7000, style_map.get(res.verdict_level, "blue"))
            if res.verdict_level in ("GREAT", "CRAFT") and self.sound_enabled:
                play_chime_async("milestone")

    # =========================================================================
    # HOTKEYS, STOPWATCH & COMMANDER TIMERS
    # =========================================================================
    def toggle_hud_mode(self):
        if self.hud.isVisible():
            self.hud.hide()
            self.showNormal()
            self.raise_()
            self.activateWindow()
        else:
            self._refresh_speedrun_ui()
            self.hide()
            self.hud.show()
            self.hud.raise_()

    def launch_hud_only(self):
        if not self.hud.isVisible():
            self.toggle_hud_mode()

    def toggle_click_through(self):
        new_state = not self.hud.click_through
        self.hud.set_click_through(new_state)
        if self.hud.isVisible():
            msg = (
                "🔒 Tıklama Kilidi AÇIK — Faren direkt oyuna tıklar (F8 ile aç)"
                if new_state
                else "🔓 Tıklama Kilidi KAPALI — HUD'u sürükleyebilirsin"
            )
            self.hud.show_toast(msg, 2400, "blue")

    def copy_vendor_regex_global(self):
        title, rx = get_dynamic_vendor_regex(self.prof["level"], self.prof.get("build_mode", "infiltrator"))
        QApplication.clipboard().setText(rx)
        if self.hud.isVisible():
            self.hud.show_toast(f"✓ Kopyalandı ({title})! Satıcıda Ctrl+F → Ctrl+V", 3000, "green")

    def step_delta(self, delta: int):
        idx = max(0, min(len(SPEEDRUN_STEPS) - 1, self.prof["step_idx"] + delta))
        if idx != self.prof["step_idx"]:
            self.prof["step_idx"] = idx
            self.raw_zone_name = ""
            self._save_all()
            self._refresh_speedrun_ui()

    def jump_to_step(self, idx: int):
        if 0 <= idx < len(SPEEDRUN_STEPS):
            self.prof["step_idx"] = idx
            self.raw_zone_name = ""
            self._save_all()
            self._refresh_speedrun_ui()

    def toggle_stopwatch(self):
        self.timer_running = not self.timer_running
        if self.timer_running:
            self.stopwatch.start()
        else:
            self.stopwatch.stop()
        self._update_timer_display()

    def reset_stopwatch(self):
        self.timer_running = False
        self.stopwatch.stop()
        self.prof["run_seconds"] = 0
        self.prof["act_splits"] = {}
        self._save_all()
        self._update_timer_display()
        self._refresh_splits_and_deaths()

    def _tick_second(self):
        self.prof["run_seconds"] += 1
        if self.prof["run_seconds"] % 15 == 0:
            self._save_all()
        self._update_timer_display()

    def _update_timer_display(self):
        txt = f"⏱ {format_hms(self.prof['run_seconds'])}"
        self.hud.timer_lbl.setText(txt)
        if hasattr(self, "main_timer_lbl"):
            state = t(self.lang, "p0_timer_run") if self.timer_running else t(self.lang, "p0_timer_pause")
            self.main_timer_lbl.setText(f"{txt}  ({state})")

    def _start_commander_timer(self, idx: int, minutes: int):
        cmd = self.prof["commanders"][idx]
        cmd["end_ts"] = int(time.time()) + minutes * 60
        cmd["notified"] = False
        self._save_all()
        self._tick_commanders()

    def _clear_commander_timer(self, idx: int):
        cmd = self.prof["commanders"][idx]
        cmd["end_ts"] = 0
        cmd["notified"] = True
        self._save_all()
        self._tick_commanders()

    def _start_faction_cd(self):
        self.prof["faction_cd_end"] = int(time.time()) + 8 * 3600
        self.prof["faction_notified"] = False
        self._save_all()
        self._tick_commanders()

    def _tick_commanders(self):
        now = int(time.time())
        cmds = self.prof.get("commanders", [])
        for idx, lbl in enumerate(self.commander_labels):
            if idx >= len(cmds):
                continue
            cmd = cmds[idx]
            rem = int(cmd.get("end_ts", 0)) - now
            if rem > 0:
                lbl.setText(f"⏳ Görevde — Kalan: <b>{format_hms(rem)}</b>")
            elif cmd.get("end_ts", 0) > 0:
                lbl.setText("🟢 <b>GÖREV TAMAMLANDI!</b> Stronghold'dan ödülü topla!")
                if not cmd.get("notified", True):
                    cmd["notified"] = True
                    self._save_all()
                    if self.hud.isVisible():
                        self.hud.show_toast(f"🏰 {cmd['name']} görevden döndü! Stronghold'dan loot topla!", 6000, "gold")
                    if self.sound_enabled:
                        play_chime_async("milestone")
            else:
                lbl.setText("⚪ Boşta — Waystone / Kule görevi ata!")

        if hasattr(self, "faction_cd_lbl"):
            frem = int(self.prof.get("faction_cd_end", 0)) - now
            if frem > 0:
                self.faction_cd_lbl.setText(f"⏳ Faction Değişim Bekleme Süresi: <b>{format_hms(frem)}</b>")
            else:
                self.faction_cd_lbl.setText("🟢 Faction değiştirmeye hazır (Karui / Ezomyte / Maraketh).")
                if not self.prof.get("faction_notified", True):
                    self.prof["faction_notified"] = True
                    self._save_all()

    def _refresh_splits_and_deaths(self):
        if hasattr(self, "splits_lbl"):
            splits = self.prof.get("act_splits", {})
            if splits:
                lines = [f"• <b>{k}:</b> {format_hms(v)}" for k, v in splits.items()]
                self.splits_lbl.setText("<br>".join(lines))
            else:
                self.splits_lbl.setText(t(self.lang, "p0_no_splits"))

        if hasattr(self, "deaths_lbl"):
            deaths = self.prof.get("deaths", [])
            if deaths:
                tot_lbl = "Total Deaths" if self.lang == "en" else "Toplam Ölüm"
                recent = [f"• [{d['time']}] <b>{d['zone']}</b> (Lv {d['level']})" for d in reversed(deaths[-6:])]
                self.deaths_lbl.setText(f"<b>{tot_lbl}: {len(deaths)}</b><br>" + "<br>".join(recent))
            else:
                self.deaths_lbl.setText(t(self.lang, "p0_no_deaths"))

    def _refresh_speedrun_ui(self):
        step = SPEEDRUN_STEPS[self.prof["step_idx"]]
        lvl = self.prof["level"]
        zone_for_boss = self.raw_zone_name or step["zone"]
        boss_card = match_boss_for_zone(zone_for_boss)

        ck = step.get("checklist_key")
        show_quick_check = bool(ck and not self.prof.get("checklist", {}).get(ck, False))

        short_status = t(self.lang, "status_live") if self.live_connected else t(self.lang, "status_wait")
        bmode = resolve_build_id(self.prof.get("build_mode", "shadow_infiltrator"))
        self.hud.update_view(
            step,
            lvl,
            self.area_level,
            self.raw_zone_name,
            boss_card,
            show_quick_check,
            t(self.lang, "hud_footer", status=short_status),
            build_mode=bmode,
            lang=self.lang,
        )
        self._update_timer_display()

        # Dynamic Regex update
        rx_title, rx_str = get_dynamic_vendor_regex(lvl, bmode)
        if hasattr(self, "dyn_regex_title_lbl"):
            self.dyn_regex_title_lbl.setText(f"<b>Aktif Dinamik Regex ({rx_title}):</b>")
            self.dyn_regex_box.setText(rx_str)

        if hasattr(self, "active_step_preview"):
            loc_s = localize_step(step, self.lang)
            loc_b = localize_boss(boss_card, self.lang)
            xp_code, xp_short, xp_tip = evaluate_xp_delta(lvl, self.area_level)
            en_xp = localize_xp_delta(xp_code, lvl, self.area_level, self.lang)
            if en_xp:
                xp_short, xp_tip = en_xp
            boss_lbl = "Boss Mode Active" if self.lang == "en" else "Boss Modu Aktif"
            do_lbl = "Action:" if self.lang == "en" else "Yapılacak:"
            boss_line = f"<br><span style='color:#fca5a5;'>💀 {boss_lbl}: {loc_b['boss']} — {loc_b['resist_charm']}</span>" if loc_b else ""
            self.active_step_preview.setText(
                f"<b>[{loc_s['act']} • {xp_short}] 📍 {loc_s['zone']}</b><br>"
                f"<span style='color:#c4b5fd;'>{t(self.lang, 'hud_dir')}{loc_s.get('direction', '')}</span><br>"
                f"<b>{do_lbl}</b> {loc_s['action']}<br>"
                f"<span style='color:#93c5fd;'>{t(self.lang, 'hud_skip')}{loc_s['skip']} ({xp_tip})</span><br>"
                f"<span style='color:#e8c766;'>{t(self.lang, 'hud_next')}{loc_s['next']}</span>{boss_line}"
            )
        prio_icon = {"MUST": "🔥", "BOSS": "💀", "TOWN": "🏘️", "RUN": "🏃"}
        for idx, btn in enumerate(self.route_buttons):
            ls = localize_step(SPEEDRUN_STEPS[idx], self.lang)
            ic = prio_icon.get(ls["priority"], "•")
            txt = f"{idx + 1:02d}. [{ls['act']}] {ic} {ls['zone']} — {ls['action'][:96]}"
            if len(ls["action"]) > 96:
                txt += "..."
            btn.setText(txt)
            btn.setProperty("current", "true" if idx == self.prof["step_idx"] else "false")
            btn.style().unpolish(btn)
            btn.style().polish(btn)

    def _browse_client_txt(self):
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Path of Exile 2 Client.txt Dosyasını Seç",
            str(Path(self.client_path_edit.text()).parent) if self.client_path_edit.text() else "C:\\",
            "Log Dosyası (Client.txt);;Tüm Dosyalar (*.*)",
        )
        if path:
            self.client_path_edit.setText(path)
            self.settings["client_txt_path"] = path
            self._save_all()
            self.watcher.set_path(path)

    # =========================================================================
    # UI CONSTRUCTION
    # =========================================================================
    def _build_ui(self):
        root = QWidget()
        self.setCentralWidget(root)
        main_layout = QVBoxLayout(root)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # HEADER
        header = QFrame()
        header.setObjectName("HeaderBar")
        header.setFixedHeight(64)
        hl = QHBoxLayout(header)
        hl.setContentsMargins(16, 8, 16, 8)
        hl.setSpacing(10)

        tbox = QVBoxLayout()
        tbox.setSpacing(1)
        self.hdr_title_lbl = QLabel("⚔️ SHROUDHUD v4.1 — PATH OF EXILE 2 (1.0) ALL-CLASS COMPANION")
        self.hdr_title_lbl.setObjectName("AppTitle")
        self.hdr_sub_lbl = QLabel("Tüm 10 Sınıf Desteği • Client.txt Canlı Takip • Boss Modu • Ctrl+C Eşya Analizi • Loot Filter")
        self.hdr_sub_lbl.setObjectName("AppSubtitle")
        tbox.addWidget(self.hdr_title_lbl)
        tbox.addWidget(self.hdr_sub_lbl)
        hl.addLayout(tbox)
        hl.addStretch(1)

        self.hdr_hud_btn = QPushButton("🚀 Oyun İçi HUD (F7)")
        self.hdr_hud_btn.setProperty("class", "PrimaryGoldBtn")
        self.hdr_hud_btn.setCursor(Qt.PointingHandCursor)
        self.hdr_hud_btn.clicked.connect(self.launch_hud_only)
        hl.addWidget(self.hdr_hud_btn)

        self.lang_btn = QPushButton("🌐 TR")
        self.lang_btn.setProperty("class", "ToolBtn")
        self.lang_btn.setCursor(Qt.PointingHandCursor)
        self.lang_btn.setToolTip("Switch UI Language / Arayüz Dilini Değiştir (EN / TR)")
        self.lang_btn.clicked.connect(self._toggle_language)
        hl.addWidget(self.lang_btn)

        self.sound_btn = QPushButton("🔔 Ses" if self.sound_enabled else "🔕 Sessiz")
        self.sound_btn.setProperty("class", "ToolBtn")
        self.sound_btn.setCheckable(True)
        self.sound_btn.setChecked(self.sound_enabled)
        self.sound_btn.toggled.connect(self._toggle_sound)
        hl.addWidget(self.sound_btn)

        self.opacity_slider = QSlider(Qt.Horizontal)
        self.opacity_slider.setRange(55, 100)
        self.opacity_slider.setValue(100)
        self.opacity_slider.setFixedWidth(75)
        self.opacity_slider.setToolTip("Pencere ve HUD şeffaflığı")
        self.opacity_slider.valueChanged.connect(
            lambda v: (self.setWindowOpacity(v / 100.0), self.hud.setWindowOpacity(v / 100.0))
        )
        hl.addWidget(self.opacity_slider)

        self.pin_btn = QPushButton("📌 Üstte Tut")
        self.pin_btn.setProperty("class", "ToolBtn")
        self.pin_btn.setCheckable(True)
        self.pin_btn.toggled.connect(self._toggle_always_on_top)
        hl.addWidget(self.pin_btn)

        main_layout.addWidget(header)

        # BODY
        body = QWidget()
        bl = QHBoxLayout(body)
        bl.setContentsMargins(0, 0, 0, 0)
        bl.setSpacing(0)

        # SIDEBAR
        sidebar = QFrame()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(252)
        sbl = QVBoxLayout(sidebar)
        sbl.setContentsMargins(11, 12, 11, 12)
        sbl.setSpacing(5)

        # Profile Selector
        prof_row = QHBoxLayout()
        prof_row.setSpacing(5)
        self.profile_combo = QComboBox()
        self.profile_combo.currentIndexChanged.connect(self._on_profile_changed)
        self._populate_profile_combo()
        prof_row.addWidget(self.profile_combo, 1)
        add_p_btn = QPushButton("+")
        add_p_btn.setProperty("class", "CopyBtn")
        add_p_btn.setFixedWidth(30)
        add_p_btn.setToolTip("Yeni karakter/sınıf profili ekle (10 Sınıf)")
        add_p_btn.clicked.connect(self._add_new_profile)
        prof_row.addWidget(add_p_btn)
        sbl.addLayout(prof_row)

        # Active Class / Build Selector (All 10 Classes!)
        self.class_combo = QComboBox()
        self.class_combo.setToolTip("Aktif PoE 2 (1.0) sınıfını/build'ini değiştir — Regex, Eşya Analizi, Loot Filter ve HUD anında güncellenir!")
        self.class_combo.currentIndexChanged.connect(self._on_class_changed)
        self._populate_class_combo()
        sbl.addWidget(self.class_combo)

        nav_items = [
            ("⚡  Canlı Speedrun && Split", 0),
            ("🔍  Eşya Analizi && Loot Filter", 1),
            ("🏰  Conquerors && Sayaçlar", 2),
            ("🏠  Genel Bakış && Kırılım", 3),
            ("⚔️  Kombo, Gem && Uncut", 4),
            ("🌟  Ascendancy && Pasifler", 5),
            ("✅  Act 1–6 Kontrol Listesi", 6),
            ("⚙️  Endgame && Sorun Giderme", 7),
        ]
        for label, idx in nav_items:
            btn = QPushButton(label)
            btn.setProperty("class", "NavButton")
            btn.setCursor(Qt.PointingHandCursor)
            btn.clicked.connect(lambda checked=False, i=idx: self._switch_page(i))
            sbl.addWidget(btn)
            self.nav_buttons.append(btn)

        sbl.addStretch(1)

        prog_card, pl = make_card("GoldCard")
        pl.setContentsMargins(10, 8, 10, 8)
        pl.setSpacing(5)
        self.side_prog_title_lbl = make_label("<b>Act 1–6 İlerleme</b>", "CardTitle")
        pl.addWidget(self.side_prog_title_lbl)
        self.side_progress_bar = QProgressBar()
        pl.addWidget(self.side_progress_bar)
        self.side_progress_lbl = make_label("0 / 0 tamamlandı", "MutedText")
        pl.addWidget(self.side_progress_lbl)
        sbl.addWidget(prog_card)

        self.side_hotkeys_lbl = make_label(
            "<b>Kısayollar:</b><br>"
            "• <b>F6</b> / Ctrl+C: Eşya Analizi<br>"
            "• <b>F7</b>: Canlı HUD ↔ Rehber<br>"
            "• <b>F8</b>: Click-Through Kilidi<br>"
            "• <b>F9</b>: Dinamik Vendor Regex<br>"
            "• <b>F10</b>: Sonraki Bölge Adımı",
            "MutedText",
        )
        sbl.addWidget(self.side_hotkeys_lbl)

        bl.addWidget(sidebar)

        self.stack = QStackedWidget()
        self.stack.addWidget(self._build_live_speedrun_page())
        self.stack.addWidget(self._build_analyzer_filter_page())
        self.stack.addWidget(self._build_conquerors_page())
        self.stack.addWidget(self._build_overview_page())
        self.stack.addWidget(self._build_combat_gems_page())
        self.stack.addWidget(self._build_ascendancy_page())
        self.stack.addWidget(self._build_checklist_page())
        self.stack.addWidget(self._build_endgame_trouble_page())

        bl.addWidget(self.stack, 1)
        main_layout.addWidget(body, 1)

    def _toggle_language(self):
        self.lang = "en" if self.lang == "tr" else "tr"
        self._save_all()
        self._apply_language()
        self._refresh_class_panels()
        self._refresh_speedrun_ui()
        self._refresh_splits_and_deaths()

    def _apply_language(self):
        lg = self.lang
        self.setWindowTitle(t(lg, "win_title"))
        self.hdr_title_lbl.setText(t(lg, "header_title"))
        self.hdr_sub_lbl.setText(t(lg, "header_sub"))
        self.hdr_hud_btn.setText(t(lg, "btn_hud"))
        self.lang_btn.setText(t(lg, "btn_lang"))
        self.sound_btn.setText(t(lg, "btn_sound_on") if self.sound_enabled else t(lg, "btn_sound_off"))
        self.pin_btn.setText(t(lg, "btn_pin_on") if self.pin_btn.isChecked() else t(lg, "btn_pin_off"))
        self.side_prog_title_lbl.setText(t(lg, "side_progress_title"))
        self.side_hotkeys_lbl.setText(t(lg, "side_hotkeys"))
        for btn, lbl in zip(self.nav_buttons, t(lg, "nav")):
            btn.setText(lbl)
        # Page 0 & Page 1 dynamic labels
        if hasattr(self, "p0_title_lbl"):
            self.p0_title_lbl.setText(t(lg, "p0_title"))
            self.p0_card_title_lbl.setText(t(lg, "p0_card_title"))
            self.p0_card_body_lbl.setText(t(lg, "p0_card_body"))
            self.p0_launch_btn.setText(t(lg, "p0_launch_btn"))
            self.p0_timer_btn.setText(t(lg, "p0_btn_timer"))
            self.p0_reset_btn.setText(t(lg, "p0_btn_reset"))
            self.p0_client_title_lbl.setText(t(lg, "p0_client_title"))
            self.p0_browse_btn.setText(t(lg, "p0_btn_browse"))
            self.p0_preview_title_lbl.setText(t(lg, "p0_preview_title"))
            self.p0_splits_title_lbl.setText(t(lg, "p0_splits_title"))
            self.p0_deaths_title_lbl.setText(t(lg, "p0_deaths_title"))
            self.p0_route_title_lbl.setText(t(lg, "p0_route_title"))
        if hasattr(self, "p1_title_lbl"):
            self.p1_title_lbl.setText(t(lg, "p1_title"))
            self.p1_f1_btn.setText(t(lg, "p1_btn_f1"))
            self.p1_f2_btn.setText(t(lg, "p1_btn_f2"))
            self.p1_f3_btn.setText(t(lg, "p1_btn_f3"))
            self.p1_ana_title_lbl.setText(t(lg, "p1_ana_title"))
            self.auto_clip_cb.setText(t(lg, "p1_auto_clip"))
            self.p1_s1_btn.setText(t(lg, "p1_btn_s1"))
            self.p1_s2_btn.setText(t(lg, "p1_btn_s2"))
            self.p1_analyze_btn.setText(t(lg, "p1_btn_analyze"))
        self._update_checklist_stats()

    def _toggle_sound(self, checked: bool):
        self.sound_enabled = checked
        self.sound_btn.setText(t(self.lang, "btn_sound_on") if checked else t(self.lang, "btn_sound_off"))
        self._save_all()

    def _toggle_always_on_top(self, checked: bool):
        geo = self.geometry()
        self.setWindowFlag(Qt.WindowStaysOnTopHint, checked)
        self.show()
        self.setGeometry(geo)
        self.pin_btn.setText(t(self.lang, "btn_pin_on") if checked else t(self.lang, "btn_pin_off"))

    def _switch_page(self, index: int):
        self.stack.setCurrentIndex(index)
        for idx, btn in enumerate(self.nav_buttons):
            btn.setProperty("active", "true" if idx == index else "false")
            btn.style().unpolish(btn)
            btn.style().polish(btn)

    def _copy_to_clipboard(self, text: str, btn: QPushButton):
        QApplication.clipboard().setText(text)
        orig = btn.text()
        btn.setText("✓ Kopyalandı!")
        QTimer.singleShot(1500, lambda: btn.setText(orig))

    # =========================================================================
    # PAGE 0: CANLI SPEEDRUN, XP DELTA, BOSS MODE, SPLITS & DEATH LOG
    # =========================================================================
    def _build_live_speedrun_page(self) -> QScrollArea:
        container = QWidget()
        lay = QVBoxLayout(container)
        lay.setContentsMargins(20, 16, 20, 22)
        lay.setSpacing(12)

        self.p0_title_lbl = make_label("⚡ Canlı Oyun İçi Speedrun HUD, XP Takibi & Bölüm Süreleri", "SectionTitle")
        lay.addWidget(self.p0_title_lbl)

        card, cl = make_card("GoldCard")
        self.p0_card_title_lbl = make_label("🚀 Hızlı Başlatma (PoE 2 → Windowed Fullscreen modunda olmalı)", "CardTitle")
        cl.addWidget(self.p0_card_title_lbl)
        self.p0_card_body_lbl = make_label(
            "• <b>F7</b>: Sağ üst köşede canlı görev + XP + Boss Modu HUD'unu açar. <b>F8</b>: Tıklama Kilidi (faren direkt oyuna tıklar).<br>"
            "• <b>F9</b>: Mevcut seviyene göre otomatik güncellenen <b>Dinamik Vendor Regex</b>'i kopyalar.<br>"
            "• <b>Ctrl + C (veya F6)</b>: Oyunda eşya üstünde kopyaladığında 1 saniyede HUD'da eşya puanı & Crimson Iron uyarısı çıkar!"
        )
        cl.addWidget(self.p0_card_body_lbl)
        brow = QHBoxLayout()
        self.p0_launch_btn = QPushButton("🚀 OYUN İÇİ CANLI HUD'U BAŞLAT (F7)")
        self.p0_launch_btn.setProperty("class", "PrimaryGoldBtn")
        self.p0_launch_btn.clicked.connect(self.launch_hud_only)
        brow.addWidget(self.p0_launch_btn)
        self.main_timer_lbl = make_label("⏱ 00:00:00  (Duraklatıldı)", "CardTitle")
        brow.addSpacing(10)
        brow.addWidget(self.main_timer_lbl)
        brow.addStretch(1)
        self.p0_timer_btn = QPushButton("▶/⏸ Kronometre")
        self.p0_timer_btn.setProperty("class", "ToolBtn")
        self.p0_timer_btn.clicked.connect(self.toggle_stopwatch)
        brow.addWidget(self.p0_timer_btn)
        self.p0_reset_btn = QPushButton("↺ Sıfırla")
        self.p0_reset_btn.setProperty("class", "DangerBtn")
        self.p0_reset_btn.clicked.connect(self.reset_stopwatch)
        brow.addWidget(self.p0_reset_btn)
        cl.addLayout(brow)
        lay.addWidget(card)

        # Client.txt status
        card, cl = make_card("Card")
        self.p0_client_title_lbl = make_label("📂 Path of Exile 2 Client.txt Bağlantısı", "CardTitle")
        cl.addWidget(self.p0_client_title_lbl)
        self.live_status_lbl = make_label("🟡 Kontrol ediliyor...", "BodyText")
        cl.addWidget(self.live_status_lbl)
        prow = QHBoxLayout()
        self.client_path_edit = QLineEdit()
        self.client_path_edit.setReadOnly(True)
        prow.addWidget(self.client_path_edit, 1)
        self.p0_browse_btn = QPushButton("📂 Seç")
        self.p0_browse_btn.setProperty("class", "CopyBtn")
        self.p0_browse_btn.clicked.connect(self._browse_client_txt)
        prow.addWidget(self.p0_browse_btn)
        cl.addLayout(prow)
        self.live_log_lbl = make_label("Son algılanan giriş: <i>Oyuna girdiğinde burada canlı görünecek</i>", "MutedText")
        cl.addWidget(self.live_log_lbl)
        lay.addWidget(card)

        # Active step preview + live simulator
        card, cl = make_card("TipCard")
        self.p0_preview_title_lbl = make_label("📍 Aktif Speedrun Adımı & Canlı Test Simülatörü", "CardTitle")
        cl.addWidget(self.p0_preview_title_lbl)
        self.active_step_preview = make_label("", "BodyText")
        cl.addWidget(self.active_step_preview)

        sim_row = QHBoxLayout()
        sim_row.addWidget(make_label("<b>Test Et:</b>", "MutedText"))
        for lbl, z_sim, lv_sim, area_sim in [
            ("Sahil (Lv 1)", "The Riverbank", 1, 1),
            ("Freythorn (Boss)", "Freythorn", 8, 11),
            ("Geonor (Boss!)", "Ogham Manor", 14, 15),
            ("⚡ Lv 16 Urn!", "Ardura Caravan", 16, 16),
            ("Sekhemas (Lv 22)", "Trial of the Sekhemas", 22, 22),
            ("Jamanra (Boss)", "The Dreadnought", 30, 26),
        ]:
            sb = QPushButton(lbl)
            sb.setProperty("class", "ToolBtn")
            sb.clicked.connect(
                lambda checked=False, z=z_sim, l=lv_sim, a=area_sim: (
                    self._on_level_up("Shadow", l),
                    self._on_zone_entered(z, a),
                )
            )
            sim_row.addWidget(sb)
        sim_row.addStretch(1)
        cl.addLayout(sim_row)
        lay.addWidget(card)

        # Side-by-side Act Splits + Death Log
        split_row = QHBoxLayout()
        c_sp, sl = make_card("Card")
        self.p0_splits_title_lbl = make_label("🏁 Act Split Süreleri", "CardTitle")
        sl.addWidget(self.p0_splits_title_lbl)
        self.splits_lbl = make_label("", "BodyText")
        sl.addWidget(self.splits_lbl)
        split_row.addWidget(c_sp, 1)

        c_dl, dl = make_card("Card")
        self.p0_deaths_title_lbl = make_label("💀 Ölüm Günlüğü (Death Tracker)", "CardTitle")
        dl.addWidget(self.p0_deaths_title_lbl)
        self.deaths_lbl = make_label("", "BodyText")
        dl.addWidget(self.deaths_lbl)
        split_row.addWidget(c_dl, 1)
        lay.addLayout(split_row)

        # Full Clickable Act 1-6 Route
        card, cl = make_card("Card")
        self.p0_route_title_lbl = make_label("🗺️ Act 1 → Act 6 Tam Speedrun Rotası (Tıklayarak HUD'u O Bölgeye Al)", "CardTitle")
        cl.addWidget(self.p0_route_title_lbl)
        prio_icon = {"MUST": "🔥", "BOSS": "💀", "TOWN": "🏘️", "RUN": "🏃"}
        for idx, step in enumerate(SPEEDRUN_STEPS):
            ic = prio_icon.get(step["priority"], "•")
            txt = f"{idx + 1:02d}. [{step['act']}] {ic} {step['zone']} — {step['action'][:96]}"
            if len(step["action"]) > 96:
                txt += "..."
            rb = QPushButton(txt)
            rb.setProperty("class", "RouteRowBtn")
            rb.setCursor(Qt.PointingHandCursor)
            rb.clicked.connect(lambda checked=False, i=idx: self.jump_to_step(i))
            self.route_buttons.append(rb)
            cl.addWidget(rb)
        lay.addWidget(card)

        lay.addStretch(1)
        return wrap_scroll(container)

    # =========================================================================
    # PAGE 1: CTRL+C ITEM ANALYZER & LOOT FILTER INSTALLER
    # =========================================================================
    def _build_analyzer_filter_page(self) -> QScrollArea:
        container = QWidget()
        lay = QVBoxLayout(container)
        lay.setContentsMargins(20, 16, 20, 22)
        lay.setSpacing(14)

        self.p1_title_lbl = make_label("🔍 Ctrl+C Eşya Analizörü & Tek Tıkla PoE 2 Loot Filter Kurucu", "SectionTitle")
        lay.addWidget(self.p1_title_lbl)

        # Loot Filter Card
        card, cl = make_card("GoldCard")
        self.filter_card_title = make_label("🎯 Tek Tıkla Resmi PoE 2 Sınıf Bazlı Loot Filter (.filter) Kurulumu", "CardTitle")
        cl.addWidget(self.filter_card_title)
        self.filter_desc_lbl = make_label(
            f"<b>Kurulum Klasörü:</b> <code>{get_poe2_filter_dir()}</code><br>"
            "Seçili sınıfının silah tabanlarını, <b>Uncut Gems</b>, <b>Runes / Soul Cores</b>, <b>Charms</b>, <b>Crimson Iron / Blood Vials</b>, "
            "<b>Waystones</b> ve <b>Currency</b> düşüşlerini renk + ses + minimap ikonuyla parlatır!"
        )
        cl.addWidget(self.filter_desc_lbl)
        frow = QHBoxLayout()
        self.p1_f1_btn = QPushButton("⚡ 1. Act 1–6 Hızlı Koşu (Önerilen)")
        self.p1_f1_btn.setProperty("class", "GreenBtn")
        self.p1_f1_btn.setCursor(Qt.PointingHandCursor)
        self.p1_f1_btn.clicked.connect(lambda: self._install_filter("leveling"))
        self.p1_f2_btn = QPushButton("🗺️ 2. Erken Atlas (Yarı Sıkı)")
        self.p1_f2_btn.setProperty("class", "CopyBtn")
        self.p1_f2_btn.setCursor(Qt.PointingHandCursor)
        self.p1_f2_btn.clicked.connect(lambda: self._install_filter("atlas"))
        self.p1_f3_btn = QPushButton("🔥 3. Sıkı Endgame")
        self.p1_f3_btn.setProperty("class", "CopyBtn")
        self.p1_f3_btn.setCursor(Qt.PointingHandCursor)
        self.p1_f3_btn.clicked.connect(lambda: self._install_filter("strict"))
        for fb in (self.p1_f1_btn, self.p1_f2_btn, self.p1_f3_btn):
            frow.addWidget(fb)
        cl.addLayout(frow)
        self.filter_status_lbl = make_label(
            "<i>Kurulumdan sonra PoE 2 içinde: Options → Game → Item Filter listesinden seçip 'Reload' basman yeterli!</i>",
            "MutedText",
        )
        cl.addWidget(self.filter_status_lbl)
        lay.addWidget(card)

        # Ctrl+C Item Analyzer Card
        card, cl = make_card("Card")
        self.p1_ana_title_lbl = make_label("🧪 Ctrl+C Anlık Eşya Analizörü (Tuzak Uyumsuzluk & Crimson Iron Tespiti)", "CardTitle")
        cl.addWidget(self.p1_ana_title_lbl)

        arow = QHBoxLayout()
        self.auto_clip_cb = QCheckBox("Oyun içinde Ctrl+C yapınca HUD'da OTOMATİK analiz et")
        self.auto_clip_cb.setChecked(self.auto_clipboard)
        self.auto_clip_cb.stateChanged.connect(self._toggle_auto_clipboard)
        arow.addWidget(self.auto_clip_cb)
        arow.addStretch(1)

        self.p1_s1_btn = QPushButton("Örnek: Crimson Iron Adayı Tuzak")
        self.p1_s1_btn.setProperty("class", "ToolBtn")
        self.p1_s1_btn.clicked.connect(self._test_sample_good_trap)
        arow.addWidget(self.p1_s1_btn)

        self.p1_s2_btn = QPushButton("Örnek: Hatalı Spell Damage")
        self.p1_s2_btn.setProperty("class", "ToolBtn")
        self.p1_s2_btn.clicked.connect(self._test_sample_bad_item)
        arow.addWidget(self.p1_s2_btn)
        cl.addLayout(arow)

        self.item_result_lbl = make_label(
            "<i>Oyun içinde herhangi bir eşyanın üstüne gelip <b>Ctrl + C</b> yap (veya <b>F6</b> bas) — sonuç burada ve HUD'da anında görünecek.</i>",
            "BodyText",
        )
        self.item_result_lbl.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.MinimumExpanding)
        res_box, rbl = make_card("TipCard")
        res_box.setMinimumHeight(130)
        rbl.addWidget(self.item_result_lbl)
        cl.addWidget(res_box)

        self.item_input_box = QTextEdit()
        self.item_input_box.setPlaceholderText("Paste PoE 2 item text here / Eşya metnini buraya yapıştır...")
        self.item_input_box.setFixedHeight(140)
        cl.addWidget(self.item_input_box)

        self.p1_analyze_btn = QPushButton("🔍 Metni Analiz Et")
        self.p1_analyze_btn.setProperty("class", "CopyBtn")
        self.p1_analyze_btn.clicked.connect(lambda: self.analyze_item_text(self.item_input_box.toPlainText(), from_hotkey=False))
        cl.addWidget(self.p1_analyze_btn)
        lay.addWidget(card)

        lay.addStretch(1)
        return wrap_scroll(container)

    def _toggle_auto_clipboard(self, state: int):
        self.auto_clipboard = state == Qt.Checked
        self._save_all()

    def _install_filter(self, strictness: str):
        try:
            bmode = resolve_build_id(self.prof.get("build_mode", "shadow_infiltrator"))
            out = install_class_filter(strictness, bmode)
            self.filter_status_lbl.setText(
                f"🟢 <b>KURULDU ({get_build(bmode)['class_name']}):</b> <code>{out}</code><br>"
                "PoE 2 → Options → Game → Item Filter bölümünden seçip <b>Save</b> tuşuna bas!"
            )
            if self.sound_enabled:
                play_chime_async("milestone")
        except Exception as exc:
            self.filter_status_lbl.setText(f"❌ Hata: {exc}")

    def _refresh_class_panels(self):
        """Seçili sınıfa göre Genel Bakış, Loot Filter, Uncut Gem ve Ascendancy kartlarını canlı günceller."""
        bmode = resolve_build_id(self.prof.get("build_mode", "shadow_infiltrator"))
        b = get_build(bmode)

        if hasattr(self, "filter_card_title"):
            self.filter_card_title.setText(t(self.lang, "p1_filter_title", label=b["short_label"]))
            weapons = ", ".join(b["filter_classes"] + b["filter_basetypes"][:3])
            self.filter_desc_lbl.setText(
                t(self.lang, "p1_filter_desc", folder=get_poe2_filter_dir(), cls=b["class_name"], weapons=weapons)
            )
            self.filter_status_lbl.setText(t(self.lang, "p1_filter_hint"))

        if hasattr(self, "active_class_overview_lbl"):
            ms_rows = [[f"<b>Lv {lv}</b>", msg] for lv, msg in b["milestones"]]
            self.active_class_overview_lbl.setText(
                f"<b>Aktif Sınıf / Build:</b> {b['short_label']} ({b['attributes']})<br>"
                f"<b>Ascendancy Seçenekleri:</b> {b['ascendancies']}<br>"
                f"<b>Önerilen Yol:</b> {b['recommended_asc']}<br>"
                f"<b>Savunma Katmanı:</b> {b['defense']}<br>"
                f"<b>⚡ Erken Oyun Altın İpucu:</b> {b['early_tip']}<br><br>"
                + make_table_html(["Kırılım Seviyesi", f"{b['class_name']} Yapılacak Hamle"], ms_rows)
            )

        if hasattr(self, "active_class_combat_lbl"):
            ug_rows = [[t, desc] for t, desc in b["uncut_gems"]]
            self.active_class_combat_lbl.setText(
                f"<b>📌 Temizleme (Clear):</b> {b['clear_rot']}<br>"
                f"<b>📌 Boss Eritme:</b> {b['boss_rot']}<br>"
                f"<b>👻 Spirit Taşları:</b> {b['spirit_gems']}<br><br>"
                + make_table_html(["Uncut Gem / Aşama", f"{b['short_label']} Önerilen Taşlar"], ug_rows)
            )

        if hasattr(self, "active_class_passive_lbl"):
            self.active_class_passive_lbl.setText(
                f"<b>Önerilen Ascendancy Sırası:</b> {b['recommended_asc']}<br>"
                f"<b>Pasif Ağaç Öncelikleri:</b> {b['passive_good']}<br>"
                f"<span style='color:#fca5a5;'><b>⚠️ Kritik Hata Uyarısı:</b> {b['passive_warn']}</span>"
            )

    def _test_sample_good_trap(self):
        sample = (
            "Item Class: Traps\nRarity: Rare\nDoom Urn\nUrn Trap\n--------\n"
            "Item Level: 78\nSockets: S S\n--------\n"
            "Adds 28 to 49 Physical Damage\n"
            "24% increased Trap Damage\n"
            "18% increased Cooldown Recovery Rate\n"
            "12% increased Light Radius\n"
        )
        self.analyze_item_text(sample)

    def _test_sample_bad_item(self):
        sample = (
            "Item Class: Boots\nRarity: Rare\nDread Stride\nHunting Shoes\n--------\n"
            "Item Level: 34\n--------\n"
            "32% increased Spell Damage\n"
            "+18 to Maximum Life\n"
            "+11% to Fire Resistance\n"
        )
        self.analyze_item_text(sample)

    # =========================================================================
    # PAGE 2: CONQUERORS OF WRAECLAST TIMERS & TACTICAL MATRIX
    # =========================================================================
    def _build_conquerors_page(self) -> QScrollArea:
        container = QWidget()
        lay = QVBoxLayout(container)
        lay.setContentsMargins(20, 16, 20, 22)
        lay.setSpacing(14)

        lay.addWidget(make_label("🏰 Conquerors of Wraeclast — 3 Commander Sayaçları & Taktik Matris", "SectionTitle"))

        # 3 Commander Timers
        card, cl = make_card("GoldCard")
        cl.addWidget(make_label("⏱ Endgame 3 Commander Görev Zamanlayıcıları (Dönünce HUD + Sesli Bildirim!)", "CardTitle"))
        self.commander_labels = []
        for idx in range(3):
            row = QHBoxLayout()
            row.addWidget(make_label(f"<b>Commander {idx + 1}:</b>", "CardTitle"))
            st_lbl = make_label("⚪ Boşta", "BodyText")
            self.commander_labels.append(st_lbl)
            row.addWidget(st_lbl, 1)
            for mins in (15, 30, 60):
                b = QPushButton(f"+{mins} dk")
                b.setProperty("class", "CopyBtn")
                b.clicked.connect(lambda checked=False, i=idx, m=mins: self._start_commander_timer(i, m))
                row.addWidget(b)
            clr = QPushButton("✕")
            clr.setProperty("class", "DangerBtn")
            clr.setFixedWidth(30)
            clr.clicked.connect(lambda checked=False, i=idx: self._clear_commander_timer(i))
            row.addWidget(clr)
            cl.addLayout(row)

        # 8-Hour Faction Cooldown
        frow = QHBoxLayout()
        self.faction_cd_lbl = make_label("🟢 Faction değiştirmeye hazır.", "BodyText")
        frow.addWidget(self.faction_cd_lbl, 1)
        fb = QPushButton("⏳ 8 Saat Faction Cooldown Başlat")
        fb.setProperty("class", "ToolBtn")
        fb.clicked.connect(self._start_faction_cd)
        frow.addWidget(fb)
        cl.addLayout(frow)
        lay.addWidget(card)

        # Tactical Matchup Matrix
        card, cl = make_card("Card")
        cl.addWidget(make_label("⚔️ Kampanya & Kale Savaşı Birlik Eşleştirme Matrisi", "CardTitle"))
        cl.addWidget(
            make_label(
                make_table_html(
                    ["Düşman Birliği", "En İyi Karşı Birlik (Counter)", "Shadow Infiltrator Taktiği"],
                    [[a, b, c] for a, b, c in CONQUERORS_MATCHUPS],
                )
            )
        )
        lay.addWidget(card)

        # Faction Strategy Summary
        card, cl = make_card("TipCard")
        cl.addWidget(make_label("🚩 Faction & Kale Fetih Stratejisi", "CardTitle"))
        cl.addWidget(
            make_label(
                "• <b>Maraketh (Önerilen — S-Tier):</b> Açık alan kale kuşatmalarında hızlı temizleme ve mobil birlik üstünlüğü.<br>"
                "• <b>Ezomyte (Güvenli — A-Tier):</b> Kalkanlı birlikler düşmanı sabit tutarken senin tuzakların arkadan eritir.<br>"
                "• <b>Kale (Castle) Önceliği:</b> Fethettiğin her kale sana yüksek <b>Item Rarity</b> + Atlas'ta <b>yeni başlangıç noktası</b> + <b>Crimson Iron / Blood Vials</b> kazandırır!"
            )
        )
        lay.addWidget(card)

        lay.addStretch(1)
        return wrap_scroll(container)

    # =========================================================================
    # PAGE 3: OVERVIEW
    # =========================================================================
    def _build_overview_page(self) -> QScrollArea:
        container = QWidget()
        lay = QVBoxLayout(container)
        lay.setContentsMargins(20, 16, 20, 22)
        lay.setSpacing(14)

        lay.addWidget(make_label("🏠 Genel Bakış & Aktif Sınıf Kırılım Kartı (1.0 Tam Sürüm — 10 Sınıf)", "SectionTitle"))
        lay.addWidget(ClickableBanner(ASSETS_DIR / "hero_banner.jpg", "ShroudHUD — Path of Exile 2 (1.0)", max_height=280))

        card, cl = make_card("GoldCard")
        cl.addWidget(make_label("⚡ Seçili Sınıf Başlangıç Rehberi & Kırılım Tablosu (Sol Menüden Sınıf Değiştirebilirsin!)", "CardTitle"))
        self.active_class_overview_lbl = make_label("", "BodyText")
        cl.addWidget(self.active_class_overview_lbl)
        lay.addWidget(card)

        card, cl = make_card("TipCard")
        cl.addWidget(make_label("⚡ 1. Dakika Altın Başlangıç Taktikleri", "CardTitle"))
        cl.addWidget(
            make_label(
                "<b>1. Sahilde Lv 1 Çift Hançer Hilesi:</b> Auto-Equip KAPAT → ilk hançeri al ama kuşanma → <b>ESC → Respawn at checkpoint</b> → 2. hançeri al!<br>"
                "<b>2. Weapon Set Kuralı:</b> Weapon Set 1'de <b>Hançer</b> (`Shroud` için), Weapon Set 2'de <b>Tuzak Tabanı</b> bulundur.<br>"
                "<b>3. Ekonomi Kuralı:</b> Act 1 orb'larını harcama → <b>Lv 16 Urn Trap</b> (6-mod, 2-soket) craft'ına sakla!"
            )
        )
        lay.addWidget(card)

        card, cl = make_card("Card")
        cl.addWidget(make_label("🚀 Seviye 1'den Endgame'e Kırılım Tablosu", "CardTitle"))
        cl.addWidget(
            make_label(
                make_table_html(
                    ["Seviye", "Kritik Hamle", "Güç Sıçraması"],
                    [
                        ["<b>Lv 1</b>", "Auto-Equip kapat → <b>2x Glass Shank</b>", "Sahil 2x hızlı"],
                        ["<b>Lv 3–5</b>", "<b>Freezing + Concussive Trap</b>; Red Vale <b>Clamping Trap</b>; Rust King öncesi Lv 5", "İlk Freeze → Shatter"],
                        ["<b>Lv 10–11</b>", "<b>Shrapnel Trap</b> kurulumu", "Impale + Buz çıkarımı"],
                        ["<b>Lv 16</b>", "Saklanan orb'larla <b>6-Mod, 2-Soket Urn Trap</b>", "Act 4'e kadar taşıma"],
                        ["<b>Lv ~22</b>", "Trial of the Sekhemas → <b>Expert Planning</b>", "+%30 CDR & +1 Şarj"],
                        ["<b>Act 3</b>", "Trial of Chaos → <b>Stolen Sight</b> + <b>Herald of Ice</b>", "Dev Evasion & Crit"],
                        ["<b>Lv 52+</b>", "<b>Cluster Trap</b> + 6 Charm + %75 Direnç", "Ekran temizleyen Impale"],
                        ["<b>Lv 75+</b>", "<b>Izaro's Prototype</b> + <b>Cloak of Darkness (60 Spirit)</b>", "Otomatik patlayan ızgara"],
                    ],
                )
            )
        )
        lay.addWidget(card)

        card, cl = make_card("Card")
        cl.addWidget(make_label("⚖️ Infiltrator vs. Assassin", "CardTitle"))
        cl.addWidget(ClickableBanner(ASSETS_DIR / "ascendancy_split.jpg", "Infiltrator vs Assassin", max_height=270))
        lay.addWidget(card)

        lay.addStretch(1)
        return wrap_scroll(container)

    # =========================================================================
    # PAGE 4: COMBO, DYNAMIC REGEX & UNCUT GEM GUIDE
    # =========================================================================
    def _build_combat_gems_page(self) -> QScrollArea:
        container = QWidget()
        lay = QVBoxLayout(container)
        lay.setContentsMargins(20, 16, 20, 22)
        lay.setSpacing(14)

        lay.addWidget(make_label("⚔️ Savaş Komboları, Dinamik Regex & Uncut Gem Rehberi", "SectionTitle"))
        lay.addWidget(ClickableBanner(ASSETS_DIR / "combo_infographic.jpg", "4 Adımlı Tuzak Kombo İnfografiği", max_height=300))

        # Dynamic Level-Aware Regex Card
        card, cl = make_card("GoldCard")
        cl.addWidget(make_label("🔍 Seviyene Özel Otomatik Dinamik Vendor Regex (Oyun İçi F9!)", "CardTitle"))
        self.dyn_regex_title_lbl = make_label("", "BodyText")
        cl.addWidget(self.dyn_regex_title_lbl)
        drow = QHBoxLayout()
        self.dyn_regex_box = QLineEdit()
        self.dyn_regex_box.setReadOnly(True)
        self.dyn_regex_box.setProperty("class", "RegexBox")
        dbtn = QPushButton("📋 Kopyala (F9)")
        dbtn.setProperty("class", "CopyBtn")
        dbtn.clicked.connect(lambda: self._copy_to_clipboard(self.dyn_regex_box.text(), dbtn))
        drow.addWidget(self.dyn_regex_box, 1)
        drow.addWidget(dbtn)
        cl.addLayout(drow)
        lay.addWidget(card)

        # Dynamic Active-Class Combat & Uncut Gem Card
        card, cl = make_card("TipCard")
        cl.addWidget(make_label("⚔️ Aktif Sınıf Rotasyonu, Spirit & Uncut Gem Rehberi", "CardTitle"))
        self.active_class_combat_lbl = make_label("", "BodyText")
        cl.addWidget(self.active_class_combat_lbl)
        lay.addWidget(card)

        # Uncut Gem Tier Table (Shadow Reference)
        card, cl = make_card("Card")
        cl.addWidget(make_label("💎 Uncut Gem Düştüğünde Hangisini Kesmelisin? (Tier Rehberi)", "CardTitle"))
        cl.addWidget(
            make_label(
                make_table_html(
                    ["Uncut Gem Türü / Tier", "🏆 Infiltrator Trapper (Ana)", "⚡ Assassin Dagger (B Planı)"],
                    [[t, a, b] for t, a, b in UNCUT_GEM_GUIDE],
                )
            )
        )
        lay.addWidget(card)

        # Lv 16 Urn Trap Craft
        card, cl = make_card("TipCard")
        cl.addWidget(make_label("🛠️ Level 16 Urn Trap (6-Mod, 2-Soket) Craft Reçetesi", "CardTitle"))
        cl.addWidget(
            make_label(
                "1. Satıcıdan (F9 Regex) yüksek tabanlı <b>Urn Trap</b> bul → <b>Artificer's Orb</b> ile <b>2 Soket</b> aç (Flat Physical/Cold Rune tak).<br>"
                "2. <b>Alchemy Orb</b> (veya iyi Magic ise <b>Regal Orb</b>) ile Rare yap → <b>Exalted Orb</b>'larla 6 moda tamamla!"
            )
        )
        lay.addWidget(card)

        lay.addStretch(1)
        return wrap_scroll(container)

    # =========================================================================
    # PAGE 5: ASCENDANCY & PASSIVE TREE
    # =========================================================================
    def _build_ascendancy_page(self) -> QScrollArea:
        container = QWidget()
        lay = QVBoxLayout(container)
        lay.setContentsMargins(20, 16, 20, 22)
        lay.setSpacing(12)

        lay.addWidget(make_label("🌟 Ascendancy Sırası & Pasif Ağaç Rehberi (Tüm 10 Sınıf)", "SectionTitle"))

        card, cl = make_card("GoldCard")
        cl.addWidget(make_label("🧭 Aktif Sınıf Ascendancy & Pasif Öncelikleri", "CardTitle"))
        self.active_class_passive_lbl = make_label("", "BodyText")
        cl.addWidget(self.active_class_passive_lbl)
        lay.addWidget(card)
        for title, desc in [
            ("1–2. Puan (Act 2 Trial of the Sekhemas, Lv ~22) → EXPERT PLANNING", "+%30 Cooldown Recovery Rate ve anlık olmayan skillere +1 ekstra Cooldown Kullanımı."),
            ("3–4. Puan (Act 3 Trial of Chaos) → STOLEN SIGHT", "Kör düşmanların kritik şansını %30 azaltır; yakında kör düşman varken dev Accuracy, Evasion & Crit çarpanı verir."),
            ("5–6. Puan (3. Trial) → THE LORD'S LABYRINTH veya MALIGARO'S WORKSHOP", "Clear için Dart Traps (Lord's Labyrinth), Impale/Kaos için Maligaro's Workshop, savunma için Perfect Crime/Scapegoat veya Cadigan's Forge."),
            ("7–8. Puan (4. Trial — Zirve) → IZARO'S PROTOTYPE", "Mekanik totem tuzakları tüketmeden her 2 saniyede bir (CDR ile saniye altı!) şok dalgasıyla patlatıp OTOMATİK YENİDEN KURAR!"),
        ]:
            card, cl = make_card("StepCard")
            cl.addWidget(make_label(title, "CardTitle"))
            cl.addWidget(make_label(desc))
            lay.addWidget(card)

        card, cl = make_card("WarnCard")
        cl.addWidget(make_label("⚠️ PASİF AĞAÇ UYARISI: Spell / Attack Damage Tuzaklarını Artırmaz!", "CardTitle"))
        cl.addWidget(make_label("Öncelik: <b>Trap Damage → Trap Throwing Speed → Cooldown Recovery Rate → Area Damage</b> + <b>Evasion/ES (Wind Dancer & Ghost Dance)</b> + 1.0'da 2x güçlenen <b>Flask pasifleri</b>."))
        lay.addWidget(card)

        lay.addStretch(1)
        return wrap_scroll(container)

    # =========================================================================
    # PAGE 6: ACT 1-6 CHECKLIST
    # =========================================================================
    def _build_checklist_page(self) -> QScrollArea:
        container = QWidget()
        lay = QVBoxLayout(container)
        lay.setContentsMargins(20, 16, 20, 22)
        lay.setSpacing(11)

        trow = QHBoxLayout()
        trow.addWidget(make_label("✅ Act 1–6 Kalıcı Bonuslar Kontrol Listesi (Profil Bazlı Kayıtlı)", "SectionTitle"))
        trow.addStretch(1)
        rbtn = QPushButton("↺ Profili Sıfırla")
        rbtn.setProperty("class", "DangerBtn")
        rbtn.clicked.connect(self._reset_checklist)
        trow.addWidget(rbtn)
        lay.addLayout(trow)

        sc, sl = make_card("GoldCard")
        sl.addWidget(make_label("<b>Toplam Kalıcı Ödüller:</b> 24 Passive • +100 Spirit • +%30 Elemental Direnç • +20 Max Life"))
        self.main_progress_bar = QProgressBar()
        sl.addWidget(self.main_progress_bar)
        lay.addWidget(sc)

        checklist_data = [
            ("ACT 1 — Clearfell Encampment", [
                ("a1_beira", "[+%10 Cold Res] Clearfell: Beira of the Rotten Pack → Head of the Winter Wolf kullan"),
                ("a1_clamping", "[Silah & Lv] Red Vale: Clamping Trap al ve The Rust King öncesi Lv 5 ol"),
                ("a1_varric", "[Lig Mekaniği] Clearfell: Varric'i kurtar, Supply Cache yağmala"),
                ("a1_crowbell", "[+2 Passive] Hunting Grounds: The Crowbell (Book of Specialisation)"),
                ("a1_freythorn", "[+30 Spirit] Freythorn: 3 Ritual Altar → King in the Mists (Gembloom Skull)"),
                ("a1_una", "[+2 Passive] Ogham Farmlands: Una's Lute → Una"),
                ("a1_candle", "[+20 Max Life] Ogham Manor Kat 1: Candlemass, the Living Rite"),
            ]),
            ("ACT 2 — Ardura Caravan", [
                ("a2_urn16", "[GÜÇ SIÇRAMASI] Level 16: 6-Mod, 2-Soket Urn Trap craft'la"),
                ("a2_kabala", "[+2 Passive] Keth: Kabala, Constrictor Queen (+ Kabala Clan Relic)"),
                ("a2_valley", "[+1 Charm & Buff] Valley of the Titans: Kabala & Sun Relic (+%30 Charm veya +%15 Flask Mana)"),
                ("a2_deshar", "[+2 Passive] Deshar: Final Letter → Shambrin"),
                ("a2_spires", "[+%10 Lightning Res] Spires of Deshar: Sisters of Garukhan Shrine"),
                ("a2_trial1", "[ASCENDANCY 1-2] Trial of the Sekhemas (Lv ~22) → Expert Planning"),
            ]),
            ("ACT 3 — Ziggurat Encampment", [
                ("a3_silverfist", "[+2 Passive] Jungle Ruins: Mighty Silverfist"),
                ("a3_azak", "[+30 Spirit] The Azak Bog: Ignagduk, The Bog Witch"),
                ("a3_aggorat", "[+2 Passive] Aggorat: Sacrificial Heart → Blood Sacrifice"),
                ("a3_fire", "[+%10 Fire Res] Act 3 Fire Resistance yan ödülü"),
                ("a3_venom", "[KALICI BUFF] Venom Crypts: +%30 Elemental Ailment Threshold (veya +%25 Mana Regen)"),
                ("a3_trial2", "[ASCENDANCY 3-4] Temple of Chaos (Trial of Chaos) → Stolen Sight"),
            ]),
            ("ACT 4 — Kingsmarch (Karui Adaları)", [
                ("a4_passives", "[+4 Passive & Tattoo] Halls of the Dead (Yama The White) + ana adalar"),
            ]),
            ("ACT 5 & ACT 6 — Oriath (1.0 Final)", [
                ("a5_cluster", "[Lv 52+ Geçiş] Cluster Trap + 6 Charm slotu"),
                ("a56_final", "[Kalan Passive & +40 Spirit] Tüm kitapları kullan → %75 dirençle Act 6 Final → Atlas"),
            ]),
        ]

        for act_title, items in checklist_data:
            card, cl = make_card("Card")
            cl.addWidget(make_label(act_title, "CardTitle"))
            for key, text in items:
                cb = QCheckBox(text)
                cb.stateChanged.connect(lambda state, k=key: self._on_check_changed(k, state))
                self.checkbox_map[key] = cb
                cl.addWidget(cb)
            lay.addWidget(card)

        lay.addStretch(1)
        return wrap_scroll(container)

    def _on_check_changed(self, key: str, state: int):
        self.prof.setdefault("checklist", {})[key] = state == Qt.Checked
        self._save_all()
        self._update_checklist_stats()
        self._refresh_speedrun_ui()

    def _update_checklist_stats(self):
        total = len(self.checkbox_map)
        done = sum(1 for cb in self.checkbox_map.values() if cb.isChecked())
        pct = int((done / total) * 100) if total else 0
        for bar in (self.side_progress_bar, self.main_progress_bar):
            bar.setMaximum(total)
            bar.setValue(done)
            bar.setFormat(f"{done} / {total}  (%{pct})")
        self.side_progress_lbl.setText(t(self.lang, "side_progress_done", done=done, total=total))

    def _reset_checklist(self):
        reply = QMessageBox.question(
            self, "Sıfırla", f"'{self.prof['name']}' profilinin kontrol listesini sıfırlamak istiyor musun?",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No,
        )
        if reply == QMessageBox.Yes:
            self.prof["checklist"] = {}
            self._save_all()
            self._load_active_profile_into_ui()

    # =========================================================================
    # PAGE 7: ENDGAME, FRACTURED CRAFT & TROUBLESHOOTING
    # =========================================================================
    def _build_endgame_trouble_page(self) -> QScrollArea:
        container = QWidget()
        lay = QVBoxLayout(container)
        lay.setContentsMargins(20, 16, 20, 22)
        lay.setSpacing(13)

        lay.addWidget(make_label("⚙️ Endgame (Izaro's Prototype), Fractured Craft & Sorun Giderme", "SectionTitle"))
        lay.addWidget(ClickableBanner(ASSETS_DIR / "izaros_blueprint.jpg", "Izaro's Prototype Endgame Şeması", max_height=310))

        card, cl = make_card("GoldCard")
        cl.addWidget(make_label("⚙️ Izaro's Prototype + Cloak of Darkness (60 Spirit) + 6 Charm", "CardTitle"))
        cl.addWidget(
            make_label(
                "• <b>Pinnacle Boss:</b> <code>Shroud</code> → boss altına maksimum <code>Cluster + Freezing/Concussive Trap</code> ızgarası → ortaya <b>Izaro's Prototype</b>. CDR ile 2 sn darbe saniyenin altına iner!<br>"
                "• <b>Cloak of Darkness (60 Spirit):</b> Harcanan her Darkness = 4 sn <b>10 Guard</b> kalkanı.<br>"
                "• <b>6 Charm Slotu:</b> 1) Anti-Freeze • 2) Anti-Stun • 3) Anti-Bleed/Poison • 4) Anti-Shock • 5) Cold/Fire Burst • 6) Chaos / Rarity.<br>"
                "• <b>Crimson Iron Fractured Craft:</b> 3 İyi + 1 Ölü Modlu yüksek iLvl eşyayı Stronghold <b>Reforging Bench</b>'e koy → <b>Crimson Iron</b> ile ölü modu hedefle → yeni mod <b>kalıcı Fractured</b> kilitlenir → Blood Vials + Exalt + Rune/Catalyst ile bitir!"
            )
        )
        lay.addWidget(card)

        card, cl = make_card("Card")
        cl.addWidget(make_label("🛠️ Hızlı Sorun Giderme (Arama)", "CardTitle"))
        sbox = QLineEdit()
        sbox.setPlaceholderText("Sorun ara... (hud, tek yiyorum, boss, cooldown, mana, ordu)")
        sbox.textChanged.connect(self._filter_troubleshooting)
        cl.addWidget(sbox)

        for title, kw, body in [
            ("🖥️ HUD Oyunun Üstünde Görünmüyor", "hud fullscreen overlay", "PoE 2 → Graphics → Display Mode → <b>Windowed Fullscreen</b> seç ve <b>F7</b> bas."),
            ("💀 Haritada Tek Yiyorum", "tek yiyorum olum death recap charm", "<b>Death Recap</b>'e bak → ilgili <b>Charm</b> tak, <b>Cloak of Darkness (60 Spirit)</b> aç, direnç %75 yap, gerekirse <b>Scapegoat</b> al."),
            ("📉 Boss Hasarım Düştü", "boss hasar dps tuzak", "<b>F9</b> Dinamik Regex ile güncel tuzak + 2 soket Rune al. Sırayı bozma: <code>Shroud → Shrapnel/Cluster → Freezing → Concussive</code>."),
            ("⏳ Cooldown / Mana Tıkanması", "cooldown mana flask valley", "<b>Expert Planning</b> + <code>Cooldown Recovery I</code> + <code>Scrap Collector</code>; mana için Act 2 <b>Valley of the Titans</b> buff'ını +%15 Flask Mana yap."),
        ]:
            tc, tcl = make_card("StepCard")
            tcl.addWidget(make_label(title, "CardTitle"))
            tcl.addWidget(make_label(body))
            cl.addWidget(tc)
            self.trouble_cards.append((tc, (title + " " + kw + " " + body).lower()))
        lay.addWidget(card)

        lay.addStretch(1)
        return wrap_scroll(container)

    def _filter_troubleshooting(self, query: str):
        q = query.strip().lower()
        for card, hay in self.trouble_cards:
            card.setVisible(not q or q in hay)

    def closeEvent(self, event):
        self._save_all()
        if not self._really_quit and self.tray.isVisible():
            event.ignore()
            self.hide()
            self.tray.showMessage(
                "ShroudHUD",
                "Sistem tepsisinde çalışmaya devam ediyor. HUD için F7 basabilir veya sağ tıkla çıkabilirsin.",
                QSystemTrayIcon.Information,
                2500,
            )
        else:
            self.hud.close()
            self.tray.hide()
            super().closeEvent(event)


def main():
    QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps, True)
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    app.setStyleSheet(STYLESHEET)

    win = PoE2ShadowGuideWindow()

    hk_filter = GlobalHotkeyFilter(
        {
            1: win.toggle_hud_mode,
            2: win.toggle_click_through,
            3: win.copy_vendor_regex_global,
            4: lambda: win.step_delta(1),
            5: win.analyze_clipboard_hotkey,
        }
    )
    app.installNativeEventFilter(hk_filter)
    hk_filter.register_all()
    app.aboutToQuit.connect(hk_filter.unregister_all)

    win.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
