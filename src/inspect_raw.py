"""Inspect the JSON-stat files in data/raw. Reads only; changes nothing.

For each file listed in data/raw/MANIFEST.csv it prints:
- the structure (dimensions and codes) and the DOI
- counts: countries, years, cells, empty cells
- empty cells by country, by year, and by indicator/unit combination
- coverage of 2023: countries with no value, per indicator/unit combination
- where each flag appears (country, year, indicator/unit)
- minimum and maximum of each indicator/unit combination over the 27 countries
- duplicate rows (same country, year, indicator and unit more than once)
- zero values per indicator/unit combination (a zero may be an empty value)
- labels and codes of every dimension, with unusual ones marked
- hlth_cd_apr only: is TRT + PRVT equal to TOTAL?
- 5 random complete rows (fixed seed), to compare with the Eurostat website

At most 5 data rows are printed per file (project rule); everything else is
counts, positions or minimum/maximum values.

Usage (from the repo root):
    .venv/bin/python src/inspect_raw.py
"""

import csv
import json
import math
import os
import random
import re
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(ROOT, "data", "raw")
SEED = 20261219
N_RANDOM_ROWS = 5
CHECK_YEAR = "2023"
# Rounding tolerance for TRT + PRVT = TOTAL: values have 2 decimals, so the sum of
# two rounded values can differ from the rounded total by up to 0.01.
SUM_TOLERANCE = 0.0101

# ISO 3166-1 alpha-2 codes of the 27 EU countries, to compare with Eurostat's geo codes.
ISO_EU27 = {"AT", "BE", "BG", "CY", "CZ", "DE", "DK", "EE", "ES", "FI", "FR", "GR", "HR", "HU",
            "IE", "IT", "LT", "LU", "LV", "MT", "NL", "PL", "PT", "RO", "SE", "SI", "SK"}
# A label is marked as unusual if it holds extra explanation: brackets, a dash,
# a comma or a colon, or is longer than this.
LONG_LABEL = 30

# Dimensions that identify the indicator/unit combination in each dataset.
COMBO_DIMS = {"hlth_cd_apr": ["mortalit", "unit"], "hlth_sha11_hf": ["icha11_hf", "unit"]}


def ordered_codes(j, dim):
    index = j["dimension"][dim]["category"]["index"]
    return sorted(index, key=index.get)


def doi(j):
    for a in j.get("extension", {}).get("annotation", []):
        if a.get("type") == "DISSEMINATION_DOI_XML":
            m = re.search(r"(10\.\d{4,}/[^<\s\"]+)", a.get("title", ""))
            if m:
                return "https://doi.org/" + m.group(1)
    return None


def all_cells(j):
    """Every cell of the dimension grid: dict of codes + 'value' (None if empty) + 'flag'."""
    codes = [ordered_codes(j, d) for d in j["id"]]
    values = j["value"]
    status = j.get("status", {})
    cells = []
    for flat in range(math.prod(j["size"])):
        rest, key = flat, []
        for dim_codes, size in zip(reversed(codes), reversed(j["size"])):
            key.append(dim_codes[rest % size])
            rest //= size
        cell = dict(zip(j["id"], reversed(key)))
        # JSON-stat may store values as a dict (sparse) or a list (dense)
        v = values.get(str(flat)) if isinstance(values, dict) else values[flat]
        f = status.get(str(flat), "") if isinstance(status, dict) else (status[flat] or "")
        cell["value"], cell["flag"] = v, f
        cells.append(cell)
    return cells


def combo(cell, dims):
    return "/".join(cell[d] for d in dims)


def is_country(geo):
    return not geo.startswith(("EU", "EA"))


def section(title):
    print(f"\n  -- {title} --")


def inspect(path):
    with open(path, encoding="utf-8") as f:
        j = json.load(f)
    name = os.path.basename(path)
    dataset = os.path.splitext(name)[0]
    dims = COMBO_DIMS[dataset]
    cells = all_cells(j)
    empty = [c for c in cells if c["value"] is None]

    print("=" * 78)
    print(f"{name}: {j.get('label')}")
    print(f"  updated: {j.get('updated')}; DOI: {doi(j)}")
    section("Structure (dimension: number of codes: codes)")
    for dim, size in zip(j["id"], j["size"]):
        print(f"    {dim}: {size}: {' '.join(ordered_codes(j, dim))}")

    geos = ordered_codes(j, "geo")
    years = ordered_codes(j, "time")
    countries = [g for g in geos if is_country(g)]
    section("Counts")
    print(f"    countries: {len(countries)} (plus aggregates: {[g for g in geos if not is_country(g)]})")
    print(f"    years: {len(years)} ({years[0]}-{years[-1]})")
    print(f"    indicator/unit combinations ({'/'.join(dims)}): {sorted({combo(c, dims) for c in cells})}")
    print(f"    cells in the grid: {len(cells)}; with a value: {len(cells) - len(empty)}; empty: {len(empty)}")

    section("Empty cells by country (only those with at least one)")
    by_geo = Counter(c["geo"] for c in empty)
    print("    " + (", ".join(f"{g}: {by_geo[g]}" for g in geos if by_geo[g]) or "none"))
    section("Empty cells by year (only those with at least one)")
    by_year = Counter(c["time"] for c in empty)
    print("    " + (", ".join(f"{y}: {by_year[y]}" for y in years if by_year[y]) or "none"))
    section("Empty cells by indicator/unit")
    by_combo = Counter(combo(c, dims) for c in empty)
    for k in sorted({combo(c, dims) for c in cells}):
        detail = defaultdict(list)
        for c in empty:
            if combo(c, dims) == k:
                detail[c["geo"]].append(c["time"])
        where = "; ".join(f"{g} {','.join(ys)}" for g, ys in detail.items())
        print(f"    {k}: {by_combo[k]}" + (f"  ({where})" if where else ""))

    section(f"Coverage of {CHECK_YEAR}: countries/aggregates with no value")
    for k in sorted({combo(c, dims) for c in cells}):
        missing = [c["geo"] for c in empty if c["time"] == CHECK_YEAR and combo(c, dims) == k]
        print(f"    {k}: {len(missing)} missing" + (f": {' '.join(missing)}" if missing else ""))

    section("Flags: where each flag appears (combination: country years)")
    flag_labels = j.get("extension", {}).get("status", {}).get("label", {})
    flags = sorted({c["flag"] for c in cells if c["flag"]})
    if not flags:
        print("    no flags")
    for fl in flags:
        flagged = [c for c in cells if c["flag"] == fl]
        print(f"    '{fl}' ({flag_labels.get(fl, 'no label')}): {len(flagged)} cells"
              f" ({sum(c['value'] is None for c in flagged)} of them empty)")
        grouped = defaultdict(list)
        for c in flagged:
            grouped[(combo(c, dims), c["geo"])].append(c["time"])
        for (k, g), ys in sorted(grouped.items()):
            print(f"      {k}: {g} {','.join(ys)}")

    section("Minimum and maximum over the 27 countries (value, country, year)")
    for k in sorted({combo(c, dims) for c in cells}):
        vals = [c for c in cells if combo(c, dims) == k and c["value"] is not None and is_country(c["geo"])]
        lo = min(vals, key=lambda c: c["value"])
        hi = max(vals, key=lambda c: c["value"])
        print(f"    {k}: min {lo['value']} ({lo['geo']} {lo['time']}), max {hi['value']} ({hi['geo']} {hi['time']})")

    section("Duplicate rows (same country, year, indicator and unit)")
    keys = Counter(tuple(c[d] for d in j["id"]) for c in cells if c["value"] is not None)
    dup = {k: n for k, n in keys.items() if n > 1}
    print(f"    rows with a value: {sum(keys.values())}; distinct keys: {len(keys)}; duplicated keys: {len(dup)}")

    section("Types (one value per cell?)")
    value_types = Counter(type(c["value"]).__name__ for c in cells if c["value"] is not None)
    flag_types = Counter(type(c["flag"]).__name__ for c in cells)
    time_types = Counter(type(t).__name__ for t in years)
    print(f"    value types: {dict(value_types)}; flag types: {dict(flag_types)}; time code types: {dict(time_types)}")
    print(f"    values that are not a single number: "
          f"{sum(not isinstance(c['value'], (int, float)) for c in cells if c['value'] is not None)}")

    section("Zero values per indicator/unit (a zero may be an empty value)")
    for k in sorted({combo(c, dims) for c in cells}):
        zeros = [c for c in cells if combo(c, dims) == k and c["value"] == 0]
        print(f"    {k}: {len(zeros)}" + (": " + ", ".join(f"{c['geo']} {c['time']}" for c in zeros) if zeros else ""))

    section("Labels and codes (unusual ones marked with *)")
    for dim in j["id"]:
        labels = j["dimension"][dim]["category"].get("label", {})
        marked = []
        for code in ordered_codes(j, dim):
            label = labels.get(code, "")
            reasons = []
            if re.search(r"[()\[\],:]| - |\u2013", label) or len(label) > LONG_LABEL:
                reasons.append("label with extra explanation or long")
            if dim == "geo" and is_country(code) and code not in ISO_EU27:
                reasons.append("not an ISO 3166-1 code")
            marked.append(f"{'*' if reasons else ''}{code}={label!r}" + (f" [{'; '.join(reasons)}]" if reasons else ""))
        print(f"    {dim} ({j['dimension'][dim]['label']}): " + ", ".join(marked))
    iso_missing = sorted(ISO_EU27 - set(countries))
    print(f"    ISO codes of EU27 countries not used as geo codes: {iso_missing or 'none'}")

    if dataset == "hlth_cd_apr":
        section("Logic check: TRT + PRVT = TOTAL (same country, year, sex, unit)")
        table = {(c["geo"], c["time"], c["mortalit"]): c["value"] for c in cells}
        diffs, compared, incomplete = [], 0, 0
        for g in geos:
            for y in years:
                t, p, tot = (table.get((g, y, m)) for m in ("TRT", "PRVT", "TOTAL"))
                if None in (t, p, tot):
                    incomplete += 1
                    continue
                compared += 1
                diffs.append((round(t + p - tot, 4), g, y))
        exact = sum(d == 0 for d, _, _ in diffs)
        rounding = sum(0 < abs(d) <= SUM_TOLERANCE for d, _, _ in diffs)
        bigger = [x for x in diffs if abs(x[0]) > SUM_TOLERANCE]
        print(f"    country-years compared: {compared}; not comparable (a value missing): {incomplete}")
        print(f"    exactly equal: {exact}; differ by at most 0.01 (rounding): {rounding}; differ by more: {len(bigger)}")
        if diffs:
            print(f"    largest absolute difference: {max(abs(d) for d, _, _ in diffs)}")
            print(f"    differences seen: {dict(sorted(Counter(d for d, _, _ in diffs).items()))}")
        for d, g, y in sorted(bigger, key=lambda x: -abs(x[0]))[:20]:
            print(f"      {g} {y}: TRT + PRVT - TOTAL = {d}")

    section(f"{N_RANDOM_ROWS} random complete rows (seed {SEED})")
    rng = random.Random(SEED)
    for c in rng.sample([c for c in cells if c["value"] is not None], N_RANDOM_ROWS):
        print(f"    {c}")


def main():
    with open(os.path.join(RAW_DIR, "MANIFEST.csv"), newline="", encoding="utf-8") as f:
        files = [row["file_name"] for row in csv.DictReader(f)]
    for name in files:
        inspect(os.path.join(RAW_DIR, name))


if __name__ == "__main__":
    main()
