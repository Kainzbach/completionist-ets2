# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""DLCs und Mods: welche Karten-DLCs es gibt, welche aktiv sind, Warnungen bei Kartenmods."""


ARCHIV_DLC = {
    "east": "eut2_east", "north": "eut2_north", "fr": "eut2_fr", "it": "eut2_it", "balt": "eut2_balt",
    "balkan_e": "eut2_balkane", "balkane": "eut2_balkane", "balkan_w": "eut2_balkanw", "balkanw": "eut2_balkanw",
    "iberia": "eut2_iberia", "greece": "eut2_greece", "polar": "eut2_nordic", "nordic": "eut2_nordic",
    "iceland": "eut2_iceland", "island": "eut2_iceland", "krone": "krone", "feldbinder": "feldbinder",
}


KARTEN_DLCS = {v for v in ARCHIV_DLC.values() if v not in ("krone", "feldbinder")}


# DLC-Kennzeichen in den Kartendaten (Flags Byte 1). None = nie verfuegbar (Heart of Russia).
WACHE = {
    1: {"eut2_east"}, 2: {"eut2_north"}, 3: {"eut2_fr"}, 4: {"eut2_it"}, 5: {"eut2_it", "eut2_fr"},
    6: {"eut2_balt"}, 7: {"eut2_balt", "eut2_east"}, 8: {"eut2_balt", "eut2_north"}, 9: {"eut2_balkane"},
    10: {"eut2_balkane", "eut2_east"}, 11: {"eut2_iberia"}, 12: {"eut2_iberia", "eut2_fr"}, 13: None, 14: None,
    15: {"krone"}, 16: {"eut2_balkanw"}, 17: {"eut2_balkanw", "eut2_east"}, 18: {"eut2_balkanw", "eut2_balkane"},
    19: {"feldbinder"}, 20: {"eut2_greece"}, 21: {"eut2_greece", "eut2_balkane"},
    22: {"eut2_greece", "eut2_balkanw"}, 23: {"eut2_nordic"}, 24: {"eut2_nordic", "eut2_balt"},
    25: {"eut2_nordic", "eut2_north"},
}


DLC_NAMEN = {
    "eut2_east": "Going East!", "eut2_north": "Scandinavia", "eut2_fr": "Vive la France!", "eut2_it": "Italia",
    "eut2_balt": "Beyond the Baltic Sea", "eut2_balkane": "Road to the Black Sea", "eut2_iberia": "Iberia",
    "eut2_balkanw": "West Balkans", "eut2_greece": "Greece", "eut2_nordic": "Nordic Horizons",
    "eut2_iceland": "Iceland", "krone": "Krone", "feldbinder": "Feldbinder",
}


def quelle_dlc(name):
    n = (name or "").lower()
    for p in ("def_", "dlc_"):
        if n.startswith(p):
            n = n[len(p):]
    if n.endswith(".scs"):
        n = n[:-4]
    return ARCHIV_DLC.get(n)


def aktive_dlcs(abh):
    if not abh:
        return None
    ids = set()
    for a in abh:
        teile = a.split("|")
        if len(teile) >= 2 and teile[0] in ("dlc", "rdlc"):
            ids.add(teile[1].lower())
    if any("krone" in i for i in ids):
        ids.add("krone")
    if any("feldbinder" in i for i in ids):
        ids.add("feldbinder")
    return ids


# Bekannte Kartenmods (aendern Staedte/Strassen) -> deutliche Warnung
KARTEN_MODS_BEKANNT = ("promods", "rusmap", "rus map", "roextended", "road connection", "roadconnection",
                       "sibirmap", "southern region", "great steppe", "voralpen")


# Nur ein Hinweis im Namen (z. B. "Country Name Map" aendert nur das Aussehen) -> ruhiger Hinweis
KARTEN_MOD_VIELLEICHT = ("map", "karte")


def mods_aus(abh):
    return [a.split("|")[2] if len(a.split("|")) > 2 else a for a in (abh or []) if a.startswith("mod|")]


def mod_warnungen(mods, schon_gemeldet=()):
    """Zwei Stufen: bekannte Kartenmods -> 'kartenmod' (Warnung, jedes Mal); nur 'map'/'karte' im Namen ->
    'kartenmod_vielleicht' (Hinweis); sonst 'mods' (Hinweis). Die beiden Hinweise nur fuer Mods, die noch nicht
    gemeldet wurden (schon_gemeldet), damit nicht bei jedem Speichern derselbe Satz kommt."""
    if not mods:
        return []
    sicher = [m for m in mods if any(k in m.lower() for k in KARTEN_MODS_BEKANNT)]
    neu = [m for m in mods if m not in sicher and m not in set(schon_gemeldet)]
    vielleicht = [m for m in neu if any(k in m.lower() for k in KARTEN_MOD_VIELLEICHT)]
    sonst = [m for m in neu if m not in vielleicht]
    w = []
    if sicher:
        w.append(("kartenmod", ", ".join(sicher)))
    if vielleicht:
        w.append(("kartenmod_vielleicht", ", ".join(vielleicht)))
    if sonst and not sicher and not vielleicht:
        w.append(("mods", ", ".join(sonst[:5]) + (" …" if len(sonst) > 5 else "")))
    return w
