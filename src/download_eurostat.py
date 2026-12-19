"""Download the two Eurostat datasets of this project into data/raw.

Sends one filtered request per dataset to the Eurostat Statistics API
(JSON-stat 2.0) and saves each response body unchanged in data/raw. Then writes
data/raw/MANIFEST.csv with one row per file (URL, time, size, SHA256, licence).

Usage (from the repo root):
    .venv/bin/python src/download_eurostat.py --test   # IT and DE, two years; saves nothing
    .venv/bin/python src/download_eurostat.py          # full request; writes data/raw

Filter codes come from the feasibility study (docs/feasibility.md).

API limits respected (Eurostat, "API - Detailed guidelines - Asynchronous API"):
- A request estimated above 500 000 cells is answered asynchronously, and one
  above 5 000 000 cells is refused. This script estimates the number of cells
  of each request and refuses to send it if the estimate is 500 000 or more.
- Fair use: one extraction request at a time, no parallel requests. This script
  sends the requests one by one with a pause between them.
Project rule: each response must be smaller than 5 MB; a larger response is
not saved and the script stops.
"""

import argparse
import csv
import datetime
import hashlib
import json
import math
import os
import sys
import time

import requests

API = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/"
HEADERS = {"User-Agent": "dataviz-course-download/0.1"}
PAUSE_SECONDS = 2.0
MAX_BYTES = 5 * 1024 * 1024  # 5 MB
MAX_CELLS = 500_000  # synchronous limit of the API

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(ROOT, "data", "raw")
MANIFEST = os.path.join(RAW_DIR, "MANIFEST.csv")

LICENSE = ("Eurostat copyright notice: reuse of statistical data authorised provided "
           "the source is acknowledged")
LICENSE_URL = "https://ec.europa.eu/eurostat/help/copyright-notice"

EU27 = ["BE", "BG", "CZ", "DK", "DE", "EE", "IE", "EL", "ES", "FR", "HR", "IT",
        "CY", "LV", "LT", "LU", "HU", "MT", "NL", "AT", "PL", "PT", "RO", "SI",
        "SK", "FI", "SE"]
GEOS = EU27 + ["EU27_2020"]

# dataset -> (dimension filters, first year, last year)
REQUESTS = {
    "hlth_cd_apr": ({"mortalit": ["TRT", "PRVT", "TOTAL"], "sex": ["T"],
                     "icd10": ["TOTAL"], "unit": ["RT"]}, 2011, 2023),
    # hlth_sha11_hf has no type-of-service dimension (only freq, unit,
    # icha11_hf, geo, time); TOT_HF is the total of current health expenditure.
    "hlth_sha11_hf": ({"icha11_hf": ["TOT_HF", "HF3"], "unit": ["PC_CHE", "PPS_HAB"]}, 2011, 2024),
}
TEST_GEOS = ["IT", "DE"]


def build_params(filters, geos, first_year, last_year):
    params = {"format": "JSON", "lang": "EN", "geo": geos,
              "sinceTimePeriod": str(first_year), "untilTimePeriod": str(last_year)}
    params.update(filters)
    return params


def estimated_cells(filters, geos, first_year, last_year):
    """Upper bound of the cells requested: product of the filtered positions (freq = 1)."""
    return math.prod(len(v) for v in filters.values()) * len(geos) * (last_year - first_year + 1)


def fetch(dataset, params):
    """GET one dataset. Returns (final URL, body bytes). Stops at MAX_BYTES."""
    time.sleep(PAUSE_SECONDS)
    with requests.get(API + dataset, params=params, headers=HEADERS, timeout=120, stream=True) as r:
        print(f"REQUEST: {r.url}")
        print(f"  HTTP {r.status_code}")
        r.raise_for_status()
        body = bytearray()
        for chunk in r.iter_content(65536):
            body.extend(chunk)
            if len(body) > MAX_BYTES:
                sys.exit(f"STOP: response for {dataset} is larger than 5 MB; nothing saved. Ask before continuing.")
        return r.url, bytes(body)


def check_response(dataset, body):
    """Parse the JSON-stat body and stop if it is not a normal synchronous data answer."""
    j = json.loads(body)
    if "warning" in j or "error" in j or "value" not in j:
        sys.exit(f"STOP: unexpected answer for {dataset} (asynchronous or error): {str(j)[:300]}")
    return j


def describe(j, body):
    dims = ", ".join(f"{d}={s}" for d, s in zip(j["id"], j["size"]))
    print(f"  {len(body)} bytes; dimensions: {dims}; values: {len(j['value'])}; updated: {j.get('updated')}")


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--test", action="store_true", help="IT and DE, last two years; save nothing")
    args = parser.parse_args()

    print("Filters:")
    for dataset, (filters, first, last) in REQUESTS.items():
        geos = TEST_GEOS if args.test else GEOS
        if args.test:
            first = last - 1
        cells = estimated_cells(filters, geos, first, last)
        print(f"  {dataset}: geo={' '.join(geos)}; years {first}-{last}; "
              + "; ".join(f"{k}={' '.join(v)}" for k, v in filters.items())
              + f"; estimated cells: {cells}")
        if cells >= MAX_CELLS:
            sys.exit(f"STOP: {dataset} would be {cells} cells, not below the API's synchronous limit {MAX_CELLS}.")

    rows = []
    for dataset, (filters, first, last) in REQUESTS.items():
        geos = TEST_GEOS if args.test else GEOS
        if args.test:
            first = last - 1
        url, body = fetch(dataset, build_params(filters, geos, first, last))
        downloaded = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        j = check_response(dataset, body)
        describe(j, body)
        if args.test:
            continue
        file_name = f"{dataset}.json"
        os.makedirs(RAW_DIR, exist_ok=True)
        with open(os.path.join(RAW_DIR, file_name), "wb") as f:
            f.write(body)  # the response body, unchanged
        rows.append({
            "file_name": file_name, "dataset_code": dataset, "request_url": url,
            "download_time_utc": downloaded, "dataset_last_update": j.get("updated", ""),
            "size_bytes": len(body), "sha256": sha256(body),
            "license": LICENSE, "license_url": LICENSE_URL,
        })
        print(f"  saved data/raw/{file_name}")

    if args.test:
        print("Test mode: nothing was saved.")
        return
    with open(MANIFEST, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    print(f"Wrote data/raw/MANIFEST.csv ({len(rows)} rows)")


if __name__ == "__main__":
    main()
