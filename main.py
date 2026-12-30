import colorsys
import copy
import ctypes
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path
from PyQt6.QtCore import Qt, QPoint, QRect, QSize, QTimer, QRectF, QMimeData, QUrl
from PyQt6.QtGui import QDrag
from PyQt6.QtGui import (
    QAction,
    QBrush,
    QColor,
    QConicalGradient,
    QFont,
    QIcon,
    QKeySequence,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
    QRadialGradient,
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
        "remove_dialog_msg": "Remove '{name}' from this Box?",
        "move_desktop": "Move to Desktop",
        "remove_only": "Remove Only",
        "cancel": "Cancel",
        "confirm_title": "Confirm Action",
        "confirm_desktop": "Move '{name}' back to the Desktop?",
        "confirm_remove_only": "Remove '{name}' from this Box?",
        "dont_ask_again": "Accept always (don't ask again)",
        "error_title": "Error",
        "move_error": "Could not process item:\n{err}",
        "tour_title": "Welcome to DeskBoxels v2.0!",
        "tour_text": "Use Ctrl+K for quick commands, Ctrl+Z to undo, and right-click items to remove them from the box.",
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
        "desc_move_from_desktop": "Desktop items stay on Desktop unless moved manually.",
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
        "desc_eco": "Pauses animations.",
        "lbl_mirror_folder": "Mirrored Folder:",
        "btn_choose_folder": "Choose Folder...",
        "lbl_removal_dialog": "Confirmation Dialogs:",
        "btn_reset_remove": "Reset 'Don't Ask Again' Choices",
        "msg_reset_remove": "Choices reset.",
        "lbl_backup": "Backup:",
        "btn_export_config": "Export Config (.json)",
        "lbl_restore": "Restore:",
        "btn_import_config": "Import Config (.json)",
        "lbl_help": "Help:",
        "btn_show_tour": "Show Quick Tour",
        "quick_bar_hint": "Quick Create (Ctrl+Alt+B)",
        "stream_deck": "Stream Deck",
        "drip_player": "Drip Mini-Player",
        "qr_share": "QR Code (Mobile)",
        "quick_calc": "Quick Calc / Converter",
        "color_picker_tool": "Color Picker",
        "quick_timer": "Quick Timer",
        "window_deck": "Window Deck",
        "drop_zone": "Drop Zone",
        "panic_button": "Panic Button",
        "focus_mode": "Focus Mode",
        "command_palette": "Command Palette (Ctrl+K)",
    }
    TRANSLATIONS = {"en": dict(BASE_EN)}

try:
    from hardware_monitor import HardwareMonitor
except Exception:
    HardwareMonitor = None

try:
    from smart_ai import LocalSmartAI
except Exception:
    LocalSmartAI = None


APP_ROOT_DIR = os.path.join(os.path.expanduser("~"), "Documents", "DeskBoxels")
PROFILES_DIR = os.path.join(APP_ROOT_DIR, "profiles")
BACKUPS_DIR = os.path.join(APP_ROOT_DIR, "backups")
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
    "small_caps": True,
    "hide_header_until_hover": False,
    "spotlight": True,
    "wallpaper_path": "",
}

READY_THEMES = {
    "Cyberpunk Neon": {
        "bg_mode": "gradient",
        "bg_color": "#120826",
        "bg_color2": "#260845",
        "opacity": 215,
        "border_mode": "rotating_rainbow",
        "border_color": "#ff2a85",
        "small_caps": True,
        "spotlight": True,
    },
    "Glass Minimal": {
        "bg_mode": "solid",
        "bg_color": "#161922",
        "bg_color2": "#202636",
        "opacity": 140,
        "border_mode": "solid",
        "border_color": "#6c7a96",
        "small_caps": True,
        "spotlight": True,
    },
    "Nord Dark": {
        "bg_mode": "solid",
        "bg_color": "#2e3440",
        "bg_color2": "#3b4252",
        "opacity": 210,
        "border_mode": "solid",
        "border_color": "#88c0d0",
        "small_caps": True,
        "spotlight": False,
    },
    "Emerald Drip": {
        "bg_mode": "gradient",
        "bg_color": "#0b1f1a",
        "bg_color2": "#13382e",
        "opacity": 200,
        "border_mode": "solid",
        "border_color": "#10b981",
        "small_caps": True,
        "spotlight": True,
    },
}


def sanitize_profile_folder_name(name):
    cleaned = re.sub(r'[\\/:*?"<>|]+', "_", (name or "").strip()).strip(". ")
    return cleaned or "Default"


def format_clean_item_name(path: str) -> str:
    base = os.path.basename(path or "")
    stem, ext = os.path.splitext(base)
    if ext.lower() in (".lnk", ".url"):
        return stem or base
    return base


def apply_system_wallpaper(img_path: str):
    if not img_path or not os.path.exists(img_path):
        return
    if sys.platform == "win32":
        try:
            SPI_SETDESKWALLPAPER = 20
            ctypes.windll.user32.SystemParametersInfoW(SPI_SETDESKWALLPAPER, 0, os.path.abspath(img_path), 3)
        except Exception:
            pass
    elif sys.platform.startswith("linux"):
        for cmd in (
            ["gsettings", "set", "org.gnome.desktop.background", "picture-uri", f"file://{os.path.abspath(img_path)}"],
            ["gsettings", "set", "org.gnome.desktop.background", "picture-uri-dark", f"file://{os.path.abspath(img_path)}"],
        ):
            try:
                subprocess.run(cmd, check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            except Exception:
                pass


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


def get_windows_accent_color() -> str:
    """Obtém a cor de destaque (accent) do Windows."""
    if sys.platform != "win32":
        return "#0078d7"
    try:
        import winreg
        key_path = r"Software\Microsoft\Windows\DWM"
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_READ) as key:
            val, _ = winreg.QueryValueEx(key, "ColorizationColor")
            # Valor é BGR no formato 0x00BBGGRR
            b = (val >> 16) & 0xFF
            g = (val >> 8) & 0xFF
            r = val & 0xFF
            return f"#{r:02x}{g:02x}{b:02x}"
    except Exception:
        return "#0078d7"


class ClipboardMonitor:
    """Monitora o clipboard para histórico de cópia/colar."""

    def __init__(self, callback=None):
        self.callback = callback
        self._last_text = None
        self._timer = None
        self._history = []
        self._max_history = 50

    def start(self, app):
        if sys.platform != "win32":
            return
        try:
            from PyQt6.QtCore import QTimer
            self._timer = QTimer(app.qt_app)
            self._timer.timeout.connect(self._check_clipboard)
            self._timer.start(1000)  # verifica a cada segundo
            # Inicializa com o conteúdo atual
            cb = app.qt_app.clipboard()
            if cb:
                self._last_text = cb.text()
        except Exception:
            pass

    def stop(self):
        if self._timer:
            self._timer.stop()
            self._timer = None

    def _check_clipboard(self):
        try:
            cb = QApplication.clipboard()
            if not cb:
                return
            text = cb.text()
            if text and text != self._last_text and text.strip():
                self._last_text = text
                entry = {
                    "text": text,
                    "time": time.time(),
                }
                self._history.insert(0, entry)
                if len(self._history) > self._max_history:
                    self._history.pop()
                if self.callback:
                    self.callback(entry)
        except Exception:
            pass

    def get_history(self) -> list:
        return list(self._history)

    def clear_history(self):
        self._history.clear()
        self._last_text = None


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
    if not img_path:
        return QIcon()

    pm = QPixmap(img_path)
    if pm.isNull():
        return QIcon()

    crop_w = max(1, int(pm.width() * 0.36))
    crop_h = max(1, int(pm.height() * 0.36))
    crop_x = max(0, (pm.width() - crop_w) // 2)
    crop_y = max(0, (pm.height() - crop_h) // 2)
    return QIcon(pm.copy(QRect(crop_x, crop_y, crop_w, crop_h)))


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


def search_desktop_files(query: str, limit: int = 50) -> list[str]:
    """Pesquisa ficheiros e pastas no Desktop pelo nome (case-insensitive)."""
    desktop = get_desktop_dir()
    if not os.path.exists(desktop):
        return []
    results = []
    q = query.strip().lower()
    if not q:
        return results
    for root, dirs, files in os.walk(desktop):
        # Ignora pastas ocultas do sistema
        dirs[:] = [d for d in dirs if not d.startswith(".")]
        for name in files + dirs:
            if q in name.lower():
                results.append(os.path.join(root, name))
                if len(results) >= limit:
                    return results
    return results


def get_file_category_icon(path: str) -> str:
    """Retorna emoji por categoria de ficheiro."""
    if os.path.isdir(path):
        return "📁"
    ext = os.path.splitext(path)[1].lower()
    icon_map = {
        ".png": "🖼️", ".jpg": "🖼️", ".jpeg": "🖼️", ".webp": "🖼️", ".gif": "🖼️", ".bmp": "🖼️", ".svg": "🖼️", ".ico": "🖼️",
        ".pdf": "📄", ".doc": "📄", ".docx": "📄", ".txt": "📄", ".md": "📄", ".rtf": "📄", ".odt": "📄",
        ".xls": "📊", ".xlsx": "📊", ".csv": "📊", ".ppt": "📊", ".pptx": "📊",
        ".zip": "📦", ".rar": "📦", ".7z": "📦", ".tar": "📦", ".gz": "📦",
        ".mp3": "🎵", ".wav": "🎵", ".flac": "🎵", ".ogg": "🎵", ".mp4": "🎬", ".mkv": "🎬", ".avi": "🎬", ".mov": "🎬", ".webm": "🎬",
        ".py": "🐍", ".js": "📜", ".ts": "📜", ".html": "🌐", ".css": "🎨", ".json": "📋", ".xml": "📋",
        ".exe": "⚙️", ".msi": "⚙️", ".bat": "⚙️", ".cmd": "⚙️", ".ps1": "⚙️",
        ".lnk": "🔗", ".url": "🔗",
    }
    return icon_map.get(ext, "📄")


def show_system_notification(title: str, message: str, icon: QSystemTrayIcon.MessageIcon = QSystemTrayIcon.MessageIcon.Information):
    """Mostra uma notificação na bandeja do sistema."""
    try:
        # Esta função será chamada pelo app_manager que tem acesso ao tray
        pass
    except Exception:
        pass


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


def _ps_escape(s: str) -> str:
    """Escape uma string para inserção segura num comando PowerShell (aspas simples)."""
    return s.replace("'", "''")


def send_to_windows_recycle_bin(path):
    norm = os.path.normpath(path)
    if sys.platform == "win32":
        try:
            safe = _ps_escape(norm)
            if os.path.isdir(norm):
                ps_cmd = (
                    "Add-Type -AssemblyName Microsoft.VisualBasic; "
                    f"[Microsoft.VisualBasic.FileIO.FileSystem]::DeleteDirectory('{safe}', "
                    "'OnlyErrorDialogs', 'SendToRecycleBin')"
                )
            else:
                ps_cmd = (
                    "Add-Type -AssemblyName Microsoft.VisualBasic; "
                    f"[Microsoft.VisualBasic.FileIO.FileSystem]::DeleteFile('{safe}', "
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


def send_webhook_notification(webhook_url: str, title: str, message: str, color: int = 0x3a7bd5):
    """Envia uma notificação via webhook (Discord/Slack/Generic)."""
    if sys.platform != "win32":
        return False
    try:
        import json as _json
        payload = {
            "embeds": [{
                "title": title,
                "description": message,
                "color": color,
                "timestamp": time.strftime("%Y-%m-%dT%H:%M:%S.000Z", time.gmtime()),
            }]
        }
        data = _json.dumps(payload).encode("utf-8")
        req = subprocess.Popen(
            ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command",
             f"Invoke-WebRequest -Uri '{webhook_url}' -Method Post -ContentType 'application/json' -Body '{_json.dumps(payload)}'"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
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

        # Adicionar Boxel
        add_key = rf"{shell_base}\DeskBoxelsAdd"
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, add_key) as k:
            winreg.SetValueEx(k, "", 0, winreg.REG_SZ, get_tr(lang, "shell_add_boxel"))
            if getattr(sys, "frozen", False):
                winreg.SetValueEx(k, "Icon", 0, winreg.REG_SZ, os.path.abspath(sys.executable))
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, rf"{add_key}\command") as kc:
            winreg.SetValueEx(kc, "", 0, winreg.REG_SZ, f"{prefix} --new-box")

        # Mostrar/Ocultar Boxels
        toggle_key = rf"{shell_base}\DeskBoxelsToggle"
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, toggle_key) as kt:
            winreg.SetValueEx(kt, "", 0, winreg.REG_SZ, get_tr(lang, "shell_toggle_boxes"))
            if getattr(sys, "frozen", False):
                winreg.SetValueEx(kt, "Icon", 0, winreg.REG_SZ, os.path.abspath(sys.executable))
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, rf"{toggle_key}\command") as ktc:
            winreg.SetValueEx(ktc, "", 0, winreg.REG_SZ, f"{prefix} --toggle-boxes")

        # Adicionar item ao DeskBoxels (menu de contexto em ficheiros/pastas)
        file_key = rf"{shell_base}\DeskBoxelsAddToBox"
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, file_key) as k:
            winreg.SetValueEx(k, "", 0, winreg.REG_SZ, "Add to DeskBoxels")
            if getattr(sys, "frozen", False):
                winreg.SetValueEx(k, "Icon", 0, winreg.REG_SZ, os.path.abspath(sys.executable))
        with winreg.CreateKey(winreg.HKEY_CURRENT_USER, rf"{file_key}\command") as kc:
            winreg.SetValueEx(kc, "", 0, winreg.REG_SZ, f'{prefix} --add-item "%1"')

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
        "move_from_desktop": False,
        "always_remove_mode": "remove_only",
        "always_delete_box": False,
        "snap_grid": False,
        "magnetic_snap": True,
        "eco_mode": False,
        "focus_mode": False,
        "privacy_share_mode": False,
        "smart_organize": True,
        "tour_shown": False,
        "last_style_cfg": dict(DEFAULT_STYLE_CFG),
        "last_show_search": False,
        "webhook_url": "",
        "stats": {"items_added": 0, "items_removed": 0, "boxes_deleted": 0},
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
    os.makedirs(BACKUPS_DIR, exist_ok=True)
    base = sanitize_profile_folder_name(cfg.get("profile_name", "Default"))
    for i in range(4, 0, -1):
        older = os.path.join(BACKUPS_DIR, f"{base}_bak_{i}.json")
        newer = os.path.join(BACKUPS_DIR, f"{base}_bak_{i+1}.json")
        if os.path.exists(older):
            shutil.copy2(older, newer)
    shutil.copy2(cfg_path, os.path.join(BACKUPS_DIR, f"{base}_bak_1.json"))


class CommandPaletteDialog(QDialog):
    """Paleta rápida Ctrl+K com suporte nas 6 línguas."""

    def __init__(self, manager, parent=None):
        super().__init__(parent)
        self.manager = manager
        self.ai = manager.smart_ai
        self.setWindowTitle("Ctrl+K")
        self.setMinimumSize(440, 290)
        self.setStyleSheet("""
            QDialog { background-color: #181a22; color: white; border: 1px solid #3c4257; border-radius: 10px; }
            QLineEdit { background: #232734; color: white; border: 1px solid #48506b; border-radius: 7px; padding: 8px 10px; font-size: 13px; }
            QListWidget { background: #1e222e; color: white; border: 1px solid #303647; border-radius: 7px; font-size: 12px; }
            QListWidget::item { padding: 7px 10px; }
            QListWidget::item:selected { background: #3a7bd5; }
        """)
        layout = QVBoxLayout(self)
        self.input = QLineEdit(self)
        self.input.setPlaceholderText("Ctrl+K — PT / EN / ES / FR / DE / IT...")
        self.list_widget = QListWidget(self)
        layout.addWidget(self.input)
        layout.addWidget(self.list_widget)

        self.actions = [
            ("Nova Boxel / New Box / Nueva Caja", "create_box"),
            ("Desfazer / Undo / Deshacer / Annuler (Ctrl+Z)", "undo"),
            ("Panic Button (Esconder / Mostrar)", "panic"),
            ("Modo Foco / Focus Mode", "focus"),
            ("Modo Eco / Eco Mode", "eco"),
            ("Modo Apresentação / Partilha", "privacy"),
            ("Alternar Small Caps", "small_caps"),
            ("Estatísticas do DeskBoxels", "stats"),
        ]
        self._populate("")
        self.input.textChanged.connect(self._populate)
        self.input.returnPressed.connect(self._activate_current)
        self.list_widget.itemActivated.connect(self._run_item)

    def _populate(self, text: str):
        self.list_widget.clear()
        q = text.strip().lower()
        matched_id = self.ai.match_command(q, self.manager.lang) if self.ai else None
        for label, act_id in self.actions:
            if not q or q in label.lower() or act_id == matched_id:
                it = QListWidgetItem(label)
                it.setData(Qt.ItemDataRole.UserRole, act_id)
                self.list_widget.addItem(it)
        if self.list_widget.count() > 0:
            self.list_widget.setCurrentRow(0)

    def _activate_current(self):
        cur = self.list_widget.currentItem()
        if cur:
            self._run_item(cur)

    def _run_item(self, item: QListWidgetItem):
        act_id = item.data(Qt.ItemDataRole.UserRole)
        self.accept()
        if act_id:
            self.manager.run_command_action(act_id)


class LanguageSearchDialog(QDialog):
    def __init__(self, parent, current_lang="en"):
        super().__init__(parent)
        self.selected_lang = current_lang
        self.setWindowTitle(f"{get_tr(current_lang, 'select_language')} ({len(TRANSLATIONS)})")
        self.setMinimumSize(380, 420)
        self.setStyleSheet("""
            QDialog { background-color: #1b1c22; color: white; font-family: "Segoe UI"; }
            QLineEdit { background: #272934; color: white; border: 1px solid #404354; border-radius: 6px; padding: 7px 10px; font-size: 12px; }
            QListWidget { background: #22242d; color: white; border: 1px solid #353745; border-radius: 6px; font-size: 12px; }
            QListWidget::item { padding: 6px 8px; }
            QListWidget::item:selected { background: #3a7bd5; color: white; }
            QPushButton { background: #2d303c; color: white; border: 1px solid #46495c; border-radius: 6px; padding: 6px 14px; }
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
        self.setMinimumSize(490, 500)
        self.setStyleSheet("""
            QDialog { background-color: #1b1c22; color: white; font-family: "Segoe UI"; }
            QTabWidget::pane { border: 1px solid #353745; border-radius: 8px; padding: 10px; }
            QTabBar::tab { background: #252730; color: #c8cbd8; padding: 8px 16px; border-top-left-radius: 6px; border-top-right-radius: 6px; margin-right: 4px; }
            QTabBar::tab:selected { background: #3a7bd5; color: white; }
            QLabel { color: #e2e4ee; font-size: 12px; }
            QLabel#desc { color: #969ab0; font-size: 11px; margin-bottom: 6px; }
            QCheckBox { color: #e8eaf2; font-size: 12px; }
            QLineEdit, QComboBox { background: #272934; color: white; border: 1px solid #404354; border-radius: 6px; padding: 5px; }
            QPushButton { background: #2d303c; color: white; border: 1px solid #46495c; border-radius: 6px; padding: 6px 14px; }
            QPushButton:hover { background: #3a7bd5; border-color: #3a7bd5; }
        """)

        main = QVBoxLayout(self)
        self.tabs = QTabWidget()

        self.t_app = QWidget()
        self.f_app = QFormLayout(self.t_app)

        self.preset_combo = QComboBox()
        self.preset_combo.addItem("— Custom / Atual —", "")
        for theme_name in READY_THEMES:
            self.preset_combo.addItem(theme_name, theme_name)
        self.preset_combo.currentIndexChanged.connect(self._on_preset_selected)
        self.f_app.addRow("Temas Prontos:", self.preset_combo)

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

        self.b_wall = QPushButton(self.cfg.get("wallpaper_path") or "Escolher Wallpaper...")
        self.b_wall.clicked.connect(self._pick_wallpaper)
        self.f_app.addRow("Wallpaper do Tema:", self.b_wall)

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

        self.cb_small_caps = QCheckBox("Fonte Small Caps")
        self.cb_small_caps.setChecked(bool(self.cfg.get("small_caps", True)))
        self.f_app.addRow("", self.cb_small_caps)

        self.cb_hide_hdr = QCheckBox("Esconder barra de título quando sem rato")
        self.cb_hide_hdr.setChecked(bool(self.cfg.get("hide_header_until_hover", False)))
        self.f_app.addRow("", self.cb_hide_hdr)

        self.cb_spotlight = QCheckBox("Efeito Spotlight ao passar o rato")
        self.cb_spotlight.setChecked(bool(self.cfg.get("spotlight", True)))
        self.f_app.addRow("", self.cb_spotlight)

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

        self.cb_mag_snap = QCheckBox("Magnetic Snap (alinhar entre caixas)")
        self.cb_mag_snap.setChecked(self.mgr.magnetic_snap)
        v_beh.addWidget(self.cb_mag_snap)

        self.cb_eco, self.desc_eco = make_opt()
        self.cb_eco.setChecked(self.mgr.eco_mode)

        self.cb_smart_ai = QCheckBox("IA Local leve (Opção A — sem tokens)")
        self.cb_smart_ai.setChecked(self.mgr.smart_organize)
        v_beh.addWidget(self.cb_smart_ai)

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

        self.lbl_webhook_row = QLabel()
        self.btn_webhook = QLineEdit(self.mgr.webhook_url)
        self.btn_webhook.setPlaceholderText("Webhook URL (Discord/Slack/Generic)")
        self.btn_webhook.setStyleSheet("background: #272934; color: white; border: 1px solid #404354; border-radius: 6px; padding: 5px;")
        self.f_gen.addRow(self.lbl_webhook_row, self.btn_webhook)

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

    def _on_preset_selected(self):
        name = self.preset_combo.currentData()
        if name and name in READY_THEMES:
            self.cfg.update(READY_THEMES[name])
            self.b_c1.setText(self.cfg.get("bg_color", "#18181e"))
            self.b_c2.setText(self.cfg.get("bg_color2", "#282644"))
            self.b_bc.setText(self.cfg.get("border_color", "#4e4f62"))
            self.opacity_slider.setValue(int(self.cfg.get("opacity", 170)))
            self.cb_small_caps.setChecked(bool(self.cfg.get("small_caps", True)))
            self.cb_spotlight.setChecked(bool(self.cfg.get("spotlight", True)))
            self._rebuild_combos()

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
        self.setWindowTitle(f"DeskBoxels v2.0 — {get_tr(lang, 'settings')}")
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

        self.lbl_webhook_row.setText("Webhook URL:")
        self.btn_webhook.setPlaceholderText("Webhook URL (Discord/Slack/Generic)")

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

    def _pick_wallpaper(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Wallpaper", "", "Images (*.png *.jpg *.jpeg *.bmp)"
        )
        if path:
            self.cfg["wallpaper_path"] = path
            self.b_wall.setText(os.path.basename(path))
            apply_system_wallpaper(path)

    def _pick_mirror_folder(self):
        folder = QFileDialog.getExistingDirectory(self, get_tr(self.temp_lang, "btn_choose_folder"), self.temp_mirror)
        if folder:
            self.temp_mirror = folder
            self.btn_mirror.setText(folder)

    def _reset_remove_mode(self):
        self.mgr.always_remove_mode = "remove_only"
        self.mgr.always_delete_box = False
        self.mgr.save_state()
        QMessageBox.information(self, "DeskBoxels", get_tr(self.temp_lang, "msg_reset_remove"))

    def apply_changes(self):
        self.mgr.push_undo_snapshot()
        self.box.raw_title = self.title_edit.text().strip() or None
        self.cfg["title_align"] = self.align_combo.currentData() or "left"
        self.cfg["badge_mode"] = self.badge_combo.currentData() or "title_counter"
        self.cfg["bg_mode"] = self.bg_mode.currentData() or "solid"
        self.cfg["opacity"] = self.opacity_slider.value()
        self.cfg["border_mode"] = self.border_mode.currentData() or "solid"
        self.cfg["small_caps"] = self.cb_small_caps.isChecked()
        self.cfg["hide_header_until_hover"] = self.cb_hide_hdr.isChecked()
        self.cfg["spotlight"] = self.cb_spotlight.isChecked()

        if self.cfg.get("wallpaper_path"):
            apply_system_wallpaper(self.cfg["wallpaper_path"])

        self.box.style_cfg = dict(self.cfg)
        self.box.show_search = self.cb_search.isChecked()
        self.box.is_locked = self.cb_lock.isChecked()
        self.box.auto_hide = self.cb_autohide.isChecked()
        self.box.mirrored_folder = self.temp_mirror or None
        self.box.load_bg_pixmap()

        self.mgr.last_style_cfg = dict(self.cfg)
        self.mgr.last_show_search = self.box.show_search
        self.mgr.webhook_url = self.btn_webhook.text().strip()

        self.mgr.move_from_desktop = self.cb_move_desktop.isChecked()
        self.mgr.show_counter = self.cb_counter.isChecked()
        self.mgr.snap_grid = self.cb_snap.isChecked()
        self.mgr.magnetic_snap = self.cb_mag_snap.isChecked()
        self.mgr.eco_mode = self.cb_eco.isChecked()
        self.mgr.smart_organize = self.cb_smart_ai.isChecked()
        self.mgr.lang = self.temp_lang
        ensure_windows_integration(self.mgr.lang)

        for b in self.mgr.boxes:
            b.reload_items()
            b.refresh_ui()
            b.update()
        self.mgr.refresh_tray_menu()
        self.mgr.save_state()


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


class RemoveItemDialog(QDialog):
    """Diálogo para remover item: mover para o Desktop ou remover apenas da lista."""

    def __init__(self, parent_box, item_name: str, move_to_desktop: bool = False):
        super().__init__(parent_box)
        self.parent_box = parent_box
        self.move_to_desktop = move_to_desktop
        self.dont_ask_cb = None
        self.setWindowTitle(parent_box.tr("remove_dialog_title"))
        self.setStyleSheet("""
            QDialog { background-color: #1e1e24; color: white; font-family: "Segoe UI"; }
            QLabel { color: white; font-size: 12px; }
            QCheckBox { color: #d0d0dc; font-size: 11px; }
            QPushButton { background: #2e2e38; color: white; border: 1px solid #454554; border-radius: 6px; padding: 6px 14px; }
            QPushButton#danger:hover { background: #c0392b; border-color: #c0392b; }
            QPushButton:hover { background: #3a7bd5; border-color: #3a7bd5; }
        """)
        layout = QVBoxLayout(self)
        msg = QLabel(parent_box.tr("remove_dialog_msg").format(name=item_name))
        msg.setWordWrap(True)
        layout.addWidget(msg)

        self.rb_desktop = QCheckBox(parent_box.tr("move_desktop"))
        self.rb_desktop.setChecked(move_to_desktop)
        layout.addWidget(self.rb_desktop)

        self.rb_remove_only = QCheckBox(parent_box.tr("remove_only"))
        self.rb_remove_only.setChecked(not move_to_desktop)
        self.rb_remove_only.toggled.connect(lambda v: self.rb_desktop.setChecked(not v) if v else None)
        self.rb_desktop.toggled.connect(lambda v: self.rb_remove_only.setChecked(not v) if v else None)
        layout.addWidget(self.rb_remove_only)

        self.dont_ask_cb = QCheckBox(parent_box.tr("dont_ask_again"))
        layout.addWidget(self.dont_ask_cb)

        btns = QHBoxLayout()
        btn_ok = QPushButton(parent_box.tr("save"))
        btn_cancel = QPushButton(parent_box.tr("cancel"))
        btn_ok.clicked.connect(self.accept)
        btn_cancel.clicked.connect(self.reject)
        btns.addStretch()
        btns.addWidget(btn_ok)
        btns.addWidget(btn_cancel)
        layout.addLayout(btns)

    def accept(self):
        self.move_to_desktop = self.rb_desktop.isChecked()
        super().accept()


class DropListWidget(QListWidget):
    def __init__(self, parent_box):
        super().__init__(parent_box)
        self.parent_box = parent_box
        self.setAcceptDrops(True)
        self.viewport().setAcceptDrops(True)
        self.setDragEnabled(True)
        self.setDragDropMode(QListWidget.DragDropMode.DropOnly)
        self.setDefaultDropAction(Qt.DropAction.CopyAction)
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self.on_item_menu)
        self.itemDoubleClicked.connect(self.open_item)

    def startDrag(self, supportedActions):
        item = self.currentItem()
        if not item:
            return
        path = item.data(Qt.ItemDataRole.UserRole)
        if not path or not os.path.exists(path):
            return
        mime_data = QMimeData()
        mime_data.setUrls([QUrl.fromLocalFile(path)])
        drag = QDrag(self)
        drag.setMimeData(mime_data)
        drag.exec(supportedActions)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.setDropAction(Qt.DropAction.CopyAction)
            event.acceptProposedAction()
        else:
            event.ignore()

    def dragMoveEvent(self, event):
        if event.mimeData().hasUrls():
            event.setDropAction(Qt.DropAction.CopyAction)
            event.acceptProposedAction()
        else:
            event.ignore()

    def dropEvent(self, event):
        if event.mimeData().hasUrls():
            for url in event.mimeData().urls():
                local_path = url.toLocalFile()
                if local_path:
                    self.parent_box.ingest_path(local_path)
            event.setDropAction(Qt.DropAction.CopyAction)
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
        self._hover_pos = QPoint(-200, -200)
        self._is_hovered = False
        self.note_reminders = list(data.get("note_reminders", []))

        data = data or {}
        self.box_type = data.get("box_type", "normal")
        self.raw_title = data.get("title")
        self.items_paths = list(data.get("items", []))
        self.starred_paths = list(data.get("starred", []))
        self.item_tags = dict(data.get("item_tags", {}))
        self.note_text = data.get("note_text", "")
        self.mirrored_folder = data.get("mirrored_folder")
        self.is_locked = bool(data.get("is_locked", False))
        self.auto_hide = bool(data.get("auto_hide", False))
        self.show_search = bool(data.get("show_search", app_manager.last_show_search))
        self.saved_height = int(data.get("height", 260))
        self.base_dir = data.get("base_dir") or os.path.join(app_manager.profile_dir, "items")
        os.makedirs(self.base_dir, exist_ok=True)

        default_style = dict(app_manager.last_style_cfg or DEFAULT_STYLE_CFG)
        merged_style = dict(DEFAULT_STYLE_CFG)
        merged_style.update(default_style)
        merged_style.update(data.get("style_cfg", {}))
        self.style_cfg = merged_style

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowStaysOnBottomHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setMouseTracking(True)
        self.resize(int(data.get("width", 310)), self.saved_height)
        self.move(int(data.get("x", 120)), int(data.get("y", 120)))
        self.setAcceptDrops(True)

        self.outer = QVBoxLayout(self)
        self.outer.setContentsMargins(10, 10, 10, 10)
        self.outer.setSpacing(6)

        self.header_widget = QWidget()
        header = QHBoxLayout(self.header_widget)
        header.setContentsMargins(0, 0, 0, 0)
        header.setSpacing(6)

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
        self.outer.addWidget(self.header_widget)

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

        self.sys_label = QLabel("")
        self.sys_label.setWordWrap(True)
        self.sys_label.setStyleSheet('color:rgba(255,255,255,235); font-family:"Consolas"; font-size:11px; padding:4px;')
        cl.addWidget(self.sys_label)

        self.outer.addWidget(self.content_area)

        self.anim_timer = QTimer(self)
        self.anim_timer.timeout.connect(self._tick)
        self.anim_timer.start(65)

        self.sys_timer = QTimer(self)
        self.sys_timer.timeout.connect(self._refresh_system_widget)
        if self.box_type == "system" and self.app_manager.hw_monitor:
            self.sys_timer.start(1500)

        self.load_bg_pixmap()
        self.reload_items()
        self.refresh_ui()
        if self.box_type == "system":
            self._refresh_system_widget()
        self._setup_widget_content()

    def _refresh_system_widget(self):
        if self.box_type != "system" or not self.app_manager.hw_monitor or self.is_collapsed or self.app_manager.eco_mode:
            return
        snap = self.app_manager.hw_monitor.snapshot(per_core=False)
        cpu = snap.get("cpu", {}).get("total", 0.0)
        ram = snap.get("ram", {})
        net = snap.get("net", {})
        temps = snap.get("temps", {})
        temp_part = ""
        if temps:
            k, v = next(iter(temps.items()))
            temp_part = f"\n{k}: {v}°C"
        self.sys_label.setText(
            f"CPU: {cpu}%\n"
            f"RAM: {ram.get('percent', 0.0)}% ({ram.get('used_gb', 0)}/{ram.get('total_gb', 0)} GB)\n"
            f"NET: ↓{net.get('down_kbs', 0)} KB/s  ↑{net.get('up_kbs', 0)} KB/s"
            f"{temp_part}"
        )

    def _setup_widget_content(self):
        """Setup widget v2.0 content inside the box (replaces old dialog-based widgets)."""
        import widgets_suite as ws

        widget_box_types = {
            "stream_deck", "drip_player", "qr_share", "quick_calc",
            "color_picker", "quick_timer", "window_deck", "drop_zone", "weather",
        }

        if self.box_type not in widget_box_types:
            return

        # Hide standard box content for widget boxes
        self.search_bar.setVisible(False)
        self.item_list.setVisible(False)
        self.notes_edit.setVisible(False)
        self.hint_label.setVisible(False)
        self.sys_label.setVisible(False)

        # Create widget instance
        self.widget_instance = None
        try:
            if self.box_type == "stream_deck":
                self.widget_instance = ws.StreamDeckWidget(self.content_area)
            elif self.box_type == "drip_player":
                self.widget_instance = ws.DripMiniPlayerWidget(self.content_area)
            elif self.box_type == "qr_share":
                self.widget_instance = ws.MobileQRWidget(self.content_area)
            elif self.box_type == "quick_calc":
                self.widget_instance = ws.QuickCalcConverterWidget(self.content_area)
            elif self.box_type == "color_picker":
                self.widget_instance = ws.ColorPickerWidget(self.content_area)
            elif self.box_type == "quick_timer":
                self.widget_instance = ws.QuickTimerWidget(self.content_area)
            elif self.box_type == "window_deck":
                self.widget_instance = ws.WindowDeckWidget(self.content_area)
            elif self.box_type == "drop_zone":
                self.widget_instance = ws.DropZoneWidget(self.content_area)
            elif self.box_type == "weather":
                self.widget_instance = ws.WeatherWidget("Porto", self.content_area)

            if self.widget_instance:
                cl = self.content_area.layout()
                cl.addWidget(self.widget_instance)
                self.widget_instance.show()
        except Exception as exc:
            print(f"[DeskBoxels] Error setting up widget {self.box_type}: {exc}")

    def _toggle_lock_quick(self):
        self.is_locked = not self.is_locked
        self.refresh_ui()
        self.app_manager.save_state()

    def _on_note_changed(self):
        self.note_text = self.notes_edit.toPlainText()
        self.app_manager.save_state()

    def _check_note_reminders(self):
        """Verifica se há lembretes de notas para disparar."""
        if self.box_type != "notes":
            return
        now = time.time()
        reminders = self.note_reminders or []
        due = [r for r in reminders if r.get("due") and now >= r["due"] and not r.get("fired")]
        for r in due:
            r["fired"] = True
            self.app_manager.tray.showMessage(
                "DeskBoxels — Note Reminder",
                r.get("text", "Note reminder"),
                QSystemTrayIcon.MessageIcon.Information,
                5000,
            )
            wh = self.app_manager.config.get("webhook_url", "")
            if wh:
                send_webhook_notification(wh, "DeskBoxels Note Reminder", r.get("text", "Note reminder"))
        if due:
            self.app_manager.save_state()

    def _tick(self):
        if self.is_collapsed:
            return
        if self.app_manager.eco_mode:
            return
        if self.style_cfg.get("border_mode") == "rotating_rainbow":
            self.border_angle = (self.border_angle + 4.0) % 360.0
            self.update()
        self._check_note_reminders()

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

        if self.style_cfg.get("spotlight", True) and not self.app_manager.eco_mode and self._is_hovered:
            spot = QRadialGradient(QRectF(self._hover_pos.x(), self._hover_pos.y(), 110, 110).center(), 110)
            spot.setColorAt(0.0, QColor(255, 255, 255, 34))
            spot.setColorAt(1.0, QColor(255, 255, 255, 0))
            p.fillPath(path, spot)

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
        widget_titles = {
            "stream_deck": "Stream Deck",
            "drip_player": "Drip Mini-Player",
            "qr_share": "QR Code (Mobile)",
            "quick_calc": "Quick Calc / Converter",
            "color_picker": "Color Picker",
            "quick_timer": "Quick Timer",
            "window_deck": "Window Deck",
            "drop_zone": "Drop Zone",
            "weather": "Weather",
        }
        if self.box_type in widget_titles:
            return self.raw_title or widget_titles[self.box_type]
        if self.box_type == "system":
            base = self.raw_title or "Hardware"
        elif self.box_type == "recycle":
            base = self.raw_title or self.tr("recycle_title")
        elif self.box_type == "notes":
            base = self.raw_title or self.tr("notes_title")
        else:
            base = self.raw_title or self.tr("default_title")

        badge_mode = self.style_cfg.get("badge_mode", "title_counter")
        if badge_mode == "dot":
            return ""
        count = len(self._recycle_entries) if self.box_type == "recycle" else len(self.items_paths)
        if badge_mode == "title_counter" and self.app_manager.show_counter and self.box_type in ("normal", "recycle"):
            return f"{base} ({count})"
        return base

    def ingest_path(self, src_path):
        norm = os.path.normpath(src_path)
        if not os.path.exists(norm) or self.box_type in ("notes", "system"):
            return
        self.app_manager.push_undo_snapshot()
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
            if self.app_manager.smart_organize and self.app_manager.smart_ai:
                self.item_tags[norm] = self.app_manager.smart_ai.suggest_tag_color(norm)
            self.app_manager.stats["items_added"] = int(self.app_manager.stats.get("items_added", 0)) + 1
            self.reload_items()
            self.refresh_ui()

    def reload_items(self):
        self.item_list.clear()
        if self.box_type == "recycle":
            self._recycle_entries = list_windows_recycle_bin_items()
            for name, orig in self._recycle_entries:
                it = QListWidgetItem(f"🗑️ {format_clean_item_name(name)}")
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
                    it = QListWidgetItem(f"{icon}{format_clean_item_name(p)}")
                    it.setData(Qt.ItemDataRole.UserRole, p)
                    it.setToolTip(p)
                    self.item_list.addItem(it)
            self.apply_filter(self.search_bar.text())
            return

        valid = [os.path.normpath(p) for p in self.items_paths if os.path.exists(p)]
        valid.sort(key=lambda p: (0 if p in self.starred_paths else 1, format_clean_item_name(p).lower()))
        self.items_paths = valid
        for p in self.items_paths:
            star = "★ " if p in self.starred_paths else ""
            icon = "📁 " if os.path.isdir(p) else "📄 "
            tag_hex = self.item_tags.get(p)
            it = QListWidgetItem(f"{star}{icon}{format_clean_item_name(p)}")
            if tag_hex:
                it.setForeground(QColor(tag_hex))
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
        name = format_clean_item_name(path) if path else item.text()
        self.pending_remove_name = name

        # Se o utilizador escolheu "Accept always", aplica o modo predefinido sem perguntar
        always_mode = self.app_manager.always_remove_mode
        if always_mode == "remove_only":
            self._perform_remove_item(path, move_to_desktop=False)
            return
        if always_mode == "move_desktop":
            self._perform_remove_item(path, move_to_desktop=True)
            return

        # Caso contrário, mostra o diálogo de confirmação
        dlg = RemoveItemDialog(self, name, move_to_desktop=self.app_manager.move_from_desktop)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            if dlg.dont_ask_cb.isChecked():
                self.app_manager.always_remove_mode = "move_desktop" if dlg.move_to_desktop else "remove_only"
                self.app_manager.save_state()
            self._perform_remove_item(path, move_to_desktop=dlg.move_to_desktop)

    def _perform_remove_item(self, path, move_to_desktop: bool):
        self.app_manager.push_undo_snapshot()
        if path in self.items_paths:
            self.items_paths.remove(path)
        self.item_tags.pop(path, None)
        self.app_manager.stats["items_removed"] = int(self.app_manager.stats.get("items_removed", 0)) + 1

        if move_to_desktop and path and os.path.exists(path):
            desktop_dir = get_desktop_dir()
            dest = unique_dest_path(desktop_dir, os.path.basename(path))
            try:
                shutil.move(path, dest)
            except Exception as exc:
                QMessageBox.warning(self, self.tr("error_title"), self.tr("move_error").format(err=str(exc)))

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

    def _apply_small_caps_font(self, widget, base_px: int, bold: bool = False):
        f = QFont("Segoe UI")
        f.setPixelSize(base_px)
        f.setBold(bold)
        if self.style_cfg.get("small_caps", True):
            f.setCapitalization(QFont.Capitalization.SmallCaps)
        else:
            f.setCapitalization(QFont.Capitalization.MixedCase)
        widget.setFont(f)

    def refresh_ui(self):
        badge_mode = self.style_cfg.get("badge_mode", "title_counter")
        accent = self.style_cfg.get("border_color", "#3a7bd5")
        self.badge_dot.setVisible(badge_mode == "dot")
        self.badge_dot.setStyleSheet(f"color:{accent}; font-size:12px; padding-right:2px;")

        self.title_label.setText(self.get_display_title())
        self.title_label.setVisible(badge_mode != "dot")
        self._apply_small_caps_font(self.title_label, 13, bold=True)
        amap = {"left": Qt.AlignmentFlag.AlignLeft, "center": Qt.AlignmentFlag.AlignCenter, "right": Qt.AlignmentFlag.AlignRight}
        self.title_label.setAlignment(amap.get(self.style_cfg.get("title_align", "left"), Qt.AlignmentFlag.AlignLeft))

        if self.style_cfg.get("hide_header_until_hover", False):
            self.header_widget.setVisible(self._is_hovered)
        else:
            self.header_widget.setVisible(True)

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
        self.sys_label.setVisible(self.box_type == "system")

        if self.app_manager.privacy_share_mode and self.box_type == "notes":
            self.notes_edit.setPlainText("••• Modo Partilha Ativo •••")
            self.notes_edit.setReadOnly(True)
        elif self.box_type == "notes":
            self.notes_edit.setReadOnly(False)
            if self.notes_edit.toPlainText() != self.note_text:
                self.notes_edit.setPlainText(self.note_text)

        if self.box_type == "system":
            self.hint_label.setVisible(False)
            self.item_list.setVisible(False)
        elif self.box_type == "recycle":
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
        self._is_hovered = True
        if self.style_cfg.get("hide_header_until_hover", False):
            self.refresh_ui()
        if self.auto_hide and self.is_collapsed:
            self.toggle_collapse(False)
        self.update()
        super().enterEvent(event)

    def leaveEvent(self, event):
        self._is_hovered = False
        self._hover_pos = QPoint(-200, -200)
        if self.style_cfg.get("hide_header_until_hover", False):
            self.refresh_ui()
        if self.auto_hide and not self.is_collapsed:
            self.toggle_collapse(True)
        self.update()
        super().leaveEvent(event)

    def open_settings(self):
        dlg = SettingsDialog(self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            dlg.apply_changes()

    def open_language_dialog(self):
        dlg = LanguageSearchDialog(self, self.app_manager.lang)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            self.app_manager.push_undo_snapshot()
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

    def _apply_magnetic_snap(self, target_pos: QPoint) -> QPoint:
        x, y = target_pos.x(), target_pos.y()
        if self.app_manager.snap_grid:
            x = round(x / 20) * 20
            y = round(y / 20) * 20
        if not self.app_manager.magnetic_snap:
            return QPoint(x, y)

        threshold = 12
        gap = 8
        my_w, my_h = self.width(), self.height()
        for other in self.app_manager.boxes:
            if other is self or not other.isVisible():
                continue
            ox, oy, ow, oh = other.x(), other.y(), other.width(), other.height()
            if abs(x - ox) <= threshold:
                x = ox
            elif abs((x + my_w + gap) - ox) <= threshold:
                x = ox - my_w - gap
            elif abs(x - (ox + ow + gap)) <= threshold:
                x = ox + ow + gap

            if abs(y - oy) <= threshold:
                y = oy
            elif abs((y + my_h + gap) - oy) <= threshold:
                y = oy - my_h - gap
            elif abs(y - (oy + oh + gap)) <= threshold:
                y = oy + oh + gap
        return QPoint(x, y)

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
        menu.addAction("Nova Boxel Sistema (CPU/RAM/Net)", lambda: self.app_manager.create_box("system"))
        menu.addAction(self.tr("duplicate_box"), lambda: self.app_manager.duplicate_box(self))

        theme_m = menu.addMenu("Temas Prontos")
        for t_name in READY_THEMES:
            theme_m.addAction(t_name, lambda tn=t_name: self.app_manager.apply_ready_theme(tn, self))

        widgets_m = menu.addMenu("Widgets v2.0")
        for w_key, w_label in [
            ("stream_deck", self.tr("stream_deck")),
            ("drip_player", self.tr("drip_player")),
            ("qr_share", self.tr("qr_share")),
            ("quick_calc", self.tr("quick_calc")),
            ("color_picker", self.tr("color_picker_tool")),
            ("quick_timer", self.tr("quick_timer")),
            ("window_deck", self.tr("window_deck")),
            ("drop_zone", self.tr("drop_zone")),
            ("weather", "Weather"),
        ]:
            widgets_m.addAction(w_label, lambda wk=w_key: self.app_manager.create_widget_box(wk))

        menu.addSeparator()

        # Auto-categorização para esta caixa (se for normal)
        if self.box_type == "normal":
            cat_m = menu.addMenu("📂 Auto-Category (Downloads Organizer)")
            for cat_name, cat_key in [
                ("Images", "images"), ("Documents", "docs"), ("Archives", "archives"),
                ("Media", "media"), ("Code", "code"), ("None", "none"),
            ]:
                cat_m.addAction(cat_name, lambda ck=cat_key: self._set_auto_cat(ck))

        menu.addSeparator()
        search_m = menu.addMenu("🔍 Desktop Search")
        search_m.addAction("Search Desktop Files...", lambda: self.app_manager.desktop_search_from_box(self))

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
        menu.addAction(self.tr("command_palette"), self.app_manager.open_command_palette)
        menu.addAction("Desfazer (Ctrl+Z)", self.app_manager.undo)
        menu.addAction(self.tr("panic_button"), self.app_manager.toggle_panic_button)
        menu.addAction(self.tr("language"), self.open_language_dialog)
        menu.addAction(self.tr("settings"), self.open_settings)
        menu.addAction(self.tr("delete_box"), self.request_delete_self)
        menu.addAction(self.tr("exit"), self.app_manager.quit_app)

        menu.exec(global_pos or self.menu_btn.mapToGlobal(QPoint(0, self.menu_btn.height())))

    def _set_auto_cat(self, category: str):
        if category == "none":
            self.style_cfg.pop("_auto_cat", None)
        else:
            self.style_cfg["_auto_cat"] = category
        self.refresh_ui()
        self.app_manager.save_state()

    def _sort(self, by):
        self.app_manager.push_undo_snapshot()
        if by == "name":
            self.items_paths.sort(key=lambda p: (0 if p in self.starred_paths else 1, format_clean_item_name(p).lower()))
        else:
            self.items_paths.sort(key=lambda p: (0 if os.path.isdir(p) else 1, os.path.splitext(p)[1].lower(), format_clean_item_name(p).lower()))
        self.reload_items()
        self.app_manager.save_state()

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls() and self.box_type not in ("notes", "system"):
            event.setDropAction(Qt.DropAction.CopyAction)
            event.acceptProposedAction()
        else:
            event.ignore()

    def dragMoveEvent(self, event):
        if event.mimeData().hasUrls() and self.box_type not in ("notes", "system"):
            event.setDropAction(Qt.DropAction.CopyAction)
            event.acceptProposedAction()
        else:
            event.ignore()

    def dropEvent(self, event):
        if event.mimeData().hasUrls() and self.box_type not in ("notes", "system"):
            for url in event.mimeData().urls():
                lp = url.toLocalFile()
                if lp:
                    self.ingest_path(lp)
            event.setDropAction(Qt.DropAction.CopyAction)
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
        self._hover_pos = event.position().toPoint()
        if event.buttons() == Qt.MouseButton.LeftButton and not self.is_locked:
            raw_pos = event.globalPosition().toPoint() - self.drag_pos
            self.move(self._apply_magnetic_snap(raw_pos))
            event.accept()
        elif self.style_cfg.get("spotlight", True) and not self.app_manager.eco_mode:
            self.update()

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
            "item_tags": self.item_tags,
            "note_text": self.note_text,
            "note_reminders": self.note_reminders,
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
        self.btn_panic = QPushButton("⚡")
        self.btn_box.clicked.connect(lambda: self.app_manager.create_box("normal"))
        self.btn_notes.clicked.connect(lambda: self.app_manager.create_box("notes"))
        self.btn_panic.clicked.connect(self.app_manager.toggle_panic_button)

        row.addWidget(self.btn_box)
        row.addWidget(self.btn_notes)
        row.addWidget(self.btn_panic)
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
        self.btn_panic.setToolTip(get_tr(lang, "panic_button"))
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

        self.hw_monitor = HardwareMonitor() if HardwareMonitor else None
        self.smart_ai = LocalSmartAI() if LocalSmartAI else None
        self.clipboard_monitor = ClipboardMonitor(callback=self._on_clipboard_change) if sys.platform == "win32" else None
        self.undo_stack = []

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
        self.magnetic_snap = True
        self.focus_mode = False
        self.privacy_share_mode = False
        self.smart_organize = True
        self.stats = {"items_added": 0, "items_removed": 0, "boxes_deleted": 0}

        icon_for_tray = self.app_icon if not self.app_icon.isNull() else self.qt_app.style().standardIcon(
            self.qt_app.style().StandardPixmap.SP_ComputerIcon
        )
        self.tray = QSystemTrayIcon(icon_for_tray, self.qt_app)
        self.tray.setToolTip("DeskBoxels v2.0")
        self.tray_menu = QMenu()
        self.tray.setContextMenu(self.tray_menu)
        self.tray.show()

        self.quick_bar = QuickCreateBar(self)
        self.quick_bar.show()

        self._shortcut_new_box = QShortcut(QKeySequence("Ctrl+Alt+B"), self.quick_bar)
        self._shortcut_new_box.activated.connect(lambda: self.create_box("normal"))

        self._shortcut_undo = QShortcut(QKeySequence("Ctrl+Z"), self.quick_bar)
        self._shortcut_undo.activated.connect(self.undo)

        self._shortcut_palette = QShortcut(QKeySequence("Ctrl+K"), self.quick_bar)
        self._shortcut_palette.activated.connect(self.open_command_palette)

        self._load_active_profile(active_folder)

        if self.hw_monitor:
            for dk in self.hw_monitor.get_disks_usage():
                if float(dk.get("free_gb", 999)) < 15.0:
                    self.tray.showMessage(
                        "DeskBoxels v2.0",
                        f"Pouco espaço em {dk.get('mount')}: {dk.get('free_gb')} GB livres.",
                        QSystemTrayIcon.MessageIcon.Warning,
                        5000,
                    )

        if not self.config.get("tour_shown", False):
            self.show_tour()
            self.config["tour_shown"] = True
            self.save_state()

        self._start_download_watcher()

        if self.clipboard_monitor:
            self.clipboard_monitor.start(self)

        self._theme_timer = QTimer(self.qt_app)
        self._theme_timer.timeout.connect(self._check_theme_change)
        self._theme_timer.start(5000)  # verifica a cada 5 segundos
        self._last_light_theme = is_windows_light_theme()

    def open_suite_widget(self, widget_key: str):
        try:
            import widgets_suite as ws
        except Exception as exc:
            QMessageBox.warning(None, "DeskBoxels v2.0", f"Erro ao carregar widgets_suite.py:\n{exc}")
            return

        mapping = {
            "stream_deck": (get_tr(self.lang, "stream_deck"), ws.StreamDeckWidget),
            "drip_player": (get_tr(self.lang, "drip_player"), ws.DripMiniPlayerWidget),
            "mini_notes": (self.tr("notes_title") if hasattr(self, "tr") else "Mini Notas", lambda: ws.MiniNotesWidget("")),
            "weather": ("Meteorologia", lambda: ws.WeatherWidget("Porto")),
            "window_deck": (get_tr(self.lang, "window_deck"), ws.WindowDeckWidget),
            "drop_zone": (get_tr(self.lang, "drop_zone"), ws.DropZoneWidget),
            "weather": ("Meteorologia", lambda: ws.WeatherWidget("Porto")),
            "qr_share": (get_tr(self.lang, "qr_share"), ws.MobileQRWidget),
            "quick_calc": (get_tr(self.lang, "quick_calc"), ws.QuickCalcConverterWidget),
            "color_picker": (get_tr(self.lang, "color_picker_tool"), ws.ColorPickerWidget),
            "quick_timer": (get_tr(self.lang, "quick_timer"), ws.QuickTimerWidget),
        }
        entry = mapping.get(widget_key)
        if not entry:
            return
        title, factory = entry
        win = QDialog()
        win.setWindowTitle(f"DeskBoxels v2.0 — {title}")
        win.setStyleSheet("QDialog { background: #161922; color: white; }")
        lay = QVBoxLayout(win)
        lay.addWidget(factory())
        win.resize(360, 250)
        win.exec()

    def push_undo_snapshot(self):
        snap = {
            "boxes": [b.to_dict() for b in self.boxes],
            "style_cfg": dict(self.last_style_cfg),
            "lang": self.lang,
        }
        self.undo_stack.append(copy.deepcopy(snap))
        if len(self.undo_stack) > 15:
            self.undo_stack.pop(0)

    def undo(self):
        if not self.undo_stack:
            return
        snap = self.undo_stack.pop()
        self.lang = snap.get("lang", self.lang)
        self.last_style_cfg = dict(snap.get("style_cfg", DEFAULT_STYLE_CFG))
        self._clear_boxes()
        for bd in snap.get("boxes", []):
            b = DeskBox(self, bd)
            if self.boxes_visible:
                b.show()
            self.boxes.append(b)
        self.refresh_tray_menu()
        self.save_state()

    def toggle_panic_button(self):
        self.toggle_all_boxes()

    def toggle_focus_mode(self):
        self.focus_mode = not self.focus_mode
        for b in self.boxes:
            if b.box_type != "notes":
                b.toggle_collapse(self.focus_mode)

    def toggle_privacy_mode(self):
        self.privacy_share_mode = not self.privacy_share_mode
        for b in self.boxes:
            b.refresh_ui()

    def toggle_small_caps_all(self):
        cur = bool(self.last_style_cfg.get("small_caps", True))
        self.last_style_cfg["small_caps"] = not cur
        for b in self.boxes:
            b.style_cfg["small_caps"] = not cur
            b.refresh_ui()
        self.save_state()

    def apply_ready_theme(self, theme_name: str, target_box=None):
        preset = READY_THEMES.get(theme_name)
        if not preset:
            return
        self.push_undo_snapshot()
        boxes_to_update = [target_box] if target_box else self.boxes
        for b in boxes_to_update:
            if b:
                b.style_cfg.update(preset)
                b.load_bg_pixmap()
                b.refresh_ui()
                b.update()
        if not target_box:
            self.last_style_cfg.update(preset)
        if preset.get("wallpaper_path"):
            apply_system_wallpaper(preset["wallpaper_path"])
        self.save_state()

    def show_stats_dialog(self):
        total_items = sum(len(b.items_paths) for b in self.boxes)
        txt = (
            f"Caixas ativas: {len(self.boxes)}\n"
            f"Itens guardados: {total_items}\n"
            f"Itens adicionados: {self.stats.get('items_added', 0)}\n"
            f"Itens removidos: {self.stats.get('items_removed', 0)}\n"
            f"Caixas apagadas: {self.stats.get('boxes_deleted', 0)}"
        )
        QMessageBox.information(None, "DeskBoxels v2.0 — Estatísticas", txt)

    def open_command_palette(self):
        dlg = CommandPaletteDialog(self, self.quick_bar)
        dlg.exec()

    def run_command_action(self, act_id: str):
        if act_id == "create_box":
            self.create_box("normal")
        elif act_id == "undo":
            self.undo()
        elif act_id == "panic":
            self.toggle_panic_button()
        elif act_id == "focus":
            self.toggle_focus_mode()
        elif act_id == "eco":
            self.eco_mode = not self.eco_mode
            self.save_state()
        elif act_id == "privacy":
            self.toggle_privacy_mode()
        elif act_id == "small_caps":
            self.toggle_small_caps_all()
        elif act_id == "stats":
            self.show_stats_dialog()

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
        elif cmd == "ADD_ITEM":
            self.add_item_to_box()

    def _clear_boxes(self):
        for b in self.boxes:
            b.anim_timer.stop()
            b.sys_timer.stop()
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
        self.move_from_desktop = bool(self.config.get("move_from_desktop", False))
        self.always_remove_mode = self.config.get("always_remove_mode", "remove_only")
        self.always_delete_box = bool(self.config.get("always_delete_box", False))
        self.snap_grid = bool(self.config.get("snap_grid", False))
        self.magnetic_snap = bool(self.config.get("magnetic_snap", True))
        self.eco_mode = bool(self.config.get("eco_mode", False))
        self.focus_mode = bool(self.config.get("focus_mode", False))
        self.privacy_share_mode = bool(self.config.get("privacy_share_mode", False))
        self.smart_organize = bool(self.config.get("smart_organize", True))
        self.webhook_url = self.config.get("webhook_url", "")
        merged_last = dict(DEFAULT_STYLE_CFG)
        merged_last.update(self.config.get("last_style_cfg", {}))
        self.last_style_cfg = merged_last
        self.last_show_search = bool(self.config.get("last_show_search", False))
        self.stats = dict(self.config.get("stats", {"items_added": 0, "items_removed": 0, "boxes_deleted": 0}))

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
        self.tray_menu.addAction("Nova Boxel Sistema", lambda: self.create_box("system"))
        self.tray_menu.addSeparator()
        self.tray_menu.addAction(get_tr(self.lang, "command_palette"), self.open_command_palette)
        self.tray_menu.addAction("Desfazer (Ctrl+Z)", self.undo)
        self.tray_menu.addAction(get_tr(self.lang, "panic_button"), self.toggle_panic_button)
        self.tray_menu.addAction(get_tr(self.lang, "focus_mode"), self.toggle_focus_mode)
        self.tray_menu.addAction("Estatísticas", self.show_stats_dialog)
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
        self.push_undo_snapshot()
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

    def auto_organize_downloads(self):
        """Move novos ficheiros da pasta Downloads para caixas existentes com base na extensão."""
        downloads = os.path.join(os.path.expanduser("~"), "Downloads")
        if not os.path.exists(downloads):
            return
        # Extensões por categoria
        cat_exts = {
            "images": [".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp", ".svg", ".ico"],
            "docs": [".pdf", ".doc", ".docx", ".txt", ".md", ".rtf", ".odt", ".xls", ".xlsx", ".csv", ".ppt", ".pptx"],
            "archives": [".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz"],
            "media": [".mp3", ".wav", ".flac", ".ogg", ".mp4", ".mkv", ".avi", ".mov", ".webm"],
            "code": [".py", ".js", ".ts", ".html", ".css", ".json", ".xml", ".c", ".cpp", ".cs", ".java", ".go", ".rs"],
        }
        moved = 0
        for entry in os.listdir(downloads):
            src = os.path.join(downloads, entry)
            if not os.path.isfile(src):
                continue
            ext = os.path.splitext(entry)[1].lower()
            cat = None
            for c, exts in cat_exts.items():
                if ext in exts:
                    cat = c
                    break
            if not cat:
                continue
            # Procurar uma caixa normal existente que corresponda
            for b in self.boxes:
                if b.box_type == "normal" and b.style_cfg.get("_auto_cat") == cat:
                    if src not in b.items_paths:
                        b.items_paths.append(src)
                        if self.smart_organize and self.smart_ai:
                            b.item_tags[src] = self.smart_ai.suggest_tag_color(src)
                        b.reload_items()
                        b.refresh_ui()
                        moved += 1
                    break
        if moved:
            self.save_state()

    def desktop_search_from_box(self, source_box=None):
        """Pesquisa global no Desktop e permite adicionar resultados a uma caixa."""
        from PyQt6.QtWidgets import QInputDialog
        query, ok = QInputDialog.getText(
            None, "Desktop Search", "Search files/folders on Desktop:",
        )
        if not ok or not query.strip():
            return
        results = search_desktop_files(query.strip())
        if not results:
            QMessageBox.information(None, "Desktop Search", f"No results for '{query}'.")
            return
        # Perguntar para qual caixa adicionar
        if not self.boxes:
            QMessageBox.information(None, "Desktop Search", "No boxes available.")
            return
        box_names = [b.get_display_title() or f"Box {i}" for i, b in enumerate(self.boxes)]
        box_idx, ok = QInputDialog.getItem(
            None, "Desktop Search", "Add results to box:", box_names, 0, False
        )
        if not ok:
            return
        target_box = self.boxes[box_names.index(box_idx)]
        added = 0
        for path in results:
            if path not in target_box.items_paths:
                target_box.items_paths.append(path)
                if self.smart_organize and self.smart_ai:
                    target_box.item_tags[path] = self.smart_ai.suggest_tag_color(path)
                added += 1
        if added:
            target_box.reload_items()
            target_box.refresh_ui()
            target_box.app_manager.save_state()
            QMessageBox.information(
                None, "Desktop Search", f"Added {added} item(s) to '{target_box.get_display()}'."
            )

    def create_widget_box(self, widget_key: str):
        self.push_undo_snapshot()
        self.boxes_visible = True
        self.quick_bar.show()
        new_data = {
            "box_type": widget_key,
            "style_cfg": dict(self.last_style_cfg),
            "show_search": self.last_show_search,
        }
        b = DeskBox(self, new_data)
        off = (len(self.boxes) % 8) * 32
        b.move(120 + off, 120 + off)
        b.show()
        self.boxes.append(b)
        self.save_state()

    def add_item_to_box(self):
        """Adiciona um item (passado via --add-item na linha de comando) a uma caixa."""
        # Usa o último caminho no clipboard ou pede ao utilizador
        from PyQt6.QtWidgets import QInputDialog
        clipboard_path = QApplication.clipboard().text().strip()
        default_path = clipboard_path if os.path.exists(clipboard_path) else ""
        path, ok = QInputDialog.getText(
            None, "Add to DeskBoxels", "File or folder path:",
            text=default_path,
        )
        if not ok or not path.strip():
            return
        path = path.strip()
        if not os.path.exists(path):
            QMessageBox.warning(None, "DeskBoxels", f"Path does not exist:\n{path}")
            return
        if not self.boxes:
            self.create_box("normal")
        # Adicionar à primeira caixa normal, ou pedir para escolher
        normal_boxes = [b for b in self.boxes if b.box_type == "normal"]
        if not normal_boxes:
            self.create_box("normal")
            normal_boxes = [self.boxes[-1]]
        target = normal_boxes[0]
        if len(normal_boxes) > 1:
            names = [b.get_display_title() or f"Box {i}" for i, b in enumerate(normal_boxes)]
            idx, ok2 = QInputDialog.getItem(None, "Add to DeskBoxels", "Select box:", names, 0, False)
            if ok2:
                target = normal_boxes[names.index(idx)]
        if path not in target.items_paths:
            target.items_paths.append(path)
            if self.smart_organize and self.smart_ai:
                target.item_tags[path] = self.smart_ai.suggest_tag_color(path)
            target.reload_items()
            target.refresh_ui()
            self.save_state()

    def duplicate_box(self, src_box):
        self.push_undo_snapshot()
        self.boxes_visible = True
        self.quick_bar.show()
        d = src_box.to_dict()
        d["x"] = int(d.get("x", 120)) + 28
        d["y"] = int(d.get("y", 120)) + 28
        d["style_cfg"] = dict(d.get("style_cfg", DEFAULT_STYLE_CFG))
        d["items"] = list(d.get("items", []))
        d["starred"] = list(d.get("starred", []))
        d["item_tags"] = dict(d.get("item_tags", {}))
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
        self.push_undo_snapshot()
        self.boxes.remove(box)
        self.stats["boxes_deleted"] = int(self.stats.get("boxes_deleted", 0)) + 1
        box.anim_timer.stop()
        box.sys_timer.stop()
        box.setParent(None)
        box.close()
        box.deleteLater()
        self.save_state()

    def export_config(self):
        path, _ = QFileDialog.getSaveFileName(None, "Export Config", "deskboxels_v2_backup.json", "JSON (*.json)")
        if path:
            self.save_state()
            with open(path, "w", encoding="utf-8") as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)

    def import_config(self):
        path, _ = QFileDialog.getOpenFileName(None, "Import Config", "", "JSON (*.json)")
        if path and os.path.exists(path):
            self.push_undo_snapshot()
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
        self.config["magnetic_snap"] = self.magnetic_snap
        self.config["eco_mode"] = self.eco_mode
        self.config["focus_mode"] = self.focus_mode
        self.config["privacy_share_mode"] = self.privacy_share_mode
        self.config["smart_organize"] = self.smart_organize
        self.config["last_style_cfg"] = dict(self.last_style_cfg)
        self.config["last_show_search"] = self.last_show_search
        self.config["webhook_url"] = getattr(self, "webhook_url", "")
        self.config["stats"] = dict(self.stats)
        self.config["boxes"] = [b.to_dict() for b in self.boxes]
        save_profile_config(self.profile_cfg_path, self.config)
        self.meta["active_profile"] = self.active_profile_folder
        self.meta["language"] = self.lang
        save_meta(self.meta)

    def quit_app(self):
        self.save_state()
        if hasattr(self, "download_timer"):
            self.download_timer.stop()
        if hasattr(self, "_theme_timer"):
            self._theme_timer.stop()
        if self.clipboard_monitor:
            self.clipboard_monitor.stop()
        for b in self.boxes:
            b.anim_timer.stop()
            b.sys_timer.stop()
        self.ipc_server.close()
        self.quick_bar.hide()
        self.tray.hide()
        self.qt_app.quit()

    def _on_clipboard_change(self, entry: dict):
        """Callback quando o clipboard muda."""
        # Armazenar no estado para as caixas de clipboard history mostrarem
        if not hasattr(self, "_clipboard_history"):
            self._clipboard_history = []
        self._clipboard_history.insert(0, entry)
        if len(self._clipboard_history) > 100:
            self._clipboard_history.pop()
        # Atualizar todas as caixas de tipo clipboard
        for b in self.boxes:
            if b.box_type == "clipboard":
                b.reload_items()
                b.refresh_ui()

    def _check_theme_change(self):
        """Deteta mudança de tema Claro/Escuro do Windows e adapta os ícones de cadeado."""
        try:
            current = is_windows_light_theme()
            if current != self._last_light_theme:
                self._last_light_theme = current
                for b in self.boxes:
                    b.refresh_ui()
                    b.update()
        except Exception:
            pass

    def _start_download_watcher(self):
        """Verifica a pasta Downloads periodicamente para auto-organizar ficheiros."""
        self.download_timer = QTimer(self.qt_app)
        self.download_timer.timeout.connect(self.auto_organize_downloads)
        self.download_timer.start(30000)  # verifica a cada 30 segundos
        # Executa uma vez imediatamente
        self.auto_organize_downloads()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    if not acquire_single_instance_mutex():
        if "--new-box" in sys.argv:
            send_ipc_command("NEW_BOX")
        elif "--toggle-boxes" in sys.argv:
            send_ipc_command("TOGGLE_BOXES")
        elif "--add-item" in sys.argv:
            send_ipc_command("ADD_ITEM")
        sys.exit(0)

    app.setQuitOnLastWindowClosed(False)
    manager = DeskBoxelsApp(app)

    if "--new-box" in sys.argv:
        manager.create_box("normal")
    elif "--toggle-boxes" in sys.argv:
        manager.toggle_all_boxes()
    elif "--add-item" in sys.argv:
        manager.add_item_to_box()

    sys.exit(app.exec())
