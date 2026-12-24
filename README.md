<div align="center">

<img src="assets/icon.png" alt="DeskBoxels Logo" width="120" />

# DeskBoxels

**A free, lightweight, customizable desktop organizer for Windows.**  
*Organize your files, folders, shortcuts, and quick notes into sleek floating boxes — with a single installer that handles both setup and seamless updates.*

[![Platform](https://img.shields.io/badge/Platform-Windows%2010%20%7C%2011-0078D6?style=for-the-badge&logo=windows&logoColor=white)](https://github.com/Kevinzin-tuga/DeskBoxels/releases)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![UI Framework](https://img.shields.io/badge/UI-PyQt6-41CD52?style=for-the-badge&logo=qt&logoColor=white)](https://www.riverbankcomputing.com/software/pyqt/)
[![Installer](https://img.shields.io/badge/Installer-Inno%20Setup%206-2F4F4F?style=for-the-badge&logo=windows-terminal&logoColor=white)](https://jrsoftware.org/isinfo.php)
[![CI/CD](https://img.shields.io/badge/CI%2FCD-GitHub%20Actions-2088FF?style=for-the-badge&logo=github-actions&logoColor=white)](https://github.com/Kevinzin-tuga/DeskBoxels/actions)
[![License](https://img.shields.io/badge/License-MIT-yellow?style=for-the-badge)](LICENSE)

[![GitHub Release](https://img.shields.io/github/v/release/Kevinzin-tuga/DeskBoxels?style=flat-square&color=blue&label=Latest%20Release)](https://github.com/Kevinzin-tuga/DeskBoxels/releases)
[![GitHub Downloads](https://img.shields.io/github/downloads/Kevinzin-tuga/DeskBoxels/total?style=flat-square&color=success&label=Downloads)](https://github.com/Kevinzin-tuga/DeskBoxels/releases)
[![Build Status](https://img.shields.io/github/actions/workflow/status/Kevinzin-tuga/DeskBoxels/build.yml?style=flat-square&label=Build)](https://github.com/Kevinzin-tuga/DeskBoxels/actions)
[![Languages](https://img.shields.io/badge/Languages-6%20Supported-purple?style=flat-square)](#multilingual-support)
[![Auto-Start](https://img.shields.io/badge/Windows%20Auto--Start-Supported-00A4EF?style=flat-square)](#key-features)

</div>

---

## Key Features

- **3 Specialized Box Types:**
  - **Normal Box:** Drag and drop files, folders, or shortcuts directly inside. Supports *internal search*, *sorting* (by name/type), and **favorite stars (`★`)**.
  - **Notes Box:** Clean floating notepad for quick thoughts, to-do lists, and snippets — *auto-saved in real time*.
  - **Recycle Box:** Drop any file or folder to send it directly to the **Windows Recycle Bin**. Double-click to open the Recycle Bin folder.
- **Deep Visual Customization:**
  - Choose between **Solid Color**, **Gradient**, **Rainbow**, or custom **Background Image**.
  - Adjust **Opacity / Transparency** and pick colors with a full **HEX / RGB / CMYK / HSV / HSL Color Picker**.
  - Customize **Border Styles**: *Solid*, *Rainbow*, or animated *Rotating Rainbow*.
- **Smart Desktop Behavior:**
  - **Auto-Hide (Roll-up):** Automatically collapses the box into a slim header bar when your mouse moves away.
  - **Double-Click Collapse:** Quickly fold or expand any box.
  - **Snap to Grid & Theme-Aware Position Lock:** Keep your layout perfectly aligned and prevent accidental dragging, with **custom lock icons that automatically adapt to the Windows Light/Dark theme** (`AppsUseLightTheme`).
  - **Eco Mode:** Disables border animations to minimize CPU/RAM and battery usage.
- **Full Box & Item Management:** Create, customize, and **delete any box** via the `⋯` menu or right-click. When removing an item from a Normal Box, choose whether to **move it back to the Desktop** or **remove it from the box list only** (with an optional *"Accept always"* setting).
- **Multilingual Support:** Includes **6 languages** via `languages_data.py` with a fast, *searchable language picker*.
- **Persistent Storage & Auto-Start:** All boxes, notes, positions, and styles are saved to `Documents/DeskBoxels_Config.json`. Automatically registers in Windows startup (`HKCU\Software\Microsoft\Windows\CurrentVersion\Run`).

---

## Quick Tutorial: How to Use DeskBoxels

### 1. Installation & Seamless Updates
1. Open the [**Releases**](https://github.com/Kevinzin-tuga/DeskBoxels/releases) page and download **`DeskBoxels-Setup.exe`**.
2. Run **`DeskBoxels-Setup.exe`** and follow the wizard.
   - *Optional:* Check **Create a desktop icon** and keep **Start DeskBoxels automatically when signing in to Windows** enabled.
3. **How to Update:** Whenever a new version is published, simply download and run the newest **`DeskBoxels-Setup.exe`**. It automatically closes the running app, updates the binary, restarts **DeskBoxels**, and **preserves all your boxes, notes, and settings** in `Documents/DeskBoxels_Config.json`.

### 2. Managing Boxes & Items
| Action | How to Do It |
| :--- | :--- |
| **Create a new Box** | Click the `⋯` button (or **Right-Click** any box / system tray icon) → *New Box*, *New Notes Box*, or *New Recycle Box* |
| **Delete a Box** | Click `⋯` (or **Right-Click** the box) → **Delete Box** → Confirm |
| **Add Files / Folders** | **Drag & Drop** any file, folder, or shortcut into a Normal Box |
| **Send to Recycle Bin** | **Drag & Drop** into a Recycle Box, or **Right-Click** an item → *Send to Recycle Bin* |
| **Collapse / Expand** | **Double-Click** the box title bar |
| **Lock / Unlock Position** | Click the **Lock icon** on the box header (adapts automatically to Windows Light/Dark theme) |
| **Favorite an Item (`★`)** | **Right-Click** an item → *Toggle Star (Favorite)* |
| **Create Inside a Box** | Click `⋯` → *New Folder* or *New Text File* |

### 3. Customizing Appearance & Language
1. Open any box menu (`⋯`) and click **Settings...**.
2. **Appearance Tab:** Change the box title, alignment, background style (*solid/gradient/rainbow/image*), opacity slider, and border animation.
3. **Behavior Tab:** Toggle *Item Counter*, *Search Bar*, *Position Lock*, *Auto-Hide (Roll-up)*, *Snap to Grid*, and *Eco Mode*.
4. **General Tab:** Search and switch between **6 languages**, reset the *"Accept always"* removal dialog, or **Export / Import** your `.json` backup configuration.

---

## Project Structure

```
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
├── languages_data.py                  # Translations catalog for 6 languages
├── installer.iss                      # Inno Setup script (install & update without wiping user config)
├── LICENSE                            # MIT License
└── README.md
```
## Run & Build from Source

If you want to modify or compile **DeskBoxels** yourself:

1. Clone the repository:
   git clone https://github.com/Kevinzin-tuga/DeskBoxels.git
   cd DeskBoxels

2. Install Python dependencies:
   pip install PyQt6 pyinstaller pillow

3. Run in development mode:
   python main.py

To build the standalone .exe locally:
pyinstaller --noconsole --onefile --clean --icon "assets/icon.ico" --add-data "languages_data.py;." --add-data "assets;assets" --name "DeskBoxels" main.py

If you also have Inno Setup 6 installed locally, you can build DeskBoxels-Setup.exe right after compiling DeskBoxels.exe:
New-Item -ItemType Directory -Force -Path installer_out | Out-Null
& "C:\Program Files (x86)\Inno Setup 6\ISCC.exe" "installer.iss"

(Note: Pushing a v* tag to GitHub automatically triggers GitHub Actions to compile DeskBoxels.exe, package DeskBoxels-Setup.exe, and attach it to a new Release.)

---

## First Release (v1.0.0)

1. Commit main.py, languages_data.py, .github/workflows/build.yml, README.md, and the icons/lock assets inside assets/ to the main branch.
2. On GitHub, go to Releases -> Draft a new release -> Choose a tag -> create tag v1.0.0 from main.
3. Set the release title (e.g. DeskBoxels v1.0.0), click Publish release, and wait for the Build DeskBoxels Installer Release workflow in Actions to finish and attach DeskBoxels-Setup.exe.

---

## License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.
