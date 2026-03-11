import win32gui
import win32con
import win32process
import win32api
import logging

def force_activate_hwnd(hwnd, show_cmd):
    try:
        if not win32gui.IsWindow(hwnd):
            logging.warning(f"Target HWND {hwnd} is no longer valid.")
            return False

        current_thread = win32api.GetCurrentThreadId()
        target_thread, _ = win32process.GetWindowThreadProcessId(hwnd)
        foreground_thread, _ = win32process.GetWindowThreadProcessId(win32gui.GetForegroundWindow())

        if current_thread != foreground_thread:
            win32process.AttachThreadInput(current_thread, foreground_thread, True)
            
        if target_thread != foreground_thread:
            win32process.AttachThreadInput(target_thread, foreground_thread, True)

        win32gui.ShowWindow(hwnd, show_cmd)
        win32gui.SetForegroundWindow(hwnd)

        if current_thread != foreground_thread:
            win32process.AttachThreadInput(current_thread, foreground_thread, False)
            
        if target_thread != foreground_thread:
            win32process.AttachThreadInput(target_thread, foreground_thread, False)
            
        logging.info(f"Successfully activated HWND: {hwnd}")
        return True
    except Exception as e:
        logging.error(f"Failed to activate HWND {hwnd}: {e}", exc_info=True)
        return False

def get_all_windows():
    windows = []
    def callback(hwnd, extra):
        if win32gui.IsWindowVisible(hwnd):
            title = win32gui.GetWindowText(hwnd).strip()
            if title and title not in ["Program Manager", "ContextSwitch"]:
                windows.append((hwnd, title))
    try:
        win32gui.EnumWindows(callback, None)
    except Exception as e:
        logging.error(f"Failed to enumerate windows: {e}", exc_info=True)
    return windows