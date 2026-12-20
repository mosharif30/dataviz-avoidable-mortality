"""Checks on the outputs of src/analysis.py in data/analysis.

Run `python src/analysis.py` first. The clean file is read here on its own,
so a bug in the merge cannot hide itself in the test.
"""

import importlib.util
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
CLEAN = ROOT / "data" / "clean"
ANALYSIS = ROOT / "data" / "analysis"

_spec = importlib.util.spec_from_file_location("analysis", ROOT / "src" / "analysis.py")
analysis = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(analysis)


def read(path):
    assert path.exists(), "%s is missing: run python src/analysis.py first" % path
    return pd.read_csv(path, keep_default_na=False, na_values=[""])


def test_merged_has_27_countries_in_2023():
    merged = read(ANALYSIS / "merged_country_year.csv")
    y = merged[merged["year"] == 2023]
    assert len(y) == 27
    assert y["geo"].nunique() == 27
    assert "EU27_2020" not in set(merged["geo"])


def test_q2_highest_value_equals_clean_cell():
    rank = read(ANALYSIS / "q2_treatable_ranking_2023.csv")
    top = rank[rank["rank"] == 1].iloc[0]
    cd = read(CLEAN / "hlth_cd_apr_clean.csv")
    cell = cd[(cd["mortalit"] == "TRT") & (cd["sex"] == "T") & (cd["unit"] == "RT")
              & (cd["geo"] == top["geo"]) & (cd["year"] == 2023)]
    assert len(cell) == 1
    assert cell["value"].iloc[0] == top["treatable_rate"]


def test_spearman_on_small_known_cases():
    assert analysis.spearman([1, 2, 3, 4], [10, 20, 30, 40]) == (1.0, 4)
    assert analysis.spearman([1, 2, 3, 4], [4, 3, 2, 1]) == (-1.0, 4)
    rho, n = analysis.spearman([1, 2, None, 4], [1, 3, 2, 2])  # pair with a gap is dropped
    assert n == 3 and abs(rho - 0.5) < 1e-12  # 1 - 6*2 / (3*(9-1)) = 0.5
