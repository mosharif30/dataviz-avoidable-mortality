"""Fill the generated parts of docs/report_content.md.

1. Appendix A: copies the short table of ai-usage/AI_LOG.md ("Short version for the PDF")
   unchanged, except that relative links become full GitHub links (so that they open from
   the PDF). It checks that the short table has the same rows as the full table and that
   each row states the same number of prompts.
2. Open places: lists every place in the repository still marked TO WRITE BY STUDENT,
   TO FILL, TO DECIDE BY STUDENT or ADDED ONLY IN THE UPLOADED COPY, and every
   unticked box (- [ ]) in exercises/. The session logs (ai-usage/sessions/) are not
   searched, because they quote the prompts.

Each part is written between its BEGIN and END markers, so the script can be run again.

Usage:
    python src/fill_report_content.py
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DOC = ROOT / "docs" / "report_content.md"
REPO = "https://github.com/mosharif30/dataviz-avoidable-mortality/blob/main/"
LABELS = re.compile(r"TO WRITE BY STUDENT|TO FILL|TO DECIDE BY STUDENT|ADDED ONLY IN THE UPLOADED COPY")
SEARCH = ["README.md", "docs", "exercises", "ai-usage/AI_LOG.md", "report/figures/final/alt_texts.md"]


def replace_block(text, begin, end, body):
    start = text.index(begin) + len(begin)
    stop = text.index(end)
    return text[:start] + "\n" + body.rstrip("\n") + "\n" + text[stop:]


def table_rows(text):
    return [l for l in text.splitlines() if l.startswith("|")]


def prompt_count(row):
    m = re.search(r"\b(\d+) prompts?\b", row)
    return int(m.group(1)) if m else None


def appendix_a():
    full_text, _, short_text = (ROOT / "ai-usage" / "AI_LOG.md").read_text().partition(
        "## Short version for the PDF (Appendix A)")
    full, short = table_rows(full_text), table_rows(short_text)
    assert short, "no short table in ai-usage/AI_LOG.md"
    ids = lambda rows: [r.split("|")[1].strip() for r in rows[2:]]  # noqa: E731
    assert ids(full) == ids(short), "short and full tables have different rows"
    for f, sh in zip(full[2:], short[2:]):
        assert prompt_count(f) == prompt_count(sh), "row %s: %s prompts in the full table, %s in the short one" % (
            ids([None, None, f])[0], prompt_count(f), prompt_count(sh))
    table = "\n".join(short)
    tree = REPO.replace("/blob/main/", "/tree/main/")
    table = re.sub(r"\]\(sessions/\)", "](" + tree + "ai-usage/sessions)", table)
    return re.sub(r"\]\(sessions/", "](" + REPO + "ai-usage/sessions/", table), len(short) - 2


def files():
    for item in SEARCH:
        path = ROOT / item
        yield from sorted(path.rglob("*.md")) if path.is_dir() else [path]


def open_places():
    out, total = [], 0
    for path in files():
        rel = path.relative_to(ROOT).as_posix()
        hits, in_copy = [], False
        for n, line in enumerate(path.read_text().splitlines(), 1):
            if rel == "docs/report_content.md":
                if line.startswith(("<!-- BEGIN APPENDIX A", "<!-- BEGIN OPEN PLACES")):
                    in_copy = True
                if line.startswith(("<!-- END APPENDIX A", "<!-- END OPEN PLACES")):
                    in_copy = False
                # skip the copy of AI_LOG.md (listed under that file), this list itself,
                # comments, and the two sentences that only explain the labels
                if in_copy or "<!--" in line or line.startswith(("The text of every section", "The list is made by")):
                    continue
            labels = LABELS.findall(line)
            if line.lstrip().startswith("- [ ]") and rel.startswith("exercises/"):
                labels.append("unticked box")
            if labels:
                text = re.sub(r"\s+", " ", line.strip())
                hits.append("  - line %d (%s): %s" % (n, ", ".join(sorted(set(labels))), text[:160] + ("…" if len(text) > 160 else "")))
        if hits:
            total += len(hits)
            out.append("- [`%s`](%s%s): %d" % (rel, REPO, rel, len(hits)))
            out.extend(hits)
    note = ("Appendix A of `docs/report_content.md` is a copy of the table in `ai-usage/AI_LOG.md`: fill the "
            "places in `AI_LOG.md` and run `python src/fill_report_content.py` again.")
    head = "%d lines in %d files." % (total, sum(1 for l in out if l.startswith("- ")))
    return "\n".join([head, "", note, ""] + out), total


def main():
    text = DOC.read_text()
    table, rows = appendix_a()
    text = replace_block(text, "<!-- BEGIN APPENDIX A (short table copied from ai-usage/AI_LOG.md by src/fill_report_content.py) -->",
                         "<!-- END APPENDIX A -->", table)
    DOC.write_text(text)  # write first, so the list below sees the final text
    places, total = open_places()
    text = replace_block(DOC.read_text(), "<!-- BEGIN OPEN PLACES (made by src/fill_report_content.py) -->",
                         "<!-- END OPEN PLACES -->", places)
    DOC.write_text(text)
    print("Appendix A: %d rows of the short table copied from ai-usage/AI_LOG.md; "
          "rows and prompt counts equal to the full table" % rows)
    print("Open places: %d lines" % total)
    print(places)


if __name__ == "__main__":
    main()
