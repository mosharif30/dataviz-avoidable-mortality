"""Fill the generated parts of docs/report_content.md.

1. Appendix A: copies the table of ai-usage/AI_LOG.md unchanged, except that relative
   links become full GitHub links (so that they open from the PDF).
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


def appendix_a():
    lines = [l for l in (ROOT / "ai-usage" / "AI_LOG.md").read_text().splitlines() if l.startswith("|")]
    table = "\n".join(lines)
    return re.sub(r"\]\(sessions/", "](" + REPO + "ai-usage/sessions/", table), len(lines) - 2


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
    text = replace_block(text, "<!-- BEGIN APPENDIX A (copied from ai-usage/AI_LOG.md by src/fill_report_content.py) -->",
                         "<!-- END APPENDIX A -->", table)
    DOC.write_text(text)  # write first, so the list below sees the final text
    places, total = open_places()
    text = replace_block(DOC.read_text(), "<!-- BEGIN OPEN PLACES (made by src/fill_report_content.py) -->",
                         "<!-- END OPEN PLACES -->", places)
    DOC.write_text(text)
    print("Appendix A: %d rows copied from ai-usage/AI_LOG.md" % rows)
    print("Open places: %d lines" % total)
    print(places)


if __name__ == "__main__":
    main()
