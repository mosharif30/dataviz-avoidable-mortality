"""The final files in data/clean must match the raw files in data/raw.

The raw JSON-stat files are parsed here on their own (not with src/clean.py),
so a bug in the cleaning script cannot hide itself in the test.
"""

import json
import random
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
CLEAN = ROOT / "data" / "clean"
DATASETS = ["hlth_cd_apr", "hlth_sha11_hf"]
SEED = 20261220
N_SAMPLE = 5


def raw_cells(dataset):
    """Every cell of the raw grid as a dict: dimension codes, value (None if empty), flag ('' if none)."""
    j = json.loads((RAW / f"{dataset}.json").read_text(encoding="utf-8"))
    codes = []
    for d in j["id"]:
        index = j["dimension"][d]["category"]["index"]
        codes.append(sorted(index, key=index.get))
    status = j.get("status") or {}
    cells = []
    for flat in range(int(np.prod(j["size"]))):
        pos = np.unravel_index(flat, j["size"])  # row-major, as in JSON-stat
        cell = {d: codes[i][p] for i, (d, p) in enumerate(zip(j["id"], pos))}
        cell["value"] = j["value"].get(str(flat))
        cell["flag"] = status.get(str(flat), "")
        cells.append(cell)
    return j["id"], cells


def final(dataset):
    # Read every column as text; an empty cell stays "" (not NaN, not 0).
    return pd.read_csv(CLEAN / f"{dataset}_clean.csv", dtype=str, keep_default_na=False)


def identical_duplicates(dims, cells):
    """Rows the cleaning may delete: extra copies of a key whose copies are identical in everything."""
    groups = {}
    for c in cells:
        groups.setdefault(tuple(c[d] for d in dims), []).append(c)
    extra = 0
    for g in groups.values():
        if len(g) > 1 and all(c == g[0] for c in g):
            extra += len(g) - 1
    return extra


def lookup(dims, cells, df):
    """Map each raw cell to its row in the final file, using the dimension columns the final file keeps."""
    kept = [d for d in dims if d in df.columns]
    for d in set(dims) - set(kept):  # a dropped dimension must have been constant
        assert len({c[d] for c in cells}) == 1, f"dropped column {d} was not constant"
    index = {tuple(row[d] for d in kept): row for row in df.to_dict("records")}
    return kept, index


@pytest.mark.parametrize("dataset", DATASETS)
def test_row_count(dataset):
    dims, cells = raw_cells(dataset)
    assert len(final(dataset)) == len(cells) - identical_duplicates(dims, cells)


@pytest.mark.parametrize("dataset", DATASETS)
def test_no_empty_cell_became_zero(dataset):
    dims, cells = raw_cells(dataset)
    df = final(dataset)
    kept, index = lookup(dims, cells, df)
    empty = [c for c in cells if c["value"] is None]
    for c in empty:
        row = index[tuple(c[d] for d in kept)]
        assert row["value"] == "", f"empty cell {c} is {row['value']!r} in the final file"
    # and no zero appears that was not a zero in the raw file
    raw_zeros = sum(1 for c in cells if c["value"] == 0)
    final_zeros = int((pd.to_numeric(df["value"].replace("", np.nan)) == 0).sum())
    assert final_zeros == raw_zeros
    assert (df["value"] == "").sum() == len(empty)


@pytest.mark.parametrize("dataset", DATASETS)
def test_random_values_match_raw(dataset):
    dims, cells = raw_cells(dataset)
    df = final(dataset)
    kept, _ = lookup(dims, cells, df)
    raw_index = {tuple(c[d] for d in kept): c for c in cells}
    with_value = df[df["value"] != ""].reset_index(drop=True)
    picks = random.Random(SEED).sample(range(len(with_value)), N_SAMPLE)
    for i in picks:
        row = with_value.loc[i]
        cell = raw_index[tuple(row[d] for d in kept)]
        assert float(row["value"]) == cell["value"], (row[kept].to_dict(), row["value"], cell["value"])
        assert row["flag"] == cell["flag"]
