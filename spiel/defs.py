# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Definitionen des Spiels lesen: Länder, Städte, Trophäen, Aussichtspunkte, Händler; Sprachdateien."""
import os, re

from spiel.spielstand import lies_textdatei


# Bauplan-Namen der Haendler und Arbeitsagenturen aus def/world/prefab.sii (Basisspiel)
HAENDLER_PREFABS = ["43", "83", "286", "320", "362", "363",
                    "dlc_fr_26", "dlc_fr_27", "dlc_fr_25", "dlc_it_164", "dlc_it_132"] + \
                   ["dealer%d" % i for i in range(1, 33)]


AGENTUR_PREFABS = ["79", "288", "dlc_balt_225"]


def lies_defs_voll(ordner_liste):
    """Liest aus den entpackten def-Ordnern alles, was gebraucht wird.
    Ergebnis-Woerterbuch: laender, staedte (Stadt->Land), stadt_quelle (Stadt->Ordnername),
    gruppen (Land->Trophaeen), trophaeen_dlc (Trophaee->dlc_id), haendler, agenturen."""
    erg = {"laender": {}, "staedte": {}, "stadt_quelle": {}, "stadt_namen": {}, "gruppen": {}, "trophaeen_dlc": {},
           "trophaeen_schluessel": {}, "aussicht_schluessel": {},
           "haendler": set(), "agenturen": set()}
    fehlen = [o for o in ordner_liste if not os.path.isdir(o)]
    if fehlen:
        raise FileNotFoundError("Diese def-Ordner gibt es nicht (Pfad pruefen, im richtigen Ordner gestartet?):\n  " +
                 "\n  ".join(fehlen))
    for ordner in ordner_liste:
        quelle = os.path.basename(os.path.normpath(ordner)).lower()
        for wurzel, _, fs in os.walk(ordner):
            for f in fs:
                if not f.lower().endswith((".sii", ".sui")):
                    continue
                pfad = os.path.join(wurzel, f)
                try:
                    with open(pfad, "r", encoding="utf-8", errors="replace") as fh:
                        s = fh.read()
                except OSError:
                    continue
                if "country_data" in s:
                    for m in re.finditer(r"country_data\s*:\s*country\.data\.(\w+)\s*\{(.*?)\}", s, re.S):
                        k = re.search(r"country_id:\s*(\d+)", m.group(2))
                        if k:
                            erg["laender"][m.group(1).lower()] = int(k.group(1))
                if "city_data" in s:
                    for m in re.finditer(r"city_data\s*:\s*city\.(\w+)\s*\{(.*?)\}", s, re.S):
                        k = re.search(r"\bcountry:\s*(\w+)", m.group(2))
                        if k:
                            # klein schreiben: in den Spieldaten steht z. B. bei Pecs "Hungary" statt "hungary"
                            erg["staedte"][m.group(1)] = k.group(1).lower()
                            erg["stadt_quelle"][m.group(1)] = quelle
                            nm = re.search(r'\bcity_name:\s*"([^"]*)"', m.group(2))
                            if nm and nm.group(1).strip():
                                erg["stadt_namen"][m.group(1)] = nm.group(1).strip()
                if "prefab_model" in s:
                    # Haendler/Agenturen am Pfad des Bauplans erkennen (auch aus DLC-Dateien)
                    for m in re.finditer(r"prefab_model\s*:\s*prefab\.(\S+)\s*\{(.*?)\n\s*\}", s, re.S):
                        pfade = " ".join(re.findall(r'(?:prefab|model)_desc:\s*"([^"]+)"', m.group(2))).lower()
                        if "recruitment" in pfade:
                            erg["agenturen"].add(m.group(1))
                        elif "truck_dealer" in pfade:
                            erg["haendler"].add(m.group(1))
                if "photo_album_item" in s:
                    for m in re.finditer(r"photo_album_item\s*:\s*album\.landmarks\.(\w+)\s*\{(.*?)\}", s, re.S):
                        k = re.search(r"dlc_id:\s*(\w+)", m.group(2))
                        erg["trophaeen_dlc"][m.group(1)] = k.group(1) if k else "base"
                        nm = re.search(r'name:\s*"@@(\w+)@@"', m.group(2))
                        if nm:
                            erg["trophaeen_schluessel"][m.group(1)] = nm.group(1)
                if "photo_album" in wurzel.replace("\\", "/") and "viewpoint" in f.lower():
                    # Aussichtspunkte: Block-Name, Anzeigename (@@schluessel@@) und Objekt-IDs
                    for m in re.finditer(r"(\w+)\s*:\s*([\w.]+)\s*\{(.*?)\n\s*\}", s, re.S):
                        nm = re.search(r'name:\s*"@@(\w+)@@"', m.group(3))
                        if not nm:
                            continue
                        eintrag = nm.group(1)
                        erg["aussicht_schluessel"]["id:" + m.group(2).split(".")[-1].lower()] = eintrag
                        for u in re.findall(r"0x([0-9A-Fa-f]{6,16})", m.group(3)):
                            erg["aussicht_schluessel"]["uid:%d" % int(u, 16)] = eintrag
                if "photo_album_group" in s:
                    for m in re.finditer(r"photo_album_group\s*:\s*album\.landmarks\.(\w+)\s*\{(.*?)\}", s, re.S):
                        erg["gruppen"][m.group(1)] = re.findall(r"items\[\]:\s*album\.landmarks\.(\w+)", m.group(2))
    return erg


LOKAL_SPRACHEN = {"de_de": "de", "en_us": "en", "en_gb": "en"}


_LOK_ZEILE = re.compile(r'^\s*(key|val)\[\d*\]\s*:\s*(.*?)\s*$')


def _lok_wert(roh):
    roh = roh.split("//")[0].strip() if not roh.startswith('"') else roh
    if roh.startswith('"'):
        m = re.match(r'"((?:[^"\\]|\\.)*)"', roh)
        roh = m.group(1) if m else roh.strip('"')
        return roh.replace('\\"', '"')
    return roh


def lokal_paare(text):
    """Schluessel/Text-Paare einer Sprachdatei, Zeile fuer Zeile: jeder Text gehoert zum Schluessel direkt davor.
    (Frueher: alle Schluessel und alle Texte getrennt gesammelt und nebeneinandergelegt - eine einzige
    ungewoehnliche Zeile hat dann alle folgenden Namen verschoben.)"""
    schl = None
    for zeile in text.splitlines():
        m = _LOK_ZEILE.match(zeile)
        if not m:
            continue
        if m.group(1) == "key":
            schl = _lok_wert(m.group(2))
        elif schl is not None:
            yield schl, _lok_wert(m.group(2))
            schl = None


def lies_lokal(ordner_liste, schluessel):
    """Uebersetzungen aus den Sprachdateien des Spiels (nur die gebrauchten Schluessel)."""
    erg = {"de": {}, "en": {}}
    for ordner in ordner_liste:
        for wurzel, _, fs in os.walk(ordner):
            teile = wurzel.replace("\\", "/").lower().split("/")
            i = next((j for j in range(len(teile) - 1, 0, -1)
                      if teile[j - 1] == "locale" and teile[j] in LOKAL_SPRACHEN), None)
            if i is None:
                continue
            i -= 1
            sprache = LOKAL_SPRACHEN[teile[i + 1]]
            for f in fs:
                if not f.lower().endswith((".sii", ".sui")):
                    continue
                try:
                    s = lies_textdatei(os.path.join(wurzel, f))
                except Exception:
                    continue
                for k, v in lokal_paare(s):
                    if k in schluessel and (k not in erg[sprache] or teile[i + 1] != "en_gb"):
                        erg[sprache][k] = v
    return erg
