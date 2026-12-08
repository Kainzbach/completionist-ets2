# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Was ist neu: Punkte je Version, für Spieler geschrieben (das technische Protokoll steht in CHANGELOG.md)."""
from texte import texte as tx

# Fuer Spieler geschrieben (nicht technisch), neueste Version zuerst. Das technische Protokoll steht in CHANGELOG.md.
NEUIGKEITEN = [
    ("0.1.0", [
        ("Erste öffentliche Beta. Danke fürs Ausprobieren!", "First public beta. Thanks for trying it out!"),
        ("Fehler oder Ideen? Knopf „Problem melden“ oben rechts.",
         "Bugs or ideas? Use the “Report a problem” button at the top right."),
    ]),
]


def neuigkeiten(seit=None, bis=None):
    """[(version, [Text, ...])] in der aktuellen Sprache, neueste zuerst; nur Versionen > seit und <= bis."""
    import re as _re

    def tup(v):
        return tuple(int(x) for x in _re.findall(r"\d+", v or "0")[:4])
    erg = []
    for v, punkte in NEUIGKEITEN:
        if seit is not None and tup(v) <= tup(seit):
            continue
        if bis is not None and tup(v) > tup(bis):
            continue
        erg.append((v, [p[1] if tx.SPRACHE == "en" else p[0] for p in punkte]))
    return erg
