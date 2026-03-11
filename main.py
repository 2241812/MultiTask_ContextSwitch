import sys
import os
import keyboard
from plyer import notification

os.environ["QTWEBENGINE_CHROMIUM_FLAGS"] = "--log-level=3 --disable-logging --disable-background-timer-throttling --disable-backgrounding-occluded-windows --disable-renderer-backgrounding"

from PyQt6.QtCore import Qt
from PyQt6.QtGui import QAction
from PyQt6.QtWidgets import QApplication, QMainWindow, QStackedWidget, QSystemTrayIcon, QMenu

from config_manager import ConfigManager
from ui.welcome_page import WelcomePage
from ui.config_page import ConfigPage
from ui.browser_page import BrowserPage
from browser_monitor import BrowserMonitor

class AIMonitorApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ContextSwitch")
        self.resize(1200, 800)
        self.setStyleSheet("background-color: #1e1e1e; color: #ffffff; font-family: 'Segoe UI', Arial;")

        self.config = ConfigManager()
        
        self.stacked_widget = QStackedWidget()
        self.setCentralWidget(self.stacked_widget)

        self.welcome_page = WelcomePage(self)
        self.config_page = ConfigPage(self)
        self.browser_page = BrowserPage(self)

        self.stacked_widget.addWidget(self.welcome_page)
        self.stacked_widget.addWidget(self.config_page)
        self.stacked_widget.addWidget(self.browser_page)

        self.monitor = BrowserMonitor(self)

        self.setup_tray()
        
        if self.config.use_hotkey:
            try:
                keyboard.add_hotkey('ctrl+shift+m', self.toggle_pause)
            except Exception:
                pass

        self.stacked_widget.setCurrentIndex(0)
        self.welcome_page.animate_welcome()

    def switch_to_config(self):
        self.stacked_widget.setCurrentIndex(1)
        
    def switch_to_welcome(self):
        self.stacked_widget.setCurrentIndex(0)

    def launch_browser(self):
        raw_provider = self.config_page.combo_provider.currentText()
        clean_provider = "".join(filter(str.isalnum, raw_provider))
        
        self.config.current_provider = clean_provider
        
        if not self.config.is_exe:
            self.config.target_app_title = self.config_page.combo_app.currentText()
            self.config.target_hwnd = self.config_page.combo_app.currentData()
            self.config.is_exe = False
            
        self.config.window_mode = self.config_page.window_mode_combo.currentText()
        self.config.use_hotkey = self.config_page.chk_hotkey.isChecked()
        self.config.save_config()

        urls = {
            "Gemini": "https://gemini.google.com/app",
            "ChatGPT": "https://chatgpt.com",
            "DeepSeek": "https://chat.deepseek.com"
        }
        
        target_url = urls.get(clean_provider, urls["Gemini"])
        
        self.browser_page.load_url(target_url)
        self.browser_page.update_status("Monitoring: Active", "#28a745", active=True)
        
        self.monitor.start()
        self.stacked_widget.setCurrentIndex(2)

    def stop_and_return(self):
        self.monitor.stop()
        self.browser_page.update_status("Monitoring: Stopped", "#6c757d", active=False)
        self.stacked_widget.setCurrentIndex(1)
        self.browser_page.clear_url()

    def toggle_pause(self):
        self.monitor.paused = not self.monitor.paused
        if self.monitor.paused:
            self.browser_page.update_status("Monitoring: Paused", "#ffc107", active=False)
        else:
            self.browser_page.update_status("Monitoring: Active", "#28a745", active=True)
            
        notification.notify(title="ContextSwitch", message=f"Monitoring is now {'Paused' if self.monitor.paused else 'Resumed'}.", app_name="ContextSwitch", timeout=2)

    def clear_browser_data(self):
        if hasattr(self.browser_page, 'profile'):
            self.browser_page.profile.cookieStore().deleteAllCookies()
            self.browser_page.profile.clearHttpCache()
            notification.notify(title="Data Cleared", message="You have been logged out of all AI accounts.", app_name="ContextSwitch", timeout=3)

    def restore_window(self):
        self.setWindowState(self.windowState() & ~Qt.WindowState.WindowMinimized | Qt.WindowState.WindowActive)
        self.showNormal()
        self.activateWindow()
        self.raise_()

    def setup_tray(self):
        self.tray_icon = QSystemTrayIcon(self)
        self.tray_icon.setIcon(self.style().standardIcon(self.style().StandardPixmap.SP_ComputerIcon))
        
        show_action = QAction("Show", self)
        show_action.triggered.connect(self.showNormal)
        
        quit_action = QAction("Quit", self)
        quit_action.triggered.connect(self.quit_app)
        
        tray_menu = QMenu()
        tray_menu.addAction(show_action)
        tray_menu.addAction(quit_action)
        self.tray_icon.setContextMenu(tray_menu)
        self.tray_icon.show()

    def closeEvent(self, event):
        event.ignore()
        self.hide()
        notification.notify(title="ContextSwitch", message="Running in background. Check your system tray.", app_name="ContextSwitch", timeout=2)

    def quit_app(self):
        self.monitor.stop()
        if hasattr(self.browser_page, 'browser'):
            self.browser_page.browser.setPage(None)
            self.browser_page.browser.deleteLater()
        QApplication.instance().quit()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = AIMonitorApp()
    window.show()
    sys.exit(app.exec())