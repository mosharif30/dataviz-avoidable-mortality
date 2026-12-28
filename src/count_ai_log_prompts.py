"""Count the prompts in the session logs and compare them with ai-usage/AI_LOG.md.

For each row of the full table: the number of prompts it states and the prompts it lists
("prompts 4, 5 and 6 in session `efed358c`"). For each session file: every "## Prompt N"
heading must be listed in exactly one row.

Usage:
    python src/count_ai_log_prompts.py | tee logs/ai_log_prompt_count_output.txt
"""

import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LISTED = re.compile(r"(?:prompts? )?(\d+(?:(?:, | and )\d+)*) in session `([0-9a-f]{8})`")


def main():
    full = (ROOT / "ai-usage" / "AI_LOG.md").read_text().partition("## Short version for the PDF")[0]
    rows = [[c.strip() for c in line.split("|")[1:-1]] for line in full.splitlines() if re.match(r"\| \d+ \|", line)]
    ok, assigned = True, []
    for number, _, _, prompts, *_ in rows:
        stated = re.search(r"\b(\d+) prompts? \(", prompts)
        if not stated:
            print("row %s: no Claude Code prompts (%s)" % (number, prompts))
            continue
        listed = [(s, int(n), number) for ns, s in LISTED.findall(prompts[stated.start():]) for n in re.findall(r"\d+", ns)]
        assigned += listed
        ok &= int(stated.group(1)) == len(listed)
        print("row %s: states %s prompts, lists %d" % (number, stated.group(1), len(listed)))
    print()
    files = sorted((ROOT / "ai-usage" / "sessions").rglob("*.md"))
    for path in files:
        session = path.stem.split("_")[-1]
        headings = [int(n) for n in re.findall(r"^## Prompt (\d+)\b", path.read_text(), re.M)]
        mine = [n for s, n, _ in assigned if s == session]
        same = Counter(headings) == Counter(mine) and len(set(mine)) == len(mine)
        ok &= same
        print("%s: %d prompt headings; assigned in AI_LOG: %d; each exactly once: %s" % (session, len(headings), len(mine), same))
    unknown = {s for s, _, _ in assigned} - {p.stem.split("_")[-1] for p in files}
    ok &= not unknown
    print("\ntotal: %d prompts in %d sessions; all agree: %s" % (len(assigned), len(files), ok))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
