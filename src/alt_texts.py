"""Exercise 11: alternative texts for the four final charts, with numbers from data/analysis.

Every number in the texts is read from data/analysis (not typed in). Writes
report/figures/final/alt_texts.md: a short alternative text (one or two sentences)
for each chart, and a longer description for the scatter plots (charts 2 and 3).
The texts describe what the charts show; they do not interpret it.

Usage:
    python src/alt_texts.py
"""

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
from rounding import one_decimal  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
ANALYSIS = ROOT / "data" / "analysis"
OUT = ROOT / "report" / "figures" / "final" / "alt_texts.md"
RATE = "age-standardised treatable deaths per 100,000 inhabitants under 75"


def read(name):
    return pd.read_csv(ANALYSIS / name, keep_default_na=False, na_values=[""])


def rho(v):
    return ("%.2f" % v).replace("-", "\u2212")


def names(df):
    return ", ".join("%s (%s)" % (r["geo_name"], r["geo"]) for _, r in df.iterrows())


def chart1():
    rank = read("q2_treatable_ranking_2023.csv")
    gap = read("q2_treatable_gap_2023.csv").set_index("measure")
    hi, lo, eu = gap.loc["highest"], gap.loc["lowest"], gap.loc["eu27_2020", "value"]
    above = int((rank["difference_from_eu27"] > 0).sum())
    alt = ("Column chart of treatable mortality (%s) in the 27 EU countries in 2023, sorted "
           "from %s (%.1f) on the left to %s (%.1f) on the right; %s's rate is %.1f times %s's. %d of the 27 countries are above "
           "the EU-27 rate of %.1f, shown as a dashed line."
           % (RATE, hi["geo_name"], hi["value"], lo["geo_name"], lo["value"], hi["geo_name"],
              gap.loc["ratio_highest_to_lowest", "value"], lo["geo_name"], above, eu))
    return alt, None


def scatter_long(df, x, axis, noun, article, fmt, sp, axis_note="", end_note=""):
    """Long description of a scatter plot against treatable_rate. fmt formats an x value;
    article ("an " or "") goes before noun after "have"."""
    top = df.nlargest(5, "treatable_rate")
    low = df.nsmallest(5, "treatable_rate")
    xtop = df.nlargest(5, x)
    y = df["treatable_rate"]
    return (
        "Each point is one EU country in 2023 (n = %d). The horizontal axis shows %s, from %s (%s) "
        "to %s (%s). %sThe vertical axis shows treatable mortality (%s), from %s (%s) to %s (%s). "
        "The five countries with the highest treatable mortality, %s, have %s%s between %s and %s. "
        "The five with the lowest, %s, have %s%s between %s and %s. "
        "The five countries with the highest %s, %s, have treatable mortality between %s and %s. "
        "Spearman's rho between the two variables is %s (n = %d). %sEvery point is labelled with its "
        "country code; the data of the chart are in `report/figures/data/`."
        % (len(df), axis, fmt(df[x].min()), df.loc[df[x].idxmin(), "geo_name"],
           fmt(df[x].max()), df.loc[df[x].idxmax(), "geo_name"], axis_note,
           RATE, one_decimal(y.min()), df.loc[y.idxmin(), "geo_name"], one_decimal(y.max()), df.loc[y.idxmax(), "geo_name"],
           names(top), article, noun, fmt(top[x].min()), fmt(top[x].max()),
           names(low), article, noun, fmt(low[x].min()), fmt(low[x].max()),
           noun, names(xtop), one_decimal(xtop["treatable_rate"].min()),
           one_decimal(xtop["treatable_rate"].max()),
           rho(sp["spearman_rho"]), int(sp["n"]), end_note))


def chart2():
    df = read("q1_oop_vs_treatable_2023.csv")
    sp = read("q1_spearman_2023.csv").set_index("sample")
    s_all, s_wo = sp.loc["all 27 countries"], sp.loc["without AT and CY"]
    tri = df[df["excluded_without_at_cy"]]
    alt = ("Scatter plot of the 27 EU countries in 2023: household out-of-pocket payments as a share of "
           "current health expenditure (%.1f%% to %.1f%%) against treatable mortality (%.1f to %.1f per "
           "100,000). A higher out-of-pocket share is associated with higher treatable mortality "
           "(Spearman rho = %s, n = %d; without Austria and Cyprus %s, n = %d)."
           % (df["oop_share"].min(), df["oop_share"].max(), df["treatable_rate"].min(),
              df["treatable_rate"].max(), rho(s_all["spearman_rho"]), int(s_all["n"]),
              rho(s_wo["spearman_rho"]), int(s_wo["n"])))
    end = ("%s are drawn as triangles, because Eurostat flags their out-of-pocket values '%s' "
           "(definition differs): %s. Without them, Spearman's rho is %s (n = %d). "
           % (" and ".join(tri["geo_name"]), "', '".join(sorted(set(tri["oop_share_flag"]))),
              "; ".join("%s %s%% and %s" % (r["geo_name"], one_decimal(r["oop_share"]), one_decimal(r["treatable_rate"]))
                        for _, r in tri.iterrows()),
              rho(s_wo["spearman_rho"]), int(s_wo["n"])))
    long = scatter_long(df, "oop_share",
                        "household out-of-pocket payments as a share of current health expenditure",
                        "out-of-pocket share", "an ", lambda v: one_decimal(v) + "%", s_all, end_note=end)
    return alt, long


def chart3():
    df = read("q3_che_vs_treatable_2023.csv")
    sp = read("q3_spearman_2023.csv").set_index("sample").loc["all 27 countries"]
    alt = ("Scatter plot of the 27 EU countries in 2023: current health expenditure per inhabitant "
           "({:,.0f} to {:,.0f} PPS) against treatable mortality ({:.1f} to {:.1f} per 100,000). Higher "
           "health spending per person is associated with lower treatable mortality (Spearman rho = {}, "
           "n = {})."
           .format(df["che_pps"].min(), df["che_pps"].max(), df["treatable_rate"].min(),
                   df["treatable_rate"].max(), rho(sp["spearman_rho"]), int(sp["n"])))
    long = scatter_long(df, "che_pps", "current health expenditure per inhabitant",
                        "health expenditure per inhabitant", "", "{:,.0f} PPS".format, sp,
                        axis_note="PPS (purchasing power standard) is a common currency that removes "
                                  "differences in price levels between countries. ")
    return alt, long


def chart4():
    ch = read("q4_eu27_treatable_changes.csv").set_index("comparison")
    c1, c2, c3 = ch.loc["2011 to 2019"], ch.loc["2019 to highest of 2020-2022"], ch.loc["2019 to 2023"]
    alt = ("Line chart of EU-27 treatable mortality (%s), 2011 to 2023, with the y axis starting at 80. "
           "It fell from %.1f in %d to %.1f in %d (%.1f%%), rose to %.1f in %d (+%.1f%%), and was %.1f in "
           "%d, %.1f%% below %d; COVID-19 deaths, from 2020, are not counted in this rate."
           % (RATE, c1["from_value"], c1["from_year"], c1["to_value"], c1["to_year"], c1["percent_change"],
              c2["to_value"], c2["to_year"], c2["percent_change"], c3["to_value"], c3["to_year"],
              abs(c3["percent_change"]), c3["from_year"]))
    return alt.replace("(-", "(\u2212"), None


def main():
    parts = ["# Alternative texts of the final charts",
             "",
             "Written by `python src/alt_texts.py`; every number is read from `data/analysis`. "
             "Short text: for the `alt` attribute of the image. Long description: for the scatter "
             "plots, next to the chart or linked from it."]
    for n, make in enumerate([chart1, chart2, chart3, chart4], 1):
        alt, long = make()
        parts += ["", "## Chart %d" % n, "", "![%s](chart%d.png)" % (alt, n), "", "**Alternative text.** " + alt]
        if long:
            parts += ["", "**Long description.** " + long]
        print("Chart %d\n  alt (%d words): %s" % (n, len(alt.split()), alt))
        if long:
            print("  long (%d words): %s" % (len(long.split()), long))
    OUT.write_text("\n".join(parts) + "\n")
    print("-> wrote %s" % OUT.relative_to(ROOT))


if __name__ == "__main__":
    main()
