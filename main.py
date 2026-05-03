#!/usr/bin/env python3
"""
LinuxAI — Sistema pessoal com IA integrada
Requer: pip install PyQt6 anthropic
Requer: variável ANTHROPIC_API_KEY definida no ambiente
"""

import sys

from PyQt6.QtWidgets import QApplication
from PyQt6.QtCore import Qt

from app.window import MainWindow
from app.style  import STYLESHEET


def main():
    # HiDPI
    QApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )

    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    app.setStyleSheet(STYLESHEET)
    app.setApplicationName('LinuxAI')
    app.setOrganizationName('LinuxAI')

    win = MainWindow()
    win.show()

    sys.exit(app.exec())


if __name__ == '__main__':
    main()
