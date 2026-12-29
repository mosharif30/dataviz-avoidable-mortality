"""One rule for one-decimal labels: halves are rounded up (decision D24)."""

import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from rounding import one_decimal  # noqa: E402


def test_halves_go_up():
    assert [one_decimal(v) for v in (189.45, 61.85, 35.45, 199.7, 51.71, -13.7634)] == \
        ["189.5", "61.9", "35.5", "199.7", "51.7", "-13.8"]


def test_chart1_labels_follow_the_rule():
    df = pd.read_csv(ROOT / "report" / "figures" / "data" / "chart1_data.csv", dtype={"value_label": str})
    assert [one_decimal(v) for v in df["treatable_rate"]] == list(df["value_label"])
