import sys
import os
import json
from PyQt5.QtWidgets import (
    QApplication, QMainWindow, QAction, QLineEdit, QToolBar,
    QMessageBox, QStatusBar, QProgressBar
)
from PyQt5.QtCore import QUrl, QSize, pyqtSlot
from PyQt5.QtGui import QIcon
from PyQt5.QtWebEngineWidgets import QWebEngineView, QWebEngineProfile

from tab_manager import TabManager
from history_manager import HistoryManager
from bookmark_manager import BookmarkManager
from download_manager import DownloadManager
from adblocker import AdBlocker
from settings_manager import SettingsManager
from pdf_handler import PDFHandler

def resource_path(relative_path):
    base_path = getattr(sys, '_MEIPASS', os.path.abspath(os.path.dirname(__file__)))
    return os.path.join(base_path, relative_path)

class WebBrowser(QMainWindow):
    HOME_URL = "https://www.google.com"

    def __init__(self):
        super().__init__()
        self.setWindowTitle("PyQt Web Browser")
        self.resize(1200, 800)
        self._init_managers()
        self._init_ui()
        self._connect_signals()

    def _init_managers(self):
        self.history_manager  = HistoryManager()
        self.bookmark_manager = BookmarkManager()
        self.download_manager = DownloadManager(self)
        self.adblocker        = AdBlocker()
        self.settings_manager = SettingsManager(self)
        self.pdf_handler      = PDFHandler(self)

    def _init_ui(self):
        self.tabs = TabManager()
        self.setCentralWidget(self.tabs)

        profile = QWebEngineProfile.defaultProfile()
        profile.setUrlRequestInterceptor(self.adblocker)
        profile.downloadRequested.connect(self.download_manager.start_download)

        nav_tb = QToolBar("Navigation")
        nav_tb.setIconSize(QSize(16,16))
        self.addToolBar(nav_tb)

        for icon, tip, slot in [
            ("icons/back.png",    "Back",    lambda: self._current_view().back()),
            ("icons/forward.png", "Forward", lambda: self._current_view().forward()),
            ("icons/reload.png",  "Reload",  lambda: self._current_view().reload()),
            ("icons/home.png",    "Home",    self.navigate_home),
        ]:
            act = QAction(QIcon(resource_path(icon)), tip, self)
            act.triggered.connect(slot)
            nav_tb.addAction(act)

        self.url_bar = QLineEdit()
        self.url_bar.setPlaceholderText("Enter URL or search term")
        self.url_bar.returnPressed.connect(self.navigate_to_url)
        nav_tb.addWidget(self.url_bar)

        self.status = QStatusBar()
        self.setStatusBar(self.status)
        self.progress = QProgressBar()
        self.progress.setMaximum(100)
        self.status.addPermanentWidget(self.progress)

        self._create_menus()

    def _create_menus(self):
        m = self.menuBar()
        file_m = m.addMenu("File")
        file_m.addAction("New Tab",   lambda: self.tabs.new_tab(),       "Ctrl+T")
        file_m.addAction("Close Tab", lambda: self.tabs.close_tab(self.tabs.currentIndex()), "Ctrl+W")
        file_m.addSeparator()
        file_m.addAction("Exit",      lambda: self.close(),             "Ctrl+Q")

        hist_m = m.addMenu("History")
        hist_m.addAction("View History",  self.history_manager.show_history)
        hist_m.addAction("Clear History", self.history_manager.clear_history)
        hist_m.addSeparator()
        hist_m.addAction("Private Mode",  self._toggle_private_mode,"Ctrl+Shift+P")

        bm_m = m.addMenu("Bookmarks")
        bm_m.addAction("Add Bookmark",   lambda: self.bookmark_manager.add_bookmark(self._current_view().url()))
        bm_m.addAction("View Bookmarks", self.bookmark_manager.show_bookmarks)

        dl_m = m.addMenu("Downloads")
        dl_m.addAction("View Downloads", self.download_manager.show_downloads)

        ad_m = m.addMenu("Ad Blocker")
        ad_m.addAction("Enable/Disable", self.adblocker.toggle)
        ad_m.addAction("View Blocklist", self.adblocker.show_blocklist)

        set_m = m.addMenu("Settings")
        set_m.addAction("Appearance & Theme", self.settings_manager.show_settings)

        pdf_m = m.addMenu("PDF")
        pdf_m.addAction("Save Page as PDF", lambda: self.pdf_handler.save_pdf(self._current_view()))

    def _connect_signals(self):
        # Update URL bar on tab switch
        self.tabs.currentChanged.connect(self.update_urlbar)
        # Attach loadProgress & loadFinished whenever a tab becomes current
        self.tabs.currentChanged.connect(self._attach_load_signals)

    def _attach_load_signals(self, index):
        view = self.tabs.widget(index)
        view.urlChanged.connect(self._on_url_changed)
        view.loadProgress.connect(self.progress.setValue)
        view.loadFinished.connect(self._on_load_finished)

    def _current_view(self):
        return self.tabs.currentWidget()

    @pyqtSlot()
    def navigate_home(self):
        self._current_view().setUrl(QUrl(self.HOME_URL))

    @pyqtSlot()
    def navigate_to_url(self):
        raw = self.url_bar.text().strip()
        if not raw:
            return
        if " " in raw or not raw.startswith(("http://","https://")):
            url = QUrl(f"https://www.google.com/search?q={raw.replace(' ', '+')}")
        else:
            url = QUrl(raw)
        self._current_view().setUrl(url)

    @pyqtSlot(int)
    def update_urlbar(self, index):
        url = self._current_view().url().toString()
        self.url_bar.setText(url)
        self.url_bar.setCursorPosition(0)

    @pyqtSlot(QUrl)
    def _on_url_changed(self, qurl):
        self.url_bar.setText(qurl.toString())
        self.history_manager.add_entry(qurl.toString())

    @pyqtSlot(bool)
    def _on_load_finished(self, ok):
        if not ok:
            self.status.showMessage("Failed to load page", 5000)
        else:
            title = self._current_view().title()
            self.setWindowTitle(f"{title} - PyQt Web Browser")

    @pyqtSlot()
    def _toggle_private_mode(self):
        new = self.history_manager.toggle_private()
        msg = "Private Mode ON: history not recorded" if new else "Private Mode OFF"
        self.status.showMessage(msg, 3000)

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = WebBrowser()
    window.show()
    sys.exit(app.exec_())
