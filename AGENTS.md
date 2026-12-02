# Repository guide for coding agents

This repository reproduces four numerical experiments from *Reaction-boundary
variance and adjoint-consistent local-volatility projection*: the dimensionless
spectral response function `F_gamma(z)` (Eq. 21-23) and three projected
local-volatility surfaces (Figures 1-6) built from the operational variance
kernel of Eq. (24)-(25) and the structural profiles of Eq. (37)-(42). All
computation is self-contained: every quantity is evaluated from the paper's
closed-form equations on a fixed dimensionless parameter grid (Table 1), so no
market data or synthetic-data generator is needed.

## Layout

```
src/            response_function.py (Eq. 21-23), surface.py (Eq. 24-25, 37-42),
                plotting.py (static .png figures), config.py (Table 1 parameters)
exp/            exp1.py .. exp4.py, one runnable script per experiment
tests/          unit tests for src/
results/        generated metrics (.json) and static figures (.png) plus RESULTS.md
data/           empty package; kept for layout consistency, holds no loader or
                generator because no market or synthetic data is used here
```

## Commands

Setup:

```bash
pip install -r requirements.txt
```

Tests:

```bash
python -m pytest -m "not market_data"
```

(There are no `market_data`-marked tests in this repository; the marker flag
is kept so the command matches the standard convention. Plain
`python -m pytest` runs the same suite.)

Experiments (run from the repository root; each writes its outputs directly
into `results/`):

```bash
python -m exp.exp1
python -m exp.exp2
python -m exp.exp3
python -m exp.exp4
```

or, equivalently:

```bash
./reproduce.sh
```

There is no reduced/`--full` configuration split for these experiments: every
run already evaluates the complete dimensionless parameter grid of Table 1,
so the commands above always reproduce the full paper configuration.

## Conventions

- All experiment parameters live in `src/config.py` as module-level
  UPPER_CASE constants, each with a comment stating its meaning, unit and
  source (a Table 1 entry, an equation, or "not specified in the paper").
  No classes or parameter dicts.
- `src/response_function.py` and `src/surface.py` are the only places that
  implement the paper's formulas; `exp/*.py` only call them and handle
  grid construction, plotting and saving results.
- Running the experiment commands overwrites the files in `results/`. The
  numbers and verdicts written by hand in `results/RESULTS.md` must be
  re-checked against the newly written `results/*.json` files after any
  code change and updated manually; they are not regenerated automatically.
- Only aggregate metrics (`results/*.json`) and static `.png` figures are
  committed under `results/`; no date- or bar-indexed time series exist in
  this repository because none of the experiments use market data.
- No API keys are used by this repository.
