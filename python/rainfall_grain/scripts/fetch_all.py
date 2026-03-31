"""Fetch GHCN daily + Polygon futures into data/raw/."""

from __future__ import annotations

import argparse
import sys

from rainfall_grain.config import (
    DATA_RAW,
    DEFAULT_FUTURES_TICKER,
    DEFAULT_GHCN_STATION,
    FUTURES_VENDOR,
)
from rainfall_grain.ingest.futures_polygon import fetch_polygon_daily_bars
from rainfall_grain.ingest.noaa_ghcn_daily import fetch_ghcn_daily_csv


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Download raw weather + futures data.")
    p.add_argument("--station", default=DEFAULT_GHCN_STATION)
    p.add_argument("--ticker", default=DEFAULT_FUTURES_TICKER)
    p.add_argument("--start", required=True, help="YYYY-MM-DD")
    p.add_argument("--end", required=True, help="YYYY-MM-DD")
    args = p.parse_args(argv)

    DATA_RAW.mkdir(parents=True, exist_ok=True)
    w = fetch_ghcn_daily_csv(args.station, args.start, args.end)
    print(f"Weather raw: {w}")

    if FUTURES_VENDOR == "polygon":
        f = fetch_polygon_daily_bars(args.ticker, args.start, args.end)
        print(f"Futures raw: {f}")
    else:
        msg = f"FUTURES_VENDOR={FUTURES_VENDOR!r}: only polygon fetch implemented."
        print(msg, file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
