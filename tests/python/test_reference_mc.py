"""Reference MC matches golden fixture within tolerance."""

from __future__ import annotations

import json

import pytest
from rainfall_grain.config import FIXTURES_DIR
from rainfall_grain.reference_mc import RainfallMcParams, estimate_floor_value


@pytest.fixture(scope="module")
def golden() -> dict:
    path = FIXTURES_DIR / "expected_mc_mean.json"
    if not path.exists():
        pytest.skip(f"Run generate_fixtures first: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def test_golden_mean_matches(golden: dict) -> None:
    p = RainfallMcParams(**{k: golden["params"][k] for k in RainfallMcParams.__dataclass_fields__})
    mean, _ = estimate_floor_value(p, n_paths=golden["n_paths"], seed=golden["seed"])
    expected = golden["mean_discounted_payoff"]
    tol = 3.0 * golden.get("stderr", 0.01)
    assert abs(mean - expected) < max(tol, 1e-6)


def test_payoff_piecewise() -> None:
    from rainfall_grain.reference_mc import rainfall_floor_payoff_mm

    assert rainfall_floor_payoff_mm(50.0, 100.0, 1.0) == pytest.approx(50.0)
    assert rainfall_floor_payoff_mm(150.0, 100.0, 2.0) == pytest.approx(0.0)
