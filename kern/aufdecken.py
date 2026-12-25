# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Aufdecken: besuchte Städte und komplette Länder im Spielstand-Text als entdeckt eintragen."""
import re

from kern.regeln import Fortschritt, land_fehlt
from spiel.spielstand import firmen_aufdecken


def bearbeite(text, ansicht, album, regeln, f=None):
    """Regeln anwenden. f: schon ausgewerteter Fortschritt dieses Textes (spart das zweite Lesen). Ergebnis: (neuer Text oder None, aufgedeckte Staedte, komplette Laender, Firmen)."""
    f = f or Fortschritt(text, album)
    zeilenende = "\r\n" if "\r\n" in text[:2000] else "\n"
    entdeckt = set(f.entdeckt)
    neu, staedte_auf, laender_auf, firmen_staedte = [], [], [], []
    for s in sorted(f.besucht):
        objs = ansicht["staedte"].get(s)
        if objs is None:
            continue
        n = 0
        for o in objs:
            if o not in entdeckt:
                entdeckt.add(o)
                neu.append(o)
                n += 1
        firmen_staedte.append(s)
        if n:
            staedte_auf.append(s)
    for land, ld in sorted(ansicht["laender"].items()):
        if not any(s in f.besucht for s in ld["staedte"]) or land_fehlt(ld, f, regeln):
            continue
        n = 0
        # Saum: Grenzstücke der Nachbarn; Verdacht: wohl falsch eingeordnete Straßen (teilen Knoten mit Straßen)
        for o in list(ld["alle"]) + list(ld.get("saum", [])) + list(ld.get("verdacht", [])):
            if o not in entdeckt:
                entdeckt.add(o)
                neu.append(o)
                n += 1
        firmen_staedte += ld["staedte"]
        if n:
            laender_auf.append(land)
    text_neu, n_firmen = firmen_aufdecken(text, firmen_staedte)
    if not neu and not n_firmen:
        return None, [], [], 0
    if neu:
        zaehler = re.search(r"^(\s*)discovered_items:\s*(\d+)", text_neu, re.M)
        if not zaehler or int(zaehler.group(2)) != len(f.entdeckt_l):
            raise ValueError("Liste der entdeckten Objekte nicht sicher lesbar")
        letzte = list(re.finditer(r"^(\s*)discovered_items\[\d+\]:\s*\d+(\r?\n)", text_neu, re.M))
        if letzte:
            einzug, stelle = letzte[-1].group(1), letzte[-1].end()
        else:
            einzug, stelle = zaehler.group(1) + " ", text_neu.index("\n", zaehler.end()) + 1
        block = "".join("%sdiscovered_items[%d]: %d%s" % (einzug, len(f.entdeckt_l) + i, v, zeilenende)
                        for i, v in enumerate(neu))
        text_neu = text_neu[:stelle] + block + text_neu[stelle:]
        text_neu = text_neu.replace(zaehler.group(0), "%sdiscovered_items: %d" % (
            zaehler.group(1), len(f.entdeckt_l) + len(neu)), 1)
    return text_neu, staedte_auf, laender_auf, n_firmen
