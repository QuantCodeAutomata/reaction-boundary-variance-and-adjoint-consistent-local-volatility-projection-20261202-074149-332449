#!/usr/bin/env bash
# Reproduce every experiment of the replication from a clean checkout.
set -e

pip install -r requirements.txt

python -m pytest -m "not market_data"

python -m exp.exp1
python -m exp.exp2
python -m exp.exp3
python -m exp.exp4

echo "Done. See results/ for the generated figures, metrics and results/RESULTS.md."
