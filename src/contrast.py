"""Exercise 11: WCAG contrast ratios of the colour pairs in the four final charts.

The colours are imported from src/charts.py, so this check always uses the colours
the charts are drawn with. Chart 4 is made in Datawrapper, so its colours are read from the
pixels of the exported image (datawrapper_colours). Each pair is a text colour on its background, or a
graphical part (bar, line, point, band, axis) next to the colour it touches.

WCAG 2.x formula: contrast = (L1 + 0.05) / (L2 + 0.05), L1 the lighter relative
luminance. Thresholds: 4.5:1 for normal text; 3:1 for large text (at least 18 pt,
or 14 pt bold) and for graphical parts needed to understand the chart (WCAG 1.4.11).
All text is held to 4.5:1: it is 10-13 pt in charts 1-3, and smaller than 18 pt in chart 4.

Writes exercises/11-accessibility/contrast_pairs.csv.

Usage:
    python src/contrast.py
"""

import importlib.util
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "exercises" / "11-accessibility"

_spec = importlib.util.spec_from_file_location("charts", ROOT / "src" / "charts.py")
charts = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(charts)

WHITE = "#FFFFFF"
MPL_AXIS = matplotlib.colors.to_hex(matplotlib.rcParams["axes.edgecolor"]).upper()  # spines
ALT_AXIS = "#888888"  # Vega default axis line and tick colour, measured in the Altair PNGs
# A pair below the threshold that is neither fixed nor kept with a reason
OPEN = "open: a darker colour in Datawrapper, or a reason to keep it (TO DECIDE BY STUDENT)"
THRESHOLD = {"text": 4.5, "large text": 3.0, "graphic": 3.0}


# Chart 4 (Datawrapper): where to read each colour in the exported image, as (left, top, right,
# bottom) in pixels. The boxes fit this image size only; after an export of another size they
# have to be set again.
DW_IMAGE = charts.FINAL_FROM[4]
DW_SIZE = (1640, 972)
DW_BOXES = {
    "title": (15, 20, 1600, 120), "subtitle": (15, 140, 960, 175),
    "y axis numbers": (15, 195, 64, 820), "x axis numbers": (60, 820, 1630, 850),
    "values": (1060, 640, 1125, 668), "value in band": (1305, 490, 1370, 518),
    "band label": (1250, 295, 1450, 325), "note": (15, 885, 1600, 918),
    "source line": (15, 925, 1300, 955), "line": (100, 345, 1050, 625),
    "line in band": (1225, 520, 1460, 620), "gridline": (200, 200, 1200, 215),
}
MIN_PIXELS = 20  # a colour counts only with at least this many pixels (not a single stray one)


def datawrapper_colours(path=DW_IMAGE):
    """{box name: (foreground, background)} read from the pixels of the Datawrapper image.

    Background: the most common colour in the box. Foreground: the darkest colour in the box
    with at least MIN_PIXELS pixels, which is the full colour of the text or line; the lighter
    colours between the two are the smoothed edges.
    """
    image = Image.open(path).convert("RGB")
    if image.size != DW_SIZE:
        raise ValueError("%s is %s px, DW_BOXES are set for %s" % (path, image.size, DW_SIZE))
    found = {}
    for name, box in DW_BOXES.items():
        colours, counts = np.unique(np.asarray(image.crop(box)).reshape(-1, 3), axis=0, return_counts=True)
        hexes = ["#%02X%02X%02X" % tuple(int(v) for v in c) for c in colours]
        background = hexes[int(counts.argmax())]
        found[name] = (min((h for h, n in zip(hexes, counts) if n >= MIN_PIXELS), key=luminance), background)
    return found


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
         "kept: the value is written above every bar, in dark text"),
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
    dw = datawrapper_colours()
    add("Chart 4", "Datawrapper", [
        ("Title (bold)", "text", *dw["title"]),
        ("Subtitle", "text", *dw["subtitle"]),
        ("Y axis numbers", "text", *dw["y axis numbers"], OPEN),
        ("X axis numbers (years)", "text", *dw["x axis numbers"]),
        ("Values 103.4, 89.2, 86.8", "text", *dw["values"]),
        ("Value 93.3 inside the grey band", "text", *dw["value in band"]),
        ("Label 'COVID-19 years' on the band", "text", *dw["band label"]),
        ("Note under the chart (italic)", "text", *dw["note"]),
        ("Author, source and tool line", "text", *dw["source line"], OPEN),
        ("EU-27 line on white", "graphic", *dw["line"]),
        ("EU-27 line inside the COVID-19 band", "graphic", *dw["line in band"]),
        ("COVID-19 band against white", "graphic", dw["band label"][1], dw["subtitle"][1],
         "kept: the band is named by the text 'COVID-19 years' on it and by the note (2020-2022)"),
        ("Horizontal gridlines on white", "graphic", *dw["gridline"],
         "kept: guide lines only; the four values named in the text are written next to the line"),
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
          % (len(df), (df["result"] == "pass").sum(), len(fails), (~fails["if failed"].str.startswith("kept")).sum()))

    # What a darker grey would cost, for the fails that are kept
    dw = datawrapper_colours()
    g3 = lightest_grey_for(3.0)
    print("\nAlternative checked: the lightest grey with 3:1 on white is %s (%.2f:1)." % (g3, contrast(g3, WHITE)))
    print("  as bar colour:  RO bar %.2f:1, LU bar %.2f:1 against it (now %.2f and %.2f against %s)"
          % (contrast(charts.VERMILLION, g3), contrast(charts.BLUE, g3),
             contrast(charts.VERMILLION, charts.GREY), contrast(charts.BLUE, charts.GREY), charts.GREY))
    print("  as band colour: EU line %.2f:1, 'COVID-19 years' text %.2f:1, value text %.2f:1 on it"
          " (now %.2f, %.2f and %.2f on %s)"
          % (contrast(dw["line in band"][0], g3), contrast(dw["band label"][0], g3),
             contrast(dw["value in band"][0], g3), contrast(*dw["line in band"]),
             contrast(*dw["band label"]), contrast(*dw["value in band"]), dw["band label"][1]))
    print("Alternative checked: the lightest grey with 4.5:1 on white, for the text of chart 4: %s (%.2f:1)."
          % (lightest_grey_for(4.5), contrast(lightest_grey_for(4.5), WHITE)))
    print("Alternative checked: vermillion %s instead of orange for the triangles: %.2f:1 on white, "
          "%.2f:1 against the blue circles (orange: %.2f and %.2f)"
          % (charts.VERMILLION, contrast(charts.VERMILLION, WHITE), contrast(charts.VERMILLION, charts.BLUE),
             contrast(charts.ORANGE, WHITE), contrast(charts.ORANGE, charts.BLUE)))
    print("\n-> wrote %s" % (OUT / "contrast_pairs.csv").relative_to(ROOT))


if __name__ == "__main__":
    main()
