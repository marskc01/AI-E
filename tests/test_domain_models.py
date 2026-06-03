import pytest

from ai_e.domain import TimeRange


def test_time_range_duration() -> None:
    time_range = TimeRange(start_seconds=12.5, end_seconds=20.0)

    assert time_range.duration_seconds == 7.5


def test_time_range_rejects_negative_start() -> None:
    with pytest.raises(ValueError, match="start_seconds"):
        TimeRange(start_seconds=-1.0, end_seconds=2.0)


def test_time_range_rejects_inverted_range() -> None:
    with pytest.raises(ValueError, match="end_seconds"):
        TimeRange(start_seconds=5.0, end_seconds=4.0)
