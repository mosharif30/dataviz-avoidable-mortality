"""Checks for the "two tools" rule in src/check_report.py: Python libraries count as one tool."""

import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("check_report", ROOT / "src" / "check_report.py")
check_report = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(check_report)


def test_python_libraries_are_one_tool():
    distinct, outside = check_report.count_tools(["matplotlib", "Altair", "seaborn", "plotly"])
    assert distinct == ["Python"]
    assert outside == []


def test_a_tool_outside_python_is_counted():
    distinct, outside = check_report.count_tools(["matplotlib", "Altair", "Altair", "Datawrapper"])
    assert distinct == ["Datawrapper", "Python"]
    assert outside == ["Datawrapper"]
