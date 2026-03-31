"""Single-thread reference Monte Carlo: compound Poisson–Gamma rainfall + floor payoff."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class RainfallMcParams:
    """T days, Poisson rate lambda_day, Gamma(shape, scale) depths on wet days."""

    t_days: int
    lambda_day: float
    gamma_shape: float
    gamma_scale: float
    strike_mm: float
    notional_per_mm: float = 1.0
    discount_factor: float = 1.0


def simulate_total_rainfall_mm(
    rng: np.random.Generator,
    *,
    t_days: int,
    lambda_day: float,
    gamma_shape: float,
    gamma_scale: float,
) -> float:
    """N ~ Poisson(lambda_day * T); each wet depth ~ Gamma(shape, scale); return sum."""
    lam = lambda_day * t_days
    n = rng.poisson(lam)
    if n == 0:
        return 0.0
    depths = rng.gamma(shape=gamma_shape, scale=gamma_scale, size=n)
    return float(depths.sum())


def rainfall_floor_payoff_mm(total_mm: float, strike_mm: float, notional_per_mm: float) -> float:
    return notional_per_mm * max(strike_mm - total_mm, 0.0)


def estimate_floor_value(
    params: RainfallMcParams,
    *,
    n_paths: int,
    seed: int,
) -> tuple[float, float]:
    """
    Return (mean_discounted_payoff, stderr_of_mean).
    Payoff = notional * max(K - X, 0) * discount_factor.
    """
    rng = np.random.default_rng(seed)
    pays = np.empty(n_paths, dtype=np.float64)
    for i in range(n_paths):
        x = simulate_total_rainfall_mm(
            rng,
            t_days=params.t_days,
            lambda_day=params.lambda_day,
            gamma_shape=params.gamma_shape,
            gamma_scale=params.gamma_scale,
        )
        pays[i] = rainfall_floor_payoff_mm(x, params.strike_mm, params.notional_per_mm)
    pays *= params.discount_factor
    mean = float(pays.mean())
    stderr = float(pays.std(ddof=1) / np.sqrt(n_paths)) if n_paths > 1 else 0.0
    return mean, stderr
