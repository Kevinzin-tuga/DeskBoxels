import colorsys
import json
import os
import shutil
import subprocess
import sys
from PyQt6.QtCore import Qt, QPoint, QTimer, QRectF
from PyQt6.QtGui import (
    QAction,
    QBrush,
    QColor,
    QConicalGradient,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
)
from PyQt6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QDialog,
    QFileDialog,
    QFormLayout,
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

DEFAULT_FALLBACKS = {
    "delete_box": "Delete Box",
    "confirm_delete_box": "Delete '{title}'?",
}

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
        "delete_box": "Delete Box",
        "confirm_delete_box": "Delete '{title}'?",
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
        "collapse": "Collapse / Expand",
        "exit": "Exit DeskBoxels",
        "search_placeholder": "Search items...",
        "empty_hint": "Drag files, folders or apps here\n(Right-click for menu)",
        "recycle_hint": "Drag items here to send to\nWindows Recycle Bin",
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
        "move_error": "Could not move item:\n{err}",
        "tour_title": "Welcome to DeskBoxels!",
        "tour_text": "Drag files into a Box, double-click to collapse, and open Settings to customize.",
        "save": "Save",
        "copy_hex": "Copy",
        "picker_title": "Color Picker",
        "language": "Language",
        "search_language": "Type a language name or code...",
        "select_language": "Select Language",
    }
    TRANSLATIONS = {"en": dict(BASE_EN)}

CONFIG_FILE = os.path.join(os.path.expanduser("~"), "Documents", "DeskBoxels_Config.json")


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


def send_to_windows_recycle_bin(path):
    norm = os.path.normpath(path)
    if sys.platform == "win32":
        try:
            ps_cmd = (
                "Add-Type -AssemblyName Microsoft.VisualBasic; "
                f"[Microsoft.VisualBasic.FileIO.FileSystem]::DeleteFile('{norm}', "
                "'OnlyErrorDialogs', 'SendToRecycleBin')"
            )
            if os.path.isdir(norm):
                ps_cmd = (
                    "Add-Type -AssemblyName Microsoft.VisualBasic; "
                    f"[Microsoft.VisualBasic.FileIO.FileSystem]::DeleteDirectory('{norm}', "
                    "'OnlyErrorDialogs', 'SendToRecycleBin')"
                )
            subprocess.run(["powershell", "-NoProfile", "-Command", ps_cmd], check=True)
            return True
        except Exception:
            return False
    return False


def open_windows_recycle_bin():
    if sys.platform == "win32":
        try:
            os.startfile("shell:RecycleBinFolder")
        except Exception:
            pass


def ensure_autostart_windows():
    if sys.platform != "win32":
        return
    try:
        import winreg

        exe_path = os.path.abspath(sys.argv[0])
        if exe_path.lower().endswith(".exe"):
            cmd = f'"{exe_path}"'
        else:
            cmd = f'"{sys.executable}" "{exe_path}"'
        run_key = r"Software\Microsoft\Windows\CurrentVersion\Run"
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, run_key, 0, winreg.KEY_SET_VALUE) as key:
            winreg.SetValueEx(key, "DeskBoxels", 0, winreg.REG_SZ, cmd)
    except Exception:
        pass


def load_config():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                if isinstance(data, dict):
                    return data
        except Exception:
            pass
    return {
        "language": "en",
        "show_counter": True,
        "always_remove_mode": None,
        "snap_grid": False,
        "eco_mode": False,
        "tour_shown": False,
        "boxes": [],
    }


def save_config(cfg):
    try:
        os.makedirs(os.path.dirname(CONFIG_FILE), exist_ok=True)
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2, ensure_ascii=False)
    except Exception:
        pass


# ==========================================
# LANGUAGE SEARCH DIALOG (SINGLE LANGUAGE PICKER)
# ==========================================
class LanguageSearchDialog(QDialog):
    def __init__(self, parent, current_lang="en"):
        super().__init__(parent)
        self.selected_lang = current_lang
        t = TRANSLATIONS.get(current_lang, BASE_EN)
        self.setWindowTitle(f"{t.get('select_language', 'Select Language')} ({len(TRANSLATIONS)})")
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
        self.search_box.setPlaceholderText(t.get("search_language", "Type a language name or code..."))
        self.search_box.textChanged.connect(self._populate)
        layout.addWidget(self.search_box)

        self.lang_list = QListWidget()
        self.lang_list.itemDoubleClicked.connect(self._confirm_selection)
        layout.addWidget(self.lang_list)

        btns = QHBoxLayout()
        btn_ok = QPushButton(t.get("save", "Save"))
        btn_cancel = QPushButton(t.get("cancel", "Cancel"))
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


# ==========================================
# COLOR PICKER
# ==========================================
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
        self.sv.hue, self.sv.sat, self.sv.val = max(0.0, h), s, v
        top.addWidget(self.sv)
        layout.addLayout(top)

        self.hue_slider = QSlider(Qt.Orientation.Horizontal)
        self.hue_slider.setRange(0, 359)
        self.hue_slider.setValue(int(max(0.0, h) * 359))
        self.hue_slider.valueChanged.connect(self._on_hue)
        layout.addWidget(self.hue_slider)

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

    def _on_hue(self, val):
        self.sv.hue = val / 359.0
        self.sv.update()
        self.sync_from_hsv()

    def _on_hex(self):
        c = QColor(self.hex_edit.text().strip())
        if c.isValid():
            h, s, v, _ = c.getHsvF()
            self.sv.hue, self.sv.sat, self.sv.val = max(0.0, h), s, v
            self.hue_slider.blockSignals(True)
            self.hue_slider.setValue(int(max(0.0, h) * 359))
            self.hue_slider.blockSignals(False)
            self.sv.update()
            self.sync_from_hsv()

    def sync_from_hsv(self):
        c = QColor.fromHsvF(self.sv.hue, self.sv.sat, self.sv.val)
        self.selected_color = c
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


# ==========================================
# SETTINGS DIALOG
# ==========================================
class SettingsDialog(QDialog):
    def __init__(self, box):
        super().__init__(box)
        self.box = box
        self.mgr = box.app_manager
        self.cfg = dict(box.style_cfg)
        self.temp_lang = self.mgr.lang
        self.setWindowTitle(f"DeskBoxels — {box.tr('settings')}")
        self.setMinimumSize(460, 420)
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
        tabs = QTabWidget()

        t_app = QWidget()
        f_app = QFormLayout(t_app)
        self.title_edit = QLineEdit(box.raw_title or "")
        f_app.addRow("Box Title:", self.title_edit)

        self.align_combo = QComboBox()
        self.align_combo.addItems(["left", "center", "right"])
        self.align_combo.setCurrentText(self.cfg.get("title_align", "left"))
        f_app.addRow("Title Alignment:", self.align_combo)

        self.bg_mode = QComboBox()
        self.bg_mode.addItems(["solid", "gradient", "rainbow", "image"])
        self.bg_mode.setCurrentText(self.cfg.get("bg_mode", "solid"))
        f_app.addRow("Background Style:", self.bg_mode)

        b_c1 = QPushButton(self.cfg.get("bg_color", "#18181e"))
        b_c1.clicked.connect(lambda: self._pick("bg_color", b_c1))
        f_app.addRow("Background Color:", b_c1)

        b_c2 = QPushButton(self.cfg.get("bg_color2", "#282644"))
        b_c2.clicked.connect(lambda: self._pick("bg_color2", b_c2))
        f_app.addRow("Gradient Color 2:", b_c2)

        b_img = QPushButton("Choose Image...")
        b_img.clicked.connect(self._pick_img)
        f_app.addRow("Background Image:", b_img)

        self.opacity_slider = QSlider(Qt.Orientation.Horizontal)
        self.opacity_slider.setRange(25, 255)
        self.opacity_slider.setValue(int(self.cfg.get("opacity", 170)))
        f_app.addRow("Opacity (Transparency):", self.opacity_slider)

        self.border_mode = QComboBox()
        self.border_mode.addItems(["solid", "rainbow", "rotating_rainbow"])
        self.border_mode.setCurrentText(self.cfg.get("border_mode", "solid"))
        f_app.addRow("Border Style:", self.border_mode)

        b_bc = QPushButton(self.cfg.get("border_color", "#4e4f62"))
        b_bc.clicked.connect(lambda: self._pick("border_color", b_bc))
        f_app.addRow("Border Color:", b_bc)
        tabs.addTab(t_app, "Appearance")

        t_beh = QWidget()
        v_beh = QVBoxLayout(t_beh)

        def add_opt(cb, desc):
            v_beh.addWidget(cb)
            lbl = QLabel(desc)
            lbl.setObjectName("desc")
            lbl.setWordWrap(True)
            v_beh.addWidget(lbl)

        self.cb_counter = QCheckBox("Show item counter in title")
        self.cb_counter.setChecked(self.mgr.show_counter)
        add_opt(self.cb_counter, "Displays how many items are inside each Box, e.g. My Box (4).")

        self.cb_search = QCheckBox("Show search bar inside this Box")
        self.cb_search.setChecked(box.show_search)
        add_opt(self.cb_search, "Adds a quick filter bar to find files inside large boxes.")

        self.cb_lock = QCheckBox("Lock position & size")
        self.cb_lock.setChecked(box.is_locked)
        add_opt(self.cb_lock, "Prevents moving this Box by accident when clicking or dragging.")

        self.cb_autohide = QCheckBox("Auto-Hide (Roll-up)")
        self.cb_autohide.setChecked(box.auto_hide)
        add_opt(self.cb_autohide, "Rolls the Box up automatically when you move the mouse away.")

        self.cb_snap = QCheckBox("Snap to Grid")
        self.cb_snap.setChecked(self.mgr.snap_grid)
        add_opt(self.cb_snap, "Aligns boxes to a clean invisible grid while dragging.")

        self.cb_eco = QCheckBox("Eco Mode (Low CPU/RAM)")
        self.cb_eco.setChecked(self.mgr.eco_mode)
        add_opt(self.cb_eco, "Disables border animations to save battery and CPU on older PCs.")
        v_beh.addStretch()
        tabs.addTab(t_beh, "Behavior")

        t_gen = QWidget()
        f_gen = QFormLayout(t_gen)
        lang_name = TRANSLATIONS.get(self.temp_lang, BASE_EN).get("name", self.temp_lang)
        self.btn_lang = QPushButton(f"{lang_name} ({self.temp_lang})")
        self.btn_lang.clicked.connect(self._open_lang_picker)
        f_gen.addRow(f"{box.tr('language')}:", self.btn_lang)

        btn_reset_ask = QPushButton("Reset 'Accept Always' Remove Choice")
        btn_reset_ask.clicked.connect(self._reset_remove_mode)
        f_gen.addRow("Removal Dialog:", btn_reset_ask)

        btn_exp = QPushButton("Export Config (.json)")
        btn_exp.clicked.connect(self.mgr.export_config)
        f_gen.addRow("Backup:", btn_exp)

        btn_imp = QPushButton("Import Config (.json)")
        btn_imp.clicked.connect(self.mgr.import_config)
        f_gen.addRow("Restore:", btn_imp)

        btn_tour = QPushButton("Show Quick Tour")
        btn_tour.clicked.connect(self.mgr.show_tour)
        f_gen.addRow("Help:", btn_tour)
        tabs.addTab(t_gen, "General")

        main.addWidget(tabs)

        btns = QHBoxLayout()
        btn_save = QPushButton(box.tr("save"))
        btn_cancel = QPushButton(box.tr("cancel"))
        btn_save.clicked.connect(self.accept)
        btn_cancel.clicked.connect(self.reject)
        btns.addStretch()
        btns.addWidget(btn_save)
        btns.addWidget(btn_cancel)
        main.addLayout(btns)

    def _open_lang_picker(self):
        dlg = LanguageSearchDialog(self, self.temp_lang)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            self.temp_lang = dlg.selected_lang
            lbl = TRANSLATIONS.get(self.temp_lang, BASE_EN).get("name", self.temp_lang)
            self.btn_lang.setText(f"{lbl} ({self.temp_lang})")

    def _pick(self, key, btn):
        dlg = RichColorPickerDialog(self, self.cfg.get(key, "#fcba03"), self.box.tr("picker_title"), self.box.tr("copy_hex"))
        if dlg.exec() == QDialog.DialogCode.Accepted:
            hx = dlg.selected_color.name()
            self.cfg[key] = hx
            btn.setText(hx)

    def _pick_img(self):
        path, _ = QFileDialog.getOpenFileName(self, "Choose Image", "", "Images (*.png *.jpg *.jpeg *.webp *.bmp)")
        if path:
            self.cfg["bg_image"] = path
            self.bg_mode.setCurrentText("image")

    def _reset_remove_mode(self):
        self.mgr.always_remove_mode = None
        self.mgr.save_state()
        QMessageBox.information(self, "DeskBoxels", "Removal confirmation dialog has been re-enabled.")

    def apply_changes(self):
        self.box.raw_title = self.title_edit.text().strip() or None
        self.cfg["title_align"] = self.align_combo.currentText()
        self.cfg["bg_mode"] = self.bg_mode.currentText()
        self.cfg["opacity"] = self.opacity_slider.value()
        self.cfg["border_mode"] = self.border_mode.currentText()
        self.box.style_cfg = self.cfg
        self.box.show_search = self.cb_search.isChecked()
        self.box.is_locked = self.cb_lock.isChecked()
        self.box.auto_hide = self.cb_autohide.isChecked()
        self.box.load_bg_pixmap()

        self.mgr.show_counter = self.cb_counter.isChecked()
        self.mgr.snap_grid = self.cb_snap.isChecked()
        self.mgr.eco_mode = self.cb_eco.isChecked()
        self.mgr.lang = self.temp_lang

        for b in self.mgr.boxes:
            b.refresh_ui()
            b.update()
        self.mgr.save_state()


# ==========================================
# REMOVE CHOICE DIALOG
# ==========================================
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


# ==========================================
# DROP LIST
# ==========================================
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

    def on_item_menu(self, pos):
        item = self.itemAt(pos)
        if not item:
            self.parent_box.show_menu(self.mapToGlobal(pos))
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


# ==========================================
# DESKBOX (Normal / Notes / Recycle)
# ==========================================
class DeskBox(QWidget):
    def __init__(self, app_manager, data=None):
        super().__init__()
        self.app_manager = app_manager
        self.is_collapsed = False
        self.drag_pos = QPoint()
        self.pending_remove_name = ""
        self.border_angle = 0.0
        self.bg_pixmap = None

        data = data or {}
        self.box_type = data.get("box_type", "normal")
        self.raw_title = data.get("title")
        self.items_paths = list(data.get("items", []))
        self.starred_paths = list(data.get("starred", []))
        self.note_text = data.get("note_text", "")
        self.is_locked = bool(data.get("is_locked", False))
        self.auto_hide = bool(data.get("auto_hide", False))
        self.show_search = bool(data.get("show_search", False))
        self.base_dir = data.get("base_dir") or os.path.join(
            os.path.expanduser("~"), "Documents", "DeskBoxels_Items"
        )
        os.makedirs(self.base_dir, exist_ok=True)

        self.style_cfg = data.get("style_cfg", {
            "bg_mode": "solid",
            "bg_color": "#18181e",
            "bg_color2": "#282644",
            "bg_image": "",
            "opacity": 170,
            "border_mode": "solid",
            "border_color": "#4e4f62",
            "title_align": "left",
        })

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowStaysOnBottomHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.resize(data.get("width", 310), data.get("height", 260))
        self.move(data.get("x", 120), data.get("y", 120))
        self.setAcceptDrops(True)

        self.outer = QVBoxLayout(self)
        self.outer.setContentsMargins(10, 10, 10, 10)
        self.outer.setSpacing(6)

        header = QHBoxLayout()
        self.title_label = QLabel("")
        self.title_label.setStyleSheet('color:rgba(255,255,255,240); font-family:"Segoe UI"; font-size:13px; font-weight:600;')
        header.addWidget(self.title_label, 1)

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
        self.anim_timer.start(50)

        self.load_bg_pixmap()
        self.reload_items()
        self.refresh_ui()

    def _on_note_changed(self):
        self.note_text = self.notes_edit.toPlainText()
        self.app_manager.save_state()

    def _tick(self):
        if self.app_manager.eco_mode:
            return
        if self.style_cfg.get("border_mode") == "rotating_rainbow":
            self.border_angle = (self.border_angle + 4.0) % 360.0
            self.update()

    def load_bg_pixmap(self):
        img = self.style_cfg.get("bg_image", "")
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
            cg = QConicalGradient(rect.center(), self.border_angle if bm == "rotating_rainbow" else 0.0)
            for pos, col in [(0.0, "#ff0000"), (0.17, "#ffff00"), (0.33, "#00ff00"),
                             (0.5, "#00ffff"), (0.67, "#0000ff"), (0.83, "#ff00ff"), (1.0, "#ff0000")]:
                cg.setColorAt(pos, QColor(col))
            p.setPen(QPen(QBrush(cg), 2.5))
        else:
            p.setPen(QPen(QColor(self.style_cfg.get("border_color", "#4e4f62")), 1.5))
        p.drawRoundedRect(rect, 12, 12)

    def tr(self, key):
        lang_dict = TRANSLATIONS.get(self.app_manager.lang, BASE_EN)
        return lang_dict.get(key, BASE_EN.get(key, DEFAULT_FALLBACKS.get(key, key)))

    def get_display_title(self):
        dk = "recycle_title" if self.box_type == "recycle" else ("notes_title" if self.box_type == "notes" else "default_title")
        base = self.raw_title or self.tr(dk)
        pref = "🔒 " if self.is_locked else ("🗑️ " if self.box_type == "recycle" else ("📝 " if self.box_type == "notes" else ""))
        if self.app_manager.show_counter and self.box_type == "normal":
            return f"{pref}{base} ({len(self.items_paths)})"
        return f"{pref}{base}"

    def ingest_path(self, src_path):
        norm = os.path.normpath(src_path)
        if not os.path.exists(norm) or self.box_type == "notes":
            return
        if self.box_type == "recycle":
            send_to_windows_recycle_bin(norm)
            return
        try:
            if os.path.commonpath([norm, self.base_dir]) == self.base_dir:
                self._register_item(norm)
                return
        except Exception:
            pass
        dest = unique_dest_path(self.base_dir, os.path.basename(norm))
        try:
            shutil.move(norm, dest)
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
                shutil.move(path, dest)
            except Exception as exc:
                QMessageBox.warning(self, self.tr("error_title"), self.tr("move_error").format(err=str(exc)))
                return
        if path in self.items_paths:
            self.items_paths.remove(path)
        self.reload_items()
        self.refresh_ui()
        self.app_manager.save_state()

    def create_folder_inside(self):
        name, ok = QInputDialog.getText(self, self.tr("folder_prompt_title"), self.tr("folder_prompt_label"))
        if ok and name.strip():
            fp = os.path.join(self.base_dir, name.strip())
            os.makedirs(fp, exist_ok=True)
            self._register_item(fp)
            self.app_manager.save_state()

    def create_file_inside(self):
        name, ok = QInputDialog.getText(self, self.tr("file_prompt_title"), self.tr("file_prompt_label"))
        if ok and name.strip():
            clean = name.strip() if "." in name.strip() else name.strip() + ".txt"
            fp = os.path.join(self.base_dir, clean)
            if not os.path.exists(fp):
                with open(fp, "w", encoding="utf-8") as f:
                    f.write("")
            self._register_item(fp)
            self.app_manager.save_state()

    def refresh_ui(self):
        self.title_label.setText(self.get_display_title())
        amap = {"left": Qt.AlignmentFlag.AlignLeft, "center": Qt.AlignmentFlag.AlignCenter, "right": Qt.AlignmentFlag.AlignRight}
        self.title_label.setAlignment(amap.get(self.style_cfg.get("title_align", "left"), Qt.AlignmentFlag.AlignLeft))
        self.search_bar.setPlaceholderText(self.tr("search_placeholder"))
        self.search_bar.setVisible(self.show_search and self.box_type == "normal")
        self.notes_edit.setVisible(self.box_type == "notes")

        if self.box_type == "recycle":
            self.hint_label.setText(self.tr("recycle_hint"))
            self.hint_label.setVisible(True)
            self.item_list.setVisible(False)
        elif self.box_type == "notes":
            self.hint_label.setVisible(False)
            self.item_list.setVisible(False)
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
            self.resize(self.width(), getattr(self, "saved_height", 260))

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
            for b in self.app_manager.boxes:
                b.refresh_ui()
            self.app_manager.save_state()

    def request_delete_self(self):
        title_label = self.raw_title or self.tr(
            "recycle_title" if self.box_type == "recycle" else ("notes_title" if self.box_type == "notes" else "default_title")
        )
        ans = QMessageBox.question(
            self,
            self.tr("delete_box"),
            self.tr("confirm_delete_box").format(title=title_label),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if ans == QMessageBox.StandardButton.Yes:
            self.app_manager.delete_box(self)

    def show_menu(self, global_pos=None):
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu { background:#202026; color:white; border:1px solid #3c3c46; border-radius:8px; padding:4px; }
            QMenu::item { padding:6px 18px; border-radius:4px; }
            QMenu::item:selected { background:#3a7bd5; }
        """)
        a_nb = QAction(self.tr("new_box"), self)
        a_nb.triggered.connect(lambda: self.app_manager.create_box("normal"))
        menu.addAction(a_nb)

        a_nn = QAction(self.tr("new_notes_box"), self)
        a_nn.triggered.connect(lambda: self.app_manager.create_box("notes"))
        menu.addAction(a_nn)

        a_nr = QAction(self.tr("new_recycle_box"), self)
        a_nr.triggered.connect(lambda: self.app_manager.create_box("recycle"))
        menu.addAction(a_nr)

        if self.box_type == "normal":
            menu.addSeparator()
            a_nf = QAction(self.tr("new_folder"), self)
            a_nf.triggered.connect(self.create_folder_inside)
            menu.addAction(a_nf)

            a_nt = QAction(self.tr("new_file"), self)
            a_nt.triggered.connect(self.create_file_inside)
            menu.addAction(a_nt)

            sort_m = menu.addMenu(self.tr("sort"))
            a_sn = QAction(self.tr("sort_name"), self)
            a_sn.triggered.connect(lambda: self._sort("name"))
            sort_m.addAction(a_sn)
            a_st = QAction(self.tr("sort_type"), self)
            a_st.triggered.connect(lambda: self._sort("type"))
            sort_m.addAction(a_st)

        menu.addSeparator()
        a_lang = QAction(self.tr("language"), self)
        a_lang.triggered.connect(self.open_language_dialog)
        menu.addAction(a_lang)

        a_set = QAction(self.tr("settings"), self)
        a_set.triggered.connect(self.open_settings)
        menu.addAction(a_set)

        a_del = QAction(self.tr("delete_box"), self)
        a_del.triggered.connect(self.request_delete_self)
        menu.addAction(a_del)

        a_exit = QAction(self.tr("exit"), self)
        a_exit.triggered.connect(self.app_manager.quit_app)
        menu.addAction(a_exit)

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
            "is_locked": self.is_locked,
            "auto_hide": self.auto_hide,
            "show_search": self.show_search,
            "base_dir": self.base_dir,
            "style_cfg": self.style_cfg,
        }


class DeskBoxelsApp:
    def __init__(self, qt_app):
        ensure_autostart_windows()
        self.qt_app = qt_app
        self.config = load_config()
        self.lang = self.config.get("language", "en")
        self.show_counter = self.config.get("show_counter", True)
        self.always_remove_mode = self.config.get("always_remove_mode")
        self.snap_grid = self.config.get("snap_grid", False)
        self.eco_mode = self.config.get("eco_mode", False)
        self.boxes = []

        self.tray = QSystemTrayIcon(self.qt_app.style().standardIcon(self.qt_app.style().StandardPixmap.SP_DirIcon))
        tray_menu = QMenu()
        tray_menu.addAction("New Box", lambda: self.create_box("normal"))
        tray_menu.addAction("New Notes Box", lambda: self.create_box("notes"))
        tray_menu.addAction("New Recycle Box", lambda: self.create_box("recycle"))
        tray_menu.addSeparator()
        tray_menu.addAction("Exit DeskBoxels", self.quit_app)
        self.tray.setContextMenu(tray_menu)
        self.tray.show()

        saved = self.config.get("boxes", [])
        if saved:
            for bd in saved:
                b = DeskBox(self, bd)
                b.show()
                self.boxes.append(b)
        else:
            self.create_box("normal")
            self.save_state()

        if not self.config.get("tour_shown", False):
            self.show_tour()
            self.config["tour_shown"] = True
            self.save_state()

    def show_tour(self):
        t = TRANSLATIONS.get(self.lang, BASE_EN)
        QMessageBox.information(None, t.get("tour_title", BASE_EN["tour_title"]), t.get("tour_text", BASE_EN["tour_text"]))

    def create_box(self, box_type="normal"):
        b = DeskBox(self, {"box_type": box_type})
        if self.boxes:
            off = len(self.boxes) * 35
            b.move(120 + off, 120 + off)
        b.show()
        self.boxes.append(b)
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
        path, _ = QFileDialog.getSaveFileName(None, "Export Config", "deskboxels_backup.json", "JSON (*.json)")
        if path:
            self.save_state()
            with open(path, "w", encoding="utf-8") as f:
                json.dump(self.config, f, indent=2, ensure_ascii=False)

    def import_config(self):
        path, _ = QFileDialog.getOpenFileName(None, "Import Config", "", "JSON (*.json)")
        if path and os.path.exists(path):
            with open(path, "r", encoding="utf-8") as f:
                self.config = json.load(f)
            save_config(self.config)
            for b in self.boxes:
                b.close()
            self.boxes.clear()
            self.lang = self.config.get("language", "en")
            self.show_counter = self.config.get("show_counter", True)
            self.always_remove_mode = self.config.get("always_remove_mode")
            self.snap_grid = self.config.get("snap_grid", False)
            self.eco_mode = self.config.get("eco_mode", False)
            for bd in self.config.get("boxes", []):
                b = DeskBox(self, bd)
                b.show()
                self.boxes.append(b)

    def save_state(self):
        self.config["language"] = self.lang
        self.config["show_counter"] = self.show_counter
        self.config["always_remove_mode"] = self.always_remove_mode
        self.config["snap_grid"] = self.snap_grid
        self.config["eco_mode"] = self.eco_mode
        self.config["boxes"] = [b.to_dict() for b in self.boxes]
        save_config(self.config)

    def quit_app(self):
        self.save_state()
        self.tray.hide()
        self.qt_app.quit()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    manager = DeskBoxelsApp(app)
    sys.exit(app.exec())
