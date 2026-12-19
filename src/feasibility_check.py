"""Feasibility check for the two Eurostat datasets used in this project.

Sends a few small requests to the Eurostat dissemination API and prints what
the datasets contain. It writes nothing to data/; it only prints.

Endpoints used (Eurostat dissemination API, no key needed):
- Statistics API, JSON-stat 2.0:
  https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/{dataset}
- SDMX 2.1 content constraint (metadata only: which codes actually have data):
  https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/contentconstraint/ESTAT/{DATASET}

Usage (from the repo root):
    .venv/bin/python src/feasibility_check.py
"""

import html
import json
import re
import time
import xml.etree.ElementTree as ET

import requests

STAT_BASE = "https://ec.europa.eu/eurostat/api/dissemination/statistics/1.0/data/"
SDMX_BASE = "https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/contentconstraint/ESTAT/"
HEADERS = {"User-Agent": "dataviz-course-feasibility-check/0.1"}
PAUSE_SECONDS = 1.0  # be polite to the API: one request at a time, with a pause
MAX_BYTES = 2_000_000  # stop and ask before anything larger is downloaded
MAX_CODES = 30
MAX_ROWS = 5

DATASETS = ["hlth_cd_apr", "hlth_sha11_hf"]
SAMPLE_GEOS = ["IT", "DE"]
SAMPLE_SINCE = "2019"

# EU27 country codes as used by Eurostat (Greece = EL). The labels the API
# returns for these codes are printed in section 3, so the list is checked there.
EU27 = ["BE", "BG", "CZ", "DK", "DE", "EE", "IE", "EL", "ES", "FR", "HR", "IT",
        "CY", "LV", "LT", "LU", "HU", "MT", "NL", "AT", "PL", "PT", "RO", "SI",
        "SK", "FI", "SE"]
LATEST_SINCE = "2019"

# One series per dataset for the "latest common year" check (section 3).
# These codes were taken from the output of sections 1-2 of this script.
LATEST_FILTERS = {
    "hlth_cd_apr": {"mortalit": ["TRT", "PRVT"], "sex": "T", "icd10": "TOTAL", "unit": "RT"},
    "hlth_sha11_hf": {"icha11_hf": ["TOT_HF", "HF3"], "unit": ["PPS_HAB", "PC_CHE"]},
}


def fetch(url, params=None):
    """GET with a size cap. Prints the exact URL. Returns the response bytes."""
    time.sleep(PAUSE_SECONDS)
    with requests.get(url, params=params, headers=HEADERS, timeout=120, stream=True) as r:
        print(f"REQUEST: {r.url}")
        r.raise_for_status()
        body = b""
        for chunk in r.iter_content(65536):
            body += chunk
            if len(body) > MAX_BYTES:
                raise RuntimeError(f"Response is larger than {MAX_BYTES} bytes; stopping.")
    print(f"  status {r.status_code}, {len(body)} bytes")
    return body


def fetch_jsonstat(dataset, params):
    params = {"format": "JSON", "lang": "EN", **params}
    return json.loads(fetch(STAT_BASE + dataset, params))


def fetch_constraint(dataset):
    """Return {dimension: [codes]} from the SDMX content constraint."""
    ns = {"c": "http://www.sdmx.org/resources/sdmxml/schemas/v2_1/common"}
    root = ET.fromstring(fetch(SDMX_BASE + dataset.upper()))
    out = {}
    for kv in root.iter(f"{{{ns['c']}}}KeyValue"):
        values = [v.text for v in kv.findall("c:Value", ns)]
        rng = kv.find("c:TimeRange", ns)
        if rng is not None:
            values.append("range: " + " ".join(
                f"{child.tag.split('}')[1]}={child.text}" for child in rng.iter() if child.text and child.text.strip()))
        out[kv.get("id")] = values
    return out


def annotations(j):
    return {a["type"]: a.get("href") or a.get("date") or a.get("title")
            for a in j.get("extension", {}).get("annotation", [])}


def plain_text(raw_html):
    text = re.sub(r"<[^>]+>", " ", raw_html)
    return re.sub(r"\s+", " ", html.unescape(text)).strip()


def print_metadata_sentences(url, pattern):
    """Fetch the dataset's ESMS metadata page and print sentences matching pattern."""
    text = plain_text(fetch(url).decode("utf-8", "replace"))
    hits = [s for s in re.split(r"(?<=[.;])\s+", text) if re.search(pattern, s, re.I)]
    hits = list(dict.fromkeys(hits))  # drop repeated sentences, keep order
    print(f"  Unique sentences matching /{pattern}/ ({len(hits)}):")
    for s in hits:
        print(f"    - {s[:400]}")


def ordered_codes(j, dim):
    index = j["dimension"][dim]["category"]["index"]
    return sorted(index, key=index.get)


def print_dimensions(j):
    for dim in j["id"]:
        d = j["dimension"][dim]
        codes = ordered_codes(j, dim)
        labels = d["category"].get("label", {})
        shown = codes[:MAX_CODES]
        extra = f" (showing first {MAX_CODES})" if len(codes) > MAX_CODES else ""
        print(f"  [{dim}] {d['label']}: {len(codes)} codes{extra}")
        for c in shown:
            print(f"      {c}: {labels.get(c, '')}")


def rows(j):
    """Yield (codes per dimension, value, flag) for each non-missing cell."""
    dims, sizes = j["id"], j["size"]
    codes = {d: ordered_codes(j, d) for d in dims}
    status = j.get("status", {})
    for flat in sorted(j["value"], key=int):
        if j["value"][flat] is None:
            continue
        rest, key = int(flat), []
        for d, s in zip(reversed(dims), reversed(sizes)):
            key.append(codes[d][rest % s])
            rest //= s
        yield dict(zip(dims, reversed(key))), j["value"][flat], status.get(flat, "")


def describe_dataset(dataset):
    print("=" * 78)
    print(f"DATASET {dataset}")
    print("=" * 78)

    print("\n-- 1. Small data request (JSON-stat) --")
    j = fetch_jsonstat(dataset, {"geo": SAMPLE_GEOS, "sinceTimePeriod": SAMPLE_SINCE})
    ann = annotations(j)
    print(f"Title: {j['label']}")
    print(f"Last update (updated): {j['updated']}")
    print(f"Last data update (UPDATE_DATA): {ann.get('UPDATE_DATA')}")
    print(f"Last structure update (UPDATE_STRUCTURE): {ann.get('UPDATE_STRUCTURE')}")
    print(f"Total observations in the whole dataset (OBS_COUNT): {ann.get('OBS_COUNT')}")
    print(f"First year overall (OBS_PERIOD_OVERALL_OLDEST): {ann.get('OBS_PERIOD_OVERALL_OLDEST')}")
    print(f"Last year overall (OBS_PERIOD_OVERALL_LATEST): {ann.get('OBS_PERIOD_OVERALL_LATEST')}")
    print(f"Metadata page (ESMS_HTML): {ann.get('ESMS_HTML')}")
    print(f"Description: {plain_text(j.get('extension', {}).get('description', ''))}")
    print(f"Dimensions (order): {j['id']}, sizes in this response: {j['size']}")
    print(f"Non-missing values in this response: {len(j['value'])}")

    print("\nDimensions and codes in this response:")
    print_dimensions(j)

    flag_labels = j.get("extension", {}).get("status", {}).get("label", {})
    used = {}
    for f in j.get("status", {}).values():
        used[f] = used.get(f, 0) + 1
    print("\nFlags in this response (flag: label, count of cells):")
    for f, n in sorted(used.items()):
        print(f"  {f!r}: {flag_labels.get(f, '(no label given)')}, {n}")

    print(f"\nSample rows (first {MAX_ROWS} non-missing values):")
    for i, (key, value, flag) in enumerate(rows(j)):
        if i >= MAX_ROWS:
            break
        print(f"  {key} value={value} flag={flag!r}")

    print("\n-- 2. Structure only: SDMX content constraint (codes that have data) --")
    cons = fetch_constraint(dataset)
    for dim, codes in cons.items():
        print(f"  [{dim}] {len(codes)} codes: {' '.join(codes)}")
        if dim in j["dimension"]:
            missing = sorted(set(codes) - set(j["dimension"][dim]["category"]["index"]))
            if missing:
                print(f"      not in the small request above: {' '.join(missing)}")

    print("\n-- Metadata page: rates, standardisation, treatable/preventable --")
    print_metadata_sentences(ann["ESMS_HTML"], r"standardi[sz]|100 ?000|treatable|preventable")
    print()


def latest_common_year(dataset):
    print("=" * 78)
    print(f"3. LATEST YEAR FOR EU27, {dataset}: filter {LATEST_FILTERS[dataset]}")
    print("=" * 78)
    j = fetch_jsonstat(dataset, {"geo": EU27, "sinceTimePeriod": LATEST_SINCE, **LATEST_FILTERS[dataset]})
    geo_labels = j["dimension"]["geo"]["category"]["label"]
    years = ordered_codes(j, "time")
    have = {}  # (series without geo/time) -> {year: set(geo)}
    flags = {}
    for key, _value, flag in rows(j):
        if flag:
            flags[flag] = flags.get(flag, 0) + 1
        series = tuple((d, key[d]) for d in j["id"] if d not in ("geo", "time", "freq"))
        have.setdefault(series, {}).setdefault(key["time"], set()).add(key["geo"])
    print(f"Countries returned: {len(geo_labels)}: "
          + ", ".join(f"{g}={geo_labels[g]}" for g in ordered_codes(j, "geo")))
    flag_labels = j.get("extension", {}).get("status", {}).get("label", {})
    print("Flags on non-missing values (flag: label, count): "
          + ("; ".join(f"{f!r}: {flag_labels.get(f, '(no label)')}, {n}" for f, n in sorted(flags.items())) or "none"))
    print("All flag labels given in this response: " + json.dumps(flag_labels))
    for series, by_year in have.items():
        print(f"  Series {dict(series)}")
        for y in years:
            got = by_year.get(y, set())
            missing = sorted(set(EU27) - got)
            print(f"    {y}: {len(got)}/27 countries" + (f"; missing: {' '.join(missing)}" if missing else ""))
    print()


def main():
    for ds in DATASETS:
        describe_dataset(ds)
    for ds in DATASETS:
        latest_common_year(ds)


if __name__ == "__main__":
    main()
