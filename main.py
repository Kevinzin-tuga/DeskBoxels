import colorsys
import ctypes
import json
import os
import re
import shutil
import subprocess
import sys
from PyQt6.QtCore import Qt, QPoint, QRect, QSize, QTimer, QRectF
from PyQt6.QtGui import (
    QAction,
    QBrush,
    QColor,
    QConicalGradient,
    QIcon,
    QKeySequence,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
    QShortcut,
)
from PyQt6.QtNetwork import QLocalServer, QLocalSocket
from PyQt6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QDialog,
    QFileDialog,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMenu,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QSlider,
    QSystemTrayIcon,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

try:
    from languages_data import TRANSLATIONS, BASE_EN
except Exception:
    BASE_EN = {
        "name": "English",
        "default_title": "My Box",
        "notes_title": "Notes",
        "recycle_title": "Recycle Bin",
        "new_box": "New Box",
        "new_notes_box": "New Notes Box",
        "new_recycle_box": "New Recycle Box",
        "new_mirrored_box": "New Linked Folder Box",
        "duplicate_box": "Duplicate Boxel",
        "delete_box": "Delete Box",
        "confirm_delete_box": "Delete '{title}'?",
        "dont_ask_delete_box": "Don't ask again when deleting boxes",
        "new_folder": "New Folder",
        "new_file": "New Text File",
        "sort": "Sort",
        "sort_name": "By Name",
        "sort_type": "By Type",
        "settings": "Settings...",
        "open_location": "Open File Location",
        "toggle_star": "Toggle Star (Favorite)",
        "remove_item": "Remove Item",
        "send_to_recycle": "Send to Recycle Bin",
        "open_recycle_bin": "Open Windows Recycle Bin",
        "refresh_recycle": "Refresh Recycle Bin",
        "collapse": "Collapse / Expand",
        "exit": "Exit DeskBoxels",
        "search_placeholder": "Search items...",
        "empty_hint": "Drag files, folders or apps here\n(Right-click for menu)",
        "recycle_hint": "Recycle Bin items (drop files to recycle)",
        "mirror_hint": "Choose a folder in Settings to mirror its live contents",
        "folder_prompt_title": "New Folder",
        "folder_prompt_label": "Folder name:",
        "file_prompt_title": "New Text File",
        "file_prompt_label": "File name (e.g. notes.txt):",
        "remove_dialog_title": "Remove from Box",
        "remove_dialog_msg": "What do you want to do with:\n{name}",
        "move_desktop": "Move to Desktop",
        "remove_only": "Remove Only",
        "cancel": "Cancel",
        "confirm_title": "Confirm Action",
        "confirm_desktop": "Move '{name}' back to the Desktop?",
        "confirm_remove_only": "Remove '{name}' from this Box?",
        "dont_ask_again": "Accept always (don't ask again)",
        "error_title": "Error",
        "move_error": "Could not process item:\n{err}",
        "tour_title": "Welcome to DeskBoxels!",
        "tour_text": "Drag files into a Box, double-click to collapse, and open Settings to customize.",
        "save": "Save",
        "copy_hex": "Copy",
        "picker_title": "Color Picker",
        "language": "Language",
        "search_language": "Type a language name or code...",
        "select_language": "Select Language",
        "profile_create_title": "Create DeskBoxels Profile",
        "profile_create_prompt": "Enter a name for your first profile:",
        "profile_default_name": "Default",
        "profiles_menu": "Profiles",
        "new_profile": "New Profile...",
        "toggle_all_boxes": "Show / Hide All Boxes",
        "shell_add_boxel": "Add Boxel (DeskBoxels)",
        "shell_toggle_boxes": "Show / Hide Boxels (DeskBoxels)",
        "tab_appearance": "Appearance",
        "tab_behavior": "Behavior",
        "tab_general": "General",
        "lbl_box_title": "Box Title:",
        "lbl_title_align": "Title Alignment:",
        "lbl_badge_mode": "Header Badge / Title:",
        "badge_dot": "Color Dot",
        "badge_title": "Box Name",
        "badge_title_counter": "Box Name + Counter",
        "lbl_bg_style": "Background Style:",
        "lbl_bg_color": "Background Color:",
        "lbl_bg_color2": "Gradient Color 2:",
        "lbl_bg_image": "Background Image:",
        "btn_choose_image": "Choose Image...",
        "lbl_opacity": "Opacity:",
        "lbl_border_style": "Border Style:",
        "lbl_border_color": "Border Color:",
        "align_left": "Left Aligned",
        "align_center": "Centered",
        "align_right": "Right Aligned",
        "bg_solid": "Solid Color",
        "bg_gradient": "Smooth Gradient",
        "bg_rainbow": "Rainbow Spectrum",
        "bg_image": "Custom Image",
        "border_solid": "Clean Solid",
        "border_rainbow": "Static Rainbow",
        "border_rotating_rainbow": "Animated Rainbow",
        "cb_move_from_desktop": "Move items out of Desktop",
        "desc_move_from_desktop": "Uncheck to copy into the Box and keep on Desktop.",
        "cb_show_counter": "Show item counter in title",
        "desc_show_counter": "Displays item count next to the box title.",
        "cb_show_search": "Show search bar inside this Box",
        "desc_show_search": "Adds a quick search input.",
        "cb_lock": "Lock position & size",
        "desc_lock": "Prevents moving or resizing.",
        "cb_autohide": "Auto-Hide (Roll-up)",
        "desc_autohide": "Collapses when cursor leaves.",
        "cb_snap": "Snap to Grid",
        "desc_snap": "Snaps to a 20px grid.",
        "cb_eco": "Eco Mode (Ultra-Low CPU/GPU)",
        "desc_eco": "Pauses border animations.",
        "lbl_mirror_folder": "Mirrored Folder:",
        "btn_choose_folder": "Choose Folder...",
        "lbl_removal_dialog": "Confirmation Dialogs:",
        "btn_reset_remove": "Reset 'Don't Ask Again' Choices",
        "msg_reset_remove": "'Don't ask again' choices reset.",
        "lbl_backup": "Backup:",
        "btn_export_config": "Export Config (.json)",
        "lbl_restore": "Restore:",
        "btn_import_config": "Import Config (.json)",
        "lbl_help": "Help:",
        "btn_show_tour": "Show Quick Tour",
        "quick_bar_hint": "Quick Create (Ctrl+Alt+B)",
    }
    TRANSLATIONS = {"en": dict(BASE_EN)}

APP_ROOT_DIR = os.path.join(os.path.expanduser("~"), "Documents", "DeskBoxels")
PROFILES_DIR = os.path.join(APP_ROOT_DIR, "profiles")
META_FILE = os.path.join(APP_ROOT_DIR, "app_meta.json")
LEGACY_CONFIG_FILE = os.path.join(os.path.expanduser("~"), "Documents", "DeskBoxels_Config.json")
IPC_SERVER_NAME = "DeskBoxels_IPC_Channel"
_MUTEX_HANDLE = None

DEFAULT_STYLE_CFG = {
    "bg_mode": "solid",
    "bg_color": "#18181e",
    "bg_color2": "#282644",
    "bg_image": "",
    "opacity": 170,
    "border_mode": "solid",
    "border_color": "#4e4f62",
    "title_align": "left",
    "badge_mode": "title_counter",
}


def sanitize_profile_folder_name(name):
    cleaned = re.sub(r'[\\/:*?"<>|]+', "_", (name or "").strip()).strip(". ")
    return cleaned or "Default"


def _asset_search_dirs():
    dirs = []
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        dirs.append(os.path.join(sys._MEIPASS, "assets"))
        dirs.append(sys._MEIPASS)
    base_dir = os.path.dirname(os.path.abspath(__file__))
    dirs.append(os.path.join(base_dir, "assets"))
    dirs.append(base_dir)
    if getattr(sys, "frozen", False):
        exe_dir = os.path.dirname(os.path.abspath(sys.executable))
        dirs.append(os.path.join(exe_dir, "assets"))
        dirs.append(exe_dir)
    return dirs


def _find_asset_file(candidates):
    for name in candidates:
        for d in _asset_search_dirs():
            p = os.path.join(d, name)
            if os.path.exists(p):
                return p
    return None


def is_windows_light_theme():
    if sys.platform != "win32":
        return False
    try:
        import winreg
        key_path = r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize"
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_READ) as key:
            val, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
            return int(val) == 1
    except Exception:
        return False


def get_lock_icon(locked: bool) -> QIcon:
    use_light_theme = is_windows_light_theme()
    if use_light_theme:
        candidates = (
            ["cadeado_preto_fechado.png", "cadeado_preto_fechado (1).png", "cadeado_preto_fechado_(1).png"]
            if locked
            else ["cadeado_preto_aberto.png", "cadeado_preto_aberto (1).png", "cadeado_preto_aberto_(1).png"]
        )
    else:
        candidates = (
            ["cadeado_branco_fechado.png", "cadeado_branco_fechado (1).png", "cadeado_branco_fechado_(1).png"]
            if locked
            else ["cadeado_branco_aberto.png", "cadeado_branco_aberto (1).png", "cadeado_branco_aberto_(1).png"]
        )

    img_path = _find_asset_file(candidates)
    print("PROCURANDO:", candidates, "-> ENCONTROU:", img_path)
    if not img_path:
        return QIcon()

    pm = QPixmap(img_path)
    if pm.isNull():
        return QIcon()

    crop_w = max(1, int(pm.width() * 0.36))
    crop_h = max(1, int(pm.height() * 0.36))
    crop_x = max(0, (pm.width() - crop_w) // 2)
    crop_y = max(0, (pm.height() - crop_h) // 2)
    cropped = pm.copy(QRect(crop_x, crop_y, crop_w, crop_h))
    return QIcon(cropped)


def get_app_icon():
    for name in ("icon.ico", "icon.png"):
        p = _find_asset_file([name])
        if p:
            ico = QIcon(p)
            if not ico.isNull():
                return ico
    return QIcon()


def get_launch_command_prefix():
    if getattr(sys, "frozen", False):
        return f'"{os.path.abspath(sys.executable)}"'
    script_path = os.path.abspath(sys.argv[0])
    return f'"{sys.executable}" "{script_path}"'


def send_ipc_command(cmd):
    sock = QLocalSocket()
    sock.connectToServer(IPC_SERVER_NAME)
    if sock.waitForConnected(400):
        sock.write(cmd.encode("utf-8"))
        sock.flush()
        sock.waitForBytesWritten(300)
        sock.disconnectFromServer()
        return True
    return False


def acquire_single_instance_mutex():
    global _MUTEX_HANDLE
    if sys.platform != "win32":
        return True
    try:
        kernel32 = ctypes.windll.kernel32
        handle = kernel32.CreateMutexW(None, False, "Local\\DeskBoxels_SingleInstance_Mutex")
        if not handle:
            return True
        if kernel32.GetLastError() == 183:
            kernel32.CloseHandle(handle)
            return False
        _MUTEX_HANDLE = handle
        return True
    except Exception:
        return True


def get_desktop_dir():
    return os.path.join(os.path.expanduser("~"), "Desktop")


def unique_dest_path(folder, filename):
    dest = os.path.join(folder, filename)
    if not os.path.exists(dest):
        return dest
    stem, ext = os.path.splitext(filename)
    idx = 1
    while True:
        candidate = os.path.join(folder, f"{stem} ({idx}){ext}")
        if not os.path.exists(candidate):
            return candidate
        idx += 1


def copy_or_move_path(src_path, dest_path, move=True):
    if move:
        shutil.move(src_path, dest_path)
    else:
        if os.path.isdir(src_path):
            shutil.copytree(src_path, dest_path, dirs_exist_ok=False)
        else:
            shutil.copy2(src_path, dest_path)


def send_to_windows_recycle_bin(path):
    norm = os.path.normpath(path)
    if sys.platform == "win32":
        try:
            if os.path.isdir(norm):
                ps_cmd = (
                    "Add-Type -AssemblyName Microsoft.VisualBasic; "
                    f"[Microsoft.VisualBasic.FileIO.FileSystem]::DeleteDirectory('{norm}', "
                    "'OnlyErrorDialogs', 'SendToRecycleBin')"
                )
            else:
                ps_cmd = (
                    "Add-Type -AssemblyName Microsoft.VisualBasic; "
                    f"[Microsoft.VisualBasic.FileIO.FileSystem]::DeleteFile('{norm}', "
                    "'OnlyErrorDialogs', 'SendToRecycleBin')"
                )
            subprocess.run(
                ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps_cmd],
                check=True,
                creationflags=subprocess.CREATE_NO_WINDOW,
            )
            return True
        except Exception:
            return False
    return False


def list_windows_recycle_bin_items():
    if sys.platform != "win32":
        return []
    try:
        ps_cmd = (
            "$shell = New-Object -ComObject Shell.Application; "
            "$rb = $shell.NameSpace(10); "
            "$rb.Items() | ForEach-Object { "
            "$orig = $_.ExtendedProperty('System.Recycle.TargetPath'); "
            "if (-not $orig) { $orig = $_.Path }; "
            "\"$($_.Name)`t$orig\" "
            "}"
        )
        res = subprocess.run(
            ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps_cmd],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=6,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        items = []
        for line in (res.stdout or "").splitlines():
            if not line.strip():
                continue
            parts = line.split("\t", 1)
            name = parts[0].strip()
            orig = parts[1].strip() if len(parts) > 1 else name
            if name:
                items.append((name, orig))
        return items
    except Exception:
        return []


def open_windows_recycle_bin():
    if sys.platform == "win32":
        try:
            os.startfile("shell:RecycleBinFolder")
        except Exception:
            pass


def ensure_windows_integration(lang="en"):
    if sys.platform != "win32":
        return
    try:
        import winreg

        prefix = get_launch_command_prefix()
        run_key = r"Software\Microsoft\Windows\CurrentVersion\Run"
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, run_key, 0, winreg.KEY_SET_VALUE) as key:
            winreg.SetValueEx(key, "DeskBoxels", 0, winreg.REG_SZ, prefix)

        shell_base = r"Software\Classes\Directory\Background\shell"
        add_key = rf"{shell_base}\DeskBoxelsAdd"
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, add_key) as k:
            winreg.SetValueEx(k, "", 0, winreg.REG_SZ, get_tr(lang, "shell_add_boxel"))
            if getattr(sys, "frozen", False):
                winreg.SetValueEx(k, "Icon", 0, winreg.REG_SZ, os.path.abspath(sys.executable))
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, rf"{add_key}\command") as kc:
            winreg.SetValueEx(kc, "", 0, winreg.REG_SZ, f"{prefix} --new-box")

        toggle_key = rf"{shell_base}\DeskBoxelsToggle"
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, toggle_key) as kt:
            winreg.SetValueEx(kt, "", 0, winreg.REG_SZ, get_tr(lang, "shell_toggle_boxes"))
            if getattr(sys, "frozen", False):
                winreg.SetValueEx(kt, "Icon", 0, winreg.REG_SZ, os.path.abspath(sys.executable))
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, rf"{toggle_key}\command") as ktc:
            winreg.SetValueEx(ktc, "", 0, winreg.REG_SZ, f"{prefix} --toggle-boxes")
    except Exception:
        pass


def get_tr(lang_code, key):
    lang_dict = TRANSLATIONS.get(lang_code, BASE_EN)
    return lang_dict.get(key, BASE_EN.get(key, key))


def load_meta():
    os.makedirs(PROFILES_DIR, exist_ok=True)
    if os.path.exists(META_FILE):
        try:
            with open(META_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    return data
        except Exception:
            pass
    return {"active_profile": None, "language": "en"}


def save_meta(meta):
    os.makedirs(PROFILES_DIR, exist_ok=True)
    with open(META_FILE, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2, ensure_ascii=False)


def list_profiles():
    os.makedirs(PROFILES_DIR, exist_ok=True)
    profiles = []
    for entry in sorted(os.listdir(PROFILES_DIR)):
        p_dir = os.path.join(PROFILES_DIR, entry)
        cfg_path = os.path.join(p_dir, "config.json")
        if os.path.isdir(p_dir) and os.path.exists(cfg_path):
            try:
                with open(cfg_path, "r", encoding="utf-8") as f:
                    d = json.load(f)
                profiles.append((entry, d.get("profile_name", entry)))
            except Exception:
                profiles.append((entry, entry))
    return profiles


def default_profile_config(profile_name, lang="en"):
    return {
        "profile_name": profile_name,
        "language": lang,
        "show_counter": True,
        "move_from_desktop": True,
        "always_remove_mode": None,
        "always_delete_box": False,
        "snap_grid": False,
        "eco_mode": False,
        "tour_shown": False,
        "last_style_cfg": dict(DEFAULT_STYLE_CFG),
        "last_show_search": False,
        "boxes": [],
    }


def create_profile_on_disk(profile_name, lang="en", initial_boxes=None):
    folder = sanitize_profile_folder_name(profile_name)
    p_dir = os.path.join(PROFILES_DIR, folder)
    base_folder = folder
    idx = 1
    while os.path.exists(os.path.join(PROFILES_DIR, folder, "config.json")):
        folder = f"{base_folder}_{idx}"
        p_dir = os.path.join(PROFILES_DIR, folder)
        idx += 1
    os.makedirs(os.path.join(p_dir, "items"), exist_ok=True)
    cfg = default_profile_config(profile_name.strip() or folder, lang=lang)
    if initial_boxes is not None:
        cfg["boxes"] = initial_boxes
    cfg_path = os.path.join(p_dir, "config.json")
    with open(cfg_path, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2, ensure_ascii=False)
    return folder, cfg_path


def load_profile_config(cfg_path):
    if os.path.exists(cfg_path):
        try:
            with open(cfg_path, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    return data
        except Exception:
            pass
    return default_profile_config("Default")


def save_profile_config(cfg_path, cfg):
    os.makedirs(os.path.dirname(cfg_path), exist_ok=True)
    with open(cfg_path, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2, ensure_ascii=False)


class LanguageSearchDialog(QDialog):
    def __init__(self, parent, current_lang="en"):
        super().__init__(parent)
        self.selected_lang = current_lang
        self.setWindowTitle(f"{get_tr(current_lang, 'select_language')} ({len(TRANSLATIONS)})")
        self.setMinimumSize(380, 420)
        self.setStyleSheet("""
            QDialog { background-color: #1b1c22; color: white; font-family: "Segoe UI"; }
            QLineEdit {
                background: #272934; color: white; border: 1px solid #404354;
                border-radius: 6px; padding: 7px 10px; font-size: 12px;
            }
            QListWidget {
                background: #22242d; color: white; border: 1px solid #353745;
                border-radius: 6px; font-size: 12px;
            }
            QListWidget::item { padding: 6px 8px; }
            QListWidget::item:selected { background: #3a7bd5; color: white; }
            QPushButton {
                background: #2d303c; color: white; border: 1px solid #46495c;
                border-radius: 6px; padding: 6px 14px;
            }
            QPushButton:hover { background: #3a7bd5; border-color: #3a7bd5; }
        """)

        layout = QVBoxLayout(self)
        self.search_box = QLineEdit()
        self.search_box.setPlaceholderText(get_tr(current_lang, "search_language"))
        self.search_box.textChanged.connect(self._populate)
        layout.addWidget(self.search_box)

        self.lang_list = QListWidget()
        self.lang_list.itemDoubleClicked.connect(self._confirm_selection)
        layout.addWidget(self.lang_list)

        btns = QHBoxLayout()
        btn_ok = QPushButton(get_tr(current_lang, "save"))
        btn_cancel = QPushButton(get_tr(current_lang, "cancel"))
        btn_ok.clicked.connect(self._confirm_selection)
        btn_cancel.clicked.connect(self.reject)
        btns.addStretch()
        btns.addWidget(btn_ok)
        btns.addWidget(btn_cancel)
        layout.addLayout(btns)

        self._populate("")

    def _populate(self, query):
        q = query.strip().lower()
        self.lang_list.clear()
        for code, data in TRANSLATIONS.items():
            label = data.get("name", code)
            display = f"{label} ({code})"
            if not q or q in label.lower() or q in code.lower():
                item = QListWidgetItem(display)
                item.setData(Qt.ItemDataRole.UserRole, code)
                self.lang_list.addItem(item)
                if code == self.selected_lang:
                    self.lang_list.setCurrentItem(item)

    def _confirm_selection(self):
        cur = self.lang_list.currentItem()
        if cur:
            self.selected_lang = cur.data(Qt.ItemDataRole.UserRole)
            self.accept()


class SatValSquare(QWidget):
    def __init__(self, picker):
        super().__init__()
        self.picker = picker
        self.setMinimumSize(220, 160)
        self.hue = 0.12
        self.sat = 0.99
        self.val = 0.99

    def paintEvent(self, event):
        painter = QPainter(self)
        rect = self.rect()
        painter.fillRect(rect, QColor.fromHsvF(self.hue, 1.0, 1.0))

        grad_w = QLinearGradient(0, 0, rect.width(), 0)
        grad_w.setColorAt(0, QColor(255, 255, 255, 255))
        grad_w.setColorAt(1, QColor(255, 255, 255, 0))
        painter.fillRect(rect, grad_w)

        grad_b = QLinearGradient(0, 0, 0, rect.height())
        grad_b.setColorAt(0, QColor(0, 0, 0, 0))
        grad_b.setColorAt(1, QColor(0, 0, 0, 255))
        painter.fillRect(rect, grad_b)

        x = int(self.sat * rect.width())
        y = int((1.0 - self.val) * rect.height())
        painter.setPen(QPen(Qt.GlobalColor.white, 2))
        painter.drawEllipse(QPoint(x, y), 7, 7)

    def _pick(self, pos):
        self.sat = max(0.0, min(1.0, pos.x() / max(1, self.width())))
        self.val = max(0.0, min(1.0, 1.0 - pos.y() / max(1, self.height())))
        self.update()
        self.picker.sync_from_hsv()

    def mousePressEvent(self, event):
        self._pick(event.position())

    def mouseMoveEvent(self, event):
        if event.buttons() & Qt.MouseButton.LeftButton:
            self._pick(event.position())


class RainbowHueBar(QWidget):
    def __init__(self, picker, initial_hue=0.12):
        super().__init__()
        self.picker = picker
        self.hue = max(0.0, min(1.0, initial_hue))
        self.setFixedHeight(22)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def set_hue(self, hue_val):
        self.hue = max(0.0, min(1.0, hue_val))
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = QRectF(self.rect()).adjusted(1, 2, -1, -2)
        path = QPainterPath()
        path.addRoundedRect(rect, 6, 6)

        grad = QLinearGradient(rect.left(), 0, rect.right(), 0)
        for pos, hex_c in [
            (0.00, "#ff0000"),
            (0.17, "#ffff00"),
            (0.33, "#00ff00"),
            (0.50, "#00ffff"),
            (0.67, "#0000ff"),
            (0.83, "#ff00ff"),
            (1.00, "#ff0000"),
        ]:
            grad.setColorAt(pos, QColor(hex_c))

        painter.fillPath(path, grad)
        painter.setPen(QPen(QColor(255, 255, 255, 80), 1))
        painter.drawRoundedRect(rect, 6, 6)

        hx = rect.left() + self.hue * rect.width()
        marker_color = QColor.fromHsvF(self.hue, 1.0, 1.0)
        painter.setPen(QPen(Qt.GlobalColor.white, 2.5))
        painter.setBrush(marker_color)
        painter.drawRoundedRect(QRectF(hx - 5, rect.top() - 1, 10, rect.height() + 2), 3, 3)

    def _pick_hue(self, x_pos):
        w = max(1.0, float(self.width()))
        self.hue = max(0.0, min(1.0, x_pos / w))
        self.update()
        self.picker.on_hue_bar_changed(self.hue)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._pick_hue(event.position().x())

    def mouseMoveEvent(self, event):
        if event.buttons() & Qt.MouseButton.LeftButton:
            self._pick_hue(event.position().x())


class RichColorPickerDialog(QDialog):
    def __init__(self, parent, initial_hex="#fcba03", title="Color Picker", copy_text="Copy"):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setStyleSheet("""
            QDialog { background-color: #1c1d22; color: white; }
            QLabel { color: #d6d8e0; font-family: "Segoe UI"; font-size: 11px; }
            QLineEdit { background: #262830; color: white; border: 1px solid #3c3f4c; border-radius: 6px; padding: 5px; }
            QPushButton { background: #2d303a; color: white; border: 1px solid #444757; border-radius: 6px; padding: 6px 12px; }
            QPushButton:hover { background: #3a7bd5; border-color: #3a7bd5; }
        """)
        c = QColor(initial_hex)
        if not c.isValid():
            c = QColor("#fcba03")
        self.selected_color = c

        layout = QVBoxLayout(self)
        top = QHBoxLayout()
        self.preview = QLabel()
        self.preview.setFixedSize(80, 160)
        top.addWidget(self.preview)

        self.sv = SatValSquare(self)
        h, s, v, _ = c.getHsvF()
        init_h = max(0.0, h)
        self.sv.hue, self.sv.sat, self.sv.val = init_h, s, v
        top.addWidget(self.sv)
        layout.addLayout(top)

        self.hue_bar = RainbowHueBar(self, init_h)
        layout.addWidget(self.hue_bar)

        hx_row = QHBoxLayout()
        self.hex_edit = QLineEdit()
        self.hex_edit.editingFinished.connect(self._on_hex)
        copy_btn = QPushButton(copy_text)
        copy_btn.clicked.connect(lambda: QApplication.clipboard().setText(self.hex_edit.text()))
        hx_row.addWidget(QLabel("HEX:"))
        hx_row.addWidget(self.hex_edit)
        hx_row.addWidget(copy_btn)
        layout.addLayout(hx_row)

        self.vals_lbl = QLabel()
        layout.addWidget(self.vals_lbl)

        btns = QHBoxLayout()
        ok = QPushButton("OK")
        cancel = QPushButton("Cancel")
        ok.clicked.connect(self.accept)
        cancel.clicked.connect(self.reject)
        btns.addStretch()
        btns.addWidget(ok)
        btns.addWidget(cancel)
        layout.addLayout(btns)
        self.sync_from_hsv()

    def on_hue_bar_changed(self, hue_f):
        self.sv.hue = hue_f
        self.sv.update()
        self.sync_from_hsv()

    def _on_hex(self):
        c = QColor(self.hex_edit.text().strip())
        if c.isValid():
            h, s, v, _ = c.getHsvF()
            init_h = max(0.0, h)
            self.sv.hue, self.sv.sat, self.sv.val = init_h, s, v
            self.hue_bar.set_hue(init_h)
            self.sv.update()
            self.sync_from_hsv()

    def sync_from_hsv(self):
        c = QColor.fromHsvF(self.sv.hue, self.sv.sat, self.sv.val)
        self.selected_color = c
        self.hue_bar.set_hue(self.sv.hue)
        self.preview.setStyleSheet(f"background-color: {c.name()}; border-radius: 6px;")
        self.hex_edit.setText(c.name())
        r, g, b = c.red(), c.green(), c.blue()
        k = 1 - max(r / 255, g / 255, b / 255)
        cy = (1 - r / 255 - k) / (1 - k) if k < 1 else 0
        mg = (1 - g / 255 - k) / (1 - k) if k < 1 else 0
        yw = (1 - b / 255 - k) / (1 - k) if k < 1 else 0
        h, s, v, _ = c.getHsv()
        hl, ls, ll = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
        self.vals_lbl.setText(
            f"RGB: {r}, {g}, {b}  |  CMYK: {int(cy*100)}%, {int(mg*100)}%, {int(yw*100)}%, {int(k*100)}%\n"
            f"HSV: {max(0,h)}°, {int(s/2.55)}%, {int(v/2.55)}%  |  HSL: {int(hl*360)}°, {int(ll*100)}%, {int(ls*100)}%"
        )


class SettingsDialog(QDialog):
    def __init__(self, box):
        super().__init__(box)
        self.box = box
        self.mgr = box.app_manager
        self.cfg = dict(box.style_cfg)
        self.temp_lang = self.mgr.lang
        self.temp_mirror = box.mirrored_folder or ""
        self.setMinimumSize(480, 470)
        self.setStyleSheet("""
            QDialog { background-color: #1b1c22; color: white; font-family: "Segoe UI"; }
            QTabWidget::pane { border: 1px solid #353745; border-radius: 8px; padding: 10px; }
            QTabBar::tab {
                background: #252730; color: #c8cbd8; padding: 8px 16px;
                border-top-left-radius: 6px; border-top-right-radius: 6px; margin-right: 4px;
            }
            QTabBar::tab:selected { background: #3a7bd5; color: white; }
            QLabel { color: #e2e4ee; font-size: 12px; }
            QLabel#desc { color: #969ab0; font-size: 11px; margin-bottom: 6px; }
            QCheckBox { color: #e8eaf2; font-size: 12px; }
            QLineEdit, QComboBox {
                background: #272934; color: white; border: 1px solid #404354;
                border-radius: 6px; padding: 5px;
            }
            QPushButton {
                background: #2d303c; color: white; border: 1px solid #46495c;
                border-radius: 6px; padding: 6px 14px;
            }
            QPushButton:hover { background: #3a7bd5; border-color: #3a7bd5; }
        """)

        main = QVBoxLayout(self)
        self.tabs = QTabWidget()

        self.t_app = QWidget()
        self.f_app = QFormLayout(self.t_app)

        self.title_edit = QLineEdit(box.raw_title or "")
        self.lbl_box_title = QLabel()
        self.f_app.addRow(self.lbl_box_title, self.title_edit)

        self.align_combo = QComboBox()
        self.lbl_title_align = QLabel()
        self.f_app.addRow(self.lbl_title_align, self.align_combo)

        self.badge_combo = QComboBox()
        self.lbl_badge_mode = QLabel()
        self.f_app.addRow(self.lbl_badge_mode, self.badge_combo)

        self.bg_mode = QComboBox()
        self.lbl_bg_style = QLabel()
        self.f_app.addRow(self.lbl_bg_style, self.bg_mode)

        self.b_c1 = QPushButton(self.cfg.get("bg_color", "#18181e"))
        self.b_c1.clicked.connect(lambda: self._pick("bg_color", self.b_c1))
        self.lbl_bg_color = QLabel()
        self.f_app.addRow(self.lbl_bg_color, self.b_c1)

        self.b_c2 = QPushButton(self.cfg.get("bg_color2", "#282644"))
        self.b_c2.clicked.connect(lambda: self._pick("bg_color2", self.b_c2))
        self.lbl_bg_color2 = QLabel()
        self.f_app.addRow(self.lbl_bg_color2, self.b_c2)

        self.b_img = QPushButton()
        self.b_img.clicked.connect(self._pick_img)
        self.lbl_bg_image = QLabel()
        self.f_app.addRow(self.lbl_bg_image, self.b_img)

        self.opacity_slider = QSlider(Qt.Orientation.Horizontal)
        self.opacity_slider.setRange(25, 255)
        self.opacity_slider.setValue(int(self.cfg.get("opacity", 170)))
        self.lbl_opacity = QLabel()
        self.f_app.addRow(self.lbl_opacity, self.opacity_slider)

        self.border_mode = QComboBox()
        self.lbl_border_style = QLabel()
        self.f_app.addRow(self.lbl_border_style, self.border_mode)

        self.b_bc = QPushButton(self.cfg.get("border_color", "#4e4f62"))
        self.b_bc.clicked.connect(lambda: self._pick("border_color", self.b_bc))
        self.lbl_border_color = QLabel()
        self.f_app.addRow(self.lbl_border_color, self.b_bc)

        self.tabs.addTab(self.t_app, "")

        self.t_beh = QWidget()
        v_beh = QVBoxLayout(self.t_beh)

        def make_opt():
            cb = QCheckBox()
            v_beh.addWidget(cb)
            lbl = QLabel()
            lbl.setObjectName("desc")
            lbl.setWordWrap(True)
            v_beh.addWidget(lbl)
            return cb, lbl

        self.cb_move_desktop, self.desc_move_desktop = make_opt()
        self.cb_move_desktop.setChecked(self.mgr.move_from_desktop)

        self.cb_counter, self.desc_counter = make_opt()
        self.cb_counter.setChecked(self.mgr.show_counter)

        self.cb_search, self.desc_search = make_opt()
        self.cb_search.setChecked(box.show_search)

        self.cb_lock, self.desc_lock = make_opt()
        self.cb_lock.setChecked(box.is_locked)

        self.cb_autohide, self.desc_autohide = make_opt()
        self.cb_autohide.setChecked(box.auto_hide)

        self.cb_snap, self.desc_snap = make_opt()
        self.cb_snap.setChecked(self.mgr.snap_grid)

        self.cb_eco, self.desc_eco = make_opt()
        self.cb_eco.setChecked(self.mgr.eco_mode)

        mirror_row = QHBoxLayout()
        self.lbl_mirror = QLabel()
        self.btn_mirror = QPushButton()
        self.btn_mirror.clicked.connect(self._pick_mirror_folder)
        mirror_row.addWidget(self.lbl_mirror)
        mirror_row.addWidget(self.btn_mirror, 1)
        v_beh.addLayout(mirror_row)

        v_beh.addStretch()
        self.tabs.addTab(self.t_beh, "")

        self.t_gen = QWidget()
        self.f_gen = QFormLayout(self.t_gen)

        self.lbl_lang_row = QLabel()
        self.btn_lang = QPushButton()
        self.btn_lang.clicked.connect(self._open_lang_picker)
        self.f_gen.addRow(self.lbl_lang_row, self.btn_lang)

        self.lbl_reset_row = QLabel()
        self.btn_reset_ask = QPushButton()
        self.btn_reset_ask.clicked.connect(self._reset_remove_mode)
        self.f_gen.addRow(self.lbl_reset_row, self.btn_reset_ask)

        self.lbl_exp_row = QLabel()
        self.btn_exp = QPushButton()
        self.btn_exp.clicked.connect(self.mgr.export_config)
        self.f_gen.addRow(self.lbl_exp_row, self.btn_exp)

        self.lbl_imp_row = QLabel()
        self.btn_imp = QPushButton()
        self.btn_imp.clicked.connect(self.mgr.import_config)
        self.f_gen.addRow(self.lbl_imp_row, self.btn_imp)

        self.lbl_tour_row = QLabel()
        self.btn_tour = QPushButton()
        self.btn_tour.clicked.connect(lambda: self.mgr.show_tour(self.temp_lang))
        self.f_gen.addRow(self.lbl_tour_row, self.btn_tour)

        self.tabs.addTab(self.t_gen, "")
        main.addWidget(self.tabs)

        btns = QHBoxLayout()
        self.btn_save = QPushButton()
        self.btn_cancel = QPushButton()
        self.btn_save.clicked.connect(self.accept)
        self.btn_cancel.clicked.connect(self.reject)
        btns.addStretch()
        btns.addWidget(self.btn_save)
        btns.addWidget(self.btn_cancel)
        main.addLayout(btns)

        self._rebuild_combos()
        self._apply_texts()

    def _rebuild_combos(self):
        cur_align = self.align_combo.currentData() if self.align_combo.count() else self.cfg.get("title_align", "left")
        cur_badge = self.badge_combo.currentData() if self.badge_combo.count() else self.cfg.get("badge_mode", "title_counter")
        cur_bg = self.bg_mode.currentData() if self.bg_mode.count() else self.cfg.get("bg_mode", "solid")
        cur_bm = self.border_mode.currentData() if self.border_mode.count() else self.cfg.get("border_mode", "solid")

        self.align_combo.clear()
        for key, val in [("align_left", "left"), ("align_center", "center"), ("align_right", "right")]:
            self.align_combo.addItem(get_tr(self.temp_lang, key), val)
        self.align_combo.setCurrentIndex(max(0, self.align_combo.findData(cur_align)))

        self.badge_combo.clear()
        for key, val in [("badge_dot", "dot"), ("badge_title", "title"), ("badge_title_counter", "title_counter")]:
            self.badge_combo.addItem(get_tr(self.temp_lang, key), val)
        self.badge_combo.setCurrentIndex(max(0, self.badge_combo.findData(cur_badge)))

        self.bg_mode.clear()
        for key, val in [("bg_solid", "solid"), ("bg_gradient", "gradient"), ("bg_rainbow", "rainbow"), ("bg_image", "image")]:
            self.bg_mode.addItem(get_tr(self.temp_lang, key), val)
        self.bg_mode.setCurrentIndex(max(0, self.bg_mode.findData(cur_bg)))

        self.border_mode.clear()
        for key, val in [("border_solid", "solid"), ("border_rainbow", "rainbow"), ("border_rotating_rainbow", "rotating_rainbow")]:
            self.border_mode.addItem(get_tr(self.temp_lang, key), val)
        self.border_mode.setCurrentIndex(max(0, self.border_mode.findData(cur_bm)))

    def _apply_texts(self):
        lang = self.temp_lang
        self.setWindowTitle(f"DeskBoxels — {get_tr(lang, 'settings')}")
        self.tabs.setTabText(0, get_tr(lang, "tab_appearance"))
        self.tabs.setTabText(1, get_tr(lang, "tab_behavior"))
        self.tabs.setTabText(2, get_tr(lang, "tab_general"))

        self.lbl_box_title.setText(get_tr(lang, "lbl_box_title"))
        self.lbl_title_align.setText(get_tr(lang, "lbl_title_align"))
        self.lbl_badge_mode.setText(get_tr(lang, "lbl_badge_mode"))
        self.lbl_bg_style.setText(get_tr(lang, "lbl_bg_style"))
        self.lbl_bg_color.setText(get_tr(lang, "lbl_bg_color"))
        self.lbl_bg_color2.setText(get_tr(lang, "lbl_bg_color2"))
        self.lbl_bg_image.setText(get_tr(lang, "lbl_bg_image"))
        self.b_img.setText(get_tr(lang, "btn_choose_image"))
        self.lbl_opacity.setText(get_tr(lang, "lbl_opacity"))
        self.lbl_border_style.setText(get_tr(lang, "lbl_border_style"))
        self.lbl_border_color.setText(get_tr(lang, "lbl_border_color"))

        self.cb_move_desktop.setText(get_tr(lang, "cb_move_from_desktop"))
        self.desc_move_desktop.setText(get_tr(lang, "desc_move_from_desktop"))
        self.cb_counter.setText(get_tr(lang, "cb_show_counter"))
        self.desc_counter.setText(get_tr(lang, "desc_show_counter"))
        self.cb_search.setText(get_tr(lang, "cb_show_search"))
        self.desc_search.setText(get_tr(lang, "desc_show_search"))
        self.cb_lock.setText(get_tr(lang, "cb_lock"))
        self.desc_lock.setText(get_tr(lang, "desc_lock"))
        self.cb_autohide.setText(get_tr(lang, "cb_autohide"))
        self.desc_autohide.setText(get_tr(lang, "desc_autohide"))
        self.cb_snap.setText(get_tr(lang, "cb_snap"))
        self.desc_snap.setText(get_tr(lang, "desc_snap"))
        self.cb_eco.setText(get_tr(lang, "cb_eco"))
        self.desc_eco.setText(get_tr(lang, "desc_eco"))

        self.lbl_mirror.setText(get_tr(lang, "lbl_mirror_folder"))
        self.btn_mirror.setText(self.temp_mirror or get_tr(lang, "btn_choose_folder"))

        lang_name = TRANSLATIONS.get(lang, BASE_EN).get("name", lang)
        self.lbl_lang_row.setText(f"{get_tr(lang, 'language')}:")
        self.btn_lang.setText(f"{lang_name} ({lang})")

        self.lbl_reset_row.setText(get_tr(lang, "lbl_removal_dialog"))
        self.btn_reset_ask.setText(get_tr(lang, "btn_reset_remove"))
        self.lbl_exp_row.setText(get_tr(lang, "lbl_backup"))
        self.btn_exp.setText(get_tr(lang, "btn_export_config"))
        self.lbl_imp_row.setText(get_tr(lang, "lbl_restore"))
        self.btn_imp.setText(get_tr(lang, "btn_import_config"))
        self.lbl_tour_row.setText(get_tr(lang, "lbl_help"))
        self.btn_tour.setText(get_tr(lang, "btn_show_tour"))

        self.btn_save.setText(get_tr(lang, "save"))
        self.btn_cancel.setText(get_tr(lang, "cancel"))
        self._rebuild_combos()

    def _open_lang_picker(self):
        dlg = LanguageSearchDialog(self, self.temp_lang)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            self.temp_lang = dlg.selected_lang
            self._apply_texts()

    def _pick(self, key, btn):
        dlg = RichColorPickerDialog(
            self,
            self.cfg.get(key, "#fcba03"),
            get_tr(self.temp_lang, "picker_title"),
            get_tr(self.temp_lang, "copy_hex"),
        )
        if dlg.exec() == QDialog.DialogCode.Accepted:
            hx = dlg.selected_color.name()
            self.cfg[key] = hx
            btn.setText(hx)

    def _pick_img(self):
        path, _ = QFileDialog.getOpenFileName(
            self, get_tr(self.temp_lang, "btn_choose_image"), "", "Images (*.png *.jpg *.jpeg *.webp *.bmp)"
        )
        if path:
            self.cfg["bg_image"] = path
            idx = self.bg_mode.findData("image")
            if idx >= 0:
                self.bg_mode.setCurrentIndex(idx)

    def _pick_mirror_folder(self):
        folder = QFileDialog.getExistingDirectory(self, get_tr(self.temp_lang, "btn_choose_folder"), self.temp_mirror)
        if folder:
            self.temp_mirror = folder
            self.btn_mirror.setText(folder)

    def _reset_remove_mode(self):
        self.mgr.always_remove_mode = None
        self.mgr.always_delete_box = False
        self.mgr.save_state()
        QMessageBox.information(self, "DeskBoxels", get_tr(self.temp_lang, "msg_reset_remove"))

    def apply_changes(self):
        self.box.raw_title = self.title_edit.text().strip() or None
        self.cfg["title_align"] = self.align_combo.currentData() or "left"
        self.cfg["badge_mode"] = self.badge_combo.currentData() or "title_counter"
        self.cfg["bg_mode"] = self.bg_mode.currentData() or "solid"
        self.cfg["opacity"] = self.opacity_slider.value()
        self.cfg["border_mode"] = self.border_mode.currentData() or "solid"
        self.box.style_cfg = dict(self.cfg)
        self.box.show_search = self.cb_search.isChecked()
        self.box.is_locked = self.cb_lock.isChecked()
        self.box.auto_hide = self.cb_autohide.isChecked()
        self.box.mirrored_folder = self.temp_mirror or None
        self.box.load_bg_pixmap()

        self.mgr.last_style_cfg = dict(self.cfg)
        self.mgr.last_show_search = self.box.show_search

        self.mgr.move_from_desktop = self.cb_move_desktop.isChecked()
        self.mgr.show_counter = self.cb_counter.isChecked()
        self.mgr.snap_grid = self.cb_snap.isChecked()
        self.mgr.eco_mode = self.cb_eco.isChecked()
        self.mgr.lang = self.temp_lang
        ensure_windows_integration(self.mgr.lang)

        for b in self.mgr.boxes:
            b.reload_items()
            b.refresh_ui()
            b.update()
        self.mgr.refresh_tray_menu()
        self.mgr.save_state()


class RemoveChoiceDialog(QDialog):
    def __init__(self, parent_box, item_name):
        super().__init__(parent_box)
        self.parent_box = parent_box
        self.chosen_mode = None
        self.setWindowTitle(parent_box.tr("remove_dialog_title"))
        self.setStyleSheet("""
            QDialog { background-color: #1e1e24; color: white; font-family: "Segoe UI"; }
            QLabel { color: white; font-size: 12px; }
            QCheckBox { color: #d0d0dc; font-size: 11px; }
            QPushButton { background: #2e2e38; color: white; border: 1px solid #454554; border-radius: 6px; padding: 7px 14px; }
            QPushButton:hover { background: #3a7bd5; border-color: #3a7bd5; }
        """)
        layout = QVBoxLayout(self)
        msg = QLabel(parent_box.tr("remove_dialog_msg").format(name=item_name))
        msg.setWordWrap(True)
        layout.addWidget(msg)

        self.dont_ask_cb = QCheckBox(parent_box.tr("dont_ask_again"))
        layout.addWidget(self.dont_ask_cb)

        btns = QHBoxLayout()
        b_desk = QPushButton(parent_box.tr("move_desktop"))
        b_rem = QPushButton(parent_box.tr("remove_only"))
        b_can = QPushButton(parent_box.tr("cancel"))
        b_desk.clicked.connect(lambda: self._pick("desktop"))
        b_rem.clicked.connect(lambda: self._pick("remove_only"))
        b_can.clicked.connect(self.reject)
        btns.addWidget(b_desk)
        btns.addWidget(b_rem)
        btns.addWidget(b_can)
        layout.addLayout(btns)

    def _pick(self, mode):
        name = self.parent_box.pending_remove_name
        txt = (
            self.parent_box.tr("confirm_desktop").format(name=name)
            if mode == "desktop"
            else self.parent_box.tr("confirm_remove_only").format(name=name)
        )
        ans = QMessageBox.question(
            self,
            self.parent_box.tr("confirm_title"),
            txt,
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.Yes,
        )
        if ans == QMessageBox.StandardButton.Yes:
            self.chosen_mode = mode
            if self.dont_ask_cb.isChecked():
                self.parent_box.app_manager.always_remove_mode = mode
                self.parent_box.app_manager.save_state()
            self.accept()


class DeleteBoxDialog(QDialog):
    def __init__(self, parent_box, title_text):
        super().__init__(parent_box)
        self.setWindowTitle(parent_box.tr("delete_box"))
        self.setStyleSheet("""
            QDialog { background-color: #1e1e24; color: white; font-family: "Segoe UI"; }
            QLabel { color: white; font-size: 12px; }
            QCheckBox { color: #d0d0dc; font-size: 11px; }
            QPushButton { background: #2e2e38; color: white; border: 1px solid #454554; border-radius: 6px; padding: 6px 14px; }
            QPushButton#danger:hover { background: #c0392b; border-color: #c0392b; }
            QPushButton:hover { background: #3a7bd5; border-color: #3a7bd5; }
        """)
        layout = QVBoxLayout(self)
        msg = QLabel(parent_box.tr("confirm_delete_box").format(title=title_text))
        msg.setWordWrap(True)
        layout.addWidget(msg)

        self.dont_ask_cb = QCheckBox(parent_box.tr("dont_ask_delete_box"))
        layout.addWidget(self.dont_ask_cb)

        btns = QHBoxLayout()
        btn_yes = QPushButton(parent_box.tr("delete_box"))
        btn_yes.setObjectName("danger")
        btn_no = QPushButton(parent_box.tr("cancel"))
        btn_yes.clicked.connect(self.accept)
        btn_no.clicked.connect(self.reject)
        btns.addStretch()
        btns.addWidget(btn_yes)
        btns.addWidget(btn_no)
        layout.addLayout(btns)


class DropListWidget(QListWidget):
    def __init__(self, parent_box):
        super().__init__(parent_box)
        self.parent_box = parent_box
        self.setAcceptDrops(True)
        self.viewport().setAcceptDrops(True)
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self.on_item_menu)
        self.itemDoubleClicked.connect(self.open_item)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.setDropAction(Qt.DropAction.MoveAction)
            event.acceptProposedAction()
        else:
            event.ignore()

    def dragMoveEvent(self, event):
        if event.mimeData().hasUrls():
            event.setDropAction(Qt.DropAction.MoveAction)
            event.acceptProposedAction()
        else:
            event.ignore()

    def dropEvent(self, event):
        if event.mimeData().hasUrls():
            for url in event.mimeData().urls():
                local_path = url.toLocalFile()
                if local_path:
                    self.parent_box.ingest_path(local_path)
            event.setDropAction(Qt.DropAction.MoveAction)
            event.acceptProposedAction()
            self.parent_box.app_manager.save_state()
        else:
            event.ignore()

    def open_item(self, item):
        path = item.data(Qt.ItemDataRole.UserRole)
        if path and os.path.exists(path):
            try:
                os.startfile(path)
            except Exception:
                pass
        elif self.parent_box.box_type == "recycle":
            open_windows_recycle_bin()

    def on_item_menu(self, pos):
        item = self.itemAt(pos)
        if not item:
            self.parent_box.show_menu(self.mapToGlobal(pos))
            return
        if self.parent_box.box_type == "recycle":
            menu = QMenu(self)
            menu.setStyleSheet("""
                QMenu { background:#202026; color:white; border:1px solid #3c3c46; border-radius:8px; padding:4px; }
                QMenu::item { padding:6px 18px; border-radius:4px; }
                QMenu::item:selected { background:#3a7bd5; }
            """)
            menu.addAction(self.parent_box.tr("open_recycle_bin"), open_windows_recycle_bin)
            menu.addAction(self.parent_box.tr("refresh_recycle"), self.parent_box.reload_items)
            menu.exec(self.mapToGlobal(pos))
            return

        path = item.data(Qt.ItemDataRole.UserRole)
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu { background:#202026; color:white; border:1px solid #3c3c46; border-radius:8px; padding:4px; }
            QMenu::item { padding:6px 18px; border-radius:4px; }
            QMenu::item:selected { background:#3a7bd5; }
        """)
        a_loc = QAction(self.parent_box.tr("open_location"), self)
        a_loc.triggered.connect(lambda: os.startfile(os.path.dirname(path)) if path and os.path.exists(path) else None)
        menu.addAction(a_loc)

        a_star = QAction(self.parent_box.tr("toggle_star"), self)
        a_star.triggered.connect(lambda: self.parent_box.toggle_star(path))
        menu.addAction(a_star)
        menu.addSeparator()

        a_rec = QAction(self.parent_box.tr("send_to_recycle"), self)
        a_rec.triggered.connect(lambda: self.parent_box.recycle_item(item))
        menu.addAction(a_rec)

        a_rem = QAction(self.parent_box.tr("remove_item"), self)
        a_rem.triggered.connect(lambda: self.parent_box.handle_remove_item(item))
        menu.addAction(a_rem)
        menu.exec(self.mapToGlobal(pos))


class DeskBox(QWidget):
    def __init__(self, app_manager, data=None):
        super().__init__()
        self.app_manager = app_manager
        self.is_collapsed = False
        self.drag_pos = QPoint()
        self.pending_remove_name = ""
        self.border_angle = 0.0
        self.bg_pixmap = None
        self._cached_bg_path = ""
        self._recycle_entries = []

        data = data or {}
        self.box_type = data.get("box_type", "normal")
        self.raw_title = data.get("title")
        self.items_paths = list(data.get("items", []))
        self.starred_paths = list(data.get("starred", []))
        self.note_text = data.get("note_text", "")
        self.mirrored_folder = data.get("mirrored_folder")
        self.is_locked = bool(data.get("is_locked", False))
        self.auto_hide = bool(data.get("auto_hide", False))
        self.show_search = bool(data.get("show_search", app_manager.last_show_search))
        self.saved_height = int(data.get("height", 260))
        self.base_dir = data.get("base_dir") or os.path.join(app_manager.profile_dir, "items")
        os.makedirs(self.base_dir, exist_ok=True)

        default_style = dict(app_manager.last_style_cfg or DEFAULT_STYLE_CFG)
        self.style_cfg = dict(data.get("style_cfg", default_style))

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowStaysOnBottomHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.resize(int(data.get("width", 310)), self.saved_height)
        self.move(int(data.get("x", 120)), int(data.get("y", 120)))
        self.setAcceptDrops(True)

        self.outer = QVBoxLayout(self)
        self.outer.setContentsMargins(10, 10, 10, 10)
        self.outer.setSpacing(6)

        header = QHBoxLayout()
        self.badge_dot = QLabel("●")
        self.badge_dot.setStyleSheet('color:#3a7bd5; font-size:11px; padding-right:2px;')
        header.addWidget(self.badge_dot)

        self.title_label = QLabel("")
        self.title_label.setStyleSheet('color:rgba(255,255,255,240); font-family:"Segoe UI"; font-size:13px; font-weight:600;')
        header.addWidget(self.title_label, 1)

        quick_btn_style = """
            QPushButton { color:rgba(255,255,255,190); background:transparent; border:none; font-size:12px; padding:2px 6px; border-radius:5px; }
            QPushButton:hover { background-color:rgba(255,255,255,30); color:white; }
        """
        self.fold_btn = QPushButton("−")
        self.fold_btn.setStyleSheet(quick_btn_style)
        self.fold_btn.clicked.connect(lambda: self.toggle_collapse())
        header.addWidget(self.fold_btn)

        self.lock_btn = QPushButton("")
        self.lock_btn.setFlat(True)
        self.lock_btn.setStyleSheet("""
            QPushButton { background:transparent; border:none; padding:2px 5px; border-radius:5px; }
            QPushButton:hover { background-color:rgba(255,255,255,28); }
        """)
        self.lock_btn.clicked.connect(self._toggle_lock_quick)
        header.addWidget(self.lock_btn)

        self.menu_btn = QPushButton("⋯")
        self.menu_btn.setStyleSheet("""
            QPushButton { color:rgba(255,255,255,200); background:transparent; border:none; font-size:16px; padding:2px 6px; border-radius:6px; }
            QPushButton:hover { background-color:rgba(255,255,255,30); color:white; }
        """)
        self.menu_btn.clicked.connect(lambda: self.show_menu())
        header.addWidget(self.menu_btn)
        self.outer.addLayout(header)

        self.content_area = QWidget()
        self.content_area.setAcceptDrops(True)
        cl = QVBoxLayout(self.content_area)
        cl.setContentsMargins(0, 0, 0, 0)
        cl.setSpacing(6)

        self.search_bar = QLineEdit()
        self.search_bar.setStyleSheet('background:rgba(255,255,255,22); color:white; border:1px solid rgba(255,255,255,35); border-radius:6px; padding:4px 8px; font-size:11px;')
        self.search_bar.textChanged.connect(self.apply_filter)
        cl.addWidget(self.search_bar)

        self.hint_label = QLabel("")
        self.hint_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.hint_label.setAcceptDrops(True)
        self.hint_label.setStyleSheet('color:rgba(255,255,255,145); font-family:"Segoe UI"; font-size:11px;')
        cl.addWidget(self.hint_label)

        self.item_list = DropListWidget(self)
        self.item_list.setStyleSheet("""
            QListWidget { background:transparent; border:none; color:rgba(255,255,255,230); font-family:"Segoe UI"; font-size:12px; }
            QListWidget::item { padding:4px 6px; border-radius:6px; }
            QListWidget::item:hover { background-color:rgba(255,255,255,25); }
        """)
        cl.addWidget(self.item_list)

        self.notes_edit = QPlainTextEdit(self.note_text)
        self.notes_edit.setStyleSheet('background:rgba(0,0,0,35); color:white; border:none; border-radius:8px; font-family:"Segoe UI"; font-size:12px; padding:6px;')
        self.notes_edit.textChanged.connect(self._on_note_changed)
        cl.addWidget(self.notes_edit)

        self.outer.addWidget(self.content_area)

        self.anim_timer = QTimer(self)
        self.anim_timer.timeout.connect(self._tick)
        self.anim_timer.start(65)

        self.load_bg_pixmap()
        self.reload_items()
        self.refresh_ui()

    def _toggle_lock_quick(self):
        self.is_locked = not self.is_locked
        self.refresh_ui()
        self.app_manager.save_state()

    def _on_note_changed(self):
        self.note_text = self.notes_edit.toPlainText()
        self.app_manager.save_state()

    def _tick(self):
        if self.app_manager.eco_mode or self.is_collapsed:
            return
        if self.style_cfg.get("border_mode") == "rotating_rainbow":
            self.border_angle = (self.border_angle + 4.0) % 360.0
            self.update()

    def load_bg_pixmap(self):
        img = self.style_cfg.get("bg_image", "")
        if img == self._cached_bg_path and (self.bg_pixmap is not None or not img):
            return
        self._cached_bg_path = img
        self.bg_pixmap = QPixmap(img) if img and os.path.exists(img) else None

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = QRectF(self.rect()).adjusted(1.5, 1.5, -1.5, -1.5)
        path = QPainterPath()
        path.addRoundedRect(rect, 12, 12)
        p.setClipPath(path)

        alpha = int(self.style_cfg.get("opacity", 170))
        bg = self.style_cfg.get("bg_mode", "solid")
        if bg == "image" and self.bg_pixmap:
            p.setOpacity(alpha / 255.0)
            p.drawPixmap(self.rect(), self.bg_pixmap)
            p.setOpacity(1.0)
        elif bg == "gradient":
            c1 = QColor(self.style_cfg.get("bg_color", "#18181e"))
            c2 = QColor(self.style_cfg.get("bg_color2", "#282644"))
            c1.setAlpha(alpha)
            c2.setAlpha(alpha)
            g = QLinearGradient(0, 0, self.width(), self.height())
            g.setColorAt(0, c1)
            g.setColorAt(1, c2)
            p.fillPath(path, g)
        elif bg == "rainbow":
            g = QLinearGradient(0, 0, self.width(), self.height())
            for i, col in enumerate(["#ff3b30", "#ff9500", "#ffcc00", "#34c759", "#007aff", "#af52de"]):
                qc = QColor(col)
                qc.setAlpha(alpha)
                g.setColorAt(i / 5.0, qc)
            p.fillPath(path, g)
        else:
            c = QColor(self.style_cfg.get("bg_color", "#18181e"))
            c.setAlpha(alpha)
            p.fillPath(path, c)

        p.setClipping(False)
        bm = self.style_cfg.get("border_mode", "solid")
        if bm in ("rainbow", "rotating_rainbow"):
            angle = 0.0 if (bm == "rainbow" or self.app_manager.eco_mode) else self.border_angle
            cg = QConicalGradient(rect.center(), angle)
            for pos, col in [(0.0, "#ff0000"), (0.17, "#ffff00"), (0.33, "#00ff00"),
                             (0.5, "#00ffff"), (0.67, "#0000ff"), (0.83, "#ff00ff"), (1.0, "#ff0000")]:
                cg.setColorAt(pos, QColor(col))
            p.setPen(QPen(QBrush(cg), 2.5))
        else:
            p.setPen(QPen(QColor(self.style_cfg.get("border_color", "#4e4f62")), 1.5))
        p.drawRoundedRect(rect, 12, 12)

    def tr(self, key):
        return get_tr(self.app_manager.lang, key)

    def get_display_title(self):
        dk = "recycle_title" if self.box_type == "recycle" else ("notes_title" if self.box_type == "notes" else "default_title")
        base = self.raw_title or self.tr(dk)
        badge_mode = self.style_cfg.get("badge_mode", "title_counter")
        if badge_mode == "dot":
            return ""
        count = len(self._recycle_entries) if self.box_type == "recycle" else len(self.items_paths)
        if badge_mode == "title_counter" and self.app_manager.show_counter and self.box_type in ("normal", "recycle"):
            return f"{base} ({count})"
        return base

    def ingest_path(self, src_path):
        norm = os.path.normpath(src_path)
        if not os.path.exists(norm) or self.box_type == "notes":
            return
        if self.box_type == "recycle":
            if send_to_windows_recycle_bin(norm):
                if norm in self.items_paths:
                    self.items_paths.remove(norm)
                self.reload_items()
                self.refresh_ui()
            return
        if self.box_type == "mirror" and self.mirrored_folder and os.path.isdir(self.mirrored_folder):
            dest = unique_dest_path(self.mirrored_folder, os.path.basename(norm))
            try:
                copy_or_move_path(norm, dest, move=self.app_manager.move_from_desktop)
                self.reload_items()
                self.refresh_ui()
            except Exception as exc:
                QMessageBox.warning(self, self.tr("error_title"), self.tr("move_error").format(err=str(exc)))
            return
        try:
            if os.path.commonpath([norm, self.base_dir]) == self.base_dir:
                self._register_item(norm)
                return
        except Exception:
            pass
        dest = unique_dest_path(self.base_dir, os.path.basename(norm))
        try:
            copy_or_move_path(norm, dest, move=self.app_manager.move_from_desktop)
            self._register_item(dest)
        except Exception as exc:
            QMessageBox.warning(self, self.tr("error_title"), self.tr("move_error").format(err=str(exc)))

    def _register_item(self, path):
        norm = os.path.normpath(path)
        if norm not in self.items_paths:
            self.items_paths.append(norm)
            self.reload_items()
            self.refresh_ui()

    def reload_items(self):
        self.item_list.clear()
        if self.box_type == "recycle":
            self._recycle_entries = list_windows_recycle_bin_items()
            for name, orig in self._recycle_entries:
                it = QListWidgetItem(f"🗑️ {name}")
                it.setData(Qt.ItemDataRole.UserRole, orig if os.path.exists(orig) else None)
                it.setToolTip(orig)
                self.item_list.addItem(it)
            self.apply_filter(self.search_bar.text())
            return

        if self.box_type == "mirror":
            if self.mirrored_folder and os.path.isdir(self.mirrored_folder):
                entries = [os.path.join(self.mirrored_folder, f) for f in sorted(os.listdir(self.mirrored_folder), key=str.lower)]
                for p in entries:
                    icon = "📁 " if os.path.isdir(p) else "📄 "
                    it = QListWidgetItem(f"{icon}{os.path.basename(p)}")
                    it.setData(Qt.ItemDataRole.UserRole, p)
                    it.setToolTip(p)
                    self.item_list.addItem(it)
            self.apply_filter(self.search_bar.text())
            return

        valid = [os.path.normpath(p) for p in self.items_paths if os.path.exists(p)]
        valid.sort(key=lambda p: (0 if p in self.starred_paths else 1, os.path.basename(p).lower()))
        self.items_paths = valid
        for p in self.items_paths:
            star = "★ " if p in self.starred_paths else ""
            icon = "📁 " if os.path.isdir(p) else "📄 "
            it = QListWidgetItem(f"{star}{icon}{os.path.basename(p)}")
            it.setData(Qt.ItemDataRole.UserRole, p)
            it.setToolTip(p)
            self.item_list.addItem(it)
        self.apply_filter(self.search_bar.text())

    def apply_filter(self, q):
        q = q.strip().lower()
        for i in range(self.item_list.count()):
            it = self.item_list.item(i)
            it.setHidden(bool(q) and q not in it.text().lower())

    def toggle_star(self, path):
        if path in self.starred_paths:
            self.starred_paths.remove(path)
        else:
            self.starred_paths.append(path)
        self.reload_items()
        self.app_manager.save_state()

    def recycle_item(self, item):
        path = item.data(Qt.ItemDataRole.UserRole)
        if path and os.path.exists(path) and send_to_windows_recycle_bin(path):
            if path in self.items_paths:
                self.items_paths.remove(path)
            self.reload_items()
            self.refresh_ui()
            self.app_manager.save_state()

    def handle_remove_item(self, item):
        path = item.data(Qt.ItemDataRole.UserRole)
        name = os.path.basename(path) if path else ""
        self.pending_remove_name = name
        mode = self.app_manager.always_remove_mode
        if mode is None:
            dlg = RemoveChoiceDialog(self, name)
            if dlg.exec() != QDialog.DialogCode.Accepted or not dlg.chosen_mode:
                return
            mode = dlg.chosen_mode
        if mode == "desktop" and path and os.path.exists(path):
            dest = unique_dest_path(get_desktop_dir(), os.path.basename(path))
            try:
                copy_or_move_path(path, dest, move=self.app_manager.move_from_desktop)
            except Exception as exc:
                QMessageBox.warning(self, self.tr("error_title"), self.tr("move_error").format(err=str(exc)))
                return
        if path in self.items_paths:
            self.items_paths.remove(path)
        self.reload_items()
        self.refresh_ui()
        self.app_manager.save_state()

    def create_folder_inside(self):
        target_dir = self.mirrored_folder if (self.box_type == "mirror" and self.mirrored_folder) else self.base_dir
        name, ok = QInputDialog.getText(self, self.tr("folder_prompt_title"), self.tr("folder_prompt_label"))
        if ok and name.strip():
            fp = os.path.join(target_dir, name.strip())
            os.makedirs(fp, exist_ok=True)
            if self.box_type == "mirror":
                self.reload_items()
            else:
                self._register_item(fp)
            self.app_manager.save_state()

    def create_file_inside(self):
        target_dir = self.mirrored_folder if (self.box_type == "mirror" and self.mirrored_folder) else self.base_dir
        name, ok = QInputDialog.getText(self, self.tr("file_prompt_title"), self.tr("file_prompt_label"))
        if ok and name.strip():
            clean = name.strip() if "." in name.strip() else name.strip() + ".txt"
            fp = os.path.join(target_dir, clean)
            if not os.path.exists(fp):
                with open(fp, "w", encoding="utf-8") as f:
                    f.write("")
            if self.box_type == "mirror":
                self.reload_items()
            else:
                self._register_item(fp)
            self.app_manager.save_state()

    def refresh_ui(self):
        badge_mode = self.style_cfg.get("badge_mode", "title_counter")
        accent = self.style_cfg.get("border_color", "#3a7bd5")
        self.badge_dot.setVisible(badge_mode == "dot")
        self.badge_dot.setStyleSheet(f"color:{accent}; font-size:12px; padding-right:2px;")

        self.title_label.setText(self.get_display_title())
        self.title_label.setVisible(badge_mode != "dot")
        amap = {"left": Qt.AlignmentFlag.AlignLeft, "center": Qt.AlignmentFlag.AlignCenter, "right": Qt.AlignmentFlag.AlignRight}
        self.title_label.setAlignment(amap.get(self.style_cfg.get("title_align", "left"), Qt.AlignmentFlag.AlignLeft))

        lock_ico = get_lock_icon(self.is_locked)
        if not lock_ico.isNull():
            self.lock_btn.setIcon(lock_ico)
            self.lock_btn.setIconSize(QSize(14, 14))
            self.lock_btn.setText("")
        else:
            self.lock_btn.setIcon(QIcon())
            self.lock_btn.setText("●" if self.is_locked else "○")
        self.lock_btn.setToolTip(self.tr("cb_lock"))
        self.fold_btn.setText("+" if self.is_collapsed else "−")

        self.search_bar.setPlaceholderText(self.tr("search_placeholder"))
        self.search_bar.setVisible(self.show_search and self.box_type in ("normal", "mirror"))
        self.notes_edit.setVisible(self.box_type == "notes")

        if self.box_type == "recycle":
            self.hint_label.setText(self.tr("recycle_hint"))
            self.hint_label.setVisible(True)
            self.item_list.setVisible(True)
        elif self.box_type == "notes":
            self.hint_label.setVisible(False)
            self.item_list.setVisible(False)
        elif self.box_type == "mirror":
            has_items = self.item_list.count() > 0
            self.hint_label.setText(self.tr("mirror_hint"))
            self.hint_label.setVisible(not has_items)
            self.item_list.setVisible(has_items)
        else:
            self.hint_label.setText(self.tr("empty_hint"))
            has_items = len(self.items_paths) > 0
            self.hint_label.setVisible(not has_items)
            self.item_list.setVisible(has_items)

    def toggle_collapse(self, force=None):
        target = (not self.is_collapsed) if force is None else force
        if target == self.is_collapsed:
            return
        self.is_collapsed = target
        self.content_area.setVisible(not self.is_collapsed)
        if self.is_collapsed:
            self.saved_height = self.height()
            self.resize(self.width(), 44)
        else:
            self.resize(self.width(), self.saved_height)
        self.refresh_ui()

    def enterEvent(self, event):
        if self.auto_hide and self.is_collapsed:
            self.toggle_collapse(False)
        super().enterEvent(event)

    def leaveEvent(self, event):
        if self.auto_hide and not self.is_collapsed:
            self.toggle_collapse(True)
        super().leaveEvent(event)

    def open_settings(self):
        dlg = SettingsDialog(self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            dlg.apply_changes()

    def open_language_dialog(self):
        dlg = LanguageSearchDialog(self, self.app_manager.lang)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            self.app_manager.lang = dlg.selected_lang
            ensure_windows_integration(self.app_manager.lang)
            for b in self.app_manager.boxes:
                b.refresh_ui()
            self.app_manager.refresh_tray_menu()
            self.app_manager.save_state()

    def request_delete_self(self):
        title_label = self.raw_title or self.tr(
            "recycle_title" if self.box_type == "recycle" else ("notes_title" if self.box_type == "notes" else "default_title")
        )
        if self.app_manager.always_delete_box:
            self.app_manager.delete_box(self)
            return

        dlg = DeleteBoxDialog(self, title_label)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            if dlg.dont_ask_cb.isChecked():
                self.app_manager.always_delete_box = True
            self.app_manager.delete_box(self)

    def show_menu(self, global_pos=None):
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu { background:#202026; color:white; border:1px solid #3c3c46; border-radius:8px; padding:4px; }
            QMenu::item { padding:6px 18px; border-radius:4px; }
            QMenu::item:selected { background:#3a7bd5; }
        """)
        menu.addAction(self.tr("new_box"), lambda: self.app_manager.create_box("normal"))
        menu.addAction(self.tr("new_notes_box"), lambda: self.app_manager.create_box("notes"))
        menu.addAction(self.tr("new_recycle_box"), lambda: self.app_manager.create_box("recycle"))
        menu.addAction(self.tr("new_mirrored_box"), lambda: self.app_manager.create_box("mirror"))
        menu.addAction(self.tr("duplicate_box"), lambda: self.app_manager.duplicate_box(self))

        if self.box_type == "recycle":
            menu.addSeparator()
            menu.addAction(self.tr("refresh_recycle"), self.reload_items)
            menu.addAction(self.tr("open_recycle_bin"), open_windows_recycle_bin)

        if self.box_type in ("normal", "mirror"):
            menu.addSeparator()
            menu.addAction(self.tr("new_folder"), self.create_folder_inside)
            menu.addAction(self.tr("new_file"), self.create_file_inside)
            if self.box_type == "normal":
                sort_m = menu.addMenu(self.tr("sort"))
                sort_m.addAction(self.tr("sort_name"), lambda: self._sort("name"))
                sort_m.addAction(self.tr("sort_type"), lambda: self._sort("type"))

        menu.addSeparator()
        prof_m = menu.addMenu(f"{self.tr('profiles_menu')} ({self.app_manager.profile_display_name})")
        for folder_name, disp_name in list_profiles():
            act = prof_m.addAction(disp_name, lambda fn=folder_name: self.app_manager.switch_profile(fn))
            act.setCheckable(True)
            act.setChecked(folder_name == self.app_manager.active_profile_folder)
        prof_m.addSeparator()
        prof_m.addAction(self.tr("new_profile"), self.app_manager.prompt_new_profile)

        menu.addSeparator()
        menu.addAction(self.tr("language"), self.open_language_dialog)
        menu.addAction(self.tr("settings"), self.open_settings)
        menu.addAction(self.tr("delete_box"), self.request_delete_self)
        menu.addAction(self.tr("exit"), self.app_manager.quit_app)

        menu.exec(global_pos or self.menu_btn.mapToGlobal(QPoint(0, self.menu_btn.height())))

    def _sort(self, by):
        if by == "name":
            self.items_paths.sort(key=lambda p: (0 if p in self.starred_paths else 1, os.path.basename(p).lower()))
        else:
            self.items_paths.sort(key=lambda p: (0 if os.path.isdir(p) else 1, os.path.splitext(p)[1].lower(), os.path.basename(p).lower()))
        self.reload_items()
        self.app_manager.save_state()

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls() and self.box_type != "notes":
            event.setDropAction(Qt.DropAction.MoveAction)
            event.acceptProposedAction()
        else:
            event.ignore()

    def dragMoveEvent(self, event):
        if event.mimeData().hasUrls() and self.box_type != "notes":
            event.setDropAction(Qt.DropAction.MoveAction)
            event.acceptProposedAction()
        else:
            event.ignore()

    def dropEvent(self, event):
        if event.mimeData().hasUrls() and self.box_type != "notes":
            for url in event.mimeData().urls():
                lp = url.toLocalFile()
                if lp:
                    self.ingest_path(lp)
            event.setDropAction(Qt.DropAction.MoveAction)
            event.acceptProposedAction()
            self.app_manager.save_state()
        else:
            event.ignore()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton and not self.is_locked:
            self.drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()
        elif event.button() == Qt.MouseButton.RightButton:
            self.show_menu(event.globalPosition().toPoint())

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.MouseButton.LeftButton and not self.is_locked:
            pos = event.globalPosition().toPoint() - self.drag_pos
            if self.app_manager.snap_grid:
                pos = QPoint(round(pos.x() / 20) * 20, round(pos.y() / 20) * 20)
            self.move(pos)
            event.accept()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.app_manager.save_state()

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            if self.box_type == "recycle":
                open_windows_recycle_bin()
            else:
                self.toggle_collapse()

    def to_dict(self):
        return {
            "box_type": self.box_type,
            "title": self.raw_title,
            "x": self.x(),
            "y": self.y(),
            "width": self.width(),
            "height": self.saved_height if self.is_collapsed else self.height(),
            "items": self.items_paths,
            "starred": self.starred_paths,
            "note_text": self.note_text,
            "mirrored_folder": self.mirrored_folder,
            "is_locked": self.is_locked,
            "auto_hide": self.auto_hide,
            "show_search": self.show_search,
            "base_dir": self.base_dir,
            "style_cfg": self.style_cfg,
        }


class QuickCreateBar(QWidget):
    def __init__(self, app_manager):
        super().__init__()
        self.app_manager = app_manager
        self._drag_offset = None
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowStaysOnBottomHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setStyleSheet("""
            QFrame#QuickBar {
                background-color: rgba(24, 24, 30, 210);
                border: 1px solid rgba(255, 255, 255, 40);
                border-radius: 10px;
            }
            QPushButton {
                background: rgba(255, 255, 255, 18);
                color: #f3f4f6;
                border: 1px solid rgba(255, 255, 255, 25);
                border-radius: 6px;
                padding: 4px 9px;
                font-family: "Segoe UI";
                font-size: 11px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: #3a7bd5;
                border-color: #3a7bd5;
            }
        """)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(2, 2, 2, 2)

        card = QFrame(self)
        card.setObjectName("QuickBar")
        row = QHBoxLayout(card)
        row.setContentsMargins(8, 5, 8, 5)
        row.setSpacing(6)

        self.btn_box = QPushButton()
        self.btn_notes = QPushButton()
        self.btn_box.clicked.connect(lambda: self.app_manager.create_box("normal"))
        self.btn_notes.clicked.connect(lambda: self.app_manager.create_box("notes"))

        row.addWidget(self.btn_box)
        row.addWidget(self.btn_notes)
        outer.addWidget(card)

        self.refresh_text()
        self.move(24, 24)

    def refresh_text(self):
        lang = self.app_manager.lang
        self.btn_box.setText(f"+ {get_tr(lang, 'new_box')}")
        self.btn_notes.setText(f"+ {get_tr(lang, 'notes_title')}")
        hint = get_tr(lang, "quick_bar_hint")
        self.btn_box.setToolTip(hint)
        self.btn_notes.setToolTip(hint)
        self.adjustSize()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drag_offset = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.MouseButton.LeftButton and self._drag_offset is not None:
            self.move(event.globalPosition().toPoint() - self._drag_offset)
            event.accept()

    def mouseReleaseEvent(self, event):
        self._drag_offset = None


class DeskBoxelsApp:
    def __init__(self, qt_app):
        self.qt_app = qt_app
        self.app_icon = get_app_icon()
        if not self.app_icon.isNull():
            self.qt_app.setWindowIcon(self.app_icon)

        QLocalServer.removeServer(IPC_SERVER_NAME)
        self.ipc_server = QLocalServer(self.qt_app)
        self.ipc_server.newConnection.connect(self._on_ipc_connection)
        self.ipc_server.listen(IPC_SERVER_NAME)

        self.meta = load_meta()
        self.lang = self.meta.get("language", "en")
        if self.lang not in TRANSLATIONS:
            self.lang = "en"

        profiles = list_profiles()
        if not profiles:
            legacy_boxes = None
            if os.path.exists(LEGACY_CONFIG_FILE):
                try:
                    with open(LEGACY_CONFIG_FILE, "r", encoding="utf-8") as f:
                        leg = json.load(f)
                    if isinstance(leg, dict):
                        legacy_boxes = leg.get("boxes")
                        if leg.get("language") in TRANSLATIONS:
                            self.lang = leg["language"]
                except Exception:
                    pass

            pname, ok = QInputDialog.getText(
                None,
                get_tr(self.lang, "profile_create_title"),
                get_tr(self.lang, "profile_create_prompt"),
                text="",
            )
            chosen_name = pname.strip() if (ok and pname.strip()) else get_tr(self.lang, "profile_default_name")
            folder, _ = create_profile_on_disk(chosen_name, lang=self.lang, initial_boxes=legacy_boxes)
            self.meta["active_profile"] = folder
            self.meta["language"] = self.lang
            save_meta(self.meta)
            profiles = list_profiles()

        active_folder = self.meta.get("active_profile")
        valid_folders = {fn for fn, _ in profiles}
        if not active_folder or active_folder not in valid_folders:
            active_folder = profiles[0][0]
            self.meta["active_profile"] = active_folder
            save_meta(self.meta)

        ensure_windows_integration(self.lang)

        self.boxes = []
        self.boxes_visible = True
        self.active_profile_folder = ""
        self.profile_dir = ""
        self.profile_cfg_path = ""
        self.profile_display_name = ""
        self.config = {}
        self.last_style_cfg = dict(DEFAULT_STYLE_CFG)
        self.last_show_search = False

        icon_for_tray = self.app_icon if not self.app_icon.isNull() else self.qt_app.style().standardIcon(
            self.qt_app.style().StandardPixmap.SP_ComputerIcon
        )
        self.tray = QSystemTrayIcon(icon_for_tray, self.qt_app)
        self.tray.setToolTip("DeskBoxels")
        self.tray_menu = QMenu()
        self.tray.setContextMenu(self.tray_menu)
        self.tray.show()

        self.quick_bar = QuickCreateBar(self)
        self.quick_bar.show()

        self._shortcut_new_box = QShortcut(QKeySequence("Ctrl+Alt+B"), self.quick_bar)
        self._shortcut_new_box.activated.connect(lambda: self.create_box("normal"))

        self._load_active_profile(active_folder)

        if not self.config.get("tour_shown", False):
            self.show_tour()
            self.config["tour_shown"] = True
            self.save_state()

    def _on_ipc_connection(self):
        sock = self.ipc_server.nextPendingConnection()
        if not sock:
            return
        sock.waitForReadyRead(250)
        cmd = bytes(sock.readAll()).decode("utf-8", errors="ignore").strip()
        sock.disconnectFromServer()
        if cmd == "NEW_BOX":
            self.create_box("normal")
        elif cmd == "TOGGLE_BOXES":
            self.toggle_all_boxes()

    def _clear_boxes(self):
        for b in self.boxes:
            b.anim_timer.stop()
            b.close()
            b.deleteLater()
        self.boxes.clear()

    def _load_active_profile(self, folder_name):
        self._clear_boxes()
        self.active_profile_folder = folder_name
        self.profile_dir = os.path.join(PROFILES_DIR, folder_name)
        os.makedirs(os.path.join(self.profile_dir, "items"), exist_ok=True)
        self.profile_cfg_path = os.path.join(self.profile_dir, "config.json")
        self.config = load_profile_config(self.profile_cfg_path)
        self.profile_display_name = self.config.get("profile_name", folder_name)

        self.lang = self.config.get("language", self.lang)
        if self.lang not in TRANSLATIONS:
            self.lang = "en"
        self.show_counter = bool(self.config.get("show_counter", True))
        self.move_from_desktop = bool(self.config.get("move_from_desktop", True))
        self.always_remove_mode = self.config.get("always_remove_mode")
        self.always_delete_box = bool(self.config.get("always_delete_box", False))
        self.snap_grid = bool(self.config.get("snap_grid", False))
        self.eco_mode = bool(self.config.get("eco_mode", False))
        self.last_style_cfg = dict(self.config.get("last_style_cfg", DEFAULT_STYLE_CFG))
        self.last_show_search = bool(self.config.get("last_show_search", False))

        saved_boxes = self.config.get("boxes", [])
        if saved_boxes:
            for bd in saved_boxes:
                b = DeskBox(self, bd)
                if self.boxes_visible:
                    b.show()
                self.boxes.append(b)
        else:
            self.create_box("normal")
            self.save_state()

        self.meta["active_profile"] = self.active_profile_folder
        self.meta["language"] = self.lang
        save_meta(self.meta)
        self.refresh_tray_menu()

    def switch_profile(self, folder_name):
        if folder_name == self.active_profile_folder:
            return
        self.save_state()
        self._load_active_profile(folder_name)

    def prompt_new_profile(self):
        name, ok = QInputDialog.getText(
            None,
            get_tr(self.lang, "profile_create_title"),
            get_tr(self.lang, "profile_create_prompt"),
        )
        if ok and name.strip():
            self.save_state()
            folder, _ = create_profile_on_disk(name.strip(), lang=self.lang)
            self._load_active_profile(folder)

    def toggle_all_boxes(self):
        self.boxes_visible = not self.boxes_visible
        for b in self.boxes:
            b.setVisible(self.boxes_visible)
        self.quick_bar.setVisible(self.boxes_visible)

    def refresh_tray_menu(self):
        self.tray_menu.clear()
        self.tray_menu.addAction(f"{get_tr(self.lang, 'profiles_menu')}: {self.profile_display_name}").setEnabled(False)
        for folder_name, disp_name in list_profiles():
            act = self.tray_menu.addAction(f"  • {disp_name}", lambda fn=folder_name: self.switch_profile(fn))
            act.setCheckable(True)
            act.setChecked(folder_name == self.active_profile_folder)
        self.tray_menu.addAction(get_tr(self.lang, "new_profile"), self.prompt_new_profile)
        self.tray_menu.addSeparator()
        self.tray_menu.addAction(get_tr(self.lang, "new_box"), lambda: self.create_box("normal"))
        self.tray_menu.addAction(get_tr(self.lang, "new_notes_box"), lambda: self.create_box("notes"))
        self.tray_menu.addAction(get_tr(self.lang, "new_recycle_box"), lambda: self.create_box("recycle"))
        self.tray_menu.addAction(get_tr(self.lang, "new_mirrored_box"), lambda: self.create_box("mirror"))
        self.tray_menu.addAction(get_tr(self.lang, "toggle_all_boxes"), self.toggle_all_boxes)
        self.tray_menu.addSeparator()
        self.tray_menu.addAction(get_tr(self.lang, "btn_show_tour"), lambda: self.show_tour())
        self.tray_menu.addAction(get_tr(self.lang, "exit"), self.quit_app)
        self.quick_bar.refresh_text()

    def show_tour(self, lang_override=None):
        lang = lang_override or self.lang
        dlg = QMessageBox()
        dlg.setWindowTitle(get_tr(lang, "tour_title"))
        dlg.setText(get_tr(lang, "tour_text"))
        if not self.app_icon.isNull():
            dlg.setWindowIcon(self.app_icon)
            dlg.setIconPixmap(self.app_icon.pixmap(48, 48))
        else:
            dlg.setIcon(QMessageBox.Icon.Information)
        dlg.setStyleSheet("""
            QMessageBox { background-color: #1b1c22; color: white; font-family: "Segoe UI"; }
            QLabel { color: #e5e7eb; font-size: 12px; }
            QPushButton { background: #2d303c; color: white; border: 1px solid #46495c; border-radius: 6px; padding: 6px 14px; }
            QPushButton:hover { background: #3a7bd5; border-color: #3a7bd5; }
        """)
        dlg.exec()

    def create_box(self, box_type="normal"):
        self.boxes_visible = True
        self.quick_bar.show()
        new_data = {
            "box_type": box_type,
            "style_cfg": dict(self.last_style_cfg),
            "show_search": self.last_show_search,
        }
        b = DeskBox(self, new_data)
        if self.boxes:
            off = (len(self.boxes) % 8) * 32
            b.move(120 + off, 120 + off)
        b.show()
        self.boxes.append(b)
        self.save_state()

    def duplicate_box(self, src_box):
        self.boxes_visible = True
        self.quick_bar.show()
        d = src_box.to_dict()
        d["x"] = int(d.get("x", 120)) + 28
        d["y"] = int(d.get("y", 120)) + 28
        d["style_cfg"] = dict(d.get("style_cfg", DEFAULT_STYLE_CFG))
        d["items"] = list(d.get("items", []))
        d["starred"] = list(d.get("starred", []))
        if d.get("title"):
            d["title"] = f"{d['title']} (Copy)"
        b = DeskBox(self, d)
        b.show()
        self.boxes.append(b)
        self.last_style_cfg = dict(d["style_cfg"])
        self.last_show_search = bool(d.get("show_search", False))
        self.save_state()

    def delete_box(self, box):
        if box not in self.boxes:
            return
        self.boxes.remove(box)
        box.anim_timer.stop()
        box.setParent(None)
        box.close()
        box.deleteLater()
        self.save_state()

    def export_config(self):
        path, _ = QFileDialog.getSaveFileName(None, "Export Config", "deskboxels_profile_backup.json", "JSON (*.json)")
        if path:
            self.save_state()
            with open(path, "w", encoding="utf-8") as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)

    def import_config(self):
        path, _ = QFileDialog.getOpenFileName(None, "Import Config", "", "JSON (*.json)")
        if path and os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                imported = json.load(f)
            if isinstance(imported, dict):
                self.config = imported
                save_profile_config(self.profile_cfg_path, self.config)
                self._load_active_profile(self.active_profile_folder)

    def save_state(self):
        if not self.profile_cfg_path:
            return
        self.config["profile_name"] = self.profile_display_name
        self.config["language"] = self.lang
        self.config["show_counter"] = self.show_counter
        self.config["move_from_desktop"] = self.move_from_desktop
        self.config["always_remove_mode"] = self.always_remove_mode
        self.config["always_delete_box"] = self.always_delete_box
        self.config["snap_grid"] = self.snap_grid
        self.config["eco_mode"] = self.eco_mode
        self.config["last_style_cfg"] = dict(self.last_style_cfg)
        self.config["last_show_search"] = self.last_show_search
        self.config["boxes"] = [b.to_dict() for b in self.boxes]
        save_profile_config(self.profile_cfg_path, self.config)
        self.meta["active_profile"] = self.active_profile_folder
        self.meta["language"] = self.lang
        save_meta(self.meta)

    def quit_app(self):
        self.save_state()
        for b in self.boxes:
            b.anim_timer.stop()
        self.ipc_server.close()
        self.quick_bar.hide()
        self.tray.hide()
        self.qt_app.quit()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    if not acquire_single_instance_mutex():
        if "--new-box" in sys.argv:
            send_ipc_command("NEW_BOX")
        elif "--toggle-boxes" in sys.argv:
            send_ipc_command("TOGGLE_BOXES")
        sys.exit(0)

    app.setQuitOnLastWindowClosed(False)
    manager = DeskBoxelsApp(app)

    if "--new-box" in sys.argv:
        manager.create_box("normal")
    elif "--toggle-boxes" in sys.argv:
        manager.toggle_all_boxes()

    sys.exit(app.exec())
