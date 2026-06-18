"""بک‌اند سریال برای کنترلر موتور (آردوینو / رزبری‌پای).

پروتکل ساده و متنی است تا در سمت میکروکنترلر به‌راحتی پیاده‌سازی شود::

    L<left>R<right>\\n

که ``<left>`` و ``<right>`` اعداد صحیح در بازه ``[-255, 255]`` هستند
(توان PWM با علامت جهت). نمونه: ``L255R-128\\n``.
"""

from __future__ import annotations

import logging

from .base import DriveBackend

logger = logging.getLogger(__name__)

_PWM_MAX = 255


class SerialBackend(DriveBackend):
    """ارسال فرمان موتورها از طریق پورت سریال.

    ``pyserial`` به‌صورت تنبل (lazy) ایمپورت می‌شود تا اجرای رابط کاربری در
    نبود وابستگی یا سخت‌افزار ممکن بماند.
    """

    def __init__(self, port: str, baudrate: int = 115200, timeout: float = 1.0) -> None:
        self.port = port
        self.baudrate = baudrate
        self.timeout = timeout
        self._serial = None

    @property
    def name(self) -> str:
        return f"سریال ({self.port} @ {self.baudrate})"

    def connect(self) -> None:
        try:
            import serial
        except ImportError as exc:  # pragma: no cover - بستگی به محیط دارد
            raise RuntimeError(
                "کتابخانه pyserial نصب نیست. با «pip install pyserial» نصب کنید."
            ) from exc

        self._serial = serial.Serial(
            port=self.port,
            baudrate=self.baudrate,
            timeout=self.timeout,
        )
        logger.info("پورت سریال %s باز شد.", self.port)

    def disconnect(self) -> None:
        if self._serial is not None:
            try:
                self.set_motors(0.0, 0.0)
            finally:
                self._serial.close()
                self._serial = None
                logger.info("پورت سریال بسته شد.")

    def is_connected(self) -> bool:
        return self._serial is not None and bool(self._serial.is_open)

    def set_motors(self, left: float, right: float) -> None:
        if self._serial is None:
            raise RuntimeError("پورت سریال متصل نیست؛ ابتدا connect() را صدا بزنید.")
        left_pwm = self._to_pwm(left)
        right_pwm = self._to_pwm(right)
        frame = f"L{left_pwm}R{right_pwm}\n".encode("ascii")
        self._serial.write(frame)
        logger.debug("Serial frame ارسال شد: %s", frame)

    @staticmethod
    def _to_pwm(value: float) -> int:
        clamped = max(-1.0, min(1.0, value))
        return int(round(clamped * _PWM_MAX))
