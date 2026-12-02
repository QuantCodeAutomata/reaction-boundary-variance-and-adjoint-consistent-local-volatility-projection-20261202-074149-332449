"""Experiment 1: F_gamma(z) computation and asymptotic verification.

Reproduces the dimensionless spectral response function of Eq. (21) and
checks it against the low-z and high-z asymptotic limits of Eq. (22), for the
representative memory exponents gamma = 0.30, 0.55, 0.80 (Table 1 range).

Run as: python -m exp.exp1
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np

from src.config import GAMMA_DEMO_VALUES, Z_GRID_EXP1, Z_HIGH_CHECK, Z_LOW_CHECK
from src.plotting import plot_response_function
from src.response_function import F_gamma, F_high, F_low, spectral_constant

RESULTS_DIR = Path(__file__).resolve().parent.parent / "results"


def run() -> dict:
    """Compute F_gamma(z) on the configured grid and the two asymptotic checks.

    Returns a JSON-serializable summary dict and writes it, plus a plot, to
    results/.
    """
    z_grid = np.array(Z_GRID_EXP1, dtype=float)
    summary: dict = {"gamma_values": {}}

    F_numeric: dict[float, np.ndarray] = {}
    F_low_values: dict[float, float] = {}
    F_high_values: dict[float, np.ndarray] = {}

    for gamma in GAMMA_DEMO_VALUES:
        c_gamma = spectral_constant(gamma)
        f_low = F_low(gamma)
        f_numeric = np.array([F_gamma(z, gamma) for z in z_grid])
        f_high = F_high(z_grid, gamma)

        F_numeric[gamma] = f_numeric
        F_low_values[gamma] = f_low
        F_high_values[gamma] = f_high

        # Low-z check: numeric F_gamma(Z_LOW_CHECK) vs. the z-independent plateau
        f_num_low_check = F_gamma(Z_LOW_CHECK, gamma)
        low_rel_err = abs(f_num_low_check - f_low) / abs(f_low)

        # High-z check: numeric F_gamma(Z_HIGH_CHECK) vs. K_gamma^(0) z^{gamma-1}
        f_num_high_check = F_gamma(Z_HIGH_CHECK, gamma)
        f_high_check = float(F_high(Z_HIGH_CHECK, gamma))
        high_rel_err = abs(f_num_high_check - f_high_check) / abs(f_high_check)

        summary["gamma_values"][str(gamma)] = {
            "C_gamma": c_gamma,
            "F_low_plateau": f_low,
            "K_gamma_0": float(F_high(1.0, gamma)),
            "z_grid": z_grid.tolist(),
            "F_numeric": f_numeric.tolist(),
            "F_high_asymptotic": f_high.tolist(),
            "low_z_check": {
                "z": Z_LOW_CHECK,
                "F_numeric": f_num_low_check,
                "F_low_plateau": f_low,
                "relative_error": low_rel_err,
            },
            "high_z_check": {
                "z": Z_HIGH_CHECK,
                "F_numeric": f_num_high_check,
                "F_high_asymptotic": f_high_check,
                "relative_error": high_rel_err,
            },
        }

    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    with open(RESULTS_DIR / "exp1_response_function.json", "w") as f:
        json.dump(summary, f, indent=2)

    plot_response_function(
        z_grid, F_numeric, F_low_values, F_high_values,
        RESULTS_DIR / "exp1_response_function.png",
    )

    return summary


if __name__ == "__main__":
    result = run()
    for gamma, data in result["gamma_values"].items():
        low = data["low_z_check"]
        high = data["high_z_check"]
        print(
            f"gamma={gamma}: low-z rel. err={low['relative_error']:.3e}, "
            f"high-z rel. err={high['relative_error']:.3e}"
        )
