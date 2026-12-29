"""Check the report PDF against the final checklist of the course template, as far as code can.

Checks, on the PDF (and on the .pptx next to it for the font sizes):
  1. every section is there, with its title, in the template's order; Appendix A is there
  2. no DELETE BEFORE UPLOAD, and no [bracket] text except the open places, which must
     follow a DRAFT label ([TO WRITE BY STUDENT: ...], [TO FILL BY STUDENT: ...]), and
     [ADDED ONLY IN THE UPLOADED COPY] on the cover of the public copy
  3. the cover has the title, name, student ID, e-mail, repository link and licence line
  4. one repository link, the same everywhere (text and link targets)
  5. each source has its licence, terms of use with a link, and the written-permission line
  6. each chart has a title, a Data/licence/tool line, a text and its limits (the text may go
     on to a continuation slide); at least two different tools appear in the chart lines, where all
     Python libraries together count as one tool (course FAQ), so at least one chart must be
     made with a tool that is not a Python library;
     each chart has an image with alternative text, at least 60% of the page width
  7. each finding and each chart says which question it answers; section 7 answers Q1-Q4
  8. section 8 links every mandatory exercise (1, 4, 7, 11)
  9. the slides are numbered; no text under 12 pt in the .pptx (10 pt in the Appendix A table)
 10. Appendix A is at most two pages ("about one page, up to about eight rows")
 11. the number of pages, with and without the appendices

What code cannot check (that the text is readable and nothing goes out of its box, that
the links open) is checked by looking at the pages, and with --links by opening the links.

Usage:
    python src/check_report.py [report/project_work_draft.pdf] [--links]
"""

import argparse
import re
import sys
from pathlib import Path

from pptx import Presentation
from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/mosharif30/dataviz-avoidable-mortality"
SECTIONS = [("Cover", None), ("1 · Research questions", "Research questions"),
            ("2 · About the data", "About the data"), ("3 · Sources and licences", "Sources and licences"),
            ("4 · Methodology", "Methodology"), ("5 · Findings", "Findings"),
            ("6 · Visualisations and story", None), ("7 · Answer and limits", "Answer and limits"),
            ("8 · Exercises", "Exercises"), ("9 · Licence of this work", "Licence of this work"),
            ("A · Generative AI Usage", "Generative AI Usage")]
MANDATORY = ["01-personal-statement.md", "04-cleaning-report.md", "07-log-of-tests.md",
             "11-accessibility-report.md"]

# Course FAQ: Python libraries used together count as one tool.
PYTHON_LIBRARIES = {"python", "matplotlib", "altair", "seaborn", "plotly", "bokeh", "plotnine", "pandas",
                    "geopandas", "cartopy", "folium", "holoviews", "hvplot", "pygal", "vl-convert-python"}

results = []


def check(name, ok, detail=""):
    results.append(ok)
    print("%s  %s%s" % ("PASS" if ok else "FAIL", name, (": " + detail) if detail else ""))


def count_tools(tools):
    """(sorted tools with every Python library counted as "Python", charts per tool outside Python)."""
    counted = ["Python" if t.lower() in PYTHON_LIBRARIES else t for t in tools]
    return sorted(set(counted)), [t for t in counted if t != "Python"]


def flat(text):
    return re.sub(r"\s+", " ", text)


def alt_texts(reader):
    """/Alt entries of /Figure elements in the PDF's structure tree (tagged PDF)."""
    found = []

    def walk(node, depth=0):
        if depth > 60:
            return
        node = node.get_object() if hasattr(node, "get_object") else node
        if isinstance(node, list):
            for k in node:
                walk(k, depth + 1)
        elif hasattr(node, "get"):
            if node.get("/S") == "/Figure":
                found.append(str(node.get("/Alt", "")))
            if "/K" in node:
                walk(node["/K"], depth + 1)
    root = reader.trailer["/Root"]
    if "/StructTreeRoot" in root:
        walk(root["/StructTreeRoot"])
    return found


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("pdf", nargs="?", default=ROOT / "report" / "project_work_draft.pdf", type=Path)
    ap.add_argument("--links", action="store_true", help="also open every link (network)")
    args = ap.parse_args()
    reader = PdfReader(str(args.pdf))
    pages = [p.extract_text() or "" for p in reader.pages]
    uris = []
    for page in reader.pages:
        for a in page.get("/Annots") or []:
            a = a.get_object()
            if a.get("/A") and a["/A"].get("/URI"):
                uris.append(str(a["/A"]["/URI"]))
    print("file:", args.pdf.relative_to(ROOT) if args.pdf.is_relative_to(ROOT) else args.pdf)

    # 1. sections, titles, order
    heads = []
    for n, text in enumerate(pages, 1):
        m = re.search(r"Project work\s*\|\s*(.+)", text)
        heads.append(re.sub(r"\s+Slide\s+\d+\s*$", "", m.group(1)).strip() if m else "")
    order = [h for i, h in enumerate(heads) if i == 0 or h != heads[i - 1]]
    expected = [s for s, _ in SECTIONS]
    check("sections in the template's order", order == expected, " > ".join(order))
    missing_titles = []
    for sec, title in SECTIONS:
        first = next((i for i, h in enumerate(heads) if h == sec), None)
        if first is None or (title and title not in pages[first]):
            missing_titles.append(sec)
    check("every section has its title", not missing_titles, ", ".join(missing_titles) or "11 of 11")
    check("Appendix A is there", any(h.startswith("A ·") for h in heads) and "Appendix A" in "".join(pages))
    check("no Appendix B", not any(h.startswith("B ·") for h in heads))

    # 2. leftovers of the template
    whole = flat(" ".join(pages))
    check("no DELETE BEFORE UPLOAD", "DELETE BEFORE UPLOAD" not in whole)
    brackets = [(m.start(), m.group(0)) for m in re.finditer(r"\[[^\[\]]{0,600}\]", whole)]
    allowed, mentions, bad = 0, 0, []
    for pos, b in brackets:
        before = whole[max(0, pos - 30):pos]
        if re.match(r"\[(TO WRITE BY STUDENT|TO FILL BY STUDENT):", b) and "DRAFT:" in before:
            allowed += 1
        elif b == "[ADDED ONLY IN THE UPLOADED COPY]":
            allowed += 1
        elif b in ("[TO WRITE BY STUDENT]", "[TO FILL BY STUDENT]"):
            mentions += 1  # the labels named in the text (Appendix A), not a place to write
        else:
            bad.append(b[:60])
    check("no template [brackets] left", not bad,
          "%d open places after a DRAFT label or withheld in the public copy, %d mentions of the label%s"
          % (allowed, mentions, ("; left: " + " | ".join(bad)) if bad else ""))
    unlabelled = [m.start() for m in re.finditer(r"(?<!\[)TO FILL BY STUDENT(?!:)", whole)
                  if "DRAFT:" not in whole[max(0, m.start() - 8):m.start()]]
    check("every unbracketed TO FILL BY STUDENT has a DRAFT label", not unlabelled,
          "%d without" % len(unlabelled) if unlabelled else "")
    print("      DRAFT labels in the PDF: %d" % whole.count("DRAFT:"))

    # 3. cover
    cover = flat(pages[0])
    fields = {"title (first line after the course line)": "Project work" in cover,
              "Student name": "Student name:" in cover, "Student ID": "Student ID:" in cover,
              "E-mail address": "E-mail address:" in cover, "Repository": "Repository:" in cover,
              "Licence line": re.search(r"Licence: This work is licensed under CC BY 4\.0", cover) is not None}
    check("cover fields", all(fields.values()), ", ".join(k for k, v in fields.items() if not v) or "all 6")
    withheld = cover.count("[ADDED ONLY IN THE UPLOADED COPY]")
    print("      cover: Student ID and e-mail withheld in this copy: %s" % ("yes (%d)" % withheld if withheld else "no"))

    title = next(m.group(1) for m in [re.search(r"^\*\*Title:\*\* (.+)$", (ROOT / "docs" / "report_content.md").read_text(), re.M)])
    info = reader.metadata or {}
    check("PDF properties: the report's title and the student as author",
          info.get("/Title") == title and (info.get("/Author") or "x") in cover, "%s / %s" % (info.get("/Title"), info.get("/Author")))
    check("the title is on the cover and in section 9",
          title in cover and title in flat(" ".join(p for p, h in zip(pages, heads) if h.startswith("9 ·"))))

    # 4. one repository link
    nospace = re.sub(r"\s+", "", " ".join(pages))
    text_repos = set(re.findall(r"github\.com/([^/\s]+/[^/\s]{0,60})", nospace))
    other_text = [m.start() for m in re.finditer(r"github\.com/", nospace)
                  if not nospace.startswith("github.com/mosharif30/dataviz-avoidable-mortality", m.start())]
    gh = [u for u in uris if "github.com" in u]
    other_uri = [u for u in gh if not (u == REPO or u.startswith(REPO + "/"))]
    check("one repository link, the same everywhere", not other_text and not other_uri,
          "%d link targets on github.com, all under %s; %d mentions in the text" % (len(gh), REPO, nospace.count("github.com/")))
    check("the cover gives that link", REPO in re.sub(r"\s+", "", pages[0]))

    # 5. sources
    src = flat(" ".join(p for p, h in zip(pages, heads) if h.startswith("3 ·")))
    n_src = len(re.findall(r"Source \d ·", src))
    ok = n_src >= 1 and all(src.count(k) >= n_src for k in ("Licence:", "Terms of use:", "Written permission:"))
    check("each source: licence, terms of use, written permission", ok and "copyright-notice" in src,
          "%d sources" % n_src)

    # 6. charts: the first slide of each chart has the image and the Data line; the text
    # (answer, what to see, limits) may go on to a "continued" slide of the same chart
    page_w = float(reader.pages[0].mediabox.width)
    charts = {}
    for i, p in enumerate(pages):
        m = re.search(r"Section 6 · Chart (\d)( · continued)?", flat(p))
        if m and heads[i].startswith("6 ·"):
            charts.setdefault(int(m.group(1)), []).append((i, bool(m.group(2))))
    tools, problems, widths = [], [], []
    for n, plist in sorted(charts.items()):
        first = next(i for i, cont in plist if not cont)
        t = flat(pages[first])
        both = flat(" ".join(pages[i] for i, _ in plist))
        m = re.search(r"Data: .+?\. Chart made with (?:Python, )?([A-Za-z][\w-]*)", t)
        if not m:
            problems.append("chart %d: no Data/licence/tool line on its slide" % n)
        else:
            tools.append(m.group(1))
        for key in ("Answers: Q", "What to see:", "Limits:"):
            if key not in both:
                problems.append("chart %d: no '%s'" % (n, key))
        drawn = []

        def before(op, args, cm, tm, drawn=drawn, page=reader.pages[first]):
            if op == b"Do":
                xo = page["/Resources"]["/XObject"][args[0]].get_object()
                if xo.get("/Subtype") == "/Image":
                    drawn.append((cm[0] ** 2 + cm[1] ** 2) ** 0.5)
        reader.pages[first].extract_text(visitor_operand_before=before)
        if not drawn:
            problems.append("chart %d: no image" % n)
        else:
            widths.append(max(drawn) / page_w)
    check("each chart: Data/licence/tool line, answer, text, limits, image", not problems and len(charts) == 4,
          "%d charts on %d slides%s" % (len(charts), sum(len(v) for v in charts.values()),
                                        ("; " + "; ".join(problems)) if problems else ""))
    check("each chart image is at least 60% of the page width", len(widths) == 4 and min(widths) >= 0.6,
          ", ".join("chart %d: %.1f%%" % (n, w * 100) for n, w in zip(sorted(charts), widths)))
    distinct, outside = count_tools(tools)
    check("at least two different tools in the chart lines (Python libraries together count as one)",
          len(distinct) >= 2, "%s -> %d tools: %s" % (", ".join(tools), len(distinct), ", ".join(distinct)))
    check("at least one final chart made with a tool that is not a Python library", len(outside) >= 1,
          "%d of %d charts%s" % (len(outside), len(tools), (": " + ", ".join(outside)) if outside else ""))
    alts = [flat(a) for a in alt_texts(reader) if a.strip()]
    md = (ROOT / "report" / "figures" / "final" / "alt_texts.md").read_text()
    wanted = [flat(t) for t in re.findall(r"^\*\*Alternative text\.\*\* (.+)$", md, flags=re.M)]
    found = sum(1 for t in wanted if t in alts)
    check("each chart image has its alternative text in the tagged PDF", found == len(wanted) == 4,
          "%d of %d texts of alt_texts.md found as /Alt; %d images with /Alt (4 charts + the cover image)"
          % (found, len(wanted), len(alts)))

    # 7. questions
    findings = "\n".join(p for p, h in zip(pages, heads) if h.startswith("5 ·"))
    parts = [flat(x) for x in re.split(r"^Finding \d+\s*$", findings, flags=re.M)[1:]]  # box headings only
    check("each finding says which question it answers", parts and all("Answers: Q" in x for x in parts),
          "%d findings" % len(parts))
    sec7 = flat(" ".join(p for p, h in zip(pages, heads) if h.startswith("7 ·")))
    check("section 7 answers Q1-Q4", all("Q%d " % q in sec7 for q in (1, 2, 3, 4)))

    # 8. exercises
    ex = [m for m in MANDATORY if any(u.endswith("/exercises/" + m) for u in uris)]
    check("section 8 links every mandatory exercise", len(ex) == 4, "%d of 4" % len(ex))

    # 9. numbering and font size
    nums = [re.search(r"Slide\s+(\d+)", p) for p in pages]
    check("slides are numbered", all(m and int(m.group(1)) == i for i, m in enumerate(nums, 1)),
          "Slide 1 to Slide %d" % len(pages))
    pptx = args.pdf.with_suffix(".pptx")
    if pptx.exists():
        A_ = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
        sizes = [(int(el.get("sz")) / 100, any(a.tag == A_ + "tbl" for a in el.iterancestors()), n)
                 for n, s in enumerate(Presentation(str(pptx)).slides)
                 for el in s._element.iter(A_ + "rPr") if el.get("sz")]
        appendix = {i for i, h in enumerate(heads) if h.startswith("A ·")}
        low = [(sz, n + 1) for sz, in_tbl, n in sizes
               if sz < 12 and not (in_tbl and n in appendix and sz >= 10)]
        smallest_text = min(sz for sz, in_tbl, n in sizes if not in_tbl or n not in appendix)
        smallest_tab = min([sz for sz, in_tbl, n in sizes if in_tbl and n in appendix] or [0])
        check("no text under 12 pt, Appendix A table not under 10 pt (in %s)" % pptx.name, not low,
              "smallest %.1f pt; Appendix A table %.1f pt%s" % (smallest_text, smallest_tab,
                                                              ("; too small: %s" % low[:5]) if low else ""))

    # 10. Appendix A length
    n_app = sum(1 for h in heads if h.startswith("A ·"))
    check("Appendix A is at most two pages", n_app <= 2, "%d page%s" % (n_app, "" if n_app == 1 else "s"))

    # 11. pages
    body = next(i for i, h in enumerate(heads) if h.startswith("A ·"))
    print("INFO  pages: %d in all, %d without the appendices (Appendix A: %d)" % (len(pages), body, len(pages) - body))

    if args.links:
        import requests
        bad = []
        # claude.ai answers 200 also for a share link that does not exist, so this code cannot check it
        by_hand = sorted(u for u in set(uris) if u.startswith("https://claude.ai/"))
        for u in by_hand:
            print("INFO  open this link by hand, code cannot check it: %s" % u)
        for u in sorted(set(uris) - set(by_hand)):
            r = requests.get(u, timeout=30, allow_redirects=True, headers={"User-Agent": "link-check"})
            if r.status_code != 200:
                bad.append("%s %s" % (r.status_code, u))
        check("every link opens (HTTP 200)", not bad, "%d links%s" % (len(set(uris)) - len(by_hand), ("; " + "; ".join(bad)) if bad else ""))

    print("%d of %d checks passed" % (sum(results), len(results)))
    sys.exit(0 if all(results) else 1)


if __name__ == "__main__":
    main()
