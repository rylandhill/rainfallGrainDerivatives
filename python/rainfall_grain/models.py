"""Pydantic models aligned with Parquet column names for weather / futures / panel."""

from __future__ import annotations

from datetime import date
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class WeatherObservation(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    station_id: str
    date: date
    prcp_mm: float | None = Field(
        default=None,
        description="Precipitation in mm; null if missing in source after cleaning.",
    )
    prcp_quality_flag: str | None = None
    element: str = "PRCP"
    source_row_id: str | None = None


class FuturesBar(BaseModel):
    model_config = ConfigDict(str_strip_whitespace=True)

    symbol: str
    trade_date: date
    open: float | None = None
    high: float | None = None
    low: float | None = None
    close: float | None = None
    settle: float | None = None
    volume: int | None = None
    vendor: Literal["nasdaq_datalink", "quandl", "polygon", "other"] = "nasdaq_datalink"


class AlignedPanelRow(BaseModel):
    """Row your alignment iterator should target (trading-day keyed)."""

    model_config = ConfigDict(str_strip_whitespace=True)

    date: date
    prcp_mm: float | None
    price_settle: float
    is_trading_day: bool = True
    alignment_note: str | None = None
