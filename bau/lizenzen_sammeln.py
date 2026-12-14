# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Sammelt beim Bauen die Lizenztexte aller Teile, die in Completionist.exe stecken, in eine Datei
THIRD-PARTY-NOTICES.txt (die Lizenzen von Python, Tcl/Tk, Pillow, pycryptodome, pystray, six und dem
PyInstaller-Bootloader verlangen, dass ihre Hinweise mitgeliefert werden).

Aufruf:  python bau/lizenzen_sammeln.py <Programmordner>
Fehlt ein Lizenztext, bricht der Bau ab (lieber kein Release als eines ohne die Hinweise)."""
import glob, importlib.metadata as md, os, sys

PAKETE = [  # (Paket, Anzeige, Lizenz)
    ("pycryptodome", "pycryptodome", "BSD-2-Clause / Public Domain"),
    ("pillow", "Pillow", "MIT-CMU (HPND)"),
    ("pystray", "pystray", "LGPL-3.0"),
    ("six", "six", "MIT"),
    ("pyinstaller", "PyInstaller-Bootloader", "GPL-2.0 mit Ausnahme fuer den Bootloader"),
]
LIZENZ_NAMEN = ("license", "licence", "copying", "notice")


def paket_lizenz(paket):
    dist = md.distribution(paket)
    texte = []
    for f in dist.files or []:
        name = os.path.basename(str(f)).lower()
        if ".dist-info" in str(f) and name.startswith(LIZENZ_NAMEN):
            with open(dist.locate_file(f), encoding="utf-8", errors="replace") as fh:
                texte.append(fh.read().strip())
    if not texte:
        raise SystemExit("Lizenztext fehlt: %s" % paket)
    return dist.version, "\n\n".join(texte)


def python_lizenz():
    for p in (os.path.join(sys.base_prefix, "LICENSE.txt"), os.path.join(sys.base_prefix, "LICENSE")):
        if os.path.isfile(p):
            with open(p, encoding="utf-8", errors="replace") as fh:
                return fh.read().strip()
    raise SystemExit("Lizenztext fehlt: Python (%s)" % sys.base_prefix)


def tcl_tk_lizenzen(programm, python_text):
    """Lizenzen von Tcl/Tk. Die Windows-Fassung von Python fuehrt sie in ihrer LICENSE.txt bereits mit auf
    ("Additional Conditions for this Windows binary build"); dann genuegt das."""
    erg = []
    for teil in ("tcl", "tk"):
        treffer = sorted(glob.glob(os.path.join(programm, "**", "license.terms"), recursive=True)
                         + glob.glob(os.path.join(sys.base_prefix, "tcl", "**", "license.terms"), recursive=True))
        treffer = [t for t in treffer if teil in t.replace("\\", "/").lower().split("/")[-2]] or treffer[:0]
        if treffer:
            with open(treffer[0], encoding="utf-8", errors="replace") as fh:
                erg.append((teil.capitalize(), fh.read().strip()))
    if len(erg) < 2 and "tcl" not in python_text.lower():
        raise SystemExit("Lizenztext fehlt: Tcl/Tk")
    return erg


def main(programm):
    py = python_lizenz()
    teile = [("Python %s" % sys.version.split()[0], "PSF-2.0, mit den Lizenzen der Windows-Fassung", py)]
    teile += [(n, "Tcl/Tk-Lizenz", t) for n, t in tcl_tk_lizenzen(programm, py)]
    for paket, anzeige, art in PAKETE:
        version, text = paket_lizenz(paket)
        teile.append(("%s %s" % (anzeige, version), art, text))
    kopf = ("Completionist fuer ETS2 enthaelt die folgenden Programme und Bibliotheken anderer Autoren.\n"
            "Completionist selbst steht unter der GPL-3.0 (siehe LICENSE).\n"
            "Completionist for ETS2 contains the following programs and libraries by other authors.\n"
            "Completionist itself is licensed under the GPL-3.0 (see LICENSE).\n")
    zeilen = [kopf]
    for name, art, text in teile:
        zeilen += ["", "=" * 78, "%s  (%s)" % (name, art), "=" * 78, "", text]
    ziel = os.path.join(programm, "THIRD-PARTY-NOTICES.txt")
    with open(ziel, "w", encoding="utf-8") as fh:
        fh.write("\n".join(zeilen) + "\n")
    print("geschrieben: %s (%d Teile)" % (ziel, len(teile)))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else ".")
