"""راه‌اندازی برنامه دسکتاپ آریا."""

from __future__ import annotations

import logging
import sys

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication

from .config import Settings
from .ui import MainWindow


def run() -> int:
    """ساخت ``QApplication`` و نمایش پنجره اصلی. کد خروج را برمی‌گرداند."""
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
    )

    app = QApplication.instance() or QApplication(sys.argv)
    app.setApplicationName("Aria")
    app.setLayoutDirection(Qt.LayoutDirection.RightToLeft)

    settings = Settings.load()
    window = MainWindow(settings)
    window.show()
    return app.exec()
