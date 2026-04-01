"""Fetch daily futures from Nasdaq Data Link (Quandl API v3), e.g. CHRIS continuous series."""

from __future__ import annotations

import json
from datetime import date
from pathlib import Path
from typing import Any

import httpx
import polars as pl

from rainfall_grain.config import (
    DATA_RAW,
    NASDAQ_DATA_LINK_API_KEY,
    NASDAQ_DATALINK_CODE,
    NASDAQ_DATALINK_DATABASE,
    NASDAQ_DATALINK_VENDOR,
    NASDAQ_DATALINK_SYMBOL,
)

NASDAQ_DATA_V3 = "https://data.nasdaq.com/api/v3/datasets"


def _dataset_data_url(database: str, code: str) -> str:
    return f"{NASDAQ_DATA_V3}/{database}/{code}/data.json"


def _col_index(column_names: list[str], *candidates: str) -> int | None:
    lower = [c.lower().strip() for c in column_names]
    for cand in candidates:
        key = cand.lower()
        if key in lower:
            return lower.index(key)
    return None


def _parse_row_date(val: Any) -> date | None:
    if val is None:
        return None
    if isinstance(val, date):
        return val
    s = str(val).strip()
    if not s:
        return None
    # "YYYY-MM-DD" or ISO datetime
    return date.fromisoformat(s[:10])


def nasdaq_dataset_json_to_polars(raw: dict[str, Any], *, symbol: str, vendor: str) -> pl.DataFrame:
    """Map Nasdaq Data Link `dataset_data` payload to futures_bar columns."""
    err = raw.get("quandl_error")
    if err:
        msg = err.get("message", err) if isinstance(err, dict) else err
        raise RuntimeError(f"Nasdaq Data Link API error: {msg}")

    dd = raw.get("dataset_data") or raw.get("dataset")  # v3 uses dataset_data
    if not isinstance(dd, dict):
        raise RuntimeError("Unexpected JSON: missing dataset_data")

    names = dd.get("column_names") or []
    if not names:
        return pl.DataFrame(
            schema={
                "symbol": pl.Utf8,
                "trade_date": pl.Date,
                "open": pl.Float64,
                "high": pl.Float64,
                "low": pl.Float64,
                "close": pl.Float64,
                "settle": pl.Float64,
                "volume": pl.Int64,
                "vendor": pl.Utf8,
            }
        )

    rows_in = dd.get("data") or []
    ix_date = _col_index(names, "date")
    if ix_date is None:
        raise RuntimeError(f"No Date column in dataset; columns={names!r}")

    ix_open = _col_index(names, "open")
    ix_high = _col_index(names, "high")
    ix_low = _col_index(names, "low")
    ix_settle = _col_index(names, "settle", "last")
    ix_close = _col_index(names, "close")
    ix_vol = _col_index(names, "volume", "vol")

    out_rows: list[dict[str, Any]] = []
    for row in rows_in:
        if not isinstance(row, (list, tuple)) or ix_date >= len(row):
            continue
        td = _parse_row_date(row[ix_date])
        if td is None:
            continue

        def _f(idx: int | None) -> float | None:
            if idx is None or idx >= len(row):
                return None
            v = row[idx]
            if v is None or v == "":
                return None
            return float(v)

        def _i(idx: int | None) -> int | None:
            if idx is None or idx >= len(row):
                return None
            v = row[idx]
            if v is None or v == "":
                return None
            return int(float(v))

        o = _f(ix_open)
        h = _f(ix_high)
        lo = _f(ix_low)
        se = _f(ix_settle)
        cl = _f(ix_close)
        if se is None and cl is not None:
            se = cl
        if cl is None and se is not None:
            cl = se
        vol = _i(ix_vol)

        out_rows.append(
            {
                "symbol": symbol,
                "trade_date": td,
                "open": o,
                "high": h,
                "low": lo,
                "close": cl,
                "settle": se,
                "volume": vol,
                "vendor": vendor,
            }
        )

    return pl.DataFrame(out_rows)


def fetch_nasdaq_datalink_dataset(
    database: str,
    dataset_code: str,
    start_date: str,
    end_date: str,
    *,
    api_key: str | None = None,
    dest_dir: Path | None = None,
    timeout: float = 120.0,
) -> Path:
    """Download raw JSON for one dataset and date range (reproducible research)."""
    key = api_key or NASDAQ_DATA_LINK_API_KEY
    if not key:
        raise RuntimeError(
            "Set NASDAQ_DATA_LINK_API_KEY (or QUANDL_API_KEY) in the environment."
        )

    dest_dir = dest_dir or (DATA_RAW / "nasdaq_datalink")
    dest_dir.mkdir(parents=True, exist_ok=True)
    safe = f"{database}_{dataset_code}".replace("/", "_")
    out = dest_dir / f"{safe}_{start_date}_{end_date}.json"

    url = _dataset_data_url(database, dataset_code)
    params: dict[str, str | int] = {
        "api_key": key,
        "start_date": start_date,
        "end_date": end_date,
        "order": "asc",
    }
    with httpx.Client(timeout=timeout) as client:
        r = client.get(url, params=params)
        r.raise_for_status()
        out.write_text(r.text, encoding="utf-8")
    return out


def load_nasdaq_datalink_json_path(
    path: Path,
    *,
    symbol: str | None = None,
    vendor: str | None = None,
) -> pl.DataFrame:
    data = json.loads(path.read_text(encoding="utf-8"))
    sym = symbol or NASDAQ_DATALINK_SYMBOL
    ven = vendor or NASDAQ_DATALINK_VENDOR
    return nasdaq_dataset_json_to_polars(data, symbol=sym, vendor=ven)


def fetch_default_daily_bars(
    start_date: str,
    end_date: str,
    *,
    database: str | None = None,
    dataset_code: str | None = None,
    dest_dir: Path | None = None,
) -> Path:
    """Fetch CHRIS (or configured) continuous futures using repo env defaults."""
    db = database or NASDAQ_DATALINK_DATABASE
    code = dataset_code or NASDAQ_DATALINK_CODE
    return fetch_nasdaq_datalink_dataset(db, code, start_date, end_date, dest_dir=dest_dir)
