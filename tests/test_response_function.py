"""Unit tests for src/response_function.py (Eq. 21-23 of the paper)."""

import numpy as np
import pytest

from src.response_function import F_gamma, F_high, F_low, K_gamma_0, spectral_constant


@pytest.mark.parametrize("gamma", [0.30, 0.55, 0.80])
def test_spectral_constant_positive(gamma):
    """C_gamma > 0 for 0 < gamma < 1, Eq. (15)."""
    assert spectral_constant(gamma) > 0


def test_spectral_constant_invalid_gamma():
    with pytest.raises(ValueError):
        spectral_constant(1.5)
    with pytest.raises(ValueError):
        spectral_constant(0.0)


@pytest.mark.parametrize("gamma", [0.30, 0.55, 0.80])
def test_F_low_known_value(gamma):
    """F_low(gamma) = tan(pi*gamma/2) / (2*(1-gamma)), Eq. (22)."""
    expected = np.tan(np.pi * gamma / 2) / (2 * (1 - gamma))
    assert F_low(gamma) == pytest.approx(expected, rel=1e-12)


def test_F_low_gamma_055_matches_expected_outcome():
    """Paper exp_1 expected_outcomes: for gamma=0.55, F_low ~ 1.294."""
    assert F_low(0.55) == pytest.approx(1.294, rel=2e-2)


@pytest.mark.parametrize("gamma", [0.30, 0.55, 0.80])
def test_K_gamma_0_positive(gamma):
    assert K_gamma_0(gamma) > 0


def test_F_high_scaling_exponent():
    """F_high(z) ~ K_gamma^(0) z^{gamma-1}; doubling z changes F_high by 2^{gamma-1}."""
    gamma = 0.55
    z1, z2 = 10.0, 20.0
    ratio = F_high(z2, gamma) / F_high(z1, gamma)
    assert ratio == pytest.approx(2.0 ** (gamma - 1.0), rel=1e-10)


@pytest.mark.parametrize("gamma", [0.30, 0.55, 0.80])
def test_F_gamma_converges_to_low_z_asymptotic(gamma):
    """F_gamma(z) -> F_low(gamma) as z -> 0 (Eq. 22, low-z branch)."""
    f_small_z = F_gamma(1e-3, gamma)
    f_plateau = F_low(gamma)
    assert f_small_z == pytest.approx(f_plateau, rel=5e-2)


@pytest.mark.parametrize("gamma", [0.30, 0.55, 0.80])
def test_F_gamma_converges_to_high_z_asymptotic(gamma):
    """F_gamma(z) -> K_gamma^(0) z^{gamma-1} as z -> infinity (Eq. 22, high-z branch).

    z = 1e5 is used rather than a more moderate z because the paper notes
    that "at moderate z, particularly for small gamma, the leading high-z
    approximation can differ appreciably from the crossover integral"
    (Section 9, page 9): at gamma=0.30 the two differ by about 8% at z=1e3
    and by less than 1% only once z reaches about 1e5.
    """
    z = 1.0e5
    f_large_z = F_gamma(z, gamma)
    f_asymptotic = float(F_high(z, gamma))
    assert f_large_z == pytest.approx(f_asymptotic, rel=5e-2)


@pytest.mark.parametrize("gamma", [0.30, 0.55, 0.80])
def test_F_gamma_monotone_decreasing_in_z(gamma):
    """F_gamma(z) decreases monotonically with z (low plateau to z^{gamma-1} decay)."""
    z_grid = np.array([0.01, 0.1, 1.0, 10.0, 100.0])
    values = np.array([F_gamma(z, gamma) for z in z_grid])
    assert np.all(np.diff(values) < 0)


def test_F_gamma_positive():
    assert F_gamma(1.0, 0.55) > 0


def test_F_gamma_invalid_inputs():
    with pytest.raises(ValueError):
        F_gamma(-1.0, 0.55)
    with pytest.raises(ValueError):
        F_gamma(1.0, 1.5)
