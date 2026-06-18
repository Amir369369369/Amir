"""پنجره اصلی رابط کاربری آریا (فارسی، راست‌به‌چپ)."""

from __future__ import annotations

import logging

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QComboBox,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QSlider,
    QVBoxLayout,
    QWidget,
)

from ..config import Settings
from ..control import DifferentialDrive, create_backend

logger = logging.getLogger(__name__)


class MainWindow(QMainWindow):
    """پنجره اصلی: پنل کنترل حرکت، محدودیت سرعت و وضعیت اتصال."""

    def __init__(self, settings: Settings) -> None:
        super().__init__()
        self.settings = settings
        self.drive = DifferentialDrive(
            create_backend(settings), speed_limit=settings.speed_limit
        )

        self.setWindowTitle("آریا | Aria — کنترل حرکت")
        self.setLayoutDirection(Qt.LayoutDirection.RightToLeft)
        self.setMinimumSize(520, 460)

        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.addWidget(self._build_header())
        root.addWidget(self._build_connection_box())
        root.addWidget(self._build_drive_box())
        root.addWidget(self._build_speed_box())
        root.addStretch(1)

        self._status = QLabel()
        self.statusBar().addWidget(self._status)
        self._refresh_status()

    # --- ساخت بخش‌ها ---------------------------------------------------------

    def _build_header(self) -> QWidget:
        header = QLabel("هسته کنترل آریا")
        font = QFont()
        font.setPointSize(18)
        font.setBold(True)
        header.setFont(font)
        header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        return header

    def _build_connection_box(self) -> QGroupBox:
        box = QGroupBox("اتصال سخت‌افزار")
        layout = QHBoxLayout(box)

        self._backend_combo = QComboBox()
        self._backend_combo.addItem("شبیه‌ساز (Mock)", "mock")
        self._backend_combo.addItem("سریال (Serial)", "serial")
        index = self._backend_combo.findData(self.settings.backend)
        if index >= 0:
            self._backend_combo.setCurrentIndex(index)

        self._connect_btn = QPushButton("اتصال")
        self._connect_btn.clicked.connect(self._toggle_connection)

        layout.addWidget(QLabel("بک‌اند:"))
        layout.addWidget(self._backend_combo, 1)
        layout.addWidget(self._connect_btn)
        return box

    def _build_drive_box(self) -> QGroupBox:
        box = QGroupBox("کنترل حرکت (درایو تفاضلی)")
        grid = QGridLayout(box)

        forward_btn = QPushButton("جلو ▲")
        back_btn = QPushButton("عقب ▼")
        left_btn = QPushButton("◀ چپ")
        right_btn = QPushButton("راست ▶")
        stop_btn = QPushButton("توقف ■")

        forward_btn.clicked.connect(lambda: self._command(self.drive.forward))
        back_btn.clicked.connect(lambda: self._command(self.drive.backward))
        left_btn.clicked.connect(lambda: self._command(self.drive.turn_left))
        right_btn.clicked.connect(lambda: self._command(self.drive.turn_right))
        stop_btn.clicked.connect(lambda: self._command(self.drive.stop))

        for btn in (forward_btn, back_btn, left_btn, right_btn, stop_btn):
            btn.setMinimumHeight(48)

        grid.addWidget(forward_btn, 0, 1)
        grid.addWidget(left_btn, 1, 0)
        grid.addWidget(stop_btn, 1, 1)
        grid.addWidget(right_btn, 1, 2)
        grid.addWidget(back_btn, 2, 1)

        self._estop_btn = QPushButton("توقف اضطراری")
        self._estop_btn.setMinimumHeight(56)
        self._estop_btn.setStyleSheet(
            "background-color: #c0392b; color: white; font-weight: bold;"
        )
        self._estop_btn.clicked.connect(self._emergency_stop)
        grid.addWidget(self._estop_btn, 3, 0, 1, 3)
        return box

    def _build_speed_box(self) -> QGroupBox:
        box = QGroupBox("محدودیت سرعت")
        layout = QHBoxLayout(box)

        self._speed_slider = QSlider(Qt.Orientation.Horizontal)
        self._speed_slider.setRange(0, 100)
        self._speed_slider.setValue(int(self.settings.speed_limit * 100))
        self._speed_slider.valueChanged.connect(self._on_speed_changed)

        self._speed_label = QLabel()
        self._update_speed_label(self._speed_slider.value())

        layout.addWidget(self._speed_slider, 1)
        layout.addWidget(self._speed_label)
        return box

    # --- منطق رفتاری ---------------------------------------------------------

    def _toggle_connection(self) -> None:
        backend = self.drive.backend
        if backend.is_connected():
            backend.disconnect()
        else:
            selected = self._backend_combo.currentData()
            if selected != self.settings.backend:
                self.settings.backend = selected
                self.drive = DifferentialDrive(
                    create_backend(self.settings),
                    speed_limit=self.settings.speed_limit,
                )
            try:
                self.drive.backend.connect()
            except (RuntimeError, OSError) as exc:
                self._status.setText(f"خطای اتصال: {exc}")
                logger.error("اتصال ناموفق: %s", exc)
                return
        self._refresh_status()

    def _command(self, action) -> None:
        if not self.drive.backend.is_connected():
            self._status.setText("ابتدا به سخت‌افزار متصل شوید.")
            return
        command = action()
        self._status.setText(
            f"فرمان ارسال شد — چپ: {command.left:+.2f} | راست: {command.right:+.2f}"
        )

    def _emergency_stop(self) -> None:
        if self.drive.backend.is_connected():
            self.drive.emergency_stop()
        self._status.setText("توقف اضطراری فعال شد!")

    def _on_speed_changed(self, value: int) -> None:
        self.drive.speed_limit = value / 100.0
        self.settings.speed_limit = self.drive.speed_limit
        self._update_speed_label(value)

    def _update_speed_label(self, value: int) -> None:
        self._speed_label.setText(f"{value}٪")

    def _refresh_status(self) -> None:
        backend = self.drive.backend
        if backend.is_connected():
            self._connect_btn.setText("قطع اتصال")
            self._status.setText(f"متصل به {backend.name}")
        else:
            self._connect_btn.setText("اتصال")
            self._status.setText("قطع — آماده اتصال")

    def closeEvent(self, event) -> None:  # noqa: N802 (نام Qt)
        if self.drive.backend.is_connected():
            self.drive.emergency_stop()
            self.drive.backend.disconnect()
        self.settings.save()
        super().closeEvent(event)
