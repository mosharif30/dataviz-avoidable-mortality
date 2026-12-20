"""Analysis stage: merge the two clean datasets and compute the numbers for Q1-Q4.

Reads only data/clean, writes only data/analysis. Every number written to a
file is also printed, so the run log (logs/analysis_output.txt) shows it.

The results are descriptive. A correlation between countries is an association
at country level, not a cause.

Usage:
    python src/analysis.py | tee logs/analysis_output.txt
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "clean"
OUT = ROOT / "data" / "analysis"

EU = "EU27_2020"
MERGE_YEARS = list(range(2014, 2024))  # 2014-2023
Q_YEAR = 2023
Q4_YEARS = list(range(2011, 2024))  # 2011-2023
Q4_BASE, Q4_COVID = 2019, [2020, 2021, 2022]
Q1_EXCLUDED = ["AT", "CY"]  # HF3 flag "d" (definition differs), see the cleaning report
KEY = ["geo", "year"]
LABELS = ["geo", "iso2", "geo_name", "year", "period"]

MORTALITY = {"TRT": "treatable_rate", "PRVT": "preventable_rate"}
EXPENDITURE = {"oop_share": ("HF3", "PC_CHE"), "che_pps": ("TOT_HF", "PPS_HAB")}
COLUMNS = LABELS + ["treatable_rate", "preventable_rate",
                    "oop_share", "oop_share_flag", "che_pps", "che_pps_flag"]


# --------------------------------------------------------------------------- #
# Reading and reshaping
# --------------------------------------------------------------------------- #
def read_clean(dataset):
    """A final clean file; only empty cells are missing (no 'NA' guessing)."""
    return pd.read_csv(CLEAN / f"{dataset}_clean.csv", keep_default_na=False, na_values=[""])


def mortality_wide(cd, years):
    """One row per geo and year: labels, treatable_rate and preventable_rate."""
    cd = cd[(cd["sex"] == "T") & (cd["unit"] == "RT") & cd["mortalit"].isin(list(MORTALITY))
            & cd["year"].isin(years)]
    values = (cd.pivot(index=KEY, columns="mortalit", values="value")  # fails on duplicate keys
                .rename(columns=MORTALITY).reset_index())
    values.columns.name = None
    labels = cd[LABELS].drop_duplicates()
    assert not labels.duplicated(KEY).any(), "labels differ inside one geo-year"
    return labels.merge(values, on=KEY, how="left", validate="one_to_one")


def expenditure_wide(hf, years):
    """One row per geo and year: oop_share, che_pps and the flag of each."""
    parts = []
    for column, (code, unit) in EXPENDITURE.items():
        s = hf[(hf["icha11_hf"] == code) & (hf["unit"] == unit) & hf["year"].isin(years)]
        s = s[KEY + ["value", "flag"]].rename(columns={"value": column, "flag": column + "_flag"})
        assert not s.duplicated(KEY).any(), "duplicate geo-year in %s/%s" % (code, unit)
        parts.append(s.set_index(KEY))
    labels = hf[hf["year"].isin(years)][LABELS].drop_duplicates().set_index(KEY)
    assert not labels.index.duplicated().any(), "labels differ inside one geo-year"
    return pd.concat(parts, axis=1).join(labels.add_suffix("_hf")).reset_index()


def merge_side(cd, hf, years, keep):
    """Merge mortality and expenditure on geo and year for the geos chosen by `keep`.

    Returns (merged rows that matched on both sides, report dict for printing).
    """
    mort = mortality_wide(cd, years)
    mort = mort[keep(mort["geo"])]
    exp = expenditure_wide(hf, years)
    exp = exp[keep(exp["geo"])]
    m = mort.merge(exp, on=KEY, how="outer", indicator=True, validate="one_to_one")
    matched = m[m["_merge"] == "both"].copy()
    label_mismatch = int(((matched["iso2"].fillna("") != matched["iso2_hf"].fillna(""))
                          | (matched["geo_name"] != matched["geo_name_hf"])
                          | (matched["period"] != matched["period_hf"])).sum())
    report = {
        "mortality_rows": len(mort),
        "expenditure_rows": len(exp),
        "matched_rows": len(matched),
        "unmatched": m[m["_merge"] != "both"][KEY + ["_merge"]],
        "label_mismatch": label_mismatch,
    }
    matched["year"] = matched["year"].astype(int)
    return matched[COLUMNS].sort_values(KEY).reset_index(drop=True), report


# --------------------------------------------------------------------------- #
# Statistics
# --------------------------------------------------------------------------- #
def spearman(x, y):
    """Spearman rank correlation and n, using only pairs where both values exist.

    Computed as the Pearson correlation of the average ranks (ties share the
    mean rank), which is the usual definition of Spearman's rho.
    """
    d = pd.DataFrame({"x": list(x), "y": list(y)}).dropna()
    if len(d) < 3:
        return float("nan"), len(d)
    return float(d["x"].rank().corr(d["y"].rank())), len(d)


def change(a, b):
    return b - a, (b - a) / a * 100


# --------------------------------------------------------------------------- #
# Printing and writing
# --------------------------------------------------------------------------- #
def show(title, df):
    print("\n" + title)
    print(df.to_string(index=False) if len(df) else "(none)")


def write(df, name):
    path = OUT / name
    df.to_csv(path, index=False)
    print("-> wrote %s (%d rows)" % (path.relative_to(ROOT), len(df)))


def main():
    pd.set_option("display.width", 200)
    pd.set_option("display.float_format", lambda v: "%.2f" % v)
    OUT.mkdir(parents=True, exist_ok=True)
    cd, hf = read_clean("hlth_cd_apr"), read_clean("hlth_sha11_hf")

    # ------------------------------------------------------------------ merge
    print("=" * 70)
    print("MERGE: country-year table, %d-%d, key geo + year" % (MERGE_YEARS[0], MERGE_YEARS[-1]))
    print("=" * 70)
    merged, rep = merge_side(cd, hf, MERGE_YEARS, lambda g: g != EU)
    print("Mortality side rows (27 countries):   %d" % rep["mortality_rows"])
    print("Expenditure side rows (27 countries): %d" % rep["expenditure_rows"])
    print("Matched rows:                         %d" % rep["matched_rows"])
    print("Rows with label differences between the two sides: %d" % rep["label_mismatch"])
    show("Rows that did not match:", rep["unmatched"])
    print("Countries: %d, years: %s" % (merged["geo"].nunique(), sorted(merged["year"].unique().tolist())))
    show("Empty values per column in the merged table:",
         merged.isna().sum().rename("empty").reset_index().rename(columns={"index": "column"}))
    show("Flags in the merged table (count of each flag per column):",
         pd.concat([merged[c].value_counts().rename_axis("flag").reset_index().assign(column=c)
                    for c in ["oop_share_flag", "che_pps_flag"]])[["column", "flag", "count"]])
    write(merged, "merged_country_year.csv")

    eu, rep_eu = merge_side(cd, hf, MERGE_YEARS, lambda g: g == EU)
    print("\nEU27_2020 side: mortality rows %d, expenditure rows %d, matched %d"
          % (rep_eu["mortality_rows"], rep_eu["expenditure_rows"], rep_eu["matched_rows"]))
    show("EU27_2020 rows that did not match:", rep_eu["unmatched"])
    write(eu, "eu27_2020_year.csv")

    y = merged[merged["year"] == Q_YEAR]
    eu_y = eu[eu["year"] == Q_YEAR]
    print("\nRows in %d: %d" % (Q_YEAR, len(y)))

    # --------------------------------------------------------------------- Q2
    print("\n" + "=" * 70)
    print("Q2 (%d): ranking of the 27 countries by treatable_rate (rank 1 = highest)" % Q_YEAR)
    print("=" * 70)
    eu_trt = float(eu_y["treatable_rate"].iloc[0])
    rank = y[["geo", "iso2", "geo_name", "treatable_rate"]].copy()
    rank = rank.sort_values(["treatable_rate", "geo"], ascending=[False, True])
    rank.insert(0, "rank", rank["treatable_rate"].rank(ascending=False, method="min").astype(int))
    rank["difference_from_eu27"] = (rank["treatable_rate"] - eu_trt).round(4)
    show("Ranking:", rank)
    hi, lo = rank.iloc[0], rank.iloc[-1]
    gap = pd.DataFrame([
        {"measure": "highest", "geo": hi["geo"], "geo_name": hi["geo_name"], "value": hi["treatable_rate"]},
        {"measure": "lowest", "geo": lo["geo"], "geo_name": lo["geo_name"], "value": lo["treatable_rate"]},
        {"measure": "difference_highest_minus_lowest", "geo": "", "geo_name": "",
         "value": round(hi["treatable_rate"] - lo["treatable_rate"], 4)},
        {"measure": "ratio_highest_to_lowest", "geo": "", "geo_name": "",
         "value": round(hi["treatable_rate"] / lo["treatable_rate"], 4)},
        {"measure": "eu27_2020", "geo": EU, "geo_name": eu_y["geo_name"].iloc[0], "value": eu_trt},
    ])
    show("Gap:", gap)
    write(rank, "q2_treatable_ranking_2023.csv")
    write(gap, "q2_treatable_gap_2023.csv")

    # --------------------------------------------------------------------- Q1
    print("\n" + "=" * 70)
    print("Q1 (%d): Spearman correlation, oop_share vs treatable_rate" % Q_YEAR)
    print("=" * 70)
    q1 = y[["geo", "iso2", "geo_name", "oop_share", "oop_share_flag", "treatable_rate"]].copy()
    q1["excluded_without_at_cy"] = q1["geo"].isin(Q1_EXCLUDED)
    show("Data:", q1)
    rows = []
    for sample, d in [("all 27 countries", q1),
                      ("without AT and CY", q1[~q1["excluded_without_at_cy"]])]:
        rho, n = spearman(d["oop_share"], d["treatable_rate"])
        rows.append({"sample": sample, "n": n, "spearman_rho": round(rho, 4)})
        print("%-18s n = %d, Spearman rho = %.3f" % (sample + ":", n, rho))
    write(q1, "q1_oop_vs_treatable_2023.csv")
    write(pd.DataFrame(rows), "q1_spearman_2023.csv")

    # --------------------------------------------------------------------- Q3
    print("\n" + "=" * 70)
    print("Q3 (%d): Spearman correlation, che_pps vs treatable_rate" % Q_YEAR)
    print("=" * 70)
    q3 = y[["geo", "iso2", "geo_name", "che_pps", "che_pps_flag", "treatable_rate"]].copy()
    show("Data:", q3)
    rho, n = spearman(q3["che_pps"], q3["treatable_rate"])
    print("all 27 countries: n = %d, Spearman rho = %.3f" % (n, rho))
    write(q3, "q3_che_vs_treatable_2023.csv")
    write(pd.DataFrame([{"sample": "all 27 countries", "n": n, "spearman_rho": round(rho, 4)}]),
          "q3_spearman_2023.csv")

    # --------------------------------------------------------------------- Q4
    print("\n" + "=" * 70)
    print("Q4: EU27_2020 treatable_rate %d-%d, and countries %d vs %d"
          % (Q4_YEARS[0], Q4_YEARS[-1], Q4_BASE, Q_YEAR))
    print("=" * 70)
    eu_series = mortality_wide(cd, Q4_YEARS)
    eu_series = eu_series[eu_series["geo"] == EU][["year", "period", "treatable_rate"]]
    eu_series = eu_series.sort_values("year").reset_index(drop=True)
    assert eu_series["year"].tolist() == Q4_YEARS and eu_series["treatable_rate"].notna().all()
    show("EU27_2020 treatable_rate by year:", eu_series)
    v = eu_series.set_index("year")["treatable_rate"]
    peak_year = int(v.loc[Q4_COVID].idxmax())
    rows = []
    for label, a, b in [("2011 to 2019", 2011, Q4_BASE),
                        ("2019 to highest of 2020-2022", Q4_BASE, peak_year),
                        ("2019 to 2023", Q4_BASE, Q_YEAR)]:
        diff, pct = change(v[a], v[b])
        rows.append({"comparison": label, "from_year": a, "from_value": v[a], "to_year": b,
                     "to_value": v[b], "difference": round(diff, 4), "percent_change": round(pct, 4)})
    changes = pd.DataFrame(rows)
    show("Changes:", changes)

    c = merged[merged["year"].isin([Q4_BASE, Q_YEAR])]
    c = c.pivot(index=["geo", "iso2", "geo_name"], columns="year", values="treatable_rate")
    c = c.rename(columns={Q4_BASE: "treatable_2019", Q_YEAR: "treatable_2023"}).reset_index()
    c.columns.name = None
    c["difference"] = (c["treatable_2023"] - c["treatable_2019"]).round(4)
    c["direction_2023_vs_2019"] = c["difference"].map(
        lambda d: "lower" if d < 0 else ("higher" if d > 0 else ("equal" if d == 0 else "missing")))
    show("Countries, %d vs %d:" % (Q4_BASE, Q_YEAR), c)
    counts = (c["direction_2023_vs_2019"].value_counts()
              .reindex(["lower", "higher", "equal", "missing"], fill_value=0)
              .rename_axis("direction_2023_vs_2019").reset_index())
    show("Number of countries by direction (2023 vs 2019):", counts)
    write(eu_series, "q4_eu27_treatable_2011_2023.csv")
    write(changes, "q4_eu27_treatable_changes.csv")
    write(c, "q4_countries_treatable_2019_vs_2023.csv")
    write(counts, "q4_countries_direction_counts.csv")


if __name__ == "__main__":
    main()
