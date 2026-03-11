from PyQt6.QtCore import Qt, QTimer, pyqtSignal
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, 
                             QComboBox, QPushButton, QCheckBox, QFileDialog,
                             QFrame, QMessageBox)
import logging
from window_manager import get_all_windows

class StatusIndicator(QFrame):
    def __init__(self):
        super().__init__()
        self.setFixedSize(12, 12)
        self.set_status("warning")
        
    def set_status(self, status: str):
        colors = {
            "ready": "#28a745",
            "warning": "#ffc107", 
            "error": "#dc3545",
            "loading": "#17a2b8"
        }
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {colors.get(status, '#6c757d')};
                border-radius: 6px;
            }}
        """)

class ConfigPage(QWidget):
    validation_changed = pyqtSignal(bool)
    
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self._setup_ui()
        self._setup_validation()
        
    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        card = QFrame()
        card.setFixedWidth(650)
        card.setStyleSheet("""
            QFrame {
                background-color: rgba(30, 30, 30, 0.95);
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 16px;
            }
        """)
        
        c_layout = QVBoxLayout(card)
        c_layout.setContentsMargins(40, 40, 40, 40)
        c_layout.setSpacing(20)
        
        header = QHBoxLayout()
        title = QLabel("Configuration")
        title.setStyleSheet("font-size: 28px; font-weight: bold; color: #ffffff; border: none;")
        header.addWidget(title)
        
        self.status_indicator = StatusIndicator()
        header.addWidget(self.status_indicator)
        header.addStretch()
        c_layout.addLayout(header)
        
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setStyleSheet("background-color: rgba(255,255,255,0.1); border: none;")
        line.setFixedHeight(1)
        c_layout.addWidget(line)
        
        c_layout.addWidget(QLabel("AI Assistant", styleSheet="font-size: 14px; color: #aaaaaa; font-weight: bold; border: none;"))
        
        self.combo_provider = QComboBox()
        self.combo_provider.addItem("🌟 Gemini", "Gemini")
        self.combo_provider.addItem("💬 ChatGPT", "ChatGPT")  
        self.combo_provider.addItem("🐋 DeepSeek", "DeepSeek")
        self.combo_provider.setCurrentText(f" {self.main_window.config.current_provider}") 
        self.combo_provider.setStyleSheet(self._combo_style())
        c_layout.addWidget(self.combo_provider)
        
        c_layout.addWidget(QLabel("Target Application", styleSheet="font-size: 14px; color: #aaaaaa; font-weight: bold; margin-top: 10px; border: none;"))
        
        self.combo_app = QComboBox()
        self.combo_app.setPlaceholderText("Select running application...")
        self.combo_app.setStyleSheet(self._combo_style())
        c_layout.addWidget(self.combo_app)
        
        btn_refresh = QPushButton("🔄 Refresh List")
        btn_refresh.setStyleSheet(self._btn_secondary_style())
        btn_refresh.clicked.connect(self._safe_refresh_windows)
        c_layout.addWidget(btn_refresh, alignment=Qt.AlignmentFlag.AlignLeft)
        
        or_label = QLabel("— OR —")
        or_label.setStyleSheet("color: #666; font-size: 12px; border: none;")
        or_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        c_layout.addWidget(or_label)
        
        self.btn_browse = QPushButton("📁 Browse for .exe")
        self.btn_browse.setStyleSheet("""
            QPushButton {
                padding: 12px;
                background-color: #2d2d30;
                border: 2px dashed #555;
                border-radius: 8px;
                color: #aaaaaa;
                font-size: 14px;
            }
            QPushButton:hover { border-color: #0e639c; color: white; }
        """)
        self.btn_browse.clicked.connect(self._safe_browse_exe)
        c_layout.addWidget(self.btn_browse)
        
        self.lbl_selected_file = QLabel("")
        self.lbl_selected_file.setStyleSheet("color: #28a745; font-size: 12px; border: none;")
        self.lbl_selected_file.setWordWrap(True)
        c_layout.addWidget(self.lbl_selected_file)
        
        c_layout.addWidget(QLabel("Window Behavior", styleSheet="font-size: 14px; color: #aaaaaa; font-weight: bold; margin-top: 10px; border: none;"))
        self.window_mode_combo = QComboBox()
        self.window_mode_combo.addItems(["Windowed", "Maximized", "Fullscreen"])
        self.window_mode_combo.setCurrentText(self.main_window.config.window_mode)
        self.window_mode_combo.setStyleSheet(self._combo_style())
        c_layout.addWidget(self.window_mode_combo)
        
        self.chk_hotkey = QCheckBox("Enable Global Hotkey (Ctrl+Shift+M)")
        self.chk_hotkey.setChecked(self.main_window.config.use_hotkey)
        self.chk_hotkey.setStyleSheet("""
            QCheckBox { font-size: 14px; color: #cccccc; spacing: 8px; border: none; }
            QCheckBox::indicator { width: 18px; height: 18px; border-radius: 4px; border: 2px solid #555; }
            QCheckBox::indicator:checked { background-color: #0e639c; border-color: #0e639c; }
        """)
        c_layout.addWidget(self.chk_hotkey)
        
        privacy_frame = QFrame()
        privacy_frame.setStyleSheet("background-color: rgba(201, 48, 44, 0.1); border: 1px solid rgba(201, 48, 44, 0.3); border-radius: 8px;")
        privacy_layout = QHBoxLayout(privacy_frame)
        self.btn_logout = QPushButton("🗑️ Clear All Data")
        self.btn_logout.setStyleSheet("QPushButton { color: #ff6b6b; font-weight: bold; border: none; background: transparent; }")
        self.btn_logout.clicked.connect(self._confirm_clear_data)
        privacy_layout.addWidget(self.btn_logout)
        privacy_layout.addWidget(QLabel("Clears cookies and cache", styleSheet="color: rgba(255,255,255,0.5); font-size: 11px; border: none;"))
        c_layout.addWidget(privacy_frame)
        
        nav_layout = QHBoxLayout()
        btn_back = QPushButton("← Back")
        btn_back.setStyleSheet(self._btn_secondary_style(large=True))
        btn_back.clicked.connect(self.main_window.switch_to_welcome)
        
        self.btn_launch = QPushButton("Launch Monitor →")
        self.btn_launch.setEnabled(False)
        self.btn_launch.setStyleSheet(self._btn_primary_style())
        self.btn_launch.clicked.connect(self._safe_launch)
        
        nav_layout.addWidget(btn_back)
        nav_layout.addStretch()
        nav_layout.addWidget(self.btn_launch)
        c_layout.addLayout(nav_layout)
        
        layout.addWidget(card)
        self.refresh_windows()

    def _combo_style(self):
        return """
            QComboBox { padding: 10px; background-color: #2d2d30; border: 2px solid #3c3c3c; border-radius: 8px; color: white; }
            QComboBox:hover { border-color: #0e639c; }
            QComboBox::drop-down { border: none; }
        """

    def _btn_primary_style(self):
        return """
            QPushButton { padding: 12px 24px; background-color: #28a745; border-radius: 8px; color: white; font-weight: bold; }
            QPushButton:hover { background-color: #218838; }
            QPushButton:disabled { background-color: #555; color: #888; }
        """

    def _btn_secondary_style(self, large=False):
        padding = "12px 24px" if large else "8px 16px"
        return f"QPushButton {{ padding: {padding}; background-color: #3c3c3c; border-radius: 6px; color: white; }}"

    def refresh_windows(self):
        self.combo_app.clear()
        windows = get_all_windows()
        for hwnd, title in windows:
            self.combo_app.addItem(title, hwnd)
        
        if self.main_window.config.target_app_title and not self.main_window.config.is_exe:
            index = self.combo_app.findText(self.main_window.config.target_app_title)
            if index >= 0: self.combo_app.setCurrentIndex(index)

    def _setup_validation(self):
        self.combo_app.currentIndexChanged.connect(self._validate_form)
        self.validation_changed.connect(self._update_launch_button)
        QTimer.singleShot(100, self._validate_form)

    def _validate_form(self):
        has_app = self.combo_app.currentIndex() >= 0 or self.main_window.config.is_exe
        is_valid = has_app and self._validate_security()
        self.validation_changed.emit(is_valid)
        self.status_indicator.set_status("ready" if is_valid else "warning")

    def _validate_security(self):
        if self.main_window.config.is_exe:
            return self.main_window.config.validate_executable_path(self.main_window.config.target_app_title)
        return True

    def _update_launch_button(self, is_valid):
        self.btn_launch.setEnabled(is_valid)

    def _safe_refresh_windows(self):
        self.status_indicator.set_status("loading")
        QTimer.singleShot(500, self._do_refresh)

    def _do_refresh(self):
        self.refresh_windows()
        self._validate_form()

    def _safe_browse_exe(self):
        file_path, _ = QFileDialog.getOpenFileName(self, "Select App", "", "Applications (*.exe)")
        if file_path and self.main_window.config.validate_executable_path(file_path):
            self.main_window.config.target_app_title = file_path
            self.main_window.config.is_exe = True
            self.lbl_selected_file.setText(f"Selected: {file_path}")
            self._validate_form()

    def _confirm_clear_data(self):
        if QMessageBox.question(self, "Clear Data", "Logout of all services?") == QMessageBox.StandardButton.Yes:
            self.main_window.clear_browser_data()

    def _safe_launch(self):
        self.main_window.launch_browser()