from PyQt6.QtCore import Qt, QPropertyAnimation, QEasingCurve
from PyQt6.QtGui import QCursor
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton, QGraphicsOpacityEffect

class WelcomePage(QWidget):
    def __init__(self, main_window):
        super().__init__()
        self.main_window = main_window
        self.setCursor(QCursor(Qt.CursorShape.PointingHandCursor))
        
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.welcome_container = QWidget()
        container_layout = QVBoxLayout(self.welcome_container)
        container_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        title = QLabel("AI Workspace Monitor")
        title.setStyleSheet("font-size: 36px; font-weight: bold; color: #4DA8DA;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        desc = QLabel(
            "Welcome to your automated AI environment.\n\n"
            "How it works:\n"
            "1. Choose your preferred AI and your target work application.\n"
            "2. Ask your AI a question or give it a task.\n"
            "3. The moment it starts generating, this app will minimize and pull your work to the front.\n"
            "4. When the AI is done, it will pop back up so you can read the response."
        )
        desc.setStyleSheet("font-size: 16px; color: #cccccc; margin-top: 20px; line-height: 1.5;")
        desc.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.btn_get_started = QPushButton("Click anywhere to start")
        self.btn_get_started.setFixedSize(250, 45)
        self.btn_get_started.setStyleSheet("""
            QPushButton {
                background-color: #0e639c; color: white; font-weight: bold; border-radius: 6px; font-size: 16px; margin-top: 30px;
            }
            QPushButton:hover { background-color: #1177bb; }
        """)
        self.btn_get_started.clicked.connect(self.main_window.switch_to_config)

        container_layout.addWidget(title)
        container_layout.addWidget(desc)
        container_layout.addWidget(self.btn_get_started, alignment=Qt.AlignmentFlag.AlignHCenter)

        self.opacity_effect = QGraphicsOpacityEffect()
        self.welcome_container.setGraphicsEffect(self.opacity_effect)
        
        layout.addWidget(self.welcome_container)

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self.main_window.switch_to_config()
        super().mousePressEvent(event)

    def animate_welcome(self):
        self.anim = QPropertyAnimation(self.opacity_effect, b"opacity")
        self.anim.setDuration(1200)
        self.anim.setStartValue(0)
        self.anim.setEndValue(1)
        self.anim.setEasingCurve(QEasingCurve.Type.InOutQuad)
        self.anim.start()