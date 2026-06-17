"""تست‌های ذخیره/بازیابی تنظیمات."""

from __future__ import annotations

from pathlib import Path

from aria.config import Settings


def test_defaults() -> None:
    s = Settings()
    assert s.backend == "mock"
    assert 0.0 <= s.speed_limit <= 1.0


def test_save_and_load_roundtrip(tmp_path: Path) -> None:
    path = tmp_path / "settings.json"
    original = Settings(speed_limit=0.7, serial_port="COM7", baudrate=9600, backend="serial")
    original.save(path)

    loaded = Settings.load(path)
    assert loaded.speed_limit == 0.7
    assert loaded.serial_port == "COM7"
    assert loaded.baudrate == 9600
    assert loaded.backend == "serial"


def test_load_missing_returns_defaults(tmp_path: Path) -> None:
    loaded = Settings.load(tmp_path / "nope.json")
    assert loaded == Settings()


def test_load_ignores_unknown_keys(tmp_path: Path) -> None:
    path = tmp_path / "settings.json"
    path.write_text('{"speed_limit": 0.3, "unknown": 1}', encoding="utf-8")
    loaded = Settings.load(path)
    assert loaded.speed_limit == 0.3
