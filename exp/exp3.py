"""Experiment 3: resilience-response-only volatility surface simulation (Figures 3-4).

Only the resilience-response profile z(m) = z_regime * exp(nu_skew * m) carries
state dependence; liquidity L and effective forcing A_eff are held constant.
The low-z case is a diagnostic control (F_low is z-independent at fixed gamma),
while the high-z case lets z(m) enter directly through K_gamma^(0) z^{gamma-1}.

Run as: python -m exp.exp3
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from src.config import (
    A_EFF_0, ALPHA_0, A_SHORT, DELTA, GAMMA_BASELINE, L_0, M_GRID_SINGLE,
    NU_SKEW, TAU_ALPHA, T_GRID_SINGLE, Z_HIGH_REGIME, Z_LOW_REGIME,
)
from src.plotting import plot_surface_and_contour
from src.response_function import F_high, F_low
from src.surface import activity_clock, operational_kernel, resilience_response_profile, sigma_loc

RESULTS_DIR = Path(__file__).resolve().parent.parent / "results"


def run() -> dict:
    """Compute the resilience-only surfaces in both response regimes and save artifacts."""
    m_grid = np.array(M_GRID_SINGLE, dtype=float)
    T_grid = np.array(T_GRID_SINGLE, dtype=float)
    M, TT = np.meshgrid(m_grid, T_grid)

    alpha_T = activity_clock(TT, ALPHA_0, A_SHORT, TAU_ALPHA)
    L_m = L_0  # liquidity held constant, exp_3 methodology
    A_eff_m = A_EFF_0  # forcing held constant, exp_3 methodology

    # Low-z regime (Figure 3): F_low is z-independent at fixed gamma, so z(m)
    # variation does not generate leading-order state dependence.
    z_low_m = resilience_response_profile(M, Z_LOW_REGIME, NU_SKEW)  # computed for completeness/record only
    F_response_low = F_low(GAMMA_BASELINE)
    Xi_low = operational_kernel(A_eff_m, L_m, DELTA, GAMMA_BASELINE, F_response_low)
    sigma_low = sigma_loc(alpha_T, Xi_low)

    # High-z regime (Figure 4): z(m) enters directly through K_gamma^(0) z^{gamma-1}
    z_high_m = resilience_response_profile(M, Z_HIGH_REGIME, NU_SKEW)
    F_response_high = F_high(z_high_m, GAMMA_BASELINE)
    Xi_high = operational_kernel(A_eff_m, L_m, DELTA, GAMMA_BASELINE, F_response_high)
    sigma_high = sigma_loc(alpha_T, Xi_high)

    # Flatness check (low-z): sigma_low must be constant across m at fixed T
    # (diagnostic control, Section 9).
    low_flat_across_m = bool(np.allclose(sigma_low, sigma_low[:, [0]], rtol=1e-10))
    # Downside-skew check (high-z): sigma_high must decrease monotonically in m
    # (smaller z(m) on the downside raises the response multiplier since gamma<1).
    mid_T_idx = len(T_grid) // 2
    high_skew_monotone = bool(np.all(np.diff(sigma_high[mid_T_idx]) <= 0))

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    plot_surface_and_contour(m_grid, T_grid, sigma_low, "Resilience-only, low-z regime (Fig. 3)",
                              RESULTS_DIR / "exp3_resilience_only_low_z.png")
    plot_surface_and_contour(m_grid, T_grid, sigma_high, "Resilience-only, high-z regime (Fig. 4)",
                              RESULTS_DIR / "exp3_resilience_only_high_z.png")

    summary = {
        "gamma": GAMMA_BASELINE,
        "z_low_regime": Z_LOW_REGIME,
        "z_high_regime": Z_HIGH_REGIME,
        "m_grid": m_grid.tolist(),
        "T_grid": T_grid.tolist(),
        "z_high_of_m": z_high_m[0].tolist(),
        "sigma_loc_low_z": sigma_low.tolist(),
        "sigma_loc_high_z": sigma_high.tolist(),
        "low_z_min_max": [float(sigma_low.min()), float(sigma_low.max())],
        "high_z_min_max": [float(sigma_high.min()), float(sigma_high.max())],
        "low_z_flat_across_m": low_flat_across_m,
        "high_z_downside_skew_monotone": high_skew_monotone,
    }
    with open(RESULTS_DIR / "exp3_resilience_only.json", "w") as f:
        json.dump(summary, f, indent=2)
    return summary


if __name__ == "__main__":
    result = run()
    print(f"low-z sigma range: {result['low_z_min_max']}, flat across m: {result['low_z_flat_across_m']}")
    print(f"high-z sigma range: {result['high_z_min_max']}, downside skew monotone: {result['high_z_downside_skew_monotone']}")
