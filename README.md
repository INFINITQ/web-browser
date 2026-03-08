# PyQt5 Web Browser

A lightweight, modular, and extensible web browser built with **PyQt5** and **QtWebEngine**, powerful enough for advanced customization. This codebase features tabbed browsing, bookmarks, history management, downloads, ad‑blocking, PDF export, and theming—all organized in a clean, maintainable structure.

---

##  Features

- **Tabbed Browsing** with drag‑and‑drop, session restore, and per‑tab audio muting
- **Bookmarks**: Folder organization, add/view/remove, import/export-ready JSON
- **History**: Visit & search history, clear or selective deletion
- **Downloads**: Categorized by file type, progress UI, cancel & resume support, download list
- **Ad‑Blocker**: Substring-based blocklist, enable/disable toggle, manage patterns via UI
- **PDF Export**: Save any page to PDF with built‑in printing dialog and user notification
- **Theming & Settings**: Light/dark/custom QSS themes, font-size control, UI zoom factor

---

##  Project Structure

```
web_browser/
├── browser.py              # Application entry point & UI orchestration
├── tab_manager.py          # Tab widget, session restore, context menus
├── bookmark_manager.py     # Bookmark CRUD and JSON persistence
├── history_manager.py      # History tracking, classification, private mode
├── download_manager.py     # Download handling, UI, categorization
├── adblocker.py            # Request interceptor & blocklist management
├── pdf_handler.py          # PDF export via QtWebEngine printToPdf
├── settings_manager.py     # Theme, font, and zoom settings
│
├── styles/                 # QSS theme files (light_mode.qss, dark_mode.qss, custom_mode.qss)
├── data/                   # Persistent JSON data (history.json, bookmarks.json, etc.)
├── downloads/              # Default download output folder
├── requirements.txt        # Python dependencies
└── README.md               # Project overview & instructions
```

---

##  Prerequisites

- **OS**: Windows 10/11
- **Python**: 3.8+
- **PIP**: Latest

---

##  Installation

1. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

---

##  Usage

Run the browser:
```bash
python browser.py
```

**Keyboard Shortcuts**

| Action             | Shortcut            |
|--------------------|---------------------|
| New Tab            | Ctrl + T            |
| Close Tab          | Ctrl + W            |
| Exit               | Ctrl + Q            |

---

##  Configuration & Data

- **Data folder** (`/data`): JSON files for history, bookmarks, sessions, ad‑block list, settings. Initialize with empty arrays/objects if missing.
- **Styles** (`/styles`): QSS files loaded at runtime. Add custom themes as needed.
- **Downloads** (`/downloads`): Files saved automatically by category.

---

## Architecture Overview

Each component follows the **Single Responsibility Principle**:

| Module               | Responsibility                                 |
|----------------------|------------------------------------------------|
| `browser.py`         | Main window, menus, toolbar, signal wiring     |
| `tab_manager.py`     | Tab lifecycle, session persistence, context UI |
| `bookmark_manager.py`| Bookmark CRUD dialogs & JSON storage           |
| `history_manager.py` | Visit logging, classification, private mode    |
| `download_manager.py`| Download orchestration & UI dialogs            |
| `adblocker.py`       | HTTP request interception & pattern management |
| `pdf_handler.py`     | PDF print orchestration                        |
| `settings_manager.py`| Theme/font/zoom settings dialog & application  |

