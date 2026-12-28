"""Convert an exercise from Markdown to PDF (Exercise 5 has to be handed in as a PDF).

pandoc turns the Markdown into HTML and Google Chrome (or Chromium) prints it as an A4 PDF.
Relative links become full GitHub links, so that they open from the PDF. Places marked
[TO WRITE BY STUDENT] are shown in red. The PDF is written next to the Markdown file.

Usage:
    python src/build_exercise_pdf.py [exercises/05-quality-comparison.md]
"""

import argparse
import posixpath
import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/mosharif30/dataviz-avoidable-mortality/blob/main/"
CSS = """
@page { size: A4; margin: 18mm 17mm 18mm 17mm;
        @bottom-center { content: counter(page) " / " counter(pages); font: 9pt Inter, sans-serif; color: #595959; } }
body { font: 10.5pt/1.45 Inter, "DejaVu Sans", sans-serif; color: #121C2A; margin: 0; max-width: none; padding: 0; }
h1 { font-size: 18pt; line-height: 1.25; color: #0F3D6E; margin: 0 0 6pt; }
h2 { font-size: 13.5pt; color: #0F3D6E; margin: 16pt 0 5pt; break-after: avoid; }
h3 { font-size: 11.5pt; margin: 12pt 0 4pt; break-after: avoid; }
p, ul, ol { margin: 0 0 7pt; } li { margin-bottom: 3pt; } ul, ol { padding-left: 16pt; }
a { color: #0F3D6E; overflow-wrap: anywhere; }
code { font: 9.5pt "DejaVu Sans Mono", monospace; }
table { border-collapse: collapse; width: 100%; font-size: 9.5pt; line-height: 1.35; margin: 6pt 0 10pt; }
th, td { border: 0.7pt solid #B5C0CC; padding: 4pt 6pt; text-align: left; vertical-align: top; }
th { background: #E7ECF2; } tr { break-inside: avoid; } thead { display: table-header-group; }
th:first-child, td:first-child { width: 22%; font-weight: 600; }
.open { color: #B3261E; font-weight: 700; }
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("markdown", nargs="?", type=Path, default=ROOT / "exercises" / "05-quality-comparison.md")
    source = ap.parse_args().markdown.resolve()
    pandoc = shutil.which("pandoc")
    chrome = next(filter(None, map(shutil.which, ("google-chrome", "chromium", "chromium-browser"))), None)
    if not pandoc or not chrome:
        raise SystemExit("needs pandoc and Google Chrome or Chromium")
    text = source.read_text()
    title = re.search(r"^# (.+)$", text, re.M).group(1)
    folder = source.parent.relative_to(ROOT).as_posix()
    text = re.sub(r"\]\((?!https?://|#|mailto:)([^)]+)\)",
                  lambda m: "](%s%s)" % (REPO, posixpath.normpath(posixpath.join(folder, m.group(1)))), text)
    body = subprocess.run([pandoc, "-f", "gfm", "-t", "html"], input=text, text=True, capture_output=True, check=True).stdout
    body = re.sub(r"\[TO (?:WRITE|FILL) BY STUDENT[^\]]*\]", lambda m: '<span class="open">%s</span>' % m.group(0), body)
    out = source.with_suffix(".pdf")
    with tempfile.TemporaryDirectory() as tmp:
        page = Path(tmp) / "page.html"
        page.write_text('<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>%s</title><style>%s</style></head>'
                        "<body>%s</body></html>" % (title, CSS, body))
        subprocess.run([chrome, "--headless", "--disable-gpu", "--no-first-run", "--user-data-dir=%s/profile" % tmp,
                        "--no-pdf-header-footer", "--print-to-pdf=%s" % out, page.as_uri()],
                       check=True, capture_output=True, timeout=60)
    print("wrote %s: %d pages, %d bytes" % (out.relative_to(ROOT), len(PdfReader(str(out)).pages), out.stat().st_size))


if __name__ == "__main__":
    main()
