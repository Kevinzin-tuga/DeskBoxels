import json
import os
import sys
from PyQt6.QtCore import Qt, QPoint
from PyQt6.QtGui import QAction
from PyQt6.QtWidgets import (
    QApplication,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QPushButton,
    QMenu,
    QListWidget,
    QListWidgetItem,
    QInputDialog,
)

# ==========================================
# LANGUAGES (Starts in English, switchable live)
# ==========================================
TRANSLATIONS = {
    "en": {
        "name": "English",
        "default_title": "My Box",
        "new_box": "New Box",
        "new_folder": "New Folder",
        "new_file": "New Text File",
        "remove_item": "Remove from Box",
        "show_counter": "Show Item Counter",
        "language": "Language",
        "collapse": "Collapse / Expand",
        "close": "Close DeskBoxels",
        "empty_hint": "Drag files, folders or apps here\n(Right-click for menu)",
        "folder_prompt_title": "New Folder",
        "folder_prompt_label": "Folder name:",
        "file_prompt_title": "New Text File",
        "file_prompt_label": "File name (e.g. notes.txt):",
    },
    "pt": {
        "name": "Português",
        "default_title": "A Minha Caixa",
        "new_box": "Nova Caixa",
        "new_folder": "Nova Pasta",
        "new_file": "Novo Ficheiro de Texto",
        "remove_item": "Remover da Caixa",
        "show_counter": "Mostrar Contador de Itens",
        "language": "Idioma",
        "collapse": "Encolher / Expandir",
        "close": "Fechar DeskBoxels",
        "empty_hint": "Arrasta ficheiros, pastas ou apps aqui\n(Botão direito para menu)",
        "folder_prompt_title": "Nova Pasta",
        "folder_prompt_label": "Nome da pasta:",
        "file_prompt_title": "Novo Ficheiro de Texto",
        "file_prompt_label": "Nome do ficheiro (ex.: notas.txt):",
    },
    "es": {
        "name": "Español",
        "default_title": "Mi Caja",
        "new_box": "Nueva Carpeta",
        "new_folder": "Nueva Carpeta",
        "new_file": "Nuevo Archivo de Texto",
        "remove_item": "Quitar de la Caja",
        "show_counter": "Mostrar Contador de Elementos",
        "language": "Idioma",
        "collapse": "Contraer / Expandir",
        "close": "Cerrar DeskBoxels",
        "empty_hint": "Arrastra archivos, carpetas o apps aquí\n(Clic derecho para menú)",
        "folder_prompt_title": "Nueva Carpeta",
        "folder_prompt_label": "Nombre de la carpeta:",
        "file_prompt_title": "Nuevo Archivo de Texto",
        "file_prompt_label": "Nombre del archivo (ej. notas.txt):",
    },
    "fr": {
        "name": "Français",
        "default_title": "Ma Boîte",
        "new_box": "Nouvelle Boîte",
        "new_folder": "Nouveau Dossier",
        "new_file": "Nouveau Fichier Texte",
        "remove_item": "Retirer de la Boîte",
        "show_counter": "Afficher le Compteur",
        "language": "Langue",
        "collapse": "Réduire / Agrandir",
        "close": "Fermer DeskBoxels",
        "empty_hint": "Glissez fichiers, dossiers ou apps ici\n(Clic droit pour le menu)",
        "folder_prompt_title": "Nouveau Dossier",
        "folder_prompt_label": "Nom du dossier :",
        "file_prompt_title": "Nouveau Fichier Texte",
        "file_prompt_label": "Nom du fichier (ex. notes.txt) :",
    },
    "de": {
        "name": "Deutsch",
        "default_title": "Meine Box",
        "new_box": "Neue Box",
        "new_folder": "Neuer Ordner",
        "new_file": "Neue Textdatei",
        "remove_item": "Aus Box entfernen",
        "show_counter": "Zähler anzeigen",
        "language": "Sprache",
        "collapse": "Einklappen / Ausklappen",
        "close": "DeskBoxels schließen",
        "empty_hint": "Dateien, Ordner oder Apps hierher ziehen\n(Rechtsklick für Menü)",
        "folder_prompt_title": "Neuer Ordner",
        "folder_prompt_label": "Ordnername:",
        "file_prompt_title": "Neue Textdatei",
        "file_prompt_label": "Dateiname (z. B. notizen.txt):",
    },
}

CONFIG_FILE = "deskboxels_config.json"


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
        "boxes": [],
    }


def save_config(cfg):
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2, ensure_ascii=False)
    except Exception:
        pass


class DropListWidget(QListWidget):
    """Lista que aceita ficheiros/pastas/atalhos sem mostrar o ícone de bloqueado."""

    def __init__(self, parent_box):
        super().__init__(parent_box)
        self.parent_box = parent_box
        self.setAcceptDrops(True)
        self.viewport().setAcceptDrops(True)
        self.setDropIndicatorShown(True)
        self.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.customContextMenuRequested.connect(self.on_item_menu)
        self.itemDoubleClicked.connect(self.open_item)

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
                    self.parent_box.add_path(local_path)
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

    def on_item_menu(self, pos):
        item = self.itemAt(pos)
        if not item:
            self.parent_box.show_menu(self.mapToGlobal(pos))
            return

        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu {
                background-color: #202026;
                color: white;
                border: 1px solid #3c3c46;
                border-radius: 8px;
                padding: 4px;
            }
            QMenu::item {
                padding: 6px 18px;
                border-radius: 4px;
            }
            QMenu::item:selected {
                background-color: #3a7bd5;
            }
        """)
        act_remove = QAction(self.parent_box.tr("remove_item"), self)
        act_remove.triggered.connect(lambda: self.remove_selected_item(item))
        menu.addAction(act_remove)
        menu.exec(self.mapToGlobal(pos))

    def remove_selected_item(self, item):
        path = item.data(Qt.ItemDataRole.UserRole)
        if path in self.parent_box.items_paths:
            self.parent_box.items_paths.remove(path)
        row = self.row(item)
        self.takeItem(row)
        self.parent_box.refresh_ui()
        self.parent_box.app_manager.save_state()


class DeskBox(QWidget):
    def __init__(self, app_manager, data=None):
        super().__init__()
        self.app_manager = app_manager
        self.is_collapsed = False
        self.drag_pos = QPoint()

        data = data or {}
        self.raw_title = data.get("title")
        self.items_paths = list(data.get("items", []))
        self.base_dir = data.get("base_dir") or os.path.join(
            os.path.expanduser("~"), "Documents", "DeskBoxels_Items"
        )
        os.makedirs(self.base_dir, exist_ok=True)

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowStaysOnBottomHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.resize(data.get("width", 310), data.get("height", 250))
        self.move(data.get("x", 120), data.get("y", 120))
        self.setAcceptDrops(True)

        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(0, 0, 0, 0)

        self.container = QWidget()
        self.container.setObjectName("container")
        self.container.setStyleSheet("""
            QWidget#container {
                background-color: rgba(24, 24, 30, 185);
                border: 1px solid rgba(255, 255, 255, 38);
                border-radius: 12px;
            }
            QLabel#title {
                color: rgba(255, 255, 255, 235);
                font-family: "Segoe UI";
                font-size: 13px;
                font-weight: 600;
            }
            QPushButton#menuBtn {
                color: rgba(255, 255, 255, 190);
                background: transparent;
                border: none;
                font-size: 16px;
                padding: 2px 6px;
                border-radius: 6px;
            }
            QPushButton#menuBtn:hover {
                background-color: rgba(255, 255, 255, 30);
                color: white;
            }
            QListWidget {
                background: transparent;
                border: none;
                color: rgba(255, 255, 255, 220);
                font-family: "Segoe UI";
                font-size: 12px;
            }
            QListWidget::item {
                padding: 4px 6px;
                border-radius: 6px;
            }
            QListWidget::item:hover {
                background-color: rgba(255, 255, 255, 22);
            }
            QLabel#hint {
                color: rgba(255, 255, 255, 120);
                font-family: "Segoe UI";
                font-size: 11px;
            }
        """)

        self.box_layout = QVBoxLayout(self.container)
        self.box_layout.setContentsMargins(12, 8, 12, 10)
        self.box_layout.setSpacing(6)

        header = QHBoxLayout()
        self.title_label = QLabel("")
        self.title_label.setObjectName("title")
        header.addWidget(self.title_label)
        header.addStretch()

        self.menu_btn = QPushButton("⋯")
        self.menu_btn.setObjectName("menuBtn")
        self.menu_btn.clicked.connect(lambda: self.show_menu())
        header.addWidget(self.menu_btn)

        self.box_layout.addLayout(header)

        self.content_area = QWidget()
        self.content_area.setAcceptDrops(True)
        content_layout = QVBoxLayout(self.content_area)
        content_layout.setContentsMargins(0, 0, 0, 0)

        self.hint_label = QLabel("")
        self.hint_label.setObjectName("hint")
        self.hint_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.hint_label.setAcceptDrops(True)
        content_layout.addWidget(self.hint_label)

        self.item_list = DropListWidget(self)
        content_layout.addWidget(self.item_list)

        self.box_layout.addWidget(self.content_area)
        self.main_layout.addWidget(self.container)

        self.reload_items()
        self.refresh_ui()

    def tr(self, key):
        lang = self.app_manager.lang
        return TRANSLATIONS.get(lang, TRANSLATIONS["en"]).get(key, key)

    def get_display_title(self):
        base = self.raw_title if self.raw_title else self.tr("default_title")
        if self.app_manager.show_counter:
            return f"{base} ({len(self.items_paths)})"
        return base

    def add_path(self, path):
        norm = os.path.normpath(path)
        if norm not in self.items_paths:
            self.items_paths.append(norm)
            self._append_list_item(norm)
            self.refresh_ui()

    def _append_list_item(self, path):
        name = os.path.basename(path) or path
        prefix = "📁 " if os.path.isdir(path) else "📄 "
        item = QListWidgetItem(f"{prefix}{name}")
        item.setData(Qt.ItemDataRole.UserRole, path)
        item.setToolTip(path)
        self.item_list.addItem(item)

    def reload_items(self):
        self.item_list.clear()
        valid = []
        for p in self.items_paths:
            norm = os.path.normpath(p)
            if os.path.exists(norm):
                valid.append(norm)
                self._append_list_item(norm)
        self.items_paths = valid

    def create_folder_inside(self):
        name, ok = QInputDialog.getText(
            self,
            self.tr("folder_prompt_title"),
            self.tr("folder_prompt_label"),
        )
        if ok and name.strip():
            folder_path = os.path.join(self.base_dir, name.strip())
            os.makedirs(folder_path, exist_ok=True)
            self.add_path(folder_path)
            self.app_manager.save_state()

    def create_file_inside(self):
        name, ok = QInputDialog.getText(
            self,
            self.tr("file_prompt_title"),
            self.tr("file_prompt_label"),
        )
        if ok and name.strip():
            clean_name = name.strip()
            if "." not in clean_name:
                clean_name += ".txt"
            file_path = os.path.join(self.base_dir, clean_name)
            if not os.path.exists(file_path):
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write("")
            self.add_path(file_path)
            self.app_manager.save_state()

    def refresh_ui(self):
        self.title_label.setText(self.get_display_title())
        self.hint_label.setText(self.tr("empty_hint"))
        has_items = len(self.items_paths) > 0
        self.hint_label.setVisible(not has_items)
        self.item_list.setVisible(has_items)

    def toggle_collapse(self):
        self.is_collapsed = not self.is_collapsed
        self.content_area.setVisible(not self.is_collapsed)
        if self.is_collapsed:
            self.saved_height = self.height()
            self.resize(self.width(), 44)
        else:
            self.resize(self.width(), getattr(self, "saved_height", 250))

    def show_menu(self, global_pos=None):
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu {
                background-color: #202026;
                color: white;
                border: 1px solid #3c3c46;
                border-radius: 8px;
                padding: 4px;
            }
            QMenu::item {
                padding: 6px 18px;
                border-radius: 4px;
            }
            QMenu::item:selected {
                background-color: #3a7bd5;
            }
        """)

        act_new = QAction(self.tr("new_box"), self)
        act_new.triggered.connect(self.app_manager.create_box)
        menu.addAction(act_new)

        act_folder = QAction(self.tr("new_folder"), self)
        act_folder.triggered.connect(self.create_folder_inside)
        menu.addAction(act_folder)

        act_file = QAction(self.tr("new_file"), self)
        act_file.triggered.connect(self.create_file_inside)
        menu.addAction(act_file)

        menu.addSeparator()

        act_counter = QAction(self.tr("show_counter"), self)
        act_counter.setCheckable(True)
        act_counter.setChecked(self.app_manager.show_counter)
        act_counter.triggered.connect(self.app_manager.toggle_counter)
        menu.addAction(act_counter)

        act_collapse = QAction(self.tr("collapse"), self)
        act_collapse.triggered.connect(self.toggle_collapse)
        menu.addAction(act_collapse)

        menu.addSeparator()

        lang_menu = menu.addMenu(self.tr("language"))
        for code, data in TRANSLATIONS.items():
            label = f"✓ {data['name']}" if code == self.app_manager.lang else data["name"]
            act = QAction(label, self)
            act.triggered.connect(lambda checked, c=code: self.app_manager.set_language(c))
            lang_menu.addAction(act)

        menu.addSeparator()

        act_close = QAction(self.tr("close"), self)
        act_close.triggered.connect(QApplication.instance().quit)
        menu.addAction(act_close)

        target_pos = global_pos or self.menu_btn.mapToGlobal(QPoint(0, self.menu_btn.height()))
        menu.exec(target_pos)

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
                    self.add_path(local_path)
            event.setDropAction(Qt.DropAction.CopyAction)
            event.acceptProposedAction()
            self.app_manager.save_state()
        else:
            event.ignore()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()
        elif event.button() == Qt.MouseButton.RightButton:
            self.show_menu(event.globalPosition().toPoint())

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.MouseButton.LeftButton:
            self.move(event.globalPosition().toPoint() - self.drag_pos)
            event.accept()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.app_manager.save_state()

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.toggle_collapse()

    def to_dict(self):
        return {
            "title": self.raw_title,
            "x": self.x(),
            "y": self.y(),
            "width": self.width(),
            "height": self.saved_height if self.is_collapsed else self.height(),
            "items": self.items_paths,
            "base_dir": self.base_dir,
        }


class DeskBoxelsApp:
    def __init__(self):
        self.config = load_config()
        self.lang = self.config.get("language", "en")
        self.show_counter = self.config.get("show_counter", True)
        self.boxes = []

        saved_boxes = self.config.get("boxes", [])
        if saved_boxes:
            for b_data in saved_boxes:
                box = DeskBox(self, b_data)
                box.show()
                self.boxes.append(box)
        else:
            self.create_box()
            self.save_state()

    def create_box(self):
        box = DeskBox(self)
        if self.boxes:
            offset = len(self.boxes) * 35
            box.move(120 + offset, 120 + offset)
        box.show()
        self.boxes.append(box)
        self.save_state()

    def set_language(self, lang_code):
        self.lang = lang_code
        for box in self.boxes:
            box.refresh_ui()
        self.save_state()

    def toggle_counter(self):
        self.show_counter = not self.show_counter
        for box in self.boxes:
            box.refresh_ui()
        self.save_state()

    def save_state(self):
        self.config["language"] = self.lang
        self.config["show_counter"] = self.show_counter
        self.config["boxes"] = [b.to_dict() for b in self.boxes]
        save_config(self.config)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(True)
    manager = DeskBoxelsApp()
    sys.exit(app.exec())
