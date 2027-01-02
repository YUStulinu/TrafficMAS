"""Evaluation: metrics, statistics, figures, experiment runner, command line and live view (part 4)."""
import csv
import json
import math

import matplotlib.pyplot as plt
import pytest
import yaml
from scipy import stats

from trafficmas.cli import main, parse_assignments, yaml_file
from trafficmas.config import ROOT
from trafficmas.experiments import analysis, runner
from trafficmas.experiments.analysis import (
    Results,
    add_paired_disruption,
    analyze,
    dashboard,
    gap_to_best,
    holm,
    kruskal_wallis,
    load_runs,
    mann_whitney,
    mean_ci,
    paired_difference,
)
from trafficmas.metrics.collector import co2_grams, jain_index
from trafficmas.metrics.waves import CorridorTrace, GreenWaveProbe
from trafficmas.sim.engine import Simulation
from trafficmas.viz.live import OCC_STOPS, LiveView, occupancy_colour
from trafficmas.viz.plots import SERIES, grouped_bars, seed_pairs

from .conftest import scenario

NAN = float("nan")


@pytest.fixture
def open_figure(monkeypatch):
    """Keeps the figure a test draws open, and returns it."""
    monkeypatch.setattr(plt, "close", lambda fig: None)
    yield plt.gcf
    monkeypatch.undo()
    plt.close("all")


# ------------------------------------------------------------------ metrics
def test_jain_index():
    assert jain_index([5, 5, 5]) == pytest.approx(1.0)
    assert jain_index([1, 0, 0, 0]) == pytest.approx(0.25)
    assert jain_index([]) == jain_index([0, 0]) == 1.0   # nobody waits: nobody is treated unfairly


def test_co2_adds_driving_idling_and_stops():
    assert co2_grams(distance=1000, wait=20, stops=2) == pytest.approx(150 + 10 + 20)


def test_time_in_system_matches_a_head_count():
    """Counting the vehicles present every second gives the same total, vehicles still driving included."""
    sim = Simulation(scenario(rate=4000, duration=300, drain=0), "fixed", seed=2)
    seen = []

    def count(env):
        while True:
            seen.append(len(sim.metrics.active))
            yield env.timeout(1.0)
    sim.env.process(count(sim.env))
    s = sim.run()
    assert s["unfinished"] > 0
    assert s["completed"] + s["unfinished"] == s["spawned"]
    assert s["completion_rate"] == pytest.approx(s["completed"] / s["spawned"])
    assert s["total_time_in_system"] == pytest.approx(sum(seen), rel=0.01)
    assert s["avg_time_in_system"] == pytest.approx(s["total_time_in_system"] / s["spawned"])


def test_ambulances_are_counted_apart_from_the_other_vehicles():
    ev = {"mode": "corridor", "vehicles": [{"depart": 100, "origin": "W0", "dest": "E1"}]}
    sim = Simulation(scenario(rate=1500, duration=300, emergency=ev), "fixed", seed=1)
    s = sim.run()
    assert s["ev_count"] == s["ev_completed"] == 1
    assert s["completed"] == s["spawned"] - 1 == len(sim.metrics.trips)
    assert s["ev_response_time"] == sim.metrics.ev_trips[0]["travel_time"]


def test_ambulance_delay_counts_the_traffic_it_met():
    """The free-flow time is that of an empty road, also for an ambulance that leaves in heavy traffic."""
    ev = {"mode": "none", "vehicles": [{"depart": 300, "origin": "W1", "dest": "E1"}]}
    sim = Simulation(scenario(rate=9000, duration=400, emergency=ev), "fixed", seed=1)
    seen = {}

    def follow(env):
        yield env.timeout(301)
        seen["ambulance"] = next(v for v in sim.metrics.active.values() if v.is_emergency)
    sim.env.process(follow(sim.env))
    s = sim.run()
    route = seen["ambulance"].route
    assert route[-1].v == "E1"
    assert s["ev_delay"] == pytest.approx(s["ev_response_time"] - sum(link.free_time for link in route) / 1.25)


@pytest.mark.parametrize("filled, counts", [(1.0, True), (0.95, True), (0.9, False)])
def test_spillback_is_the_time_links_are_full(filled, counts):
    sim = Simulation(scenario(rate=1, duration=60, drain=0), "fixed", seed=1)
    link = sim.net.links["n0_0->n0_1"]
    link.storage = 100
    link.travellers.update({f"parked{i}": None for i in range(int(filled * 100))})
    s = sim.run()
    assert len(sim.metrics.samples) >= 6   # one every 10 s
    assert s["spillback_link_s"] == (10 * len(sim.metrics.samples) if counts else 0)


# ------------------------------------------------------------------ green waves
def test_probes_do_not_change_the_run():
    plain, watched = (Simulation(scenario(rate=3000, duration=300), "negotiation", seed=4) for _ in range(2))
    probe = GreenWaveProbe(watched)
    CorridorTrace(watched, watched.router.route_from_origin("W0", "E0", 0.0)[0])
    a, b = plain.run(), watched.run()
    a.pop("wall_time"), b.pop("wall_time")
    assert json.dumps(a) == json.dumps(b)
    assert probe.arrivals > 50


def test_lights_that_ignore_the_traffic_have_a_platoon_ratio_near_one():
    ratios = []
    for seed in (1, 2, 3):
        sim = Simulation(scenario(rate=2500, duration=1800), "fixed", seed=seed)
        probe = GreenWaveProbe(sim)
        sim.run()
        ratios.append(probe.summary()["platoon_ratio"])
    assert sum(ratios) / 3 == pytest.approx(1.0, abs=0.12)


@pytest.mark.parametrize("always_green, share", [(True, 1.0), (False, 0.0)])
def test_green_wave_on_an_empty_arterial(always_green, share):
    """One car along three junctions: a wave if every light stays green for it, none if every light is red."""
    net = {"type": "grid", "rows": 1, "cols": 3, "block": 200}
    sim = Simulation(scenario(rate=0.001, duration=200, network=net), "fixed", seed=1,
                     controller_params={"green": 1e9})
    probe = GreenWaveProbe(sim)
    route = sim.router.route_from_origin("W0", "E0", 0.0)[0]
    trace = CorridorTrace(sim, route)
    for link, nxt in zip(route, route[1:], strict=False):
        p = sim.agents[link.v].node.phase_of[link.id, nxt.id]
        sim.agents[link.v].phase = p if always_green else 1 - p
    sim.spawn_vehicle("car", "W0", "E0", "normal")
    sim.run()
    s = probe.summary()
    if always_green:
        assert s["green_arrivals"] == s["wave_share"] == share
        assert s["platoon_ratio"] == pytest.approx(1.0)   # always green: no better than chance
        assert len(trace.legs["car"]) == len(route) and all(trace.green)
    else:   # it never gets past the first light
        assert math.isnan(s["wave_share"]) and math.isnan(s["green_arrivals"])
        assert trace.legs["car"][0][2] is None and not any(trace.green)


@pytest.mark.parametrize("block", [200, 15])   # 15 m takes about a second: some cars arrive before the next look
def test_an_arrival_is_judged_by_the_light_at_that_moment(block):
    """Not by the light one second later, when the junction has already reacted to the vehicle."""
    net = {"type": "grid", "rows": 2, "cols": 3, "block": block}
    sim = Simulation(scenario(rate=2500, duration=600, network=net), "negotiation", seed=3)
    probe = GreenWaveProbe(sim)
    lights, due = {}, []

    def follow(env):
        while env.now <= sim.duration:
            for nid, a in probe.signals.items():
                lights[nid, int(env.now)] = None if a.in_intergreen else a.phase
            for link in sim.net.links.values():
                for v in link.travellers.values():
                    if v.entered_at == env.now and v.idx and link.v != v.dest:
                        phase = sim.net.nodes[link.v].phase_of[link.id, v.route[v.idx + 1].id]
                        due.append((v.stopline_at, link.v, phase))
            yield env.timeout(1.0)
    sim.env.process(follow(sim.env))
    sim.run()
    due = [d for d in due if d[0] < sim.duration + 1]
    assert probe.arrivals == len(due) > 200
    assert probe.on_green == sum(lights[nid, int(t)] == phase for t, nid, phase in due)
    assert probe.on_green != sum(lights.get((nid, math.ceil(t))) == phase for t, nid, phase in due)


def test_waves_command_writes_the_figure(monkeypatch, open_figure, tmp_path):
    f = tmp_path / "s.yaml"
    f.write_text(yaml.safe_dump(scenario(rate=2000, duration=200, drain=100)), encoding="utf-8")
    out = tmp_path / "w.png"
    args = ["waves", str(f), "--controllers", "fixed", "--dest", "E1", "--start-at", "60", "--minutes", "2"]
    main([*args, "--out", str(out)])
    assert out.stat().st_size
    ax, = open_figure().axes
    moving = [line for line in ax.lines if len(set(line.get_ydata())) > 1]
    red = [line for line in ax.lines if line.get_color() == SERIES[7]]
    assert len(moving) > 5 and red   # vehicles on their way, and lights that stop them
    with pytest.raises(SystemExit, match="unknown node"):
        main([*args, "--origin", "nowhere", "--out", str(out)])


def test_without_traffic_info_nobody_leaves_the_usual_route():
    cfg = yaml.safe_load((ROOT / "experiments" / "ablation.yaml").read_text(encoding="utf-8"))
    variant = next(v for v in cfg["variants"] if v["label"] == "no_traffic_info")
    net = {"type": "grid", "rows": 4, "cols": 4, "block": 200}
    sims = [Simulation(scenario(rate=16000, duration=400, network=net), "negotiation_coord", seed=1, overrides=o)
            for o in (variant["overrides"], None)]
    without, full = (sim.run() for sim in sims)
    assert without["avg_reroutes"] == 0 < full["avg_reroutes"]
    assert "msg_congestion" not in without and "msg_intention" not in without


# ------------------------------------------------------------------ statistics
def test_mean_ci_is_the_student_interval():
    xs = [4.0, 7.0, 6.0, 9.0]
    m, half = mean_ci([*xs, NAN])   # a run without a value is ignored
    assert (m - half, m + half) == pytest.approx(stats.t.interval(0.95, 3, loc=6.5, scale=stats.sem(xs)))
    m, half = mean_ci([3.0])   # "3.00 ± 0.00" would claim that one run is certain
    assert m == 3.0 and math.isnan(half)
    assert analysis.fmt(m, half) == "3.00"
    assert all(math.isnan(x) for x in mean_ci([]))


def test_holm_textbook_example():
    assert holm([0.01, 0.04, 0.03, 0.005]) == pytest.approx([0.03, 0.06, 0.06, 0.02])


def test_holm_ignores_tests_that_were_not_run():
    adj = holm([NAN, 0.01, 0.04])
    assert math.isnan(adj[0])
    assert adj[1:] == pytest.approx([0.02, 0.04])


def test_equal_samples_do_not_differ_and_missing_ones_are_not_tested():
    zeros = [0.0] * 10
    assert mann_whitney(zeros, zeros) == kruskal_wallis([zeros, zeros]) == 1.0
    assert mann_whitney(zeros, [1.0] * 10) < 0.001
    assert math.isnan(mann_whitney(zeros, []))
    assert math.isnan(kruskal_wallis([zeros, []]))


def test_pairing_the_seeds_finds_what_the_spread_between_them_hides():
    """Like the ambulances in Craiova: the seeds differ by far more than the two variants do."""
    corridor = {seed: 10.0 * seed for seed in range(1, 11)}
    none = {seed: x + (4.0 if seed % 2 else 6.0) for seed, x in corridor.items()}
    assert mann_whitney(list(none.values()), list(corridor.values())) > 0.5
    d = paired_difference(none, corridor)
    assert d.p == pytest.approx(stats.ttest_rel(list(none.values()), list(corridor.values())).pvalue)
    assert d.p < 0.001 and d[:1] + d[2:4] == (5.0, 10, 0)
    assert 0 < d.mean - d.ci
    assert paired_difference(corridor, none).mean == -5.0


def test_paired_difference_uses_only_the_seeds_both_variants_have():
    d = paired_difference({1: 5.0, 2: 7.0, 9: 1e6}, {2: 4.0, 1: 4.0, 3: -1e6})
    assert (d.mean, d.higher, d.lower) == (2.0, 2, 0)
    assert paired_difference({1: 3.0, 2: 4.0}, {1: 3.0, 2: 4.0}).p == 1.0   # identical runs
    single, none = paired_difference({1: 3.0}, {1: 2.0}), paired_difference({1: 3.0}, {2: 2.0})
    assert single.mean == 1.0 and math.isnan(single.p) and math.isnan(none.mean)


def test_differences_are_corrected_for_the_number_of_variants(tmp_path):
    ref = [float(i) for i in range(10)]
    better = [x - 1 - 0.1 * (i % 3) for i, x in enumerate(ref)]
    runs = {"full": {"avg_queue": ref}, "a": {"avg_queue": better}, "b": {"avg_queue": ref}, "c": {"avg_queue": ref}}
    found = Results(finished(tmp_path, runs, reference="full")).differences("town", "avg_queue")
    alone = paired_difference(dict(enumerate(better)), dict(enumerate(ref))).p
    assert list(found) == ["a", "b", "c"]
    assert found["a"].p == pytest.approx(3 * alone)
    assert found["b"].p == 1.0


def test_difference_text_keeps_two_digits_of_the_interval():
    def text(*values):
        return analysis.fmt_difference(analysis.Difference(*values))
    assert text(9.337, 3.262, 10, 0, 0.0006) == "+9.3 ± 3.3 (10↑ 0↓)*"
    assert text(-0.000924, 0.00048, 1, 9, 0.2) == "-0.00092 ± 0.00048 (1↑ 9↓)"
    assert text(-121.4, 19.2, 0, 10, 0.001) == "-121 ± 19 (0↑ 10↓)*"
    assert text(0.0, 0.0, 0, 0, 1.0) == "identical"
    assert text(1.5, NAN, 1, 0, NAN) == "+1.50 (1↑ 0↓)"
    assert text(NAN, NAN, 0, 0, NAN) == "-"


def test_gap_to_best():
    assert gap_to_best([50.0, 100.0, 75.0]) == pytest.approx([0, 0.5, 0.25])
    assert gap_to_best([0.5, 1.0], higher_is_better=True) == pytest.approx([0.5, 0])
    assert gap_to_best([0.0, 978.0, 0.0]) == [0, 1, 0]             # the best value is zero
    assert gap_to_best([-60.0, 40.0]) == pytest.approx([0, 1])     # a metric that can be negative
    assert gap_to_best([0.0, 0.0]) == [0, 0]
    assert math.isnan(gap_to_best([NAN, 1.0])[0])


def test_disruption_compares_a_run_with_its_twin_without_ambulances():
    def run(label, seed, total, evs):
        return {"scenario": "s", "label": label, "seed": seed, "total_time_in_system": total, "ev_count": evs}
    rows = [run("fixed/corridor", 1, 1500.0, 2.0), run("fixed/no_ev", 1, 1000.0, 0.0),
            run("fixed/corridor", 2, 900.0, 2.0), run("fixed/no_ev", 2, 1000.0, 0.0),
            run("other/corridor", 1, 1500.0, 2.0)]
    add_paired_disruption(rows, "/no_ev")
    assert [r.get("disruption_per_ev") for r in rows] == [250.0, None, -50.0, None, None]


# ------------------------------------------------------------------ tables and figures
def finished(folder, runs, **cfg):
    """A results folder as the runner leaves it. `runs`: variant -> metric -> one value per seed."""
    rows = [{"scenario": "town", "label": lab, "seed": seed + 1, **{m: xs[seed] for m, xs in metrics.items()}}
            for lab, metrics in runs.items() for seed in range(len(next(iter(metrics.values()))))]
    metrics = list(dict.fromkeys(m for r in rows for m in r if m not in ("scenario", "label", "seed")))
    cfg = {"name": "demo", "variants": [{"label": lab} for lab in runs], "metrics": metrics, **cfg}
    (folder / "experiment.yaml").write_text(yaml.safe_dump(cfg), encoding="utf-8")
    with open(folder / "runs.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["scenario", "label", "seed", *metrics])
        w.writeheader()
        w.writerows(rows)
    return folder


ZEROS = [0.0] * 10
RUNS = {"full": {"spillback_link_s": ZEROS, "ev_delay": [NAN] * 10},
        "no_bids": {"spillback_link_s": ZEROS, "ev_delay": [NAN] * 10},
        "no_commitment": {"spillback_link_s": [46000.0 + i for i in range(10)], "ev_delay": [NAN] * 10}}


def test_identical_variants_do_not_hide_a_real_difference(tmp_path):
    """SciPy's NaN for two all-zero samples used to turn every other p-value of the row into 1."""
    overall, p = Results(finished(tmp_path, RUNS, reference="full")).tests("town", "spillback_link_s")
    assert overall < 0.001
    assert p["no_bids"] == 1.0
    assert p["no_commitment"] < 0.001


def test_summary_table(tmp_path):
    lines = analyze(finished(tmp_path, RUNS, reference="full")).read_text(encoding="utf-8").splitlines()
    assert "30 runs, 10 seeds per configuration" in lines[2]
    assert "| **full** | 0.00 ± 0.00 | - |" in lines
    assert "| no_commitment | 46004 ± 2 | - |" in lines
    # nothing was measured, so nothing was tested: not "p = 1", which reads as "no difference"
    assert "| Ambulance delay vs. free flow (s) | - | - | - |" in lines
    assert "| Spillback (link-seconds) | identical | +46004.5 ± 2.2 (10↑ 0↓)* |" in lines
    assert "| Ambulance delay vs. free flow (s) | - | - |" in lines


def test_one_seed_gives_values_without_intervals_or_tests(tmp_path):
    runs = {lab: {"avg_queue": [x]} for lab, x in (("full", 2.0), ("no_bids", 3.0))}
    figures = [{"metric": "avg_queue", "file": "bars.png"},
               {"metric": "avg_queue", "file": "pairs.png", "pair": ["full", "no_bids"]}]
    summary = analyze(finished(tmp_path, runs, reference="full", figures=figures))
    lines = summary.read_text(encoding="utf-8").splitlines()
    assert "| no_bids | 3.00 |" in lines
    assert "| Avg. queue per approach (veh) | +1.00 (1↑ 0↓) |" in lines
    assert (tmp_path / "bars.png").stat().st_size and (tmp_path / "pairs.png").stat().st_size


def test_runs_of_the_paired_baseline_are_not_a_variant(tmp_path):
    runs = {f"fixed/{mode}": {"total_time_in_system": [t + i for i in range(3)], "ev_count": [n] * 3}
            for mode, t, n in [("corridor", 1200.0, 2.0), ("no_ev", 1000.0, 0.0)]}
    res = Results(finished(tmp_path, runs, paired_baseline="/no_ev", metrics=["disruption_per_ev"]))
    assert res.labels == ["fixed/corridor"]
    assert res.values("town", "fixed/corridor", "disruption_per_ev") == [100.0] * 3


def test_bars_below_zero_are_visible(open_figure, tmp_path):
    data = {"none": [(73.0, 165.0), (3.0, 303.0)], "corridor": [(5533.0, 948.0), (-6354.0, 6562.0)]}
    grouped_bars(["grid", "craiova"], data, "extra delay", "", tmp_path / "f.png")
    for g, ax in enumerate(open_figure().axes):
        low, high = ax.get_ylim()
        assert all(low < m - ci and m + ci < high for m, ci in (series[g] for series in data.values()))


def test_seed_pairs_draw_one_line_per_common_seed(open_figure, tmp_path):
    first, second = {1: 30.0, 2: 40.0, 3: 20.0, 4: 99.0}, {1: 20.0, 2: 45.0, 3: 10.0}
    seed_pairs({"grid": (first, second), "craiova": ({}, {})}, ("negotiation_coord/none", "negotiation_coord/corridor"),
               "delay", "", tmp_path / "f.png")
    ax, empty = open_figure().axes
    left, right = (label.get_window_extent() for label in ax.get_xticklabels())
    assert left.x1 < right.x0   # the names do not run into each other
    *seeds, mean = [tuple(line.get_ydata()) for line in ax.lines]
    assert seeds == [(30.0, 20.0), (40.0, 45.0), (20.0, 10.0)] and mean == (30.0, 25.0)
    assert ax.get_title(loc="left") == "grid: lower in 2 of 3 seeds"
    assert ax.lines[0].get_color() == ax.lines[2].get_color() != ax.lines[1].get_color()
    assert ax.get_ylim()[0] == 0 and not empty.lines
    assert len(open_figure().legends[0].get_texts()) == 3


def test_a_tied_seed_is_not_drawn_as_a_win(open_figure, tmp_path):
    seed_pairs({"grid": ({1: 30.0, 2: 40.0, 3: 20.0}, {1: 20.0, 2: 45.0, 3: 20.0})}, ("a", "b"), "delay", "",
               tmp_path / "f.png")
    ax, = open_figure().axes
    assert len({line.get_color() for line in ax.lines}) == 4   # lower, higher, equal, mean
    assert ax.get_title(loc="left") == "grid: lower in 1 of 3 seeds"
    assert "one seed, equal" in [t.get_text() for t in open_figure().legends[0].get_texts()]


def test_missing_values_are_left_out_and_axes_start_at_zero(open_figure, tmp_path):
    grouped_bars(["grid"], {"a": [(5.0, 9.0)], "b": [(NAN, NAN)]}, "delay", "", tmp_path / "f.png")
    ax, = open_figure().axes
    assert len(ax.patches) == 1
    assert ax.get_ylim()[0] == 0
    assert [t.get_text() for t in open_figure().legends[0].get_texts()] == ["a", "b"]


@pytest.mark.parametrize("n", [2, 7])
def test_legend_stays_inside_the_figure(open_figure, tmp_path, n):
    data = {f"negotiation_coord/variant_{i}": [(1.0, 0.1)] for i in range(n)}
    grouped_bars(["grid"], data, "delay", "", tmp_path / "f.png")
    fig = open_figure()
    legend, = fig.legends
    box = legend.get_window_extent()
    assert 0 <= box.x0 and box.x1 <= fig.bbox.width
    assert box.y1 <= fig.axes[0].get_window_extent().y0


def test_dashboard_marks_what_differs_from_the_reference(monkeypatch, tmp_path):
    drawn = {}
    monkeypatch.setattr(analysis, "scorecard", lambda columns, table, *a, **kw: drawn.update(table, columns=columns))
    dashboard(finished(tmp_path, RUNS, reference="full"))
    assert drawn["town"]["full"][0] == drawn["town"]["no_bids"][0] == ("0.00", 0.0)
    assert drawn["town"]["no_commitment"][0] == ("46004*", 1.0)
    text, gap = drawn["town"]["full"][1]   # no ambulances: no value and no shade
    assert text == "-" and math.isnan(gap)
    assert drawn["columns"][0].endswith("↓")


def test_figures_go_to_the_docs_folder(tmp_path):
    results = tmp_path / "results"
    results.mkdir()
    finished(results, RUNS, reference="full", figures=[{"metric": "spillback_link_s", "file": "spill.png"}])
    docs = tmp_path / "docs"
    main(["analyze", str(results), "--docs", str(docs)])
    main(["dashboard", str(results), "--docs", str(docs)])
    main(["dashboard", str(results)])
    assert sorted(p.name for p in docs.iterdir()) == ["demo_dashboard.png", "spill.png"]
    assert (results / "dashboard.png").stat().st_size > 0


# ------------------------------------------------------------------ experiment runner
def test_expand_lists_every_scenario_variant_and_seed():
    cfg = {"scenarios": ["a", "b"], "variants": [{"label": "x", "controller": "fixed", "params": {"green": 20}}],
           "controllers": ["actuated"], "seeds": [3, 5]}
    jobs = runner.expand(cfg)
    assert [(j["scenario"], j["label"], j["seed"]) for j in jobs] == [
        (s, v, seed) for s in "ab" for v in ("x", "actuated") for seed in (3, 5)]
    assert jobs[0]["params"] == {"green": 20} and jobs[2]["params"] == {}
    assert [j["seed"] for j in runner.expand({**cfg, "seeds": 2})][:2] == [1, 2]


@pytest.mark.parametrize("change, message", [
    ({"seeds": [1, 2, 1]}, "every seed .* repeated: \\[1\\]"),
    ({"controllers": ["fixed", "fixed"]}, "every label .*'fixed'"),
    ({"scenarios": ["a/town.yaml", "b/town.yaml"]}, "every scenario name .*'town'"),
    ({"name": "../elsewhere"}, "folder in results"),
    ({"name": ".."}, "folder in results"),
])
def test_an_experiment_that_would_mix_up_its_results_is_refused(monkeypatch, tmp_path, change, message):
    for folder in ("a", "b"):
        (tmp_path / folder).mkdir()
        (tmp_path / folder / "town.yaml").write_text("demand: {rate: 10}", encoding="utf-8")
    cfg = {"name": "tiny", "scenarios": ["a/town.yaml"], "controllers": ["fixed"], "seeds": 2, **change}
    (tmp_path / "tiny.yaml").write_text(yaml.safe_dump(cfg), encoding="utf-8")
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(runner, "ROOT", tmp_path)
    with pytest.raises(ValueError, match=message):
        runner.run_experiment("tiny.yaml", workers=1)
    assert not (tmp_path / "results").exists()


def test_figures_cannot_be_written_outside_their_folder(tmp_path):
    results = tmp_path / "results"
    results.mkdir()
    for name in ("../out.png", str(tmp_path / "out.png")):
        finished(results, RUNS, figures=[{"metric": "spillback_link_s", "file": name}])
        with pytest.raises(ValueError, match="outside"):
            analyze(results)
    finished(results, RUNS, name="../../demo")
    with pytest.raises(ValueError, match="outside"):
        dashboard(results, docs_dir=tmp_path / "docs")
    assert [p.name for p in tmp_path.iterdir()] == ["results"]


def test_a_saved_run_can_be_repeated_from_its_scenario_variant_and_seed(monkeypatch, tmp_path):
    town = tmp_path / "town.yaml"
    town.write_text(yaml.safe_dump(scenario(rate=1500, duration=120, drain=300)), encoding="utf-8")
    cfg = {"name": "tiny", "scenarios": [str(town)], "controllers": ["fixed", "negotiation_coord"], "seeds": 2}
    (tmp_path / "tiny.yaml").write_text(yaml.safe_dump(cfg), encoding="utf-8")
    monkeypatch.setattr(runner, "ROOT", tmp_path)   # keeps the published results/ out of it
    out = runner.run_experiment(tmp_path / "tiny.yaml", workers=2)
    rows, jobs = load_runs(out / "runs.csv"), runner.expand(cfg)
    assert [(r["label"], r["seed"]) for r in rows] == [(j["label"], j["seed"]) for j in jobs]
    again = runner.run_job(jobs[-1])
    numbers = {k: v for k, v in again.items() if isinstance(v, (int, float)) and v == v and k != "wall_time"}
    assert len(numbers) > 25
    assert {k: rows[-1][k] for k in numbers} == numbers


def test_a_trial_with_fewer_seeds_leaves_the_saved_results_alone(monkeypatch, tmp_path):
    """`--seeds 2` used to replace the ten seeds the report is based on."""
    saved = tmp_path / "results" / "tiny"
    saved.mkdir(parents=True)
    (saved / "runs.csv").write_text("the saved runs", encoding="utf-8")
    town = tmp_path / "town.yaml"
    town.write_text(yaml.safe_dump(scenario(rate=600, duration=60, drain=120)), encoding="utf-8")
    cfg = {"name": "tiny", "scenarios": [str(town)], "controllers": ["fixed"], "seeds": 2}
    (tmp_path / "tiny.yaml").write_text(yaml.safe_dump(cfg), encoding="utf-8")
    monkeypatch.setattr(runner, "ROOT", tmp_path)
    main(["experiment", str(tmp_path / "tiny.yaml"), "--seeds", "1", "--workers", "1"])
    trial = tmp_path / "results" / "trials" / "tiny_1_seeds"
    assert len(load_runs(trial / "runs.csv")) == 1 and (trial / "summary.md").exists()
    assert (saved / "runs.csv").read_text(encoding="utf-8") == "the saved runs"
    assert runner.run_experiment(tmp_path / "tiny.yaml", workers=1, seeds=2) == saved   # what the file asks for


@pytest.mark.parametrize("stop_at", ["second run", "writing"])
def test_an_interrupted_experiment_leaves_the_saved_results_alone(monkeypatch, tmp_path, stop_at):
    done = []

    class Pool:
        """Runs the jobs here, one at a time, and stops in the middle of the second one."""
        def __init__(self, **kw): ...
        def __enter__(self): return self
        def __exit__(self, *exc): ...

        def map(self, run, jobs, chunksize):
            for job in jobs:
                if done and stop_at == "second run":
                    raise KeyboardInterrupt
                done.append(job["seed"])
                yield {"scenario": "town", "label": job["label"], "seed": job["seed"]}

    def crash(*args):
        raise KeyboardInterrupt
    if stop_at == "writing":
        monkeypatch.setattr(runner.os, "replace", crash)
    saved = tmp_path / "results" / "demo"
    saved.mkdir(parents=True)
    finished(saved, RUNS)
    before = {p.name: p.read_bytes() for p in saved.iterdir()}
    (tmp_path / "town.yaml").write_text("demand: {rate: 10}", encoding="utf-8")
    cfg = {"name": "demo", "scenarios": [str(tmp_path / "town.yaml")], "controllers": ["fixed"], "seeds": 3}
    (tmp_path / "demo.yaml").write_text(yaml.safe_dump(cfg), encoding="utf-8")
    monkeypatch.setattr(runner, "ROOT", tmp_path)
    monkeypatch.setattr(runner, "ProcessPoolExecutor", Pool)
    with pytest.raises(KeyboardInterrupt):
        runner.run_experiment(tmp_path / "demo.yaml")
    assert done == ([1] if stop_at == "second run" else [1, 2, 3])
    assert {p.name: p.read_bytes() for p in saved.iterdir()} == before


# ------------------------------------------------------------------ command line
@pytest.mark.parametrize("args, message", [
    (["run", "scenarios/nope.yaml"], "no such file: scenarios/nope.yaml"),
    (["experiment", "experiments/nope.yaml"], "no such file: experiments/nope.yaml"),
    (["experiment", "experiments/main.yaml", "--seeds", "0"], "from 1 up"),
    (["analyze", "results/nope"], "no finished experiment in results/nope"),
    (["dashboard", "results"], "no finished experiment in results"),
    (["compare", "scenarios/grid_light.yaml", "--controllers", "fixd"], "invalid choice: 'fixd'"),
])
def test_a_mistyped_name_gives_one_clear_line(capsys, args, message):
    with pytest.raises(SystemExit) as stop:
        main(args)
    assert stop.value.code == 2
    assert message in capsys.readouterr().err.splitlines()[-1]


def test_files_are_found_from_any_folder(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    assert yaml_file("scenarios/grid_light.yaml") == "scenarios/grid_light.yaml"


def test_compare_prints_the_mean_of_every_controller(capsys, tmp_path):
    town = tmp_path / "town.yaml"
    cfg = scenario(rate=900, duration=120, drain=300)
    town.write_text(yaml.safe_dump(cfg), encoding="utf-8")
    main(["compare", str(town), "--seeds", "2", "--controllers", "fixed", "actuated"])
    _, header, *rows = capsys.readouterr().out.splitlines()
    assert header.split()[:4] == ["controller", "time", "in", "system"]
    assert [r.split()[0] for r in rows] == ["fixed", "actuated"]
    mean = sum(Simulation(cfg, "fixed", seed=s).run()["avg_time_in_system"] for s in (1, 2)) / 2
    assert rows[0].split()[1] == f"{mean:.2f}"
    assert rows[0].split()[6] == "-"   # no ambulances


def test_assignments_build_nested_overrides():
    assert parse_assignments(["bus.loss=0.3", "bus.latency=1", "credits=false"]) == {
        "bus": {"loss": 0.3, "latency": 1}, "credits": False}
    assert parse_assignments(None) == {}


def test_a_parameter_without_a_value_is_refused():
    with pytest.raises(SystemExit, match="key=value"):   # it used to switch the credits off
        parse_assignments(["credits"])


def test_json_output_is_valid_json(capsys, tmp_path):
    town = tmp_path / "town.yaml"
    town.write_text(yaml.safe_dump(scenario(rate=600, duration=60, drain=300)), encoding="utf-8")
    main(["run", str(town), "-c", "fixed", "--json"])

    def refuse(constant):
        raise AssertionError(f"{constant} is not valid JSON")
    out = json.loads(capsys.readouterr().out, parse_constant=refuse)
    assert out["ev_response_time"] is None   # no ambulances
    assert out["completed"] > 0


# ------------------------------------------------------------------ live view
def test_occupancy_colour_runs_from_empty_to_full():
    assert [occupancy_colour(r) for r, _ in OCC_STOPS] == [c for _, c in OCC_STOPS]
    assert occupancy_colour(-1) == OCC_STOPS[0][1] and occupancy_colour(2) == OCC_STOPS[-1][1]
    for (r0, c0), (r1, c1) in zip(OCC_STOPS, OCC_STOPS[1:], strict=False):   # halfway between two stops
        middle = [(a + b) / 2 for a, b in zip(c0, c1, strict=True)]
        assert occupancy_colour((r0 + r1) / 2) == pytest.approx(middle, abs=1)


@pytest.mark.parametrize("start_at", [0, 150])
def test_watching_a_run_does_not_change_it(monkeypatch, start_at):
    """Same traffic, and the same end: a view that skipped the start used to run on past it."""
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    cfg = scenario(rate=1500, duration=200, drain=300)
    plain = Simulation(cfg, "negotiation_coord", seed=1).run()
    sim = Simulation(cfg, "negotiation_coord", seed=1)
    seen = LiveView(sim, headless=True, fps=1000, speed=2000, start_at=start_at).run()
    assert seen["sim_time"] == pytest.approx(plain["sim_time"], abs=2.0)   # it moves in steps of 2 s
    for key in ("completed", "avg_travel_time", "avg_wait_time", "avg_time_in_system"):
        assert seen[key] == plain[key]


def test_recording_writes_one_frame_per_simulated_second(monkeypatch, tmp_path):
    from PIL import Image
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    ev = {"mode": "corridor", "vehicles": [{"depart": 5, "origin": "W0", "dest": "E1"}]}
    sim = Simulation(scenario(rate=3000, emergency=ev), "negotiation_coord", seed=1)
    LiveView(sim, record=str(tmp_path / "demo.gif"), record_seconds=6, headless=True, start_at=10).run()
    assert sim.env.now == 16
    with Image.open(tmp_path / "demo.gif") as gif:
        assert gif.n_frames == 6
