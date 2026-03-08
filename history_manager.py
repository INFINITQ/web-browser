import os
import json
import time
from urllib.parse import urlparse, parse_qs
from datetime import datetime
from PyQt5.QtWidgets import QMessageBox, QInputDialog

HISTORY_FILE = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'data', 'history.json')


class HistoryManager:
    """
    Tracks browsing history with timestamp, type (Search vs Page),
    supports private mode, view, delete, clear.
    """

    def __init__(self):
        self.history = []  
        self.private_mode = False
        self._load()

    def _load(self):
        """Load history list from disk."""
        try:
            if os.path.exists(HISTORY_FILE):
                with open(HISTORY_FILE, 'r') as f:
                    data = json.load(f)
                    if isinstance(data, list):
                        self.history = data
        except Exception:
            self.history = []

    def _save(self):
        """Persist history to disk."""
        try:
            os.makedirs(os.path.dirname(HISTORY_FILE), exist_ok=True)
            with open(HISTORY_FILE, 'w') as f:
                json.dump(self.history, f, indent=2)
        except Exception:
            pass

    def add_entry(self, url: str):
        """Record a visit unless private_mode is on."""
        if self.private_mode:
            return
        ts = time.time()
        t, det = self._classify(url)
        self.history.append({"type": t, "details": det, "url": url, "timestamp": ts})
        self._save()

    def _classify(self, url: str):
        """
        Distinguish search vs normal page.
        Returns (type, details).
        """
        parsed = urlparse(url)
        domain = parsed.netloc
        q = parse_qs(parsed.query)
        if 'google.com/search' in url and 'q' in q:
            return "Search", f"Google: {q['q'][0]}"
        if 'bing.com/search' in url and 'q' in q:
            return "Search", f"Bing: {q['q'][0]}"
        if 'duckduckgo.com' in url and 'q' in q:
            return "Search", f"DuckDuckGo: {q['q'][0]}"
        return "Visited Page", domain

    def get_formatted(self):
        """Return list of strings for display."""
        out = []
        for i, e in enumerate(self.history, 1):
            ts = datetime.fromtimestamp(e['timestamp']).strftime("%Y-%m-%d %H:%M:%S")
            out.append(f"{i}. [{e['type']}] {e['details']} — {ts}")
        return out

    def show_history(self):
        """
        Show history in a dialog.  Cancel to remove entries.
        """
        items = self.get_formatted()
        if not items:
            QMessageBox.information(None, "History", "No history entries.")
            return
        pick, ok = QInputDialog.getItem(None, "Browsing History",
                                        "Select entry to OPEN (Cancel to remove):",
                                        items, 0, False)
        if ok:
            # return URL for opening
            url = self.history[items.index(pick)]['url']
            return url
        # removal flow
        pick, ok = QInputDialog.getItem(None, "Remove History",
                                        "Select entry to remove:",
                                        items, 0, False)
        if ok:
            idx = items.index(pick)
            self.history.pop(idx)
            self._save()
            QMessageBox.information(None, "History", "Entry removed.")

    def clear_history(self):
        """Erase all saved history."""
        self.history = []
        self._save()
        QMessageBox.information(None, "History", "All history cleared.")

    def toggle_private(self):
        """Flip private mode on/off. Returns new state."""
        self.private_mode = not self.private_mode
        return self.private_mode
