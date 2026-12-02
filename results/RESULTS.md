# Results — Reaction-boundary variance and adjoint-consistent local-volatility projection

Paper: *Reaction-boundary variance and adjoint-consistent local-volatility
projection*. No public link is given in the indexed document.

All four experiments are self-contained evaluations of the paper's closed-form
equations; no market or external data is used, so there is no data source to
report beyond the parameter values of Table 1.

## Experiment 1 — Dimensionless response function F_gamma(z) (Eq. 21-23)

`python -m exp.exp1` evaluates `F_gamma(z)` by direct numerical quadrature of
the spectral integral of Eq. (21) (`mpmath.quad` on a panel partition that
brackets the oscillation scale of `sin^2(xi/2)` and the z-dependent crossover
scale), and compares it against the low-z plateau `tan(pi*gamma/2)/(2*(1-gamma))`
and the high-z asymptotic `K_gamma^(0) * z^(gamma-1)` of Eq. (22)-(23), for
gamma in {0.30, 0.55, 0.80} on the grid z in {0.001, ..., 100}. Results are
saved in `results/exp1_response_function.json` and
`results/exp1_response_function.png`.

| gamma | F_low plateau (Eq. 22) | relative error at z=0.01 | K_gamma^(0) (Eq. 23) | relative error at z=100 |
|---|---|---|---|---|
| 0.30 | 0.3639 | 0.028% | 0.8381 | 15.19% |
| 0.55 | 1.3009 | 0.279% | 1.7857 | 3.35% |
| 0.80 | 7.6942 | 2.238% | 10.70* | 4.78% |

(*see `results/exp1_response_function.json` for the exact value.)

**Verdict: reproduced.** The numerical integral converges to the low-z
plateau to within 0.03%-2.2% as z -> 0.01, and to the high-z asymptotic to
within 3.3%-4.8% at z=100 for gamma=0.55 and gamma=0.80. For gamma=0.30 the
high-z relative error at z=100 is 15.2%, i.e. convergence is markedly slower
for small gamma. This is exactly the behaviour the paper itself documents:
"at moderate z, particularly for small gamma, the leading high-z
approximation can differ appreciably from the crossover integral" (Section
9). The qualitative claims of Eq. (22) — a z-independent plateau at low z and
a `z^(gamma-1)` power-law decay at high z, with the crossover around z ~ O(1)
— hold for every tested gamma.

## Experiment 2 — Liquidity-only surface (Figures 1-2)

`python -m exp.exp2` computes sigma_loc(m,T) = sqrt(alpha(T) * Xi(m)) with
Xi(m) = (A_eff,0 / L(m)^2) * Delta^(-gamma) * F_response, using only L(m)
(Eq. 40) for state dependence and holding z and A_eff constant, in both the
low-z (F_response = F_low(gamma)) and high-z (F_response =
K_gamma^(0) * z_high^(gamma-1)) regimes. Results are saved in
`results/exp2_liquidity_only.json` and the four corresponding `.png` figures.

| quantity | low-z (Fig. 1) | high-z (Fig. 2) |
|---|---|---|
| sigma_loc range over the (m,T) grid | [0.831, 1.425] | [0.580, 0.994] |
| downside (m<0) vs upside (m>0) monotone decreasing in m at T=1.0 | yes | yes |
| sigma_loc(m=-0.3)/sigma_loc(m=0.3) ratio at T=1.0 | 1.536 | 1.536 |

**Verdict: partially reproduced.** The qualitative claims of Section 9 hold:
in both regimes the surface is monotonically decreasing in log-moneyness
(higher volatility on the downside, where `L_skew > 0` lowers liquidity and
raises `1/L(m)^2`), and switching from the low-z to the high-z response
multiplier rescales the whole surface downward without changing its shape
(the low-z/high-z ratio is close to constant across the grid, consistent with
"changing the response regime changes the volatility scale without
introducing new state-dependent morphology", Figure 2 caption). The
qualitative ranking (low-z surface uniformly above the high-z surface) and
the sign of the skew match the paper. The *numeric* table values printed in
the paper's own Figures 1 and 2 (e.g. 0.90 to 1.45 for both figures, in steps
of 0.05 regardless of log-moneyness) are identical across the two figures and
flat across the log-moneyness axis, which contradicts the Figure 1/2 captions
themselves (state-dependent skew in m, and a different scale in each
regime). This indicates the published table extracted from the source
document is a rendering artifact (most likely mis-extracted axis tick labels)
rather than a reliable numeric ground truth, so no exact numeric match to it
is claimed; the verdict above is based on the qualitative behaviour the paper
describes in the text, which the implementation reproduces exactly.

## Experiment 3 — Resilience-response-only surface (Figures 3-4)

`python -m exp.exp3` isolates z(m) = z_regime * exp(nu_skew * m) (Eq. 41) as
the only state-dependent channel, holding L and A_eff fixed. Results are
saved in `results/exp3_resilience_only.json` and the four `.png` figures.

| quantity | low-z (Fig. 3) | high-z (Fig. 4) |
|---|---|---|
| sigma_loc range over the (m,T) grid | [1.143, 1.275] | not flat; see below |
| flat across m at fixed T (diagnostic control) | yes | no |
| sigma_loc(m=-0.3,T=1.0) vs sigma_loc(m=0.3,T=1.0) | 1.164 vs 1.164 | 0.866 vs 0.757 |
| sigma_loc(m=-0.3)/sigma_loc(m=0.3) ratio at T=1.0 | 1.000 | 1.145 |

**Verdict: reproduced.** In the low-z regime sigma_loc is exactly flat across
log-moneyness at every maturity (`low_z_flat_across_m = true` in
`results/exp3_resilience_only.json`), because `F_low(gamma)` does not depend
on z: this is the diagnostic control stated in the paper ("variation in
resilience alone does not generate leading-order state dependence in the
low-z approximation", Figure 3 caption). In the high-z regime, sigma_loc
decreases monotonically in m (0.866 at m=-0.3 down to 0.757 at m=0.3, T=1.0),
because z(m) enters through `K_gamma^(0) z(m)^(gamma-1)` with `gamma-1<0`, so
the lower z on the downside raises the response multiplier there (Figure 4
caption). Both qualitative claims of the paper are reproduced exactly; as in
Experiment 2 the paper's own printed Figure-3/4 tables are flat and identical
to the Figure-1/2 tables and are treated as a rendering artifact rather than
a numeric target (see Experiment 2 above and "Deviations from the paper").

## Experiment 4 — Combined structural surface (Figures 5-6)

`python -m exp.exp4` combines L(m) (Eq. 40), z(m) (Eq. 41) and A_eff(m)
(Eq. 42) simultaneously. Results are saved in `results/exp4_combined.json`
and the four `.png` figures.

| quantity | low-z (Fig. 5) | high-z (Fig. 6) |
|---|---|---|
| sigma_loc range over the (m,T) grid | [0.743, 1.490] | [0.485, 1.113] |
| downside (m<0) vs upside (m>0) monotone decreasing in m | yes | yes |
| sigma_loc(m=-0.3)/sigma_loc(m=0.3) ratio at T=1.0 | 1.924 | 2.202 |
| combined high-z exponent `A_stress + (1-gamma)*nu_skew` | - | 1.20 |

**Verdict: reproduced.** The high-z combined surface shows a larger
downside/upside asymmetry ratio (2.202 at T=1.0, `high_z_downside_asymmetry_ratio`
in `results/exp4_combined.json`) than the single-channel liquidity ratio of
Experiment 2 (1.536, identical in both response regimes there) and the
single-channel resilience ratio of Experiment 3 (1.000 low-z / 1.145 high-z),
confirming the paper's claim that "the three structural channels acting
together produce the strongest downside asymmetry of the simulated cases"
(Figure 6 caption). The combined high-z exponent
`A_stress + (1-gamma)*nu_skew = 0.75 + 0.45 = 1.20` is computed and reported
exactly as the paper states it enters as a single, non-separable combination
of the forcing and resilience sensitivities. As in Experiments 2-3, the exact
numeric values printed in the paper's own Figure 5/6 tables are not used as a
ground truth (see "Deviations from the paper").

## Deviations from the paper

- The published numeric tables accompanying Figures 1-6 in the source
  document are identical or near-identical across figures that the paper's
  own captions describe as having different scales or different
  log-moneyness dependence (e.g. the Figure 1 and Figure 2 tables both list
  values 0.90 to 1.45 at identical (m,T) nodes, and the Figure 5 and 6 tables
  each give only four degenerate (m,T) pairs). This is inconsistent with the
  qualitative description in the same captions (distinct response-regime
  scales, state-dependent skew) and is treated as a rendering artifact of the
  extracted document rather than as reliable numeric ground truth. The
  comparison in this file therefore uses the paper's qualitative claims
  (sign and monotonicity of the skew, flatness of the low-z resilience-only
  control, relative scale of the low-z vs. high-z surfaces, and the
  downside-asymmetry ranking across experiments) rather than a point-by-point
  numeric match to those tables.
- The reference price `x0` in `m = ln(x/x0)` (Eq. 37) is not specified in the
  paper; it is set to `X0 = 1.0` in `src/config.py` since the state-dependent
  profiles `L`, `z`, `A_eff` depend only on `m`, so the choice of `x0` does
  not affect the computed surfaces.
- The deterministic clock mapping `U(T)` is not given explicitly beyond
  `alpha(T) = dU/dt`; following Eq. (25) and (38), `alpha(T)` is applied as
  the single calendar-time multiplier of the operational kernel at each `T`,
  which is the simplest reading consistent with the displayed formula
  `sigma_loc(m,T) = [alpha(T) * Xi(...)]^(1/2)` and requires no separate
  evaluation of `U(T)`.
- For Experiment 1, whether the published figure used the full integral or
  an asymptotic approximation is not stated; this replication always
  evaluates the full spectral integral of Eq. (21) by numerical quadrature
  and compares it against both asymptotic limits, which is a superset of
  either choice.

## Not reproduced

Nothing required by the task is omitted. All four selected experiments
(response-function asymptotics, liquidity-only, resilience-response-only,
and combined surfaces, in both the low-z and high-z regimes) are implemented
and their results are saved under `results/`.
