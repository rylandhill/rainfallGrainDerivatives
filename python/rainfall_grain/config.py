"""Environment-driven configuration (API keys, symbols, paths)."""

from __future__ import annotations

import os
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DATA_RAW = Path(os.environ.get("RAINFALL_DATA_RAW", REPO_ROOT / "data" / "raw"))
DATA_PROCESSED = Path(os.environ.get("RAINFALL_DATA_PROCESSED", REPO_ROOT / "data" / "processed"))
FIXTURES_DIR = Path(os.environ.get("RAINFALL_FIXTURES", REPO_ROOT / "fixtures"))

NOAA_CDO_TOKEN = os.environ.get("NOAA_CDO_TOKEN", "").strip() or None
POLYGON_API_KEY = os.environ.get("POLYGON_API_KEY", "").strip() or None
FUTURES_VENDOR = os.environ.get("FUTURES_VENDOR", "polygon").lower()

# GHCN station example (Chicago Midway); override for your study region.
DEFAULT_GHCN_STATION = os.environ.get("GHCN_STATION_ID", "USW00014819")

# Polygon ticker for front corn (example); adjust to your continuous contract symbol.
DEFAULT_FUTURES_TICKER = os.environ.get("FUTURES_TICKER", "C:ZC1!")
