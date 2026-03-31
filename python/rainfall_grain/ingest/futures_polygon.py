"""Fetch daily aggregates from Polygon.io and normalize toward FuturesBar."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import httpx
import polars as pl

from rainfall_grain.config import DATA_RAW, DEFAULT_FUTURES_TICKER, POLYGON_API_KEY


def _polygon_url(ticker: str, start: str, end: str) -> str:
    # start/end YYYY-MM-DD
    return f"https://api.polygon.io/v2/aggs/ticker/{ticker}/range/1/day/{start}/{end}"


def fetch_polygon_daily_bars(
    ticker: str,
    start_date: str,
    end_date: str,
    *,
    api_key: str | None = None,
    dest_dir: Path | None = None,
    timeout: float = 120.0,
) -> Path:
    """Save raw JSON response for reproducibility."""
    key = api_key or POLYGON_API_KEY
    if not key:
        raise RuntimeError("Set POLYGON_API_KEY in the environment.")

    dest_dir = dest_dir or (DATA_RAW / "polygon")
    dest_dir.mkdir(parents=True, exist_ok=True)
    safe_ticker = ticker.replace(":", "_")
    out = dest_dir / f"{safe_ticker}_{start_date}_{end_date}.json"

    params = {"adjusted": "true", "sort": "asc", "limit": 50000, "apiKey": key}
    url = _polygon_url(ticker, start_date, end_date)
    with httpx.Client(timeout=timeout) as client:
        r = client.get(url, params=params)
        r.raise_for_status()
        out.write_text(r.text, encoding="utf-8")
    return out


def polygon_bars_to_polars(raw: dict[str, Any], *, symbol: str) -> pl.DataFrame:
    """Map Polygon aggs result to futures_bar columns."""
    results = raw.get("results") or []
    rows: list[dict[str, Any]] = []
    for bar in results:
        # ms timestamp
        ts = bar.get("t")
        if ts is None:
            continue
        from datetime import UTC, datetime

        d = datetime.fromtimestamp(ts / 1000.0, tz=UTC).date()
        rows.append(
            {
                "symbol": symbol,
                "trade_date": d,
                "open": bar.get("o"),
                "high": bar.get("h"),
                "low": bar.get("l"),
                "close": bar.get("c"),
                "settle": bar.get("c"),
                "volume": bar.get("v"),
                "vendor": "polygon",
            }
        )
    return pl.DataFrame(rows)


def load_polygon_json_path(path: Path, *, symbol: str | None = None) -> pl.DataFrame:
    data = json.loads(path.read_text(encoding="utf-8"))
    sym = symbol or DEFAULT_FUTURES_TICKER
    return polygon_bars_to_polars(data, symbol=sym)
