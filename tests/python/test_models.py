from __future__ import annotations

from datetime import date

import pytest
from rainfall_grain.models import AlignedPanelRow, FuturesBar, WeatherObservation


def test_weather_roundtrip() -> None:
    w = WeatherObservation(station_id="X", date=date(2020, 1, 2), prcp_mm=1.2)
    d = w.model_dump(mode="json")
    assert WeatherObservation.model_validate(d).prcp_mm == pytest.approx(1.2)


def test_futures_bar() -> None:
    b = FuturesBar(symbol="ZC", trade_date=date(2020, 1, 3), settle=450.0, vendor="nasdaq_datalink")
    assert b.vendor == "nasdaq_datalink"


def test_aligned_panel() -> None:
    r = AlignedPanelRow(date=date(2020, 1, 6), prcp_mm=0.0, price_settle=451.0)
    assert r.is_trading_day is True
