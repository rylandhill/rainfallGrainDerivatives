"""Trading-calendar helpers (not a full holiday calendar)."""

from __future__ import annotations

from datetime import date, timedelta


def is_weekday(d: date) -> bool:
    return d.weekday() < 5


def approximate_trading_days(start: date, end: date) -> list[date]:
    """All weekdays in [start, end] — use exchange calendars for production."""
    out: list[date] = []
    d = start
    while d <= end:
        if is_weekday(d):
            out.append(d)
        d += timedelta(days=1)
    return out
