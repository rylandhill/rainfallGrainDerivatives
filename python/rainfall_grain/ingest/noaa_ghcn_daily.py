"""Download GHCN-Daily style summaries via NOAA NCEI Data Service API (CSV)."""

from __future__ import annotations

from pathlib import Path

import httpx

from rainfall_grain.config import DATA_RAW, NOAA_CDO_TOKEN

NOAA_DATA_SERVICE = "https://www.ncei.noaa.gov/access/services/data/v1"


def fetch_ghcn_daily_csv(
    station_id: str,
    start_date: str,
    end_date: str,
    *,
    dest_dir: Path | None = None,
    timeout: float = 120.0,
) -> Path:
    """
    Fetch daily-summaries for one station; saves raw CSV under data/raw/ghcn/.

    PRCP is in tenths of mm in GHCN; cleaning converts to mm.

    Optional NOAA_CDO_TOKEN env improves rate limits (header token).
    """
    dest_dir = dest_dir or (DATA_RAW / "ghcn")
    dest_dir.mkdir(parents=True, exist_ok=True)
    out = dest_dir / f"{station_id}_{start_date}_{end_date}.csv"

    params = {
        "dataset": "daily-summaries",
        "stations": station_id,
        "startDate": start_date,
        "endDate": end_date,
        "dataTypes": "PRCP",
        "format": "csv",
        "includeAttributes": "false",
        "units": "metric",
    }
    if NOAA_CDO_TOKEN:
        params["token"] = NOAA_CDO_TOKEN

    with httpx.Client(timeout=timeout) as client:
        r = client.get(NOAA_DATA_SERVICE, params=params)
        r.raise_for_status()
        out.write_bytes(r.content)
    return out
