"""Write processed Parquet (unjoined weather + futures) for C++ or your aligner."""

from __future__ import annotations

import argparse
from pathlib import Path

import polars as pl

from rainfall_grain.clean.ghcn_flags import ghcn_csv_to_weather_frame
from rainfall_grain.config import DATA_PROCESSED, NASDAQ_DATALINK_SYMBOL
from rainfall_grain.ingest.futures_nasdaq_datalink import load_nasdaq_datalink_json_path


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--ghcn-csv", type=Path, required=True)
    p.add_argument(
        "--futures-json",
        type=Path,
        required=True,
        help="Raw JSON from Nasdaq Data Link dataset (see fetch_all).",
    )
    p.add_argument("--station-id", type=str, default=None)
    p.add_argument("--out-dir", type=Path, default=DATA_PROCESSED)
    args = p.parse_args(argv)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    weather = ghcn_csv_to_weather_frame(args.ghcn_csv, station_id=args.station_id)
    weather_path = args.out_dir / "weather_observation.parquet"
    weather.write_parquet(weather_path)

    fut = load_nasdaq_datalink_json_path(args.futures_json, symbol=NASDAQ_DATALINK_SYMBOL)
    fut = fut.with_columns(pl.col("trade_date").cast(pl.Date))
    fut_path = args.out_dir / "futures_bar.parquet"
    fut.write_parquet(fut_path)

    print(weather_path)
    print(fut_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
