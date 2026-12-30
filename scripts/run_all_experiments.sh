#!/usr/bin/env bash
# Runs the experiments of README sections 1-6 and writes the figures to docs/.
# plus the green waves. About 1200 simulations; 10-15 minutes on 16 cores. Section 7 (upgrade, upgrade_tight) is run separately.
set -e
cd "$(dirname "$0")/.."
PY=${PYTHON:-.venv/Scripts/python}
[ -x "$PY" ] || PY=.venv/bin/python
for exp in main emergency ablation robustness selfish braess waves; do
  "$PY" -m trafficmas experiment "experiments/$exp.yaml" --docs docs
done
"$PY" -m trafficmas dashboard results/main --docs docs
"$PY" -m trafficmas waves scenarios/grid_light.yaml --out docs/green_waves.png
