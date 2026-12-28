"""Exercise 11: colour-blind check of the four final charts.

1. Simulates each chart in report/figures/final for deuteranopia, protanopia and
   tritanopia (colorspacious, Machado et al. 2009 model, severity 100) and saves the
   images in exercises/11-accessibility/.
2. Lists the colours each chart is drawn with (imported from src/charts.py; for chart 4,
   made in Datawrapper, read from the image by src/contrast.py), with their CIELCh hue, to check that no red and green are used together.
3. For each pair of colours that tells two groups apart, computes the colour
   difference (CAM02-UCS delta E) in normal vision and in each simulation, and checks
   in the chart data that the same groups are also told apart without colour.

Writes exercises/11-accessibility/colourblind_pairs.csv.

Usage:
    python src/colourblind.py
"""

import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
from colorspacious import cspace_convert, deltaE
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
FINAL = ROOT / "report" / "figures" / "final"
DATA = ROOT / "report" / "figures" / "data"
OUT = ROOT / "exercises" / "11-accessibility"
CVD = {"deuteranopia": "deuteranomaly", "protanopia": "protanomaly", "tritanopia": "tritanomaly"}

_spec = importlib.util.spec_from_file_location("contrast", ROOT / "src" / "contrast.py")
contrast = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(contrast)
C = contrast.charts
DW = contrast.datawrapper_colours()  # chart 4: {part: (foreground, background)}
BAND = DW["band label"][1]

# Colours drawn in each final chart (text, lines, marks, backgrounds)
USED = {
    1: {"VERMILLION": C.VERMILLION, "BLUE": C.BLUE, "GREY": C.GREY, "TEXT": C.TEXT, "DARK_GREY": C.DARK_GREY},
    2: {"BLUE": C.BLUE, "ORANGE": C.ORANGE, "TRIANGLE_EDGE": C.TRIANGLE_EDGE, "TEXT": C.TEXT,
        "DARK_GREY": C.DARK_GREY},
    3: {"BLUE": C.BLUE, "TEXT": C.TEXT, "DARK_GREY": C.DARK_GREY},
    4: {"line": DW["line"][0], "band": BAND, "title": DW["title"][0], "values and labels": DW["values"][0],
        "years": DW["x axis numbers"][0], "note": DW["note"][0], "source line": DW["source line"][0],
        "y axis numbers": DW["y axis numbers"][0], "gridlines": DW["gridline"][0]},
}
# Colour pairs that tell two groups apart: (chart, what, colour 1, colour 2)
GROUP_PAIRS = [
    (1, "highest country (RO) vs other bars", C.VERMILLION, C.GREY),
    (1, "lowest country (LU) vs other bars", C.BLUE, C.GREY),
    (1, "highest (RO) vs lowest (LU)", C.VERMILLION, C.BLUE),
    (2, "AT and CY (flagged) vs other countries", C.ORANGE, C.BLUE),
    (4, "COVID-19 years (band) vs other years", BAND, DW["subtitle"][1]),
]


def hex_to_rgb1(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def simulate(rgb1, kind):
    space = {"name": "sRGB1+CVD", "cvd_type": CVD[kind], "severity": 100}
    return np.clip(cspace_convert(rgb1, space, "sRGB1"), 0, 1)


def hue_class(hex_colour):
    L, Ch, h = cspace_convert(hex_to_rgb1(hex_colour), "sRGB1", "CIELCh")
    if Ch < 10:
        name = "neutral (grey)"
    elif h < 60 or h >= 330:
        name = "red / red-orange"
    elif h < 100:
        name = "orange / yellow"
    elif h < 180:
        name = "green"
    else:
        name = "blue / purple"
    return round(float(L), 1), round(float(Ch), 1), round(float(h), 1), name


def simulate_images():
    written = []
    for n in range(1, 5):
        img = Image.open(FINAL / ("chart%d.png" % n)).convert("RGBA")
        white = Image.new("RGBA", img.size, "white")
        rgb1 = np.asarray(Image.alpha_composite(white, img).convert("RGB"), dtype=float) / 255
        for kind in CVD:
            out = (simulate(rgb1, kind) * 255).round().astype("uint8")
            path = OUT / ("chart%d_%s.png" % (n, kind))
            Image.fromarray(out).save(path)
            written.append(path)
    return written


def second_cues():
    """Data checks that every colour group is also marked without colour."""
    res = []
    d1 = pd.read_csv(DATA / "chart1_data.csv")
    gap = pd.read_csv(ROOT / "data" / "analysis" / "q2_treatable_gap_2023.csv").set_index("measure")
    hl = sorted(d1.loc[d1["highlight"] != "other", "geo"])
    log = (ROOT / "logs" / "charts_output.txt").read_text()
    res.append(("Chart 1", "coloured bars = highest and lowest", hl == sorted([gap.loc["highest", "geo"],
                gap.loc["lowest", "geo"]]), "bold country code and value (code: bold if highlight != other); "
                "the note names %s" % " and ".join(hl)))
    res.append(("Chart 1", "note names both highlighted countries",
                all("(%s, " % g in log for g in hl), "note line in logs/charts_output.txt"))
    d2 = pd.read_csv(DATA / "chart2_data.csv")
    tri = d2["shape"] == "triangle"
    res.append(("Chart 2", "orange = triangle = flagged AT and CY",
                bool((tri == d2["excluded_without_at_cy"]).all()) and sorted(d2.loc[tri, "geo"]) == ["AT", "CY"],
                "shape (triangle vs circle) and the note 'Triangles: AT and CY'"))
    d3 = pd.read_csv(DATA / "chart3_data.csv")
    res.append(("Chart 3", "one colour for all points", d3["shape"].nunique() == 1,
                "colour carries no information; RO is marked by a bold label"))
    d4 = pd.read_csv(DATA / "chart4_data.csv")
    years = d4.loc[d4["covid_band"], "year"]
    res.append(("Chart 4", "grey band = COVID-19 years %d-%d" % (years.min(), years.max()),
                (years.min(), years.max()) == C.COVID and "Grey band: %d\u2013%d" % C.COVID in log,
                "text 'COVID-19 years' on the band and the note 'Grey band: %d-%d'" % C.COVID))
    return res


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    pd.set_option("display.width", 250, "display.max_colwidth", 100)

    print("Colours used in each final chart (CIELCh: lightness, chroma, hue in degrees)")
    rows = [(n, name, hx) + hue_class(hx) for n, cols in USED.items() for name, hx in cols.items()]
    hues = pd.DataFrame(rows, columns=["chart", "name", "hex", "L", "C", "h", "hue class"])
    print(hues.to_string(index=False))
    for n, part in hues.groupby("chart"):
        classes = set(part["hue class"])
        print("  chart %d: green used: %s; red and green together: %s"
              % (n, "green" in classes, "green" in classes and "red / red-orange" in classes))

    print("\nColour difference (CAM02-UCS delta E) of the pairs that tell groups apart")
    out = []
    for n, what, c1, c2 in GROUP_PAIRS:
        a, b = hex_to_rgb1(c1), hex_to_rgb1(c2)
        row = {"chart": n, "pair": what, "colour 1": c1, "colour 2": c2,
               "normal vision": round(float(deltaE(a, b, input_space="sRGB1")), 1)}
        for kind in CVD:
            row[kind] = round(float(deltaE(simulate(a, kind), simulate(b, kind), input_space="sRGB1")), 1)
        out.append(row)
    pairs = pd.DataFrame(out)
    print(pairs.to_string(index=False))
    pairs.to_csv(OUT / "colourblind_pairs.csv", index=False)

    print("\nIs colour ever the only cue? (checked in report/figures/data and the run log)")
    for chart, what, ok, cue in second_cues():
        print("  %s: %s: %s; second cue: %s" % (chart, what, "yes" if ok else "NO", cue))

    print("\nSimulated images:")
    for path in simulate_images():
        print("  -> wrote %s" % path.relative_to(ROOT))
    print("  -> wrote %s" % (OUT / "colourblind_pairs.csv").relative_to(ROOT))


if __name__ == "__main__":
    main()
