"""Recompute the main findings using only Python's standard library."""
from collections import defaultdict
import csv
import gzip
import hashlib
from itertools import product
import json
from math import isfinite, log10
from pathlib import Path
from statistics import fmean, median

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
YEARS = tuple(range(2018, 2027))
TRACKS = (36, 131)
SHIFTS = tuple(product((-10, 0, 10), repeat=2))
RULES = ((.10, .05), (.15, .10), (.20, .15))


def verify(folder=DATA):
    for line in (DATA / "SHA256SUMS").read_text().splitlines():
        digest, name = line.split("  ", 1)
        file = folder / name
        if not file.is_file() or hashlib.sha256(file.read_bytes()).hexdigest() != digest:
            raise ValueError(f"Check snapshot integrity for {name}")


def rows(name, folder=DATA):
    with (folder/name).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def scenes():
    return json.loads((DATA / "scenes.json").read_text(encoding="utf-8"))["scenes"]


def cells(folder=DATA):
    with gzip.open(folder / "cells.csv.gz", "rt", newline="") as stream:
        table = csv.reader(stream)
        header = next(table)
        if header != "row col s2_v s2_b aug_v aug_b spring_v spring_b d36_db d36_votes a131_db a131_votes".split():
            raise ValueError("Unexpected fields")
        seen = set()
        for j, i, *values in table:
            key = int(j), int(i)
            x = tuple(map(float, values))
            if not (0 <= key[0] < 166 and 0 <= key[1] < 329) or key in seen:
                raise ValueError(f"Duplicate or invalid coordinate {key}")
            if len(x) != 10 or not all(map(isfinite, x)) or not all(x[k] in range(6) for k in (7, 9)):
                raise ValueError(f"Invalid measurement at {key}")
            seen.add(key)
            yield key, x


def centre(cell):
    row, col = cell
    return 485430 + 60*col, 4387790 - 60*row


def components(points):
    """Connected components on a four-neighbour grid. Diagonals do not join."""
    todo = set(points)
    groups = []
    while todo:
        stack = [min(todo)]
        group = []
        while stack:
            r, c = stack.pop()
            if (r, c) in todo:
                todo.remove((r, c))
                group.append((r, c))
                stack.extend(((r-1, c), (r+1, c), (r, c-1), (r, c+1)))
        groups.append(sorted(group))
    return groups


def passes(v, b, dv=.15, db=.10):
    return v <= -dv and b >= db


def screen(observations):
    pool = {(v, b, t): set() for v, b in RULES for t in (2, 3, 4)}
    both = repeat = dual = reversal = 0
    for cell, x in observations.items():
        summer = passes(*x[:2]) and passes(*x[2:4])
        both += summer
        repeat += summer and passes(*x[4:6])
        reversal += summer and x[4] >= .15
        if min(x[7], x[9]) < 4:
            continue
        strength = min(x[6], x[8])
        dual += strength >= 3
        for v, b, t in pool:
            if strength >= t and passes(max(x[:6:2]), min(x[1:6:2]), v, b):
                pool[v, b, t].add(cell)
    main = pool[.15, .10, 3]
    stats = dict(common=len(observations), both_august=both, also_spring=repeat,
                 spring_reversal=reversal, radar_both=dual, selected=len(main),
                 group_sizes=[len(g) for g in components(main)])
    grid = [dict(ndvi_max=-v, ndbi_min=b, db=t, count=len(p), groups=len(components(p)))
            for (v, b, t), p in pool.items()]
    return main, stats, grid


def decisions(early, late):
    if len(early) != 5 or len(late) != 5:
        raise ValueError("Five paired dates required")
    shift = median(late) - median(early)
    votes = sum(b - a >= 1 for a, b in zip(early, late))
    return shift, votes


def shift_count(series, late_only):
    hits = 0
    for position in SHIFTS:
        ref = (0, 0) if late_only else position
        changes = [decisions(series[track, 2018, ref], series[track, 2026, position])
                   for track in TRACKS]
        hits += all(delta >= 3 and votes >= 4 for delta, votes in changes)
    return hits


def omit_count(series):
    """Recheck only the two median criteria, with shared date deletions across tracks."""
    def remove(xs, i):
        return xs[:i] + xs[i+1:]
    return sum(all(median(remove(series[t, 2026], j)) - median(remove(series[t, 2018], i)) >= 3
                   for t in TRACKS) for i, j in product(range(5), repeat=2))


def site_series(folder):
    metadata = {s["id"]: s for s in scenes() if s["role"] == "radar"}
    central, windows = defaultdict(lambda: defaultdict(list)), defaultdict(lambda: defaultdict(list))
    for filename, target in (("power.csv", central), ("offsets.csv", windows)):
        records = sorted(rows(filename, folder), key=lambda r: metadata[r["scene"]]["datetime"])
        for r in records:
            item = metadata[r["scene"]]
            key = item["track"], int(item["datetime"][:4])
            if target is windows:
                key += ((int(r["east_m"]), int(r["north_m"])),)
            target[r["site"]][key].append(10*log10(float(r["mean_vv"])))
    return central, windows


def diagnostics(observations, selected, folder):
    raw, shifted = site_series(folder)
    sites, annual = [], []
    for row in rows("sites.csv"):
        name = row["site"]
        cell = int(row["row"]), int(row["col"])
        vals = observations[cell]
        obs = raw[name]
        gap = []
        for index, track in enumerate(TRACKS):
            medians = [median(obs[track, y]) for y in YEARS]
            for y, value in zip(YEARS, medians):
                annual.append(dict(site=name, track=track, year=y, scenes=len(obs[track, y]),
                                   median_db=round(value, 5), vs_2018_db=round(value-medians[0], 5)))
            gap.append(min(medians[-2:]) - max(medians[:2]))
            change, n = decisions(obs[track, 2018], obs[track, 2026])
            if abs(change - vals[6+2*index]) > .00001 or n != vals[7+2*index]:
                raise ValueError(f"Site and grid disagree at {name}")
        fixed = shift_count(shifted[name], False)
        later = shift_count(shifted[name], True)
        east, north = centre(cell)
        sites.append(dict(site=name, east=east, north=north, selected=cell in selected,
                          d36_db=round(vals[6], 4), a131_db=round(vals[8], 4),
                          omit_25=omit_count(obs), gap_db=round(min(gap), 4),
                          both_9=fixed, late_9=later, extra_years=min(gap) >= 3,
                          priority=cell in selected and min(gap) >= 3 and fixed == later == 9))
    if selected != {(int(r["row"]), int(r["col"])) for r in rows("sites.csv") if r["role"] == "candidate"}:
        raise ValueError("Case list and computed grid diverge. Review before interpretation.")
    return sites, annual


def analyse(folder=DATA):
    observed = dict(cells(folder))
    selected, summary, grid = screen(observed)
    sites, annual = diagnostics(observed, selected, folder)
    strict = observed.copy()
    changes = rows("exclusions.csv", folder)
    for r in changes:
        key = int(r["row"]), int(r["col"])
        if not r["strict_v"]:
            del strict[key]
        else:
            strict[key] = (float(r["strict_v"]), float(r["strict_b"]), *strict[key][2:])
    alternate, counts, _ = screen(strict)
    audit = rows("radiometry.csv", folder)
    summary["radiometry"] = dict(
        checked=sum(int(r["paired"]) for r in audit),
        dn_mismatch=sum(int(r["dn_mismatch"]) for r in audit),
        land_mismatch=sum(int(r["mismatch_scl45"]) for r in audit),
        over_003=sum(int(r["over_003"]) for r in audit),
        affected_cells=len(changes), strict_support=len(strict),
        strict_both=counts["both_august"], strict_repeat=counts["also_spring"],
        strict_selected=len(alternate), different_candidates=len(alternate ^ selected))
    summary["extra_years"] = [s["site"] for s in sites if s["selected"] and s["extra_years"]]
    summary["priority"] = [s["site"] for s in sites if s["priority"]]
    periods = {}
    for period, k in (("spring", 4), ("aug", 2)):
        a, b, c, d = [float(r["mean_ndvi"]) for r in rows("timing.csv", folder) if r["period"] == period]
        periods[period] = dict(mean=round(fmean(x[k] for x in observed.values()), 6),
                               early=round(c-a, 6), late=round(d-b, 6),
                               midpoint=round((11*c+5*d-5*a-11*b)/16, 6))
    summary["landsat_ndvi"] = periods
    return summary, {"sensitivity.csv": grid, "sites.csv": sites, "annual.csv": annual}


def write(folder, summary, tables):
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "summary.json").write_text(json.dumps(summary, indent=2)+"\n", encoding="utf-8")
    for name, records in tables.items():
        with (folder / name).open("w", newline="", encoding="utf-8") as stream:
            writer = csv.DictWriter(stream, fieldnames=records[0], lineterminator="\n")
            writer.writeheader()
            writer.writerows(records)
