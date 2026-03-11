import os
from PyQt6.QtCore import Qt, QUrl, QTimer
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QLabel
from PyQt6.QtWebEngineWidgets import QWebEngineView
from PyQt6.QtWebEngineCore import QWebEngineProfile, QWebEnginePage

class QuietWebEnginePage(QWebEnginePage):
    def javaScriptConsoleMessage(self, level, message, lineNumber, sourceID):
        pass

class BrowserPage(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        top_bar = QWidget()
        top_bar.setFixedHeight(50)
        top_bar.setStyleSheet("background-color: #2d2d30;")
        top_layout = QHBoxLayout(top_bar)
        top_layout.setContentsMargins(15, 0, 15, 0)

        btn_settings = QPushButton("⚙ Back to Settings")
        btn_settings.setStyleSheet("padding: 5px 15px; background-color: #0e639c; border-radius: 4px; color: white; font-weight: bold;")
        btn_settings.clicked.connect(self.main_window.stop_and_return)
        top_layout.addWidget(btn_settings, alignment=Qt.AlignmentFlag.AlignLeft)

        self.lbl_indicator = QLabel("●")
        self.lbl_indicator.setStyleSheet("color: #28a745; font-size: 20px;")
        top_layout.addWidget(self.lbl_indicator, alignment=Qt.AlignmentFlag.AlignRight)

        self.lbl_status = QLabel("Monitoring: Active")
        self.lbl_status.setStyleSheet("color: #ffffff; font-weight: bold; margin-right: 15px;")
        top_layout.addWidget(self.lbl_status, alignment=Qt.AlignmentFlag.AlignRight)

        layout.addWidget(top_bar)

        profile_path = os.path.expandvars(r"%LOCALAPPDATA%\AIMonitorApp\BrowserData")
        self.profile = QWebEngineProfile("AIProfile", self)
        self.profile.setPersistentStoragePath(profile_path)
        self.profile.setHttpCacheType(QWebEngineProfile.HttpCacheType.DiskHttpCache)
        
        self.browser = QWebEngineView()
        quiet_page = QuietWebEnginePage(self.profile, self.browser)
        self.browser.setPage(quiet_page)
        
        layout.addWidget(self.browser)

        self.pulse_timer = QTimer(self)
        self.pulse_timer.timeout.connect(self.animate_pulse)
        self.pulse_state = True
        
    def animate_pulse(self):
        if self.main_window.monitor.monitoring and not self.main_window.monitor.paused:
            color = "#28a745" if self.pulse_state else "#1e7e34"
            self.lbl_indicator.setStyleSheet(f"color: {color}; font-size: 20px;")
            self.pulse_state = not self.pulse_state

    def load_url(self, url):
        self.browser.setUrl(QUrl(url))
        
    def clear_url(self):
        self.browser.setUrl(QUrl("about:blank"))
        
    def update_status(self, text, color, active=True):
        self.lbl_status.setText(text)
        self.lbl_indicator.setStyleSheet(f"color: {color}; font-size: 20px;")
        if active:
            self.pulse_timer.start(800)
        else:
            self.pulse_timer.stop()
            self.lbl_indicator.setStyleSheet(f"color: {color}; font-size: 20px;")