"""Search the session logs for tool outputs that show rows of data/raw or data/clean.

A line counts as a data row if it names a country or the EU-27 (code or name) or a year, and has
a value (with decimals) that this country, or the EU-27 in this year, has in the final files of
data/clean. The cells of the raw JSON files ("624":168.77) are counted one by one. The match is
on values, so tables computed from the data (rankings, chart data) are found too; the command
printed for each output shows which file it came from. The logs shorten long outputs ("shortened"
below), so a count can be lower than what the tool really showed. When Claude sent several tool
calls together, their outputs are listed under the last call. Nothing is changed or deleted.

Usage:
    python src/check_rows_shown.py [--min 6] | tee logs/check_rows_shown_output.txt
"""

import argparse
import csv
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
NUMBER = re.compile(r"(?<![\w.])\d+\.\d+(?![\w.])")
CELL = re.compile(r'"(\d+)":\s*(\d+(?:\.\d+)?)')


def load():
    by_geo, by_year, raw = {}, {}, set()
    for name in ("hlth_cd_apr", "hlth_sha11_hf"):
        with open(ROOT / "data" / "clean" / (name + "_clean.csv")) as f:
            for r in csv.DictReader(f):
                if not r["value"] or "." not in r["value"] or r.get("constant_series") == "True":
                    continue
                v = float(r["value"])
                for key in {r["geo"], r["geo_name"]}:
                    by_geo.setdefault(key, set()).add(v)
                if r["is_aggregate"] == "True":
                    by_year.setdefault(r["year"], set()).add(v)
        cells = json.loads((ROOT / "data" / "raw" / (name + ".json")).read_text())["value"]
        raw |= {(k, float(v)) for k, v in cells.items() if v is not None}
    return by_geo, by_year, raw


def outputs(text):
    """(prompt number, tool input, output) of every tool output in a session file."""
    prompt, call, lines, k = 0, [], text.splitlines(), 0
    while k < len(lines):
        line = lines[k]
        if m := re.match(r"## Prompt (\d+)", line):
            prompt = int(m.group(1))
        if line.startswith("**Tool: "):
            call = [line]
        elif line.startswith("*Tool output"):
            k += 1
            while k < len(lines) and not lines[k].strip():
                k += 1
            fence = re.match(r"\s*(`{3,})", lines[k]) if k < len(lines) else None
            body = []
            if fence:
                k += 1
                while k < len(lines) and lines[k].strip() != fence.group(1):
                    body.append(lines[k])
                    k += 1
            yield prompt, " ".join(" ".join(call).split()), body
        else:
            call.append(line)
        k += 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--min", type=int, default=6, help="list outputs with at least this many rows")
    args = ap.parse_args()
    by_geo, by_year, raw = load()
    names = re.compile(r"(?<![\w])(%s)(?![\w])" % "|".join(sorted(map(re.escape, by_geo), key=len, reverse=True)))
    total = short = listed = 0
    for path in sorted((ROOT / "ai-usage" / "sessions").rglob("*.md")):
        for prompt, call, body in outputs(path.read_text()):
            total += 1
            cut = any(re.search(r"\[\d+ characters omitted\]", b) for b in body)
            short += cut
            rows, cells = [], set()
            for b in body:
                cells |= {(k, float(v)) for k, v in CELL.findall(b)} & raw
                nums = {float(n) for n in NUMBER.findall(b)}
                if any(nums & by_geo[g] for g in names.findall(b)) or any(
                        nums & by_year.get(y, set()) for y in re.findall(r"(?<!\d)20[12]\d(?!\d)", b)):
                    rows.append(b.strip())
            if len(rows) >= args.min or len(cells) >= args.min:
                listed += 1
                print("%s prompt %d: %d rows, %d raw cells%s\n    call:  %s\n    first: %s" % (
                    path.stem[-8:], prompt, len(rows), len(cells), " (output shortened)" if cut else "",
                    call[:330], rows[0][:140] if rows else "-"))
    print("\n%d tool outputs searched, %d of them shortened in the log; %d with %d or more data rows or cells"
          % (total, short, listed, args.min))


if __name__ == "__main__":
    main()
