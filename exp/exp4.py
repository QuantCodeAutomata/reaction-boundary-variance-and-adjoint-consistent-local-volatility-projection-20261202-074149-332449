"""Experiment 4: combined structural volatility surface simulation (Figures 5-6).

All three structural channels act simultaneously: the inverse-square
liquidity channel L(m), the resilience-response channel z(m), and the
stylised downside-forcing profile A_eff(m).

Run as: python -m exp.exp4
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from src.config import (
    ALPHA_0, A_SHORT, A_EFF_0, A_STRESS, DELTA, GAMMA_BASELINE, L_0, L_FLOOR,
    L_SKEW, L_SMILE, M_GRID_COMBINED, NU_SKEW, TAU_ALPHA, T_GRID_COMBINED,
    Z_HIGH_REGIME, Z_LOW_REGIME,
)
from src.plotting import plot_surface_and_contour
from src.response_function import F_high, F_low
from src.surface import (
    activity_clock, effective_forcing_profile, liquidity_profile,
    operational_kernel, resilience_response_profile, sigma_loc,
)

RESULTS_DIR = Path(__file__).resolve().parent.parent / "results"


def run() -> dict:
    """Compute the combined surfaces in both response regimes and save artifacts."""
    m_grid = np.array(M_GRID_COMBINED, dtype=float)
    T_grid = np.array(T_GRID_COMBINED, dtype=float)
    M, TT = np.meshgrid(m_grid, T_grid)

    alpha_T = activity_clock(TT, ALPHA_0, A_SHORT, TAU_ALPHA)
    L_m = liquidity_profile(M, L_0, L_FLOOR, L_SKEW, L_SMILE)
    A_eff_m = effective_forcing_profile(M, A_EFF_0, A_STRESS)

    # Low-z regime (Figure 5): F_low is z-independent; state dependence comes
    # only from the liquidity and forcing channels.
    F_response_low = F_low(GAMMA_BASELINE)
    Xi_low = operational_kernel(A_eff_m, L_m, DELTA, GAMMA_BASELINE, F_response_low)
    sigma_low = sigma_loc(alpha_T, Xi_low)

    # High-z regime (Figure 6): all three channels contribute; the forcing and
    # resilience sensitivities combine through A_stress + (1-gamma)*nu_skew
    # (Section 9), since exp(-A_stress*m) * [exp(nu_skew*m)]^{gamma-1}
    # = exp(-(A_stress + (1-gamma)*nu_skew) * m).
    z_high_m = resilience_response_profile(M, Z_HIGH_REGIME, NU_SKEW)
    F_response_high = F_high(z_high_m, GAMMA_BASELINE)
    Xi_high = operational_kernel(A_eff_m, L_m, DELTA, GAMMA_BASELINE, F_response_high)
    sigma_high = sigma_loc(alpha_T, Xi_high)

    combined_exponent = A_STRESS + (1.0 - GAMMA_BASELINE) * NU_SKEW

    mid_T_idx = len(T_grid) // 2
    low_skew_monotone = bool(np.all(np.diff(sigma_low[mid_T_idx]) <= 0))
    high_skew_monotone = bool(np.all(np.diff(sigma_high[mid_T_idx]) <= 0))
    # The combined high-z case should show the strongest downside asymmetry
    # (largest sigma(m=-0.3)/sigma(m=+0.3) ratio) of exp_2/exp_3/exp_4 (Section 9).
    high_z_asymmetry_ratio = float(sigma_high[mid_T_idx, 0] / sigma_high[mid_T_idx, -1])

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    plot_surface_and_contour(m_grid, T_grid, sigma_low, "Combined structural, low-z regime (Fig. 5)",
                              RESULTS_DIR / "exp4_combined_low_z.png")
    plot_surface_and_contour(m_grid, T_grid, sigma_high, "Combined structural, high-z regime (Fig. 6)",
                              RESULTS_DIR / "exp4_combined_high_z.png")

    summary = {
        "gamma": GAMMA_BASELINE,
        "A_stress": A_STRESS,
        "nu_skew": NU_SKEW,
        "combined_exponent_A_stress_plus_1_minus_gamma_nu_skew": combined_exponent,
        "m_grid": m_grid.tolist(),
        "T_grid": T_grid.tolist(),
        "sigma_loc_low_z": sigma_low.tolist(),
        "sigma_loc_high_z": sigma_high.tolist(),
        "low_z_min_max": [float(sigma_low.min()), float(sigma_low.max())],
        "high_z_min_max": [float(sigma_high.min()), float(sigma_high.max())],
        "low_z_downside_skew_monotone": low_skew_monotone,
        "high_z_downside_skew_monotone": high_skew_monotone,
        "high_z_downside_asymmetry_ratio": high_z_asymmetry_ratio,
    }
    with open(RESULTS_DIR / "exp4_combined.json", "w") as f:
        json.dump(summary, f, indent=2)
    return summary


if __name__ == "__main__":
    result = run()
    print(f"low-z sigma range: {result['low_z_min_max']}")
    print(f"high-z sigma range: {result['high_z_min_max']}")
    print(f"combined exponent A_stress + (1-gamma)*nu_skew = "
          f"{result['combined_exponent_A_stress_plus_1_minus_gamma_nu_skew']:.4f}")
    print(f"high-z downside asymmetry ratio: {result['high_z_downside_asymmetry_ratio']:.4f}")
