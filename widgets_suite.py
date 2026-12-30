import functools
import http.server
import io
import math
import os
import socket
import socketserver
import subprocess
import sys
import threading
import urllib.parse
from typing import Dict, List, Optional, Tuple

from PyQt6.QtCore import QPoint, QRect, QTimer, Qt
from PyQt6.QtGui import QColor, QKeySequence, QPainter, QPixmap, QShortcut
from PyQt6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QFileDialog,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QSpinBox,
    QVBoxLayout,
    QWidget,
)

try:
    import qrcode
except ImportError:
    qrcode = None

try:
    from smart_ai import LocalSmartAI
except ImportError:
    LocalSmartAI = None


def get_local_lan_ip() -> str:
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


class _LocalShareServer:
    """Servidor HTTP local temporário apenas na rede local para partilhar ficheiro/pasta via QR."""

    def __init__(self):
        self._httpd: Optional[socketserver.TCPServer] = None
        self._thread: Optional[threading.Thread] = None
        self.url: Optional[str] = None

    def start_for_path(self, target_path: str) -> str:
        self.stop()
        abs_target = os.path.abspath(target_path)
        is_dir = os.path.isdir(abs_target)
        serve_dir = abs_target if is_dir else os.path.dirname(abs_target)
        file_name = urllib.parse.quote(os.path.basename(abs_target))

        class Handler(http.server.SimpleHTTPRequestHandler):
            def __init__(self, *args, **kwargs):
                super().__init__(*args, directory=serve_dir, **kwargs)

            def log_message(self, format, *args):
                pass

        httpd = socketserver.TCPServer(("0.0.0.0", 0), Handler)
        port = httpd.server_address[1]
        ip = get_local_lan_ip()
        self._httpd = httpd
        self._thread = threading.Thread(target=httpd.serve_forever, daemon=True)
        self._thread.start()
        self.url = f"http://{ip}:{port}/" if is_dir else f"http://{ip}:{port}/{file_name}"
        return self.url

    def stop(self):
        if self._httpd:
            try:
                self._httpd.shutdown()
                self._httpd.server_close()
            except Exception:
                pass
            self._httpd = None
        self.url = None


class StreamDeckWidget(QWidget):
    """Boxel Stream Deck: ações rápidas como desligar/alternar microfone e controlos."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.mic_muted = False
        layout = QVBoxLayout(self)
        layout.setContentsMargins(6, 6, 6, 6)

        self.status_lbl = QLabel("MIC: ATIVO")
        self.status_lbl.setStyleSheet("color: #34d399; font-weight: bold; font-size: 11px;")
        layout.addWidget(self.status_lbl)

        grid_top = QHBoxLayout()
        btn_mic = QPushButton("🎤 Mic Mute")
        btn_mic.clicked.connect(self.toggle_microphone)
        btn_lock = QPushButton("🔒 Bloquear")
        btn_lock.clicked.connect(self.lock_screen)
        grid_top.addWidget(btn_mic)
        grid_top.addWidget(btn_lock)
        layout.addLayout(grid_top)

        grid_bot = QHBoxLayout()
        btn_vol_mute = QPushButton("🔇 Som Mute")
        btn_vol_mute.clicked.connect(self.toggle_system_mute)
        btn_snip = QPushButton("✂️ Recorte")
        btn_snip.clicked.connect(self.open_snip_tool)
        grid_bot.addWidget(btn_vol_mute)
        grid_bot.addWidget(btn_snip)
        layout.addLayout(grid_bot)

    def toggle_microphone(self):
        self.mic_muted = not self.mic_muted
        if sys.platform == "win32":
            # Alterna estado via PowerShell / CoreAudio ou atalho de sistema quando disponível
            try:
                ps = (
                    "$w = New-Object -ComObject WScript.Shell; "
                    "$w.SendKeys([char]0xAD)"
                )
                subprocess.run(
                    ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps],
                    check=False,
                    creationflags=subprocess.CREATE_NO_WINDOW,
                )
            except Exception:
                pass
        elif sys.platform.startswith("linux"):
            for cmd in (
                ["pactl", "set-source-mute", "@DEFAULT_SOURCE@", "toggle"],
                ["amixer", "set", "Capture", "toggle"],
            ):
                try:
                    subprocess.run(cmd, check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    break
                except Exception:
                    continue

        self.status_lbl.setText("MIC: MUTADO" if self.mic_muted else "MIC: ATIVO")
        self.status_lbl.setStyleSheet(
            "color: #f87171; font-weight: bold; font-size: 11px;"
            if self.mic_muted
            else "color: #34d399; font-weight: bold; font-size: 11px;"
        )

    def toggle_system_mute(self):
        if sys.platform == "win32":
            try:
                ps = "$w = New-Object -ComObject WScript.Shell; $w.SendKeys([char]0xAD)"
                subprocess.run(
                    ["powershell", "-NoProfile", "-WindowStyle", "Hidden", "-Command", ps],
                    check=False,
                    creationflags=subprocess.CREATE_NO_WINDOW,
                )
            except Exception:
                pass
        elif sys.platform.startswith("linux"):
            for cmd in (
                ["pactl", "set-sink-mute", "@DEFAULT_SINK@", "toggle"],
                ["amixer", "set", "Master", "toggle"],
            ):
                try:
                    subprocess.run(cmd, check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                    break
                except Exception:
                    continue

    def lock_screen(self):
        if sys.platform == "win32":
            try:
                import ctypes
                ctypes.windll.user32.LockWorkStation()
            except Exception:
                pass
        elif sys.platform.startswith("linux"):
            for cmd in (["loginctl", "lock-session"], ["xdg-screensaver", "lock"]):
                try:
                    subprocess.run(cmd, check=False)
                    break
                except Exception:
                    continue

    def open_snip_tool(self):
        if sys.platform == "win32":
            try:
                os.startfile("ms-screenclip:")
            except Exception:
                pass
        elif sys.platform.startswith("linux"):
            for cmd in (["gnome-screenshot", "-a"], ["flameshot", "gui"]):
                try:
                    subprocess.Popen(cmd)
                    break
                except Exception:
                    continue


class DripMiniPlayerWidget(QWidget):
    """Mini-Player compacto com estética 'drip' e controlos multimédia."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.playing = False
        self._phase = 0.0

        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 6, 8, 6)
        layout.setSpacing(5)

        self.track_lbl = QLabel("♪ DRIP PLAYER — READY")
        self.track_lbl.setStyleSheet("color: #f472b6; font-weight: 700; font-size: 11px; letter-spacing: 1px;")
        layout.addWidget(self.track_lbl)

        self.wave_lbl = QLabel("▁▂▃▅▇▅▃▂▁▂▃▅▇")
        self.wave_lbl.setStyleSheet("color: #38bdf8; font-size: 12px;")
        layout.addWidget(self.wave_lbl)

        controls = QHBoxLayout()
        btn_prev = QPushButton("⏮")
        self.btn_play = QPushButton("▶")
        btn_next = QPushButton("⏭")
        for b in (btn_prev, self.btn_play, btn_next):
            b.setFixedHeight(26)
            b.setStyleSheet(
                "QPushButton { background: rgba(255,255,255,22); color: white; border-radius: 6px; padding: 2px 8px; }"
                "QPushButton:hover { background: #ec4899; }"
            )
        btn_prev.clicked.connect(functools.partial(self._media_key, 0xB1))
        self.btn_play.clicked.connect(self.toggle_play)
        btn_next.clicked.connect(functools.partial(self._media_key, 0xB0))

        controls.addWidget(btn_prev)
        controls.addWidget(self.btn_play)
        controls.addWidget(btn_next)
        layout.addLayout(controls)

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._tick_wave)
        self._timer.start(140)

    def _media_key(self, vk_code: int):
        if sys.platform == "win32":
            try:
                import ctypes
                ctypes.windll.user32.keybd_event(vk_code, 0, 0, 0)
                ctypes.windll.user32.keybd_event(vk_code, 0, 2, 0)
            except Exception:
                pass
        elif sys.platform.startswith("linux"):
            action = "PlayPause" if vk_code == 0xB3 else ("Next" if vk_code == 0xB0 else "Previous")
            try:
                subprocess.run(["playerctl", action], check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            except Exception:
                pass

    def toggle_play(self):
        self.playing = not self.playing
        self.btn_play.setText("⏸" if self.playing else "▶")
        self.track_lbl.setText("♪ DRIP PLAYER — PLAYING" if self.playing else "♪ DRIP PLAYER — PAUSED")
        self._media_key(0xB3)

    def _tick_wave(self):
        if not self.playing:
            return
        bars = "▁▂▃▄▅▆▇"
        self._phase += 0.45
        txt = "".join(bars[int((math.sin(self._phase + i * 0.6) + 1) * 0.5 * (len(bars) - 1))] for i in range(14))
        self.wave_lbl.setText(txt)


class MiniNotesFocusDialog(QDialog):
    """Modo foco / sem distrações para editar notas."""

    def __init__(self, text: str, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Notas — Modo Foco")
        self.resize(620, 420)
        self.setStyleSheet("QDialog { background: #12141c; color: #f8fafc; }")
        lay = QVBoxLayout(self)
        self.editor = QPlainTextEdit(text)
        self.editor.setStyleSheet(
            "background: #1a1e2b; color: #f8fafc; border: 1px solid #334155; border-radius: 8px; padding: 10px; font-size: 13px;"
        )
        lay.addWidget(self.editor)
        btn_close = QPushButton("Guardar e Sair (Esc)")
        btn_close.clicked.connect(self.accept)
        lay.addWidget(btn_close)
        QShortcut(QKeySequence("Esc"), self, activated=self.accept)


class MiniNotesWidget(QWidget):
    """Mini Notas com To-Do (checkboxes), modo foco e opção de fixar no topo."""

    def __init__(self, initial_text: str = "", parent=None):
        super().__init__(parent)
        self._pinned = False
        lay = QVBoxLayout(self)
        lay.setContentsMargins(6, 6, 6, 6)
        lay.setSpacing(4)

        top = QHBoxLayout()
        self.btn_pin = QPushButton("📌 Fixar")
        self.btn_focus = QPushButton("🎯 Foco")
        self.btn_add_todo = QPushButton("+ To-Do")
        for b in (self.btn_pin, self.btn_focus, self.btn_add_todo):
            b.setStyleSheet("QPushButton { background: rgba(255,255,255,18); color: white; border-radius: 5px; padding: 3px 7px; font-size: 11px; }")
        self.btn_pin.clicked.connect(self.toggle_pin)
        self.btn_focus.clicked.connect(self.open_focus_mode)
        self.btn_add_todo.clicked.connect(self.add_todo_item)
        top.addWidget(self.btn_pin)
        top.addWidget(self.btn_focus)
        top.addWidget(self.btn_add_todo)
        lay.addLayout(top)

        self.notes_edit = QPlainTextEdit(initial_text)
        self.notes_edit.setStyleSheet("background: rgba(0,0,0,40); color: white; border: none; border-radius: 6px; padding: 6px;")
        lay.addWidget(self.notes_edit)

        self.todo_list = QListWidget()
        self.todo_list.setMaximumHeight(95)
        self.todo_list.setStyleSheet("QListWidget { background: rgba(0,0,0,30); color: #e2e8f0; border: none; border-radius: 6px; font-size: 11px; }")
        lay.addWidget(self.todo_list)

    def toggle_pin(self):
        self._pinned = not self._pinned
        top_win = self.window()
        if top_win:
            top_win.setWindowFlag(Qt.WindowType.WindowStaysOnTopHint, self._pinned)
            top_win.show()
        self.btn_pin.setText("📌 Fixado" if self._pinned else "📌 Fixar")

    def open_focus_mode(self):
        dlg = MiniNotesFocusDialog(self.notes_edit.toPlainText(), self)
        if dlg.exec() == QDialog.DialogCode.Accepted:
            self.notes_edit.setPlainText(dlg.editor.toPlainText())

    def add_todo_item(self):
        from PyQt6.QtWidgets import QInputDialog
        item_txt, ok = QInputDialog.getText(self, "To-Do", "Nova tarefa:")
        if ok and item_txt.strip():
            it = QListWidgetItem(item_txt.strip())
            it.setFlags(it.flags() | Qt.ItemFlag.ItemIsUserCheckable)
            it.setCheckState(Qt.CheckState.Unchecked)
            self.todo_list.addItem(it)


class WeatherWidget(QWidget):
    """Boxel de Meteorologia minimalista."""

    def __init__(self, city: str = "Porto", parent=None):
        super().__init__(parent)
        self.city = city
        lay = QVBoxLayout(self)
        self.lbl = QLabel(f"⛅ {self.city}\n--°C")
        self.lbl.setStyleSheet("color: #f8fafc; font-size: 12px; font-weight: 600;")
        lay.addWidget(self.lbl)


class WindowDeckWidget(QWidget):
    """Deck de Janelas / Apps abertas (com suporte Linux via wmctrl/ps e Windows via enum)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        lay = QVBoxLayout(self)
        btn_refresh = QPushButton("↻ Atualizar Janelas")
        btn_refresh.clicked.connect(self.refresh_windows)
        self.win_list = QListWidget()
        lay.addWidget(btn_refresh)
        lay.addWidget(self.win_list)
        self.refresh_windows()

    def refresh_windows(self):
        self.win_list.clear()
        titles: List[str] = []
        if sys.platform == "win32":
            import ctypes
            user32 = ctypes.windll.user32
            buf = ctypes.create_unicode_buffer(256)

            def _enum_cb(hwnd, _):
                if user32.IsWindowVisible(hwnd):
                    user32.GetWindowTextW(hwnd, buf, 256)
                    if buf.value.strip():
                        titles.append(buf.value.strip())
                return True

            WNDENUMPROC = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
            user32.EnumWindows(WNDENUMPROC(_enum_cb), 0)
        elif sys.platform.startswith("linux"):
            try:
                out = subprocess.check_output(["wmctrl", "-l"], text=True, stderr=subprocess.DEVNULL)
                for line in out.splitlines():
                    parts = line.split(None, 3)
                    if len(parts) == 4 and parts[3].strip():
                        titles.append(parts[3].strip())
            except Exception:
                pass

        for t in titles[:25]:
            self.win_list.addItem(QListWidgetItem(t))


class DropZoneWidget(QWidget):
    """Drop Zone temporária para largar itens rapidamente."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setAcceptDrops(True)
        lay = QVBoxLayout(self)
        self.lbl = QLabel("📥 Drop Zone Temporária\n(Larga ficheiros/pastas aqui)")
        self.lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.list_w = QListWidget()
        lay.addWidget(self.lbl)
        lay.addWidget(self.list_w)

    def dragEnterEvent(self, event):
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event):
        for u in event.mimeData().urls():
            p = u.toLocalFile()
            if p:
                self.list_w.addItem(os.path.basename(p))
        event.acceptProposedAction()


class MobileQRWidget(QWidget):
    """QR Code instantâneo para texto, links, ficheiros, imagens e pastas (bloqueia apps do PC)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.ai = LocalSmartAI() if LocalSmartAI else None
        self.server = _LocalShareServer()
        lay = QVBoxLayout(self)
        lay.setSpacing(6)

        row = QHBoxLayout()
        self.input = QLineEdit()
        self.input.setPlaceholderText("Texto, link ou caminho de ficheiro/imagem/pasta...")
        btn_file = QPushButton("Ficheiro/Pasta")
        btn_file.clicked.connect(self._pick_target)
        btn_gen = QPushButton("Gerar QR")
        btn_gen.clicked.connect(self.generate_qr)
        row.addWidget(self.input, 1)
        row.addWidget(btn_file)
        row.addWidget(btn_gen)
        lay.addLayout(row)

        self.qr_lbl = QLabel("Sem QR gerado")
        self.qr_lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.qr_lbl.setStyleSheet("color: #cbd5e1; font-size: 11px;")
        lay.addWidget(self.qr_lbl)

    def _pick_target(self):
        p = QFileDialog.getExistingDirectory(self, "Escolher Pasta")
        if not p:
            p, _ = QFileDialog.getOpenFileName(self, "Escolher Ficheiro/Imagem")
        if p:
            self.input.setText(p)
            self.generate_qr()

    def generate_qr(self):
        raw = self.input.text().strip()
        if not raw:
            return
        if self.ai:
            allowed, kind = self.ai.is_mobile_shareable(raw)
            if not allowed:
                QMessageBox.warning(
                    self,
                    "Bloqueado para Telemóvel",
                    "Apps ou ficheiros exclusivos do PC não podem ser partilhados por QR para o telemóvel.",
                )
                return
            payload = self.server.start_for_path(raw) if kind in ("file", "folder") else raw
        else:
            payload = raw

        if qrcode is None:
            self.qr_lbl.setText(f"QR payload: {payload}\n(Instala 'qrcode[pil]' para imagem QR)")
            return

        qr = qrcode.QRCode(box_size=4, border=2)
        qr.add_data(payload)
        qr.make(fit=True)
        pil_img = qr.make_image(fill_color="white", back_color="#111827")
        buf = io.BytesIO()
        pil_img.save(buf, format="PNG")
        pm = QPixmap()
        pm.loadFromData(buf.getvalue(), "PNG")
        self.qr_lbl.setPixmap(pm.scaled(140, 140, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))

    def closeEvent(self, event):
        self.server.stop()
        super().closeEvent(event)


class QuickCalcConverterWidget(QWidget):
    """Calculadora / Conversor rápido (px <-> cm, km <-> mi, expressões matemáticas)."""

    def __init__(self, parent=None):
        super().__init__(parent)
        lay = QVBoxLayout(self)
        self.expr_edit = QLineEdit()
        self.expr_edit.setPlaceholderText("Ex.: 120*4  |  10 cm in px  |  5 km in mi")
        self.expr_edit.returnPressed.connect(self.calculate)
        self.res_lbl = QLabel("Resultado: —")
        lay.addWidget(self.expr_edit)
        lay.addWidget(self.res_lbl)

    def calculate(self):
        s = self.expr_edit.text().strip().lower()
        if not s:
            return
        try:
            if s.endswith("cm in px"):
                val = float(s.replace("cm in px", "").strip()) * 37.7952755906
                self.res_lbl.setText(f"Resultado: {round(val, 2)} px")
                return
            if s.endswith("km in mi"):
                val = float(s.replace("km in mi", "").strip()) * 0.621371
                self.res_lbl.setText(f"Resultado: {round(val, 2)} mi")
                return
            allowed_chars = set("0123456789+-*/().% ")
            if set(s) <= allowed_chars:
                val = eval(s, {"__builtins__": {}}, {})
                self.res_lbl.setText(f"Resultado: {val}")
        except Exception:
            self.res_lbl.setText("Resultado: expressão inválida")


class ColorPickerWidget(QWidget):
    """Paleta / Conta-Gotas rápido."""

    def __init__(self, parent=None):
        super().__init__(parent)
        lay = QVBoxLayout(self)
        btn = QPushButton("🎨 Capturar Cor do Rato")
        self.lbl = QLabel("HEX: — | RGB: —")
        btn.clicked.connect(self.sample_cursor)
        lay.addWidget(btn)
        lay.addWidget(self.lbl)

    def sample_cursor(self):
        from PyQt6.QtGui import QCursor
        screen = QApplication.primaryScreen()
        if not screen:
            return
        gp = QCursor.pos()
        # Qt6: QApplication.desktop() foi removido; usar grabWindow(0, ...) diretamente
        try:
            pm = screen.grabWindow(0, gp.x(), gp.y(), 1, 1)
        except Exception:
            pm = QPixmap()
        if not pm.isNull():
            c = QColor(pm.toImage().pixel(0, 0))
            hx = c.name().upper()
            self.lbl.setText(f"HEX: {hx} | RGB: {c.red()}, {c.green()}, {c.blue()}")
            QApplication.clipboard().setText(hx)


class QuickTimerWidget(QWidget):
    """Temporizador / Contagem regressiva rápida."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.remaining = 300
        lay = QVBoxLayout(self)

        top = QHBoxLayout()
        self.spin_min = QSpinBox()
        self.spin_min.setRange(1, 240)
        self.spin_min.setValue(5)
        btn_start = QPushButton("▶ Iniciar")
        btn_stop = QPushButton("⏹ Parar")
        btn_start.clicked.connect(self.start_timer)
        btn_stop.clicked.connect(self.stop_timer)
        top.addWidget(self.spin_min)
        top.addWidget(btn_start)
        top.addWidget(btn_stop)
        lay.addLayout(top)

        self.lbl = QLabel("05:00")
        self.lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.lbl.setStyleSheet("font-size: 18px; font-weight: bold; color: #38bdf8;")
        lay.addWidget(self.lbl)

        self._qtimer = QTimer(self)
        self._qtimer.timeout.connect(self._tick)

    def start_timer(self):
        self.remaining = int(self.spin_min.value()) * 60
        self._update_label()
        self._qtimer.start(1000)

    def stop_timer(self):
        self._qtimer.stop()

    def _tick(self):
        if self.remaining > 0:
            self.remaining -= 1
            self._update_label()
        else:
            self._qtimer.stop()
            QMessageBox.information(self, "Temporizador", "Tempo terminado!")

    def _update_label(self):
        m, s = divmod(max(0, self.remaining), 60)
        self.lbl.setText(f"{m:02d}:{s:02d}")
