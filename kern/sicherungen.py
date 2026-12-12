# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Sicherungen der Spielstände (die letzten 10 je Speicherplatz)."""
import json, os, shutil, time

from system.pfade import json_lesen


class Sicherungen:
    def __init__(self, ordner, behalten=20):
        self.ordner = ordner
        self.behalten = behalten

    def _dir(self, schluessel):
        d = os.path.join(self.ordner, schluessel.replace("/", "__"))
        os.makedirs(d, exist_ok=True)
        return d

    def anlegen(self, schluessel, game_sii, beschreibung, schonen=None):
        d = self._dir(schluessel)
        stempel = time.strftime("%Y%m%d-%H%M%S")
        # gleiche Sekunde: fortlaufend nummerieren, immer höher als die vorhandenen (nie eine Lücke füllen,
        # sonst wäre die neue Sicherung die "älteste" und würde gleich wieder gelöscht)
        schon = [_reihenfolge(("", f, None))[2] for f in os.listdir(d)
                 if f.endswith(".sii") and (f == stempel + ".sii" or f.startswith(stempel + "-"))]
        ziel = os.path.join(d, stempel + (".sii" if not schon else "-%d.sii" % (max(schon) + 1)))
        shutil.copy2(game_sii, ziel)
        with open(ziel[:-4] + ".json", "w", encoding="utf-8") as fh:
            json.dump({"zeit": time.strftime("%Y-%m-%d %H:%M:%S"), **beschreibung}, fh, ensure_ascii=False)
        alle = self.liste(schluessel)
        for _, pfad, _ in alle[self.behalten:]:
            if schonen and os.path.normcase(os.path.abspath(pfad)) == os.path.normcase(os.path.abspath(schonen)):
                continue                       # die Sicherung, die gerade zurückgeholt wird, nicht löschen
            for p in (pfad, pfad[:-4] + ".json"):
                try:
                    os.remove(p)
                except OSError:
                    pass
        return ziel

    def liste(self, schluessel):
        d = self._dir(schluessel)
        erg = []
        for f in os.listdir(d):
            if f.endswith(".sii"):
                p = os.path.join(d, f)
                try:
                    meta = json_lesen(p[:-4] + ".json")
                except (OSError, ValueError):
                    meta = {"zeit": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(os.path.getmtime(p)))}
                erg.append((meta.get("zeit", ""), p, meta))
        return sorted(erg, key=_reihenfolge, reverse=True)


def _reihenfolge(eintrag):
    """Neueste zuerst. Mehrere Sicherungen in derselben Sekunde heißen 20261208-190500.sii, …-1.sii, …-2.sii:
    die Nummer zählt als Zahl (sonst stünde …-10 vor …-2 und die erste vor allen)."""
    zeit, pfad, _ = eintrag
    name = os.path.basename(pfad)[:-4]
    teile = name.split("-")
    nr = int(teile[2]) if len(teile) > 2 and teile[2].isdigit() else 0
    return (zeit, "-".join(teile[:2]), nr)
