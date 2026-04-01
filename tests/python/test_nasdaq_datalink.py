"""Nasdaq Data Link JSON → Polars (no network)."""

from __future__ import annotations

from datetime import date

import pytest

from rainfall_grain.ingest.futures_nasdaq_datalink import nasdaq_dataset_json_to_polars


def test_nasdaq_dataset_json_to_polars_minimal() -> None:
    raw = {
        "dataset_data": {
            "column_names": ["Date", "Open", "High", "Low", "Settle", "Volume"],
            "data": [
                ["2020-01-02", 380.0, 382.0, 379.0, 381.25, 10000],
                ["2020-01-03", 381.0, 385.0, 380.5, 384.0, 11000],
            ],
        }
    }
    df = nasdaq_dataset_json_to_polars(raw, symbol="ZC", vendor="nasdaq_datalink")
    assert df.height == 2
    assert df["trade_date"][0] == date(2020, 1, 2)
    assert df["settle"][1] == 384.0
    assert df["vendor"][0] == "nasdaq_datalink"


def test_quandl_error_raises() -> None:
    raw = {"quandl_error": {"message": "Invalid API call"}}
    with pytest.raises(RuntimeError, match="Invalid API call"):
        nasdaq_dataset_json_to_polars(raw, symbol="ZC", vendor="nasdaq_datalink")
