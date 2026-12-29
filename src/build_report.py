"""Build the slides and the draft PDF of the project work from docs/report_content.md.

The course template (template-project-work-2026-27 (1).pptx, given by the course) is read
from ~/Downloads and is never copied into the repository. For each section of
docs/report_content.md the script copies the template slide of that section, deletes the
pink DELETE BEFORE UPLOAD box and the [bracket] boxes, and writes the section's text in
boxes with the template's style. A section that does not fit on one slide continues on
more slides of the same section; the text is never smaller than 12 pt. Each of the four
final charts gets a copy of the chart slide, with its alternative text (from
report/figures/final/alt_texts.md) in the image's descr attribute. The instruction
slides (1-4 and 18) and Appendix B are not used. [TO WRITE BY STUDENT ...] and
[TO FILL BY STUDENT ...] places stay on the slides, after a visible "DRAFT:" label.

The PDF is made with LibreOffice in headless mode, as a tagged PDF, so that the
alternative texts stay in the PDF.

Usage:
    python src/build_report.py              # public: report/project_work_draft.pptx and .pdf
    python src/build_report.py --private    # upload copy: report/private/ (not in git),
                                            # reads STUDENT_ID and STUDENT_EMAIL
"""

import argparse
import copy
import os
import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

from lxml import etree
from PIL import Image, ImageFont
from pptx import Presentation
from pptx.opc.constants import RELATIONSHIP_TYPE as RT

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = Path.home() / "Downloads" / "template-project-work-2026-27 (1).pptx"
CONTENT = ROOT / "docs" / "report_content.md"
FIGURES = ROOT / "report" / "figures" / "final"
REPO = "https://github.com/mosharif30/dataviz-avoidable-mortality"

NS_A = "http://schemas.openxmlformats.org/drawingml/2006/main"
NS_P = "http://schemas.openxmlformats.org/presentationml/2006/main"
NS_R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
NS = {"a": NS_A, "p": NS_P, "r": NS_R}


def A(tag):
    return "{%s}%s" % (NS_A, tag)


# Colours and sizes of the template
TEXT, HEAD, LINK, DRAFT_RED, TINT = "121C2A", "0F3D6E", "0F3D6E", "B3261E", "E7ECF2"
MIN_PT = 12
# From the template's text style to a more compact one, never under MIN_PT: (size, line
# spacing, space after). A section uses the first one that gives the fewest slides.
STYLES = [(13, 1.1, 6), (13, 1.05, 4), (12.5, 1.05, 4), (12, 1.05, 4), (12, 1.0, 3), (12, 0.98, 2)]
CHART_TITLE_PT = 22
CHART_BOTTOM = 7.25                 # chart slides: the Data line may end here (inches)
TABLE_MIN_PT = 10                   # Appendix A table: smaller text only if it then fits one slide
CHART_W = 8.3                       # chart width on a slide (inches): 62% of the 13.33-in slide
BODY_PT, HEAD_PT, CELL_PT = 13, 12, 12
EMU_IN = 914400

# Content area of a template slide (inches), from the template's boxes
X0, W0, TOP, BOTTOM, GAP = 0.50, 12.33, 1.95, 7.00, 0.15
INS_X, INS_Y = 0.16, 0.10           # box insets (lIns/rIns 146304, tIns/bIns 91440 EMU)
CELL_X, CELL_Y = 0.06, 0.03         # table cell margins (54864 / 27432 EMU)
BULLET_IN, NUM_IN = 0.17, 0.42      # marL of bullets (155448 EMU) and of numbered sub-items
FIT = 0.96                          # measure lines a little narrower than the box, as a margin

# Template slides (0-based) used for each section, in the template's order
SECTIONS = [
    ("Cover", 4), ("1 · Research questions", 5), ("2 · About the data", 6),
    ("3 · Sources and licences", 7), ("4 · Methodology", 8), ("5 · Findings", 9),
    ("6 · Visualisations and story", 10), ("7 · Answer and limits", 12), ("8 · Exercises", 13),
    ("9 · Licence of this work", 14), ("A · Generative AI Usage", 15),
]
TABLE_PROTO = 13                    # slide 14: the table whose cell style is copied
BOX_PROTO = (5, "Rectangle 7")      # slide 6: the white box whose style is copied
FRAME = {"Rectangle 1", "Rectangle 2", "TextBox 3", "TextBox 4", "TextBox 5", "TextBox 6"}
COL_WIDTHS = {  # inches, per table (sum 12.33)
    "Dataset": [2.45, 1.15, 5.45, 3.28],
    "Exercise": [3.00, 1.45, 5.30, 2.58],
    "#": [0.42, 1.25, 2.40, 2.70, 3.90, 1.66],
}


# ---------- fonts and text measurement ----------

def font_family():
    """Inter if it is installed (the template's font), else DejaVu Sans (the charts' font)."""
    out = subprocess.run(["fc-list", ":family=Inter"], capture_output=True, text=True).stdout
    return "Inter" if out.strip() else "DejaVu Sans"


class Fonts:
    def __init__(self, family):
        self.family = family
        self.files = {}
        for bold in (False, True):
            spec = family + (":weight=bold" if bold else ":weight=regular")
            self.files[bold] = subprocess.run(["fc-match", "-f", "%{file}", spec],
                                              capture_output=True, text=True).stdout
        self.f = {b: ImageFont.truetype(path, 1000) for b, path in self.files.items()}
        asc, desc = self.f[False].getmetrics()
        # LibreOffice draws DejaVu Sans lines about 3% taller than ascent + descent (measured
        # on a render); Inter lines at ascent + descent: 13 pt text with spacing 1.1 measured
        # 17.18 pt apart in the PDF (pdftotext -bbox-layout), this model gives 17.31 pt
        self.em_height = (asc + desc) / 1000 * (1.035 if family == "DejaVu Sans" else 1.0)

    def width(self, text, size, bold):  # points
        return self.f[bool(bold)].getlength(text.replace("\u200b", "")) * size / 1000

    def line(self, size, spacing):  # inches
        return size * self.em_height * spacing / 72


FONTS = None


# ---------- rich text ----------

TOKEN = re.compile(
    r"`(?P<code>[^`]+)`"
    r"|(?P<draft>\[(?P<dkind>TO WRITE BY STUDENT|TO FILL BY STUDENT):[^\]]*\])"
    r"|(?P<fill>TO FILL BY STUDENT)"
    r"|\*\*(?P<bold>.+?)\*\*"
    r"|\[(?P<ltext>[^\]]+)\]\((?P<lurl>https?://[^)\s]+)\)"
    r"|(?P<url>https?://[^\s)|>»]+)")
LEADS = re.compile(r"^(What it may mean|Answers|What to see|Limits|Data|Image):\s")


def inline(text, bold=False):
    """Markdown inline text -> list of (text, style) runs."""
    runs, pos = [], 0
    base = {"b": bold}
    for m in TOKEN.finditer(text):
        if m.start() > pos:
            runs.append((text[pos:m.start()], dict(base)))
        if m.group("draft"):
            label = "DRAFT: to be written" if m.group("dkind") == "TO WRITE BY STUDENT" else "DRAFT: to be filled"
            runs += [(label, {"b": True, "color": DRAFT_RED}), (" ", dict(base)),
                     (m.group("draft").replace("`", ""), {"b": bold, "i": True})]
        elif m.group("fill"):
            runs.append(("DRAFT: TO FILL BY STUDENT", {"b": True, "color": DRAFT_RED}))
        elif m.group("bold"):
            runs += inline(m.group("bold"), True)
        elif m.group("code"):
            runs.append((m.group("code"), dict(base)))
        elif m.group("ltext"):
            for t, st in inline(m.group("ltext"), bold):
                runs.append((t, dict(st, link=m.group("lurl"))))
        else:
            url = m.group("url")
            tail = ""
            while url[-1] in ".,;:":
                url, tail = url[:-1], url[-1] + tail
            runs.append((url, dict(base, link=url)))
            if tail:
                runs.append((tail, dict(base)))
        pos = m.end()
    if pos < len(text):
        runs.append((text[pos:], dict(base)))
    return [r for r in runs if r[0]]


def para_runs(text):
    """Inline runs, with a bold lead such as 'Answers:' or 'Limits:'."""
    m = LEADS.match(text)
    if m:
        return [(m.group(0).rstrip(), {"b": True}), (" ", {})] + inline(text[m.end():])
    return inline(text)


def words(runs):
    """Split runs into words: each word is a list of segments plus its trailing spaces."""
    out, cur = [], None
    for text, st in runs:
        for tok in re.findall(r"[^ \u200b]+|[ \u200b]+", text):
            if tok.strip(" \u200b") == "":
                if cur is None:
                    cur = {"segs": [], "space": []}
                cur["space"].append((tok, st))
            else:
                if cur is None or cur["space"]:
                    if cur is not None:
                        out.append(cur)
                    cur = {"segs": [], "space": []}
                cur["segs"].append((tok, st))
    if cur is not None:
        out.append(cur)
    return out


def wrap(runs, width_in, size):
    """Greedy line breaking, as the slide software does it. Returns lines of (text, style)."""
    width = width_in * 72 * FIT
    w = lambda segs: sum(FONTS.width(t, size, st.get("b")) for t, st in segs)
    lines, cur, cur_w = [], [], 0.0
    for word in words(runs):
        core = w(word["segs"])
        if cur and cur_w + core > width:
            lines.append(cur)
            cur, cur_w = [], 0.0
        if not cur and core > width:  # a word longer than the line (a URL): break it by characters
            chunk, chunk_w = [], 0.0
            for t, st in word["segs"]:
                for ch in t:
                    cw = FONTS.width(ch, size, st.get("b"))
                    if chunk and chunk_w + cw > width:
                        lines.append(chunk)
                        chunk, chunk_w = [], 0.0
                    chunk.append((ch, st))
                    chunk_w += cw
            cur, cur_w = chunk, chunk_w
        else:
            cur += word["segs"]
            cur_w += core
        cur += word["space"]
        cur_w += w(word["space"])
    if cur:
        lines.append(cur)
    return [merge(line) for line in lines] or [[]]


def merge(segs):
    out = []
    for t, st in segs:
        if out and out[-1][1] == st:
            out[-1] = (out[-1][0] + t, st)
        else:
            out.append((t, st))
    return out


@dataclass
class Para:
    runs: list
    kind: str = "p"          # p, head, bullet, cont (continues a bullet), num
    size: float = BODY_PT
    after: float = 6         # space after, pt
    spacing: float = 1.1
    color: str = TEXT

    def indent(self):
        return {"bullet": BULLET_IN, "cont": BULLET_IN, "num": NUM_IN}.get(self.kind, 0.0)

    def lines(self, width):
        return wrap(self.runs, width - self.indent(), self.size)

    def height(self, width):
        return len(self.lines(width)) * FONTS.line(self.size, self.spacing) + self.after / 72

    def split(self, width, avail):
        """Split so that the first part fits in avail inches; None if not even 2 lines fit."""
        lines = self.lines(width)
        k = int((avail - self.after / 72) // FONTS.line(self.size, self.spacing))
        if k < 2 or k >= len(lines):
            return None
        rest_kind = "cont" if self.kind == "bullet" else self.kind
        first = Para(merge(sum(lines[:k], [])), self.kind, self.size, self.after, self.spacing, self.color)
        rest = Para(merge(sum(lines[k:], [])), rest_kind, self.size, self.after, self.spacing, self.color)
        return first, rest


def heading(runs):
    return Para(runs, "head", HEAD_PT, 4, 1.1, HEAD)


@dataclass
class Box:
    head: list = None        # runs
    paras: list = field(default_factory=list)
    tint: bool = False

    def all_paras(self):
        return ([heading(self.head)] if self.head else []) + self.paras

    def height(self, width):
        return 2 * INS_Y + sum(p.height(width - 2 * INS_X) for p in self.all_paras())

    def has_list(self):
        return any(p.kind in ("bullet", "cont", "num") for p in self.paras)


@dataclass
class Table:
    rows: list               # list of rows, each a list of runs; row 0 is the header
    head: list = None        # runs of a heading line above the table
    size: float = CELL_PT    # text size in the cells


# ---------- markdown ----------

def sections():
    text = re.sub(r"<!--.*?-->", "", CONTENT.read_text(), flags=re.S)
    parts = re.split(r"^## ", text, flags=re.M)[1:]
    out = {}
    for part in parts:
        name, _, body = part.partition("\n")
        out[name.strip()] = [l for l in body.splitlines() if l.strip() != "---"]
    return out


def cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def blocks(lines):
    """Section lines -> list of Box and Table, following the markdown structure."""
    items, cur, blank, i = [], None, False, 0
    while i < len(lines):
        line = lines[i].rstrip()
        if not line.strip():
            blank, i = True, i + 1
            continue
        if line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                if not re.match(r"^\|[\s|:-]+\|$", lines[i].strip()):
                    rows.append([inline(c) for c in cells(lines[i])])
                i += 1
            n = len(rows[0])
            assert all(len(r) == n for r in rows), "table with uneven rows"
            table = Table(rows)
            if items and isinstance(items[-1], Box) and items[-1].head and not items[-1].paras:
                table.head = items.pop().head
            items.append(table)
            cur, blank = None, False
            continue
        m = re.match(r"^\*\*(.+?)\*\*(.*)$", line)
        if m:
            label, rest = m.group(1), m.group(2)
            if rest == "":
                cur = Box(inline(label, True))
            elif rest.startswith(" · "):
                cur = Box(inline(label, True), [Para(para_runs(rest[3:]))])
            elif label.endswith(":"):
                cur = Box(inline(label[:-1], True), [Para(para_runs(rest.strip()))])
            else:
                cur = Box(inline(line))
            items.append(cur)
        elif line.startswith("- "):
            if cur is None:
                cur = Box()
                items.append(cur)
            cur.paras.append(Para(para_runs(line[2:]), "bullet"))
        elif re.match(r"^\s+\d+\. ", line):
            cur.paras.append(Para(para_runs(line.strip()), "num", after=3))
        elif line.startswith("  "):
            cur.paras.append(Para(para_runs(line.strip()), "cont"))
        else:
            if cur is None or (blank and cur.has_list()):
                cur = Box()
                items.append(cur)
            cur.paras.append(Para(para_runs(line)))
        blank, i = False, i + 1
    return items


def alt_texts():
    text = (FIGURES / "alt_texts.md").read_text()
    return {int(n): t.strip() for n, t in
            re.findall(r"^## Chart (\d)\n.*?^\*\*Alternative text\.\*\* (.+?)$", text, flags=re.S | re.M)}


# ---------- slides ----------

def emu(inches):
    return int(round(inches * EMU_IN))


class Deck:
    def __init__(self, template):
        self.prs = Presentation(str(template))
        self.protos = list(self.prs.slides)
        self.n_template = len(self.protos)
        proto = self.protos[BOX_PROTO[0]]
        self.box_model = next(s._element for s in proto.shapes if s.name == BOX_PROTO[1])
        frame = next(s._element for s in self.protos[TABLE_PROTO].shapes if s.shape_type == 19)
        self.table_model = frame
        tcs = frame.findall(".//a:tc", NS)
        self.head_tc, self.body_tc = tcs[0], tcs[4]

    def frame(self, proto_i, label=None, title=None, keep=()):
        """A copy of a template slide with only its frame (header, number, label, title)."""
        proto = self.protos[proto_i]
        slide = self.prs.slides.add_slide(proto.slide_layout)
        bg = proto._element.cSld.find("p:bg", NS)
        if bg is not None:
            slide._element.cSld.insert(0, copy.deepcopy(bg))
        tree = slide.shapes._spTree
        for sh in proto.shapes:
            if sh.name in FRAME or sh.name in keep:
                tree.append(copy.deepcopy(sh._element))
        for sh in slide.shapes:
            if sh.name == "TextBox 5" and label:
                set_text(sh._element, label)
            if sh.name == "TextBox 6" and title:
                set_text(sh._element, title)
        return slide

    def shape(self, slide, name):
        return next(s for s in slide.shapes if s.name == name)

    def add_box(self, slide, box, x, y, w, h):
        el = copy.deepcopy(self.box_model)
        place(el, x, y, w, h)
        if box.tint:
            el.find("p:spPr/a:solidFill/a:srgbClr", NS).set("val", TINT)
        body = el.find("p:txBody", NS)
        for p in body.findall("a:p", NS):
            body.remove(p)
        for para in box.all_paras():
            body.append(para_el(para, slide))
        slide.shapes._spTree.append(el)

    def add_text(self, slide, paras, x, y, w, h):
        """A text box without border (like the template's text boxes)."""
        tb = slide.shapes.add_textbox(emu(x), emu(y), emu(w), emu(h))
        body = tb._element.find("p:txBody", NS)
        bp = body.find("a:bodyPr", NS)
        for k in ("lIns", "rIns", "tIns", "bIns"):
            bp.set(k, "0")
        bp.set("wrap", "square")
        for p in body.findall("a:p", NS):
            body.remove(p)
        for para in paras:
            body.append(para_el(para, slide))
        return tb

    def add_table(self, slide, rows, widths, x, y, heights, size=CELL_PT):
        el = copy.deepcopy(self.table_model)
        xfrm = el.find("p:xfrm", NS)
        xfrm.find("a:off", NS).set("x", str(emu(x)))
        xfrm.find("a:off", NS).set("y", str(emu(y)))
        xfrm.find("a:ext", NS).set("cx", str(sum(emu(w) for w in widths)))
        xfrm.find("a:ext", NS).set("cy", str(sum(emu(h) for h in heights)))
        tbl = el.find(".//a:tbl", NS)
        grid = tbl.find("a:tblGrid", NS)
        for g in list(grid):
            grid.remove(g)
        for w in widths:
            etree.SubElement(grid, A("gridCol"), w=str(emu(w)))
        for tr in tbl.findall("a:tr", NS):
            tbl.remove(tr)
        for r, (row, h) in enumerate(zip(rows, heights)):
            tr = etree.SubElement(tbl, A("tr"), h=str(emu(h)))
            for runs in row:
                tc = copy.deepcopy(self.head_tc if r == 0 else self.body_tc)  # row 0: header
                body = tc.find("a:txBody", NS)
                for p in body.findall("a:p", NS):
                    body.remove(p)
                body.append(para_el(Para(runs, "p", size, 0, 1.0), slide))
                tc.find("a:tcPr", NS).set("anchor", "ctr" if r == 0 else "t")
                tr.append(tc)
        el.find("p:nvGraphicFramePr/p:cNvPr", NS).set("name", "Table")
        slide.shapes._spTree.append(el)

    def add_picture(self, slide, path, alt, x, y, max_w, max_h, center=True):
        with Image.open(path) as im:
            aspect = im.width / im.height
        w = min(max_w, max_h * aspect)
        h = w / aspect
        if center:
            x, y = x + (max_w - w) / 2, y + (max_h - h) / 2
        pic = slide.shapes.add_picture(str(path), emu(x), emu(y), emu(w), emu(h))
        pic._element.nvPicPr.cNvPr.set("descr", alt)
        pic._element.nvPicPr.cNvPr.set("name", path.stem)
        return w, h

    def finish(self, family):
        """Delete the template's own slides, set the font, and keep every text at least 12 pt."""
        sld_ids = self.prs.slides._sldIdLst
        for sid in list(sld_ids)[:self.n_template]:
            self.prs.part.drop_rel(sid.rId)
            sld_ids.remove(sid)
        for slide in self.prs.slides:
            for n, el in enumerate(slide.shapes._spTree.iter("{%s}cNvPr" % NS_P), start=2):
                el.set("id", str(n))
            for el in slide._element.iter(A("latin")):
                el.set("typeface", family)
            for el in slide._element.iter(A("rPr"), A("endParaRPr"), A("defRPr")):
                in_table = any(a.tag == A("tbl") for a in el.iterancestors())
                floor = TABLE_MIN_PT if in_table else MIN_PT
                if el.get("sz") and int(el.get("sz")) < floor * 100:
                    el.set("sz", str(floor * 100))


def place(el, x, y, w, h):
    xfrm = el.find(".//a:xfrm", NS)
    xfrm.find("a:off", NS).set("x", str(emu(x)))
    xfrm.find("a:off", NS).set("y", str(emu(y)))
    xfrm.find("a:ext", NS).set("cx", str(emu(w)))
    xfrm.find("a:ext", NS).set("cy", str(emu(h)))


def set_text(el, text, size=None):
    """Replace the text of a template text box, keeping the style of its first run."""
    ps = el.findall(".//a:p", NS)
    for p in ps[1:]:
        p.getparent().remove(p)
    runs = ps[0].findall("a:r", NS)
    for r in runs[1:]:
        ps[0].remove(r)
    runs[0].find("a:t", NS).text = text
    if size:
        runs[0].find("a:rPr", NS).set("sz", str(int(size * 100)))


def para_el(para, slide):
    p = etree.Element(A("p"))
    ppr = etree.SubElement(p, A("pPr"), algn="l")
    ind = para.indent()
    if ind:
        hang = BULLET_IN if para.kind in ("bullet", "cont") else NUM_IN - BULLET_IN
        ppr.set("marL", str(emu(ind)))
        ppr.set("indent", str(-emu(hang)) if para.kind in ("bullet", "num") else "0")
    etree.SubElement(etree.SubElement(ppr, A("lnSpc")), A("spcPct"), val=str(int(para.spacing * 100000)))
    etree.SubElement(etree.SubElement(ppr, A("spcAft")), A("spcPts"), val=str(int(para.after * 100)))
    if para.kind == "bullet":
        etree.SubElement(etree.SubElement(ppr, A("buClr")), A("srgbClr"), val=HEAD)
        etree.SubElement(ppr, A("buSzPct"), val="100000")
        etree.SubElement(ppr, A("buFont"), typeface="Arial")
        etree.SubElement(ppr, A("buChar"), char="\u25aa")
    else:
        etree.SubElement(ppr, A("buNone"))
    for text, st in para.runs:
        r = etree.SubElement(p, A("r"))
        rpr = etree.SubElement(r, A("rPr"), lang="en-GB", sz=str(int(round(para.size * 100))),
                               b="1" if st.get("b") else "0", i="1" if st.get("i") else "0", dirty="0")
        if st.get("link"):
            rpr.set("u", "sng")
        colour = st.get("color") or (LINK if st.get("link") else para.color)
        etree.SubElement(etree.SubElement(rpr, A("solidFill")), A("srgbClr"), val=colour)
        etree.SubElement(rpr, A("latin"), typeface="Inter")
        if st.get("link"):
            rid = slide.part.relate_to(st["link"], RT.HYPERLINK, is_external=True)
            etree.SubElement(rpr, A("hlinkClick")).set("{%s}id" % NS_R, rid)
        etree.SubElement(r, A("t")).text = text
    if not para.runs:
        etree.SubElement(p, A("endParaRPr"), lang="en-GB", sz=str(int(para.size * 100)))
    return p


# ---------- flowing a section over slides ----------

class DryDeck:
    """Stands in for a Deck when only the number of slides is needed."""
    def __init__(self, deck):
        self.protos, self.shape = deck.protos, deck.shape

    def add_box(self, *args):
        pass

    add_text = add_table = add_box


def restyled(items, style):
    """A copy of the boxes with another text size and spacing (body text only)."""
    size, spacing, after = style
    items = copy.deepcopy(items)
    for item in items:
        for p in (item.paras if isinstance(item, Box) else []):
            if p.size == BODY_PT:
                p.size, p.spacing, p.after = size, spacing, min(p.after, after)
    return items


def fill(flow, items, new_before=None):
    """Put the items on slides; new_before: the item that starts a new slide in any case."""
    for i, item in enumerate(items):
        if i == new_before:
            flow.new()
        flow.add(item)
    return flow


def fewest_slides(deck, proto_i, items):
    """The first style with the fewest slides, and the item (or None) before which a new slide
    leaves the emptiest slide of the section as full as possible, with the same number of slides."""
    counts = [len(fill(Flow(deck, proto_i, dry=True), restyled(items, s)).slides) for s in STYLES]
    items = restyled(items, STYLES[counts.index(min(counts))])
    best, best_low = None, None
    for k in [None] + list(range(1, len(items))):
        flow = fill(Flow(deck, proto_i, dry=True), items, k)
        low = min(flow.ends + [flow.y])
        if len(flow.slides) == min(counts) and (best_low is None or low > best_low + 0.2):
            best, best_low = k, low
    return items, best


class Flow:
    def __init__(self, deck, proto_i, dry=False):
        """dry: only count the slides, draw nothing."""
        self.dry, self.proto_i = dry, proto_i
        self.deck = DryDeck(deck) if dry else deck
        proto = deck.protos[proto_i]
        self.label = deck.shape(proto, "TextBox 5").text_frame.text
        self.slides, self.y, self.ends = [], TOP, []
        self.new()

    def new(self):
        if self.slides:
            self.ends.append(self.y)
        if self.dry:
            self.slide = None
            self.slides.append(None)
            self.y = TOP
            return
        label = self.label + (" · continued" if self.slides else "")
        self.slide = self.deck.frame(self.proto_i, label)
        self.slides.append(self.slide)
        self.y = TOP

    def add(self, item):
        if isinstance(item, Table):
            self.add_table(item)
        else:
            self.add_box(item)

    def add_box(self, box):
        h = box.height(W0)
        if self.y + h <= BOTTOM:
            self.deck.add_box(self.slide, box, X0, self.y, W0, h)
            self.y += h + GAP
            return
        if h <= BOTTOM - TOP and self.y > TOP:
            self.new()
            return self.add_box(box)
        first, rest = split_box(box, BOTTOM - self.y)
        if first is None:
            if self.y == TOP:
                raise RuntimeError("a box cannot be split to fit a slide")
            self.new()
            return self.add_box(box)
        self.deck.add_box(self.slide, first, X0, self.y, W0, first.height(W0))
        self.new()
        self.add_box(rest)

    def add_table(self, table):
        widths = COL_WIDTHS[plain(table.rows[0][0])]
        assert abs(sum(widths) - W0) < 0.01 and len(widths) == len(table.rows[0])
        header, body = table.rows[0], [r for r in table.rows[1:]]
        head_h = 0.0
        if table.head:
            head_h = FONTS.line(HEAD_PT, 1.1) * len(wrap(table.head, W0, HEAD_PT)) + 0.08
        hh = row_height(header, widths, table.size)
        first = True
        while body:
            top = self.y + (head_h if first else 0)
            if top + hh + min(row_height(body[0], widths, table.size), 1.0) > BOTTOM:
                if self.y == TOP:
                    raise RuntimeError("table does not fit")
                self.new()
                continue
            if first and table.head:
                self.deck.add_text(self.slide, [heading(table.head)], X0, self.y, W0, head_h)
            rows, heights, y = [header], [hh], top + hh
            while body:
                rh = row_height(body[0], widths, table.size)
                if y + rh <= BOTTOM:
                    rows.append(body.pop(0))
                    heights.append(rh)
                    y += rh
                    continue
                part, rest = split_row(body[0], widths, BOTTOM - y, table.size)
                if part is not None:
                    rows.append(part)
                    heights.append(row_height(part, widths, table.size))
                    body[0] = rest
                break
            self.deck.add_table(self.slide, rows, widths, X0, top, heights, table.size)
            self.y = top + sum(heights) + GAP
            first = False
            if body:
                self.new()


def fit_one_slide(items):
    """Appendix A: the largest text size (12 to 10 pt) with which the table and the
    boxes fit on one slide; 12 pt (and a second slide) if none does."""
    table = next(i for i in items if isinstance(i, Table))
    widths = COL_WIDTHS[plain(table.rows[0][0])]
    boxes = sum(i.height(W0) + GAP for i in items if isinstance(i, Box))
    for size in (12, 11, 10.5, 10):
        h = sum(row_height(r, widths, size) for r in table.rows) + GAP + boxes
        if TOP + h <= BOTTOM:
            table.size = size
            return
    table.size = CELL_PT


def plain(runs):
    return "".join(t for t, _ in runs)


def row_height(row, widths, size=CELL_PT):
    return max(len(wrap(runs, w - 2 * CELL_X, size)) for runs, w in zip(row, widths)) \
        * FONTS.line(size, 1.0) + 2 * CELL_Y + 0.05


def split_row(row, widths, avail, size=CELL_PT):
    """Split a table row by lines; the rest goes on the next slide, its first cell marked."""
    k = int((avail - 2 * CELL_Y - 0.05) // FONTS.line(size, 1.0))
    if k < 3:
        return None, None
    part, rest = [], []
    for c, (runs, w) in enumerate(zip(row, widths)):
        lines = wrap(runs, w - 2 * CELL_X, size)
        part.append(merge(sum(lines[:k], [])))
        rest.append(merge(sum(lines[k:], [])))
    rest[0] = [(plain(row[0]), {})]
    rest[1] = [("(continued) ", {"i": True})] + rest[1]
    return part, rest


def split_box(box, avail, box_w=W0):
    width = box_w - 2 * INS_X
    head_paras = [heading(box.head)] if box.head else []
    used = 2 * INS_Y + sum(p.height(width) for p in head_paras)
    taken = []
    for n, para in enumerate(box.paras):
        h = para.height(width)
        if used + h <= avail:
            taken.append(para)
            used += h
            continue
        parts = para.split(width, avail - used)
        if parts:
            taken.append(parts[0])
            rest = [parts[1]] + box.paras[n + 1:]
        else:
            rest = box.paras[n:]
        break
    else:
        return box, None
    if not taken:
        return None, None
    cont_head = (box.head + [(" (continued)", {"b": True})]) if box.head else None
    return Box(box.head, taken, box.tint), Box(cont_head, rest, box.tint)


# ---------- the sections ----------

def cover(deck, lines, alts, private):
    slide = deck.frame(4, keep={"TextBox 7", "TextBox 8", "TextBox 9", "TextBox 10"})
    title = next(re.match(r"^\*\*Title:\*\* (.+)$", l).group(1) for l in lines if l.startswith("**Title:**"))
    subtitle = next(re.match(r"^\*\*Subtitle:\*\* (.+)$", l).group(1) for l in lines if l.startswith("**Subtitle:**"))
    details = [l[2:] for l in lines if l.startswith("- ")]
    # title: as large as fits the template's box (34 pt at most)
    box = deck.shape(slide, "TextBox 8")
    size = next(s for s in range(34, MIN_PT - 1, -1)
                if len(wrap(inline(title, True), box.width / EMU_IN, s)) * FONTS.line(s, 1.0) <= box.height / EMU_IN)
    set_text(box._element, title, size)
    set_text(deck.shape(slide, "TextBox 9")._element, subtitle)
    body = deck.shape(slide, "TextBox 10")._element.find("p:txBody", NS)
    for p in body.findall("a:p", NS):
        body.remove(p)
    for d in details:
        label, _, value = d.partition(": ")
        if private and label == "Student ID":
            value = private["id"]
        if private and label == "E-mail address":
            value = private["email"]
        runs = [(label + ":", {"b": True}), (" ", {})] + inline(value)
        body.append(para_el(Para(runs, "p", 14, 5, 1.1), slide))
    # the cover image, in the template's image box; it may use the room of the pink box below it
    shapes = deck.protos[4].shapes
    ib = next(s for s in shapes if s.name == "Rectangle 5")
    path = next(FIGURES / m for m in re.findall(r"`report/figures/final/(chart\d\.png)`", "\n".join(lines)))
    img_h = min(ib.height / EMU_IN, BOTTOM - ib.top / EMU_IN)
    deck.add_picture(slide, path, alts[int(path.stem[-1])], ib.left / EMU_IN, ib.top / EMU_IN,
                     ib.width / EMU_IN, img_h)
    return [slide]


def charts(deck, lines, alts):
    """One slide per chart: the title, the chart CHART_W wide on the left, the
    Data/licence/tool line under it, and the whole text next to it."""
    text = "\n".join(lines)
    intro, *parts = re.split(r"^### Chart \d+\s*$", text, flags=re.M)
    intro = [l for l in intro.splitlines() if l.strip()]
    slides = []
    for n, part in enumerate(parts, 1):
        ls = [l for l in part.splitlines() if l.strip()]
        title = re.match(r"^\*\*(.+)\*\*$", ls[0]).group(1)
        image = FIGURES / re.search(r"`report/figures/final/(chart\d\.png)`", part).group(1)
        get = lambda lead: next(l for l in ls if l.startswith(lead + ":"))  # noqa: E731
        slide = deck.frame(10, "Section 6 · Chart %d" % n)
        tbox = deck.shape(slide, "TextBox 6")
        size = CHART_TITLE_PT
        while len(wrap(inline(title, True), tbox.width / EMU_IN, size)) > 2:
            size -= 1
        title_h = len(wrap(inline(title, True), tbox.width / EMU_IN, size)) * FONTS.line(size, 1.0)
        set_text(tbox._element, title, size)
        tbox.height = emu(title_h)
        top = tbox.top / EMU_IN + title_h + 0.08
        data = Para(para_runs(get("Data")), "p", MIN_PT, 0, 1.0)
        data_h = data.height(CHART_W)
        w, h = deck.add_picture(slide, image, alts[n], X0, top, CHART_W, CHART_BOTTOM - top - data_h - 0.05,
                                center=False)
        assert w >= 0.6 * deck.prs.slide_width / EMU_IN, "chart %d narrower than 60%% of the slide" % n
        deck.add_text(slide, [data], X0, top + h + 0.05, CHART_W, data_h)
        right_x = X0 + w + 0.2
        bw = X0 + W0 - right_x
        paras = ([Para(para_runs(l)) for l in intro] if n == 1 else []) + \
                [Para(para_runs(get(k))) for k in ("Answers", "What to see", "Limits")]
        for style in STYLES:
            box = restyled([Box(None, paras)], style)[0]
            if top + box.height(bw) <= CHART_BOTTOM:
                break
        else:
            raise RuntimeError("chart %d: the text does not fit next to the chart" % n)
        deck.add_box(slide, box, right_x, top, bw, box.height(bw))
        slides.append(slide)
    return slides


def build(template, out_dir, name, private=None):
    global FONTS
    family = font_family()
    FONTS = Fonts(family)
    print("font:", family, "(Inter is installed)" if family == "Inter" else "(Inter is not installed: DejaVu Sans used)")
    deck = Deck(template)
    md = sections()
    names = [n for n in md if n != "Places still to write or fill in the repository"]
    assert names == [s for s, _ in SECTIONS], "sections differ from the template order: %s" % names
    alts = alt_texts()
    pages = []
    for sec, proto_i in SECTIONS:
        header = deck.shape(deck.protos[proto_i], "TextBox 3").text_frame.text
        assert header.endswith(sec), (header, sec)
        if sec == "Cover":
            slides = cover(deck, md[sec], alts, private)
        elif sec.startswith("6 "):
            slides = charts(deck, md[sec], alts)
        else:
            items = blocks(md[sec])
            if sec.startswith("9 "):
                items[0].tint = True
                for p in items[0].paras:
                    p.size = 14
            if sec.startswith("A "):
                fit_one_slide(items)
            items, new_before = fewest_slides(deck, proto_i, items)
            flow = fill(Flow(deck, proto_i), items, new_before)
            slides = flow.slides
        pages.append((sec, len(slides)))
    deck.finish(family)
    title = next(m.group(1) for l in md["Cover"] for m in [re.match(r"^\*\*Title:\*\* (.+)$", l)] if m)
    author = next(l.split(": ", 1)[1] for l in md["Cover"] if l.startswith("- Student name: "))
    props = deck.prs.core_properties  # LibreOffice copies these into the PDF
    props.title, props.author, props.last_modified_by = title, author, author
    out_dir.mkdir(parents=True, exist_ok=True)
    pptx = out_dir / (name + ".pptx")
    deck.prs.save(str(pptx))
    total = sum(n for _, n in pages)
    for sec, n in pages:
        print("  %-30s %d slide%s" % (sec, n, "" if n == 1 else "s"))
    print("slides:", total, "->", pptx.relative_to(ROOT))
    pdf = to_pdf(pptx, out_dir)
    print("pdf ->", pdf.relative_to(ROOT))


def to_pdf(pptx, out_dir):
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice:
        sys.exit("LibreOffice (soffice) is needed to make the PDF")
    fmt = 'pdf:impress_pdf_Export:{"UseTaggedPDF":{"type":"boolean","value":"true"},' \
          '"ExportNotes":{"type":"boolean","value":"false"}}'
    with tempfile.TemporaryDirectory() as profile:
        subprocess.run([soffice, "-env:UserInstallation=" + Path(profile).as_uri(), "--headless",
                        "--convert-to", fmt, "--outdir", str(out_dir), str(pptx)],
                       check=True, capture_output=True, timeout=600)
    return out_dir / (pptx.stem + ".pdf")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--private", action="store_true",
                    help="upload copy with Student ID and e-mail (STUDENT_ID, STUDENT_EMAIL) in report/private/")
    ap.add_argument("--template", type=Path, default=TEMPLATE, help="course template (default: %(default)s)")
    args = ap.parse_args()
    if not args.template.exists():
        sys.exit("course template not found: %s (see README, 'Report')" % args.template)
    if args.private:
        sid, email = os.environ.get("STUDENT_ID"), os.environ.get("STUDENT_EMAIL")
        if not sid or not email:
            sys.exit("set STUDENT_ID and STUDENT_EMAIL for --private")
        build(args.template, ROOT / "report" / "private", "project_work", {"id": sid, "email": email})
    else:
        build(args.template, ROOT / "report", "project_work_draft")


if __name__ == "__main__":
    main()
