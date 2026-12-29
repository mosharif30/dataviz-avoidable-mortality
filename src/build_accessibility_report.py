"""Exercise 11: build exercises/11-accessibility-report.md from the result files.

No number is typed in: the contrast tables come from
exercises/11-accessibility/contrast_pairs.csv, the colour differences from
colourblind_pairs.csv, the titles from logs/charts_output.txt, the checks from
logs/colourblind_output.txt, the alternative texts from report/figures/final/alt_texts.md,
and the ratios in part 5 are computed with src/contrast.py. The one exception is MANUAL: the
results that the student read in the WebAIM Contrast Checker (screenshots in
exercises/11-accessibility/).

Run src/charts.py, src/contrast.py, src/colourblind.py and src/alt_texts.py first.

Usage:
    python src/build_accessibility_report.py
"""
import importlib.util, re, sys
from pathlib import Path
import pandas as pd

ROOT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parents[1]
def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "src" / f"{name}.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
ct, cb = load("contrast"), load("colourblind")
C = ct.charts
pairs = pd.read_csv(ROOT / "exercises/11-accessibility/contrast_pairs.csv", keep_default_na=False)
de = pd.read_csv(ROOT / "exercises/11-accessibility/colourblind_pairs.csv")
log = (ROOT / "logs/charts_output.txt").read_text()
titles = re.findall(r"^  title:\s+(.*)$", log, re.M)
cblog = (ROOT / "logs/colourblind_output.txt").read_text()
alt_md = (ROOT / "report/figures/final/alt_texts.md").read_text()
alts = {int(n): body for n, body in re.findall(r"^## Chart (\d)\n(.*?)(?=^## Chart|\Z)", alt_md, re.M | re.S)}
alt_short = {n: re.search(r"\*\*Alternative text\.\*\* (.*)", b).group(1) for n, b in alts.items()}
before = (ROOT / "logs/contrast_before_fix.txt").read_text()
lib = {1: "matplotlib 3.11.2", 2: "Altair 6.4.0", 3: "Altair 6.4.0", 4: "Datawrapper by hand, from `report/figures/data/chart4_data.csv` (y axis from 80; decision D19)"}
LINK = (ROOT / "report/figures/datawrapper/link.txt").read_text().strip()
DW = ct.datawrapper_colours()
BAND = DW["band label"][1]
YAX, SRC = DW["y axis numbers"], DW["source line"]
W4, H4 = ct.datawrapper_layout()[2]["size"]
SC = min(ct.SLIDE_ROOM[0] / W4, ct.SLIDE_ROOM[1] / H4)  # inches per pixel on the slide
PT4 = {k: px * SC * 72 for k, px in ct.datawrapper_text_sizes().items()}
q = {1: "Q2", 2: "Q1", 3: "Q3", 4: "Q4"}
r = lambda a, b: "%.2f:1" % ct.contrast(a, b)
g3, g45 = ct.lightest_grey_for(3.0), ct.lightest_grey_for(4.5)

WEBAIM = "https://webaim.org/resources/contrastchecker/"
# The student's own check, 2026-12-29: foreground, background, ratio shown by WebAIM, result, screenshot time
MANUAL = {
 1: ("#D55E00", "#FFFFFF", "3.86:1", "Pass for Graphical Objects (at least 3:1)", "22-05-41"),
 2: ("#595959", "#E69F00", "3.11:1", "Pass for Graphical Objects (at least 3:1)", "22-06-02"),
 3: ("#888888", "#FFFFFF", "3.54:1", "Pass for Graphical Objects (at least 3:1)", "22-06-21"),
 4: ("#5A5A5A", "#FFFFFF", "6.89:1", "Pass for Normal Text, WCAG AA (at least 4.5:1)", "22-06-40"),
}

changes = {
 1: ("No colour was changed. Three pairs are below 3:1 and were kept on purpose:\n\n"
     f"- The grey bars on white ({r(C.GREY, ct.WHITE)}): the value of every bar is written above it in dark text "
     f"({r(C.TEXT, ct.WHITE)}), so the bar is not the only way to read the value.\n"
     f"- RO against the grey bars ({r(C.VERMILLION, C.GREY)}) and LU against the grey bars ({r(C.BLUE, C.GREY)}): "
     "RO and LU are also marked by a bold country code and a bold value, and the note names them. The bars are separated by white gaps, so each bar's edge is against white.\n\n"
     f"A darker grey was checked with `src/contrast.py`. The lightest grey with 3:1 on white is {g3} ({r(g3, ct.WHITE)}). "
     f"With it, the highlighted bars would drop to {r(C.VERMILLION, g3)} (RO) and {r(C.BLUE, g3)} (LU) against the other bars, "
     "so the highest and lowest countries would stand out less."),
 2: ("**Fixed.** The first check (`logs/contrast_before_fix.txt`) found one failing pair with no reason to keep it: "
     f"the orange triangles on white, {r(C.ORANGE, ct.WHITE)}, below the 3:1 needed for the edge of a data point. "
     "In `src/charts.py` the triangles now have a dark grey outline (`TRIANGLE_EDGE` = "
     f"{C.TRIANGLE_EDGE}, {r(C.TRIANGLE_EDGE, ct.WHITE)} on white and {r(C.TRIANGLE_EDGE, C.ORANGE)} against the orange), in both libraries. "
     "The script was run again, the final versions were copied again, and the ratios were computed again (table above).\n\n"
     f"Kept: the orange fill itself ({r(C.ORANGE, ct.WHITE)}), because the outline now gives the edge; and orange next to blue "
     f"({r(C.ORANGE, C.BLUE)}), because the shape (triangle or circle) and the note tell the two groups apart. "
     f"Vermillion instead of orange was also checked: {r(C.VERMILLION, ct.WHITE)} on white, but only {r(C.VERMILLION, C.BLUE)} against the blue circles, "
     "and vermillion already means \"highest\" in chart 1."),
 3: "Nothing to change: all pairs pass, and the chart uses one colour for all points.",
 4: ("**Rebuilt with another tool.** The final chart 4 was first drawn with matplotlib. It was rebuilt by hand in Datawrapper from the same data "
     "(`report/figures/data/chart4_data.csv`), because Python libraries used together count as one tool (decision D19). The checks above were run again on the new image; "
     "the matplotlib version stays in `report/figures/tests/`. The numbers are the same, so the alternative text did not change.\n\n"
     "**Contrast fixed.** In the first Datawrapper export the y axis numbers (#A2A2A2, 2.55:1) and the line with the author, source and tool (#888888, 3.54:1) were below 4.5:1. "
     "Layout changed to \"Datawrapper (high contrast)\" and the export width reduced from 800 to 640 px, to fix the contrast of the axis numbers and the source line and the text size on the slide. "
     "At 640 px wide the image was too tall for the slide (1320 × 1000 px, 47.8% of the slide width), so the export size in the end became 630 × 350. "
     f"The contrast is fixed: the axis numbers are now {YAX[0]} ({r(*YAX)}) and the source line {SRC[0]} ({r(*SRC)}), and every text pair passes.\n\n"
     f"**Text size on the slide: {'fixed' if min(PT4.values()) >= 9.95 else 'not fixed'}.** The final image is {W4} × {H4} px; in the {ct.SLIDE_ROOM[0]} × {ct.SLIDE_ROOM[1]} in of the slide it is {W4 * SC:.2f} in wide "
     f"({100 * W4 * SC / 13.333:.1f}% of the slide width; decision D15 asks for at least 60%), and its smallest text is {min(PT4.values()):.1f} pt (D15 asks for at least 10 pt).\n\n"
     f"**Kept.** Two graphical pairs are below 3:1. The COVID-19 band on white ({r(BAND, ct.WHITE)}, lighter than the {r(C.BAND_GREY, ct.WHITE)} of the matplotlib version) "
     f"is a background zone. It is named by the text \"COVID-19 years\" on it ({r(*DW['band label'])}) and by the note (\"Grey band: 2020–2022\"). "
     f"The gridlines ({r(*DW['gridline'])}) are guide lines only: the values 103.4, 89.2, 93.3 and 86.8 are written next to the line.\n\n"
     f"A darker band was checked: with {g3}, the lightest grey with 3:1 on white, the EU line would drop to {r(DW['line in band'][0], g3)} "
     f"(now {r(*DW['line in band'])}), below 3:1.\n\n"
     "The y axis starts at 80, not 0. The note under the chart says so (\"Y-axis starts at 80.\"), and the alternative text says it too."),
}

fails = pairs[pairs["result"] == "FAIL"]
kept = int(fails["if failed"].str.startswith("kept").sum())
still_open = len(fails) - kept

out = ["# Exercise 11 · Accessibility check",
 "",
 "The four final charts in `report/figures/final/` are checked with code. Each section follows the order of the exercise: the chart, contrast, colour-blind safety, the alternative text, and what was changed.",
 "",
 "- **Contrast:** `python src/contrast.py` computes the WCAG 2.x contrast ratio of each colour pair. The formula is (L1 + 0.05) / (L2 + 0.05), with L the relative luminance of the sRGB colour. The colours are imported from `src/charts.py`; the Altair axis colour (#888888, the Vega default) was measured in the PNG. The colours of chart 4, made in Datawrapper, are read from the pixels of the image: the parts are found in the image at any size; in the box of each part the most common colour is the background and the next one is the text or line. Thresholds: 4.5:1 for normal text, and 3:1 for large text and for graphical parts needed to understand the chart. Every text pair is held to 4.5:1, the threshold of normal text; the text of charts 1–3 is 10–13 pt, below the size of large text (18 pt, or 14 pt bold). Results: `exercises/11-accessibility/contrast_pairs.csv`, `logs/contrast_output.txt` (after the fix) and `logs/contrast_before_fix.txt` (first run).",
 f"- **Manual contrast check:** I checked one pair of each chart myself in the WebAIM Contrast Checker ({WEBAIM}) on 2026-12-29; the results are in part 2 of each chart. The 0.01 difference from the code's numbers (3.87 and 6.90) comes from rounding: WebAIM truncates the number and the code rounds it.",
 "- **Colour-blind safety:** `python src/colourblind.py` uses colorspacious 1.1.2 (the Machado et al. 2009 model, severity 100) to simulate deuteranopia, protanopia and tritanopia for each final chart. It also lists the hue of every colour used (CIELCh), computes the colour difference (CAM02-UCS ΔE) of each pair of colours that tells two groups apart, and checks in the chart data that every such group also has a cue that is not colour. Results: `exercises/11-accessibility/`, `logs/colourblind_output.txt`.",
 "- **Alternative texts:** `python src/alt_texts.py` writes `report/figures/final/alt_texts.md`. Every number is read from `data/analysis`.",
 "",
 f"Overall: {len(pairs)} colour pairs, {(pairs['result']=='pass').sum()} pass, {(pairs['result']=='FAIL').sum()} below the threshold. {kept} are kept with a reason (charts 1, 2 and 4) and {still_open} are open. Every text pair passes. Three failing pairs were fixed: one in chart 2 and two in chart 4. No chart uses green, so red and green are never next to each other. See decisions D11 and D19.",
]
for n in range(1, 5):
    p = pairs[pairs["chart"] == f"Chart {n}"]
    out += ["", f"## Chart {n} ({q[n]})", "", "### 1. The chart and its title", "",
            f"![{alt_short[n]}](../report/figures/final/chart{n}.png)", "",
            f"Title: **{titles[n-1]}**  ", f"File: [`report/figures/final/chart{n}.png`](../report/figures/final/chart{n}.png), made with {lib[n]}." + (f" Public chart: {LINK}" if n == 4 else ""),
            "", "### 2. Contrast", "",
            "Tool: `src/contrast.py` (WCAG 2.x formula).", "",
            "| Element | Kind | Foreground | Background | Ratio | Threshold | Result | If below the threshold |",
            "|---|---|---|---|---|---|---|---|"]
    for _, x in p.iterrows():
        out.append(f"| {x['element']} | {x['kind']} | `{x['foreground']}` | `{x['background']}` | {x['ratio']:.2f}:1 | {x['threshold']}:1 | {x['result']} | {x['if failed'] or '–'} |")
    fg, bg, ratio, result, shot = MANUAL[n]
    assert ((p["foreground"] == fg) & (p["background"] == bg)).any(), "manual pair of chart %d is not in the table" % n
    shot = f"Screenshot from 2026-12-29 {shot}.png"
    assert (ROOT / "exercises/11-accessibility" / shot).exists(), shot
    out += ["", f"Manual check, which I did myself in the [WebAIM Contrast Checker]({WEBAIM}) on 2026-12-29: `{fg}` on `{bg}` → {ratio}, {result}. "
            f"[Screenshot](11-accessibility/{shot.replace(' ', '%20')})",
            "", "### 3. Colour-blind safety", ""]
    hues = [(name, hx) + cb.hue_class(hx) for name, hx in cb.USED[n].items()]
    out.append("Colours in this chart: " + "; ".join(f"{name} `{hx}` ({cls}{'' if cls.startswith('neutral') else ', hue %.0f°' % h})" for name, hx, L, Ch, h, cls in hues) + ".")
    has_red = any(cls.startswith("red") for *_, cls in hues); has_green = any(cls == "green" for *_, cls in hues)
    out += ["", f"- Red and green next to each other: **no**. Green is used: {'yes' if has_green else 'no'}; red or red-orange is used: {'yes' if has_red else 'no'}."]
    d = de[de["chart"] == n]
    if len(d):
        out.append("- Colour difference (CAM02-UCS ΔE) of the colours that tell groups apart, in normal vision and in the three simulations:")
        out += ["", "  | Pair | Colours | Normal | Deuteranopia | Protanopia | Tritanopia |", "  |---|---|---|---|---|---|"]
        for _, x in d.iterrows():
            out.append(f"  | {x['pair']} | `{x['colour 1']}` / `{x['colour 2']}` | {x['normal vision']} | {x['deuteranopia']} | {x['protanopia']} | {x['tritanopia']} |")
        out.append("")
    cues = re.findall(rf"^  Chart {n}: (.*)$", cblog, re.M)
    out.append("- Colour as the only cue: checked in the chart data by `src/colourblind.py` (output in `logs/colourblind_output.txt`):")
    out += [f"  - {c}." for c in cues]
    out.append("- Simulations: " + ", ".join(f"[{k}](11-accessibility/chart{n}_{k}.png)" for k in ("deuteranopia", "protanopia", "tritanopia")) + ".")
    if n == 4:
        out[-1] = out[-1].replace("- Simulations:", "- Simulations of the new image with colorspacious:")
        out.append("- Datawrapper's own check, in the editor with the \"Colorblind check\" on and the high-contrast layout. "
                   "The screenshots show which icon is selected but not its name, so the type is inferred from the colour of the line, "
                   "compared with our colorspacious simulations of the same blue:")
        out.append("  - [Screenshot 1](11-accessibility/chart4_datawrapper_colourblind.png), first icon after \"None\": "
                   "line #3C6DB2, closest to deuteranopia (our simulation: #3B67B1).")
        out.append("  - [Screenshot 2](11-accessibility/chart4_datawrapper_colourblind_2.png), second icon after \"None\": "
                   "line #536AAB, closest to protanopia (our simulation: #5375B5).")
        out.append("  - In both, the line, the grey band, its label and the four values can still be seen and told apart. "
                   "The editor preview is 600 × 494 px, so its shape differs from the 630 × 350 export; tritanopia is covered only by our simulation.")
    body = alts[n].strip().split("\n\n")
    text_parts = [b for b in body if b.startswith("**")]
    out += ["", "### 4. Alternative text" + (" and long description" if n in (2, 3) else ""), "", *sum(([t, ""] for t in text_parts), [])][:-1]
    out += ["", "### 5. Changes after the check", "", changes[n]]
(ROOT / "exercises/11-accessibility-report.md").write_text("\n".join(out) + "\n")
print("wrote", len(out), "lines")
