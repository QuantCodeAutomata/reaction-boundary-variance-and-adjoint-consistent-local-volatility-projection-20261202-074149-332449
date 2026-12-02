"""Parameters for the reaction-boundary variance / local-volatility replication.

All values are dimensionless baseline values taken from Table 1 of the paper
(Section 9, "Reaction-boundary volatility surfaces"), unless a comment states
otherwise. No classes or dicts are used; every variable is a module-level
constant with a comment naming its meaning, unit and source.
"""

# ---------------------------------------------------------------------------
# Experiment 1: dimensionless response function F_gamma(z) (Eq. 21-23)
# ---------------------------------------------------------------------------

GAMMA_BASELINE = 0.55  # memory exponent gamma, dimensionless, Table 1 "Base"
GAMMA_MIN = 0.30  # Table 1 "Min." for gamma
GAMMA_MAX = 0.80  # Table 1 "Max." for gamma
GAMMA_DEMO_VALUES = (0.30, 0.55, 0.80)  # representative gamma values, research_objectives of exp_1

# z = nu*Delta grid spanning both asymptotic regimes, Section 5 / exp_1 methodology
Z_GRID_EXP1 = (0.001, 0.01, 0.05, 0.1, 0.5, 1.0, 2.0, 5.0, 10.0, 25.0, 50.0, 100.0)

Z_LOW_CHECK = 0.01  # representative small z used to check the low-z asymptotic, not specified in the paper
Z_HIGH_CHECK = 100.0  # representative large z used to check the high-z asymptotic, not specified in the paper

# Decimal precision of the mpmath quadrature used for the spectral integral in
# Eq. (21), not specified in the paper.
QUAD_DPS = 30

# ---------------------------------------------------------------------------
# Common structural / activity-clock parameters (Table 1, Section 9, Eq. 39-42)
# ---------------------------------------------------------------------------

DELTA = 1.0  # operational coarse-graining scale Delta, Table 1 "Base"
A_EFF_0 = 1.0  # effective signed-forcing intensity scale A_eff,0, Table 1 "Base"
L_0 = 1.0  # baseline liquidity slope L_0, Table 1 "Base"
L_FLOOR = 0.20  # positive floor for the liquidity profile, Table 1 "Base"
L_SKEW = 0.80  # lowers downside liquidity when positive, Table 1 "Base"
L_SMILE = 1.50  # liquidity variation away from the centre, Table 1 "Base"
NU_SKEW = 1.00  # weakens downside resilience when > 0, Table 1 "Base"
A_STRESS = 0.75  # strengthens downside forcing in the combined profile, Table 1 "Base"

ALPHA_0 = 1.0  # baseline deterministic activity alpha_0, Table 1 "Base"
A_SHORT = 0.25  # short-maturity activity lift a_short, Table 1 "Base"
TAU_ALPHA = 0.50  # activity decay scale in years tau_alpha, Table 1 "Base"

Z_LOW_REGIME = 0.05  # low-z response regime z_low, Table 1 "Base"
Z_HIGH_REGIME = 10.0  # high-z response regime z_high,0, Table 1 "Base"

X0 = 1.0  # reference price x0 in m = ln(x/x0), Eq. (37); not specified in the paper,
# chosen as 1.0 because S = ln(x0) + m enters the state-dependent profiles only through m

# ---------------------------------------------------------------------------
# Experiments 2-3: single-channel surfaces, grid from exp_2/exp_3 methodology
# ---------------------------------------------------------------------------

M_GRID_SINGLE = (-0.3, -0.2, -0.1, 0.0, 0.1, 0.2, 0.3)  # log-moneyness grid, exp_2/exp_3 methodology
T_GRID_SINGLE = (0.00, 0.25, 0.50, 0.75, 1.00, 1.25, 1.50, 1.75, 2.00)  # maturity grid (years), exp_2/exp_3 methodology

# ---------------------------------------------------------------------------
# Experiment 4: combined surface, grid from exp_4 methodology (Figures 5-6 table rows)
# ---------------------------------------------------------------------------

M_GRID_COMBINED = (-0.3, -0.2, -0.1, 0.0, 0.1, 0.2, 0.3)  # log-moneyness grid, exp_4 methodology
T_GRID_COMBINED = (0.50, 0.75, 1.00, 1.25, 1.50, 1.75, 2.00)  # maturity grid (years), exp_4 methodology
