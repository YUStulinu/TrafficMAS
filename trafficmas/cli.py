"""Command line interface.

    python -m trafficmas run scenarios/grid_rush_hour.yaml --controller negotiation_coord --live
    python -m trafficmas compare scenarios/grid_heavy.yaml --seeds 3
    python -m trafficmas experiment experiments/main.yaml
    python -m trafficmas analyze results/main
    python -m trafficmas dashboard results/main
    python -m trafficmas waves scenarios/grid_light.yaml --out docs/green_waves.png
    python -m trafficmas list
"""
from __future__ import annotations

import argparse
import json
import statistics
from pathlib import Path

import yaml

from trafficmas.config import ROOT, load_scenario
from trafficmas.control import CONTROLLERS
from trafficmas.sim.engine import Simulation

SHOWN = [("completed", "completed", "{:.0f}"), ("unfinished", "unfinished", "{:.0f}"),
         ("avg_time_in_system", "time in system (s)", "{:.1f}"), ("avg_wait_time", "wait (s)", "{:.1f}"),
         ("avg_queue", "queue (veh)", "{:.2f}"), ("spillback_link_s", "spillback (link-s)", "{:.0f}"),
         ("jain_fairness", "fairness", "{:.3f}"), ("co2_g_per_trip", "CO2/trip (g)", "{:.0f}"),
         ("ev_response_time", "ambulance (s)", "{:.1f}"), ("messages_per_agent_min", "msgs/agent/min", "{:.1f}")]


def yaml_file(path: str) -> str:
    """A scenario or experiment file, looked up like `load_yaml` does: from here, then from the project folder."""
    if not (Path(path).is_file() or (ROOT / path).is_file()):
        raise argparse.ArgumentTypeError(f"no such file: {path} (`python -m trafficmas list` shows what there is)")
    return path


def results_folder(path: str) -> str:
    if not all((Path(path) / name).is_file() for name in ("experiment.yaml", "runs.csv")):
        raise argparse.ArgumentTypeError(f"no finished experiment in {path} (expected a folder like results/main)")
    return path


def positive(text: str) -> int:
    if not text.isdecimal() or int(text) < 1:
        raise argparse.ArgumentTypeError(f"expected a whole number from 1 up, got {text!r}")
    return int(text)


def parse_assignments(items: list[str] | None) -> dict:
    """key=value pairs; dotted keys build nested dicts (bus.latency=0.5)."""
    out: dict = {}
    for item in items or []:
        key, sep, value = item.partition("=")
        if not sep:   # "-p credits" would otherwise set it to None, which switches it off
            raise SystemExit(f"expected key=value, got {item!r}")
        node = out
        parts = key.split(".")
        for p in parts[:-1]:
            node = node.setdefault(p, {})
        node[parts[-1]] = yaml.safe_load(value)
    return out


def cmd_run(args) -> None:
    scenario = load_scenario(args.scenario)
    sim = Simulation(scenario, args.controller, seed=args.seed, controller_params=parse_assignments(args.param),
                     overrides=parse_assignments(args.set), base_dir=ROOT)
    if args.live or args.record:
        from trafficmas.viz.live import LiveView
        view = LiveView(sim, speed=args.speed, record=args.record, record_seconds=args.record_seconds,
                        headless=bool(args.record and not args.live), start_at=args.start_at)
        summary = view.run()
    else:
        summary = sim.run()
    if args.json:
        # NaN (the ambulance metrics of a run without ambulances) does not exist in JSON
        print(json.dumps({k: None if v != v else v for k, v in summary.items()}, indent=2))
        return
    print(f"{sim.name} | controller={sim.controller_name} | seed={sim.seed} | "
          f"simulated {summary['sim_time'] / 60:.0f} min in {summary['wall_time']:.1f} s")
    for key, label, f in SHOWN:
        v = summary.get(key)
        if v is not None and v == v:
            print(f"  {label:22s} {f.format(v)}")


def cmd_compare(args) -> None:
    scenario = load_scenario(args.scenario)
    controllers = args.controllers or list(CONTROLLERS)
    cols = [("avg_time_in_system", "time in system"), ("avg_wait_time", "wait"), ("avg_queue", "queue"),
            ("spillback_link_s", "spillback"), ("jain_fairness", "fairness"), ("ev_response_time", "ambulance"),
            ("messages_per_agent_min", "msgs/agent/min")]
    print(f"{scenario.get('name')} - mean over {args.seeds} seeds")
    print(f"{'controller':18s}" + "".join(f"{c[1]:>16s}" for c in cols))
    for c in controllers:
        res = [Simulation(scenario, c, seed=s, base_dir=ROOT).run() for s in range(1, args.seeds + 1)]
        cells = []
        for key, _ in cols:
            vals = [r[key] for r in res if r.get(key) == r.get(key)]
            cells.append(f"{statistics.fmean(vals):16.2f}" if vals else f"{'-':>16s}")
        print(f"{c:18s}" + "".join(cells), flush=True)


def cmd_experiment(args) -> None:
    from trafficmas.experiments import analyze, run_experiment
    out = run_experiment(args.experiment, workers=args.workers, seeds=args.seeds)
    analyze(out, docs_dir=args.docs)


def cmd_analyze(args) -> None:
    from trafficmas.experiments import analyze
    analyze(args.results, docs_dir=args.docs)


def cmd_dashboard(args) -> None:
    from trafficmas.experiments import dashboard
    dashboard(args.results, docs_dir=args.docs)


def cmd_waves(args) -> None:
    from trafficmas.metrics.waves import CorridorTrace, GreenWaveProbe
    from trafficmas.viz.plots import time_space
    scenario = load_scenario(args.scenario)
    panels = {}
    for c in args.controllers:
        sim = Simulation(scenario, c, seed=args.seed, base_dir=ROOT)
        for node in (args.origin, args.dest):
            if node not in sim.net.nodes:
                raise SystemExit(f"unknown node {node!r}")
        found = sim.router.route_from_origin(args.origin, args.dest, 0.0)
        if found is None:
            raise SystemExit(f"no route from {args.origin} to {args.dest}")
        links = found[0]
        trace, probe = CorridorTrace(sim, links), GreenWaveProbe(sim)
        sim.run()
        s = probe.summary()
        panels[f"{c}: platoon ratio {s['platoon_ratio']:.2f}, {s['wave_share']:.0%} of the vehicles in a green wave "
               "(whole network)"] = (trace.legs, trace.green)
    positions = [sum(link.length for link in links[:i + 1]) for i in range(len(links))]
    start = args.start_at
    time_space(panels, positions, [link.v for link in links[:-1]], (start, start + 60 * args.minutes),
               f"{scenario['name']}: {args.origin} to {args.dest} (seed {args.seed})", Path(args.out),
               ylabel="junction")
    print(f"wrote {args.out}")


def cmd_list(_args) -> None:
    print("controllers:", ", ".join(CONTROLLERS))
    print("scenarios:")
    for p in sorted((ROOT / "scenarios").glob("*.yaml")):
        print("  ", p.relative_to(ROOT).as_posix())
    print("experiments:")
    for p in sorted((ROOT / "experiments").glob("*.yaml")):
        print("  ", p.relative_to(ROOT).as_posix())


def main(argv: list[str] | None = None) -> None:
    ap = argparse.ArgumentParser(prog="trafficmas", description="TrafficMAS+: negotiating traffic lights")
    sub = ap.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("run", help="run one simulation")
    r.add_argument("scenario", type=yaml_file)
    r.add_argument("--controller", "-c", default="negotiation_coord", choices=list(CONTROLLERS))
    r.add_argument("--seed", type=int, default=1)
    r.add_argument("--param", "-p", action="append", help="controller parameter, e.g. -p credits=false")
    r.add_argument("--set", "-s", action="append", help="scenario override, e.g. -s demand.rate=9000")
    r.add_argument("--live", action="store_true", help="open the Pygame view")
    r.add_argument("--speed", type=float, default=8.0, help="simulated seconds per real second in the live view")
    r.add_argument("--record", help="save a GIF of the live view (runs headless unless --live)")
    r.add_argument("--record-seconds", type=float, default=120.0)
    r.add_argument("--start-at", type=float, default=0.0, help="simulate this many seconds before showing")
    r.add_argument("--json", action="store_true", help="print the full summary as JSON")
    r.set_defaults(func=cmd_run)

    c = sub.add_parser("compare", help="all controllers on one scenario, averaged over seeds")
    c.add_argument("scenario", type=yaml_file)
    c.add_argument("--seeds", type=positive, default=3)
    c.add_argument("--controllers", nargs="+", choices=list(CONTROLLERS))
    c.set_defaults(func=cmd_compare)

    e = sub.add_parser("experiment", help="run an experiment file and analyse it")
    e.add_argument("experiment", type=yaml_file)
    e.add_argument("--workers", type=positive)
    e.add_argument("--seeds", type=positive,
                   help="a trial with another number of seeds, saved in results/trials/ instead of results/")
    e.add_argument("--docs", help="write the figures to this folder instead of the results folder")
    e.set_defaults(func=cmd_experiment)

    a = sub.add_parser("analyze", help="statistics and figures for finished runs")
    a.add_argument("results", type=results_folder)
    a.add_argument("--docs")
    a.set_defaults(func=cmd_analyze)

    d = sub.add_parser("dashboard", help="one figure comparing every variant on every metric, from finished runs")
    d.add_argument("results", type=results_folder)
    d.add_argument("--docs", help="write <name>_dashboard.png to this folder instead of the results folder")
    d.set_defaults(func=cmd_dashboard)

    w = sub.add_parser("waves", help="time-space diagram of the vehicles and lights along one route")
    w.add_argument("scenario", type=yaml_file)
    w.add_argument("--controllers", nargs="+", default=["fixed", "actuated", "negotiation"], choices=list(CONTROLLERS))
    w.add_argument("--origin", default="W1")
    w.add_argument("--dest", default="E1")
    w.add_argument("--seed", type=int, default=1)
    w.add_argument("--start-at", type=float, default=1500.0)
    w.add_argument("--minutes", type=float, default=6.0)
    w.add_argument("--out", default="docs/green_waves.png")
    w.set_defaults(func=cmd_waves)

    lst = sub.add_parser("list", help="list controllers, scenarios and experiments")
    lst.set_defaults(func=cmd_list)

    args = ap.parse_args(argv)
    args.func(args)
