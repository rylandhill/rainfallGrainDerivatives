"""Wet-day histogram, Gamma QQ-style plot, season-total histogram (needs scipy/matplotlib)."""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import polars as pl

from rainfall_grain.config import FIXTURES_DIR, REPO_ROOT

OUTPUT_DIR = Path(__file__).resolve().parents[2] / "output"


def main(argv: list[str] | None = None) -> int:
    import matplotlib.pyplot as plt
    from scipy import stats

    p = argparse.ArgumentParser()
    p.add_argument("--fixtures", action="store_true", help="Use fixtures/tiny_weather.parquet")
    p.add_argument("--parquet", type=Path, default=None)
    p.add_argument("--out-dir", type=Path, default=OUTPUT_DIR)
    args = p.parse_args(argv)

    path = args.parquet
    if args.fixtures or path is None:
        path = FIXTURES_DIR / "tiny_weather.parquet"
    if not path.exists():
        raise SystemExit(f"Missing {path}; run python -m rainfall_grain.scripts.generate_fixtures")

    args.out_dir.mkdir(parents=True, exist_ok=True)
    df = pl.read_parquet(path)
    prcp = df["prcp_mm"].drop_nulls().to_numpy()
    wet = prcp[prcp > 0]

    fig, axes = plt.subplots(1, 3, figsize=(12, 3.5))

    axes[0].hist(prcp, bins=40, color="steelblue", alpha=0.85)
    axes[0].set_title("Daily PRCP (all days)")
    axes[0].set_xlabel("mm")

    if len(wet) > 5:
        shape, loc, scale = stats.gamma.fit(wet, floc=0)
        axes[1].hist(
            wet, bins=30, density=True, color="seagreen", alpha=0.75, label="data"
        )
        xs = np.linspace(wet.min(), np.percentile(wet, 99), 200)
        pdf = stats.gamma.pdf(xs, shape, loc=loc, scale=scale)
        axes[1].plot(xs, pdf, "k-", lw=2, label="gamma fit")
        axes[1].legend(fontsize=8)
    axes[1].set_title("Wet days (>0 mm)")
    axes[1].set_xlabel("mm")

    # Rolling 120-day sums along calendar order
    order = df.sort("date")
    arr = order["prcp_mm"].fill_null(0.0).to_numpy()
    window = 120
    if len(arr) >= window:
        totals = np.convolve(arr, np.ones(window), mode="valid")
        axes[2].hist(totals, bins=30, color="coral", alpha=0.85)
        axes[2].set_title(f"{window}-day rolling totals")
        axes[2].set_xlabel("mm")
    else:
        axes[2].text(0.5, 0.5, "Need >=120 days", ha="center", va="center")

    fig.tight_layout()
    out_png = args.out_dir / "eda_rainfall.png"
    fig.savefig(out_png, dpi=150)
    print(f"Wrote {out_png.relative_to(REPO_ROOT)}")
    plt.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
