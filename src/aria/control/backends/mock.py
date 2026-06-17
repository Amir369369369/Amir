"""بک‌اند شبیه‌ساز برای اجرا و تست بدون سخت‌افزار واقعی."""

from __future__ import annotations

import logging

from .base import DriveBackend

logger = logging.getLogger(__name__)


class MockBackend(DriveBackend):
    """بک‌اند درون‌حافظه‌ای که آخرین فرمان موتورها را نگه می‌دارد.

    برای توسعه رابط کاربری و تست منطق کنترل، بدون نیاز به سخت‌افزار.
    """

    def __init__(self) -> None:
        self._connected = False
        self.last_left = 0.0
        self.last_right = 0.0

    @property
    def name(self) -> str:
        return "شبیه‌ساز (Mock)"

    def connect(self) -> None:
        self._connected = True
        logger.info("بک‌اند شبیه‌ساز متصل شد.")

    def disconnect(self) -> None:
        if self._connected:
            self.set_motors(0.0, 0.0)
        self._connected = False
        logger.info("بک‌اند شبیه‌ساز قطع شد.")

    def is_connected(self) -> bool:
        return self._connected

    def set_motors(self, left: float, right: float) -> None:
        if not self._connected:
            raise RuntimeError("بک‌اند متصل نیست؛ ابتدا connect() را صدا بزنید.")
        self.last_left = left
        self.last_right = right
        logger.debug("Mock set_motors: چپ=%.2f راست=%.2f", left, right)
