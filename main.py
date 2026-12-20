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
)

# ==========================================
# LANGUAGES (Starts in English, switchable live)
# ==========================================
TRANSLATIONS = {
    "en": {
        "name": "English",
        "default_title": "My Box",
        "new_box": "New Box",
        "language": "Language",
        "collapse": "Collapse / Expand",
        "close": "Close DeskBoxels",
        "empty_hint": "Drag files or shortcuts here\n(Right-click for menu)",
    },
    "pt": {
        "name": "Português",
        "default_title": "A Minha Caixa",
        "new_box": "Nova Caixa",
        "language": "Idioma",
        "collapse": "Encolher / Expandir",
        "close": "Fechar DeskBoxels",
        "empty_hint": "Arrasta ficheiros ou atalhos aqui\n(Botão direito para menu)",
    },
    "es": {
        "name": "Español",
        "default_title": "Mi Caja",
        "new_box": "Nueva Caja",
        "language": "Idioma",
        "collapse": "Contraer / Expandir",
        "close": "Cerrar DeskBoxels",
        "empty_hint": "Arrastra archivos o accesos aquí\n(Clic derecho para menú)",
    },
    "fr": {
        "name": "Français",
        "default_title": "Ma Boîte",
        "new_box": "Nouvelle Boîte",
        "language": "Langue",
        "collapse": "Réduire / Agrandir",
        "close": "Fermer DeskBoxels",
        "empty_hint": "Glissez des fichiers ici\n(Clic droit pour le menu)",
    },
    "de": {
        "name": "Deutsch",
        "default_title": "Meine Box",
        "new_box": "Neue Box",
        "language": "Sprache",
        "collapse": "Einklappen / Ausklappen",
        "close": "DeskBoxels schließen",
        "empty_hint": "Dateien hierher ziehen\n(Rechtsklick für Menü)",
    },
}

CONFIG_FILE = "deskboxels_config.json"


def load_config():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    return {"language": "en"}


def save_config(cfg):
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2, ensure_ascii=False)
    except Exception:
        pass


class DeskBox(QWidget):
    def __init__(self, app_manager, title=None):
        super().__init__()
        self.app_manager = app_manager
        self.is_collapsed = False
        self.drag_pos = QPoint()

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowStaysOnBottomHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.resize(300, 240)
        self.move(120, 120)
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
                color: rgba(255, 255, 255, 200);
                font-family: "Segoe UI";
                font-size: 12px;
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
        self.title_label = QLabel(title or self.tr("default_title"))
        self.title_label.setObjectName("title")
        header.addWidget(self.title_label)
        header.addStretch()

        self.menu_btn = QPushButton("⋯")
        self.menu_btn.setObjectName("menuBtn")
        self.menu_btn.clicked.connect(self.show_menu)
        header.addWidget(self.menu_btn)

        self.box_layout.addLayout(header)

        self.content_area = QWidget()
        content_layout = QVBoxLayout(self.content_area)
        content_layout.setContentsMargins(0, 0, 0, 0)

        self.hint_label = QLabel(self.tr("empty_hint"))
        self.hint_label.setObjectName("hint")
        self.hint_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        content_layout.addWidget(self.hint_label)

        self.item_list = QListWidget()
        self.item_list.hide()
        content_layout.addWidget(self.item_list)

        self.box_layout.addWidget(self.content_area)
        self.main_layout.addWidget(self.container)

    def tr(self, key):
        lang = self.app_manager.lang
        return TRANSLATIONS.get(lang, TRANSLATIONS["en"]).get(key, key)

    def refresh_language(self):
        if self.title_label.text() in [t["default_title"] for t in TRANSLATIONS.values()]:
            self.title_label.setText(self.tr("default_title"))
        self.hint_label.setText(self.tr("empty_hint"))

    def toggle_collapse(self):
        self.is_collapsed = not self.is_collapsed
        self.content_area.setVisible(not self.is_collapsed)
        if self.is_collapsed:
            self.saved_height = self.height()
            self.resize(self.width(), 44)
        else:
            self.resize(self.width(), getattr(self, "saved_height", 240))

    def show_menu(self, pos=None):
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

        act_collapse = QAction(self.tr("collapse"), self)
        act_collapse.triggered.connect(self.toggle_collapse)
        menu.addAction(act_collapse)

        menu.addSeparator()

        lang_menu = menu.addMenu(self.tr("language"))
        for code, data in TRANSLATIONS.items():
            act = QAction(data["name"], self)
            if code == self.app_manager.lang:
                act.setText(f"✓ {data['name']}")
            act.triggered.connect(lambda checked, c=code: self.app_manager.set_language(c))
            lang_menu.addAction(act)

        menu.addSeparator()

        act_close = QAction(self.tr("close"), self)
        act_close.triggered.connect(QApplication.instance().quit)
        menu.addAction(act_close)

        menu.exec(self.menu_btn.mapToGlobal(QPoint(0, self.menu_btn.height())))

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.drag_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()
        elif event.button() == Qt.MouseButton.RightButton:
            self.show_menu(event.pos())

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.MouseButton.LeftButton:
            self.move(event.globalPosition().toPoint() - self.drag_pos)
            event.accept()

    def mouseDoubleClickEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.toggle_collapse()


class DeskBoxelsApp:
    def __init__(self):
        self.config = load_config()
        self.lang = self.config.get("language", "en")
        self.boxes = []
        self.create_box()

    def create_box(self):
        box = DeskBox(self)
        if self.boxes:
            offset = len(self.boxes) * 35
            box.move(120 + offset, 120 + offset)
        box.show()
        self.boxes.append(box)

    def set_language(self, lang_code):
        self.lang = lang_code
        self.config["language"] = lang_code
        save_config(self.config)
        for box in self.boxes:
            box.refresh_language()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(True)
    manager = DeskBoxelsApp()
    sys.exit(app.exec())
