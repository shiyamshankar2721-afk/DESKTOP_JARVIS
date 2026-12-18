import sys
from PySide6.QtWidgets import QApplication
from interface.jarvis_ui import JarvisWindow

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setApplicationName("SHIYAM'S JARVIS")
    window = JarvisWindow()
    window.show()
    sys.exit(app.exec())
