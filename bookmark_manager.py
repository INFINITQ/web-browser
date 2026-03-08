import os
import json
from PyQt5.QtWidgets import QMessageBox, QInputDialog

BOOKMARK_FILE = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'data', 'bookmarks.json')


class BookmarkManager:
    """
    Manage bookmarks stored in data/bookmarks.json.
    Supports folders, adding, viewing, renaming and removing.
    """

    def __init__(self):
        self.bookmarks = {}  # { folder: [ {name, url}, … ] }
        self._load()

    def _load(self):
        """Load bookmarks from disk (if file exists)."""
        try:
            if os.path.exists(BOOKMARK_FILE):
                with open(BOOKMARK_FILE, 'r') as f:
                    data = json.load(f)
                    if isinstance(data, dict):
                        self.bookmarks = data
        except Exception:
            self.bookmarks = {}

    def _save(self):
        """Persist bookmarks to disk."""
        try:
            os.makedirs(os.path.dirname(BOOKMARK_FILE), exist_ok=True)
            with open(BOOKMARK_FILE, 'w') as f:
                json.dump(self.bookmarks, f, indent=2)
        except Exception:
            pass

    def add_bookmark(self, url):
        """
        Prompt for folder and name, then add bookmark.
        """
        # choose (or create) folder
        folders = list(self.bookmarks.keys())
        folder, ok = QInputDialog.getItem(None, "Select Folder",
                                          "Folder:", folders + ["<New Folder>"], 0, False)
        if not ok:
            return
        if folder == "<New Folder>":
            folder, ok = QInputDialog.getText(None, "New Folder",
                                              "Enter new folder name:")
            if not ok or not folder:
                return
        # name
        name, ok = QInputDialog.getText(None, "Bookmark Name",
                                        "Enter bookmark name:")
        if not ok or not name:
            return

        # add
        self.bookmarks.setdefault(folder, [])
        self.bookmarks[folder].append({"name": name, "url": url.toString()})
        self._save()
        QMessageBox.information(None, "Bookmark", f"Added '{name}' in '{folder}'")

    def show_bookmarks(self):
        """
        Let user pick a bookmark to open or remove.
        Returns the (url) string if chosen to open, else None.
        """
        # first choose folder
        folders = list(self.bookmarks.keys())
        if not folders:
            QMessageBox.information(None, "Bookmarks", "No bookmarks saved.")
            return
        folder, ok = QInputDialog.getItem(None, "Folders",
                                          "Select folder:", folders, 0, False)
        if not ok:
            return
        entries = self.bookmarks.get(folder, [])
        items = [f"{e['name']} — {e['url']}" for e in entries]
        if not items:
            QMessageBox.information(None, "Bookmarks", "No entries in that folder.")
            return
        pick, ok = QInputDialog.getItem(None, "Bookmarks",
                                        "Select bookmark to OPEN (Cancel to remove):",
                                        items, 0, False)
        if ok:
            # return URL to caller so they can open it
            return entries[items.index(pick)]['url']
        else:
            # removal flow
            pick, ok = QInputDialog.getItem(None, "Remove Bookmark",
                                            "Select to remove:", items, 0, False)
            if ok:
                idx = items.index(pick)
                removed = entries.pop(idx)
                if not entries:
                    del self.bookmarks[folder]
                self._save()
                QMessageBox.information(None, "Bookmarks", f"Removed '{removed['name']}'")
            return

    # optional: rename support
    def rename_bookmark(self, folder, old_name, new_name):
        lst = self.bookmarks.get(folder, [])
        for e in lst:
            if e['name'] == old_name:
                e['name'] = new_name
                self._save()
                return
