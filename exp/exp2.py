"""Experiment 2: liquidity-only volatility surface simulation (Figures 1-2).

Only the liquidity profile L(m) carries state dependence. Resilience z and
the effective forcing A_eff are held constant across m, in both the low-z and
high-z asymptotic response regimes of Eq. (22).

Run as: python -m exp.exp2
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from src.config import (
    A_EFF_0, ALPHA_0, A_SHORT, DELTA, GAMMA_BASELINE, L_0, L_FLOOR, L_SKEW,
    L_SMILE, M_GRID_SINGLE, TAU_ALPHA, T_GRID_SINGLE, Z_HIGH_REGIME, Z_LOW_REGIME,
)
from src.plotting import plot_surface_and_contour
from src.response_function import F_high, F_low
from src.surface import activity_clock, liquidity_profile, operational_kernel, sigma_loc

RESULTS_DIR = Path(__file__).resolve().parent.parent / "results"


def run() -> dict:
    """Compute the liquidity-only surfaces in both response regimes and save artifacts."""
    m_grid = np.array(M_GRID_SINGLE, dtype=float)
    T_grid = np.array(T_GRID_SINGLE, dtype=float)
    M, TT = np.meshgrid(m_grid, T_grid)  # shape (len(T_grid), len(m_grid))

    alpha_T = activity_clock(TT, ALPHA_0, A_SHORT, TAU_ALPHA)
    L_m = liquidity_profile(M, L_0, L_FLOOR, L_SKEW, L_SMILE)
    A_eff_m = A_EFF_0  # held constant, exp_2 methodology

    # Low-z regime (Figure 1): F_gamma(z) -> F_low(gamma), independent of z
    F_response_low = F_low(GAMMA_BASELINE)
    Xi_low = operational_kernel(A_eff_m, L_m, DELTA, GAMMA_BASELINE, F_response_low)
    sigma_low = sigma_loc(alpha_T, Xi_low)

    # High-z regime (Figure 2): F_gamma(z) -> K_gamma^(0) * z^{gamma-1}, z held constant
    F_response_high = float(F_high(Z_HIGH_REGIME, GAMMA_BASELINE))
    Xi_high = operational_kernel(A_eff_m, L_m, DELTA, GAMMA_BASELINE, F_response_high)
    sigma_high = sigma_loc(alpha_T, Xi_high)

    # Monotonic-skew checks: downside (m<0) should carry higher volatility than
    # upside (m>0) at fixed maturity, because L_skew > 0 reduces liquidity for m<0.
    mid_T_idx = len(T_grid) // 2
    low_skew_monotone = bool(np.all(np.diff(sigma_low[mid_T_idx]) <= 0))
    high_skew_monotone = bool(np.all(np.diff(sigma_high[mid_T_idx]) <= 0))

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    plot_surface_and_contour(m_grid, T_grid, sigma_low, "Liquidity-only, low-z regime (Fig. 1)",
                              RESULTS_DIR / "exp2_liquidity_only_low_z.png")
    plot_surface_and_contour(m_grid, T_grid, sigma_high, "Liquidity-only, high-z regime (Fig. 2)",
                              RESULTS_DIR / "exp2_liquidity_only_high_z.png")

    summary = {
        "gamma": GAMMA_BASELINE,
        "z_low_regime": Z_LOW_REGIME,
        "z_high_regime": Z_HIGH_REGIME,
        "F_response_low_z": F_response_low,
        "F_response_high_z": F_response_high,
        "m_grid": m_grid.tolist(),
        "T_grid": T_grid.tolist(),
        "sigma_loc_low_z": sigma_low.tolist(),
        "sigma_loc_high_z": sigma_high.tolist(),
        "low_z_min_max": [float(sigma_low.min()), float(sigma_low.max())],
        "high_z_min_max": [float(sigma_high.min()), float(sigma_high.max())],
        "low_z_downside_skew_monotone": low_skew_monotone,
        "high_z_downside_skew_monotone": high_skew_monotone,
    }
    with open(RESULTS_DIR / "exp2_liquidity_only.json", "w") as f:
        json.dump(summary, f, indent=2)
    return summary


if __name__ == "__main__":
    result = run()
    print(f"low-z sigma range: {result['low_z_min_max']}")
    print(f"high-z sigma range: {result['high_z_min_max']}")
    print(f"low-z downside skew monotone: {result['low_z_downside_skew_monotone']}")
    print(f"high-z downside skew monotone: {result['high_z_downside_skew_monotone']}")
