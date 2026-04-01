"""Create fixtures/tiny_*.parquet and expected_mc_mean.json."""

from __future__ import annotations

import argparse
import json
from datetime import date, timedelta

import numpy as np
import polars as pl

from rainfall_grain.config import FIXTURES_DIR, REPO_ROOT
from rainfall_grain.reference_mc import RainfallMcParams, estimate_floor_value


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--seed", type=int, default=42)
    args = p.parse_args(argv)

    FIXTURES_DIR.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(args.seed)

    start = date(2023, 1, 1)
    n = 500
    days = [start + timedelta(days=i) for i in range(n)]
    # Synthetic daily precip (mm): mostly dry, occasional rain
    prcp = rng.exponential(scale=2.0, size=n)
    prcp[rng.random(n) < 0.65] = 0.0
    weather = pl.DataFrame(
        {
            "station_id": ["TEST0001"] * n,
            "date": days,
            "prcp_mm": prcp.astype(float),
            "prcp_quality_flag": [None] * n,
            "element": ["PRCP"] * n,
            "source_row_id": [None] * n,
        }
    )
    wpath = FIXTURES_DIR / "tiny_weather.parquet"
    weather.write_parquet(wpath)

    # Trading days: weekdays only, subset aligned to first ~350 weekdays
    tdates = [d for d in days if d.weekday() < 5][:350]
    m = len(tdates)
    price = 600.0 + np.cumsum(rng.normal(0, 1.2, size=m))
    fut = pl.DataFrame(
        {
            "symbol": ["ZC"] * m,
            "trade_date": tdates,
            "open": price,
            "high": price + rng.random(m),
            "low": price - rng.random(m),
            "close": price,
            "settle": price,
            "volume": rng.integers(1000, 10000, size=m),
            "vendor": ["nasdaq_datalink"] * m,
        }
    )
    fpath = FIXTURES_DIR / "tiny_futures.parquet"
    fut.write_parquet(fpath)

    mc_params = RainfallMcParams(
        t_days=120,
        lambda_day=0.25,
        gamma_shape=1.2,
        gamma_scale=4.0,
        strike_mm=80.0,
        notional_per_mm=1.0,
        discount_factor=1.0,
    )
    mean, stderr = estimate_floor_value(mc_params, n_paths=50_000, seed=12345)
    golden = {
        "params": {
            "t_days": mc_params.t_days,
            "lambda_day": mc_params.lambda_day,
            "gamma_shape": mc_params.gamma_shape,
            "gamma_scale": mc_params.gamma_scale,
            "strike_mm": mc_params.strike_mm,
            "notional_per_mm": mc_params.notional_per_mm,
            "discount_factor": mc_params.discount_factor,
        },
        "n_paths": 50_000,
        "seed": 12345,
        "mean_discounted_payoff": mean,
        "stderr": stderr,
    }
    gpath = FIXTURES_DIR / "expected_mc_mean.json"
    gpath.write_text(json.dumps(golden, indent=2), encoding="utf-8")

    print(f"Wrote {wpath.relative_to(REPO_ROOT)}")
    print(f"Wrote {fpath.relative_to(REPO_ROOT)}")
    print(f"Wrote {gpath.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
