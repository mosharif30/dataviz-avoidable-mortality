"""data/raw/MANIFEST.csv must match the files in data/raw (SHA256 and size)."""

import csv
import hashlib
from pathlib import Path

import pytest

RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
MANIFEST = RAW / "MANIFEST.csv"
NOT_DATA = {"MANIFEST.csv", ".gitkeep"}

COLUMNS = ["file_name", "dataset_code", "request_url", "download_time_utc",
           "dataset_last_update", "size_bytes", "sha256", "license", "license_url"]


def manifest_rows():
    with open(MANIFEST, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def test_manifest_has_expected_columns():
    with open(MANIFEST, newline="", encoding="utf-8") as f:
        assert next(csv.reader(f)) == COLUMNS


def test_every_raw_file_is_in_manifest():
    files = {p.name for p in RAW.iterdir() if p.is_file() and p.name not in NOT_DATA}
    listed = {row["file_name"] for row in manifest_rows()}
    assert files == listed


@pytest.mark.parametrize("row", manifest_rows(), ids=lambda r: r["file_name"])
def test_sha256_and_size_match(row):
    data = (RAW / row["file_name"]).read_bytes()
    assert hashlib.sha256(data).hexdigest() == row["sha256"]
    assert len(data) == int(row["size_bytes"])
