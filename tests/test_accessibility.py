"""Checks for Exercise 11: the WCAG formula, the contrast results, the final charts
and the alternative texts.

Run `python src/contrast.py`, `python src/colourblind.py` and `python src/alt_texts.py`
first; the result files are read here.
"""

import filecmp
import importlib.util
from pathlib import Path

import pandas as pd
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
FINAL = ROOT / "report" / "figures" / "final"
ACCESS = ROOT / "exercises" / "11-accessibility"


def load(name):
    spec = importlib.util.spec_from_file_location(name, ROOT / "src" / ("%s.py" % name))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


contrast = load("contrast")
alt_texts = load("alt_texts")


def test_wcag_contrast_known_values():
    assert round(contrast.contrast("#000000", "#FFFFFF"), 2) == 21.0
    assert contrast.contrast("#595959", "#595959") == 1.0
    assert contrast.contrast("#0072B2", "#FFFFFF") == contrast.contrast("#FFFFFF", "#0072B2")
    # Known WCAG boundary: #767676 is the lightest grey with 4.5:1 on white
    assert contrast.contrast("#767676", "#FFFFFF") >= 4.5 > contrast.contrast("#777777", "#FFFFFF")


def test_every_failed_pair_has_a_reason():
    pairs = pd.read_csv(ACCESS / "contrast_pairs.csv", keep_default_na=False)
    fails = pairs[pairs["result"] == "FAIL"]
    assert (fails["if failed"] != "").all(), fails[["chart", "element"]]
    assert (pairs.loc[pairs["kind"] == "text", "result"] == "pass").all()


def test_datawrapper_colours_are_read_from_the_image():
    colours = contrast.datawrapper_colours()
    assert colours["line"] == ("#0072B2", "#FFFFFF")  # the blue of the other charts
    assert colours["line in band"] == ("#0072B2", colours["band label"][1])
    assert colours["title"] == ("#000000", "#FFFFFF")


def test_datawrapper_colours_do_not_depend_on_the_image_size(tmp_path):
    image = Image.open(contrast.DW_IMAGE).convert("RGB")
    larger = Image.new("RGB", (image.width + 90, image.height + 70), "white")
    larger.paste(image, (40, 30))
    larger.save(tmp_path / "larger.png")
    assert contrast.datawrapper_colours(tmp_path / "larger.png") == contrast.datawrapper_colours()


def test_final_charts_are_the_chosen_versions():
    chosen = {1: "tests/chart1_matplotlib_landscape.png", 2: "tests/chart2_altair_landscape.png",
              3: "tests/chart3_altair_landscape.png",
              4: "datawrapper/chart4_datawrapper.png"}  # landscape versions, D15; chart 4, D19
    for n, name in chosen.items():
        assert contrast.charts.FINAL_FROM[n] == FINAL.parent / name
        assert filecmp.cmp(FINAL / ("chart%d.png" % n), FINAL.parent / name, shallow=False)
        for kind in ("deuteranopia", "protanopia", "tritanopia"):
            assert (ACCESS / ("chart%d_%s.png" % (n, kind))).exists()


def test_alt_text_numbers_come_from_the_data():
    gap = pd.read_csv(ROOT / "data" / "analysis" / "q2_treatable_gap_2023.csv").set_index("measure")
    alt, _ = alt_texts.chart1()
    assert "(%.1f)" % gap.loc["highest", "value"] in alt
    assert "(%.1f)" % gap.loc["lowest", "value"] in alt
    text = (FINAL / "alt_texts.md").read_text()
    for n in range(1, 5):
        assert "](chart%d.png)" % n in text
    assert text.count("**Long description.**") == 2
