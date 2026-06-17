"""تست‌های واحدِ تبدیل توان به PWM در بک‌اند سریال."""

from __future__ import annotations

from aria.control.backends.serial_backend import SerialBackend


def test_to_pwm_full_scale() -> None:
    assert SerialBackend._to_pwm(1.0) == 255
    assert SerialBackend._to_pwm(-1.0) == -255


def test_to_pwm_zero() -> None:
    assert SerialBackend._to_pwm(0.0) == 0


def test_to_pwm_clamps_out_of_range() -> None:
    assert SerialBackend._to_pwm(2.0) == 255
    assert SerialBackend._to_pwm(-2.0) == -255


def test_to_pwm_midrange() -> None:
    assert SerialBackend._to_pwm(0.5) == 128
