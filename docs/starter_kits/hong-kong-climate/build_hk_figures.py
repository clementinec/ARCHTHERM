#!/usr/bin/env python3
"""Draw the Hong Kong climate figures used in Sessions 1-3 and A1.

Reads the two summary tables in this folder and writes SVGs to assets/figures.
No third-party packages are needed.

    python build_hk_figures.py
"""

from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path
from statistics import median

HERE = Path(__file__).resolve().parent
FIGURES = HERE.parents[1] / "assets" / "figures"

INK, MUTED, LINE, PAPER = "#15171a", "#626a74", "#d8d5cd", "#fbfaf7"
FIELD, RADIANT = "#176ca8", "#b34838"
SOFT_RADIANT = "#e9c9c2"
FONT = "Inter, Helvetica, Arial, sans-serif"
DECADES = ["2020s", "2030s", "2050s", "2080s"]
SCENARIOS = {"ssp245": ("Middle emissions (SSP2-4.5)", FIELD), "ssp585": ("High emissions (SSP5-8.5)", RADIANT)}
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()


def text(x, y, s, size=20, fill=INK, anchor="middle", weight=400):
    return (
        f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" '
        f'text-anchor="{anchor}" font-weight="{weight}">{s}</text>'
    )


def svg(width, height, title, desc, body):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" '
        f'font-family="{FONT}"><title>{title}</title><desc>{desc}</desc>'
        f'<rect width="{width}" height="{height}" fill="{PAPER}"/>{"".join(body)}</svg>\n'
    )


def hot_nights() -> str:
    data = defaultdict(list)
    with (HERE / "hk_summary.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            data[(r["decade"], r["scenario"])].append(int(r["hot_nights"]))

    w, h, left, right, top, bottom, ymax = 1200, 560, 90, 40, 90, 70, 160
    y = lambda v: h - bottom - v / ymax * (h - top - bottom)
    step = (w - left - right) / len(DECADES)
    b = []
    for v in range(0, ymax + 1, 40):
        b.append(f'<line x1="{left}" x2="{w - right}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="{LINE}"/>')
        b.append(text(left - 14, y(v) + 7, v, fill=MUTED, anchor="end"))
    b.append(text(left - 60, 34, "Hot nights per year (never below 28 °C)", 22, anchor="start", weight=700))
    x0 = left - 60
    for label, color in SCENARIOS.values():
        b.append(f'<circle cx="{x0 + 9}" cy="62" r="8" fill="{color}"/>')
        b.append(text(x0 + 26, 69, label, 19, MUTED, "start"))
        x0 += 330
    b.append(text(x0, 69, "Small dots: one climate model each", 19, MUTED, "start"))
    for i, dec in enumerate(DECADES):
        cx = left + step * (i + 0.5)
        b.append(text(cx, h - 26, dec, 22, weight=600))
        for (scn, (_, color)), dx in zip(SCENARIOS.items(), (-48, 48)):
            vals, x = data[(dec, scn)], cx + dx
            b.append(
                f'<line x1="{x}" x2="{x}" y1="{y(min(vals)):.1f}" y2="{y(max(vals)):.1f}" '
                f'stroke="{color}" stroke-width="2" stroke-opacity="0.55"/>'
            )
            for v in vals:
                b.append(f'<circle cx="{x}" cy="{y(v):.1f}" r="4.5" fill="{color}" stroke="{PAPER}" stroke-width="1.5"/>')
            m = median(vals)
            b.append(f'<circle cx="{x}" cy="{y(m):.1f}" r="10" fill="{color}" stroke="{PAPER}" stroke-width="2"/>')
            side, anchor = (-18, "end") if dx < 0 else (18, "start")
            b.append(text(x + side, y(m) + 8, f"{m:.0f}", 23, INK, anchor, 700))
    return svg(w, h, "Hot nights per year in Hong Kong by decade and scenario",
               "Large dots show the median of five climate models; lines show the range.", b)


def monthly() -> str:
    rows = []
    with (HERE / "hk_monthly_median.csv").open(newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["decade"] == "2020s" and r["scenario"] == "ssp245"]
    w, h, left, right, top, bottom, lo, hi = 1200, 560, 80, 190, 70, 60, 5, 35
    y = lambda v: h - bottom - (v - lo) / (hi - lo) * (h - top - bottom)
    step = (w - left - right) / 12
    xs = [left + step * (i + 0.5) for i in range(12)]
    b = [text(left - 55, 34, "Hong Kong through a typical year, 2020s (°C)", 22, anchor="start", weight=700)]
    for v in range(lo, hi + 1, 5):
        b.append(f'<line x1="{left}" x2="{w - right}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="{LINE}"/>')
        b.append(text(left - 14, y(v) + 7, v, fill=MUTED, anchor="end"))
    for i, r in enumerate(rows):
        top_v, bot_v = float(r["mean_daily_max_C"]), float(r["mean_daily_min_C"])
        b.append(
            f'<rect x="{xs[i] - 17:.1f}" y="{y(top_v):.1f}" width="34" height="{y(bot_v) - y(top_v):.1f}" '
            f'rx="4" fill="{SOFT_RADIANT}"/>'
        )
        b.append(text(xs[i], h - 24, MONTHS[i], 20, MUTED))
    dew = [float(r["mean_dewpoint_C"]) for r in rows]
    pts = " ".join(f"{x:.1f},{y(v):.1f}" for x, v in zip(xs, dew))
    b.append(f'<polyline points="{pts}" fill="none" stroke="{FIELD}" stroke-width="3" stroke-linejoin="round"/>')
    b += [f'<circle cx="{x:.1f}" cy="{y(v):.1f}" r="5" fill="{FIELD}" stroke="{PAPER}" stroke-width="2"/>' for x, v in zip(xs, dew)]
    lx = w - right + 14
    top12, bot12 = float(rows[-1]["mean_daily_max_C"]), float(rows[-1]["mean_daily_min_C"])
    b.append(text(lx, y((top12 + bot12) / 2) - 6, "Average daily", 19, INK, "start"))
    b.append(text(lx, y((top12 + bot12) / 2) + 18, "low to high", 19, INK, "start"))
    b.append(text(lx, y(dew[-1]) - 4, "Dew point", 19, INK, "start"))
    b.append(text(lx, y(dew[-1]) + 20, "(moisture)", 19, INK, "start"))
    return svg(w, h, "Hong Kong monthly temperature range and dew point, 2020s",
               "Bars show the average daily low to high; the line shows average dew point.", b)


if __name__ == "__main__":
    for name, content in (("hk-hot-nights.svg", hot_nights()), ("hk-monthly-climate.svg", monthly())):
        (FIGURES / name).write_text(content, encoding="utf-8")
        print("wrote", FIGURES / name)
