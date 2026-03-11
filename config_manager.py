import os
import json
import logging
from pathlib import Path

logging.basicConfig(
    filename="ai_monitor_system.log", 
    level=logging.INFO, 
    format="%(asctime)s - %(levelname)s - %(module)s - %(message)s"
)

CONFIG_FILE = "monitor_config.json"

class ConfigManager:
    def __init__(self):
        self.config_data = self.load_config()
        self.target_app_title = self.config_data.get("last_app", "")
        self.is_exe = self.config_data.get("is_exe", False)
        self.current_provider = self.config_data.get("provider", "Gemini")
        self.use_hotkey = self.config_data.get("use_hotkey", True)
        self.window_mode = self.config_data.get("window_mode", "Windowed")
        self.target_hwnd = None

    def load_config(self):
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r") as f:
                    data = json.load(f)
                    
                    if data.get("is_exe"):
                        exe_path = data.get("last_app", "")
                        if not os.path.exists(exe_path) or not exe_path.lower().endswith('.exe'):
                            logging.warning(f"Security/Validation failed for saved executable path: {exe_path}")
                            data["last_app"] = ""
                            data["is_exe"] = False
                            
                    return data
            except Exception as e:
                logging.error(f"Failed to load config file: {e}", exc_info=True)
        return {}

    def save_config(self):
        try:
            if self.is_exe:
                if not os.path.exists(self.target_app_title) or not self.target_app_title.lower().endswith('.exe'):
                    logging.warning(f"Attempted to save invalid executable path: {self.target_app_title}")
                    return

            with open(CONFIG_FILE, "w") as f:
                json.dump({
                    "last_app": self.target_app_title, 
                    "use_hotkey": self.use_hotkey, 
                    "is_exe": self.is_exe,
                    "provider": self.current_provider,
                    "window_mode": self.window_mode
                }, f)
            logging.info("Configuration saved successfully.")
        except Exception as e:
            logging.error(f"Failed to save config: {e}", exc_info=True)
            
    def validate_executable_path(self, path):
        """Basic validation of executable paths"""
        if not path:
            return False
        return os.path.exists(path) and path.lower().endswith('.exe')