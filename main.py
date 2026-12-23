import colorsys
import json
import os
import shutil
import sys
import subprocess
from PyQt6.QtCore import Qt, QPoint, QTimer, QRectF
from PyQt6.QtGui import (
    QAction,
    QColor,
    QConicalGradient,
    QLinearGradient,
    QPainter,
    QPainterPath,
    QPen,
    QPixmap,
    QBrush,
)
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
    QDialog,
    QCheckBox,
    QMessageBox,
    QLineEdit,
    QSlider,
    QComboBox,
    QFileDialog,
    QFormLayout,
    QGroupBox,
)

# ==========================================
# CORE LANGUAGES (English default, switchable live)
# ==========================================
TRANSLATIONS = {
    "en": {
        "name": "English",
        "default_title": "My Box",
        "recycle_title": "Recycle Bin",
        "new_box": "New Box",
        "new_recycle_box": "New Recycle Bin Box",
        "new_folder": "New Folder",
        "new_file": "New Text File",
        "customize": "Customize Box...",
        "open_location": "Open File Location",
        "toggle_star": "Toggle Star (Favorite)",
        "remove_item": "Remove Item",
        "send_to_recycle": "Send to Recycle Bin",
        "open_recycle_bin": "Open Windows Recycle Bin",
        "sort_name": "Sort by Name",
        "sort_type": "Sort by Type",
        "show_counter": "Show Item Counter",
        "show_search": "Show Search Bar",
        "lock_box": "Lock Position & Size",
        "auto_hide": "Auto-Hide (Roll-up)",
        "snap_grid": "Snap to Grid",
        "eco_mode": "Eco Mode (Light)",
        "adapt_wallpaper": "Adapt to Wallpaper",
        "export_cfg": "Export Config...",
        "import_cfg": "Import Config...",
        "language": "Language",
        "collapse": "Collapse / Expand",
        "close": "Close DeskBoxels",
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
        "picker_title": "Color Picker",
        "copy_hex": "Copy",
        "save": "Save",
        "bg_mode": "Background Mode",
        "bg_color": "Background Color",
        "bg_color2": "Gradient Color 2",
        "bg_image": "Background Image",
        "choose_image": "Choose Image...",
        "opacity": "Transparency (Opacity)",
        "border_mode": "Border Mode",
        "border_color": "Border Color",
        "title_text": "Box Title",
        "title_align": "Title Alignment",
    },
    "pt": {
        "name": "Português",
        "default_title": "A Minha Caixa",
        "recycle_title": "Reciclagem",
        "new_box": "Nova Caixa",
        "new_recycle_box": "Nova Caixa de Reciclagem",
        "new_folder": "Nova Pasta",
        "new_file": "Novo Ficheiro de Texto",
        "customize": "Personalizar Caixa...",
        "open_location": "Abrir Localização do Ficheiro",
        "toggle_star": "Marcar / Desmarcar Favorito",
        "remove_item": "Remover Item",
        "send_to_recycle": "Enviar para a Reciclagem",
        "open_recycle_bin": "Abrir Reciclagem do Windows",
        "sort_name": "Ordenar por Nome",
        "sort_type": "Ordenar por Tipo",
        "show_counter": "Mostrar Contador de Itens",
        "show_search": "Mostrar Barra de Pesquisa",
        "lock_box": "Bloquear Posição e Tamanho",
        "auto_hide": "Auto-Esconder (Roll-up)",
        "snap_grid": "Alinhamento Magnético (Grid)",
        "eco_mode": "Modo Economia (Leve)",
        "adapt_wallpaper": "Adaptar ao Fundo do Ecrã",
        "export_cfg": "Exportar Configuração...",
        "import_cfg": "Importar Configuração...",
        "language": "Idioma",
        "collapse": "Encolher / Expandir",
        "close": "Fechar DeskBoxels",
        "search_placeholder": "Pesquisar itens...",
        "empty_hint": "Arrasta ficheiros, pastas ou apps aqui\n(Botão direito para menu)",
        "recycle_hint": "Arrasta itens aqui para enviar\npara a Reciclagem do Windows",
        "folder_prompt_title": "Nova Pasta",
        "folder_prompt_label": "Nome da pasta:",
        "file_prompt_title": "Novo Ficheiro de Texto",
        "file_prompt_label": "Nome do ficheiro (ex.: notas.txt):",
        "remove_dialog_title": "Remover da Caixa",
        "remove_dialog_msg": "O que queres fazer com:\n{name}",
        "move_desktop": "Colocar no Ambiente de Trabalho",
        "remove_only": "Apenas Remover",
        "cancel": "Cancelar",
        "confirm_title": "Confirmar Ação",
        "confirm_desktop": "Colocar '{name}' de volta no Ambiente de Trabalho?",
        "confirm_remove_only": "Remover '{name}' desta Caixa?",
        "dont_ask_again": "Aceitar sempre (não perguntar novamente)",
        "error_title": "Erro",
        "move_error": "Não foi possível mover o item:\n{err}",
        "picker_title": "Seletor de Cores",
        "copy_hex": "Copiar",
        "save": "Guardar",
        "bg_mode": "Modo do Fundo",
        "bg_color": "Cor do Fundo",
        "bg_color2": "Cor 2 (Degradê)",
        "bg_image": "Imagem de Fundo",
        "choose_image": "Escolher Imagem...",
        "opacity": "Transparência (Opacidade)",
        "border_mode": "Modo da Borda",
        "border_color": "Cor da Borda",
        "title_text": "Título da Caixa",
        "title_align": "Alinhamento do Título",
    },
    "es": {
        "name": "Español",
        "default_title": "Mi Caja",
        "recycle_title": "Papelera",
        "new_box": "Nueva Caja",
        "new_recycle_box": "Nueva Caja Papelera",
        "new_folder": "Nueva Carpeta",
        "new_file": "Nuevo Archivo de Texto",
        "customize": "Personalizar Caja...",
        "open_location": "Abrir Ubicación del Archivo",
        "toggle_star": "Marcar / Desmarcar Favorito",
        "remove_item": "Quitar Elemento",
        "send_to_recycle": "Enviar a la Papelera",
        "open_recycle_bin": "Abrir Papelera de Windows",
        "sort_name": "Ordenar por Nombre",
        "sort_type": "Ordenar por Tipo",
        "show_counter": "Mostrar Contador de Elementos",
        "show_search": "Mostrar Barra de Búsqueda",
        "lock_box": "Bloquear Posición y Tamaño",
        "auto_hide": "Auto-Ocultar (Roll-up)",
        "snap_grid": "Ajustar a la Cuadrícula",
        "eco_mode": "Modo Ahorro (Ligero)",
        "adapt_wallpaper": "Adaptar al Fondo de Pantalla",
        "export_cfg": "Exportar Configuración...",
        "import_cfg": "Importar Configuración...",
        "language": "Idioma",
        "collapse": "Contraer / Expandir",
        "close": "Cerrar DeskBoxels",
        "search_placeholder": "Buscar elementos...",
        "empty_hint": "Arrastra archivos, carpetas o apps aquí\n(Clic derecho para menú)",
        "recycle_hint": "Arrastra elementos aquí para enviarlos\na la Papelera de Windows",
        "folder_prompt_title": "Nueva Carpeta",
        "folder_prompt_label": "Nombre de la carpeta:",
        "file_prompt_title": "Nuevo Archivo de Texto",
        "file_prompt_label": "Nombre del archivo (ej. notas.txt):",
        "remove_dialog_title": "Quitar de la Caja",
        "remove_dialog_msg": "¿Qué quieres hacer con:\n{name}",
        "move_desktop": "Mover al Escritorio",
        "remove_only": "Solo Quitar",
        "cancel": "Cancelar",
        "confirm_title": "Confirmar Acción",
        "confirm_desktop": "¿Mover '{name}' de vuelta al Escritorio?",
        "confirm_remove_only": "¿Quitar '{name}' de esta Caja?",
        "dont_ask_again": "Aceptar siempre (no volver a preguntar)",
        "error_title": "Error",
        "move_error": "No se pudo mover el elemento:\n{err}",
        "picker_title": "Selector de Color",
        "copy_hex": "Copiar",
        "save": "Guardar",
        "bg_mode": "Modo de Fondo",
        "bg_color": "Color de Fondo",
        "bg_color2": "Color 2 (Degradado)",
        "bg_image": "Imagen de Fondo",
        "choose_image": "Elegir Imagen...",
        "opacity": "Transparencia (Opacidad)",
        "border_mode": "Modo de Borde",
        "border_color": "Color de Borde",
        "title_text": "Título de la Caja",
        "title_align": "Alineación del Título",
    },
    "fr": {
        "name": "Français",
        "default_title": "Ma Boîte",
        "recycle_title": "Corbeille",
        "new_box": "Nouvelle Boîte",
        "new_recycle_box": "Nouvelle Boîte Corbeille",
        "new_folder": "Nouveau Dossier",
        "new_file": "Nouveau Fichier Texte",
        "customize": "Personnaliser la Boîte...",
        "open_location": "Ouvrir l'Emplacement",
        "toggle_star": "Ajouter / Retirer des Favoris",
        "remove_item": "Retirer l'Élément",
        "send_to_recycle": "Envoyer à la Corbeille",
        "open_recycle_bin": "Ouvrir la Corbeille Windows",
        "sort_name": "Trier par Nom",
        "sort_type": "Trier par Type",
        "show_counter": "Afficher le Compteur",
        "show_search": "Afficher la Recherche",
        "lock_box": "Verrouiller Position et Taille",
        "auto_hide": "Masquage Automatique",
        "snap_grid": "Aligner sur la Grille",
        "eco_mode": "Mode Éco (Léger)",
        "adapt_wallpaper": "Adapter au Fond d'Écran",
        "export_cfg": "Exporter la Config...",
        "import_cfg": "Importer la Config...",
        "language": "Langue",
        "collapse": "Réduire / Agrandir",
        "close": "Fermer DeskBoxels",
        "search_placeholder": "Rechercher...",
        "empty_hint": "Glissez fichiers, dossiers ou apps ici\n(Clic droit pour le menu)",
        "recycle_hint": "Glissez des éléments ici pour\nles envoyer à la Corbeille",
        "folder_prompt_title": "Nouveau Dossier",
        "folder_prompt_label": "Nom du dossier :",
        "file_prompt_title": "Nouveau Fichier Texte",
        "file_prompt_label": "Nom du fichier (ex. notes.txt) :",
        "remove_dialog_title": "Retirer de la Boîte",
        "remove_dialog_msg": "Que voulez-vous faire avec :\n{name}",
        "move_desktop": "Déplacer sur le Bureau",
        "remove_only": "Retirer Seulement",
        "cancel": "Annuler",
        "confirm_title": "Confirmer l'Action",
        "confirm_desktop": "Déplacer '{name}' vers le Bureau ?",
        "confirm_remove_only": "Retirer '{name}' de cette Boîte ?",
        "dont_ask_again": "Toujours accepter (ne plus demander)",
        "error_title": "Erreur",
        "move_error": "Impossible de déplacer l'élément :\n{err}",
        "picker_title": "Sélecteur de Couleur",
        "copy_hex": "Copier",
        "save": "Enregistrer",
        "bg_mode": "Mode du Fond",
        "bg_color": "Couleur du Fond",
        "bg_color2": "Couleur 2 (Dégradé)",
        "bg_image": "Image de Fond",
        "choose_image": "Choisir une Image...",
        "opacity": "Transparence (Opacité)",
        "border_mode": "Mode de Bordure",
        "border_color": "Couleur de Bordure",
        "title_text": "Titre de la Boîte",
        "title_align": "Alignement du Titre",
    },
    "de": {
        "name": "Deutsch",
        "default_title": "Meine Box",
        "recycle_title": "Papierkorb",
        "new_box": "Neue Box",
        "new_recycle_box": "Neue Papierkorb-Box",
        "new_folder": "Neuer Ordner",
        "new_file": "Neue Textdatei",
        "customize": "Box anpassen...",
        "open_location": "Dateispeicherort öffnen",
        "toggle_star": "Favorit umschalten",
        "remove_item": "Element entfernen",
        "send_to_recycle": "In den Papierkorb",
        "open_recycle_bin": "Windows-Papierkorb öffnen",
        "sort_name": "Nach Name sortieren",
        "sort_type": "Nach Typ sortieren",
        "show_counter": "Zähler anzeigen",
        "show_search": "Suchleiste anzeigen",
        "lock_box": "Position & Größe sperren",
        "auto_hide": "Automatisch einklappen",
        "snap_grid": "Am Raster ausrichten",
        "eco_mode": "Eco-Modus (Leicht)",
        "adapt_wallpaper": "An Hintergrund anpassen",
        "export_cfg": "Config exportieren...",
        "import_cfg": "Config importieren...",
        "language": "Sprache",
        "collapse": "Einklappen / Ausklappen",
        "close": "DeskBoxels schließen",
        "search_placeholder": "Suchen...",
        "empty_hint": "Dateien, Ordner oder Apps hierher ziehen\n(Rechtsklick für Menü)",
        "recycle_hint": "Elemente hierher ziehen, um sie in\nden Papierkorb zu verschieben",
        "folder_prompt_title": "Neuer Ordner",
        "folder_prompt_label": "Ordnername:",
        "file_prompt_title": "Neue Textdatei",
        "file_prompt_label": "Dateiname (z. B. notizen.txt):",
        "remove_dialog_title": "Aus Box entfernen",
        "remove_dialog_msg": "Was möchtest du tun mit:\n{name}",
        "move_desktop": "Auf Desktop verschieben",
        "remove_only": "Nur entfernen",
        "cancel": "Abbrechen",
        "confirm_title": "Aktion bestätigen",
        "confirm_desktop": "'{name}' zurück auf den Desktop verschieben?",
        "confirm_remove_only": "'{name}' aus dieser Box entfernen?",
        "dont_ask_again": "Immer annehmen (nicht mehr fragen)",
        "error_title": "Fehler",
        "move_error": "Element konnte nicht verschoben werden:\n{err}",
        "picker_title": "Farbwähler",
        "copy_hex": "Kopieren",
        "save": "Speichern",
        "bg_mode": "Hintergrund-Modus",
        "bg_color": "Hintergrundfarbe",
        "bg_color2": "Farbe 2 (Verlauf)",
        "bg_image": "Hintergrundbild",
        "choose_image": "Bild wählen...",
        "opacity": "Transparenz (Deckkraft)",
        "border_mode": "Rahmen-Modus",
        "border_color": "Rahmenfarbe",
        "title_text": "Box-Titel",
        "title_align": "Titel-Ausrichtung",
    },
}

CONFIG_FILE = "deskboxels_config.json"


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
    """Envia um ficheiro/pasta para a Reciclagem do Windows de forma segura."""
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
        "boxes": [],
    }


def save_config(cfg):
    try:
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(cfg, f, indent=2, ensure_ascii=False)
    except Exception:
        pass


# ==========================================
# SELETOR DE CORES VISUAL (HEX / RGB / CMYK / HSV / HSL)
# ==========================================
class SatValSquare(QWidget):
    def __init__(self, picker):
        super().__init__()
        self.picker = picker
        self.setMinimumSize(240, 180)
        self.hue = 0.12
        self.sat = 0.99
        self.val = 0.99

    def paintEvent(self, event):
        painter = QPainter(self)
        rect = self.rect()
        base = QColor.fromHsvF(self.hue, 1.0, 1.0)
        painter.fillRect(rect, base)

        grad_white = QLinearGradient(0, 0, rect.width(), 0)
        grad_white.setColorAt(0, QColor(255, 255, 255, 255))
        grad_white.setColorAt(1, QColor(255, 255, 255, 0))
        painter.fillRect(rect, grad_white)

        grad_black = QLinearGradient(0, 0, 0, rect.height())
        grad_black.setColorAt(0, QColor(0, 0, 0, 0))
        grad_black.setColorAt(1, QColor(0, 0, 0, 255))
        painter.fillRect(rect, grad_black)

        x = int(self.sat * rect.width())
        y = int((1.0 - self.val) * rect.height())
        painter.setPen(QPen(Qt.GlobalColor.white, 2))
        painter.drawEllipse(QPoint(x, y), 7, 7)

    def _pick(self, pos):
        w = max(1, self.width())
        h = max(1, self.height())
        self.sat = max(0.0, min(1.0, pos.x() / w))
        self.val = max(0.0, min(1.0, 1.0 - (pos.y() / h)))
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
            QLineEdit {
                background-color: #262830; color: white;
                border: 1px solid #3c3f4c; border-radius: 6px; padding: 5px;
                font-family: "Segoe UI"; font-size: 12px;
            }
            QPushButton {
                background-color: #2d303a; color: white;
                border: 1px solid #444757; border-radius: 6px; padding: 6px 12px;
            }
            QPushButton:hover { background-color: #3a7bd5; border-color: #3a7bd5; }
        """)
        self.selected_color = QColor(initial_hex)
        if not self.selected_color.isValid():
            self.selected_color = QColor("#fcba03")

        layout = QVBoxLayout(self)
        top_row = QHBoxLayout()

        self.preview = QLabel()
        self.preview.setFixedSize(95, 180)
        top_row.addWidget(self.preview)

        self.sv_square = SatValSquare(self)
        h, s, v, _ = self.selected_color.getHsvF()
        self.sv_square.hue = max(0.0, h)
        self.sv_square.sat = s
        self.sv_square.val = v
        top_row.addWidget(self.sv_square)
        layout.addLayout(top_row)

        self.hue_slider = QSlider(Qt.Orientation.Horizontal)
        self.hue_slider.setRange(0, 359)
        self.hue_slider.setValue(int(max(0.0, h) * 359))
        self.hue_slider.setStyleSheet("""
            QSlider::groove:horizontal {
                height: 10px; border-radius: 5px;
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #ff0000, stop:0.17 #ffff00, stop:0.33 #00ff00,
                    stop:0.5 #00ffff, stop:0.67 #0000ff, stop:0.83 #ff00ff, stop:1 #ff0000);
            }
            QSlider::handle:horizontal {
                width: 16px; height: 16px; margin: -4px 0;
                border-radius: 8px; background: white; border: 2px solid #fcba03;
            }
        """)
        self.hue_slider.valueChanged.connect(self.on_hue_change)
        layout.addWidget(self.hue_slider)

        hex_row = QHBoxLayout()
        self.hex_edit = QLineEdit()
        self.hex_edit.editingFinished.connect(self.on_hex_edited)
        copy_btn = QPushButton(copy_text)
        copy_btn.clicked.connect(lambda: QApplication.clipboard().setText(self.hex_edit.text()))
        hex_row.addWidget(QLabel("HEX:"))
        hex_row.addWidget(self.hex_edit)
        hex_row.addWidget(copy_btn)
        layout.addLayout(hex_row)

        vals_row = QHBoxLayout()
        self.lbl_rgb = QLabel()
        self.lbl_cmyk = QLabel()
        self.lbl_hsv = QLabel()
        self.lbl_hsl = QLabel()
        for lbl in (self.lbl_rgb, self.lbl_cmyk, self.lbl_hsv, self.lbl_hsl):
            lbl.setStyleSheet("background:#262830; border:1px solid #3c3f4c; border-radius:6px; padding:6px;")
            vals_row.addWidget(lbl)
        layout.addLayout(vals_row)

        btn_row = QHBoxLayout()
        btn_ok = QPushButton("OK")
        btn_cancel = QPushButton("Cancel")
        btn_ok.clicked.connect(self.accept)
        btn_cancel.clicked.connect(self.reject)
        btn_row.addStretch()
        btn_row.addWidget(btn_ok)
        btn_row.addWidget(btn_cancel)
        layout.addLayout(btn_row)

        self.sync_from_hsv()

    def on_hue_change(self, val):
        self.sv_square.hue = val / 359.0
        self.sv_square.update()
        self.sync_from_hsv()

    def on_hex_edited(self):
        c = QColor(self.hex_edit.text().strip())
        if c.isValid():
            h, s, v, _ = c.getHsvF()
            self.sv_square.hue = max(0.0, h)
            self.sv_square.sat = s
            self.sv_square.val = v
            self.hue_slider.blockSignals(True)
            self.hue_slider.setValue(int(max(0.0, h) * 359))
            self.hue_slider.blockSignals(False)
            self.sv_square.update()
            self.sync_from_hsv()

    def sync_from_hsv(self):
        c = QColor.fromHsvF(self.sv_square.hue, self.sv_square.sat, self.sv_square.val)
        self.selected_color = c
        self.preview.setStyleSheet(f"background-color: {c.name()}; border-radius: 6px;")
        self.hex_edit.setText(c.name())
        r, g, b = c.red(), c.green(), c.blue()
        self.lbl_rgb.setText(f"RGB\n{r}, {g}, {b}")

        k = 1 - max(r / 255, g / 255, b / 255)
        if k < 1:
            cy = (1 - r / 255 - k) / (1 - k)
            mg = (1 - g / 255 - k) / (1 - k)
            yw = (1 - b / 255 - k) / (1 - k)
        else:
            cy = mg = yw = 0
        self.lbl_cmyk.setText(f"CMYK\n{int(cy*100)}%, {int(mg*100)}%, {int(yw*100)}%, {int(k*100)}%")

        h, s, v, _ = c.getHsv()
        self.lbl_hsv.setText(f"HSV\n{max(0,h)}°, {int(s/2.55)}%, {int(v/2.55)}%")

        hl, ls, ll = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
        self.lbl_hsl.setText(f"HSL\n{int(hl*360)}°, {int(ll*100)}%, {int(ls*100)}%")


# ==========================================
# DIÁLOGO DE PERSONALIZAÇÃO DA BOXEL
# ==========================================
class CustomizeBoxDialog(QDialog):
    def __init__(self, box):
        super().__init__(box)
        self.box = box
        self.setWindowTitle(box.tr("customize"))
        self.setStyleSheet("""
            QDialog { background-color: #1e1e24; color: white; }
            QLabel, QCheckBox { color: #e2e2ee; font-family: "Segoe UI"; font-size: 12px; }
            QLineEdit, QComboBox {
                background: #2b2b34; color: white; border: 1px solid #454554;
                border-radius: 6px; padding: 5px;
            }
            QPushButton {
                background: #2e2e3a; color: white; border: 1px solid #454554;
                border-radius: 6px; padding: 6px 12px;
            }
            QPushButton:hover { background: #3a7bd5; }
        """)
        self.cfg = dict(box.style_cfg)
        form = QFormLayout(self)

        self.title_edit = QLineEdit(box.raw_title or "")
        form.addRow(box.tr("title_text"), self.title_edit)

        self.align_combo = QComboBox()
        self.align_combo.addItems(["left", "center", "right"])
        self.align_combo.setCurrentText(self.cfg.get("title_align", "left"))
        form.addRow(box.tr("title_align"), self.align_combo)

        self.bg_mode = QComboBox()
        self.bg_mode.addItems(["solid", "gradient", "rainbow", "image"])
        self.bg_mode.setCurrentText(self.cfg.get("bg_mode", "solid"))
        form.addRow(box.tr("bg_mode"), self.bg_mode)

        btn_bg1 = QPushButton(self.cfg.get("bg_color", "#18181e"))
        btn_bg1.clicked.connect(lambda: self._pick_color("bg_color", btn_bg1))
        form.addRow(box.tr("bg_color"), btn_bg1)

        btn_bg2 = QPushButton(self.cfg.get("bg_color2", "#2d2a4a"))
        btn_bg2.clicked.connect(lambda: self._pick_color("bg_color2", btn_bg2))
        form.addRow(box.tr("bg_color2"), btn_bg2)

        btn_img = QPushButton(box.tr("choose_image"))
        btn_img.clicked.connect(self._pick_image)
        form.addRow(box.tr("bg_image"), btn_img)

        self.opacity_slider = QSlider(Qt.Orientation.Horizontal)
        self.opacity_slider.setRange(25, 255)
        self.opacity_slider.setValue(int(self.cfg.get("opacity", 190)))
        form.addRow(box.tr("opacity"), self.opacity_slider)

        self.border_mode = QComboBox()
        self.border_mode.addItems(["solid", "rainbow", "rotating_rainbow"])
        self.border_mode.setCurrentText(self.cfg.get("border_mode", "solid"))
        form.addRow(box.tr("border_mode"), self.border_mode)

        btn_border = QPushButton(self.cfg.get("border_color", "#555568"))
        btn_border.clicked.connect(lambda: self._pick_color("border_color", btn_border))
        form.addRow(box.tr("border_color"), btn_border)

        self.adapt_cb = QCheckBox(box.tr("adapt_wallpaper"))
        self.adapt_cb.setChecked(bool(self.cfg.get("adapt_wallpaper", False)))
        form.addRow(self.adapt_cb)

        btn_row = QHBoxLayout()
        btn_save = QPushButton(box.tr("save"))
        btn_cancel = QPushButton(box.tr("cancel"))
        btn_save.clicked.connect(self.accept)
        btn_cancel.clicked.connect(self.reject)
        btn_row.addStretch()
        btn_row.addWidget(btn_save)
        btn_row.addWidget(btn_cancel)
        form.addRow(btn_row)

    def _pick_color(self, key, btn):
        dlg = RichColorPickerDialog(
            self,
            initial_hex=self.cfg.get(key, "#fcba03"),
            title=self.box.tr("picker_title"),
            copy_text=self.box.tr("copy_hex"),
        )
        if dlg.exec() == QDialog.DialogCode.Accepted:
            hx = dlg.selected_color.name()
            self.cfg[key] = hx
            btn.setText(hx)

    def _pick_image(self):
        path, _ = QFileDialog.getOpenFileName(
            self, self.box.tr("choose_image"), "", "Images (*.png *.jpg *.jpeg *.webp *.bmp)"
        )
        if path:
            self.cfg["bg_image"] = path
            self.bg_mode.setCurrentText("image")

    def apply_to_box(self):
        self.box.raw_title = self.title_edit.text().strip() or None
        self.cfg["title_align"] = self.align_combo.currentText()
        self.cfg["bg_mode"] = self.bg_mode.currentText()
        self.cfg["opacity"] = self.opacity_slider.value()
        self.cfg["border_mode"] = self.border_mode.currentText()
        self.cfg["adapt_wallpaper"] = self.adapt_cb.isChecked()
        self.box.style_cfg = self.cfg
        self.box.load_bg_pixmap()
        self.box.refresh_ui()
        self.box.update()


# ==========================================
# DIÁLOGO DE REMOVER (Desktop / Remover + Aceitar sempre)
# ==========================================
class RemoveChoiceDialog(QDialog):
    def __init__(self, parent_box, item_name):
        super().__init__(parent_box)
        self.parent_box = parent_box
        self.chosen_mode = None

        self.setWindowTitle(parent_box.tr("remove_dialog_title"))
        self.setStyleSheet("""
            QDialog { background-color: #1e1e24; color: white; }
            QLabel { color: white; font-family: "Segoe UI"; font-size: 12px; }
            QCheckBox { color: #d0d0dc; font-family: "Segoe UI"; font-size: 11px; }
            QPushButton {
                background-color: #2e2e38; color: white;
                border: 1px solid #454554; border-radius: 6px; padding: 7px 14px;
            }
            QPushButton:hover { background-color: #3a7bd5; border-color: #3a7bd5; }
        """)

        layout = QVBoxLayout(self)
        msg = QLabel(parent_box.tr("remove_dialog_msg").format(name=item_name))
        msg.setWordWrap(True)
        layout.addWidget(msg)

        self.dont_ask_cb = QCheckBox(parent_box.tr("dont_ask_again"))
        layout.addWidget(self.dont_ask_cb)

        btn_row = QHBoxLayout()
        btn_desktop = QPushButton(parent_box.tr("move_desktop"))
        btn_remove = QPushButton(parent_box.tr("remove_only"))
        btn_cancel = QPushButton(parent_box.tr("cancel"))

        btn_desktop.clicked.connect(lambda: self._pick("desktop"))
        btn_remove.clicked.connect(lambda: self._pick("remove_only"))
        btn_cancel.clicked.connect(self.reject)

        btn_row.addWidget(btn_desktop)
        btn_row.addWidget(btn_remove)
        btn_row.addWidget(btn_cancel)
        layout.addLayout(btn_row)

    def _pick(self, mode):
        item_name = self.parent_box.pending_remove_name
        confirm_text = (
            self.parent_box.tr("confirm_desktop").format(name=item_name)
            if mode == "desktop"
            else self.parent_box.tr("confirm_remove_only").format(name=item_name)
        )
        ans = QMessageBox.question(
            self,
            self.parent_box.tr("confirm_title"),
            confirm_text,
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
# LISTA COM DRAG & DROP + MENU DO ITEM
# ==========================================
class DropListWidget(QListWidget):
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
            QMenu {
                background-color: #202026; color: white;
                border: 1px solid #3c3c46; border-radius: 8px; padding: 4px;
            }
            QMenu::item { padding: 6px 18px; border-radius: 4px; }
            QMenu::item:selected { background-color: #3a7bd5; }
        """)

        act_loc = QAction(self.parent_box.tr("open_location"), self)
        act_loc.triggered.connect(lambda: self.open_location(path))
        menu.addAction(act_loc)

        act_star = QAction(self.parent_box.tr("toggle_star"), self)
        act_star.triggered.connect(lambda: self.parent_box.toggle_star(path))
        menu.addAction(act_star)

        menu.addSeparator()

        act_recycle = QAction(self.parent_box.tr("send_to_recycle"), self)
        act_recycle.triggered.connect(lambda: self.parent_box.recycle_item(item))
        menu.addAction(act_recycle)

        act_remove = QAction(self.parent_box.tr("remove_item"), self)
        act_remove.triggered.connect(lambda: self.parent_box.handle_remove_item(item))
        menu.addAction(act_remove)

        menu.exec(self.mapToGlobal(pos))

    def open_location(self, path):
        if path and os.path.exists(path):
            folder = os.path.dirname(path)
            try:
                os.startfile(folder)
            except Exception:
                pass


# ==========================================
# BOXEL PRINCIPAL (CUSTOM PINTURA + RECURSOS)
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
        self.box_type = data.get("box_type", "normal")  # "normal" | "recycle"
        self.raw_title = data.get("title")
        self.items_paths = list(data.get("items", []))
        self.starred_paths = list(data.get("starred", []))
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
            "opacity": 190,
            "border_mode": "solid",
            "border_color": "#4e4f62",
            "title_align": "left",
            "adapt_wallpaper": False,
        })

        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint
            | Qt.WindowType.Tool
            | Qt.WindowType.WindowStaysOnBottomHint
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.resize(data.get("width", 320), data.get("height", 270))
        self.move(data.get("x", 120), data.get("y", 120))
        self.setAcceptDrops(True)

        self.outer_layout = QVBoxLayout(self)
        self.outer_layout.setContentsMargins(10, 10, 10, 10)
        self.outer_layout.setSpacing(6)

        # Cabeçalho
        header = QHBoxLayout()
        self.title_label = QLabel("")
        self.title_label.setStyleSheet("""
            color: rgba(255, 255, 255, 240);
            font-family: "Segoe UI"; font-size: 13px; font-weight: 600;
        """)
        header.addWidget(self.title_label, 1)

        self.menu_btn = QPushButton("⋯")
        self.menu_btn.setStyleSheet("""
            QPushButton {
                color: rgba(255,255,255,200); background: transparent;
                border: none; font-size: 16px; padding: 2px 6px; border-radius: 6px;
            }
            QPushButton:hover { background-color: rgba(255,255,255,30); color: white; }
        """)
        self.menu_btn.clicked.connect(lambda: self.show_menu())
        header.addWidget(self.menu_btn)
        self.outer_layout.addLayout(header)

        # Área de conteúdo
        self.content_area = QWidget()
        self.content_area.setAcceptDrops(True)
        content_layout = QVBoxLayout(self.content_area)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(6)

        self.search_bar = QLineEdit()
        self.search_bar.setStyleSheet("""
            QLineEdit {
                background-color: rgba(255,255,255,22); color: white;
                border: 1px solid rgba(255,255,255,35); border-radius: 6px; padding: 4px 8px;
                font-family: "Segoe UI"; font-size: 11px;
            }
        """)
        self.search_bar.textChanged.connect(self.apply_filter)
        content_layout.addWidget(self.search_bar)

        self.hint_label = QLabel("")
        self.hint_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.hint_label.setAcceptDrops(True)
        self.hint_label.setStyleSheet("""
            color: rgba(255,255,255,140); font-family: "Segoe UI"; font-size: 11px;
        """)
        content_layout.addWidget(self.hint_label)

        self.item_list = DropListWidget(self)
        self.item_list.setStyleSheet("""
            QListWidget {
                background: transparent; border: none; color: rgba(255,255,255,230);
                font-family: "Segoe UI"; font-size: 12px;
            }
            QListWidget::item { padding: 4px 6px; border-radius: 6px; }
            QListWidget::item:hover { background-color: rgba(255,255,255,25); }
        """)
        content_layout.addWidget(self.item_list)
        self.outer_layout.addWidget(self.content_area)

        # Timer da borda arco-íris animada
        self.anim_timer = QTimer(self)
        self.anim_timer.timeout.connect(self._tick_animation)
        self.anim_timer.start(45)

        self.load_bg_pixmap()
        self.reload_items()
        self.refresh_ui()

    def _tick_animation(self):
        if self.app_manager.eco_mode:
            return
        if self.style_cfg.get("border_mode") == "rotating_rainbow":
            self.border_angle = (self.border_angle + 4.0) % 360.0
            self.update()

    def load_bg_pixmap(self):
        img = self.style_cfg.get("bg_image", "")
        if img and os.path.exists(img):
            self.bg_pixmap = QPixmap(img)
        else:
            self.bg_pixmap = None

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        rect = QRectF(self.rect()).adjusted(1.5, 1.5, -1.5, -1.5)
        path = QPainterPath()
        path.addRoundedRect(rect, 12, 12)
        painter.setClipPath(path)

        alpha = int(self.style_cfg.get("opacity", 190))
        bg_mode = self.style_cfg.get("bg_mode", "solid")

        if bg_mode == "image" and self.bg_pixmap:
            painter.setOpacity(alpha / 255.0)
            painter.drawPixmap(self.rect(), self.bg_pixmap)
            painter.setOpacity(1.0)
        elif bg_mode == "gradient":
            c1 = QColor(self.style_cfg.get("bg_color", "#18181e"))
            c2 = QColor(self.style_cfg.get("bg_color2", "#282644"))
            c1.setAlpha(alpha)
            c2.setAlpha(alpha)
            grad = QLinearGradient(0, 0, self.width(), self.height())
            grad.setColorAt(0, c1)
            grad.setColorAt(1, c2)
            painter.fillPath(path, grad)
        elif bg_mode == "rainbow":
            grad = QLinearGradient(0, 0, self.width(), self.height())
            for i, col in enumerate(["#ff3b30", "#ff9500", "#ffcc00", "#34c759", "#007aff", "#af52de"]):
                qc = QColor(col)
                qc.setAlpha(alpha)
                grad.setColorAt(i / 5.0, qc)
            painter.fillPath(path, grad)
        else:
            c = QColor(self.style_cfg.get("bg_color", "#18181e"))
            c.setAlpha(alpha)
            painter.fillPath(path, c)

        # Borda
        painter.setClipping(False)
        b_mode = self.style_cfg.get("border_mode", "solid")
        if b_mode in ("rainbow", "rotating_rainbow"):
            center = rect.center()
            angle = self.border_angle if b_mode == "rotating_rainbow" else 0.0
            cg = QConicalGradient(center, angle)
            cg.setColorAt(0.0, QColor("#ff0000"))
            cg.setColorAt(0.17, QColor("#ffff00"))
            cg.setColorAt(0.33, QColor("#00ff00"))
            cg.setColorAt(0.5, QColor("#00ffff"))
            cg.setColorAt(0.67, QColor("#0000ff"))
            cg.setColorAt(0.83, QColor("#ff00ff"))
            cg.setColorAt(1.0, QColor("#ff0000"))
            pen = QPen(QBrush(cg), 2.6)
        else:
            bc = QColor(self.style_cfg.get("border_color", "#4e4f62"))
            pen = QPen(bc, 1.5)

        painter.setPen(pen)
        painter.drawRoundedRect(rect, 12, 12)

    def tr(self, key):
        lang = self.app_manager.lang
        return TRANSLATIONS.get(lang, TRANSLATIONS["en"]).get(key, key)

    def get_display_title(self):
        default_key = "recycle_title" if self.box_type == "recycle" else "default_title"
        base = self.raw_title if self.raw_title else self.tr(default_key)
        prefix = "🔒 " if self.is_locked else ("🗑️ " if self.box_type == "recycle" else "")
        if self.app_manager.show_counter and self.box_type != "recycle":
            return f"{prefix}{base} ({len(self.items_paths)})"
        return f"{prefix}{base}"

    def ingest_path(self, src_path):
        norm_src = os.path.normpath(src_path)
        if not os.path.exists(norm_src):
            return

        # Se for Boxel de Reciclagem, envia direto para a Reciclagem do Windows
        if self.box_type == "recycle":
            send_to_windows_recycle_bin(norm_src)
            return

        try:
            if os.path.commonpath([norm_src, self.base_dir]) == self.base_dir:
                self._register_item(norm_src)
                return
        except Exception:
            pass

        dest = unique_dest_path(self.base_dir, os.path.basename(norm_src))
        try:
            shutil.move(norm_src, dest)
            self._register_item(dest)
        except Exception as exc:
            QMessageBox.warning(
                self, self.tr("error_title"), self.tr("move_error").format(err=str(exc))
            )

    def _register_item(self, path):
        norm = os.path.normpath(path)
        if norm not in self.items_paths:
            self.items_paths.append(norm)
            self.reload_items()
            self.refresh_ui()

    def reload_items(self):
        self.item_list.clear()
        valid = [os.path.normpath(p) for p in self.items_paths if os.path.exists(p)]
        # Favoritos sempre no topo
        valid.sort(key=lambda p: (0 if p in self.starred_paths else 1, os.path.basename(p).lower()))
        self.items_paths = valid
        for p in self.items_paths:
            name = os.path.basename(p) or p
            star = "★ " if p in self.starred_paths else ""
            icon = "📁 " if os.path.isdir(p) else "📄 "
            item = QListWidgetItem(f"{star}{icon}{name}")
            item.setData(Qt.ItemDataRole.UserRole, p)
            item.setToolTip(p)
            self.item_list.addItem(item)
        self.apply_filter(self.search_bar.text())

    def apply_filter(self, query):
        q = query.strip().lower()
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

    def recycle_item(self, list_item):
        path = list_item.data(Qt.ItemDataRole.UserRole)
        if path and os.path.exists(path):
            if send_to_windows_recycle_bin(path):
                if path in self.items_paths:
                    self.items_paths.remove(path)
                self.reload_items()
                self.refresh_ui()
                self.app_manager.save_state()

    def handle_remove_item(self, list_item):
        path = list_item.data(Qt.ItemDataRole.UserRole)
        name = os.path.basename(path) if path else ""
        self.pending_remove_name = name

        mode = self.app_manager.always_remove_mode
        if mode is None:
            dlg = RemoveChoiceDialog(self, name)
            if dlg.exec() != QDialog.DialogCode.Accepted or not dlg.chosen_mode:
                return
            mode = dlg.chosen_mode

        if mode == "desktop" and path and os.path.exists(path):
            desktop = get_desktop_dir()
            os.makedirs(desktop, exist_ok=True)
            dest = unique_dest_path(desktop, os.path.basename(path))
            try:
                shutil.move(path, dest)
            except Exception as exc:
                QMessageBox.warning(
                    self, self.tr("error_title"), self.tr("move_error").format(err=str(exc))
                )
                return

        if path in self.items_paths:
            self.items_paths.remove(path)
        self.reload_items()
        self.refresh_ui()
        self.app_manager.save_state()

    def create_folder_inside(self):
        name, ok = QInputDialog.getText(self, self.tr("folder_prompt_title"), self.tr("folder_prompt_label"))
        if ok and name.strip():
            folder_path = os.path.join(self.base_dir, name.strip())
            os.makedirs(folder_path, exist_ok=True)
            self._register_item(folder_path)
            self.app_manager.save_state()

    def create_file_inside(self):
        name, ok = QInputDialog.getText(self, self.tr("file_prompt_title"), self.tr("file_prompt_label"))
        if ok and name.strip():
            clean_name = name.strip()
            if "." not in clean_name:
                clean_name += ".txt"
            file_path = os.path.join(self.base_dir, clean_name)
            if not os.path.exists(file_path):
                with open(file_path, "w", encoding="utf-8") as f:
                    f.write("")
            self._register_item(file_path)
            self.app_manager.save_state()

    def refresh_ui(self):
        self.title_label.setText(self.get_display_title())
        align_map = {
            "left": Qt.AlignmentFlag.AlignLeft,
            "center": Qt.AlignmentFlag.AlignCenter,
            "right": Qt.AlignmentFlag.AlignRight,
        }
        self.title_label.setAlignment(align_map.get(self.style_cfg.get("title_align", "left"), Qt.AlignmentFlag.AlignLeft))
        self.search_bar.setPlaceholderText(self.tr("search_placeholder"))
        self.search_bar.setVisible(self.show_search and self.box_type != "recycle")

        if self.box_type == "recycle":
            self.hint_label.setText(self.tr("recycle_hint"))
            self.hint_label.setVisible(True)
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
            self.resize(self.width(), getattr(self, "saved_height", 270))

    def enterEvent(self, event):
        if self.auto_hide and self.is_collapsed:
            self.toggle_collapse(False)
        super().enterEvent(event)

    def leaveEvent(self, event):
        if self.auto_hide and not self.is_collapsed:
            self.toggle_collapse(True)
        super().leaveEvent(event)

    def open_customize(self):
        dlg = CustomizeBoxDialog(self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            dlg.apply_to_box()
            self.app_manager.save_state()

    def show_menu(self, global_pos=None):
        menu = QMenu(self)
        menu.setStyleSheet("""
            QMenu {
                background-color: #202026; color: white;
                border: 1px solid #3c3c46; border-radius: 8px; padding: 4px;
            }
            QMenu::item { padding: 6px 18px; border-radius: 4px; }
            QMenu::item:selected { background-color: #3a7bd5; }
        """)

        act_cust = QAction(self.tr("customize"), self)
        act_cust.triggered.connect(self.open_customize)
        menu.addAction(act_cust)

        act_new = QAction(self.tr("new_box"), self)
        act_new.triggered.connect(lambda: self.app_manager.create_box("normal"))
        menu.addAction(act_new)

        act_rec_new = QAction(self.tr("new_recycle_box"), self)
        act_rec_new.triggered.connect(lambda: self.app_manager.create_box("recycle"))
        menu.addAction(act_rec_new)

        if self.box_type == "recycle":
            act_open_rec = QAction(self.tr("open_recycle_bin"), self)
            act_open_rec.triggered.connect(open_windows_recycle_bin)
            menu.addAction(act_open_rec)
        else:
            act_folder = QAction(self.tr("new_folder"), self)
            act_folder.triggered.connect(self.create_folder_inside)
            menu.addAction(act_folder)

            act_file = QAction(self.tr("new_file"), self)
            act_file.triggered.connect(self.create_file_inside)
            menu.addAction(act_file)

            menu.addSeparator()
            act_sn = QAction(self.tr("sort_name"), self)
            act_sn.triggered.connect(lambda: self._sort_items("name"))
            menu.addAction(act_sn)

            act_st = QAction(self.tr("sort_type"), self)
            act_st.triggered.connect(lambda: self._sort_items("type"))
            menu.addAction(act_st)

        menu.addSeparator()

        act_counter = QAction(self.tr("show_counter"), self)
        act_counter.setCheckable(True)
        act_counter.setChecked(self.app_manager.show_counter)
        act_counter.triggered.connect(self.app_manager.toggle_counter)
        menu.addAction(act_counter)

        act_search = QAction(self.tr("show_search"), self)
        act_search.setCheckable(True)
        act_search.setChecked(self.show_search)
        act_search.triggered.connect(self._toggle_search)
        menu.addAction(act_search)

        act_lock = QAction(self.tr("lock_box"), self)
        act_lock.setCheckable(True)
        act_lock.setChecked(self.is_locked)
        act_lock.triggered.connect(self._toggle_lock)
        menu.addAction(act_lock)

        act_ah = QAction(self.tr("auto_hide"), self)
        act_ah.setCheckable(True)
        act_ah.setChecked(self.auto_hide)
        act_ah.triggered.connect(self._toggle_auto_hide)
        menu.addAction(act_ah)

        act_snap = QAction(self.tr("snap_grid"), self)
        act_snap.setCheckable(True)
        act_snap.setChecked(self.app_manager.snap_grid)
        act_snap.triggered.connect(self.app_manager.toggle_snap)
        menu.addAction(act_snap)

        act_eco = QAction(self.tr("eco_mode"), self)
        act_eco.setCheckable(True)
        act_eco.setChecked(self.app_manager.eco_mode)
        act_eco.triggered.connect(self.app_manager.toggle_eco)
        menu.addAction(act_eco)

        act_collapse = QAction(self.tr("collapse"), self)
        act_collapse.triggered.connect(lambda: self.toggle_collapse())
        menu.addAction(act_collapse)

        menu.addSeparator()

        act_exp = QAction(self.tr("export_cfg"), self)
        act_exp.triggered.connect(self.app_manager.export_config)
        menu.addAction(act_exp)

        act_imp = QAction(self.tr("import_cfg"), self)
        act_imp.triggered.connect(self.app_manager.import_config)
        menu.addAction(act_imp)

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

    def _sort_items(self, by):
        if by == "name":
            self.items_paths.sort(key=lambda p: (0 if p in self.starred_paths else 1, os.path.basename(p).lower()))
        else:
            self.items_paths.sort(key=lambda p: (0 if os.path.isdir(p) else 1, os.path.splitext(p)[1].lower(), os.path.basename(p).lower()))
        self.reload_items()
        self.app_manager.save_state()

    def _toggle_search(self):
        self.show_search = not self.show_search
        self.refresh_ui()
        self.app_manager.save_state()

    def _toggle_lock(self):
        self.is_locked = not self.is_locked
        self.refresh_ui()
        self.app_manager.save_state()

    def _toggle_auto_hide(self):
        self.auto_hide = not self.auto_hide
        self.app_manager.save_state()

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
                    self.ingest_path(local_path)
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
            new_pos = event.globalPosition().toPoint() - self.drag_pos
            if self.app_manager.snap_grid:
                grid = 20
                new_pos = QPoint(round(new_pos.x() / grid) * grid, round(new_pos.y() / grid) * grid)
            self.move(new_pos)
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
            "is_locked": self.is_locked,
            "auto_hide": self.auto_hide,
            "show_search": self.show_search,
            "base_dir": self.base_dir,
            "style_cfg": self.style_cfg,
        }


class DeskBoxelsApp:
    def __init__(self):
        self.config = load_config()
        self.lang = self.config.get("language", "en")
        self.show_counter = self.config.get("show_counter", True)
        self.always_remove_mode = self.config.get("always_remove_mode")
        self.snap_grid = self.config.get("snap_grid", False)
        self.eco_mode = self.config.get("eco_mode", False)
        self.boxes = []

        saved_boxes = self.config.get("boxes", [])
        if saved_boxes:
            for b_data in saved_boxes:
                box = DeskBox(self, b_data)
                box.show()
                self.boxes.append(box)
        else:
            self.create_box("normal")
            self.save_state()

    def create_box(self, box_type="normal"):
        box = DeskBox(self, {"box_type": box_type})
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

    def toggle_snap(self):
        self.snap_grid = not self.snap_grid
        self.save_state()

    def toggle_eco(self):
        self.eco_mode = not self.eco_mode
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
            for b_data in self.config.get("boxes", []):
                box = DeskBox(self, b_data)
                box.show()
                self.boxes.append(box)

    def save_state(self):
        self.config["language"] = self.lang
        self.config["show_counter"] = self.show_counter
        self.config["always_remove_mode"] = self.always_remove_mode
        self.config["snap_grid"] = self.snap_grid
        self.config["eco_mode"] = self.eco_mode
        self.config["boxes"] = [b.to_dict() for b in self.boxes]
        save_config(self.config)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(True)
    manager = DeskBoxelsApp()
    sys.exit(app.exec())
