#!/usr/bin/env python3
"""Draw the Session 7-11 figures from the prepared outputs. No third-party packages needed."""

from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path
from statistics import mean, median

HERE = Path(__file__).resolve().parent
FIGURES = HERE.parents[1] / "assets" / "figures"
INK, MUTED, LINE, PAPER = "#15171a", "#626a74", "#d8d5cd", "#fbfaf7"
MIDDLE, HIGH, SLEEP = "#176ca8", "#b34838", "#eceae4"
FONT = "Inter, Helvetica, Arial, sans-serif"
MOVES = [("as_built", "As built"), ("night_air", "More night air"), ("shade", "Outside shade"),
         ("roof", "Insulated, pale roof"), ("shade_and_roof", "Shade + roof")]


def text(x, y, s, size=20, fill=INK, anchor="start", weight=400):
    return (f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" fill="{fill}" '
            f'text-anchor="{anchor}" font-weight="{weight}">{s}</text>')


def svg(w, h, title, desc, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" font-family="{FONT}">'
            f'<title>{title}</title><desc>{desc}</desc><rect width="{w}" height="{h}" fill="{PAPER}"/>'
            f'{"".join(body)}</svg>\n')


def average_day(label):
    out, op = defaultdict(list), defaultdict(list)
    with (HERE / "outputs" / f"room_{label}_hottest_two_weeks.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            hour = int(r["Date/Time"].split()[1][:2])
            out[hour].append(float(r["Outdoor Air Drybulb Temperature [C]"]))
            op[hour].append(float(r["Zone Operative Temperature [C]"]))
    return [mean(out[h]) for h in range(1, 25)], [mean(op[h]) for h in range(1, 25)]


def day_figure() -> str:
    w, h, left, right, top, bottom, lo, hi = 1200, 560, 70, 250, 70, 60, 26, 44
    x = lambda hour: left + (hour - 1) / 23 * (w - left - right)
    y = lambda v: h - bottom - (v - lo) / (hi - lo) * (h - top - bottom)
    b = [text(left - 45, 34, "An average day in the hottest two weeks (°C)", 22, weight=700)]
    for a, z in ((1, 7), (23, 24)):
        b.append(f'<rect x="{x(a):.1f}" y="{top}" width="{x(z) - x(a):.1f}" height="{h - top - bottom}" fill="{SLEEP}"/>')
    b.append(text(x(1) + 10, top + 26, "Sleeping hours", 18, MUTED))
    for v in range(lo, hi + 1, 4):
        b.append(f'<line x1="{left}" x2="{w - right}" y1="{y(v):.1f}" y2="{y(v):.1f}" stroke="{LINE}"/>')
        b.append(text(left - 12, y(v) + 7, v, fill=MUTED, anchor="end"))
    for hour in (6, 12, 18, 24):
        b.append(text(x(hour), h - 24, f"{hour}:00", 19, MUTED, "middle"))
    b.append(f'<line x1="{left}" x2="{w - right}" y1="{y(28):.1f}" y2="{y(28):.1f}" stroke="{INK}" stroke-width="2" stroke-dasharray="3 6"/>')
    b.append(text(w - right + 14, y(28) + 7, "28 °C line", 18, MUTED))
    for label, name, color in (("2080s_middle", "2080s", MIDDLE), ("2020s", "2020s", INK)):
        outdoor, room = average_day(label)
        for series, width, dash, tag in ((outdoor, 2, ' stroke-dasharray="7 5"', "outdoor air"), (room, 4, "", "in the room")):
            pts = " ".join(f"{x(i + 1):.1f},{y(v):.1f}" for i, v in enumerate(series))
            b.append(f'<polyline points="{pts}" fill="none" stroke="{color}" stroke-width="{width}" stroke-linejoin="round"{dash}/>')
            b.append(text(w - right + 14, y(series[-1]) + 7, f"{name}, {tag}", 19, INK, weight=600 if width == 4 else 400))
    return svg(w, h, "The same room on an average hot day in the 2020s and 2080s",
               "Solid lines are operative temperature in the room; dashed lines are outdoor air.", b)


def moves_figure() -> str:
    data = defaultdict(list)
    with (HERE / "outputs" / "all_runs_summary.csv").open(newline="") as f:
        for r in csv.DictReader(f):
            data[(r["design"], r["climate"])].append(float(r["sleep_degree_hours_above_28C"]))
    w, h, left, right, top, row, xmax = 1200, 560, 270, 50, 130, 76, 14000
    x = lambda v: left + v / xmax * (w - left - right)
    b = [text(25, 34, "Night heat in the room, May to October (degree-hours above 28 °C while sleeping)", 22, weight=700)]
    lx = 25
    for name, color in (("2020s", None), ("2080s, middle emissions", MIDDLE), ("2080s, high emissions", HIGH)):
        fill = f'fill="{color}"' if color else f'fill="{PAPER}" stroke="{INK}" stroke-width="3"'
        b.append(f'<circle cx="{lx + 10}" cy="68" r="8.5" {fill}/>')
        b.append(text(lx + 28, 75, name, 19, MUTED))
        lx += 130 if color is None else 300
    end = top + row * len(MOVES) - 20
    for v in range(0, xmax + 1, 2000):
        b.append(f'<line x1="{x(v):.1f}" x2="{x(v):.1f}" y1="{top - 10}" y2="{end}" stroke="{LINE}"/>')
        b.append(text(x(v), end + 28, f"{v:,}", 18, MUTED, "middle"))
    today = median(data[("as_built", "2020s")])
    b.append(f'<line x1="{x(today):.1f}" x2="{x(today):.1f}" y1="{top - 10}" y2="{end}" stroke="{INK}" stroke-width="2" stroke-dasharray="3 6"/>')
    b.append(text(x(today), top - 18, "this room today", 18, INK, "middle", 600))
    for i, (key, name) in enumerate(MOVES):
        cy = top + row * i + 26
        vals = [median(data[(key, c)]) for c in ("2020s", "2080s_middle", "2080s_high")]
        b.append(text(left - 20, cy + 7, name, 20, INK, "end", 600))
        b.append(f'<line x1="{x(vals[0]):.1f}" x2="{x(vals[2]):.1f}" y1="{cy}" y2="{cy}" stroke="{LINE}" stroke-width="6"/>')
        for v, color in zip(vals, (None, MIDDLE, HIGH)):
            fill = f'fill="{color}" stroke="{PAPER}" stroke-width="2"' if color else f'fill="{PAPER}" stroke="{INK}" stroke-width="3"'
            b.append(f'<circle cx="{x(v):.1f}" cy="{cy}" r="10" {fill}/>')
            b.append(text(x(v), cy + 32, f"{v:,.0f}", 17, INK, "middle").replace(
                "<text ", f'<text stroke="{PAPER}" stroke-width="6" paint-order="stroke" ', 1))
    return svg(w, h, "Night heat in the room by design move and climate",
               "Dots are medians of five climate models. The dashed line is the unimproved room in the 2020s.", b)


if __name__ == "__main__":
    for name, content in (("same-room-average-day.svg", day_figure()), ("same-room-moves.svg", moves_figure())):
        (FIGURES / name).write_text(content, encoding="utf-8")
        print("wrote", FIGURES / name)
