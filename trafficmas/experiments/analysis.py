"""Statistics and figures for an experiment: means with 95% CIs, non-parametric tests, bar charts, dashboard."""
from __future__ import annotations

import csv
import math
import statistics
from pathlib import Path

import yaml
from scipy import stats

from trafficmas.viz.plots import grouped_bars, scorecard

METRICS = {
    "avg_time_in_system": "Avg. time in system (s)",
    "avg_travel_time": "Avg. travel time, completed trips (s)",
    "avg_wait_time": "Avg. waiting time (s)",
    "avg_queue": "Avg. queue per approach (veh)",
    "max_queue": "Max. queue (veh)",
    "spillback_link_s": "Spillback (link-seconds)",
    "throughput_vph": "Throughput (veh/h)",
    "completion_rate": "Completed trips (share)",
    "jain_fairness": "Fairness (Jain index)",
    "co2_g_per_trip": "CO2 per trip (g)",
    "messages_per_agent_min": "Messages per agent per minute",
    "ev_response_time": "Ambulance response time (s)",
    "ev_delay": "Ambulance delay vs. free flow (s)",
    "disruption_per_ev": "Extra delay of other traffic per ambulance (veh-s)",
    "ev_rejections": "Refused corridor requests",
    "corridor_conflicts": "Corridor conflicts",
    "avg_reroutes": "Route changes per trip",
    "green_arrivals": "Arrivals on green (share)",
    "platoon_ratio": "Platoon ratio (1 = random arrivals)",
    "wave_share": "Vehicles in a green wave (share)",
    "selfish_node_wait": "Waiting time at the selfish junction (s)",
    "others_wait": "Waiting time at the other junctions (s)",
    "selfish_bid_share": "Share of won bids taken by the selfish junction",
}
DEFAULT_METRICS = ["avg_time_in_system", "avg_wait_time", "avg_queue", "spillback_link_s", "jain_fairness",
                   "messages_per_agent_min"]
HIGHER_IS_BETTER = {"throughput_vph", "completion_rate", "jain_fairness", "green_arrivals", "platoon_ratio",
                    "wave_share"}
NO_DIRECTION = {"avg_reroutes"}   # neither more nor less of it is better
ALPHA = 0.01                      # what the README and the dashboard call significant


def _float(x: str):
    try:
        return float(x)
    except (TypeError, ValueError):
        return x


def load_runs(path: Path) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return [{k: _float(v) for k, v in row.items()} for row in csv.DictReader(f)]


def mean_ci(xs: list[float]) -> tuple[float, float]:
    xs = [x for x in xs if isinstance(x, float) and not math.isnan(x)]
    if not xs:
        return float("nan"), float("nan")
    m = statistics.fmean(xs)
    if len(xs) < 2:
        return m, 0.0
    return m, stats.t.ppf(0.975, len(xs) - 1) * statistics.stdev(xs) / math.sqrt(len(xs))


def mann_whitney(a: list[float], b: list[float]) -> float:
    """Two-sided p-value: 1 if all values are equal (SciPy returns NaN there), NaN if a sample is empty."""
    if not a or not b:
        return float("nan")
    if len({*a, *b}) == 1:
        return 1.0
    return float(stats.mannwhitneyu(a, b, alternative="two-sided").pvalue)


def kruskal_wallis(groups: list[list[float]]) -> float:
    """p-value across the groups with at least two values, with the conventions of `mann_whitney`."""
    groups = [g for g in groups if len(g) >= 2]
    if len(groups) < 2:
        return float("nan")
    if len({x for g in groups for x in g}) == 1:
        return 1.0
    return float(stats.kruskal(*groups).pvalue)


def holm(pvals: list[float]) -> list[float]:
    """Holm-Bonferroni correction. NaN marks a test that was not run: it stays NaN and is not counted."""
    order = sorted((i for i, p in enumerate(pvals) if not math.isnan(p)), key=lambda i: pvals[i])
    adj = [float("nan")] * len(pvals)
    running = 0.0
    for rank, i in enumerate(order):
        running = max(running, min(1.0, (len(order) - rank) * pvals[i]))
        adj[i] = running
    return adj


def gap_to_best(values: list[float], higher_is_better: bool = False) -> list[float]:
    """Distance of every value to the best one as a share of the largest: 0 is the best, 1 the furthest.

    The span always includes zero, so this also works when the best value is zero or negative.
    """
    known = [v for v in values if not math.isnan(v)]
    if not known:
        return values
    best = max(known) if higher_is_better else min(known)
    span = max(0.0, *known) - min(0.0, *known)
    return [v if math.isnan(v) else abs(v - best) / span if span else 0.0 for v in values]


def add_paired_disruption(rows: list[dict], suffix: str) -> None:
    """Extra time spent by normal traffic because of the ambulances, per ambulance.

    Each run with ambulances is paired with the run of the same controller, scenario
    and seed without them (label ending in `suffix`); the demand is identical, so the
    difference in total time in the network is caused by the ambulances.
    """
    base = {(r["scenario"], r["label"], r["seed"]): r for r in rows if str(r["label"]).endswith(suffix)}
    for r in rows:
        if str(r["label"]).endswith(suffix):
            continue
        key = (r["scenario"], str(r["label"]).rsplit("/", 1)[0] + suffix, r["seed"])
        b = base.get(key)
        if b and r.get("ev_count"):
            r["disruption_per_ev"] = (r["total_time_in_system"] - b["total_time_in_system"]) / r["ev_count"]


def fmt(m: float, ci: float | None = None) -> str:
    if math.isnan(m):
        return "-"
    digits = 2 if abs(m) < 10 else 1 if abs(m) < 1000 else 0
    return f"{m:.{digits}f}" + (f" ± {ci:.{digits}f}" if ci is not None else "")


def fmt_p(p: float) -> str:
    return "-" if math.isnan(p) else f"{p:.3g}"


class Results:
    """The saved runs of one experiment, by scenario, variant (label) and metric."""

    def __init__(self, result_dir: str | Path) -> None:
        self.dir = Path(result_dir)
        self.cfg = yaml.safe_load((self.dir / "experiment.yaml").read_text(encoding="utf-8"))
        self.ref = self.cfg.get("reference")
        self.runs = load_runs(self.dir / "runs.csv")
        self.rows = self.runs
        baseline = self.cfg.get("paired_baseline")
        if baseline:   # these runs are only there to be subtracted from the others
            add_paired_disruption(self.runs, baseline)
            self.rows = [r for r in self.runs if not str(r["label"]).endswith(baseline)]
        labels = [v["label"] for v in self.cfg.get("variants", [])] + list(self.cfg.get("controllers", []))
        self.labels = [lab for lab in labels if any(r["label"] == lab for r in self.rows)]
        self.scenarios = list(dict.fromkeys(r["scenario"] for r in self.rows))
        self.metrics = [m for m in self.cfg.get("metrics", DEFAULT_METRICS)
                        if any(isinstance(r.get(m), float) for r in self.rows)]

    def values(self, scenario: str, label: str, metric: str) -> list[float]:
        """One value per seed, without the runs that have none."""
        return [r[metric] for r in self.rows if r["scenario"] == scenario and r["label"] == label
                and isinstance(r.get(metric), float) and not math.isnan(r[metric])]

    def tests(self, scenario: str, metric: str) -> tuple[float, dict[str, float]]:
        """Kruskal-Wallis p across all variants, and the corrected p of each variant against the reference."""
        samples = {lab: self.values(scenario, lab, metric) for lab in self.labels}
        ref = samples.get(self.ref, [])
        others = [lab for lab in self.labels if lab != self.ref]
        pairwise = holm([mann_whitney(ref, samples[lab]) for lab in others])
        return kruskal_wallis(list(samples.values())), dict(zip(others, pairwise, strict=True))


def analyze(result_dir: str | Path, docs_dir: str | Path | None = None) -> Path:
    res = Results(result_dir)
    cfg, labels, ref = res.cfg, res.labels, res.ref
    lines = [f"# Experiment `{cfg['name']}`", "",
             f"{len(res.runs)} runs, {len(set(r['seed'] for r in res.runs))} seeds per configuration. "
             "Values are means ± 95% confidence interval (Student t).", ""]
    if cfg.get("description"):
        lines += [cfg["description"].strip(), ""]
    for scen in res.scenarios:
        lines += [f"## {scen}", "", "| variant | " + " | ".join(METRICS.get(m, m) for m in res.metrics) + " |",
                  "|---|" + "---:|" * len(res.metrics)]
        for lab in labels:
            cells = [fmt(*mean_ci(res.values(scen, lab, m))) for m in res.metrics]
            lines.append(f"| {'**' + lab + '**' if lab == ref else lab} | " + " | ".join(cells) + " |")
        lines.append("")
        if ref and len(labels) > 1:
            lines += [f"Tests against **{ref}**: Mann-Whitney U, two-sided, Holm-corrected per metric; "
                      "Kruskal-Wallis across all variants.", "",
                      "| metric | Kruskal-Wallis p | " + " | ".join(f"vs {lab}" for lab in labels if lab != ref) + " |",
                      "|---|---:|" + "---:|" * (len(labels) - 1)]
            for m in res.metrics:
                overall, pairwise = res.tests(scen, m)
                lines.append(f"| {METRICS.get(m, m)} | {fmt_p(overall)} | "
                             + " | ".join(fmt_p(p) for p in pairwise.values()) + " |")
            lines.append("")
    (res.dir / "summary.md").write_text("\n".join(lines), encoding="utf-8")

    for fig in cfg.get("figures", []):
        m = fig["metric"]
        data = {lab: [mean_ci(res.values(s, lab, m)) for s in res.scenarios] for lab in labels}
        out = Path(docs_dir) / fig["file"] if docs_dir else res.dir / fig["file"]
        grouped_bars(res.scenarios, data, METRICS.get(m, m), fig.get("title", ""), out,
                     highlight=ref)
    print(f"wrote {res.dir / 'summary.md'}")
    return res.dir / "summary.md"


def dashboard(result_dir: str | Path, docs_dir: str | Path | None = None) -> Path:
    """One page that compares every variant on every metric and scenario of a finished experiment."""
    res = Results(result_dir)
    table: dict[str, dict[str, list[tuple[str, float]]]] = {s: {lab: [] for lab in res.labels} for s in res.scenarios}
    for scen, rows in table.items():
        for m in res.metrics:
            means = [mean_ci(res.values(scen, lab, m))[0] for lab in res.labels]
            gaps = [float("nan")] * len(means) if m in NO_DIRECTION else gap_to_best(means, m in HIGHER_IS_BETTER)
            pvals = res.tests(scen, m)[1] if res.ref else {}
            for lab, mean, gap in zip(res.labels, means, gaps, strict=True):
                rows[lab].append((fmt(mean) + ("*" if pvals.get(lab, 1.0) < ALPHA else ""), gap))
    # a non-breaking space keeps the arrow on the line of the last word
    arrows = ["" if m in NO_DIRECTION else "\u00a0↑" if m in HIGHER_IS_BETTER else "\u00a0↓" for m in res.metrics]
    columns = [METRICS.get(m, m) + arrow for m, arrow in zip(res.metrics, arrows, strict=True)]
    note = (f"Means over {len(set(r['seed'] for r in res.runs))} seeds. ↓ lower is better, ↑ higher is better. "
            "The darker a cell, the further it is from the best value of its scenario.")
    if res.ref:
        note += f" * differs from {res.ref} (Mann-Whitney, Holm-corrected, p < {ALPHA})."
    name = res.cfg["name"]
    out = Path(docs_dir) / f"{name}_dashboard.png" if docs_dir else res.dir / "dashboard.png"
    scorecard(columns, table, f"{name}: every variant on every metric", note, out, highlight=res.ref)
    print(f"wrote {out}")
    return out
