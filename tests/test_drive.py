"""تست‌های لایه کنترل درایو تفاضلی."""

from __future__ import annotations

import pytest

from aria.control import DifferentialDrive, clamp
from aria.control.backends import MockBackend


@pytest.fixture
def drive() -> DifferentialDrive:
    backend = MockBackend()
    backend.connect()
    return DifferentialDrive(backend, speed_limit=1.0)


def test_clamp_bounds() -> None:
    assert clamp(2.0) == 1.0
    assert clamp(-2.0) == -1.0
    assert clamp(0.3) == 0.3


def test_forward_both_motors_positive(drive: DifferentialDrive) -> None:
    cmd = drive.forward()
    assert cmd.left == 1.0
    assert cmd.right == 1.0


def test_backward_both_motors_negative(drive: DifferentialDrive) -> None:
    cmd = drive.backward()
    assert cmd.left == -1.0
    assert cmd.right == -1.0


def test_turn_left_opposes_motors(drive: DifferentialDrive) -> None:
    cmd = drive.turn_left()
    assert cmd.left == -1.0
    assert cmd.right == 1.0


def test_turn_right_opposes_motors(drive: DifferentialDrive) -> None:
    cmd = drive.turn_right()
    assert cmd.left == 1.0
    assert cmd.right == -1.0


def test_speed_limit_scales_command() -> None:
    backend = MockBackend()
    backend.connect()
    drive = DifferentialDrive(backend, speed_limit=0.5)
    cmd = drive.forward()
    assert cmd.left == 0.5
    assert cmd.right == 0.5
    assert backend.last_left == 0.5


def test_speed_limit_is_clamped() -> None:
    backend = MockBackend()
    backend.connect()
    drive = DifferentialDrive(backend)
    drive.speed_limit = 5.0
    assert drive.speed_limit == 1.0
    drive.speed_limit = -1.0
    assert drive.speed_limit == 0.0


def test_emergency_stop_ignores_speed_limit(drive: DifferentialDrive) -> None:
    drive.forward()
    cmd = drive.emergency_stop()
    assert cmd.left == 0.0
    assert cmd.right == 0.0
    assert drive.backend.last_left == 0.0


def test_set_motors_requires_connection() -> None:
    backend = MockBackend()
    drive = DifferentialDrive(backend)
    with pytest.raises(RuntimeError):
        drive.forward()
