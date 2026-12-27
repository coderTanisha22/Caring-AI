from datetime import datetime, timedelta, timezone

import pytest

from app.services.anamoly import detect_anomalies, detect_anomaly
from app.services.behaviour import get_expected_activity

MORNING, DAYTIME, EVENING, NIGHT = 8, 14, 20, 2


def make_events(hour, baseline, recent, event_type="movement"):
    """One event every 5 seconds: the baseline levels, then the recent ones.

    Detection treats the last 45 seconds as recent, so pass exactly 10 recent levels.
    """
    levels = [*baseline, *recent]
    end = datetime(2026, 1, 15, hour, 30, tzinfo=timezone.utc)
    return [
        {
            "timestamp": (end - timedelta(seconds=5 * (len(levels) - 1 - index))).isoformat(),
            "activity_level": level,
            "event_type": event_type,
        }
        for index, level in enumerate(levels)
    ]


def types(events):
    return [anomaly["anomaly_type"] for anomaly in detect_anomalies(events)]


def test_no_events_means_no_anomaly():
    assert detect_anomalies([]) == []
    assert detect_anomaly([]) is None


def test_steady_activity_is_normal():
    assert types(make_events(DAYTIME, [40] * 10, [40] * 10)) == []


def test_prolonged_inactivity():
    anomaly = detect_anomaly(make_events(DAYTIME, [40] * 10, [2] * 10))
    assert anomaly["anomaly_type"] == "prolonged_inactivity"
    assert anomaly["activity_level"] == 2
    assert anomaly["baseline_activity_level"] == 40
    assert anomaly["deviation_from_baseline"] == -38


def test_low_activity_at_night_is_normal():
    assert types(make_events(NIGHT, [3] * 10, [3] * 10)) == []


@pytest.mark.parametrize("recent, expected", [(18, True), (19, False)])
def test_activity_drop_threshold(recent, expected):
    """A drop counts from 45% of the baseline downwards"""
    found = types(make_events(DAYTIME, [40] * 10, [recent] * 10))
    assert ("activity_pattern_deviation" in found) is expected


@pytest.mark.parametrize("recent, expected", [(72, True), (71, False)])
def test_activity_spike_threshold(recent, expected):
    """A spike counts from 1.8 times the baseline upwards"""
    found = types(make_events(DAYTIME, [40] * 10, [recent] * 10))
    assert ("activity_pattern_deviation" in found) is expected


def test_activity_variability():
    assert types(make_events(DAYTIME, [40] * 10, [10, 70] * 5)) == ["activity_variability"]


@pytest.mark.parametrize("hour", [MORNING, EVENING])
def test_missing_routine(hour):
    assert "missing_routine_event" in types(make_events(hour, [10] * 10, [10] * 10))


def test_routine_event_clears_missing_routine():
    events = make_events(MORNING, [10] * 10, [10] * 10, event_type="routine_event")
    assert "missing_routine_event" not in types(events)


def test_no_routine_is_expected_in_the_daytime():
    assert "missing_routine_event" not in types(make_events(DAYTIME, [10] * 10, [10] * 10))


def test_event_order_does_not_matter():
    events = make_events(DAYTIME, [40] * 10, [2] * 10)
    assert detect_anomalies(events[::-1]) == detect_anomalies(events)


@pytest.mark.parametrize(
    "hour, period",
    [(5, "night"), (6, "morning"), (10, "daytime"), (18, "evening"), (21, "evening"), (22, "night")],
)
def test_period_boundaries(hour, period):
    assert get_expected_activity(datetime(2026, 1, 15, hour))["period"] == period
