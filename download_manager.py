import os
from PyQt5.QtCore import QObject, pyqtSignal
from PyQt5.QtWidgets import (QFileDialog, QMessageBox, QWidget,
                             QVBoxLayout, QLabel, QProgressBar, QPushButton,
                             QListWidget, QDialog, QHBoxLayout)
from PyQt5.QtWebEngineWidgets import QWebEngineDownloadItem

DEFAULT_DOWNLOADS = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'downloads')


class DownloadManager(QObject):
    """
    Handles QWebEngine downloads:
      - choosing folder
      - categorizing into subfolders
      - progress UI per‐download
      - a 'View Downloads' dialog
    """
    download_started = pyqtSignal(QWebEngineDownloadItem)
    download_finished = pyqtSignal(QWebEngineDownloadItem)

    def __init__(self, parent=None):
        super().__init__()
        self.parent = parent
        self.downloads = []  # list of QWebEngineDownloadItem
        self.download_folder = DEFAULT_DOWNLOADS
        os.makedirs(self.download_folder, exist_ok=True)

    def set_download_folder(self):
        """Prompt user to pick a base download folder."""
        folder = QFileDialog.getExistingDirectory(self.parent, "Select Download Folder")
        if folder:
            self.download_folder = folder
            QMessageBox.information(self.parent, "Download Folder",
                                    f"Downloads will go to:\n{self.download_folder}")

    def start_download(self, item: QWebEngineDownloadItem):
        """Called by QWebEngineProfile.downloadRequested."""
        # decide path
        fname = item.suggestedFileName()
        ext = os.path.splitext(fname)[1].lower().lstrip('.')
        sub = self._category(ext)
        dest_dir = os.path.join(self.download_folder, sub)
        os.makedirs(dest_dir, exist_ok=True)
        path = os.path.join(dest_dir, fname)
        item.setPath(path)
        item.accept()

        self.downloads.append(item)
        self.download_started.emit(item)
        item.downloadProgress.connect(lambda r, t: self._on_progress(item, r, t))
        item.stateChanged.connect(lambda st: self._on_state(item, st))

        # show its own window
        ui = DownloadUI(item)
        ui.show()

    def _on_progress(self, item, received, total):
        # nothing here; UI handles progress
        pass

    def _on_state(self, item, state):
        if state == QWebEngineDownloadItem.DownloadCompleted:
            self.download_finished.emit(item)
        elif state == QWebEngineDownloadItem.DownloadInterrupted:
            QMessageBox.warning(self.parent, "Download", f"Download interrupted: {item.path()}")

    def _category(self, ext):
        """Simple file‐extension → folder mapping."""
        m = {
            "png": "Images", "jpg": "Images", "jpeg": "Images", "gif": "Images",
            "mp4": "Videos", "avi": "Videos", "mkv": "Videos",
            "mp3": "Music", "wav": "Music",
            "zip": "Archives", "rar": "Archives",
            "exe": "Programs", "apk": "Apps"
        }
        return m.get(ext, "Other")

    def show_downloads(self):
        """Display a dialog listing all downloads and their status."""
        dlg = QDialog(self.parent)
        dlg.setWindowTitle("Downloads")
        dlg.resize(500, 300)
        layout = QVBoxLayout(dlg)

        lst = QListWidget()
        for it in self.downloads:
            name = os.path.basename(it.path())
            state = it.state()
            status = {0: "InProgress", 1: "Completed", 2: "Interrupted"}.get(state, "")
            lst.addItem(f"{name} — {status}")
        layout.addWidget(lst)

        btns = QHBoxLayout()
        clr = QPushButton("Clear List")
        clr.clicked.connect(lambda: (self.downloads.clear(), lst.clear()))
        btns.addWidget(clr)
        layout.addLayout(btns)

        dlg.exec_()


class DownloadUI(QWidget):
    """Small window showing progress + cancel for a single download."""

    def __init__(self, download_item: QWebEngineDownloadItem):
        super().__init__()
        self.download_item = download_item
        self.setWindowTitle("Download Progress")
        self.setGeometry(500, 300, 400, 150)

        layout = QVBoxLayout(self)
        layout.addWidget(QLabel(f"Downloading: {download_item.suggestedFileName()}"))
        self.progress = QProgressBar()
        layout.addWidget(self.progress)
        btn = QPushButton("Cancel")
        btn.clicked.connect(self._cancel)
        layout.addWidget(btn)

        download_item.downloadProgress.connect(self._update)
        download_item.finished.connect(self.close)

    def _update(self, rec, tot):
        if tot > 0:
            self.progress.setValue(int(rec / tot * 100))

    def _cancel(self):
        self.download_item.cancel()
        self.close()
