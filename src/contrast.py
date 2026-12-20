"""Exercise 11: WCAG contrast ratios of the colour pairs in the four final charts.

The colours are imported from src/charts.py, so this check always uses the colours
the charts are drawn with. Each pair is a text colour on its background, or a
graphical part (bar, line, point, band, axis) next to the colour it touches.

WCAG 2.x formula: contrast = (L1 + 0.05) / (L2 + 0.05), L1 the lighter relative
luminance. Thresholds: 4.5:1 for normal text; 3:1 for large text (at least 18 pt,
or 14 pt bold) and for graphical parts needed to understand the chart (WCAG 1.4.11).
All text in the charts is 10-13 pt, so all text is normal text here.

Writes exercises/11-accessibility/contrast_pairs.csv.

Usage:
    python src/contrast.py
"""

import importlib.util
from pathlib import Path

import matplotlib
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "exercises" / "11-accessibility"

_spec = importlib.util.spec_from_file_location("charts", ROOT / "src" / "charts.py")
charts = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(charts)

WHITE = "#FFFFFF"
MPL_AXIS = matplotlib.colors.to_hex(matplotlib.rcParams["axes.edgecolor"]).upper()  # spines
ALT_AXIS = "#888888"  # Vega default axis line and tick colour, measured in the Altair PNGs
THRESHOLD = {"text": 4.5, "large text": 3.0, "graphic": 3.0}


def luminance(hex_colour):
    """Relative luminance of an sRGB colour (WCAG 2.x)."""
    h = hex_colour.lstrip("#")
    channels = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    r, g, b = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(c1, c2):
    """WCAG contrast ratio of two colours, from 1 (same) to 21 (black on white)."""
    l1, l2 = sorted([luminance(c1), luminance(c2)], reverse=True)
    return (l1 + 0.05) / (l2 + 0.05)


def pairs():
    """(chart, library, element, kind, foreground, background, note if a fail is kept)."""
    C = charts  # noqa: N806
    text = [
        ("Title (13 pt bold)", "text", C.TEXT, WHITE),
        ("Subtitle (11 pt)", "text", C.DARK_GREY, WHITE),
        ("Notes and source line (10 pt)", "text", C.DARK_GREY, WHITE),
    ]
    rows = []

    def add(chart, library, items):
        rows.extend((chart, library) + tuple(i) + (("",) if len(i) == 4 else ()) for i in items)

    add("Chart 1", "matplotlib", text + [
        ("Country codes and axis numbers (10 pt)", "text", C.TEXT, WHITE),
        ("Value on each bar, on its white box (10 pt)", "text", C.TEXT, WHITE),
        ("Label 'EU-27: 86.8' (10 pt bold)", "text", C.TEXT, WHITE),
        ("Highlighted bar RO (highest)", "graphic", C.VERMILLION, WHITE),
        ("Highlighted bar LU (lowest)", "graphic", C.BLUE, WHITE),
        ("Other bars", "graphic", C.GREY, WHITE,
         "kept: the value is written next to every bar, in dark text"),
        ("RO bar against the next grey bar (LV)", "graphic", C.VERMILLION, C.GREY,
         "kept: RO is also bold and named in the note; bars are separated by white gaps"),
        ("LU bar against the next grey bar (SE)", "graphic", C.BLUE, C.GREY,
         "kept: LU is also bold and named in the note; bars are separated by white gaps"),
        ("EU-27 dashed line on white", "graphic", C.TEXT, WHITE),
        ("EU-27 dashed line over grey bars", "graphic", C.TEXT, C.GREY),
        ("EU-27 dashed line over the RO bar", "graphic", C.TEXT, C.VERMILLION),
        ("Axis line and ticks", "graphic", MPL_AXIS, WHITE),
    ])
    scatter = [
        ("Country codes (10 pt)", "text", C.TEXT, WHITE),
        ("Axis numbers and titles (10 pt)", "text", C.TEXT, WHITE),
        ("Points (circles)", "graphic", C.BLUE, WHITE),
        ("Leader lines", "graphic", C.DARK_GREY, WHITE),
        ("Axis lines and ticks", "graphic", ALT_AXIS, WHITE),
    ]
    triangles = [
        ("Triangles AT and CY (fill)", "graphic", C.ORANGE, WHITE),
        ("Triangle next to a circle", "graphic", C.ORANGE, C.BLUE,
         "kept: the shape (triangle or circle) and the note tell them apart"),
    ]
    if hasattr(C, "TRIANGLE_EDGE"):  # added after the first check (see the report)
        triangles[0] = triangles[0] + ("kept: the triangle has a dark outline (next row)",)
        triangles += [("Triangle outline on white", "graphic", C.TRIANGLE_EDGE, WHITE),
                      ("Triangle outline against its fill", "graphic", C.TRIANGLE_EDGE, C.ORANGE)]
    add("Chart 2", "Altair", text + scatter + triangles)
    add("Chart 3", "Altair", text + scatter)
    add("Chart 4", "matplotlib", text + [
        ("Axis numbers and title (10 pt)", "text", C.TEXT, WHITE),
        ("Values 103.4, 89.2, 86.8 (10 pt bold, white outline)", "text", C.TEXT, WHITE),
        ("Value 93.3 (2021) inside the grey band (10 pt bold)", "text", C.TEXT, C.BAND_GREY),
        ("Label 'COVID-19 years' on the band (10 pt)", "text", C.DARK_GREY, C.BAND_GREY),
        ("EU-27 line and points on white", "graphic", C.BLUE, WHITE),
        ("EU-27 line inside the COVID-19 band", "graphic", C.BLUE, C.BAND_GREY),
        ("COVID-19 band against white", "graphic", C.BAND_GREY, WHITE,
         "kept: the band is named by the text 'COVID-19 years' on it and by the note (2020-2022)"),
        ("Axis line and ticks", "graphic", MPL_AXIS, WHITE),
    ])
    return rows


def lightest_grey_for(ratio, against=WHITE):
    """The lightest grey (#XXXXXX) that still reaches `ratio` against `against`."""
    for v in range(255, -1, -1):
        g = "#%02X%02X%02X" % (v, v, v)
        if contrast(g, against) >= ratio:
            return g
    return "#000000"


def main():
    rows = []
    for chart, lib, element, kind, fg, bg, note in pairs():
        ratio = contrast(fg, bg)
        need = THRESHOLD[kind]
        rows.append({"chart": chart, "library": lib, "element": element, "kind": kind,
                     "foreground": fg.upper(), "background": bg.upper(), "ratio": round(ratio, 2),
                     "threshold": need, "result": "pass" if ratio >= need else "FAIL",
                     "if failed": note})
    df = pd.DataFrame(rows)
    OUT.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUT / "contrast_pairs.csv", index=False)
    pd.set_option("display.width", 250, "display.max_colwidth", 90)
    for chart, part in df.groupby("chart"):
        print("\n%s (%s)" % (chart, part["library"].iloc[0]))
        print(part.drop(columns=["chart", "library"]).to_string(index=False))
    fails = df[df["result"] == "FAIL"]
    print("\nPairs: %d; pass: %d; FAIL: %d; FAIL without a reason to keep it: %d"
          % (len(df), (df["result"] == "pass").sum(), len(fails), (fails["if failed"] == "").sum()))

    # What a darker grey would cost, for the fails that are kept
    g3 = lightest_grey_for(3.0)
    print("\nAlternative checked: the lightest grey with 3:1 on white is %s (%.2f:1)." % (g3, contrast(g3, WHITE)))
    print("  as bar colour:  RO bar %.2f:1, LU bar %.2f:1 against it (now %.2f and %.2f against %s)"
          % (contrast(charts.VERMILLION, g3), contrast(charts.BLUE, g3),
             contrast(charts.VERMILLION, charts.GREY), contrast(charts.BLUE, charts.GREY), charts.GREY))
    print("  as band colour: EU line %.2f:1, 'COVID-19 years' text %.2f:1, value text %.2f:1 on it"
          " (now %.2f, %.2f and %.2f on %s)"
          % (contrast(charts.BLUE, g3), contrast(charts.DARK_GREY, g3), contrast(charts.TEXT, g3),
             contrast(charts.BLUE, charts.BAND_GREY), contrast(charts.DARK_GREY, charts.BAND_GREY),
             contrast(charts.TEXT, charts.BAND_GREY), charts.BAND_GREY))
    print("Alternative checked: vermillion %s instead of orange for the triangles: %.2f:1 on white, "
          "%.2f:1 against the blue circles (orange: %.2f and %.2f)"
          % (charts.VERMILLION, contrast(charts.VERMILLION, WHITE), contrast(charts.VERMILLION, charts.BLUE),
             contrast(charts.ORANGE, WHITE), contrast(charts.ORANGE, charts.BLUE)))
    print("\n-> wrote %s" % (OUT / "contrast_pairs.csv").relative_to(ROOT))


if __name__ == "__main__":
    main()
