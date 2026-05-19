import sys
import os
from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QHBoxLayout, QFrame, QLineEdit, QPushButton
from PyQt5.QtWebEngineWidgets import QWebEngineView
from PyQt5.QtCore import QUrl, Qt

class UltronApp(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ULTRON AI")
        self.resize(1200, 800)
        self.setStyleSheet("background-color: #000000;")

        # Create layout
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 20) # No margin on top/sides, margin on bottom
        self.setLayout(layout)

        # 1. Load the WebGL HTML file (The Orb and Waveform)
        self.browser = QWebEngineView()
        
        # Get the absolute path to the beautiful index.html we just built
        html_path = os.path.abspath(r"d:\Ai\ultron\web_gui\index.html")
        self.browser.setUrl(QUrl.fromLocalFile(html_path))
        layout.addWidget(self.browser, stretch=1) # Stretch ensures it takes up most of the window

        # 2. Input Area Container (Makes the text bar and send button look unified)
        input_container = QFrame()
        input_container.setStyleSheet("""
            QFrame {
                background-color: #111111;
                border: 1px solid #ff00ff;
                border-radius: 25px;
                margin: 0 20px;
            }
            QFrame:hover {
                border: 1px solid #00ffff;
            }
        """)
        h_layout = QHBoxLayout()
        h_layout.setContentsMargins(20, 5, 10, 5) # Internal padding
        input_container.setLayout(h_layout)

        # 3. Input Field
        self.entry = QLineEdit()
        self.entry.setPlaceholderText("Type a command for ULTRON...")
        self.entry.setStyleSheet("""
            QLineEdit {
                background-color: transparent;
                color: #00ffff;
                border: none;
                font-family: Consolas;
                font-size: 16px;
                margin: 0;
            }
        """)
        h_layout.addWidget(self.entry)

        # 4. Send / Voice Button (Symbol)
        self.send_btn = QPushButton("➤")
        self.send_btn.setCursor(Qt.PointingHandCursor)
        self.send_btn.setToolTip("Send Message / Voice Command")
        self.send_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #ff00ff;
                border: none;
                font-size: 24px;
                font-weight: bold;
                padding: 5px 10px;
            }
            QPushButton:hover {
                color: #00ffff;
            }
        """)
        h_layout.addWidget(self.send_btn)

        layout.addWidget(input_container)

if __name__ == "__main__":
    # Fix for crisp scaling on modern high-DPI displays
    if hasattr(Qt, 'AA_EnableHighDpiScaling'):
        QApplication.setAttribute(Qt.AA_EnableHighDpiScaling, True)
    
    app = QApplication(sys.argv)
    window = UltronApp()
    window.show()
    sys.exit(app.exec_())
