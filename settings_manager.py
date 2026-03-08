import os
import json
from PyQt5.QtWidgets import (
    QDialog, QVBoxLayout, QLabel, QComboBox,
    QSpinBox, QDoubleSpinBox, QDialogButtonBox, QApplication
)
from PyQt5.QtGui import QFont

SETTINGS_FILE = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'data', 'settings.json')
STYLES_DIR    = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'styles')

class SettingsManager:
    """
    Manage UI settings: theme (QSS), font size, UI scale (zoom factor).
    Persists in data/settings.json and applies immediately.
    """

    def __init__(self, parent):
        self.parent = parent
        # defaults
        self.settings = {
            "theme":     "light_mode.qss",
            "font_size": 12,
            "ui_scale":  1.0
        }
        self._load()
        self.apply_settings()

    def _load(self):
        """Load settings.json if present."""
        try:
            if os.path.exists(SETTINGS_FILE):
                with open(SETTINGS_FILE, 'r') as f:
                    data = json.load(f)
                    self.settings.update(data)
        except Exception:
            pass

    def _save(self):
        """Write settings.json."""
        try:
            os.makedirs(os.path.dirname(SETTINGS_FILE), exist_ok=True)
            with open(SETTINGS_FILE, 'w') as f:
                json.dump(self.settings, f, indent=2)
        except Exception:
            pass

    def show_settings(self):
        """
        Display a dialog allowing the user to pick:
         - Theme (from styles/*.qss)
         - Font size
         - UI scale (zoom factor)
        """
        dlg = QDialog(self.parent)
        dlg.setWindowTitle("Settings")
        layout = QVBoxLayout(dlg)

        # Theme chooser
        layout.addWidget(QLabel("Theme:"))
        theme_cb = QComboBox()
        themes = [f for f in os.listdir(STYLES_DIR) if f.endswith('.qss')]
        theme_cb.addItems(themes)
        current = self.settings.get("theme", themes[0])
        if current in themes:
            theme_cb.setCurrentText(current)
        layout.addWidget(theme_cb)

        # Font size
        layout.addWidget(QLabel("Base Font Size:"))
        font_sb = QSpinBox()
        font_sb.setRange(8, 32)
        font_sb.setValue(self.settings.get("font_size", 12))
        layout.addWidget(font_sb)

        # UI scale / zoom
        layout.addWidget(QLabel("UI Scale (zoom factor):"))
        scale_sb = QDoubleSpinBox()
        scale_sb.setRange(0.5, 3.0)
        scale_sb.setSingleStep(0.1)
        scale_sb.setValue(self.settings.get("ui_scale", 1.0))
        layout.addWidget(scale_sb)

        # OK / Cancel
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(dlg.accept)
        buttons.rejected.connect(dlg.reject)
        layout.addWidget(buttons)

        if dlg.exec_() == QDialog.Accepted:
            # store and apply
            self.settings["theme"]     = theme_cb.currentText()
            self.settings["font_size"] = font_sb.value()
            self.settings["ui_scale"]  = scale_sb.value()
            self._save()
            self.apply_settings()

    def apply_settings(self):
        """
        Read QSS from chosen theme, set application stylesheet,
        adjust global font size and tab zoom factors.
        """
        # apply QSS
        qss_path = os.path.join(STYLES_DIR, self.settings["theme"])
        try:
            with open(qss_path, 'r') as f:
                qss = f.read()
            app = QApplication.instance()
            app.setStyleSheet(qss)
        except Exception:
            pass

        # apply base font size
        try:
            font = app.font() or QFont()
            font.setPointSize(self.settings["font_size"])
            app.setFont(font)
        except Exception:
            pass

        # apply zoom factor to all existing tabs
        try:
            # tabs is our TabManager central widget
            tabs = self.parent.tabs
            factor = self.settings["ui_scale"]
            for i in range(tabs.count()):
                view = tabs.widget(i)
                view.setZoomFactor(factor)
        except Exception:
            pass
