"""Exercise 7: test charts for Q1-Q4, each made with matplotlib and with Altair.

Reads only data/analysis. Writes:
    report/figures/tests/chartN_matplotlib.png and chartN_altair.png
    report/figures/data/chartN_data.csv   (the data drawn in chart N)

The layout follows the paper sketches in exercises/07-sketches/. Every number
in a title, subtitle, label or note is read from data/analysis, not typed in.

Sizes are set for the final width in the report, 16 cm (6.3 in): text is at
least 10 pt there. Altair sizes are CSS pixels (96 per inch), so 10 pt = 13.3 px.

Usage:
    python src/charts.py              # all four charts
    python src/charts.py --charts 1   # only chart 1 (quick test)
"""

import argparse
import textwrap
from importlib.metadata import version
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import altair as alt  # noqa: E402
import matplotlib.patheffects as pe  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
import pandas as pd  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
ANALYSIS = ROOT / "data" / "analysis"
TESTS = ROOT / "report" / "figures" / "tests"
DATA = ROOT / "report" / "figures" / "data"

# Okabe-Ito colours (colourblind-safe); grey for everything else. No green is used.
ORANGE, BLUE, VERMILLION = "#E69F00", "#0072B2", "#D55E00"
GREY, DARK_GREY, BAND_GREY, TEXT = "#BBBBBB", "#595959", "#E8E8E8", "#222222"

WIDTH_IN = 6.3  # final width in the report (16 cm)
DPI = 200
PT = {"title": 13, "subtitle": 11, "text": 10, "note": 10}  # all >= 10 pt
FONT = "DejaVu Sans"
WRAP = {"title": 54, "subtitle": 68, "note": 80}  # characters per line at WIDTH_IN

MPL = "matplotlib %s" % version("matplotlib")
ALT = "Altair %s (vl-convert-python %s)" % (version("altair"), version("vl-convert-python"))
MORTALITY = "hlth_cd_apr"
BOTH = "hlth_cd_apr, hlth_sha11_hf"
RATE_AXIS = "Treatable deaths per 100,000 inhabitants under 75"
HALO = [pe.withStroke(linewidth=3.5, foreground="white")]  # white outline: lines stop behind text


def px(points):
    return round(points * 96 / 72, 1)


def read(name):
    return pd.read_csv(ANALYSIS / name, keep_default_na=False, na_values=[""])


def lines(text, kind):
    return textwrap.wrap(text, WRAP[kind]) if text else []


def source(codes, library):
    return ("Data: Eurostat (%s), free re-use with acknowledgement. Chart made with %s."
            % (codes, library))


# --------------------------------------------------------------------------- #
# Shared frames: title on top, notes and source line below
# --------------------------------------------------------------------------- #
def mpl_figure(spec, plot_height_in, library, left_in=0.75, right_in=0.25, bottom_axis_in=0.55):
    """Figure with the title and subtitle on top and the notes + source below."""
    title, subtitle = lines(spec["title"], "title"), lines(spec["subtitle"], "subtitle")
    notes = [l for n in spec["notes"] + [source(spec["codes"], library)] for l in lines(n, "note")]
    top_in = 0.12 + len(title) * 0.24 + len(subtitle) * 0.2 + 0.15
    bottom_in = bottom_axis_in + 0.12 + len(notes) * 0.19 + 0.08
    height = top_in + plot_height_in + bottom_in
    fig = plt.figure(figsize=(WIDTH_IN, height), dpi=DPI)
    ax = fig.add_axes([left_in / WIDTH_IN, bottom_in / height,
                       (WIDTH_IN - left_in - right_in) / WIDTH_IN, plot_height_in / height])
    y = height - 0.12
    x0 = 0.1 / WIDTH_IN
    for line in title:
        fig.text(x0, y / height, line, fontsize=PT["title"], fontweight="bold", va="top", color=TEXT)
        y -= 0.24
    for line in subtitle:
        fig.text(x0, y / height, line, fontsize=PT["subtitle"], va="top", color=DARK_GREY)
        y -= 0.2
    y = 0.08 + len(notes) * 0.19
    for line in notes:
        fig.text(x0, y / height, line, fontsize=PT["note"], va="top", color=DARK_GREY)
        y -= 0.19
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.tick_params(labelsize=PT["text"], colors=TEXT)
    return fig, ax


def mpl_save(fig, name):
    path = TESTS / name
    fig.savefig(path, dpi=DPI)
    plt.close(fig)
    return path


def alt_frame(spec, chart, view_width, library):
    """Stack the chart and a text block for the notes + source; add the title."""
    notes = [l for n in spec["notes"] + [source(spec["codes"], library)] for l in lines(n, "note")]
    footer = alt.Chart(pd.DataFrame({"i": range(len(notes)), "line": notes})).mark_text(
        align="left", baseline="top", fontSize=px(PT["note"]), color=DARK_GREY, font=FONT,
    ).encode(
        x=alt.value(-60), y=alt.Y("i:O", axis=None), text="line:N",
    ).properties(width=view_width, height=len(notes) * px(PT["note"]) * 1.4)
    return alt.vconcat(chart, footer, spacing=8).properties(
        title=alt.TitleParams(
            text=lines(spec["title"], "title"), subtitle=lines(spec["subtitle"], "subtitle"),
            anchor="start", fontSize=px(PT["title"]), subtitleFontSize=px(PT["subtitle"]),
            color=TEXT, subtitleColor=DARK_GREY, font=FONT, subtitleFont=FONT, offset=12,
        ),
    ).configure_view(stroke=None).configure_axis(
        labelFontSize=px(PT["text"]), titleFontSize=px(PT["text"]), labelFont=FONT, titleFont=FONT,
        labelColor=TEXT, titleColor=TEXT, titleFontWeight="normal", grid=False,
    ).configure_text(font=FONT)


def alt_text(chart, encoding, **mark):
    """Text layer plus a white outline under it (the same halo as HALO in matplotlib)."""
    halo = chart.mark_text(**dict(mark, color="white", stroke="white", strokeWidth=4)).encode(**encoding)
    return [halo, chart.mark_text(**mark).encode(**encoding)]


def alt_save(chart, name):
    path = TESTS / name
    chart.save(path, scale_factor=DPI / 96)
    return path


def write_data(df, name):
    path = DATA / name
    df.to_csv(path, index=False)
    return path


# --------------------------------------------------------------------------- #
# Chart 1 (Q2): ranking of the 27 countries, 2023
# --------------------------------------------------------------------------- #
def chart1():
    rank = read("q2_treatable_ranking_2023.csv").sort_values("rank")
    gap = read("q2_treatable_gap_2023.csv").set_index("measure")
    hi, lo = gap.loc["highest"], gap.loc["lowest"]
    ratio, eu = gap.loc["ratio_highest_to_lowest", "value"], gap.loc["eu27_2020", "value"]
    df = rank[["rank", "geo", "geo_name", "treatable_rate"]].copy()
    df["highlight"] = df["geo"].map({hi["geo"]: "highest", lo["geo"]: "lowest"}).fillna("other")
    df["value_label"] = df["treatable_rate"].map("{:.1f}".format)
    df["eu27_2020"] = eu
    spec = {
        "title": "%s's treatable mortality rate is %.1f times %s's"
                 % (hi["geo_name"], ratio, lo["geo_name"]),
        "subtitle": "Age-standardised treatable deaths per 100,000 inhabitants under 75, "
                    "27 EU countries, 2023",
        "notes": ["Highlighted: the highest (%s, %s) and the lowest (%s, %s) rate. "
                  "Dashed line: EU-27 rate." % (hi["geo"], hi["geo_name"], lo["geo"], lo["geo_name"])],
        "codes": MORTALITY,
    }
    colors = {"highest": VERMILLION, "lowest": BLUE, "other": GREY}
    eu_label = "EU-27: %.1f" % eu
    xmax = df["treatable_rate"].max() * 1.13
    n = len(df)

    # matplotlib
    fig, ax = mpl_figure(spec, plot_height_in=0.2 * (n + 1), library=MPL, left_in=0.55)
    ypos = range(n)
    ax.barh(ypos, df["treatable_rate"], height=0.72, color=df["highlight"].map(colors))
    for yp, (_, r) in zip(ypos, df.iterrows()):
        bold = r["highlight"] != "other"
        ax.text(r["treatable_rate"] + xmax * 0.01, yp, r["value_label"], va="center",
                fontsize=PT["text"], fontweight="bold" if bold else "normal", color=TEXT,
                path_effects=HALO, zorder=4)
    ax.set_yticks(list(ypos), df["geo"])
    for tick, h in zip(ax.get_yticklabels(), df["highlight"]):
        tick.set_fontweight("bold" if h != "other" else "normal")
    ax.axvline(eu, color=TEXT, lw=1.1, ls=(0, (4, 3)), zorder=3)
    ax.text(eu + xmax * 0.01, n + 0.15, eu_label, va="center", fontsize=PT["text"],
            fontweight="bold", color=TEXT, path_effects=HALO, zorder=4)
    ax.set_ylim(n + 0.7, -0.7)  # one empty row at the bottom for the EU label
    ax.set_xlim(0, xmax)
    ax.set_xlabel(RATE_AXIS, fontsize=PT["text"], color=TEXT)
    ax.tick_params(axis="y", length=0)
    ax.spines["left"].set_visible(False)
    m = mpl_save(fig, "chart1_matplotlib.png")

    # Altair
    domain = df["geo"].tolist() + [" "]
    bold_geos = str(df.loc[df["highlight"] != "other", "geo"].tolist())
    y = alt.Y("geo:N", sort=None, scale=alt.Scale(domain=domain), axis=alt.Axis(
        title=None, ticks=False, domain=False,
        labelFontWeight=alt.expr("indexof(%s, datum.value) >= 0 ? 'bold' : 'normal'" % bold_geos)))
    x = alt.X("treatable_rate:Q", scale=alt.Scale(domain=[0, xmax], nice=False),
              axis=alt.Axis(title=RATE_AXIS))
    base = alt.Chart(df)
    bars = base.mark_bar(height=13).encode(
        y=y, x=x, color=alt.Color("highlight:N", legend=None, scale=alt.Scale(
            domain=list(colors), range=list(colors.values()))))
    enc = {"y": y, "x": x, "text": "value_label:N"}
    text_plain = alt_text(base.transform_filter("datum.highlight == 'other'"), enc,
                          align="left", dx=4, fontSize=px(PT["text"]), color=TEXT)
    text_bold = alt_text(base.transform_filter("datum.highlight != 'other'"), enc,
                         align="left", dx=4, fontSize=px(PT["text"]), fontWeight="bold", color=TEXT)
    rule = alt.Chart().mark_rule(color=TEXT, strokeDash=[4, 3], strokeWidth=1.1).encode(x=alt.datum(eu))
    eu_text = alt_text(alt.Chart(pd.DataFrame({"geo": [" "], "treatable_rate": [eu], "t": [eu_label]})),
                       {"y": y, "x": x, "text": "t:N"},
                       align="left", dx=4, fontSize=px(PT["text"]), fontWeight="bold", color=TEXT)
    view_w = 500
    layered = alt.layer(bars, rule, *text_plain, *text_bold, *eu_text).properties(
        width=view_w, height=17 * (n + 1))
    a = alt_save(alt_frame(spec, layered, view_w, ALT), "chart1_altair.png")

    d = write_data(df, "chart1_data.csv")
    return spec, [m, a, d], {"highest": (hi["geo"], hi["value"]), "lowest": (lo["geo"], lo["value"]),
                             "ratio": ratio, "eu27_2020": eu}


# --------------------------------------------------------------------------- #
# Charts 2 and 3: scatter plots against treatable_rate, 2023
# --------------------------------------------------------------------------- #
# Label placement. Plot area of the scatter plots in CSS px (Altair); the
# matplotlib plot area is about the same size (5.3 x 3.9 in = 509 x 374 px).
VIEW_W, VIEW_H = 500, 360
CHAR_W, TEXT_H, POINT_R, GAP = 9.0, 15.0, 6.0, 3.0  # px, slightly larger than the real sizes


def place_labels(df, x, y, xmax, ymax, first=()):
    """Choose a position for each country label so that no two labels overlap and
    no label covers a point. Greedy: the most crowded points are placed first; each
    label tries 8 positions next to its point, then the same 8 further away (drawn
    with a leader line). Returns label_x, label_y (data units), label_align, leader.
    """
    cx = (df[x] / xmax * VIEW_W).tolist()
    cy = (VIEW_H - df[y] / ymax * VIEW_H).tolist()  # px, y down
    near = [sum((cx[i] - cx[j]) ** 2 + (cy[i] - cy[j]) ** 2 < 45 ** 2 for j in range(len(cx)))
            for i in range(len(cx))]
    order = sorted(range(len(cx)), key=lambda i: (df["geo"].iloc[i] not in first, -near[i], i))
    d = POINT_R + GAP
    v = POINT_R + GAP + TEXT_H / 2
    ring = [(d, 0, "left"), (-d, 0, "right"), (0, -v, "center"), (0, v, "center"),
            (d * 0.8, -v * 0.8, "left"), (d * 0.8, v * 0.8, "left"),
            (-d * 0.8, -v * 0.8, "right"), (-d * 0.8, v * 0.8, "right")]
    candidates = [(dx, dy, a, False) for dx, dy, a in ring]
    candidates += [(dx * k, dy * k, a, True) for k in (2.6, 3.6) for dx, dy, a in ring]
    boxes, segments, result = [], [], {}

    def box(ax, ay, align, width):
        x0 = {"left": ax, "right": ax - width, "center": ax - width / 2}[align]
        return (x0, ay - TEXT_H / 2, x0 + width, ay + TEXT_H / 2)

    def dist(px_, py_, b):  # distance from a point to a box (0 inside)
        ddx = max(b[0] - px_, 0, px_ - b[2])
        ddy = max(b[1] - py_, 0, py_ - b[3])
        return (ddx ** 2 + ddy ** 2) ** 0.5

    def in_box(px_, py_, b, pad=0.0):
        return b[0] - pad < px_ < b[2] + pad and b[1] - pad < py_ < b[3] + pad

    def free(i, b, anchor, leader):
        """The box is inside the plot, overlaps no label, keeps 12 px from every other
        point, and its own point is clearly the nearest point (so it reads as its label).
        A leader line must not pass through another label or point."""
        if b[0] < 0 or b[1] < 0 or b[2] > VIEW_W or b[3] > VIEW_H:
            return False
        if any(b[0] < o[2] and o[0] < b[2] and b[1] < o[3] and o[1] < b[3] for o in boxes):
            return False
        if any(in_box(sx, sy, b, 2) for seg in segments for sx, sy in seg):
            return False  # an earlier leader line would cross this label
        own = dist(cx[i], cy[i], b)
        if own < POINT_R:
            return False
        for j in range(len(cx)):
            if j != i:
                other = dist(cx[j], cy[j], b)
                if other < 12 or (not leader and other < 1.3 * own):
                    return False
        if leader:
            for t in [k / 12 for k in range(2, 11)]:
                sx, sy = cx[i] + t * (anchor[0] - cx[i]), cy[i] + t * (anchor[1] - cy[i])
                if any(in_box(sx, sy, o, 2) for o in boxes):
                    return False
                if any(j != i and (cx[j] - sx) ** 2 + (cy[j] - sy) ** 2 < (POINT_R + 2) ** 2
                       for j in range(len(cx))):
                    return False
        return True

    for i in order:
        width = CHAR_W * len(df["geo"].iloc[i])
        for dx, dy, align, leader in candidates:
            b = box(cx[i] + dx, cy[i] + dy, align, width)
            if free(i, b, (cx[i] + dx, cy[i] + dy), leader):
                break
        else:  # no free place: keep the first choice (reported in the output)
            dx, dy, align, leader = candidates[0]
            b = box(cx[i] + dx, cy[i] + dy, align, width)
            print("  warning: no free label position for %s" % df["geo"].iloc[i])
        boxes.append(b)
        if leader:
            segments.append([(cx[i] + t / 12 * dx, cy[i] + t / 12 * dy) for t in range(2, 11)])
        result[i] = ((cx[i] + dx) / VIEW_W * xmax, (VIEW_H - cy[i] - dy) / VIEW_H * ymax, align, leader)
    out = df.copy()
    out["label_x"] = [result[i][0] for i in range(len(df))]
    out["label_y"] = [result[i][1] for i in range(len(df))]
    out["label_align"] = [result[i][2] for i in range(len(df))]
    out["leader"] = [result[i][3] for i in range(len(df))]
    return out


def scatter(df, x, xlabel, xmax, ymax, spec, highlight, shape_col, files):
    """Draw one scatter plot with both libraries; return the data and files written."""
    df = place_labels(df, x, "treatable_rate", xmax, ymax, first=highlight)
    df["bold"] = df["geo"].isin(highlight)
    if shape_col is None:
        df["shape"] = "circle"
    else:
        df["shape"] = df[shape_col].map({True: "triangle", False: "circle"})
    color = {"circle": BLUE, "triangle": ORANGE}
    lead = df[df["leader"]]

    # matplotlib: leader lines, then labels, then points on top
    fig, ax = mpl_figure(spec, plot_height_in=3.9, library=MPL, left_in=0.75)
    for _, r in lead.iterrows():
        ax.plot([r[x], r["label_x"]], [r["treatable_rate"], r["label_y"]], color=DARK_GREY, lw=0.7, zorder=1)
    for _, r in df.iterrows():
        ax.text(r["label_x"], r["label_y"], r["geo"], ha=r["label_align"], va="center",
                fontsize=PT["text"], fontweight="bold" if r["bold"] else "normal", color=TEXT,
                path_effects=HALO, zorder=2)
    for shape, marker in (("circle", "o"), ("triangle", "^")):
        s = df[df["shape"] == shape]
        ax.scatter(s[x], s["treatable_rate"], marker=marker, s=46 if marker == "o" else 62,
                   color=color[shape], edgecolor="white", linewidth=0.6, zorder=3)
    ax.set_xlim(0, xmax)
    ax.set_ylim(0, ymax)
    ax.set_xlabel(xlabel, fontsize=PT["text"], color=TEXT)
    ax.set_ylabel(RATE_AXIS, fontsize=PT["text"], color=TEXT)
    m = mpl_save(fig, files[0])

    # Altair: same order of layers
    xscale = alt.Scale(domain=[0, xmax], nice=False)
    yscale = alt.Scale(domain=[0, ymax], nice=False)
    xs = alt.X("%s:Q" % x, scale=xscale, axis=alt.Axis(title=xlabel))
    ys = alt.Y("treatable_rate:Q", scale=yscale, axis=alt.Axis(title=RATE_AXIS))
    layers = []
    if len(lead):
        layers.append(alt.Chart(lead).mark_rule(color=DARK_GREY, strokeWidth=0.7).encode(
            x=xs, y=ys, x2="label_x:Q", y2="label_y:Q"))
    for align in ("left", "right", "center"):
        for bold in (False, True):
            sub = df[(df["label_align"] == align) & (df["bold"] == bold)]
            if len(sub):
                layers += alt_text(alt.Chart(sub), {
                    "x": alt.X("label_x:Q", scale=xscale), "y": alt.Y("label_y:Q", scale=yscale),
                    "text": "geo:N"}, align=align, baseline="middle", fontSize=px(PT["text"]),
                    color=TEXT, fontWeight="bold" if bold else "normal")
    layers.append(alt.Chart(df).mark_point(filled=True, size=70, stroke="white", strokeWidth=0.6,
                                           opacity=1).encode(
        x=xs, y=ys,
        shape=alt.Shape("shape:N", legend=None, scale=alt.Scale(
            domain=["circle", "triangle"], range=["circle", "triangle-up"])),
        color=alt.Color("shape:N", legend=None, scale=alt.Scale(
            domain=list(color), range=list(color.values())))))
    chart = alt.layer(*layers).properties(width=VIEW_W, height=VIEW_H)
    a = alt_save(alt_frame(spec, chart, VIEW_W, ALT), files[1])
    return df, [m, a]


def rho_text(rho):
    return ("%.2f" % rho).replace("-", "\u2212")  # typographic minus sign


def corr_words(rho):
    return ("higher", "positive") if rho > 0 else ("lower", "negative")


def chart2():
    df = read("q1_oop_vs_treatable_2023.csv")
    sp = read("q1_spearman_2023.csv").set_index("sample")
    rho, n = sp.loc["all 27 countries", "spearman_rho"], int(sp.loc["all 27 countries", "n"])
    rho2, n2 = sp.loc["without AT and CY", "spearman_rho"], int(sp.loc["without AT and CY", "n"])
    excluded = df[df["excluded_without_at_cy"]]
    flags = sorted(set(excluded["oop_share_flag"].dropna()))
    hi = df.loc[df["treatable_rate"].idxmax(), "geo"]
    spec = {
        "title": "A higher out-of-pocket share is associated with %s treatable mortality "
                 "(Spearman rho = %s)" % (corr_words(rho)[0], rho_text(rho)),
        "subtitle": "Spearman rho = %s, n = %d · 27 EU countries, 2023" % (rho_text(rho), n),
        "notes": ["Triangles: %s. Eurostat flags their out-of-pocket values '%s' (definition differs). "
                  "Without them: Spearman rho = %s, n = %d."
                  % (" and ".join(excluded["geo"]), "', '".join(flags), rho_text(rho2), n2)],
        "codes": BOTH,
    }
    xmax = round(df["oop_share"].max() * 1.12 + 0.5)
    ymax = round(df["treatable_rate"].max() * 1.08 + 0.5)
    data, files = scatter(df, "oop_share",
                          "Household out-of-pocket payments, % of current health expenditure",
                          xmax, ymax, spec, [hi], "excluded_without_at_cy",
                          ["chart2_matplotlib.png", "chart2_altair.png"])
    files.append(write_data(data, "chart2_data.csv"))
    return spec, files, {"rho": rho, "n": n, "rho_without_at_cy": rho2, "n_without_at_cy": n2}


def chart3():
    df = read("q3_che_vs_treatable_2023.csv")
    sp = read("q3_spearman_2023.csv").set_index("sample")
    rho, n = sp.loc["all 27 countries", "spearman_rho"], int(sp.loc["all 27 countries", "n"])
    hi = df.loc[df["treatable_rate"].idxmax(), "geo"]
    spec = {
        "title": "Higher health spending per person is associated with %s treatable mortality "
                 "(Spearman rho = %s)" % (corr_words(rho)[0], rho_text(rho)),
        "subtitle": "Spearman rho = %s, n = %d · 27 EU countries, 2023" % (rho_text(rho), n),
        "notes": ["PPS: purchasing power standard, a common currency that removes differences "
                  "in price levels between countries."],
        "codes": BOTH,
    }
    xmax = round(df["che_pps"].max() * 1.1, -2)
    ymax = round(df["treatable_rate"].max() * 1.08 + 0.5)
    data, files = scatter(df, "che_pps", "Current health expenditure per inhabitant (PPS)",
                          xmax, ymax, spec, [hi], None,
                          ["chart3_matplotlib.png", "chart3_altair.png"])
    files.append(write_data(data, "chart3_data.csv"))
    return spec, files, {"rho": rho, "n": n}


# --------------------------------------------------------------------------- #
# Chart 4 (Q4): EU-27 treatable mortality 2011-2023
# --------------------------------------------------------------------------- #
LABEL_YEARS = [2011, 2019, 2021, 2023]
COVID = (2020, 2022)


def chart4():
    df = read("q4_eu27_treatable_2011_2023.csv")
    ch = read("q4_eu27_treatable_changes.csv").set_index("comparison")
    c1, c2, c3 = ch.loc["2011 to 2019"], ch.loc["2019 to highest of 2020-2022"], ch.loc["2019 to 2023"]
    peak = int(c2["to_year"])
    labels = sorted(set(LABEL_YEARS) | {peak})
    word = lambda p, neg, pos: neg if p < 0 else pos  # noqa: E731
    spec = {
        "title": "EU treatable mortality %s %.1f%% in 2011–2019, %s %.1f%% by %d, "
                 "and in 2023 was %.1f%% %s 2019"
                 % (word(c1["percent_change"], "fell", "rose"), abs(c1["percent_change"]),
                    word(c2["percent_change"], "fell", "rose"), abs(c2["percent_change"]), peak,
                    abs(c3["percent_change"]), word(c3["percent_change"], "below", "above")),
        "subtitle": "EU-27, age-standardised treatable deaths per 100,000 inhabitants under 75",
        "notes": ["COVID-19 deaths are not counted in this rate: from 2020 Eurostat counts them as "
                  "preventable, not treatable. Grey band: %d–%d." % COVID],
        "codes": MORTALITY,
    }
    ymax = 120
    df = df.copy()
    df["labelled"] = df["year"].isin(labels)
    df["value_label"] = df.apply(
        lambda r: ("%.1f (%d)" % (r["treatable_rate"], r["year"]) if r["year"] == peak
                   else "%.1f" % r["treatable_rate"]) if r["labelled"] else "", axis=1)
    above = {2011: 0.06, 2019: -0.07, peak: 0.06, 2023: -0.07}
    df["label_y"] = [v + above.get(yr, 0) * ymax for yr, v in zip(df["year"], df["treatable_rate"])]
    df["covid_band"] = df["year"].between(*COVID)
    band = (COVID[0] - 0.5, COVID[1] + 0.5)
    xticks = [2011, 2019, 2023]

    # matplotlib
    fig, ax = mpl_figure(spec, plot_height_in=3.0, library=MPL, left_in=0.7)
    ax.axvspan(*band, color=BAND_GREY, zorder=0, lw=0)
    ax.text(sum(band) / 2, ymax * 0.97, "COVID-19 years", ha="center", va="top",
            fontsize=PT["text"], color=DARK_GREY)
    ax.plot(df["year"], df["treatable_rate"], color=BLUE, lw=2.2, zorder=2)
    s = df[df["labelled"]]
    ax.scatter(s["year"], s["treatable_rate"], color=BLUE, s=36, zorder=3, edgecolor="white", lw=0.8)
    for _, r in s.iterrows():
        ax.text(r["year"], r["label_y"], r["value_label"], ha="center", va="center",
                fontsize=PT["text"], fontweight="bold", color=TEXT, path_effects=HALO, zorder=4)
    ax.set_xlim(2010.2, 2023.6)
    ax.set_ylim(0, ymax)
    ax.set_xticks(xticks, [str(t) for t in xticks])
    ax.set_ylabel(RATE_AXIS.replace(" inhabitants", ""), fontsize=PT["text"], color=TEXT)
    m = mpl_save(fig, "chart4_matplotlib.png")

    # Altair
    xscale = alt.Scale(domain=[2010.2, 2023.6], nice=False)
    yscale = alt.Scale(domain=[0, ymax], nice=False)
    xs = alt.X("year:Q", scale=xscale, axis=alt.Axis(values=xticks, format="d", title=None))
    ys = alt.Y("treatable_rate:Q", scale=yscale,
               axis=alt.Axis(title=RATE_AXIS.replace(" inhabitants", ""), titleAngle=-90))
    band_df = pd.DataFrame({"start": [band[0]], "end": [band[1]], "mid": [sum(band) / 2],
                            "top": [ymax * 0.97], "t": ["COVID-19 years"]})
    rect = alt.Chart(band_df).mark_rect(color=BAND_GREY).encode(x=alt.X("start:Q", scale=xscale), x2="end:Q")
    band_text = alt.Chart(band_df).mark_text(baseline="top", fontSize=px(PT["text"]), color=DARK_GREY).encode(
        x=alt.X("mid:Q", scale=xscale), y=alt.Y("top:Q", scale=yscale), text="t:N")
    base = alt.Chart(df)
    line = base.mark_line(color=BLUE, strokeWidth=2.6).encode(x=xs, y=ys)
    pts = base.transform_filter("datum.labelled").mark_point(
        filled=True, color=BLUE, size=60, opacity=1, stroke="white", strokeWidth=0.8).encode(x=xs, y=ys)
    txt = alt_text(base.transform_filter("datum.labelled"),
                   {"x": xs, "y": alt.Y("label_y:Q", scale=yscale), "text": "value_label:N"},
                   fontSize=px(PT["text"]), fontWeight="bold", color=TEXT)
    view_w = 500
    chart = alt.layer(rect, band_text, line, pts, *txt).properties(width=view_w, height=280)
    a = alt_save(alt_frame(spec, chart, view_w, ALT), "chart4_altair.png")

    d = write_data(df, "chart4_data.csv")
    return spec, [m, a, d], {"2011": c1["from_value"], "2019": c1["to_value"],
                             "peak": (peak, c2["to_value"]), "2023": c3["to_value"]}


CHARTS = {1: chart1, 2: chart2, 3: chart3, 4: chart4}


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--charts", type=int, nargs="+", choices=sorted(CHARTS), default=sorted(CHARTS))
    args = parser.parse_args()
    TESTS.mkdir(parents=True, exist_ok=True)
    DATA.mkdir(parents=True, exist_ok=True)
    print("Libraries: %s; %s" % (MPL, ALT))
    for number in args.charts:
        spec, files, numbers = CHARTS[number]()
        print("\nChart %d" % number)
        print("  title:    %s" % spec["title"])
        print("  subtitle: %s" % spec["subtitle"])
        for note in spec["notes"]:
            print("  note:     %s" % note)
        print("  numbers from data/analysis: %s" % numbers)
        for f in files:
            print("  -> wrote %s (%d bytes)" % (f.relative_to(ROOT), f.stat().st_size))


if __name__ == "__main__":
    main()
