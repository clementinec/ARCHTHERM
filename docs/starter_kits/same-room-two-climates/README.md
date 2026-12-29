---
title: "Same Room, Two Climates"
format:
  html:
    code-tools: false
---

One Hong Kong room, simulated for a whole year in today's climate and in the 2080s. Use it for A3 and A4 if you do not have your own model. You can earn full marks with it.

## The Room

| Boundary | Choice |
|---|---|
| **Space** | one top-floor room, 5 m wide, 6 m deep, 3 m high; 5 m² of clear west glass; bare 150 mm concrete roof |
| **Time** | every hour of one typical year |
| **Climate** | Hong Kong: 2020s, 2080s middle emissions, 2080s high emissions |
| **People and windows** | two people from 6 pm to 8 am; windows open whenever it is cooler outside; no air conditioning |
| **Left out** | furniture, a fan, sun landing on the person, wind blocked by other buildings, neighbors with AC, extreme years |

This is a deliberately hard case, like an older block with no roof insulation. **It is simulated, not measured, and it has not been checked against a real room.**

## Files

| File | Use |
|---|---|
| [`room_2020s_hottest_two_weeks.csv`](outputs/room_2020s_hottest_two_weeks.csv) | A3, today |
| [`room_2080s_middle_hottest_two_weeks.csv`](outputs/room_2080s_middle_hottest_two_weeks.csv) | A3, future |
| [`room_2080s_high_hottest_two_weeks.csv`](outputs/room_2080s_high_hottest_two_weeks.csv) | the harder test for A4 |
| [`all_runs_summary.csv`](outputs/all_runs_summary.csv) | full-year counts for five versions of the room, three climates and five climate models |
| [`run_same_room.py`](run_same_room.py) | the full recipe; only needed if you want to rerun it |

The hourly files use one climate model that sits in the middle of the five for hot nights. "Hottest two weeks" means the 14 days with the highest average outdoor temperature in that file, so the dates differ.

## How To Use It For A3

1. Plot **Zone Operative Temperature** for the 2020s file.
2. Draw your line (28 °C is a reasonable start) and mark the hours your person is there.
3. Add a column, `=MAX(T-28, 0)`. Its sum is the degree-hours. Count the cells above zero for the hours.
4. Repeat with the 2080s file. Change nothing else.
5. Say what fails, and why.

You can also point the [Degree-Hours Kit](../temporal-degree-hours/README.md) at any of the hourly files.

## What The Runs Show

![](../../assets/figures/same-room-average-day.svg){fig-alt="Average hot day in the room in the 2020s and 2080s, with outdoor air"}

![](../../assets/figures/same-room-moves.svg){fig-alt="Night-time degree-hours above 28 degrees for five versions of the room in three climates"}

- Shade plus an insulated, pale roof cuts today's night heat by about half (49 to 56% across the five models).
- That improved room in the 2080s is still better than the unimproved room today in all five models with middle emissions, and in three of five with high emissions.
- It is **not** enough on its own. Nearly every summer night stays above 28 °C.

## Rerunning It

Needs EnergyPlus and the Hong Kong sAMY weather files (**link update pending**).

```bash
python run_same_room.py /path/to/weather_folder
python draw_figures.py
```
