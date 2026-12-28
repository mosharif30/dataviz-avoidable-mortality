"""Checks on the merge of the two clean datasets (Exercise 6, src/merge_log.py)."""

import importlib.util
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]

_spec = importlib.util.spec_from_file_location("merge_log", ROOT / "src" / "merge_log.py")
merge_log = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(merge_log)


@pytest.fixture(scope="module")
def full_merge():
    """The full merge of the 27 countries, all years."""
    tables, _ = merge_log.prepare(merge_log.read_clean(merge_log.CD), merge_log.read_clean(merge_log.HF))
    return merge_log.outer_merge(tables["cd"]["countries"], tables["hf"]["countries"])


def test_analysis_merge_has_270_matched_rows(full_merge):
    part = merge_log.analysis_part(full_merge)
    assert len(part) == 270
    assert part["geo"].nunique() == 27 and "EU27_2020" not in set(part["geo"])
    saved = pd.read_csv(merge_log.MERGED, keep_default_na=False, na_values=[""])
    pd.testing.assert_frame_equal(part, saved, check_exact=True)


def test_no_country_year_without_a_match_2014_2023(full_merge):
    inside = full_merge[full_merge["year"].between(2014, 2023)]
    assert len(inside) == 270
    assert inside[inside["_merge"] != "both"][["geo", "year"]].values.tolist() == []


def test_two_forms_of_a_key_are_found_and_corrected():
    left = pd.DataFrame({"geo": ["EL", "AT"], "year": [2020, 2020]})
    right = pd.DataFrame({"geo": ["GR", "at "], "year": [2020, 2020]})
    before = merge_log.outer_merge(left, right)
    assert merge_log.merge_counts(before)["matched"] == 0
    assert len(merge_log.unmatched(before, left, right)) == 4
    fixed, changed = merge_log.correct_keys(right)
    assert changed == [("GR", "EL"), ("at ", "AT")]
    assert merge_log.merge_counts(merge_log.outer_merge(left, fixed))["matched"] == 2
    assert right["geo"].tolist() == ["GR", "at "]  # the input is not changed
