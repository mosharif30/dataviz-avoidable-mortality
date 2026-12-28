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
THRESHOLD = {"text": 4.5, "large text": 3.0, "graphic": 3.0}


# Chart 4 (Datawrapper): the parts are found in the exported image itself, at any size.
DW_IMAGE = charts.FINAL_FROM[4]
SLIDE_ROOM = (8.3, 4.83)  # inches for the image on the chart 4 slide (src/build_report.py)
ROBOTO_CAP = 0.711  # height of a Roboto capital or digit, as a share of the font size


def _hex(rgb):
    return "#%02X%02X%02X" % tuple(int(v) for v in rgb)


def _runs(flags, join=1):
    """[(start, end)] of the True runs in a 1-D array; gaps shorter than `join` are closed."""
    idx = np.flatnonzero(flags)
    if not len(idx):
        return []
    return [(int(g[0]), int(g[-1]) + 1) for g in np.split(idx, np.flatnonzero(np.diff(idx) > join) + 1)]


def _colours(pixels):
    """[(hex colour, count)] of an array of pixels, the most common first."""
    values, counts = np.unique(pixels.reshape(-1, 3), axis=0, return_counts=True)
    return [(_hex(values[k]), int(counts[k])) for k in np.argsort(-counts)]


def datawrapper_layout(path=DW_IMAGE):
    """Find the parts of the Datawrapper image. Returns (pixels, boxes, geometry).

    The line is the only strong colour, the band the largest light area after the background,
    the gridlines the rows with one colour across the plot. Texts are the groups of rows above
    and below the plot, and the dark pixels inside it. boxes: {part: (left, top, right, bottom)}.
    """
    a = np.asarray(Image.open(path).convert("RGB")).astype(int)
    height, width = a.shape[:2]
    common = _colours(a)
    background, band = common[0][0], common[1][0]
    rgb = lambda h: np.array([int(h[k:k + 2], 16) for k in (1, 3, 5)])  # noqa: E731
    ink = (a != rgb(background)).any(axis=2)
    is_band = (a == rgb(band)).all(axis=2)
    band_cols = _runs(is_band.sum(axis=0) > 0.3 * height)
    band_rows = _runs(is_band.sum(axis=1) > 0, join=4)
    assert len(band_cols) >= 1, "no band found"
    bx0, bx1 = band_cols[0][0], band_cols[-1][1]
    band_rows = max(band_rows, key=lambda r: r[1] - r[0])
    line = (a.max(axis=2) - a.min(axis=2)) > 60
    lx, ly = np.flatnonzero(line.any(axis=0)), np.flatnonzero(line.any(axis=1))

    # gridlines: one colour in more than half of the row
    grid_colour, grid_rows = None, np.zeros(height, dtype=bool)
    for y in range(band_rows[0] - 4, band_rows[1] + 5):
        row = [c for c in _colours(a[y]) if c[0] not in (background, band)]
        if row and row[0][1] > 0.5 * width:
            grid_colour, grid_rows[y] = row[0][0], True
    grid = _runs(grid_rows)
    top, bottom = grid[0][0], grid[-1][1]
    on_grid = np.flatnonzero((a[grid[-1][0]] == rgb(grid_colour)).all(axis=1))
    gx0, gx1 = int(on_grid[0]), int(on_grid[-1]) + 1

    # text above and below the plot, line by line
    above = _runs(ink[:top - 12].any(axis=1))
    below = _runs(ink[bottom + 3:].any(axis=1))
    below = [(y0 + bottom + 3, y1 + bottom + 3) for y0, y1 in below]
    below = [r for r in below if r[1] - r[0] > 5]
    # the note and the source line can each take several lines; their text colours differ
    row_colour = [_colours(a[y0:y1])[1][0] for y0, y1 in below]
    first_source = next(k for k in range(1, len(below)) if row_colour[k] == row_colour[-1])
    assert first_source > 1, "note and source line have the same colour"
    boxes = {"title": (0, above[0][0], width, above[-2][1]), "subtitle": (0, above[-1][0], width, above[-1][1]),
             "x axis numbers": (0, below[0][0], width, below[0][1]),
             "note": (0, below[1][0], width, below[first_source - 1][1]),
             "source line": (0, below[first_source][0], width, below[-1][1])}
    # the lowest y axis number reaches below the last gridline: keep it out of the row of years
    label_h = below[0][1] - below[0][0]
    boxes["y axis numbers"] = (0, top - label_h // 2, gx0 - 8, bottom + label_h // 2 - 1)

    # dark text inside the plot
    dark = (a.max(axis=2) < 0x70) & ~line
    dark[:, :gx0 - 8] = False
    dark[:top] = dark[bottom:] = False
    inside = _runs(dark[:, bx0:bx1].any(axis=1), join=8)
    assert len(inside) == 2, "expected the band label and one value in the band"
    boxes["band label"] = (bx0, inside[0][0], bx1, inside[0][1])
    boxes["value in band"] = (bx0, inside[1][0], bx1, inside[1][1])
    outside = dark.copy()
    outside[:, bx0 - 12:bx1 + 12] = False
    vx = _runs(outside.any(axis=0), join=20)
    assert len(vx) == 3, "expected three values outside the band"
    vy = np.flatnonzero(outside[:, vx[1][0]:vx[1][1]].any(axis=1))
    boxes["values"] = (vx[1][0], int(vy[0]), vx[1][1], int(vy[-1]) + 1)

    boxes["line"] = (int(lx[0]), int(ly[0]), bx0, int(ly[-1]) + 1)
    in_band = np.flatnonzero(line[:, bx0:bx1].any(axis=1))
    boxes["line in band"] = (bx0, int(in_band[0]), bx1, int(in_band[-1]) + 1)
    boxes["gridline"] = (gx0, top - 6, bx0, top + 6)
    geometry = {"size": (width, height), "gridlines": [(y0 + y1) / 2 for y0, y1 in grid], "band x": (bx0, bx1),
                "line x": (int(lx[0]), int(lx[-1]) + 1), "line": line, "grid colour": grid_colour}
    return a, boxes, geometry


def datawrapper_colours(path=DW_IMAGE):
    """{part: (foreground, background)} read from the pixels of the Datawrapper image.

    Background: the most common colour in the box of the part. Foreground: the next most common
    one, which is the full colour of the text or line (the smoothed edges have many different
    colours); the gridlines that cross a box do not count.
    """
    a, boxes, geometry = datawrapper_layout(path)
    found = {}
    for name, (x0, y0, x1, y1) in boxes.items():
        colours = [c for c, _ in _colours(a[y0:y1, x0:x1]) if name == "gridline" or c != geometry["grid colour"]]
        found[name] = (colours[1], colours[0])
    return found


def datawrapper_text_sizes(path=DW_IMAGE):
    """{part: font size in image pixels}, from the height of the first letter or digit (Roboto)."""
    a, boxes, _ = datawrapper_layout(path)
    colours, sizes = datawrapper_colours(path), {}
    for name in ("title", "subtitle", "y axis numbers", "x axis numbers", "values", "value in band",
                 "band label", "note", "source line"):
        x0, y0, x1, y1 = boxes[name]
        fg, bg = (int(c[1:3], 16) for c in colours[name])
        ink = a[y0:y1, x0:x1, 0] < (fg + bg) / 2
        rows = _runs(ink.any(axis=1), join=3)[0]
        first = _runs(ink[rows[0]:rows[1]].any(axis=0))[0]
        ys = np.flatnonzero(ink[rows[0]:rows[1], first[0]:first[1]].any(axis=1))
        sizes[name] = (int(ys[-1]) - int(ys[0]) + 1) / ROBOTO_CAP
    return sizes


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
        ("Y axis numbers", "text", *dw["y axis numbers"]),
        ("X axis numbers (years)", "text", *dw["x axis numbers"]),
        ("Values 103.4, 89.2, 86.8", "text", *dw["values"]),
        ("Value 93.3 inside the grey band", "text", *dw["value in band"]),
        ("Label 'COVID-19 years' on the band", "text", *dw["band label"]),
        ("Note under the chart (italic)", "text", *dw["note"]),
        ("Author, source and tool line", "text", *dw["source line"]),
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
    width, height = datawrapper_layout()[2]["size"]
    scale = min(SLIDE_ROOM[0] / width, SLIDE_ROOM[1] / height)
    print("\nChart 4 on its slide: image %d x %d px, drawn %.2f x %.2f in (%.1f%% of the slide width)"
          % (width, height, width * scale, height * scale, 100 * width * scale / 13.333))
    for name, px in datawrapper_text_sizes().items():
        print("  %-16s %4.1f px = %4.1f pt" % (name, px, px * scale * 72))
    print("\n-> wrote %s" % (OUT / "contrast_pairs.csv").relative_to(ROOT))


if __name__ == "__main__":
    main()
