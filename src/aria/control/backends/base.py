"""واسط پایه برای بک‌اندهای سخت‌افزاری درایو تفاضلی."""

from __future__ import annotations

from abc import ABC, abstractmethod


class DriveBackend(ABC):
    """قرارداد مشترک برای هر بک‌اند کنترل موتور.

    هر بک‌اند دو موتور (چپ و راست) را با مقدار توان نرمال‌شده در بازه
    ``[-1.0, 1.0]`` فرمان می‌دهد؛ مقدار مثبت یعنی چرخش رو به جلو.
    """

    @property
    @abstractmethod
    def name(self) -> str:
        """نام خوانا برای نمایش در رابط کاربری."""

    @abstractmethod
    def connect(self) -> None:
        """برقراری اتصال به سخت‌افزار. در صورت شکست باید استثنا پرتاب شود."""

    @abstractmethod
    def disconnect(self) -> None:
        """قطع امن اتصال. باید idempotent باشد."""

    @abstractmethod
    def is_connected(self) -> bool:
        """آیا اتصال برقرار است؟"""

    @abstractmethod
    def set_motors(self, left: float, right: float) -> None:
        """ارسال توان نرمال‌شده به موتور چپ و راست (بازه ``[-1, 1]``)."""
