"""Clean the two Eurostat datasets, following Section 1 of exercises/04-cleaning-report.md.

Reads only from data/raw and writes only to data/clean.

Versions (one chain per dataset):
- v1 is the raw JSON-stat file in data/raw. It is never changed.
- Every step that changes something writes a new file data/clean/<dataset>_vN.csv
  (v2, v3, ...). Earlier versions are never deleted.
- The final version is also written as data/clean/<dataset>_clean.csv.

Rules applied in every step:
- When a column is changed, the old column stays next to the new one.
- Flags stay in their own column (`flag`) and are never removed.
- An empty value is an empty cell in the CSV. It is never filled and never set to zero.
- EU27_2020 rows are never deleted; they are only marked in `is_aggregate`.
- Duplicates are deleted only if every column of the pair is identical (step 8, last).

Steps follow the eight items of the course checklist, in order. For each step the
script prints the item, what changed, how many rows or cells, and the versions.

Usage (from the repo root):
    .venv/bin/python src/clean.py
"""

import json
import math
import os
from collections import Counter

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(ROOT, "data", "raw")
CLEAN_DIR = os.path.join(ROOT, "data", "clean")
DATASETS = ["hlth_cd_apr", "hlth_sha11_hf"]

# Indicator and unit dimensions of each dataset (one "series" = one combination).
SERIES_DIMS = {"hlth_cd_apr": ["mortalit", "unit"], "hlth_sha11_hf": ["icha11_hf", "unit"]}
AGGREGATES = {"EU27_2020"}
# Eurostat geo code -> ISO 3166-1 alpha-2, where they differ. EU27_2020 has no ISO code.
ISO_DIFFERENT = {"EL": "GR"}
# Full unit definition for mortality: the JSON label is only "Rate" (see report, Section 1).
UNIT_LABEL_CD = "Age-standardised death rate per 100 000 inhabitants, deaths at ages 0-74"
# Short labels for charts (checklist item 6).
UNIT_SHORT = {"RT": "deaths per 100 000 (age-std., 0-74)",
              "PC_CHE": "% of current health expenditure",
              "PPS_HAB": "PPS per inhabitant"}
GEO_SHORT = {"EU27_2020": "EU-27"}
CONSTANT_SERIES = ("TOT_HF", "PC_CHE")  # total expenditure as a share of itself
COMMON_YEARS = (2011, 2023)


def period_of(year):
    if 2011 <= year <= 2019:
        return "pre_covid"
    if 2020 <= year <= 2022:
        return "covid"
    if year >= 2023:
        return "post_covid"
    return ""


# --------------------------------------------------------------------------- #
# Helpers
# --------------------------------------------------------------------------- #
def rel(path):
    return os.path.relpath(path, ROOT)


def insert_after(df, after, name, values):
    df = df.copy()
    df.insert(df.columns.get_loc(after) + 1, name, values)
    return df


def is_empty(series):
    return series.isna()


def read_raw(dataset):
    """v1: the raw JSON-stat file as a list of cells (codes, value, flag)."""
    path = os.path.join(RAW_DIR, dataset + ".json")
    with open(path, encoding="utf-8") as f:
        j = json.load(f)
    codes = []
    for d in j["id"]:
        index = j["dimension"][d]["category"]["index"]
        codes.append(sorted(index, key=index.get))
    values, status = j["value"], j.get("status") or {}
    cells = []
    for flat in range(math.prod(j["size"])):
        rest, key = flat, []
        for dim_codes, size in zip(reversed(codes), reversed(j["size"])):
            key.append(dim_codes[rest % size])
            rest //= size
        cell = dict(zip(j["id"], reversed(key)))
        v = values.get(str(flat)) if isinstance(values, dict) else values[flat]
        f = status.get(str(flat)) if isinstance(status, dict) else status[flat]
        cell["value"] = None if v is None else str(v)  # the number exactly as written in the JSON
        cell["flag"] = f if f else None
        cells.append(cell)
    return j, cells, path


class Chain:
    """Keeps the current table and its version number; writes a new version on change."""

    def __init__(self, dataset, raw_path):
        self.dataset = dataset
        self.version = 1
        self.path = raw_path
        self.df = None

    def label(self):
        return f"v{self.version} ({rel(self.path)})"

    def commit(self, df):
        before = self.label()
        self.version += 1
        self.path = os.path.join(CLEAN_DIR, f"{self.dataset}_v{self.version}.csv")
        df.to_csv(self.path, index=False, na_rep="")
        self.df = df
        return before, self.label()


def report(item, step, title, changed, affected, versions):
    print(f"\n[Item {item}] Step {step}: {title}")
    print(f"    what changed: {changed}")
    print(f"    rows or cells affected: {affected}")
    if versions is None:
        print("    version: no change, no new version")
    else:
        print(f"    version: {versions[0]} -> {versions[1]}")


def no_change(chain):
    return None


def counts(df, flag_col="flag"):
    flags = Counter(df[flag_col].dropna())
    return len(df), int(is_empty(df["value"]).sum()), dict(sorted(flags.items()))


def numeric(df):
    """The numeric value column: `value` before step 2.1, then still `value` (float)."""
    return pd.to_numeric(df["value"], errors="coerce")


# --------------------------------------------------------------------------- #
# Cleaning of one dataset
# --------------------------------------------------------------------------- #
def clean(dataset):
    j, cells, raw_path = read_raw(dataset)
    dims = j["id"]
    sdims = SERIES_DIMS[dataset]
    chain = Chain(dataset, raw_path)

    print("=" * 78)
    print(f"Dataset {dataset}: {j.get('label')}")
    n_cells = len(cells)
    n_empty_raw = sum(c["value"] is None for c in cells)
    flags_raw = dict(sorted(Counter(c["flag"] for c in cells if c["flag"]).items()))
    print(f"  v1 = {rel(raw_path)}: {n_cells} cells, {n_empty_raw} empty, flags {flags_raw}")

    # ---------------- Item 1: overall structure ---------------- #
    df = pd.DataFrame(cells, columns=dims + ["value", "flag"])
    v = chain.commit(df)
    report(1, "1.1", "Overall structure - reshape the JSON-stat grid into a tidy table",
           f"one row per cell, columns {list(df.columns)}; empty values and missing flags are empty cells",
           f"{n_cells} cells -> {len(df)} rows", v)

    years = sorted(df["time"].unique())
    report(1, "1.2", "Overall structure - years covered",
           f"checked only: years {years[0]}-{years[-1]} ({len(years)} years); all years kept; "
           f"a merge of the two datasets uses only {COMMON_YEARS[0]}-{COMMON_YEARS[1]}",
           "0", None)

    if dataset == "hlth_sha11_hf":
        mask = (df["icha11_hf"] == CONSTANT_SERIES[0]) & (df["unit"] == CONSTANT_SERIES[1])
        vals = pd.to_numeric(df.loc[mask, "value"], errors="coerce").dropna()
        all_100 = bool((vals == 100.0).all())
        print(f"\n    check: {'/'.join(CONSTANT_SERIES)} has {int(mask.sum())} rows, "
              f"{len(vals)} with a value, min {vals.min()}, max {vals.max()}, all equal to 100: {all_100}")
        if all_100:
            df = insert_after(df, "flag", "constant_series", mask)
            v = chain.commit(df)
            report(1, "1.3", "Overall structure - series with no information",
                   f"new column constant_series = True for {'/'.join(CONSTANT_SERIES)} (always 100); "
                   "rows are marked, not deleted",
                   f"{int(mask.sum())} rows marked True", v)
    else:
        report(1, "1.3", "Overall structure - series with no information",
               "not applicable to this dataset (no constant series)", "0", None)

    # ---------------- Item 2: type and format ---------------- #
    raw_text = df["value"]
    as_float = pd.to_numeric(raw_text, errors="raise")
    whole = raw_text.notna() & ~raw_text.fillna("").str.contains(r"[.eE]")
    df = df.rename(columns={"value": "value_raw"})
    df = insert_after(df, "value_raw", "value", as_float.astype(float))
    v = chain.commit(df)
    report(2, "2.1", "Type and format - value as a decimal number",
           "old column renamed value_raw (unchanged text from the JSON); new column value (decimal) next to it",
           f"{int(raw_text.notna().sum())} cells converted, of which {int(whole.sum())} were whole numbers; "
           f"{int(raw_text.isna().sum())} empty cells stay empty", v)

    df = insert_after(df, "time", "year", df["time"].astype(int))
    v = chain.commit(df)
    report(2, "2.2", "Type and format - year as an integer",
           "new column year (integer) next to the old text column time",
           f"{len(df)} rows", v)

    # ---------------- Item 3: measuring conventions ---------------- #
    if dataset == "hlth_cd_apr":
        labels = df["unit"].map({"RT": UNIT_LABEL_CD})
    else:
        labels = df["unit"].map(j["dimension"]["unit"]["category"]["label"])
    df = insert_after(df, "unit", "unit_label", labels)
    v = chain.commit(df)
    report(3, "3.1", "Measuring conventions - full unit definition",
           f"new column unit_label next to unit: {dict(sorted(zip(df['unit'], labels)))}",
           f"{len(df)} rows", v)

    flagged = df[df["flag"].notna()]
    by_series = Counter(zip(flagged["flag"], *(flagged[d] for d in sdims)))
    report(3, "3.2", "Measuring conventions - flags b, d and p",
           f"checked only: flags kept in column flag; count by letter {dict(sorted(Counter(flagged['flag']).items()))}; "
           f"by flag and series {dict(sorted(by_series.items()))}",
           f"0 changed ({len(flagged)} flagged cells)", None)
    for (flag, *series), g in flagged.groupby(["flag"] + sdims):
        where = {geo: sorted(gg["year"]) for geo, gg in g.groupby("geo")}
        print(f"    flag {flag} in {'/'.join(series)}: {where}")

    period = df["year"].map(period_of)
    df = insert_after(df, "year", "period", period)
    v = chain.commit(df)
    per_count = dict(Counter(period))
    report(3, "3.3", "Measuring conventions - COVID-19 period",
           "new column period next to year: pre_covid 2011-2019, covid 2020-2022, post_covid 2023 and later",
           f"{len(df)} rows: {per_count}", v)

    if dataset == "hlth_cd_apr":
        wide = df.pivot_table(index=["geo", "year"], columns="mortalit", values="value", aggfunc="first")
        diff = (wide["TRT"] + wide["PRVT"] - wide["TOTAL"]).round(2)
        dist = dict(sorted(Counter(diff.dropna()).items()))
        report(3, "3.4", "Measuring conventions - TRT + PRVT compared with TOTAL",
               f"checked only, no correction: differences over {len(diff.dropna())} country-years {dist}",
               "0", None)
    else:
        report(3, "3.4", "Measuring conventions - TRT + PRVT compared with TOTAL",
               "not applicable to this dataset", "0", None)

    # ---------------- Item 4: NULL values ---------------- #
    empty = df[is_empty(df["value"])]
    odd_text = df["value_raw"].notna() & pd.to_numeric(df["value_raw"], errors="coerce").isna()
    same_form = bool((is_empty(df["value"]) == df["value_raw"].isna()).all()) and not odd_text.any()
    report(4, "4.1", "NULL values - one form for empty values",
           f"checked only: every empty value is an empty cell in value_raw and value: {same_form}; "
           f"text markers instead of a number: {int(odd_text.sum())}; empty cells with a flag: "
           f"{int(empty['flag'].notna().sum())}",
           f"0 changed; {len(empty)} empty cells kept empty (not filled, not zero)", None)
    if len(empty):
        print(f"    empty cells by year: {dict(sorted(Counter(empty['year']).items()))}")
        print(f"    empty cells by geo: {dict(Counter(empty['geo']).most_common())}")
        print(f"    empty cells by series: {dict(sorted(Counter(zip(*(empty[d] for d in sdims))).items()))}")
        print(f"    empty cells by geo and year: "
              f"{dict(sorted(Counter(zip(empty['geo'], empty['year'])).items()))}")

    zero = df["value"] == 0
    zero_by_series = {"/".join(k): int(zero[(df[sdims[0]] == k[0]) & (df[sdims[1]] == k[1])].sum())
                      for k in sorted(set(zip(df[sdims[0]], df[sdims[1]])))}
    report(4, "4.2", "NULL values - zero values",
           f"checked only: zero values by series {zero_by_series}",
           f"0 changed; {int(zero.sum())} zero values in total", None)

    if dataset == "hlth_sha11_hf":
        mism = []
        for (geo, year, hf), g in df.groupby(["geo", "year", "icha11_hf"]):
            e = dict(zip(g["unit"], is_empty(g["value"])))
            if len(set(e.values())) > 1:
                mism.append(f"{geo} {year} {hf}: empty in {[u for u, x in e.items() if x]}")
        report(4, "4.3", "NULL values - units that do not match (one unit empty, the other not)",
               f"checked only, nothing computed from the other unit: {mism}",
               f"0 changed; {len(mism)} geo-year-scheme combinations", None)
    else:
        report(4, "4.3", "NULL values - units that do not match",
               "not applicable to this dataset (one unit)", "0", None)

    # ---------------- Item 5: multiple values in one cell ---------------- #
    filled = df["value_raw"].dropna()
    multi = int((~filled.str.fullmatch(r"-?\d+(\.\d+)?([eE]-?\d+)?")).sum())
    bad_flag = int((~df["flag"].dropna().str.fullmatch(r"[a-z]")).sum())
    report(5, "5.1", "Multiple values in one cell",
           f"checked only: values that are not one number: {multi}; flags that are not one letter: {bad_flag}",
           f"0 changed ({len(filled)} values checked)", None)

    # ---------------- Item 6: spelling, wording and capitalisation ---------------- #
    geo_labels = j["dimension"]["geo"]["category"]["label"]
    geo_name = df["geo"].map(lambda g: GEO_SHORT.get(g, geo_labels[g]))
    df = insert_after(df, "geo", "geo_name", geo_name)
    df = insert_after(df, "unit_label", "unit_short", df["unit"].map(UNIT_SHORT))
    v = chain.commit(df)
    report(6, "6.1", "Spelling, wording and capitalisation - short chart labels",
           f"new columns geo_name (next to geo; EU27_2020 -> 'EU-27', countries keep the Eurostat name) and "
           f"unit_short (next to unit_label): {dict(sorted(zip(df['unit'], df['unit_short'])))}",
           f"{len(df)} rows x 2 new cells", v)

    # ---------------- Item 7: disambiguation ---------------- #
    agg = df["geo"].isin(AGGREGATES)
    df = insert_after(df, "geo_name", "is_aggregate", agg)
    v = chain.commit(df)
    report(7, "7.1", "Disambiguation - mark the EU aggregate",
           "new column is_aggregate (True for EU27_2020); no row deleted",
           f"{int(agg.sum())} rows marked True, {int((~agg).sum())} False", v)

    iso = df["geo"].map(lambda g: None if g in AGGREGATES else ISO_DIFFERENT.get(g, g))
    df = insert_after(df, "geo", "iso2", iso)
    v = chain.commit(df)
    report(7, "7.2", "Disambiguation - ISO 3166-1 country code",
           "new column iso2 next to geo (EL -> GR; EU27_2020 has no ISO code and stays empty)",
           f"{int((iso.notna() & (iso != df['geo'])).sum())} rows where iso2 differs from geo; "
           f"{int(iso.isna().sum())} empty (EU27_2020)", v)

    if dataset == "hlth_cd_apr":
        df = insert_after(df, "mortalit", "mortality_type", df["mortalit"])
        v = chain.commit(df)
        report(7, "7.3", "Disambiguation - clear name for the mortality type",
               "new column mortality_type next to the old column mortalit (same codes TRT, PRVT, TOTAL)",
               f"{len(df)} rows", v)

        icd = sorted(df["icd10"].unique())
        if icd == ["TOTAL"]:
            df = df.drop(columns="icd10")
            v = chain.commit(df)
            report(7, "7.4", "Disambiguation - drop the constant column icd10",
                   "column icd10 removed: it is 'TOTAL' (all causes of death) in every row; "
                   "it stays in the earlier versions",
                   f"{len(df)} cells (1 column)", v)
        else:
            report(7, "7.4", "Disambiguation - drop the constant column icd10",
                   f"not done: icd10 is not constant {icd}", "0", None)
    else:
        report(7, "7.3", "Disambiguation - clear name for the mortality type",
               "not applicable to this dataset", "0", None)
        report(7, "7.4", "Disambiguation - drop the constant column icd10",
               "not applicable to this dataset", "0", None)

    # ---------------- Item 8: duplicates (last) ---------------- #
    key = [d for d in dims if d in df.columns]
    groups = df.groupby(key, dropna=False)
    dup_groups = [g for _, g in groups if len(g) > 1]
    not_identical = [g for g in dup_groups if len(g.astype(str).drop_duplicates()) > 1]
    n_extra = sum(len(g) - 1 for g in dup_groups)
    if dup_groups and not not_identical:
        before = len(df)
        df = df.drop_duplicates(keep="first").reset_index(drop=True)
        v = chain.commit(df)
        report(8, "8.1", "Duplicates",
               f"{len(dup_groups)} duplicated keys, every pair identical in all columns; extra copies deleted",
               f"{before - len(df)} rows deleted", v)
        n_deleted = before - len(df)
    else:
        changed = (f"checked only: {len(dup_groups)} duplicated keys on {key} "
                   f"({n_extra} extra rows); pairs not identical in every column: {len(not_identical)}; "
                   "nothing deleted")
        report(8, "8.1", "Duplicates", changed, "0 rows deleted", None)
        n_deleted = 0

    # ---------------- Final file ---------------- #
    final_path = os.path.join(CLEAN_DIR, f"{dataset}_clean.csv")
    df.to_csv(final_path, index=False, na_rep="")
    rows, n_empty, flags = counts(df)
    print(f"\n  final: {rel(final_path)} = copy of {chain.label()}")
    print(f"  columns ({len(df.columns)}): {list(df.columns)}")
    print(f"  before (v1): {n_cells} cells, {n_empty_raw} empty, flags {flags_raw} "
          f"({sum(flags_raw.values())} flagged)")
    print(f"  after (final): {rows} rows, {n_empty} empty, flags {flags} ({sum(flags.values())} flagged), "
          f"{int((df['value'] == 0).sum())} zero values")
    print(f"  rows = cells - duplicates deleted: {rows} = {n_cells} - {n_deleted}: {rows == n_cells - n_deleted}")


def main():
    os.makedirs(CLEAN_DIR, exist_ok=True)
    for dataset in DATASETS:
        clean(dataset)


if __name__ == "__main__":
    main()
