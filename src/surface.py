"""Structural profiles and projected local-volatility surface (Eq. 24-25, 37-42).

Custom implementation of the paper's operational variance kernel and its
calendar-time projection. No portfolio/backtesting/volatility-surface library
(skfolio, pyportfolioopt, vectorbt, arch, QuantLib) implements this specific
closed-form structural kernel, so it is coded directly from the paper's
equations.
"""

from __future__ import annotations

import numpy as np


def activity_clock(T: np.ndarray | float, alpha_0: float, a_short: float, tau_alpha: float) -> np.ndarray:
    """alpha(T) = alpha_0 * (1 + a_short * exp(-T / tau_alpha)), Eq. (39)."""
    T = np.asarray(T, dtype=float)
    return alpha_0 * (1.0 + a_short * np.exp(-T / tau_alpha))


def liquidity_profile(m: np.ndarray | float, L_0: float, L_floor: float, L_skew: float, L_smile: float) -> np.ndarray:
    """L(m) = L_0 * max(L_floor, 1 + L_skew*m + L_smile*m^2), Eq. (40)."""
    m = np.asarray(m, dtype=float)
    return L_0 * np.maximum(L_floor, 1.0 + L_skew * m + L_smile * m**2)


def resilience_response_profile(m: np.ndarray | float, z_regime: float, nu_skew: float) -> np.ndarray:
    """z(m) = z_regime * exp(nu_skew * m), Eq. (41)."""
    m = np.asarray(m, dtype=float)
    return z_regime * np.exp(nu_skew * m)


def effective_forcing_profile(m: np.ndarray | float, A_eff_0: float, A_stress: float) -> np.ndarray:
    """A_eff(m) = A_eff_0 * exp(-A_stress * m), Eq. (42)."""
    m = np.asarray(m, dtype=float)
    return A_eff_0 * np.exp(-A_stress * m)


def operational_kernel(A_eff: np.ndarray, L: np.ndarray, Delta: float, gamma: float, F_response: np.ndarray) -> np.ndarray:
    """Xi = [A_eff / L^2] * Delta^{-gamma} * F_response, Eq. (24).

    ``F_response`` is the (possibly m-dependent) value of F_gamma(z(m))
    evaluated through its low-z or high-z asymptotic limit, Eq. (22).
    """
    return (A_eff / L**2) * Delta ** (-gamma) * F_response


def sigma_loc(alpha_T: np.ndarray, Xi: np.ndarray) -> np.ndarray:
    """sigma_loc(m, T) = sqrt(alpha(T) * Xi(m)), Eq. (25) and Eq. (38).

    ``alpha_T`` and ``Xi`` must already be broadcast on the (T, m) grid.
    """
    variance = alpha_T * Xi
    assert np.all(variance >= 0.0), "operational variance must be non-negative"
    return np.sqrt(variance)
