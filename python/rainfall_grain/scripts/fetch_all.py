"""Fetch GHCN daily + Nasdaq Data Link futures into data/raw/."""

from __future__ import annotations

import argparse

from rainfall_grain.config import (
    DATA_RAW,
    DEFAULT_GHCN_STATION,
    NASDAQ_DATALINK_CODE,
    NASDAQ_DATALINK_DATABASE,
)
from rainfall_grain.ingest.futures_nasdaq_datalink import fetch_default_daily_bars
from rainfall_grain.ingest.noaa_ghcn_daily import fetch_ghcn_daily_csv


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Download raw weather + futures data.")
    p.add_argument("--station", default=DEFAULT_GHCN_STATION)
    p.add_argument("--database", default=NASDAQ_DATALINK_DATABASE, help="Nasdaq Data Link DB")
    p.add_argument("--code", default=NASDAQ_DATALINK_CODE, help="Dataset code, e.g. CME_ZC1")
    p.add_argument("--start", required=True, help="YYYY-MM-DD")
    p.add_argument("--end", required=True, help="YYYY-MM-DD")
    args = p.parse_args(argv)

    DATA_RAW.mkdir(parents=True, exist_ok=True)
    w = fetch_ghcn_daily_csv(args.station, args.start, args.end)
    print(f"Weather raw: {w}")

    f = fetch_default_daily_bars(args.start, args.end, database=args.database, dataset_code=args.code)
    print(f"Futures raw: {f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
