"""GHCN PRCP flags: missing sentinels, tenths-of-mm to mm."""

from __future__ import annotations

from pathlib import Path

import polars as pl

# GHCN daily PRCP often uses -9999 for missing (tenths of mm).
GHCN_PRCP_MISSING_TENTHS = -9999


def ghcn_csv_to_weather_frame(csv_path: Path, *, station_id: str | None = None) -> pl.DataFrame:
    """
    Read NOAA daily-summaries CSV; output columns matching WeatherObservation for Parquet.

    PRCP in file is typically tenths of mm; converted to mm. Missing → null.
    """
    df = pl.read_csv(csv_path, infer_schema_length=10_000)
    cols = {c.lower(): c for c in df.columns}
    date_col = cols.get("date") or "DATE"
    prcp_col = cols.get("prcp") or "PRCP"
    st_key = cols.get("station") or cols.get("station_id")

    if st_key is not None:
        sid_expr = pl.col(st_key).cast(pl.Utf8).alias("station_id")
    elif station_id:
        sid_expr = pl.lit(station_id).cast(pl.Utf8).alias("station_id")
    else:
        raise ValueError("CSV has no station column; pass station_id=")

    out = df.select(
        [
            sid_expr,
            pl.col(date_col).str.strptime(pl.Date, "%Y-%m-%d", strict=False).alias("date"),
            pl.col(prcp_col).alias("_prcp_tenths"),
        ]
    )

    out = out.with_columns(
        pl.when(pl.col("_prcp_tenths") == GHCN_PRCP_MISSING_TENTHS)
        .then(None)
        .otherwise(pl.col("_prcp_tenths") / 10.0)
        .alias("prcp_mm")
    ).drop("_prcp_tenths")

    out = out.with_columns(
        [
            pl.lit(None).cast(pl.Utf8).alias("prcp_quality_flag"),
            pl.lit("PRCP").alias("element"),
            pl.lit(None).cast(pl.Utf8).alias("source_row_id"),
        ]
    )
    return out.sort("date")
