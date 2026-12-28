"""Exercise 6: the full merge log of the two clean datasets.

Reads data/clean (and data/analysis/merged_country_year.csv for the last comparison
only) and changes no data file: every step works on copies in memory. The merge is
written here again, without the functions of src/analysis.py, so that the comparison in
step 7 is a check of the analysis merge and not a copy of it.

The full output is printed and also written to logs/merge_log_output.txt.

Usage:
    python src/merge_log.py          # all countries and years; writes the log
    python src/merge_log.py --test   # AT, EL and EU27_2020, 2022-2024; prints only
"""

import argparse
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "clean"
MERGED = ROOT / "data" / "analysis" / "merged_country_year.csv"
LOG = ROOT / "logs" / "merge_log_output.txt"

CD, HF = "hlth_cd_apr", "hlth_sha11_hf"
KEY = ["geo", "year"]
LABELS = ["iso2", "geo_name", "period"]
EU = "EU27_2020"
ANALYSIS_YEARS = range(2014, 2024)  # 2014-2023
TEST_GEOS, TEST_YEARS = ["AT", "EL", EU], range(2022, 2025)
# Other codes in use for the same country (ISO 3166-1), and the Eurostat code
SAME_COUNTRY = {"GR": "EL"}

# new column -> how its series is selected in the clean file
CD_SERIES = {"treatable_rate": {"mortalit": "TRT", "unit": "RT"},
             "preventable_rate": {"mortalit": "PRVT", "unit": "RT"}}
HF_SERIES = {"oop_share": {"icha11_hf": "HF3", "unit": "PC_CHE"},
             "che_pps": {"icha11_hf": "TOT_HF", "unit": "PPS_HAB"}}
VALUES = list(CD_SERIES) + list(HF_SERIES)
ANALYSIS_COLUMNS = ["geo", "iso2", "geo_name", "year", "period", "treatable_rate", "preventable_rate",
                    "oop_share", "oop_share_flag", "che_pps", "che_pps_flag"]

_lines = []


def say(text=""):
    print(text)
    _lines.append(str(text))


def heading(text):
    say()
    say("=" * 78)
    say(text)
    say("=" * 78)


def read_clean(dataset):
    """A final clean file; only empty cells are missing (no 'NA' guessing)."""
    return pd.read_csv(CLEAN / f"{dataset}_clean.csv", keep_default_na=False, na_values=[""])


def span(years):
    years = sorted(set(int(y) for y in years))
    return "%d-%d (%d years)" % (years[0], years[-1], len(years))


# --------------------------------------------------------------------------- #
# Steps
# --------------------------------------------------------------------------- #
def select_series(df, series):
    """The rows of the chosen series, with the name of the new column in `column`."""
    parts = []
    for column, codes in series.items():
        mask = pd.Series(True, index=df.index)
        for name, code in codes.items():
            mask &= df[name] == code
        parts.append(df[mask].assign(column=column))
    return pd.concat(parts, ignore_index=True)


def one_row_per_country_year(long, series, flags):
    """Long rows -> one row per geo and year: labels, one value column per series, flags."""
    assert not long.duplicated(KEY + ["column"]).any(), "a country-year appears twice in one series"
    wide = long[KEY + LABELS].drop_duplicates()
    assert not wide.duplicated(KEY).any(), "the labels differ inside one country-year"
    for column in series:
        names = {"value": column, "flag": column + "_flag"}
        part = long[long["column"] == column][KEY + ["value"] + (["flag"] if flags else [])]
        wide = wide.merge(part.rename(columns=names), on=KEY, how="left", validate="one_to_one")
    return wide.sort_values(KEY).reset_index(drop=True)


def prepare(cd, hf):
    """The steps before the merge. Returns {'cd'|'hf': {'countries'|'eu': table}} and the row counts."""
    tables, counts = {}, []
    for name, df, series in [("cd", cd, CD_SERIES), ("hf", hf, HF_SERIES)]:
        long = select_series(df, series)
        is_eu = long["geo"] == EU
        tables[name] = {"countries": one_row_per_country_year(long[~is_eu], series, flags=name == "hf"),
                        "eu": one_row_per_country_year(long[is_eu], series, flags=name == "hf")}
        counts.append({
            "clean": len(df), "series": {c: int((long["column"] == c).sum()) for c in series},
            "selected": len(long), "long_countries": int((~is_eu).sum()), "long_eu": int(is_eu.sum()),
            "wide_countries": len(tables[name]["countries"]), "wide_eu": len(tables[name]["eu"])})
    return tables, counts


def outer_merge(left, right):
    """Full merge on geo and year; `_merge` says on which side each row exists."""
    return left.merge(right, on=KEY, how="outer", suffixes=("", "_hf"), indicator=True,
                      validate="one_to_one")


def merge_counts(m):
    c = m["_merge"].value_counts()
    return {"matched": int(c["both"]), "only_cd": int(c["left_only"]), "only_hf": int(c["right_only"]),
            "all": len(m)}


def unmatched(m, cd_keys, hf_keys):
    """Rows without a match, each with a reason worked out from the keys of the other file."""
    out = []
    for r in m[m["_merge"] != "both"].itertuples():
        here, other, keys = (CD, HF, hf_keys) if r[-1] == "left_only" else (HF, CD, cd_keys)
        if r.geo not in set(keys["geo"]):
            why = "the code %s is not in %s" % (r.geo, other)
        elif r.year not in set(keys["year"]):
            why = "%s has no rows for %d: its years are %s" % (other, r.year, span(keys["year"]))
        else:
            why = "%s has the country and the year, but not this pair" % other
        out.append({"geo": r.geo, "year": int(r.year), "only in": here, "reason": why})
    return pd.DataFrame(out, columns=["geo", "year", "only in", "reason"])


def correct_keys(df):
    """A copy with one form for each key; also the list of the keys that changed."""
    out = df.copy()
    out["geo"] = out["geo"].str.strip().str.upper().replace(SAME_COUNTRY)
    out["year"] = out["year"].astype(int)
    changed = sorted(set(zip(df["geo"], out["geo"])) - set(zip(out["geo"], out["geo"])))
    return out, changed


def analysis_part(m):
    """The part of the merge that the analysis uses: matched rows, 2014-2023, same columns."""
    part = m[(m["_merge"] == "both") & m["year"].isin(ANALYSIS_YEARS)]
    return part[ANALYSIS_COLUMNS].sort_values(KEY).reset_index(drop=True)


# --------------------------------------------------------------------------- #
# Printing
# --------------------------------------------------------------------------- #
def say_counts(title, m, m_eu):
    a, b = merge_counts(m), merge_counts(m_eu)
    say(title)
    say("%-46s %12s %10s %6s" % ("", "27 countries" if m["geo"].nunique() == 27 else "countries", EU, "both"))
    for label, k in [("Matched rows", "matched"),
                     ("Rows without a match, only in " + CD, "only_cd"),
                     ("Rows without a match, only in " + HF, "only_hf"),
                     ("All rows of the full merge", "all")]:
        say("%-46s %12d %10d %6d" % (label, a[k], b[k], a[k] + b[k]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--test", action="store_true", help="small range; the log file is not written")
    args = ap.parse_args()

    cd, hf = read_clean(CD), read_clean(HF)
    if args.test:
        cd, hf = [d[d["geo"].isin(TEST_GEOS) & d["year"].isin(TEST_YEARS)] for d in (cd, hf)]
        say("TEST RUN: only %s, %d-%d" % (", ".join(TEST_GEOS), TEST_YEARS[0], TEST_YEARS[-1]))
    say("Merge log (Exercise 6): %s and %s" % (CD, HF))

    # ---------------------------------------------------------------------- 1
    heading("1. THE DATASETS AND THE KEY")
    for name, df in [(CD, cd), (HF, hf)]:
        say("data/clean/%s_clean.csv: %d rows, %d columns, %d geo codes, years %s"
            % (name, len(df), df.shape[1], df["geo"].nunique(), span(df["year"])))
    say("Merge key: geo (country code) + year")

    # ---------------------------------------------------------------------- 2
    heading("2. STEPS BEFORE THE MERGE (rows after each step)")
    tables, (n_cd, n_hf) = prepare(cd, hf)
    row = "%-58s %12s %14s"
    say(row % ("step", CD, HF))
    say(row % ("clean file", n_cd["clean"], n_hf["clean"]))
    say(row % ("select the series", n_cd["selected"], n_hf["selected"]))
    for n, series in [(n_cd, CD_SERIES), (n_hf, HF_SERIES)]:
        for column, codes in series.items():
            cells = (n["series"][column], "") if n is n_cd else ("", n["series"][column])
            say(row % (("   %s -> %s" % (" / ".join(codes.values()), column),) + cells))
    say(row % ("separate EU27_2020: rows of the countries", n_cd["long_countries"], n_hf["long_countries"]))
    say(row % ("separate EU27_2020: rows of EU27_2020", n_cd["long_eu"], n_hf["long_eu"]))
    say(row % ("one row per country-year: countries", n_cd["wide_countries"], n_hf["wide_countries"]))
    say(row % ("one row per country-year: EU27_2020", n_cd["wide_eu"], n_hf["wide_eu"]))

    # ---------------------------------------------------------------------- 3
    heading("3. FULL (OUTER) MERGE ON A COPY, ALL YEARS OF BOTH FILES")
    left, right = tables["cd"]["countries"].copy(), tables["hf"]["countries"].copy()
    left_eu, right_eu = tables["cd"]["eu"].copy(), tables["hf"]["eu"].copy()
    m, m_eu = outer_merge(left, right), outer_merge(left_eu, right_eu)
    say_counts("Counts:", m, m_eu)
    lost = pd.concat([unmatched(m, left, right), unmatched(m_eu, left_eu, right_eu)], ignore_index=True)
    say("\nCodes without a match (country-year): %d" % len(lost))
    say(lost.to_string(index=False) if len(lost) else "(none)")
    say("\nReasons, with the number of rows:")
    for why, n in lost["reason"].value_counts().items():
        say("  %3d  %s" % (n, why))

    say("\nA match means that the row exists on both sides; its value can still be empty.")
    for label, t in [("countries", m), (EU, m_eu)]:
        both = t[t["_merge"] == "both"]
        gaps = both[both[VALUES].isna().any(axis=1)]
        say("Matched rows with at least one empty value, %s: %d of %d" % (label, len(gaps), len(both)))
        for year, g in gaps.groupby("year"):
            say("  %d: %s" % (year, ", ".join(g["geo"])))
        say("  empty cells per column: " + ", ".join("%s %d" % (c, both[c].isna().sum()) for c in VALUES))

    # ---------------------------------------------------------------------- 4
    heading("4. ARE THE CODES AND NAMES WRITTEN THE SAME WAY?")
    names_cd = cd[["geo", "geo_name", "iso2"]].drop_duplicates()
    names_hf = hf[["geo", "geo_name", "iso2"]].drop_duplicates()
    set_cd, set_hf = set(names_cd["geo"]), set(names_hf["geo"])
    say("geo codes: %d in %s, %d in %s, %d in both" % (len(set_cd), CD, len(set_hf), HF, len(set_cd & set_hf)))
    say("only in %s: %s" % (CD, ", ".join(sorted(set_cd - set_hf)) or "none"))
    say("only in %s: %s" % (HF, ", ".join(sorted(set_hf - set_cd)) or "none"))
    for name, codes in [(CD, set_cd), (HF, set_hf)]:
        say("Greece in %s: EL %s, GR %s" % (name, "yes" if "EL" in codes else "no", "yes" if "GR" in codes else "no"))
    for name, n in [(CD, names_cd), (HF, names_hf)]:
        say("codes with more than one name or ISO code inside %s: %d" % (name, n["geo"].duplicated().sum()))
    pairs = names_cd.merge(names_hf, on="geo", suffixes=("_cd", "_hf"))
    differ_name = pairs[pairs["geo_name_cd"] != pairs["geo_name_hf"]]
    differ_iso = pairs[pairs["iso2_cd"].fillna("") != pairs["iso2_hf"].fillna("")]
    say("codes with a different country name in the two files: %d of %d" % (len(differ_name), len(pairs)))
    say("codes with a different ISO code in the two files: %d of %d" % (len(differ_iso), len(pairs)))
    for name, df in [(CD, cd), (HF, hf)]:
        spaces = int((df["geo"] != df["geo"].str.strip()).sum() + (df["geo_name"] != df["geo_name"].str.strip()).sum())
        say("%s: cells of geo or geo_name with extra spaces: %d; geo not in capitals: %d; empty keys: %d; type of year: %s"
            % (name, spaces, (df["geo"] != df["geo"].str.upper()).sum(), df[KEY].isna().any(axis=1).sum(), df["year"].dtype))

    # ---------------------------------------------------------------------- 5
    heading("5. CORRECTIONS ON THE COPY")
    say("Rule: remove extra spaces, use capitals, GR -> EL (Eurostat code), year as an integer")
    fixed, n_changed = [], 0
    for name, df in [(CD, left), (HF, right), (CD + " " + EU, left_eu), (HF + " " + EU, right_eu)]:
        out, changed = correct_keys(df)
        fixed.append(out)
        n_changed += len(changed)
        say("%-24s keys changed: %d%s" % (name, len(changed), (" " + str(changed)) if changed else ""))
    repairable = lost[~lost["reason"].str.contains("has no rows for")]
    say("Rows without a match that a correction of the key could repair: %d" % len(repairable))
    if n_changed == 0 and repairable.empty and differ_name.empty:
        say("RESULT: there is nothing to correct. No key is written in two forms, and every row")
        say("without a match belongs to a year that the other file does not have.")
    else:
        say("RESULT: %d keys corrected; %d rows and %d names need a look" % (n_changed, len(repairable), len(differ_name)))

    # ---------------------------------------------------------------------- 6
    heading("6. COUNTS AGAIN AFTER THE CORRECTIONS")
    m2, m2_eu = outer_merge(fixed[0], fixed[1]), outer_merge(fixed[2], fixed[3])
    say_counts("Counts:", m2, m2_eu)
    same = merge_counts(m2) == merge_counts(m) and merge_counts(m2_eu) == merge_counts(m_eu)
    say("Same counts as before the corrections: %s" % ("yes" if same else "NO"))
    still = pd.concat([unmatched(m2, fixed[0], fixed[1]), unmatched(m2_eu, fixed[2], fixed[3])], ignore_index=True)
    say("Still without a match: %d rows" % len(still))
    for (side, year), g in still.groupby(["only in", "year"]):
        say("  only in %s, %d (%d): %s" % (side, year, len(g), ", ".join(g["geo"])))
    say("They stay without a match: no value is made up for them.")

    # ---------------------------------------------------------------------- 7
    heading("7. COMPARISON WITH THE MERGE OF THE ANALYSIS (%d-%d)" % (ANALYSIS_YEARS[0], ANALYSIS_YEARS[-1]))
    inside = m2[m2["year"].isin(ANALYSIS_YEARS)]
    say("Rows of the full merge in these years (countries): %d; matched: %d; without a match: %d"
        % (len(inside), (inside["_merge"] == "both").sum(), (inside["_merge"] != "both").sum()))
    mine = analysis_part(m2)
    theirs = pd.read_csv(MERGED, keep_default_na=False, na_values=[""])
    if args.test:
        theirs = theirs[theirs["geo"].isin(TEST_GEOS) & theirs["year"].isin(TEST_YEARS)].reset_index(drop=True)
    say("this script:                             %d rows, %d columns, %d countries, years %s"
        % (len(mine), mine.shape[1], mine["geo"].nunique(), span(mine["year"])))
    say("data/analysis/merged_country_year.csv:   %d rows, %d columns, %d countries, years %s"
        % (len(theirs), theirs.shape[1], theirs["geo"].nunique(), span(theirs["year"])))
    same_columns = list(mine.columns) == list(theirs.columns)
    same_keys = mine[KEY].values.tolist() == theirs[KEY].values.tolist()
    say("same columns in the same order: %s" % ("yes" if same_columns else "NO"))
    say("same country-years in the same order: %s" % ("yes" if same_keys else "NO"))
    identical = False
    if same_columns and same_keys:
        # compared as the text that would be written to a CSV file, so an empty cell equals an empty cell
        differ = int((mine.astype(object).where(mine.notna(), "").astype(str)
                      != theirs.astype(object).where(theirs.notna(), "").astype(str)).sum().sum())
        say("cells that differ: %d of %d" % (differ, mine.size))
        identical = differ == 0
    if not args.test:
        same_bytes = mine.to_csv(index=False).encode() == MERGED.read_bytes()
        say("same bytes as the file, when written as CSV: %s" % ("yes" if same_bytes else "NO"))
        identical = identical and same_bytes
    say("IDENTICAL: %s" % ("yes" if identical else "NO"))

    if args.test:
        print("\n(test run: %s not written)" % LOG.relative_to(ROOT))
    else:
        LOG.write_text("\n".join(_lines) + "\n", encoding="utf-8")
        print("\n-> wrote %s" % LOG.relative_to(ROOT))
    return 0 if identical else 1


if __name__ == "__main__":
    raise SystemExit(main())
