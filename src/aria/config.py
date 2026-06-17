"""تنظیمات پایدار آریا (ذخیره/بازیابی به‌صورت JSON)."""

from __future__ import annotations

import json
import logging
from dataclasses import asdict, dataclass
from pathlib import Path

logger = logging.getLogger(__name__)

DEFAULT_SETTINGS_PATH = Path("aria_settings.json")


@dataclass
class Settings:
    """تنظیمات قابل‌پیکربندی برنامه."""

    speed_limit: float = 0.5
    serial_port: str = "COM3"
    baudrate: int = 115200
    backend: str = "mock"  # یکی از: "mock" یا "serial"

    @classmethod
    def load(cls, path: Path = DEFAULT_SETTINGS_PATH) -> Settings:
        """بارگذاری تنظیمات از فایل؛ در صورت نبود فایل، مقادیر پیش‌فرض."""
        if not path.exists():
            logger.info("فایل تنظیمات یافت نشد؛ استفاده از پیش‌فرض‌ها.")
            return cls()
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
        except (json.JSONDecodeError, OSError) as exc:
            logger.warning("خواندن تنظیمات ناموفق بود (%s)؛ استفاده از پیش‌فرض‌ها.", exc)
            return cls()
        known = {f: raw[f] for f in cls.__dataclass_fields__ if f in raw}
        return cls(**known)

    def save(self, path: Path = DEFAULT_SETTINGS_PATH) -> None:
        """ذخیره تنظیمات در فایل JSON با کدگذاری UTF-8."""
        path.write_text(
            json.dumps(asdict(self), ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        logger.info("تنظیمات در %s ذخیره شد.", path)
