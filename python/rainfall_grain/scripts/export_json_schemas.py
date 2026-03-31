"""Emit JSON Schema files into schemas/."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from rainfall_grain.config import REPO_ROOT
from rainfall_grain.models import AlignedPanelRow, FuturesBar, WeatherObservation


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--out-dir", type=Path, default=REPO_ROOT / "schemas")
    args = p.parse_args(argv)
    args.out_dir.mkdir(parents=True, exist_ok=True)

    models = [
        ("weather_observation", WeatherObservation),
        ("futures_bar", FuturesBar),
        ("aligned_panel", AlignedPanelRow),
    ]
    for name, cls in models:
        path = args.out_dir / f"{name}.schema.json"
        path.write_text(json.dumps(cls.model_json_schema(), indent=2), encoding="utf-8")
        print(path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
