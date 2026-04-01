"""Environment-driven configuration (API keys, symbols, paths)."""

from __future__ import annotations

import os
from pathlib import Path

from dotenv import load_dotenv

REPO_ROOT = Path(__file__).resolve().parents[2]
# Repo-root `.env` (gitignored). Shell exports still override (override=False).
load_dotenv(REPO_ROOT / ".env")
DATA_RAW = Path(os.environ.get("RAINFALL_DATA_RAW", REPO_ROOT / "data" / "raw"))
DATA_PROCESSED = Path(os.environ.get("RAINFALL_DATA_PROCESSED", REPO_ROOT / "data" / "processed"))
FIXTURES_DIR = Path(os.environ.get("RAINFALL_FIXTURES", REPO_ROOT / "fixtures"))

NOAA_CDO_TOKEN = os.environ.get("NOAA_CDO_TOKEN", "").strip() or None

# Nasdaq Data Link (Quandl API v3). QUANDL_API_KEY is accepted as an alias.
NASDAQ_DATA_LINK_API_KEY = (
    os.environ.get("NASDAQ_DATA_LINK_API_KEY", "").strip()
    or os.environ.get("QUANDL_API_KEY", "").strip()
    or None
)

# CHRIS continuous futures, e.g. CME_ZC1 = CBOT Corn #1 (see Nasdaq Data Link catalog).
NASDAQ_DATALINK_DATABASE = os.environ.get("NASDAQ_DATALINK_DATABASE", "CHRIS").strip()
NASDAQ_DATALINK_CODE = os.environ.get("NASDAQ_DATALINK_CODE", "CME_ZC1").strip()

# Stored in `FuturesBar.symbol` (short label for your panel).
NASDAQ_DATALINK_SYMBOL = os.environ.get("FUTURES_SYMBOL", "ZC").strip() or "ZC"
NASDAQ_DATALINK_VENDOR = "nasdaq_datalink"

# GHCN station example (Chicago Midway); override for your study region.
DEFAULT_GHCN_STATION = os.environ.get("GHCN_STATION_ID", "USW00014819")
