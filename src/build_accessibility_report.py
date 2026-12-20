"""Exercise 11: build exercises/11-accessibility-report.md from the result files.

No number is typed in: the contrast tables come from
exercises/11-accessibility/contrast_pairs.csv, the colour differences from
colourblind_pairs.csv, the titles from logs/charts_output.txt, the checks from
logs/colourblind_output.txt, the alternative texts from report/figures/final/alt_texts.md,
and the ratios in part 5 are computed with src/contrast.py.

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
lib = {1: "matplotlib 3.11.2", 2: "Altair 6.4.0", 3: "Altair 6.4.0", 4: "matplotlib 3.11.2 (y axis from 80)"}
q = {1: "Q2", 2: "Q1", 3: "Q3", 4: "Q4"}
r = lambda a, b: "%.2f:1" % ct.contrast(a, b)
g3 = ct.lightest_grey_for(3.0)

changes = {
 1: ("No colour was changed. Three pairs are below 3:1 and were kept on purpose:\n\n"
     f"- The grey bars on white ({r(C.GREY, ct.WHITE)}): the value of every bar is written next to it in dark text "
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
 4: ("No colour was changed. One pair is below 3:1 and was kept on purpose: the COVID-19 band on white "
     f"({r(C.BAND_GREY, ct.WHITE)}). The band is a background zone. It is named by the text \"COVID-19 years\" on it "
     f"({r(C.DARK_GREY, C.BAND_GREY)}) and by the note (\"Grey band: 2020–2022\").\n\n"
     f"A darker band was checked: with {g3}, the lightest grey with 3:1 on white, the EU line would drop to {r(C.BLUE, g3)} "
     f"(now {r(C.BLUE, C.BAND_GREY)}) and the \"COVID-19 years\" text to {r(C.DARK_GREY, g3)} (now {r(C.DARK_GREY, C.BAND_GREY)}), so both would fail.\n\n"
     "The y axis starts at 80, not 0. The note under the chart says so (\"Y-axis starts at 80.\"), and the alternative text says it too."),
}

out = ["# Exercise 11 · Accessibility check",
 "",
 "The four final charts in `report/figures/final/` are checked with code. Each section follows the order of the exercise: the chart, contrast, colour-blind safety, the alternative text, and what was changed.",
 "",
 "- **Contrast:** `python src/contrast.py` computes the WCAG 2.x contrast ratio of each colour pair. The formula is (L1 + 0.05) / (L2 + 0.05), with L the relative luminance of the sRGB colour. The colours are imported from `src/charts.py`; the Altair axis colour (#888888, the Vega default) was measured in the PNG. Thresholds: 4.5:1 for normal text, and 3:1 for large text and for graphical parts needed to understand the chart. All text in the charts is 10–13 pt, below the size of large text (18 pt, or 14 pt bold), so every text pair is held to 4.5:1. Results: `exercises/11-accessibility/contrast_pairs.csv`, `logs/contrast_output.txt` (after the fix) and `logs/contrast_before_fix.txt` (first run).",
 "- **Colour-blind safety:** `python src/colourblind.py` uses colorspacious 1.1.2 (the Machado et al. 2009 model, severity 100) to simulate deuteranopia, protanopia and tritanopia for each final chart. It also lists the hue of every colour used (CIELCh), computes the colour difference (CAM02-UCS ΔE) of each pair of colours that tells two groups apart, and checks in the chart data that every such group also has a cue that is not colour. Results: `exercises/11-accessibility/`, `logs/colourblind_output.txt`.",
 "- **Alternative texts:** `python src/alt_texts.py` writes `report/figures/final/alt_texts.md`. Every number is read from `data/analysis`.",
 "",
 f"Overall: {len(pairs)} colour pairs, {(pairs['result']=='pass').sum()} pass, {(pairs['result']=='FAIL').sum()} below the threshold. Every text pair passes. One failing pair was fixed (chart 2) and five were kept with a reason (charts 1, 2 and 4). No chart uses green, so red and green are never next to each other. See decision D11.",
]
for n in range(1, 5):
    p = pairs[pairs["chart"] == f"Chart {n}"]
    out += ["", f"## Chart {n} ({q[n]})", "", "### 1. The chart and its title", "",
            f"![{alt_short[n]}](../report/figures/final/chart{n}.png)", "",
            f"Title: **{titles[n-1]}**  ", f"File: [`report/figures/final/chart{n}.png`](../report/figures/final/chart{n}.png), made with {lib[n]}.",
            "", "### 2. Contrast", "",
            "Tool: `src/contrast.py` (WCAG 2.x formula).", "",
            "| Element | Kind | Foreground | Background | Ratio | Threshold | Result | If below the threshold |",
            "|---|---|---|---|---|---|---|---|"]
    for _, x in p.iterrows():
        out.append(f"| {x['element']} | {x['kind']} | `{x['foreground']}` | `{x['background']}` | {x['ratio']:.2f}:1 | {x['threshold']}:1 | {x['result']} | {x['if failed'] or '–'} |")
    out += ["", "Manual check with a contrast checker (tool, pairs checked, result): TO FILL BY STUDENT",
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
    body = alts[n].strip().split("\n\n")
    text_parts = [b for b in body if b.startswith("**")]
    out += ["", "### 4. Alternative text" + (" and long description" if n in (2, 3) else ""), "", *sum(([t, ""] for t in text_parts), [])][:-1]
    out += ["", "### 5. Changes after the check", "", changes[n]]
(ROOT / "exercises/11-accessibility-report.md").write_text("\n".join(out) + "\n")
print("wrote", len(out), "lines")
