"""Follow one number of a final chart back to the raw data, file by file.

Default: Romania's treatable mortality rate in 2023, the top bar of chart 1 (199.7).
Each step reads the file itself and prints the row or cell it found, so the trace in
the report (section 4) comes from this output (logs/trace_number_output.txt).

Usage:
    python src/trace_number.py
"""

import json
import math
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
GEO, YEAR = "RO", 2023


def show(step, path, row):
    print("%d. %s" % (step, path))
    print("   " + row)


def main():
    print("Trace: treatable mortality (TRT, unit RT), %s, %d; chart 1 (report/figures/final/chart1.png)\n" % (GEO, YEAR))

    d = pd.read_csv(ROOT / "report/figures/data/chart1_data.csv")
    r = d[d["geo"] == GEO].iloc[0]
    show(1, "report/figures/data/chart1_data.csv (the data drawn in chart 1)",
         "geo=%s rank=%d treatable_rate=%s value_label=%s highlight=%s"
         % (r["geo"], r["rank"], r["treatable_rate"], r["value_label"], r["highlight"]))

    q = pd.read_csv(ROOT / "data/analysis/q2_treatable_ranking_2023.csv")
    r = q[q["geo"] == GEO].iloc[0]
    show(2, "data/analysis/q2_treatable_ranking_2023.csv (written by src/analysis.py)",
         "rank=%d geo=%s treatable_rate=%s difference_from_eu27=%s"
         % (r["rank"], r["geo"], r["treatable_rate"], r["difference_from_eu27"]))

    m = pd.read_csv(ROOT / "data/analysis/merged_country_year.csv")
    r = m[(m["geo"] == GEO) & (m["year"] == YEAR)].iloc[0]
    show(3, "data/analysis/merged_country_year.csv (merge of the two clean files on geo + year)",
         "geo=%s year=%d treatable_rate=%s oop_share=%s che_pps=%s"
         % (r["geo"], r["year"], r["treatable_rate"], r["oop_share"], r["che_pps"]))

    c = pd.read_csv(ROOT / "data/clean/hlth_cd_apr_clean.csv", dtype=str)
    r = c[(c["geo"] == GEO) & (c["year"] == str(YEAR)) & (c["mortalit"] == "TRT") & (c["unit"] == "RT")]
    assert len(r) == 1
    r = r.iloc[0]
    show(4, "data/clean/hlth_cd_apr_clean.csv (written by src/clean.py)",
         "mortalit=%s unit=%s geo=%s year=%s value_raw=%s value=%s flag=%s"
         % (r["mortalit"], r["unit"], r["geo"], r["year"], r["value_raw"], r["value"],
            r["flag"] if isinstance(r["flag"], str) else "(none)"))

    raw = json.loads((ROOT / "data/raw/hlth_cd_apr.json").read_text())
    want = {"freq": "A", "mortalit": "TRT", "sex": "T", "unit": "RT", "geo": GEO, "time": str(YEAR)}
    index, positions = 0, []
    for dim, size in zip(raw["id"], raw["size"]):
        cat = raw["dimension"][dim]["category"]["index"]
        pos = cat[want[dim]] if dim in want else 0
        positions.append("%s=%s (index %d of %d, counting from 0)" % (dim, want.get(dim, list(cat)[0]), pos, size))
        index = index * size + pos
    value = raw["value"][str(index)] if isinstance(raw["value"], dict) else raw["value"][index]
    show(5, "data/raw/hlth_cd_apr.json (the Eurostat API response, unchanged; see data/raw/MANIFEST.csv)",
         "JSON-stat cell index %d of %d cells (counting from 0): value=%s; dimensions %s"
         % (index, math.prod(raw["size"]), value, "; ".join(positions)))

    man = pd.read_csv(ROOT / "data/raw/MANIFEST.csv").set_index("file_name").loc["hlth_cd_apr.json"]
    print("\n   Downloaded %s from the Eurostat API; dataset last updated %s; sha256 %s"
          % (man["download_time_utc"], man["dataset_last_update"], man["sha256"]))


if __name__ == "__main__":
    main()
