"""کنترلر درایو تفاضلی (Differential Drive) آریا.

این لایه منطق حرکت را از سخت‌افزار جدا می‌کند: فرمان‌های سطح‌بالا (جلو، عقب،
چرخش، توقف اضطراری) را به توان دو موتور چپ و راست تبدیل می‌کند، با اعمال
محدودیت سرعت و کلمپ ایمن.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass

from .backends.base import DriveBackend

logger = logging.getLogger(__name__)


def clamp(value: float, low: float = -1.0, high: float = 1.0) -> float:
    """محدودسازی مقدار به بازه ``[low, high]``."""
    return max(low, min(high, value))


@dataclass(frozen=True)
class DriveCommand:
    """فرمان نرمال‌شده برای دو موتور، هرکدام در بازه ``[-1.0, 1.0]``."""

    left: float
    right: float

    def scaled(self, factor: float) -> DriveCommand:
        """مقیاس‌دهی فرمان با ضریب (مثلاً برای اعمال محدودیت سرعت)."""
        return DriveCommand(self.left * factor, self.right * factor)


class DifferentialDrive:
    """کنترلر حرکت مبتنی بر درایو تفاضلی.

    سرعت‌ها همیشه پیش از ارسال به بک‌اند در ضریب ``speed_limit`` ضرب و سپس
    به بازه ایمن کلمپ می‌شوند. ``emergency_stop`` همه حرکت را فوراً صفر می‌کند.
    """

    def __init__(self, backend: DriveBackend, speed_limit: float = 0.5) -> None:
        self._backend = backend
        self._speed_limit = clamp(speed_limit, 0.0, 1.0)
        self._last_command = DriveCommand(0.0, 0.0)

    @property
    def backend(self) -> DriveBackend:
        return self._backend

    @property
    def speed_limit(self) -> float:
        return self._speed_limit

    @speed_limit.setter
    def speed_limit(self, value: float) -> None:
        self._speed_limit = clamp(value, 0.0, 1.0)
        logger.info("محدودیت سرعت روی %.0f%% تنظیم شد.", self._speed_limit * 100)

    @property
    def last_command(self) -> DriveCommand:
        return self._last_command

    # --- فرمان‌های پایه ------------------------------------------------------

    def drive(self, left: float, right: float) -> DriveCommand:
        """فرمان مستقیم موتورها با اعمال محدودیت سرعت و کلمپ."""
        command = DriveCommand(clamp(left), clamp(right)).scaled(self._speed_limit)
        self._backend.set_motors(command.left, command.right)
        self._last_command = command
        return command

    def forward(self, throttle: float = 1.0) -> DriveCommand:
        """حرکت به جلو؛ هر دو موتور هم‌جهت و هم‌سرعت."""
        magnitude = clamp(abs(throttle), 0.0, 1.0)
        return self.drive(magnitude, magnitude)

    def backward(self, throttle: float = 1.0) -> DriveCommand:
        """حرکت به عقب (دنده‌عقب)؛ هر دو موتور معکوس."""
        magnitude = clamp(abs(throttle), 0.0, 1.0)
        return self.drive(-magnitude, -magnitude)

    def turn_left(self, throttle: float = 1.0) -> DriveCommand:
        """چرخش درجا به چپ؛ موتور چپ عقب، موتور راست جلو."""
        magnitude = clamp(abs(throttle), 0.0, 1.0)
        return self.drive(-magnitude, magnitude)

    def turn_right(self, throttle: float = 1.0) -> DriveCommand:
        """چرخش درجا به راست؛ موتور راست عقب، موتور چپ جلو."""
        magnitude = clamp(abs(throttle), 0.0, 1.0)
        return self.drive(magnitude, -magnitude)

    def stop(self) -> DriveCommand:
        """توقف نرم؛ صفر کردن توان موتورها."""
        return self.drive(0.0, 0.0)

    def emergency_stop(self) -> DriveCommand:
        """توقف اضطراری؛ ارسال فوری صفر بدون اعمال محدودیت سرعت."""
        self._backend.set_motors(0.0, 0.0)
        self._last_command = DriveCommand(0.0, 0.0)
        logger.warning("توقف اضطراری فعال شد!")
        return self._last_command
