import sys, os
from PyQt6.QtCore import QUrl, QUrlQuery
from PyQt6.QtGui import QIcon
from PyQt6.QtNetwork import QNetworkProxy
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QToolBar, QLineEdit,
    QTabWidget, QPushButton, QStatusBar, QFileDialog
)
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWebEngineCore import (
    QWebEngineProfile, QWebEnginePage,
    QWebEngineSettings, QWebEngineUrlRequestInterceptor
)

START_HTML = os.path.expanduser("~/NovaBrowser/start.html")

class MaxShield(QWebEngineUrlRequestInterceptor):
    BAD = ("doubleclick.net", "googlesyndication.com", "google-analytics.com",
           "googletagmanager.com", "facebook.net", "adnxs.com", "taboola.com",
           "outbrain.com", "criteo.com", "hotjar.com", "yandex.ru")
    def __init__(self):
        super().__init__()
        self.cnt = 0
        self.active = True
    def interceptRequest(self, info):
        info.setHttpHeader(b"DNT", b"1")
        info.setHttpHeader(b"Sec-GPC", b"1")
        u = info.requestUrl()
        if u.scheme() == "http" and u.host() not in ("localhost", "127.0.0.1"):
            u.setScheme("https")
            info.redirect(u)
        if self.active and any(b in u.host().lower() for b in self.BAD):
            info.block(True)
            self.cnt += 1

class NovaBrowser(QMainWindow):
    def __init__(self):
        super().__init__()
        self.vpn_on = False
        self.panic_on = False
        self.setWindowTitle("Nova Browser")
        self.resize(1200, 780)
        self.setWindowIcon(QIcon(os.path.expanduser("~/NovaBrowser/nova_icon.svg")))
        self.prof = QWebEngineProfile("NovaProfile", self)
        self.shield = MaxShield()
        self.prof.setUrlRequestInterceptor(self.shield)
        self.prof.downloadRequested.connect(self.dl)
        self.tabs = QTabWidget(documentMode=True, tabsClosable=True)
        self.tabs.tabCloseRequested.connect(
            lambda i: self.tabs.removeTab(i) if self.tabs.count() > 1 else None
        )
        self.setCentralWidget(self.tabs)
        self.nav = QToolBar(movable=False)
        self.addToolBar(self.nav)

        for txt, fn in [("<", lambda: self.cur().back()),
                        (">", lambda: self.cur().forward()),
                        ("R", lambda: self.cur().reload()),
                        ("H", self.home)]:
            b = QPushButton(txt)
            b.clicked.connect(fn)
            self.nav.addWidget(b)

        self.url = QLineEdit(placeholderText="Wpisz adres lub szukaj...")
        self.url.returnPressed.connect(self.go)
        self.nav.addWidget(self.url)

        self.btn_vpn = QPushButton("VPN: WYL")
        self.btn_vpn.clicked.connect(self.toggle_vpn)
        self.nav.addWidget(self.btn_vpn)

        b_new = QPushButton("+")
        b_new.clicked.connect(self.new_tab)
        self.nav.addWidget(b_new)

        self.btn_panic = QPushButton("TRYB AWARYJNY")
        self.btn_panic.clicked.connect(self.toggle_panic)
        self.nav.addWidget(self.btn_panic)

        b_clr = QPushButton("Wyczysc")
        b_clr.clicked.connect(self.clear)
        self.nav.addWidget(b_clr)

        self.st = QStatusBar()
        self.setStatusBar(self.st)
        self.apply_normal_style()
        self.new_tab()

    def apply_normal_style(self):
        self.setStyleSheet("""
            * { font-family: 'Lato', sans-serif; }
            QMainWindow { background: #181b20; }
            QToolBar { background: #21252b; padding: 6px; spacing: 6px; }
            QPushButton { background: #2c313a; color: #fff; border: 1px solid #3a404c;
                          border-radius: 6px; padding: 6px 11px; font-weight: bold; }
            QLineEdit { background: #14171c; color: #fff; border: 1px solid #3a404c;
                        border-radius: 6px; padding: 6px 12px; }
            QStatusBar { background: #1b1e24; color: #94a3b8; }
        """)
        self.btn_panic.setStyleSheet("background:#991b1b;color:#fff;border:1px solid #ef4444;")

    def toggle_vpn(self, force=None):
        self.vpn_on = not self.vpn_on if force is None else force
        if self.vpn_on:
            QNetworkProxy.setApplicationProxy(
                QNetworkProxy(QNetworkProxy.ProxyType.Socks5Proxy, "127.0.0.1", 9050)
            )
            self.btn_vpn.setText("VPN: WL (Tor)")
            self.btn_vpn.setStyleSheet("background:#15803d;color:#fff;")
        else:
            QNetworkProxy.setApplicationProxy(QNetworkProxy(QNetworkProxy.ProxyType.NoProxy))
            self.btn_vpn.setText("VPN: WYL")
            self.btn_vpn.setStyleSheet("")

    def toggle_panic(self):
        self.panic_on = not self.panic_on
        s = self.prof.settings()
        if self.panic_on:
            self.clear()
            self.toggle_vpn(True)
            self.shield.active = True
            s.setAttribute(QWebEngineSettings.WebAttribute.JavascriptCanOpenWindows, False)
            s.setAttribute(QWebEngineSettings.WebAttribute.LocalStorageEnabled, False)
            s.setAttribute(QWebEngineSettings.WebAttribute.ForceDarkMode, True)
            self.setStyleSheet("* { font-family: 'Lato', sans-serif; } QMainWindow, QTabWidget::pane { background: #000000; } QToolBar { background: #050505; border-bottom: 1px solid #991b1b; padding: 6px; spacing: 6px; } QPushButton { background: #141414; color: #f8fafc; border: 1px solid #333333; border-radius: 6px; padding: 6px 11px; font-weight: bold; } QLineEdit { background: #000000; color: #ffffff; border: 1px solid #dc2626; border-radius: 6px; padding: 6px 12px; } QTabBar::tab { background: #0a0a0a; color: #9ca3af; padding: 8px 15px; } QTabBar::tab:selected { background: #1f0505; color: #ffffff; border-top: 2px solid #dc2626; } QStatusBar { background: #000000; color: #f87171; }")
            self.btn_panic.setText("AWARYJNY: AKTYWNY")
            self.btn_panic.setStyleSheet("background:#dc2626;color:#fff;border:2px solid #fca5a5;")
            self.st.showMessage("TRYB AWARYJNY: VPN Tor + MaxShield + Blokada Pop-up + Brak zapisu danych!")
        else:
            self.toggle_vpn(False)
            s.setAttribute(QWebEngineSettings.WebAttribute.JavascriptCanOpenWindows, True)
            s.setAttribute(QWebEngineSettings.WebAttribute.LocalStorageEnabled, True)
            s.setAttribute(QWebEngineSettings.WebAttribute.ForceDarkMode, False)
            self.apply_normal_style()
            self.btn_panic.setText("TRYB AWARYJNY")
            self.st.showMessage("Tryb awaryjny wylaczony")
            if self.url.text() == "nova://start" or not self.url.text():
                self.home()
            else:
                self.cur().reload()

    def cur(self): return self.tabs.currentWidget()
    def home(self):
        self.cur().setHtml(open(START_HTML, encoding="utf-8").read(), QUrl("https://nova.local"))
    def new_tab(self):
        b = QWebEngineView()
        b.setPage(QWebEnginePage(self.prof, b))
        b.setHtml(open(START_HTML, encoding="utf-8").read(), QUrl("https://nova.local"))
        self.tabs.setCurrentIndex(self.tabs.addTab(b, "Nowa karta"))
        b.urlChanged.connect(lambda u, w=b: self.url.setText(u.toString()) if w == self.cur() else None)
    def go(self):
        t = self.url.text().strip()
        if not t or t == "nova://start":
            self.home()
            return
        if "." in t and " " not in t:
            self.cur().setUrl(QUrl.fromUserInput(t))
        else:
            u = QUrl("https://duckduckgo.com")
            q = QUrlQuery()
            q.addQueryItem("q", t)
            u.setQuery(q)
            self.cur().setUrl(u)
    def dl(self, d):
        p, _ = QFileDialog.getSaveFileName(self, "Zapisz", os.path.expanduser("~/Pobrane/" + d.downloadFileName()))
        if p:
            d.setDownloadDirectory(os.path.dirname(p))
            d.setDownloadFileName(os.path.basename(p))
            d.accept()
    def clear(self):
        self.prof.cookieStore().deleteAllCookies()
        self.prof.clearHttpCache()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    w = NovaBrowser()
    w.show()
    sys.exit(app.exec())
