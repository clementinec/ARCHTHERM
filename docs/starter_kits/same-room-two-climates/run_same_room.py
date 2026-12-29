#!/usr/bin/env python3
"""Run one Hong Kong room under present and future weather (A3 and A4).

The room, the occupant and the window rule stay the same. Only the weather file,
or one design move, changes. Needs EnergyPlus and the Hong Kong sAMY weather files
(link update pending; the files are not in this repository).

    python run_same_room.py /path/to/weather_folder

The weather folder is searched as <model>/<scenario>/HongKong/*.epw.
Students do not need to run this: the results are in outputs/.
"""

from __future__ import annotations

import csv
import os
import shutil
import statistics as st
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "outputs"
THRESHOLD_C = 28.0
FAN_THRESHOLD_C = 30.0  # a fan lets people accept roughly 2 C warmer
TEACHING_MODEL = "cmcc_esm2"  # sits on the five-model median for hot nights, 2020s and 2080s
CLIMATES = {"2020s": ("ssp245", "2020s"), "2080s_middle": ("ssp245", "2080s"), "2080s_high": ("ssp585", "2080s")}
MOVES = {
    "as_built": {},
    "shade": {"shade": True},
    "roof": {"roof": True},
    "night_air": {"night": True},
    "shade_and_roof": {"shade": True, "roof": True},
}

# Room: 5 m wide (west facade) x 6 m deep x 3 m high, top floor. Neighbours below and
# beside are assumed to be at the same temperature.
W, D, H = 5.0, 6.0, 3.0


def surface(name, kind, construction, boundary, sun, wind, pts):
    target = name if boundary == "Surface" else ""
    v = ",\n  ".join(f"{x},{y},{z}" for x, y, z in pts)
    return (f"BuildingSurface:Detailed,{name},{kind},{construction},Room,,{boundary},{target},"
            f"{sun},{wind},autocalculate,4,\n  {v};\n")


def idf(shade=False, roof=False, night=False) -> str:
    absorb = 0.30 if roof else 0.70
    roof_layers = "Roof Finish,Roof Insulation,Concrete 150" if roof else "Roof Finish,Concrete 150"
    parts = [
        "Version,26.2;",
        "SimulationControl,No,No,No,No,Yes;",
        "Building,Same Room,0,City,0.04,0.4,FullExterior,25,6;",
        "Timestep,6;",
        "GlobalGeometryRules,UpperLeftCorner,Counterclockwise,World;",
        "RunPeriod,Year,1,1,,12,31,,Sunday,No,No,No,Yes,Yes;",
        "ScheduleTypeLimits,Any;",
        "Schedule:Compact,Always,Any,Through: 12/31,For: AllDays,Until: 24:00,1;",
        "Schedule:Compact,Home,Any,Through: 12/31,For: AllDays,Until: 08:00,1,Until: 18:00,0,Until: 24:00,1;",
        "Schedule:Compact,Evening,Any,Through: 12/31,For: AllDays,Until: 18:00,0.2,Until: 23:00,1,Until: 24:00,0.2;",
        "Schedule:Compact,Night,Any,Through: 12/31,For: AllDays,Until: 08:00,1,Until: 20:00,0,Until: 24:00,1;",
        "Schedule:Compact,Person Heat,Any,Through: 12/31,For: AllDays,Until: 24:00,100;",
        f"Material,Roof Finish,MediumRough,0.03,1.1,2100,840,0.9,{absorb},{absorb};",
        "Material,Roof Insulation,Rough,0.075,0.034,35,1400;",
        "Material,Concrete 150,MediumRough,0.15,2.16,2400,840,0.9,0.65,0.65;",
        "Material,Render,Smooth,0.015,0.72,1860,840,0.9,0.6,0.6;",
        "Material,Partition Board,Smooth,0.1,0.51,1400,1000,0.9,0.5,0.5;",
        "WindowMaterial:SimpleGlazingSystem,Clear Glass,5.7,0.80,0.85;",
        "WindowMaterial:Shade,Outside Screen,0.10,0.60,0.10,0.60,0.9,0.0,0.002,0.1,0.10,1,1,1,1,0;",
        f"Construction,Roof,{roof_layers};",
        "Construction,Slab,Concrete 150;",
        "Construction,West Wall,Render,Concrete 150,Render;",
        "Construction,Partition,Partition Board;",
        "Construction,Window,Clear Glass;",
        "Zone,Room,0,0,0,0,1,1;",
        surface("West", "Wall", "West Wall", "Outdoors", "SunExposed", "WindExposed",
                [(0, W, H), (0, W, 0), (0, 0, 0), (0, 0, H)]),
        surface("South", "Wall", "Partition", "Adiabatic", "NoSun", "NoWind",
                [(0, 0, H), (0, 0, 0), (D, 0, 0), (D, 0, H)]),
        surface("East", "Wall", "Partition", "Adiabatic", "NoSun", "NoWind",
                [(D, 0, H), (D, 0, 0), (D, W, 0), (D, W, H)]),
        surface("North", "Wall", "Partition", "Adiabatic", "NoSun", "NoWind",
                [(D, W, H), (D, W, 0), (0, W, 0), (0, W, H)]),
        surface("Floor", "Floor", "Slab", "Adiabatic", "NoSun", "NoWind",
                [(0, 0, 0), (0, W, 0), (D, W, 0), (D, 0, 0)]),
        surface("Top", "Roof", "Roof", "Outdoors", "SunExposed", "WindExposed",
                [(0, W, H), (0, 0, H), (D, 0, H), (D, W, H)]),
        "FenestrationSurface:Detailed,Glass,Window,Window,West,,autocalculate,,1,4,\n"
        "  0,4.25,2.4,\n  0,4.25,0.9,\n  0,0.75,0.9,\n  0,0.75,2.4;",
        "People,Two People,Room,Home,People,2,,,0.3,,Person Heat;",
        "ElectricEquipment,Lights And Devices,Room,Evening,EquipmentLevel,200,,,0,0.3,0;",
        "ZoneInfiltration:DesignFlowRate,Leakage,Room,Always,AirChanges/Hour,,,,0.5,1,0,0,0;",
        # Windows are open whenever the room is above 23 C and warmer than outside.
        "ZoneVentilation:DesignFlowRate,Open Window,Room,Always,AirChanges/Hour,,,,6,Natural,0,1,1,0,0,0,23,,,,0;",
        "SurfaceConvectionAlgorithm:Inside,TARP;",
        "SurfaceConvectionAlgorithm:Outside,DOE-2;",
        "HeatBalanceAlgorithm,ConductionTransferFunction;",
        "Output:SQLite,Simple;",
        "OutputControl:Table:Style,Comma;",
    ]
    if shade:
        parts.append("WindowShadingControl,Screen Control,Room,1,ExteriorShade,,OnIfHighSolarOnWindow,,100,No,No,"
                     "Outside Screen,,,,,Sequential,Glass;")
    if night:
        parts.append("ZoneVentilation:DesignFlowRate,Night Air,Room,Night,AirChanges/Hour,,,,10,Natural,0,1,1,0,0,0,22,,,,1;")
    for var in ("Site Outdoor Air Drybulb Temperature", "Zone Mean Air Temperature",
                "Zone Mean Radiant Temperature", "Zone Operative Temperature", "Zone Air Relative Humidity"):
        parts.append(f"Output:Variable,*,{var},Hourly;")
    return "\n".join(parts) + "\n"


def find_energyplus() -> str:
    options = [os.environ.get("ENERGYPLUS_EXE"), *sorted(map(str, Path("/Applications").glob("EnergyPlus-*/energyplus")), reverse=True),
               shutil.which("energyplus")]
    for o in options:
        if o and Path(o).is_file():
            return o
    raise SystemExit("EnergyPlus not found. Set ENERGYPLUS_EXE.")


def run(job):
    exe, epw, move = job
    epw = epw.resolve()
    with tempfile.TemporaryDirectory() as tmp:
        model = Path(tmp) / "room.idf"
        model.write_text(idf(**MOVES[move]))
        p = subprocess.run([exe, "-w", str(epw), "-d", tmp, "-r", str(model)],
                           capture_output=True, text=True, cwd=tmp)
        err = (Path(tmp) / "eplusout.err").read_text(errors="replace") if (Path(tmp) / "eplusout.err").exists() else p.stderr
        if p.returncode or "** Severe" in err or "**  Fatal" in err:
            raise RuntimeError(f"{epw.name} / {move}\n{err[:3000]}")
        with (Path(tmp) / "eplusout.csv").open(newline="") as f:
            rows = list(csv.DictReader(f))
    col = {k: next(c for c in rows[0] if k in c) for k in
           ("Drybulb", "Mean Air", "Radiant", "Operative", "Relative")}
    data = [(r["Date/Time"].strip(), *(float(r[col[k]]) for k in col)) for r in rows]
    assert len(data) == 8760, len(data)
    return data


def night_hours(data):
    """Hours ending 23:00 to 07:00, May to October."""
    for r in data:
        month, hour = int(r[0][:2]), int(r[0].split()[1][:2])
        if 5 <= month <= 10 and (hour >= 23 or hour <= 7):
            yield r


def summarise(data):
    op = [r[4] for r in data]
    night = [r[4] for r in night_hours(data)]
    return {
        "hours_above_28C": sum(v > THRESHOLD_C for v in op),
        "degree_hours_above_28C": round(sum(max(v - THRESHOLD_C, 0) for v in op)),
        "sleep_hours_may_oct": len(night),
        "sleep_hours_above_28C": sum(v > THRESHOLD_C for v in night),
        "sleep_hours_above_30C": sum(v > FAN_THRESHOLD_C for v in night),
        "sleep_degree_hours_above_28C": round(sum(max(v - THRESHOLD_C, 0) for v in night)),
        "peak_operative_C": round(max(op), 1),
    }


def hottest_fortnight(data):
    t = [r[1] for r in data]
    start = max(range(0, 8760 - 336 + 1, 24), key=lambda i: st.mean(t[i:i + 336]))
    return data[start:start + 336]


def main() -> None:
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    folder, exe = Path(sys.argv[1]), find_energyplus()
    jobs = []
    for label, (scn, dec) in CLIMATES.items():
        for epw in sorted(folder.glob(f"*/{scn}/HongKong/*{dec}*.epw")):
            for move in MOVES:
                jobs.append((label, epw.parts[-4], move, epw))
    if not jobs:
        raise SystemExit("No weather files found.")
    with ThreadPoolExecutor(min(8, (os.cpu_count() or 4) // 2)) as pool:
        results = list(pool.map(run, [(exe, j[3], j[2]) for j in jobs]))

    OUT.mkdir(exist_ok=True)
    with (OUT / "all_runs_summary.csv").open("w", newline="") as f:
        w = None
        for (label, model, move, _), data in zip(jobs, results):
            row = {"climate": label, "climate_model": model, "design": move, **summarise(data)}
            if w is None:
                w = csv.DictWriter(f, fieldnames=list(row), lineterminator="\n")
                w.writeheader()
            w.writerow(row)
    header = ["Date/Time", "Outdoor Air Drybulb Temperature [C]", "Zone Mean Air Temperature [C]",
              "Zone Mean Radiant Temperature [C]", "Zone Operative Temperature [C]", "Zone Air Relative Humidity [%]"]
    for (label, model, move, _), data in zip(jobs, results):
        if model == TEACHING_MODEL and move == "as_built":
            with (OUT / f"room_{label}_hottest_two_weeks.csv").open("w", newline="") as f:
                w = csv.writer(f, lineterminator="\n")
                w.writerow(header)
                w.writerows([r[0], *(f"{v:.2f}" for v in r[1:])] for r in hottest_fortnight(data))
    print(f"{len(jobs)} runs written to {OUT}")


if __name__ == "__main__":
    main()
