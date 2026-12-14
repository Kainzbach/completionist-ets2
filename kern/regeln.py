# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Regeln: wann ein Land komplett ist, Fortschritt je Land, was seit der letzten Prüfung neu ist."""
import collections

from spiel.spielstand import lies_garagen, liste


STANDARD_PRAEFIX = "Completionist"


STANDARD_REGELN = {
    # versteckt: True = versteckte Strassen muessen selbst gefahren sein; False (Standard) = zaehlen nicht und
    # werden beim kompletten Land mit aufgedeckt (auf ihnen liegen meist ohnehin Trophaeen/Videos)
    "bedingungen": {"staedte": True, "trophaeen": True, "videos": True, "fragezeichen": True, "garage": True,
                    "versteckt": False},
}


def regeln_aus(e):
    """Regeln aus den Einstellungen; fehlende Bedingungen bekommen den Standardwert, unbekannte werden ignoriert."""
    bed = dict(STANDARD_REGELN["bedingungen"])
    gegeben = e.get("bedingungen") if isinstance(e.get("bedingungen"), dict) else {}
    bed.update({k: v for k, v in gegeben.items() if k in bed and isinstance(v, bool)})   # "false" als Text zaehlt nicht
    return {"bedingungen": bed}


# Hauptstaedte (Stadtcodes im Spiel). Das Land wird ueber die Spieldaten zugeordnet.
# Tuerkei (Ankara) und Russland (Moskau) fehlen, weil es diese Staedte im Spiel nicht gibt.
HAUPTSTAEDTE = {
    "tirana", "wien", "brussel", "sarajevo", "sofia", "kobenhavn", "berlin", "tallinn", "helsinki", "paris",
    "athens", "london", "reykjavik", "roma", "pristina", "zagreb", "riga", "vilnius", "luxembourg", "podgorica",
    "amsterdam", "skopje", "oslo", "warszawa", "lisboa", "bucuresti", "stockholm", "bern", "beograd",
    "bratislava", "ljubljana", "madrid", "prague", "budapest",
}


GARAGE_GROSS = 3          # Stufe im Spielstand: 0 keine, 1 keine eigene (Bedeutung unklar), 2 klein, 3 gross


def hauptstadt(ld):
    """Hauptstadt eines Landes (nur wenn sie im Spiel und in den aktiven DLCs vorkommt), sonst None."""
    for s in ld["staedte"]:
        if s in HAUPTSTAEDTE:
            return s
    return None


class Fortschritt:
    def __init__(self, text, album):
        self.besucht = set(liste(text, "visited_cities"))
        self.gesehen = {int(x) for x in liste(text, "discovered_cutscene_items") if x.isdigit()}
        self.ist_h = set(liste(text, "unlocked_dealers"))
        self.ist_a = set(liste(text, "unlocked_recruitments"))
        self.entdeckt_l = [int(x) for x in liste(text, "discovered_items") if x.isdigit()]
        self.entdeckt = set(self.entdeckt_l)
        self.album = album
        self.garagen = lies_garagen(text)


def land_fehlt(ld, f, regeln):
    """Was in einem Land laut den eingeschalteten Bedingungen noch fehlt (leer = erledigt)."""
    bed = regeln["bedingungen"]
    erg = {}
    if bed.get("staedte", True):
        s = [x for x in ld["staedte"] if x not in f.besucht]
        if s:
            erg["staedte"] = s
    if bed.get("trophaeen", True):
        if ld["trophaeen"] is None:
            erg["trophaeen_unbekannt"] = True
        elif f.album is None:
            if ld["trophaeen"]:
                erg["album_fehlt"] = True
        else:
            tr = [x for x in ld["trophaeen"] if x not in f.album]
            if tr:
                erg["trophaeen"] = tr
    if bed.get("videos", True):
        v = [o for o in ld["videos"] if o not in f.gesehen]
        if v:
            erg["videos"] = v
    if bed.get("fragezeichen", True):
        h = [x for x in ld["haendler"] if x not in f.ist_h]
        a = [x for x in ld["agenturen"] if x not in f.ist_a]
        if h:
            erg["haendler"] = h
        if a:
            erg["agenturen"] = a
    if bed.get("garage", True):
        hs = hauptstadt(ld)
        if hs and f.garagen.get(hs, 0) < GARAGE_GROSS:
            erg["garage"] = (hs, f.garagen.get(hs, 0))
    if bed.get("versteckt", False):
        vs = [o for o in ld["versteckt"] if o not in f.entdeckt]
        if vs:
            erg["versteckt"] = collections.Counter(ld["versteckt_stadt"].get(o) or "?" for o in vs)
    return erg


def stand(f, ansicht, regeln):
    """Fortschritt je Land, in dem mindestens eine Stadt besucht ist."""
    erg = {}
    for land, ld in ansicht["laender"].items():
        if not any(s in f.besucht for s in ld["staedte"]):
            continue
        tr = ld["trophaeen"]
        erg[land] = {
            "staedte": ({s for s in ld["staedte"] if s in f.besucht}, len(ld["staedte"])),
            "trophaeen": (None if tr is None or f.album is None else {x for x in tr if x in f.album},
                          None if tr is None else len(tr)),
            "videos": ({o for o in ld["videos"] if o in f.gesehen}, len(ld["videos"])),
            "fragezeichen": ({"H:" + x for x in ld["haendler"] if x in f.ist_h} |
                             {"A:" + x for x in ld["agenturen"] if x in f.ist_a},
                             len(ld["haendler"]) + len(ld["agenturen"])),
            "versteckt": ({o for o in ld["versteckt"] if o in f.entdeckt}, len(ld["versteckt"])),
            "garage": (hauptstadt(ld), f.garagen.get(hauptstadt(ld), 0) if hauptstadt(ld) else None),
            "erledigt": not land_fehlt(ld, f, regeln),
        }
    return erg


def neu_seit(alt, jetzt):
    """{land: {staedte, trophaeen, videos, fragezeichen: Mengen, versteckt: Anzahl}} der Neuerungen."""
    erg = {}
    if alt is None:
        return erg
    for land, d in jetzt.items():
        v = alt.get(land)
        teil = {}
        g = d.get("garage")
        if g and g[0] and g[1] >= GARAGE_GROSS and not (v and ((v.get("garage") or (None, 0))[1] or 0) >= GARAGE_GROSS):
            teil["garage"] = g[0]
        for kk in ("staedte", "trophaeen", "videos", "fragezeichen", "versteckt"):
            ist = d[kk][0]
            if ist is None:
                continue
            vk = (v or {}).get(kk) or (None, None)
            vorher = vk[0] if vk[0] is not None else set()
            neu = ist - vorher
            if neu:
                teil[kk] = len(neu) if kk == "versteckt" else sorted(neu)
        if teil:
            erg[land] = teil
    return erg


def neu_text(neu):
    """Kurzfassung der Neuerungen fuers Protokoll, z. B. 'spain: Trophaeen=[madrid, maqueda]; ...'."""
    namen = {"staedte": "Staedte", "trophaeen": "Trophaeen", "videos": "Videos", "fragezeichen": "Fragezeichen",
             "versteckt": "Versteckte Strassen", "garage": "Garage gross"}
    teile = []
    for land in sorted(neu):
        d = neu[land]
        stuecke = []
        for k, n in namen.items():
            if k in d:
                w = d[k]
                stuecke.append("%s=%s" % (n, "[%s]" % ", ".join(str(x) for x in w) if isinstance(w, list) else w))
        teile.append("%s: %s" % (land, " ".join(stuecke)))
    return "; ".join(teile)


def zusammenfassung(f, st):
    """Kurzer Stand fuer die Sicherungsliste: besuchte Staedte, Fotos, komplette Laender."""
    return {"n_besucht": len(f.besucht), "n_fotos": len(f.album) if f.album is not None else None,
            "n_komplett": sum(1 for d in (st or {}).values() if d.get("erledigt"))}
