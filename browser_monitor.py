from PyQt6.QtCore import QObject, QTimer
from plyer import notification
import win32con
import win32api
import os
import logging
from window_manager import force_activate_hwnd

class BrowserMonitor(QObject):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.check_state)
        self.monitoring = False
        self.paused = False
        self.was_generating = False
        self.script_injected = False

    def start(self):
        self.monitoring = True
        self.script_injected = False
        self.timer.start(300) 
        logging.info("Browser monitoring started.")

    def stop(self):
        self.monitoring = False
        self.timer.stop()
        logging.info("Browser monitoring stopped.")

    def inject_mutation_observer(self):
        js_injection = """
        if (typeof window.__AI_IS_GENERATING__ === 'undefined') {
            window.__AI_IS_GENERATING__ = false;
            const observer = new MutationObserver(() => {
                const buttons = Array.from(document.querySelectorAll('button, div[role="button"]'));
                window.__AI_IS_GENERATING__ = buttons.some(btn => {
                    const label = (btn.getAttribute('aria-label') || '').toLowerCase();
                    const text = (btn.innerText || '').toLowerCase();
                    return label.includes('stop generating') || 
                           label.includes('cancel') || 
                           text.includes('stop');
                });
            });
            observer.observe(document.body, { childList: true, subtree: true, attributes: true });
        }
        """
        self.main_window.browser_page.browser.page().runJavaScript(js_injection)
        self.script_injected = True
        logging.info("MutationObserver injected into DOM.")

    def check_state(self):
        if self.paused or self.main_window.stacked_widget.currentIndex() != 2:
            return

        if not self.script_injected:
            self.inject_mutation_observer()
            return

        self.main_window.browser_page.browser.page().runJavaScript(
            "window.__AI_IS_GENERATING__;", 
            self.handle_js_result
        )

    def handle_js_result(self, is_generating):
        if is_generating is None:
            return

        if is_generating and not self.was_generating:
            self.was_generating = True
            
            provider = self.main_window.config.current_provider
            notification.notify(title=f"{provider} Monitor", message="Generating response... Switching to work.", app_name="AI Monitor", timeout=2)
            logging.info("AI generation started. Switching to target window.")
            
            self.main_window.showMinimized()
            
            mode_text = self.main_window.config_page.window_mode_combo.currentText()
            show_flag = win32con.SW_MAXIMIZE if mode_text == "Maximized / Full Screen" else win32con.SW_RESTORE
            
            target_app = self.main_window.config.target_app_title
            is_exe = self.main_window.config.is_exe
            target_hwnd = self.main_window.config.target_hwnd
            
            try:
                if is_exe and os.path.exists(target_app):
                    if show_flag == win32con.SW_MAXIMIZE:
                        win32api.ShellExecute(0, "open", target_app, None, "", win32con.SW_MAXIMIZE)
                    else:
                        os.startfile(target_app)
                elif target_hwnd:
                    force_activate_hwnd(target_hwnd, show_flag)
            except Exception as e:
                logging.error(f"Failed to switch to target application: {e}", exc_info=True)
                
        elif not is_generating and self.was_generating:
            self.was_generating = False
            logging.info("AI generation complete. Restoring monitor window.")
            self.main_window.restore_window()