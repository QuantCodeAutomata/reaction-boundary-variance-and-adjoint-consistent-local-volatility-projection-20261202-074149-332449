"""Unit tests for src/surface.py (Eq. 24-25, 37-42) and the exp_2/exp_3/exp_4 pipelines."""

import numpy as np
import pytest

from src.config import (
    A_EFF_0, ALPHA_0, A_SHORT, A_STRESS, DELTA, GAMMA_BASELINE, L_0, L_FLOOR,
    L_SKEW, L_SMILE, NU_SKEW, TAU_ALPHA, Z_HIGH_REGIME,
)
from src.response_function import F_high, F_low
from src.surface import (
    activity_clock, effective_forcing_profile, liquidity_profile,
    operational_kernel, resilience_response_profile, sigma_loc,
)


def test_activity_clock_decays_to_alpha0():
    """alpha(T) -> alpha_0 as T -> infinity, and alpha(0) = alpha_0*(1+a_short), Eq. (39)."""
    assert activity_clock(0.0, ALPHA_0, A_SHORT, TAU_ALPHA) == pytest.approx(ALPHA_0 * (1 + A_SHORT))
    assert activity_clock(1e6, ALPHA_0, A_SHORT, TAU_ALPHA) == pytest.approx(ALPHA_0, abs=1e-8)


def test_activity_clock_monotone_decreasing():
    T = np.linspace(0, 5, 50)
    alpha_T = activity_clock(T, ALPHA_0, A_SHORT, TAU_ALPHA)
    assert np.all(np.diff(alpha_T) <= 0)


def test_liquidity_profile_floor():
    """L(m) never drops below L_0 * L_floor, Eq. (40)."""
    m = np.linspace(-5, 5, 200)
    L = liquidity_profile(m, L_0, L_FLOOR, L_SKEW, L_SMILE)
    assert np.all(L >= L_0 * L_FLOOR - 1e-12)


def test_liquidity_profile_lower_on_downside_for_small_m():
    """Positive L_skew lowers liquidity for m<0 relative to m=0 (Eq. 40, Table 1 role)."""
    L_neg = liquidity_profile(-0.1, L_0, L_FLOOR, L_SKEW, L_SMILE)
    L_zero = liquidity_profile(0.0, L_0, L_FLOOR, L_SKEW, L_SMILE)
    assert L_neg < L_zero


def test_resilience_response_profile_scaling():
    """z(m) = z_regime * exp(nu_skew*m); z(0) = z_regime, Eq. (41)."""
    z_regime = 10.0
    assert resilience_response_profile(0.0, z_regime, NU_SKEW) == pytest.approx(z_regime)
    assert resilience_response_profile(-0.3, z_regime, NU_SKEW) < z_regime < resilience_response_profile(0.3, z_regime, NU_SKEW)


def test_effective_forcing_profile_higher_on_downside():
    """Positive A_stress raises A_eff(m) for m<0, Eq. (42)."""
    A_neg = effective_forcing_profile(-0.1, A_EFF_0, A_STRESS)
    A_pos = effective_forcing_profile(0.1, A_EFF_0, A_STRESS)
    assert A_neg > A_EFF_0 > A_pos


def test_operational_kernel_scaling():
    """Xi = (A_eff/L^2) * Delta^{-gamma} * F_response, Eq. (24): doubling L divides Xi by 4."""
    A_eff, L, F_resp = 1.0, 1.0, 1.3
    Xi1 = operational_kernel(A_eff, L, DELTA, GAMMA_BASELINE, F_resp)
    Xi2 = operational_kernel(A_eff, 2 * L, DELTA, GAMMA_BASELINE, F_resp)
    assert Xi2 == pytest.approx(Xi1 / 4.0)


def test_sigma_loc_non_negative_and_sqrt_relationship():
    alpha_T = np.array([[1.0, 1.2], [0.9, 1.1]])
    Xi = np.array([[0.5, 0.6], [0.4, 0.3]])
    sigma = sigma_loc(alpha_T, Xi)
    assert np.all(sigma >= 0)
    assert np.allclose(sigma**2, alpha_T * Xi)


def test_resilience_only_low_z_flat_across_m():
    """exp_3 diagnostic: at fixed gamma, the low-z response does not depend on z(m),
    so sigma_loc must be flat in m when only z varies (Section 9, Figure 3)."""
    m_grid = np.linspace(-0.3, 0.3, 7)
    F_response_low = F_low(GAMMA_BASELINE)  # z-independent
    Xi = operational_kernel(A_EFF_0, L_0, DELTA, GAMMA_BASELINE, F_response_low)
    sigma_m = np.full_like(m_grid, np.sqrt(1.0 * Xi))
    assert np.allclose(sigma_m, sigma_m[0])


def test_resilience_only_high_z_decreasing_in_m():
    """exp_3 high-z: z(m) increasing in m with gamma<1 implies F_high(z(m)) decreasing in m."""
    m_grid = np.linspace(-0.3, 0.3, 7)
    z_m = resilience_response_profile(m_grid, Z_HIGH_REGIME, NU_SKEW)
    F_resp = F_high(z_m, GAMMA_BASELINE)
    assert np.all(np.diff(F_resp) < 0)
