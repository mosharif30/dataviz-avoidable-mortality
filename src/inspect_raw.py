"""Print the structure of each JSON-stat file in data/raw, at most 5 rows, and counts.

Counts: countries (geo codes other than EU aggregates), years, empty cells
(cells of the full dimension grid with no value), and the number of each flag.

Usage (from the repo root):
    .venv/bin/python src/inspect_raw.py
"""

import csv
import json
import math
import os
import re
from collections import Counter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(ROOT, "data", "raw")
MAX_ROWS = 5


def ordered_codes(j, dim):
    index = j["dimension"][dim]["category"]["index"]
    return sorted(index, key=index.get)


def cell_key(j, flat):
    rest, key = flat, []
    for dim, size in zip(reversed(j["id"]), reversed(j["size"])):
        key.append(ordered_codes(j, dim)[rest % size])
        rest //= size
    return dict(zip(j["id"], reversed(key)))


def doi(j):
    for a in j.get("extension", {}).get("annotation", []):
        if a.get("type") == "DISSEMINATION_DOI_XML":
            m = re.search(r"(10\.\d{4,}/[^<\s\"]+)", a.get("title", ""))
            if m:
                return "https://doi.org/" + m.group(1)
    return None


def inspect(path):
    with open(path, encoding="utf-8") as f:
        j = json.load(f)
    name = os.path.basename(path)
    print("=" * 78)
    print(f"{name}: {j.get('label')}")
    print(f"  updated: {j.get('updated')}; DOI: {doi(j)}")
    print("  Structure (dimension: number of codes: codes):")
    for dim, size in zip(j["id"], j["size"]):
        codes = ordered_codes(j, dim)
        print(f"    {dim}: {size}: {' '.join(codes)}")

    values = {int(k): v for k, v in j["value"].items()}
    status = {int(k): v for k, v in j.get("status", {}).items()}
    print(f"  First {MAX_ROWS} rows:")
    for flat in sorted(values)[:MAX_ROWS]:
        print(f"    {cell_key(j, flat)} value={values[flat]} flag={status.get(flat, '')!r}")

    geos = ordered_codes(j, "geo")
    countries = [g for g in geos if not g.startswith(("EU", "EA"))]
    total_cells = math.prod(j["size"])
    non_empty = sum(v is not None for v in values.values())
    flag_labels = j.get("extension", {}).get("status", {}).get("label", {})
    flags = Counter(status.values())
    print("  Counts:")
    print(f"    countries: {len(countries)} (plus aggregates: {[g for g in geos if g not in countries]})")
    print(f"    years: {len(ordered_codes(j, 'time'))} ({ordered_codes(j, 'time')[0]}-{ordered_codes(j, 'time')[-1]})")
    print(f"    cells in the grid: {total_cells}; with a value: {non_empty}; empty: {total_cells - non_empty}")
    print("    flags: " + (", ".join(f"{f!r} ({flag_labels.get(f, 'no label')}): {n}"
                                   for f, n in sorted(flags.items())) or "none"))
    empty_by_geo = Counter(cell_key(j, i)["geo"] for i in range(total_cells)
                           if values.get(i) is None)
    if empty_by_geo:
        print(f"    empty cells by geo: {dict(sorted(empty_by_geo.items()))}")


def main():
    with open(os.path.join(RAW_DIR, "MANIFEST.csv"), newline="", encoding="utf-8") as f:
        files = [row["file_name"] for row in csv.DictReader(f)]
    for name in files:
        inspect(os.path.join(RAW_DIR, name))


if __name__ == "__main__":
    main()
