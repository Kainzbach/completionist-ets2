# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Sicherungen der Spielstände: die letzten 20 je Speicherplatz, dazu immer die allererste (der Stand, bevor
Completionist den Speicherplatz zum ersten Mal verändert hat)."""
import filecmp, os, shutil, time

from system.pfade import json_lesen, json_schreiben


class Sicherungen:
    def __init__(self, ordner, behalten=20):
        self.ordner = ordner
        self.behalten = behalten

    def _dir(self, schluessel):
        d = os.path.join(self.ordner, schluessel.replace("/", "__"))
        os.makedirs(d, exist_ok=True)
        return d

    def anlegen(self, schluessel, game_sii, beschreibung, schonen=None):
        """Legt eine Sicherung an und liefert (Pfad, neu). Gleicht game_sii der neuesten Sicherung Byte fuer Byte,
        wird keine weitere Kopie angelegt (neu = False): sonst koennte ein wiederholter Fehlversuch die
        Rotation mit lauter gleichen Kopien fuellen und die echten Rueckfallpunkte verdraengen."""
        d = self._dir(schluessel)
        alle = self.liste(schluessel)
        if alle and filecmp.cmp(alle[0][1], game_sii, shallow=False):
            return alle[0][1], False
        stempel = time.strftime("%Y%m%d-%H%M%S")
        # gleiche Sekunde: fortlaufend nummerieren, immer hoeher als die vorhandenen (nie eine Luecke fuellen,
        # sonst waere die neue Sicherung die "aelteste" und wuerde gleich wieder geloescht)
        schon = [_reihenfolge(("", f, None))[-1] for f in os.listdir(d)
                 if f.endswith(".sii") and (f == stempel + ".sii" or f.startswith(stempel + "-"))]
        ziel = os.path.join(d, stempel + (".sii" if not schon else "-%d.sii" % (max(schon) + 1)))
        shutil.copy2(game_sii, ziel)
        # laufende Nummer: bestimmt die Reihenfolge, auch wenn die Uhr zurueckspringt (Ende der Sommerzeit)
        lauf = max([_lauf(e[2]) or 0 for e in alle] + [0]) + 1
        meta = {"zeit": time.strftime("%Y-%m-%d %H:%M:%S"), **beschreibung, "lauf": lauf}
        if not alle:
            meta["erste"] = True                   # der Stand vor der ersten Aenderung: wird nie geloescht
        json_schreiben(ziel[:-4] + ".json", meta, ensure_ascii=False)
        rotierbar = [e for e in self.liste(schluessel) if not e[2].get("erste")]
        for _, pfad, _ in rotierbar[self.behalten:]:
            if schonen and os.path.normcase(os.path.abspath(pfad)) == os.path.normcase(os.path.abspath(schonen)):
                continue                           # die Sicherung, die gerade zurueckgeholt wird, nicht loeschen
            self.entfernen(pfad)
        return ziel, True

    @staticmethod
    def entfernen(pfad):
        for p in (pfad, pfad[:-4] + ".json"):
            try:
                os.remove(p)
            except OSError:
                pass

    def liste(self, schluessel):
        """[(Zeit, Pfad, Beschreibung)], neueste zuerst."""
        d = self._dir(schluessel)
        erg = []
        for f in os.listdir(d):
            if f.endswith(".sii"):
                p = os.path.join(d, f)
                try:
                    meta = json_lesen(p[:-4] + ".json")
                    if not isinstance(meta, dict):
                        raise ValueError
                except (OSError, ValueError):
                    meta = {"zeit": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(os.path.getmtime(p)))}
                erg.append((str(meta.get("zeit", "")), p, meta))
        return sorted(erg, key=_reihenfolge, reverse=True)


def _lauf(meta):
    """Laufende Nummer einer Sicherung (ab 0.3.1), sonst None."""
    lauf = meta.get("lauf") if isinstance(meta, dict) else None
    return lauf if isinstance(lauf, int) and not isinstance(lauf, bool) else None


def _reihenfolge(eintrag):
    """Neueste zuerst. Massgeblich ist die laufende Nummer; die Uhrzeit kann zurueckspringen (Ende der Sommerzeit,
    Zeitabgleich). Aeltere Sicherungen ohne Nummer liegen immer unter den nummerierten und werden nach Zeit
    sortiert. Mehrere Sicherungen in derselben Sekunde heissen 20261208-190500.sii, …-1.sii, …-2.sii: die Nummer
    zaehlt als Zahl (sonst stuende …-10 vor …-2 und die erste vor allen)."""
    zeit, pfad, meta = eintrag
    name = os.path.basename(pfad)[:-4]
    teile = name.split("-")
    nr = int(teile[2]) if len(teile) > 2 and teile[2].isdigit() else 0
    lauf = _lauf(meta)
    return (lauf is not None, lauf or 0, zeit, "-".join(teile[:2]), nr)
