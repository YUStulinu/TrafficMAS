"""Static figures for the report and the README (Matplotlib)."""
from __future__ import annotations

import math
import textwrap
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap  # noqa: E402
from matplotlib.lines import Line2D  # noqa: E402
from matplotlib.patches import Patch, Rectangle  # noqa: E402

from trafficmas.metrics.waves import STOP  # noqa: E402

# Categorical palette in a fixed order: a variant keeps its colour in every figure.
SERIES = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300", "#6250d6", "#e34948"]
SURFACE = "#fcfcfb"
TEXT = "#0b0b0b"
TEXT_2 = "#52514e"
GRID = "#e4e3df"
# One hue from light to dark, for the distance to the best value in the dashboard.
GAP_SHADES = LinearSegmentedColormap.from_list("gap", ["#fdf3ec", "#f9c9ae", "#f29a6e", "#dd6531", "#a8431a"])


def _style(ax) -> None:
    ax.set_facecolor(SURFACE)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    for side in ("left", "bottom"):
        ax.spines[side].set_color(GRID)
    ax.tick_params(colors=TEXT_2, labelsize=9)
    ax.yaxis.grid(True, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def _legend_below(fig, handles: list[Patch]) -> int:
    """Legend under the panels, in as many rows as it takes to stay inside the figure. Returns the rows."""
    n = len(handles)
    for rows in range(1, n + 1):
        legend = fig.legend(handles=handles, frameon=False, fontsize=8, ncol=math.ceil(n / rows), loc="lower center",
                            labelcolor=TEXT_2)
        if rows == n or legend.get_window_extent().width <= fig.bbox.width:
            break
        legend.remove()
    return rows


def grouped_bars(groups: list[str], data: dict[str, list[tuple[float, float]]], ylabel: str, title: str,
                 out: Path, highlight: str | None = None) -> None:
    """Small multiples: one panel per group (scenario) with its own y axis, one bar per series.

    Whiskers are 95% confidence intervals. Scenarios differ by an order of magnitude,
    so a shared axis would flatten the differences that matter inside each one. The axes
    start at zero unless the metric can be negative; a series without data leaves a gap.
    """
    labels = list(data)
    n = len(labels)
    cols = len(groups)
    signed = any(m < 0 for series in data.values() for m, _ in series)
    styles = [{"facecolor": SERIES[i % len(SERIES)], "edgecolor": TEXT if lab == highlight else SURFACE,
               "linewidth": 1.2 if lab == highlight else 0.6} for i, lab in enumerate(labels)]
    fig, axes = plt.subplots(1, cols, figsize=(max(6.5, 2.3 * cols + 0.4 * n), 3.9), dpi=150, squeeze=False)
    fig.patch.set_facecolor(SURFACE)
    for g, ax in enumerate(axes[0]):
        _style(ax)
        for i, lab in enumerate(labels):
            m, c = data[lab][g]
            if not math.isnan(m):
                ax.bar(i, m, 0.82, yerr=c, error_kw={"ecolor": TEXT_2, "elinewidth": 0.9, "capsize": 2}, **styles[i])
        ax.set_xticks([])
        ax.set_xlabel(groups[g], color=TEXT, fontsize=9)
        low, high = ax.get_ylim()
        ax.set_ylim(low * 1.05 if signed else 0, high * 1.05)
        if signed:
            ax.axhline(0, color=TEXT_2, linewidth=0.8)
    axes[0][0].set_ylabel(ylabel, color=TEXT_2, fontsize=9)
    if title:
        fig.suptitle(title, color=TEXT, fontsize=11, x=0.01, ha="left")
    rows = _legend_below(fig, [Patch(label=lab, **style) for lab, style in zip(labels, styles, strict=True)])
    fig.tight_layout(rect=(0, 0.03 + 0.05 * rows, 1, 0.95))
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, facecolor=SURFACE)
    plt.close(fig)


def seed_pairs(panels: dict[str, tuple[dict, dict]], names: tuple[str, str], ylabel: str, title: str, out: Path,
               keys: tuple[str, str, str, str] = ("one seed, lower on the right", "one seed, higher on the right",
                                                  "one seed, equal", "mean"),
               verdict: str = "lower in {lower} of {n} seeds") -> None:
    """Two variants, one panel per scenario, one line per seed from its value in the first to that in the second.

    A panel is a pair of seed -> value dicts. The lines show what two bars with overlapping whiskers
    hide: whether the second variant wins in every seed, or only on average.
    """
    styles = [(SERIES[0], 1.2, 4), (SERIES[1], 1.2, 4), (TEXT_2, 1.2, 4), (TEXT, 2.6, 7)]
    fig, axes = plt.subplots(1, len(panels), figsize=(max(6.5, 3.3 * len(panels)), 4.0), dpi=150, squeeze=False)
    fig.patch.set_facecolor(SURFACE)
    for (scenario, (first, second)), ax in zip(panels.items(), axes[0], strict=True):
        _style(ax)
        pairs = [(first[seed], second[seed]) for seed in first if seed in second]
        lower = sum(b < a for a, b in pairs)
        for a, b in pairs:
            color, width, size = styles[0 if b < a else 1 if b > a else 2]
            ax.plot([0, 1], [a, b], color=color, linewidth=width, marker="o", markersize=size, alpha=0.75)
        if pairs:
            color, width, size = styles[3]
            ax.plot([0, 1], [sum(side) / len(pairs) for side in zip(*pairs, strict=True)], color=color, linewidth=width,
                    marker="o", markersize=size, zorder=4)
        ax.set_xlim(-0.3, 1.3)
        ax.set_ylim(min(0, ax.get_ylim()[0]), ax.get_ylim()[1])
        ax.set_xticks([0, 1], [name.replace("/", "/\n") for name in names], color=TEXT)
        ax.set_title(f"{scenario}: {verdict.format(lower=lower, n=len(pairs))}", color=TEXT, fontsize=9.5, loc="left")
    axes[0][0].set_ylabel(ylabel, color=TEXT_2, fontsize=9)
    if title:
        fig.suptitle(title, color=TEXT, fontsize=11, x=0.01, ha="left")
    used = {color for ax in axes[0] for color in (line.get_color() for line in ax.lines)}
    fig.legend(handles=[Line2D([], [], color=c, linewidth=w, marker="o", markersize=m, label=key)
                        for (c, w, m), key in zip(styles, keys, strict=True) if c in used],
               frameon=False, fontsize=8, ncol=4, loc="lower center", labelcolor=TEXT_2)
    fig.tight_layout(rect=(0, 0.06, 1, 0.97))
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, facecolor=SURFACE)
    plt.close(fig)


def time_series(series: dict[str, tuple[list[float], list[float]]], ylabel: str, title: str, out: Path,
                xlabel: str = "simulation time (min)") -> None:
    fig, ax = plt.subplots(figsize=(7.0, 3.6), dpi=150)
    fig.patch.set_facecolor(SURFACE)
    _style(ax)
    for i, (lab, (xs, ys)) in enumerate(series.items()):
        ax.plot(xs, ys, color=SERIES[i % len(SERIES)], linewidth=1.8, label=lab)
    ax.set_xlabel(xlabel, color=TEXT_2, fontsize=9)
    ax.set_ylabel(ylabel, color=TEXT_2, fontsize=9)
    if title:
        ax.set_title(title, color=TEXT, fontsize=11, loc="left")
    ax.legend(frameon=False, fontsize=8, labelcolor=TEXT_2)
    fig.tight_layout()
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, facecolor=SURFACE)
    plt.close(fig)


def time_space(panels: dict[str, tuple[dict, list]], positions: list[float], names: list[str],
               window: tuple[float, float], title: str, out: Path, xlabel: str = "simulation time (min)",
               ylabel: str = "distance (m)",
               keys: tuple[str, str, str] = ("crosses 2 or more of these junctions in a row without a stop",
                                             "other vehicles", "red light")) -> None:
    """Time-space diagram, one panel per controller: a slope is a moving vehicle, a flat line a waiting one.

    A panel is the (legs, green) of a `CorridorTrace`. `positions` are the distances of the ends of
    its links from the start, `names` the junctions at the ends of all links but the last.
    """
    t0, t1 = window
    n = len(panels)
    fig, axes = plt.subplots(n, 1, figsize=(8.0, 2.7 * n + 0.7), dpi=150, sharex=True, squeeze=False)
    fig.patch.set_facecolor(SURFACE)
    for (label, (legs, green)), ax in zip(panels.items(), axes[:, 0], strict=True):
        _style(ax)
        ax.yaxis.grid(False)
        for trip in legs.values():
            pts, row, best = [], 0, 0
            for i, (entered, reached, left) in sorted(trip.items()):
                start = positions[i - 1] if i else 0.0
                pts += [(entered, start), (reached, positions[i]), (reached if left is None else left, positions[i])]
                if i < len(names) and left is not None:
                    row = row + 1 if left - reached < STOP else 0
                    best = max(best, row)
            if pts[-1][0] >= t0 and pts[0][0] <= t1:
                wave = best >= 2
                ax.plot([t / 60 for t, _ in pts], [y for _, y in pts], color=SERIES[0] if wave else "#b3b1aa",
                        linewidth=1.3 if wave else 0.6, zorder=3 if wave else 2)
        for y, intervals in zip(positions, green, strict=False):   # red is what lies between the greens
            ends = [t0, *(t for interval in intervals for t in interval), t1]
            for a, b in zip(ends[::2], ends[1::2], strict=True):
                if a < b and b > t0 and a < t1:
                    ax.plot([max(a, t0) / 60, min(b, t1) / 60], [y, y], color=SERIES[7], linewidth=3,
                            solid_capstyle="butt", zorder=4)
        ax.set_xlim(t0 / 60, t1 / 60)
        ax.set_ylim(0, positions[-1])
        ax.set_yticks(positions[:-1], names)
        ax.set_title(label, color=TEXT, fontsize=9.5, loc="left")
        ax.set_ylabel(ylabel, color=TEXT_2, fontsize=9)
    axes[-1, 0].set_xlabel(xlabel, color=TEXT_2, fontsize=9)
    fig.suptitle(title, color=TEXT, fontsize=11, x=0.01, ha="left")
    styles = [(SERIES[0], 1.3), ("#b3b1aa", 0.8), (SERIES[7], 3)]
    fig.legend(handles=[Line2D([], [], color=c, linewidth=w, label=k) for (c, w), k in zip(styles, keys, strict=True)],
               frameon=False, fontsize=8, ncol=3, loc="lower center", labelcolor=TEXT_2)
    fig.tight_layout(rect=(0, 0.04, 1, 0.98))
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, facecolor=SURFACE)
    plt.close(fig)


def scorecard(columns: list[str], groups: dict[str, dict[str, list[tuple[str, float]]]], title: str, note: str,
              out: Path, highlight: str | None = None) -> None:
    """Every series on every metric in one table, shaded by how far a value is from the best of its group.

    `groups` maps a scenario to its series and a series to one (text, gap) cell per column. A gap
    of 0 is the best value and 1 the furthest from it; NaN leaves the cell unshaded. The shade
    follows the square root of the gap, so that differences of a few per cent stay visible.
    """
    longest = max(len(lab) for rows in groups.values() for lab in rows)
    margin, gutter, col_w, row_h = 0.3, 0.075 * longest + 0.25, 1.15, 0.27   # inches, as everything below
    left = margin + gutter
    width = left + col_w * len(columns) + margin
    note = textwrap.fill(note, int((width - 2 * margin) * 14.5))
    headers = [textwrap.fill(c, 17) for c in columns]
    top = 0.75 + 0.16 * (note.count("\n") + 1) + 0.15 * max(h.count("\n") + 1 for h in headers)
    height = top + row_h * sum(len(rows) + 1.4 for rows in groups.values()) + 0.75
    fig = plt.figure(figsize=(width, height), dpi=150, facecolor=SURFACE)
    ax = fig.add_axes((0, 0, 1, 1))
    ax.set_xlim(0, width)
    ax.set_ylim(height, 0)
    ax.axis("off")

    def write(x: float, y: float, text: str, size: float = 8, color: str = TEXT_2, va: str = "center", **kw) -> None:
        ax.text(x, y, text, fontsize=size, color=color, va=va, **kw)

    def box(x: float, y: float, w: float, h: float, color) -> None:
        ax.add_patch(Rectangle((x, y), w, h, facecolor=color, linewidth=0))

    write(margin, 0.35, title, 13, TEXT)
    write(margin, 0.55, note, va="top", linespacing=1.4)
    for c, header in enumerate(headers):
        write(left + (c + 0.5) * col_w, top, header, va="bottom", ha="center")
    y = top
    for scenario, rows in groups.items():
        y += 0.4 * row_h
        write(margin, y + row_h / 2, scenario, 9, TEXT, weight="bold")
        y += row_h
        for lab, cells in rows.items():
            weight = "bold" if lab == highlight else "normal"
            write(margin + 0.1, y + row_h / 2, lab, 8.5, TEXT, weight=weight)
            for c, (text, gap) in enumerate(cells):
                x, ink = left + c * col_w, TEXT
                if not math.isnan(gap):
                    r, g, b, _ = shade = GAP_SHADES(math.sqrt(gap))
                    box(x + 0.01, y + 0.01, col_w - 0.02, row_h - 0.02, shade)
                    ink = "white" if 0.299 * r + 0.587 * g + 0.114 * b < 0.5 else TEXT
                write(x + col_w / 2, y + row_h / 2, text, 8.5, ink, weight=weight, ha="center")
            y += row_h
    # key: the shades with the gap they stand for
    y += 0.25
    steps, strip = 100, 2.4
    for i in range(steps):
        box(left + strip * i / steps, y, strip / steps * 1.05, 0.12, GAP_SHADES(i / (steps - 1)))
    for gap in (0, 0.05, 0.25, 1):
        write(left + strip * math.sqrt(gap), y + 0.17, f"{gap:.0%}", 7.5, va="top", ha="center")
    write(left - 0.15, y + 0.06, "distance to the best", ha="right")
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, facecolor=SURFACE)
    plt.close(fig)
