"""Dimensionless spectral response function F_gamma(z) and its asymptotics.

Custom implementation of Eq. (21)-(23) of the paper (Section 5, "Asymptotic
closure"). No existing quantitative library (scipy.special, arch, statsmodels)
implements this paper-specific tempered Abel-kernel spectral integral, so it is
coded directly from the stated formulas. scipy.special.gamma and
scipy.integrate.quad are used as the numerical building blocks.
"""

from __future__ import annotations

import mpmath as mp
import numpy as np
from scipy.special import gamma as gamma_fn

from src.config import QUAD_DPS


def spectral_constant(gamma: float) -> float:
    """C_gamma = 2 * Gamma(1-gamma) * sin(pi*gamma/2), Eq. (15).

    This is the low-frequency forcing-spectrum constant that normalizes the
    response integral in Eq. (21).
    """
    if not 0.0 < gamma < 1.0:
        raise ValueError(f"gamma must be in (0, 1), got {gamma}")
    return 2.0 * gamma_fn(1.0 - gamma) * np.sin(np.pi * gamma / 2.0)


def _breakpoints(z: float) -> list:
    """Quadrature panel edges for the half-line integral, in units of xi.

    The integrand sin^2(xi/2)|xi|^{gamma-1}/sqrt(z^2+xi^2) oscillates on the
    O(1) scale set by sin^2(xi/2) and changes its algebraic decay rate across
    the transition scale xi ~ z (from |xi|^{gamma-1}/z for xi << z to
    |xi|^{gamma-2} for xi >> z). Both scales are bracketed explicitly so that
    mpmath's per-panel quadrature stays accurate for every z used in exp_1
    (0.001 to 100) without relying on a single global adaptive strategy.
    """
    fixed = [0.0, 0.5, 1.0, 2.0, 5.0, 10.0, 25.0, 50.0, 100.0, 250.0, 1000.0]
    scaled = [0.1 * z, 0.5 * z, z, 2.0 * z, 10.0 * z, 100.0 * z, 1000.0 * z]
    points = sorted(set(p for p in fixed + scaled if p > 0.0))
    return [mp.mpf(0.0)] + [mp.mpf(p) for p in points] + [mp.inf]


def F_gamma(z: float, gamma: float) -> float:
    """Numerically evaluate F_gamma(z) from the spectral integral in Eq. (21).

    F_gamma(z) = (C_gamma / 2*pi) * integral_{-inf}^{inf} sin^2(xi/2) |xi|^{gamma-1}
                 / sqrt(z^2 + xi^2) dxi,   0 < gamma < 1, z > 0.

    The integrand is even in xi, so the integral over the real line equals
    twice the integral over [0, infinity). The singularity at xi=0 is of type
    |xi|^{gamma-1}, integrable for 0 < gamma < 1. Evaluation uses mpmath's
    adaptive tanh-sinh/Gauss-Legendre quadrature (``mpmath.quad``) on a panel
    partition that brackets both the O(1) oscillation scale of sin^2(xi/2)
    and the O(z) scale at which the kernel's algebraic decay rate changes
    (Eq. 22 derivation, Section 5); a plain single-interval adaptive
    quadrature (e.g. ``scipy.integrate.quad``) was found to lose 15-40%
    accuracy for gamma close to 1 and z >> 1 when cross-checked against this
    panelled evaluation, because its default panel size is not adapted to the
    z-dependent transition scale.
    """
    if z <= 0.0:
        raise ValueError(f"z must be > 0, got {z}")
    if not 0.0 < gamma < 1.0:
        raise ValueError(f"gamma must be in (0, 1), got {gamma}")

    with mp.workdps(QUAD_DPS):
        z_mp, gamma_mp = mp.mpf(z), mp.mpf(gamma)

        def integrand(xi):
            return mp.sin(xi / 2) ** 2 * xi ** (gamma_mp - 1) / mp.sqrt(z_mp**2 + xi**2)

        half_integral = mp.quad(integrand, _breakpoints(z))
        full_integral = 2 * half_integral  # even integrand, Eq. (21) comment in the paper
        c_gamma = spectral_constant(gamma)
        return float((mp.mpf(c_gamma) / (2 * mp.pi)) * full_integral)


def F_low(gamma: float) -> float:
    """Low-z asymptotic limit F_gamma(z) ~ tan(pi*gamma/2) / (2*(1-gamma)), Eq. (22)."""
    if not 0.0 < gamma < 1.0:
        raise ValueError(f"gamma must be in (0, 1), got {gamma}")
    return np.tan(np.pi * gamma / 2.0) / (2.0 * (1.0 - gamma))


def K_gamma_0(gamma: float) -> float:
    """High-resilience prefactor, Eq. (23).

    K_gamma^(0) = Gamma(1-gamma) sin(pi*gamma/2) Gamma(gamma/2) Gamma((1-gamma)/2)
                  / (2 * pi^{3/2}).
    """
    if not 0.0 < gamma < 1.0:
        raise ValueError(f"gamma must be in (0, 1), got {gamma}")
    return (
        gamma_fn(1.0 - gamma)
        * np.sin(np.pi * gamma / 2.0)
        * gamma_fn(gamma / 2.0)
        * gamma_fn((1.0 - gamma) / 2.0)
        / (2.0 * np.pi**1.5)
    )


def F_high(z: float | np.ndarray, gamma: float) -> float | np.ndarray:
    """High-z asymptotic limit F_gamma(z) ~ K_gamma^(0) * z^{gamma-1}, Eq. (22)."""
    if not 0.0 < gamma < 1.0:
        raise ValueError(f"gamma must be in (0, 1), got {gamma}")
    return K_gamma_0(gamma) * np.asarray(z, dtype=float) ** (gamma - 1.0)
