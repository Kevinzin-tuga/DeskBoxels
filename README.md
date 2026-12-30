<div align="center">

<img src="assets/icon.png" alt="DeskBoxels Logo" width="120" />

# DeskBoxels

**A free, lightweight, customizable desktop organizer for Windows.**  
*Organize your files, folders, shortcuts, quick notes, and smart widgets into sleek floating boxes — with a single installer that handles both setup and seamless updates.*

[![Platform](https://img.shields.io/badge/Platform-Windows%2010%20%7C%2011-0078D6?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/Kevinzin-tuga/DeskBoxels/releases)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![UI Framework](https://img.shields.io/badge/UI-PyQt6-41CD52?style=for-the-badge&logo=qt&logoColor=white)](https://www.riverbankcomputing.com/software/pyqt/)
[![Installer](https://img.shields.io/badge/Installer-Inno%20Setup%206-2F4F4F?style=for-the-badge&logo=windows-terminal&logoColor=white)](https://jrsoftware.org/isinfo.php)
[![CI/CD](https://img.shields.io/badge/CI%2FCD-GitHub%20Actions-2088FF?style=for-the-badge&logo=github-actions&logoColor=white)](https://github.com/Kevinzin-tuga/DeskBoxels/actions)
[![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](LICENSE)

[![GitHub Release](https://img.shields.io/github/v/release/Kevinzin-tuga/DeskBoxels?style=flat-square&color=blue&label=Latest%20Release)](https://github.com/Kevinzin-tuga/DeskBoxels/releases)
[![GitHub Downloads](https://img.shields.io/github/downloads/Kevinzin-tuga/DeskBoxels/total?style=flat-square&color=success&label=Downloads)](https://github.com/Kevinzin-tuga/DeskBoxels/releases)
[![Build Status](https://img.shields.io/github/actions/workflow/status/Kevinzin-tuga/DeskBoxels/build.yml?style=flat-square&label=Build)](https://github.com/Kevinzin-tuga/DeskBoxels/actions)
[![Languages](https://img.shields.io/badge/Languages-6%20Supported-purple?style=flat-square)](#key-features)
[![Auto-Start](https://img.shields.io/badge/Windows%20Auto--Start-Supported-00A4EF?style=flat-square)](#key-features)

</div>

---

## Key Features

- **Core Box Types:**
  - **Normal Box:** Drag and drop files, folders, or shortcuts directly inside. Supports *internal search*, *sorting* (by name/type), and **favorite stars (`★`)**.
  - **Notes Box:** Clean floating notepad for quick thoughts, *To-Do* checklists, *Focus Mode*, *Pin on top*, and snippets — *auto-saved in real time*.
  - **Recycle Box:** Drop any file or folder to send it directly to the **Windows Recycle Bin**. Double-click to open the Recycle Bin folder.
  - **System Boxel (`hardware_monitor.py`):** Real-time monitoring for **CPU**, **RAM**, and **Network** usage, plus low disk space alerts.
- **v2.0 Widget Suite (`widgets_suite.py`):**
  - **Stream Deck:** Quick actions such as muting/toggling the microphone and fast system controls.
  - **Drip Mini-Player:** Media playback controls with an animated visualizer.
  - **QR Code (Mobile):** Share text, links, compatible files, images, and folders over the local network (automatically blocking PC-exclusive apps).
  - **Quick Calc / Converter:** Built-in calculator and unit converter.
  - **Color Picker:** Instant screen eyedropper.
  - **Quick Timer:** Lightweight countdown timer.
  - **Window Deck:** Quick window management and switching.
  - **Drop Zone:** Fast drag-and-drop staging area.
- **Lightweight Local AI (`smart_ai.py`):** Local organization and tag/color suggestions without requiring external API tokens.
- **Deep Visual Customization:**
  - Choose between **Solid Color**, **Gradient**, **Rainbow**, or custom **Background Image**.
  - Ready-made themes: **Cyberpunk Neon**, **Glass Minimal**, **Nord Dark**, and **Emerald Drip**.
  - Adjust **Opacity / Transparency** and pick colors with a full **HEX / RGB / CMYK / HSV / HSL Color Picker**.
  - Customize **Border Styles**: *Solid*, *Rainbow*, or animated *Rotating Rainbow*, plus *Small Caps* and *Spotlight*.
- **Smart Desktop Behavior:**
  - **Auto-Hide (Roll-up):** Automatically collapses the box into a slim header bar when your mouse moves away.
  - **Double-Click Collapse:** Quickly fold or expand any box.
  - **Snap to Grid / Magnetic Snap & Theme-Aware Position Lock:** Keep your layout perfectly aligned and prevent accidental dragging, with **custom lock icons that automatically adapt to the Windows Light/Dark theme** (`AppsUseLightTheme`).
  - **Eco Mode & Panic Button:** Disables border animations to minimize CPU/RAM and battery usage, and lets you quickly hide/show boxes.
- **Full Box & Item Management:** Create, customize, and **delete any box** via the `⋯` menu or right-click. When removing an item from a Normal Box, choose whether to **move it back to the Desktop** or **remove it from the box list only** (with an optional *"Accept always"* setting).
- **Multilingual Support:** Includes **6 languages** via `languages_data.py` (English, Portuguese, Spanish, French, German, Italian) with a fast, *searchable language picker*.
- **Persistent Storage & Auto-Start:** All boxes, notes, positions, and styles are saved to `Documents/DeskBoxels_Config.json`. Automatically registers in Windows startup (`HKCU\Software\Microsoft\Windows\CurrentVersion\Run`).

---

## Quick Tutorial: How to Use DeskBoxels

### 1. Installation & Seamless Updates
1. Open the [**Releases**](https://github.com/Kevinzin-tuga/DeskBoxels/releases) page and download **`DeskBoxels-Setup-v2.0.exe`**.
2. Run **`DeskBoxels-Setup-v2.0.exe`** and follow the wizard.
   - *Optional:* Check **Create a desktop icon** and keep **Start DeskBoxels automatically when signing in to Windows** enabled.
3. **How to Update:** Whenever a new version is published, simply download and run the newest **`DeskBoxels-Setup-*.exe`**. It automatically closes the running app, updates the binary, restarts **DeskBoxels**, and **preserves all your boxes, notes, and settings** in `Documents/DeskBoxels_Config.json`.

### 2. Managing Boxes, Widgets & Shortcuts
| Action | How to Do It |
| :--- | :--- |
| **Create a new Box / Widget** | Click the `⋯` button (or **Right-Click** any box / system tray icon) → *New Box*, *New Notes Box*, *New Recycle Box*, or any **v2.0 Widget** |
| **Command Palette** | Press **`Ctrl + K`** |
| **Undo Last Action** | Press **`Ctrl + Z`** |
| **New Boxel (Quick Shortcut)** | Press **`Ctrl + Alt + B`** |
| **Delete a Box** | Click `⋯` (or **Right-Click** the box) → **Delete Box** → Confirm |
| **Add Files / Folders** | **Drag & Drop** any file, folder, or shortcut into a Normal Box |
| **Send to Recycle Bin** | **Drag & Drop** into a Recycle Box, or **Right-Click** an item → *Send to Recycle Bin* |
| **Collapse / Expand** | **Double-Click** the box title bar |
| **Lock / Unlock Position** | Click the **Lock icon** on the box header (adapts automatically to Windows Light/Dark theme) |
| **Favorite an Item (`★`)** | **Right-Click** an item → *Toggle Star (Favorite)* |
| **Create Inside a Box** | Click `⋯` → *New Folder* or *New Text File* |

### 3. Customizing Appearance & Language
1. Open any box menu (`⋯`) and click **Settings...**.
2. **Appearance Tab:** Change the box title, alignment, ready-made themes, background style (*solid/gradient/rainbow/image*), opacity slider, and border animation.
3. **Behavior Tab:** Toggle *Item Counter*, *Search Bar*, *Position Lock*, *Auto-Hide (Roll-up)*, *Snap to Grid / Magnetic Snap*, and *Eco Mode*.
4. **General Tab:** Search and switch between **6 languages**, reset the *"Accept always"* removal dialog, or **Export / Import** your `.json` backup configuration.

---

## Project Structure

```text
DeskBoxels/
├── .github/workflows/
│   └── build.yml                      # Automated Windows CI/CD (PyInstaller + Inno Setup + Release)
├── assets/
│   ├── cadeado_branco_aberto (1).png  # Lock icon (Dark theme - unlocked)
│   ├── cadeado_branco_fechado (1).png # Lock icon (Dark theme - locked)
│   ├── cadeado_preto_aberto (1).png   # Lock icon (Light theme - unlocked)
│   ├── cadeado_preto_fechado (1).png  # Lock icon (Light theme - locked)
│   └── icon.png                       # Source app icon (converted to icon.ico during build)
├── main.py                            # Core PyQt6 app, boxes, dialogs, winreg auto-start & JSON config
├── widgets_suite.py                   # v2.0 widget suite (Stream Deck, Mini-Player, QR Code, etc.)
├── hardware_monitor.py                # Real-time CPU, RAM, network & disk monitor
├── smart_ai.py                        # Lightweight local AI organization & suggestions
├── languages_data.py                  # Translations catalog for 6 languages
├── installer.iss                      # Inno Setup script (install & update without wiping user config)
├── LICENSE                            # MIT License
└── README.md
```

---

## Run & Build from Source

If you want to modify or compile **DeskBoxels** yourself:

1. Clone the repository:
   ```bash
   git clone https://github.com/Kevinzin-tuga/DeskBoxels.git
   cd DeskBoxels
   ```

2. Install Python dependencies:
   ```bash
   pip install PyQt6 psutil qrcode pillow pyinstaller
   ```

3. Run in development mode:
   ```bash
   python main.py
   ```

To build the standalone `.exe` locally:
```bash
pyinstaller --noconsole --onefile --clean --icon "assets/icon.ico" --add-data "languages_data.py;." --add-data "assets;assets" --name "DeskBoxels" main.py
```

If you also have Inno Setup 6 installed locally, you can build `DeskBoxels-Setup-v2.0.exe` right after compiling `DeskBoxels.exe`:
```powershell
New-Item -ItemType Directory -Force -Path installer_out | Out-Null
& "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" "installer.iss"
```

*(Note: Pushing a `v*` tag to GitHub automatically triggers GitHub Actions to compile `DeskBoxels.exe`, package `DeskBoxels-Setup-v2.0.exe`, and attach it to a new Release.)*

---

## Releases (v2.0.0)

1. Commit `main.py`, `widgets_suite.py`, `hardware_monitor.py`, `smart_ai.py`, `languages_data.py`, `installer.iss`, `.github/workflows/build.yml`, `README.md`, and the icons/lock assets inside `assets/` to the `main` branch.
2. On GitHub, go to **Releases** → **Draft a new release** → **Choose a tag** → create tag `v2.0.0` from `main`.
3. Set the release title (e.g. `DeskBoxels v2.0`), click **Publish release**, and wait for the **Build DeskBoxels Installer Release** workflow in **Actions** to finish and attach `DeskBoxels-Setup-v2.0.exe`.

---

---

## Guia Rápido (Português)

### 1. Instalação e Atualizações
1. Abra a página [**Releases**](https://github.com/Kevinzin-tuga/DeskBoxels/releases) e transfira **`DeskBoxels-Setup-v2.0.exe`**.
2. Execute **`DeskBoxels-Setup-v2.0.exe`** e siga o assistente.
   - Opcional: marque **Criar ícone no ambiente de trabalho** e mantenha **Iniciar o DeskBoxels automaticamente ao iniciar sessão no Windows**.
3. **Como atualizar:** sempre que sair uma nova versão, transfira e execute o novo **`DeskBoxels-Setup-*.exe`**. Ele fecha a aplicação em execução, atualiza o binário, reinicia o **DeskBoxels** e **preserva todas as tuas caixas, notas e definições** em `Documents/DeskBoxels_Config.json`.

### 2. Acessos Rápidos de Teclado
| Ação | Teclas |
| :--- | :--- |
| **Abrir Paleta de Comandos** | `Ctrl + K` |
| **Desfazer última ação** | `Ctrl + Z` |
| **Criar nova Boxel** | `Ctrl + Alt + B` |

### 3. O que são as Boxels?
- **Caixa Normal:** arrasta ficheiros, pastas ou atalhos para dentro. Tem pesquisa, ordenação e estrelas de favorito (`★`).
- **Caixa de Notas:** bloco de notas flutuante com To-Do, Modo Foco e fixar no topo.
- **Caixa de Reciclagem:** solta ficheiros para enviar diretamente para a Reciclagem do Windows.
- **Boxel do Sistema:** monitoriza CPU, RAM e rede em tempo real.

### 4. Estrutura de Ficheiros
Todos os dados (caixas, notas, posições, estilos e idioma) ficam guardados em `Documents/DeskBoxels_Config.json` e no sistema de perfis em `Documents/DeskBoxels/profiles/`.

---

## License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.
