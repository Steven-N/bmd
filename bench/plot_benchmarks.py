#!/usr/bin/env python3
"""Generate egalitarian, publication-grade PNG bar charts from bench/bench.py results.

Produces two 2x-Retina figures suitable for both GitHub Light and GitHub Dark themes:
  - docs/bench-terminal.png  (Terminal ANSI rendering: bmd -t vs glow vs rich)
  - docs/bench-html.png      (HTML export: bmd --html vs marked vs python-markdown)

Usage:
  python3 bench/plot_benchmarks.py                       # render recorded Apple M4 Pro run
  python3 bench/plot_benchmarks.py --input results.json  # render a fresh bench/bench.py run
"""

from __future__ import annotations

import argparse
from decimal import Decimal, ROUND_HALF_UP
import json
import math
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"

# Canonical steady-state bench/bench.py measurement on Apple M4 Pro (macOS 15.4.1, arm64).
DEFAULT_RESULTS: dict[str, Any] = {
    "inputs_kb": {
        "demo": 2.3,
        "stress": 15.1,
        "mega": 453.0,
    },
    "terminal": {
        "demo": {
            "bmd -t (Blood)": {"median_ms": 4.88, "min_ms": 3.41, "p95_ms": 5.60, "rss_mb": 4.50},
            "glow (Go)": {"median_ms": 27.30, "min_ms": 26.34, "p95_ms": 29.11, "rss_mb": 23.30},
            "rich (Python)": {"median_ms": 88.11, "min_ms": 80.53, "p95_ms": 88.46, "rss_mb": 29.16},
        },
        "stress": {
            "bmd -t (Blood)": {"median_ms": 5.41, "min_ms": 4.24, "p95_ms": 5.75, "rss_mb": 4.83},
            "glow (Go)": {"median_ms": 63.39, "min_ms": 58.37, "p95_ms": 71.66, "rss_mb": 28.45},
            "rich (Python)": {"median_ms": 133.33, "min_ms": 124.93, "p95_ms": 141.80, "rss_mb": 33.03},
        },
        "mega": {
            "bmd -t (Blood)": {"median_ms": 7.83, "min_ms": 6.61, "p95_ms": 9.92, "rss_mb": 6.56},
            "glow (Go)": {"median_ms": 1263.97, "min_ms": 1214.43, "p95_ms": 1320.98, "rss_mb": 132.25},
            "rich (Python)": {"median_ms": 851.43, "min_ms": 829.16, "p95_ms": 853.81, "rss_mb": 63.92},
        },
    },
    "html": {
        "demo": {
            "bmd --html (Blood + Mermaid SVG)": {"median_ms": 3.98, "min_ms": 3.67, "p95_ms": 5.06, "rss_mb": 4.97},
            "marked (Node.js)": {"median_ms": 76.12, "min_ms": 68.41, "p95_ms": 78.51, "rss_mb": 59.84},
            "python-markdown (Python)": {"median_ms": 51.50, "min_ms": 48.17, "p95_ms": 54.35, "rss_mb": 25.11},
        },
        "stress": {
            "bmd --html (Blood + Mermaid SVG)": {"median_ms": 6.06, "min_ms": 4.95, "p95_ms": 6.78, "rss_mb": 5.31},
            "marked (Node.js)": {"median_ms": 71.58, "min_ms": 65.44, "p95_ms": 78.82, "rss_mb": 61.78},
            "python-markdown (Python)": {"median_ms": 51.81, "min_ms": 49.98, "p95_ms": 55.58, "rss_mb": 24.05},
        },
        "mega": {
            "bmd --html (Blood + Mermaid SVG)": {"median_ms": 11.20, "min_ms": 10.30, "p95_ms": 11.93, "rss_mb": 11.72},
            "marked (Node.js)": {"median_ms": 90.90, "min_ms": 87.05, "p95_ms": 97.14, "rss_mb": 85.62},
            "python-markdown (Python)": {"median_ms": 173.25, "min_ms": 167.46, "p95_ms": 179.79, "rss_mb": 34.02},
        },
    },
}

# Egalitarian, colorblind-friendly editorial palette (equal visual weight across tools)
PALETTE = [
    "#3B5BDB",  # Slate indigo
    "#0D9488",  # Muted teal
    "#D97706",  # Warm ochre / amber
]

BG_FIG = "#FFFFFF"
BG_PANEL = "#F8FAFC"
BORDER_OUTER = "#CBD5E1"
BORDER_PANEL = "#E2E8F0"
GRID_COLOR = "#E2E8F0"
TEXT_PRIMARY = "#0F172A"
TEXT_SECONDARY = "#475569"
TEXT_MUTED = "#64748B"


def configure_style() -> None:
    plt.rcParams.update(
        {
            "font.family": "sans-serif",
            "font.sans-serif": ["Helvetica Neue", "Avenir Next", "Arial", "DejaVu Sans"],
            "axes.edgecolor": BORDER_PANEL,
            "axes.linewidth": 0.9,
            "xtick.color": TEXT_PRIMARY,
            "ytick.color": TEXT_MUTED,
            "figure.facecolor": BG_FIG,
            "savefig.facecolor": BG_FIG,
            "pdf.fonttype": 42,
            "svg.fonttype": "none",
        }
    )


def round_1(val: float) -> float:
    return float(Decimal(str(val)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def format_ms(val: float) -> str:
    r = round_1(val)
    if r >= 1000.0:
        return f"{r:,.1f} ms"
    return f"{r:.1f} ms"


def format_mb(val: float) -> str:
    return f"{round_1(val):.1f} MB"


def nice_upper_bound(max_val: float) -> tuple[float, float]:
    """Return a clean (y_max, tick_step) with ~25-35% headroom for two-line bar labels."""
    min_top = max_val * 1.24
    if min_top <= 0:
        return 10.0, 2.5
    exp = 10 ** math.floor(math.log10(min_top))
    candidates: list[tuple[float, float]] = []
    for mult in (0.1, 0.2, 0.25, 0.3, 0.4, 0.5, 0.6, 0.75, 1.0, 1.5, 2.0, 2.5, 4.0, 5.0):
        step = mult * exp
        y_max = math.ceil(min_top / step) * step
        n_ticks = round(y_max / step)
        if 3 <= n_ticks <= 5 and y_max >= min_top:
            # Prefer clean steps (1, 2, 2.5, 4, 5 multiples) and tighter headroom
            clean_bonus = 0.0 if mult in (0.2, 0.25, 0.4, 0.5, 1.0, 2.0, 2.5, 4.0, 5.0) else 0.15
            headroom_ratio = y_max / max_val
            score = abs(headroom_ratio - 1.32) + clean_bonus
            candidates.append((score, y_max, step))  # type: ignore[arg-type]
    if candidates:
        candidates.sort(key=lambda t: t[0])
        _, y_max, step = candidates[0]  # type: ignore[misc]
        return float(y_max), float(step)
    step = exp
    return float(math.ceil(min_top / step) * step), float(step)


def render_chart(
    data: dict[str, dict[str, dict[str, float]]],
    inputs_kb: dict[str, float],
    tools: list[tuple[str, str, str]],
    title: str,
    subtitle: str,
    footer_lines: list[str],
    out_path: Path,
) -> None:
    """Render a 3-panel linear-scale bar chart and save as 2x-Retina PNG."""
    configure_style()

    fig = plt.figure(figsize=(11.6, 5.65), dpi=200, facecolor=BG_FIG)

    # Subtle outer card border so the figure reads crisply on both GitHub Light and GitHub Dark
    outer_frame = FancyBboxPatch(
        (0.008, 0.014),
        0.984,
        0.972,
        boxstyle="round,pad=0.0,rounding_size=0.016",
        transform=fig.transFigure,
        facecolor=BG_FIG,
        edgecolor=BORDER_OUTER,
        linewidth=1.1,
        zorder=-10,
    )
    fig.patches.append(outer_frame)

    # Header (left-aligned editorial style)
    fig.text(
        0.042,
        0.928,
        title,
        fontsize=15.5,
        fontweight="bold",
        color=TEXT_PRIMARY,
        ha="left",
        va="top",
    )
    fig.text(
        0.042,
        0.873,
        subtitle,
        fontsize=9.8,
        color=TEXT_SECONDARY,
        ha="left",
        va="top",
    )

    # Subtle header divider
    fig.lines.append(
        plt.Line2D(
            [0.042, 0.958],
            [0.830, 0.830],
            transform=fig.transFigure,
            color=BORDER_PANEL,
            linewidth=0.9,
        )
    )

    # Three side-by-side panels with independent linear scales (zero log distortion)
    panels = [
        ("demo", "demo.md", f"{inputs_kb.get('demo', 2.3):.1f} KB"),
        ("stress", "stress.md", f"{inputs_kb.get('stress', 15.1):.1f} KB"),
        ("mega", "mega.md", f"{inputs_kb.get('mega', 453.0):.0f} KB  (30× stress)"),
    ]

    left_margin = 0.080
    right_margin = 0.042
    gap = 0.060
    total_w = 1.0 - left_margin - right_margin - 2 * gap
    panel_w = total_w / 3.0
    panel_bottom = 0.262
    panel_h = 0.490

    for idx, (key, fname, size_tag) in enumerate(panels):
        px = left_margin + idx * (panel_w + gap)
        ax = fig.add_axes([px, panel_bottom, panel_w, panel_h])
        ax.set_facecolor(BG_PANEL)

        row = data.get(key, {})
        values = [float(row[json_key]["median_ms"]) for json_key, _, _ in tools]
        rss_vals = [float(row[json_key]["rss_mb"]) for json_key, _, _ in tools]

        y_max, tick_step = nice_upper_bound(max(values))
        ax.set_ylim(0, y_max)
        ax.set_xlim(-0.56, len(tools) - 0.40)

        # Clean horizontal gridlines behind bars
        ax.yaxis.set_major_locator(mticker.MultipleLocator(tick_step))
        ax.yaxis.set_major_formatter(
            mticker.FuncFormatter(lambda x, _: f"{int(x):,}" if x == int(x) else f"{x:,.1f}")
        )
        ax.grid(axis="y", color=GRID_COLOR, linewidth=0.8, zorder=0)
        ax.set_axisbelow(True)

        # Panel title (left) + muted size badge (right)
        ax.text(
            0.0,
            1.052,
            fname,
            transform=ax.transAxes,
            fontsize=11.0,
            fontweight="bold",
            color=TEXT_PRIMARY,
            ha="left",
            va="bottom",
        )
        ax.text(
            1.0,
            1.052,
            size_tag,
            transform=ax.transAxes,
            fontsize=8.6,
            color=TEXT_MUTED,
            ha="right",
            va="bottom",
        )

        # Draw crisp bars at exact linear height
        x_pos = list(range(len(tools)))
        bar_w = 0.55
        bars = ax.bar(
            x_pos,
            values,
            width=bar_w,
            color=PALETTE[: len(tools)],
            edgecolor="none",
            zorder=3,
        )

        # Keep very short bars visually anchored with a crisp 2px cap without distorting scale
        for bar, val, col in zip(bars, values, PALETTE[: len(tools)]):
            if val < y_max * 0.018:
                ax.plot(
                    [bar.get_x(), bar.get_x() + bar.get_width()],
                    [val, val],
                    color=col,
                    linewidth=2.0,
                    solid_capstyle="butt",
                    zorder=4,
                )

        # Two-line value + peak RSS callout cleanly positioned above each bar (halo hides intersecting gridline)
        label_pad = y_max * 0.022
        halo = dict(facecolor=BG_PANEL, edgecolor="none", pad=0.6, alpha=0.88)
        for x, val, rss in zip(x_pos, values, rss_vals):
            ax.text(
                x,
                val + label_pad + y_max * 0.056,
                format_ms(val),
                ha="center",
                va="bottom",
                fontsize=9.6,
                fontweight="bold",
                color=TEXT_PRIMARY,
                bbox=halo,
                zorder=5,
            )
            ax.text(
                x,
                val + label_pad,
                format_mb(rss),
                ha="center",
                va="bottom",
                fontsize=7.9,
                color=TEXT_MUTED,
                bbox=halo,
                zorder=5,
            )

        # X-axis labels: tool name + runtime subtitle
        ax.set_xticks(x_pos)
        ax.set_xticklabels(
            [f"{short_name}\n({runtime})" for _, short_name, runtime in tools],
            fontsize=8.6,
            color=TEXT_PRIMARY,
            linespacing=1.28,
        )
        ax.tick_params(axis="x", length=0, pad=7)
        ax.tick_params(axis="y", length=0, pad=5, labelsize=8.3, colors=TEXT_MUTED)

        # Clean editorial spines
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        ax.spines["left"].set_visible(False)
        ax.spines["bottom"].set_color("#94A3B8")
        ax.spines["bottom"].set_linewidth(1.0)

        if idx == 0:
            ax.set_ylabel("Median latency (ms)", fontsize=9.2, color=TEXT_SECONDARY, labelpad=8)

    # Subtle bottom divider above methodology footer
    fig.lines.append(
        plt.Line2D(
            [0.042, 0.958],
            [0.148, 0.148],
            transform=fig.transFigure,
            color=BORDER_PANEL,
            linewidth=0.9,
        )
    )

    # Honest methodology & scope footer
    y_cursor = 0.125
    for i, line in enumerate(footer_lines):
        fig.text(
            0.042,
            y_cursor,
            line,
            fontsize=8.1,
            color=TEXT_SECONDARY if i == 0 else TEXT_MUTED,
            ha="left",
            va="top",
            linespacing=1.35,
        )
        y_cursor -= 0.032 if i == 0 else 0.029

    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=200, facecolor=BG_FIG)
    plt.close(fig)


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate benchmark comparison PNG charts.")
    parser.add_argument("--input", type=Path, default=None, help="Optional JSON output from bench/bench.py")
    args = parser.parse_args()

    if args.input is not None:
        results = json.loads(args.input.read_text(encoding="utf-8"))
    else:
        results = DEFAULT_RESULTS

    inputs_kb = results.get("inputs_kb", DEFAULT_RESULTS["inputs_kb"])

    render_chart(
        data=results["terminal"],
        inputs_kb=inputs_kb,
        tools=[
            ("bmd -t (Blood)", "bmd -t", "Blood"),
            ("glow (Go)", "glow", "Go"),
            ("rich (Python)", "rich", "Python"),
        ],
        title="Terminal ANSI Markdown Rendering — CLI Wall-Clock Latency",
        subtitle="Median cold-process latency (ms, lower is faster) with peak RSS below each value  ·  Independent linear scale per document size",
        footer_lines=[
            "Apple M4 Pro (macOS 15.4.1, arm64) · bench/bench.py · bmd 0.3.0, glow 3.1.0, rich 15.0.0 (Python 3.14, Pygments 2.21).",
            "Startup floor (5 B file): bmd -t 4.4 ms · glow 15.5 ms · rich 64.8 ms. In terminal mode, glow (Chroma) & rich (Pygments) syntax-highlight 540 fenced blocks in",
            "mega.md; bmd -t renders dim monospace (highlighting runs in GUI mode). Control on 453 KB pure prose (0 code blocks): bmd -t 6.1 ms · glow 287.5 ms · rich 638.1 ms.",
        ],
        out_path=DOCS / "bench-terminal.png",
    )

    render_chart(
        data=results["html"],
        inputs_kb=inputs_kb,
        tools=[
            ("bmd --html (Blood + Mermaid SVG)", "bmd --html", "Blood + SVG"),
            ("marked (Node.js)", "marked", "Node.js"),
            ("python-markdown (Python)", "python-markdown", "Python"),
        ],
        title="HTML Export — CLI Wall-Clock Latency",
        subtitle="Median cold-process latency (ms, lower is faster) with peak RSS below each value  ·  Independent linear scale per document size",
        footer_lines=[
            "Apple M4 Pro (macOS 15.4.1, arm64) · bench/bench.py · bmd 0.3.0, marked 18.4.4 (Node.js v25.6), python-markdown 3.11.4 (Python 3.14).",
            "Startup floor (5 B file): bmd --html 4.3 ms · marked 65.6 ms (Node.js runtime) · python-markdown 51.8 ms. bmd --html also lays out & inlines 1 / 6 / 180 Mermaid SVGs",
            "+ MathML; marked & python-markdown emit HTML only. Warm in-process on mega.md (453 KB, no startup): bmd 4.8 ms · marked 9.4 ms · python-markdown 126.3 ms.",
        ],
        out_path=DOCS / "bench-html.png",
    )

    print(f"Wrote {DOCS / 'bench-terminal.png'}")
    print(f"Wrote {DOCS / 'bench-html.png'}")


if __name__ == "__main__":
    main()
