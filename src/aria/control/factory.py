"""ساخت بک‌اند درایو از روی تنظیمات."""

from __future__ import annotations

from ..config import Settings
from .backends.base import DriveBackend
from .backends.mock import MockBackend
from .backends.serial_backend import SerialBackend


def create_backend(settings: Settings) -> DriveBackend:
    """ساخت نمونه بک‌اند مناسب بر اساس ``settings.backend``."""
    if settings.backend == "serial":
        return SerialBackend(port=settings.serial_port, baudrate=settings.baudrate)
    if settings.backend == "mock":
        return MockBackend()
    raise ValueError(f"بک‌اند ناشناخته: {settings.backend!r}")
