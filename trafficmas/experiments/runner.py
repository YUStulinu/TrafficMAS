"""Experiment runner: scenario x variant x seed, in parallel processes.

An experiment file lists scenarios and variants. A variant is a controller with
optional controller parameters and scenario overrides:

    name: ablation
    seeds: 10
    reference: full
    scenarios: [scenarios/grid_heavy.yaml]
    variants:
      - {label: full, controller: negotiation_coord}
      - {label: no_credits, controller: negotiation_coord, params: {credits: false}}
      - {label: latency_1s, controller: negotiation_coord, overrides: {bus: {latency: 1.0}}}

`controllers: [fixed, actuated]` is a shorthand for variants labelled by controller.
`green_waves: true` adds the metrics of `trafficmas.metrics.waves` to every run.
Every run is reproducible from (scenario, variant, seed); results go to
results/<name>/runs.csv, one row per run. A run with another number of seeds than the file asks
for is a trial: it goes to results/trials/, so that it cannot replace the saved results.
"""
from __future__ import annotations

import csv
import os
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import yaml

from trafficmas.config import ROOT, load_scenario, load_yaml
from trafficmas.metrics.waves import GreenWaveProbe
from trafficmas.sim.engine import Simulation


def expand(cfg: dict) -> list[dict]:
    variants = [dict(v) for v in cfg.get("variants", [])]
    variants += [{"label": c, "controller": c} for c in cfg.get("controllers", [])]
    seeds = cfg.get("seeds", 10)
    seeds = list(range(1, seeds + 1)) if isinstance(seeds, int) else list(seeds)
    jobs = []
    for scen in cfg["scenarios"]:
        for v in variants:
            for seed in seeds:
                jobs.append({"scenario": scen, "label": v["label"], "controller": v["controller"],
                             "params": v.get("params") or {}, "overrides": v.get("overrides") or {},
                             "seed": seed, "green_waves": bool(cfg.get("green_waves"))})
    return jobs


def run_job(job: dict) -> dict:
    scenario = load_scenario(job["scenario"])
    sim = Simulation(scenario, job["controller"], seed=job["seed"], controller_params=job["params"],
                     overrides=job["overrides"], base_dir=ROOT)
    probe = GreenWaveProbe(sim) if job["green_waves"] else None
    row = sim.run()
    if probe:
        row.update(probe.summary())
    row["label"] = job["label"]
    row["scenario_file"] = job["scenario"]
    return row


def run_experiment(path: str | Path, workers: int | None = None, seeds: int | None = None) -> Path:
    cfg = load_yaml(path)
    out = ROOT / "results" / cfg["name"]
    if seeds is not None and seeds != cfg.get("seeds", 10):
        cfg["seeds"] = seeds
        out = ROOT / "results" / "trials" / f"{cfg['name']}_{seeds}_seeds"
        print(f"trial with its own number of seeds: results go to {out}")
    jobs = expand(cfg)
    workers = workers or max(1, (os.cpu_count() or 2) - 1)
    print(f"{cfg['name']}: {len(jobs)} runs on {workers} processes")
    t0 = time.perf_counter()
    rows = []
    with ProcessPoolExecutor(max_workers=workers) as pool:
        for i, row in enumerate(pool.map(run_job, jobs, chunksize=1), 1):
            rows.append(row)
            if i % max(1, len(jobs) // 10) == 0 or i == len(jobs):
                print(f"  {i}/{len(jobs)} runs done ({time.perf_counter() - t0:.0f} s)", flush=True)
    keys: list[str] = []
    for row in rows:
        for k in row:
            if k not in keys:
                keys.append(k)
    # written together at the end: an interrupted experiment leaves the earlier results as they were
    out.mkdir(parents=True, exist_ok=True)
    (out / "experiment.yaml").write_text(yaml.safe_dump(cfg, sort_keys=False), encoding="utf-8")
    with open(out / "runs.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {out / 'runs.csv'}")
    return out
