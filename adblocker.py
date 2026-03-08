import os
import json
from PyQt5.QtWebEngineCore import QWebEngineUrlRequestInterceptor
from PyQt5.QtWidgets import QMessageBox, QInputDialog

BLOCKLIST_FILE = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'data', 'adblock_list.json')

class AdBlocker(QWebEngineUrlRequestInterceptor):
    """
    Intercepts web requests and blocks any whose URL matches
    an entry in our blocklist. Supports toggling on/off,
    viewing, adding, and removing patterns.
    """

    def __init__(self):
        super().__init__()
        self.enabled = True
        self.blocklist = self._load_blocklist()

    def interceptRequest(self, info):
        """Called on every request—abort if matched and enabled."""
        if not self.enabled:
            return
        url = info.requestUrl().toString()
        for pattern in self.blocklist:
            if pattern in url:
                info.block(True)
                return

    def toggle(self):
        """Enable or disable ad‑blocking."""
        self.enabled = not self.enabled
        status = "enabled" if self.enabled else "disabled"
        QMessageBox.information(None, "AdBlocker", f"AdBlocker {status}")

    def show_blocklist(self):
        """Display current blocklist and allow remove."""
        items = self.blocklist.copy()
        if not items:
            QMessageBox.information(None, "Block List", "No patterns blocked.")
            return
        pat, ok = QInputDialog.getItem(None, "Block List",
                                       "Blocked patterns (select to remove):",
                                       items, 0, False)
        if ok and pat:
            self.blocklist.remove(pat)
            self._save_blocklist()
            QMessageBox.information(None, "AdBlocker", f"Removed pattern: {pat}")

    def add_pattern(self, pattern=None):
        """Prompt user to add a new block pattern (substring match)."""
        if pattern is None:
            pattern, ok = QInputDialog.getText(None, "Add Block Pattern",
                                               "Enter substring to block:")
            if not ok or not pattern:
                return
        self.blocklist.append(pattern)
        self._save_blocklist()
        QMessageBox.information(None, "AdBlocker", f"Added pattern: {pattern}")

    def _load_blocklist(self):
        """Read JSON array of substrings; return list."""
        try:
            if os.path.exists(BLOCKLIST_FILE):
                with open(BLOCKLIST_FILE) as f:
                    return json.load(f)
        except Exception:
            pass
        return []

    def _save_blocklist(self):
        """Persist current blocklist to disk."""
        try:
            os.makedirs(os.path.dirname(BLOCKLIST_FILE), exist_ok=True)
            with open(BLOCKLIST_FILE, 'w') as f:
                json.dump(self.blocklist, f, indent=2)
        except Exception:
            pass
