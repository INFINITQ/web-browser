import os
import json
from PyQt5.QtWidgets import QTabWidget, QMenu, QAction, QInputDialog, QMessageBox
from PyQt5.QtCore import QUrl, Qt
from PyQt5.QtGui import QDrag
from PyQt5.QtWebEngineWidgets import QWebEngineView

SESSION_FILE = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'data', 'session.json')


class TabManager(QTabWidget):
    """
    Manages browser tabs: creation, closing, session save/restore,
    drag-and-drop URLs, context menu (mute/unmute, duplicate, close others).
    """

    def __init__(self):
        super().__init__()
        self.setTabsClosable(True)
        self.setMovable(True)
        self.setAcceptDrops(True)
        self.tabCloseRequested.connect(self.close_tab)
        self.currentChanged.connect(self.save_session)
        self.customContextMenuRequested.connect(self.show_tab_context_menu)
        self.setContextMenuPolicy(Qt.CustomContextMenu)
        self.load_session()

    def new_tab(self, url: QUrl = None):
        """Open a new tab, navigate to url or default home."""
        view = QWebEngineView()
        target = QUrl('https://www.google.com') if url is None else url
        view.setUrl(target)

        idx = self.addTab(view, 'New Tab')
        self.setCurrentIndex(idx)

        # update title when URL or load finishes
        view.urlChanged.connect(lambda qurl, i=idx: self.update_tab_title(i, qurl))
        view.loadFinished.connect(lambda ok, i=idx: self.update_tab_title(i, view.url()))
        return view

    def update_tab_title(self, index: int, qurl: QUrl):
        """Set tab text to domain (and muted tag if needed)."""
        domain = qurl.toString().split('//')[-1].split('/')[0]
        view = self.widget(index)
        label = domain
        if hasattr(view.page(), 'isAudioMuted') and view.page().isAudioMuted():
            label += ' (Muted)'
        self.setTabText(index, label)

    def close_tab(self, index: int):
        """Close tab and persist session."""
        if self.count() == 1:
            # prevent closing last tab
            return
        self.removeTab(index)
        self.save_session()

    def save_session(self):
        """Write all open-tab URLs into session.json."""
        try:
            urls = [self.widget(i).url().toString() for i in range(self.count())]
            os.makedirs(os.path.dirname(SESSION_FILE), exist_ok=True)
            with open(SESSION_FILE, 'w') as f:
                json.dump(urls, f)
        except Exception:
            pass

    def load_session(self):
        """Restore tabs from session.json, or open one tab if none."""
        if os.path.exists(SESSION_FILE):
            try:
                with open(SESSION_FILE) as f:
                    urls = json.load(f)
                for u in urls:
                    self.new_tab(QUrl(u))
            except Exception:
                self.new_tab()
        else:
            self.new_tab()

    def dragEnterEvent(self, event):
        """Accept file/URL drags onto tab bar."""
        if event.mimeData().hasUrls():
            event.acceptProposedAction()

    def dropEvent(self, event):
        """Open each dropped URL in a new tab."""
        for url in event.mimeData().urls():
            self.new_tab(url)

    def show_tab_context_menu(self, pos):
        """Right‑click menu on tabs: mute, duplicate, close others."""
        menu = QMenu()
        idx = self.tabBar().tabAt(pos)

        mute_act = QAction('Mute/Unmute', self)
        dup_act = QAction('Duplicate Tab', self)
        close_others_act = QAction('Close Other Tabs', self)

        menu.addAction(mute_act)
        menu.addAction(dup_act)
        menu.addAction(close_others_act)

        action = menu.exec_(self.mapToGlobal(pos))
        if action == mute_act:
            self.mute_tab(idx)
        elif action == dup_act:
            url = self.widget(idx).url()
            self.new_tab(url)
        elif action == close_others_act:
            for i in reversed(range(self.count())):
                if i != idx:
                    self.removeTab(i)
            self.save_session()

    def mute_tab(self, index):
        """Toggle audio mute on the given tab."""
        view = self.widget(index)
        page = view.page()
        muted = page.isAudioMuted()
        page.setAudioMuted(not muted)
        # refresh title
        self.update_tab_title(index, view.url())
