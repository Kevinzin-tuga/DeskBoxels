import os
from typing import Dict, List, Optional, Tuple

BLOCKED_MOBILE_EXTENSIONS = {
    ".exe", ".msi", ".bat", ".cmd", ".ps1", ".vbs", ".scr", ".com", ".lnk",
    ".appimage", ".deb", ".rpm", ".sh", ".reg", ".inf", ".cpl", ".msc",
}

CATEGORY_RULES: Dict[str, List[str]] = {
    "images": [".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp", ".svg", ".ico", ".heic", ".raw", ".tiff"],
    "docs": [".pdf", ".doc", ".docx", ".txt", ".md", ".rtf", ".odt", ".xls", ".xlsx", ".csv", ".ppt", ".pptx", ".epub"],
    "archives": [".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz", ".iso", ".dmg"],
    "media": [".mp3", ".wav", ".flac", ".ogg", ".aac", ".mp4", ".mkv", ".avi", ".mov", ".webm", ".wmv", ".flv"],
    "code": [".py", ".js", ".ts", ".html", ".css", ".json", ".xml", ".c", ".cpp", ".cs", ".java", ".go", ".rs", ".rb", ".php", ".swift", ".kt"],
    "installers": [".exe", ".msi", ".dmg", ".pkg", ".deb", ".rpm"],
    "fonts": [".ttf", ".otf", ".woff", ".woff2", ".eot"],
    "cad": [".dwg", ".dxf", ".step", ".stl", ".obj", ".blend"],
}

CATEGORY_COLORS: Dict[str, str] = {
    "images": "#ff6b8b",
    "docs": "#4ea8de",
    "archives": "#f59e0b",
    "media": "#a855f7",
    "code": "#22c55e",
    "folders": "#38bdf8",
    "installers": "#ef4444",
    "fonts": "#8b5cf6",
    "cad": "#ec4899",
    "other": "#94a3b8",
}

COMMAND_KEYWORDS: Dict[str, Dict[str, List[str]]] = {
    "create_box": {
        "pt": ["nova caixa", "criar boxel", "nova boxel", "adicionar caixa"],
        "en": ["new box", "create box", "add boxel", "new boxel"],
        "es": ["nueva caja", "crear boxel", "nueva boxel"],
        "fr": ["nouvelle boite", "creer boxel", "nouveau boxel"],
        "de": ["neue box", "box erstellen", "boxel erstellen"],
        "it": ["nuova box", "crea boxel", "nuovo boxel"],
    },
    "undo": {
        "pt": ["desfazer", "voltar atras", "recuperar", "ctrl+z"],
        "en": ["undo", "revert", "restore"],
        "es": ["deshacer", "revertir", "recuperar"],
        "fr": ["annuler", "retablir", "restaurer"],
        "de": ["ruckgangig", "widerrufen"],
        "it": ["annulla", "ripristina"],
    },
    "panic": {
        "pt": ["panico", "esconder tudo", "limpar ecra", "ocultar tudo"],
        "en": ["panic", "hide all", "clear screen", "hide boxes"],
        "es": ["panico", "ocultar todo", "limpiar pantalla"],
        "fr": ["panique", "tout masquer", "cacher tout"],
        "de": ["panik", "alles ausblenden"],
        "it": ["panico", "nascondi tutto"],
    },
    "focus": {
        "pt": ["modo foco", "foco", "concentracao"],
        "en": ["focus mode", "focus"],
        "es": ["modo enfoque", "enfoque", "foco"],
        "fr": ["mode concentration", "concentration"],
        "de": ["fokusmodus", "fokus"],
        "it": ["modalita focus", "focus"],
    },
    "eco": {
        "pt": ["modo eco", "eco", "poupar energia"],
        "en": ["eco mode", "eco", "low power"],
        "es": ["modo eco", "eco"],
        "fr": ["mode eco", "eco"],
        "de": ["eco modus", "eco"],
        "it": ["modalita eco", "eco"],
    },
    "small_caps": {
        "pt": ["small caps", "versalete", "fonte small caps"],
        "en": ["small caps"],
        "es": ["versalitas", "small caps"],
        "fr": ["petites capitales", "small caps"],
        "de": ["kapitälchen", "small caps"],
        "it": ["maiuscoletto", "small caps"],
    },
}


class LocalSmartAI:
    """IA leve local sem tokens e sem modelos pesados."""

    def suggest_category(self, path: str) -> str:
        if os.path.isdir(path):
            return "folders"
        ext = os.path.splitext(path)[1].lower()
        for cat, exts in CATEGORY_RULES.items():
            if ext in exts:
                return cat
        return "other"

    def suggest_tag_color(self, path: str) -> str:
        cat = self.suggest_category(path)
        return CATEGORY_COLORS.get(cat, "#94a3b8")

    def suggest_box_title(self, path: str) -> str:
        """Sugere um título para uma caixa baseado no caminho."""
        if os.path.isdir(path):
            return os.path.basename(path) or "Folder"
        base = os.path.splitext(os.path.basename(path))[0]
        return base or "File"

    @staticmethod
    def is_mobile_shareable(target: str) -> Tuple[bool, str]:
        """Permite texto, links e ficheiros/pastas compatíveis; bloqueia apps/executáveis exclusivos do PC."""
        t = (target or "").strip()
        if not t:
            return False, "empty"
        low = t.lower()
        if low.startswith(("http://", "https://")):
            return True, "url"
        if os.path.exists(t):
            ext = os.path.splitext(t)[1].lower()
            if ext in BLOCKED_MOBILE_EXTENSIONS:
                return False, "pc_only_app"
            return True, "folder" if os.path.isdir(t) else "file"
        # Texto simples (não caminho de app)
        if not any(low.endswith(ext) for ext in BLOCKED_MOBILE_EXTENSIONS):
            return True, "text"
        return False, "pc_only_app"

    def match_command(self, query: str, lang: str = "pt") -> Optional[str]:
        q = (query or "").strip().lower()
        if not q:
            return None
        ordered_langs = [lang] + [l for l in COMMAND_KEYWORDS["create_box"].keys() if l != lang]
        for action_id, by_lang in COMMAND_KEYWORDS.items():
            for l in ordered_langs:
                for kw in by_lang.get(l, []):
                    if kw in q or q in kw:
                        return action_id
        return None

    def organize_suggestions(self, items: list[str]) -> Dict[str, List[str]]:
        """Agrupa itens por categoria sugerida."""
        grouped: Dict[str, List[str]] = {}
        for item in items:
            cat = self.suggest_category(item)
            grouped.setdefault(cat, []).append(item)
        return grouped