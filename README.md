# Reaction-boundary variance and adjoint-consistent local-volatility projection

Replication of selected numerical experiments from *Reaction-boundary variance
and adjoint-consistent local-volatility projection*.

This repository reproduces:

1. **Experiment 1** — the dimensionless spectral response function `F_gamma(z)`
   (Eq. 21) and its low-z / high-z asymptotic limits (Eq. 22-23).
2. **Experiment 2** — the liquidity-only projected local-volatility surface
   (Figures 1-2), in the low-z and high-z response regimes.
3. **Experiment 3** — the resilience-response-only projected local-volatility
   surface (Figures 3-4), showing that resilience variation alone does not
   generate leading-order state dependence in the low-z regime.
4. **Experiment 4** — the combined structural surface (Figures 5-6), with the
   liquidity, resilience-response and forcing channels acting together.

All four experiments are purely analytical: they evaluate the paper's closed
form equations and the operational variance kernel of Eq. (24)-(25) on a
dimensionless parameter grid from Table 1. No market data is used.

## Repository layout

```
src/            response_function.py (Eq. 21-23), surface.py (Eq. 24-25, 37-42),
                plotting.py (static figures), config.py (Table 1 parameters)
exp/            exp1.py .. exp4.py, one script per experiment
tests/          unit tests for src/
results/        generated metrics (.json) and static figures (.png)
data/           empty package; no market or synthetic data is needed because
                every quantity here is computed from the paper's closed-form
                equations on a fixed dimensionless parameter grid
```

## Setup

```bash
pip install -r requirements.txt
```

No API keys or external data are required for this replication.

## Running the tests

```bash
python -m pytest -m "not market_data"
```

(there are no `market_data`-marked tests in this repository; the flag is kept
for consistency with the standard test command.)

## Running the experiments

```bash
python -m exp.exp1
python -m exp.exp2
python -m exp.exp3
python -m exp.exp4
```

or, from the repository root:

```bash
./reproduce.sh
```

Each script writes its metrics to `results/<name>.json` and its surface /
contour figures to `results/<name>*.png`.

## Results

See [`results/RESULTS.md`](results/RESULTS.md) for the numerical comparison
against the paper, deviations, and items not reproduced.
