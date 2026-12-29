"""List the third-party software and font used by the project, with versions and licences.

Libraries: the packages pinned in requirements.txt, with the version installed in the
virtual environment and the licence their own package metadata declares. Font: the
family set in src/charts.py, and the licence file that matplotlib ships with it.
The output (logs/third_party_licences.txt) is the source of "Other materials" in the
report (section 3).

Usage:
    python src/third_party_licences.py
"""

import os
import platform
import shutil
import subprocess
from importlib.metadata import metadata, version
from pathlib import Path

import matplotlib
from matplotlib import font_manager

ROOT = Path(__file__).resolve().parents[1]


def licence(meta):
    """The licence a package declares: SPDX expression, short License field, or classifier."""
    if meta.get("License-Expression"):
        return meta["License-Expression"]
    text = (meta.get("License") or "").strip()
    if text and len(text) < 40 and "\n" not in text:
        return text
    classifiers = [c.split(" :: ")[-1] for c in meta.get_all("Classifier") or [] if c.startswith("License")]
    if classifiers:
        return "; ".join(classifiers) + (" (License field: %s)" % text.splitlines()[0] if text else "")
    return text.splitlines()[0] if text else "not stated in the package metadata"


def main():
    print("Python %s" % platform.python_version())
    print("\nLibraries (requirements.txt; installed version; licence from the package metadata)")
    for line in (ROOT / "requirements.txt").read_text().split():
        name = line.split("==")[0]
        meta = metadata(name)
        print("  %-18s %-14s %s" % (meta["Name"], version(name), licence(meta)))

    print("\nPrograms (not Python packages; first line of --version; licences are stated in the report)")
    for command in ("soffice", "pandoc", "google-chrome"):
        path = shutil.which(command)
        out = subprocess.run([path, "--version"], capture_output=True, text=True).stdout if path else ""
        print("  %-18s %s" % (command, out.strip().splitlines()[0] if out.strip() else "not found"))

    charts = (ROOT / "src" / "charts.py").read_text()
    family = charts.split('FONT = "')[1].split('"')[0]
    bundled = Path(font_manager.findfont(family))
    lic = Path(matplotlib.get_data_path()) / "fonts" / "ttf" / "LICENSE_DEJAVU"
    print("\nFont")
    print("  Family set in src/charts.py: %s" % family)
    print("  matplotlib draws it from the copy it ships: mpl-data/fonts/ttf/%s" % bundled.name)
    print("  Licence file shipped with it: mpl-data/fonts/ttf/%s; its first lines:" % lic.name)
    for text in [t for t in lic.read_text().splitlines() if t.strip()][:6]:
        print("    | %s" % text)
    system = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    print("  Installed on the system (used by vl-convert for the Altair charts, Assumption): %s"
          % ("yes, " + system if os.path.exists(system) else "not found at " + system))


if __name__ == "__main__":
    main()
