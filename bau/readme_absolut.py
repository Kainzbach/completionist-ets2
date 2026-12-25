# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Legt README.md und README.de.md in den Programmordner, mit absoluten GitHub-Links.

Im Programmordner fehlen docs/, CHANGELOG.md usw.; relative Links würden dort ins Leere zeigen.
Aufruf im Bau:  python bau/readme_absolut.py dist\\Completionist
"""
import os, re, sys

REPO = "https://github.com/Kainzbach/completionist-ets2"
LINK = re.compile(r"(!?)\[([^\]]*)\]\(([^)\s]+)\)")


def absolut(ziel, bild=False):
    if re.match(r"^[a-z][a-z0-9+.-]*:", ziel, re.I) or ziel.startswith("#"):
        return ziel                                   # schon absolut (https:, mailto:) oder Sprung auf der Seite
    if ziel.startswith("../../"):                     # GitHub-Seiten des Repos (releases, issues)
        return REPO + "/" + ziel[len("../../"):]
    pfad = ziel.lstrip("./")
    return "%s/%s/main/%s" % (REPO, "raw" if bild else "blob", pfad)


def umschreiben(text):
    return LINK.sub(lambda m: "%s[%s](%s)" % (m.group(1), m.group(2), absolut(m.group(3), bool(m.group(1)))), text)


def main(ziel_ordner):
    wurzel = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for name in ("README.md", "README.de.md"):
        with open(os.path.join(wurzel, name), encoding="utf-8") as fh:
            text = umschreiben(fh.read())
        with open(os.path.join(ziel_ordner, name), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        print("geschrieben:", os.path.join(ziel_ordner, name))


if __name__ == "__main__":
    main(sys.argv[1])
