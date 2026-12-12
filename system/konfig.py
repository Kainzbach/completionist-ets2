# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Einstellungen laden und speichern."""
import logging, json, os

from kern.regeln import STANDARD_PRAEFIX, STANDARD_REGELN, regeln_aus
from system.pfade import daten_ordner

log = logging.getLogger("completionist")


STANDARD_EINSTELLUNGEN = {
    "sprache": None, "spielordner": None, "praefix": STANDARD_PRAEFIX,
    "bedingungen": dict(STANDARD_REGELN["bedingungen"]), "balken": "kategorie",
    "ton": True, "autostart": False, "updates": True,
    "farben": {}, "eingerichtet": False, "extractor_eigen": None, "modus": None, "akzent": "blau",
}


def einstellungen_laden():
    e = json.loads(json.dumps(STANDARD_EINSTELLUNGEN))
    try:
        with open(os.path.join(daten_ordner(), "einstellungen.json"), encoding="utf-8") as fh:
            gel = json.load(fh)
        for k, v in gel.items():
            if isinstance(v, dict) and isinstance(e.get(k), dict):
                e[k].update(v)
            else:
                e[k] = v
    except FileNotFoundError:
        pass
    except (OSError, ValueError) as f:
        log.warning("Einstellungen nicht lesbar, Standardwerte werden benutzt: %s", f)
    e["bedingungen"] = regeln_aus(e)["bedingungen"]
    if not isinstance(e.get("ton"), bool):             # Stufen-Werte (alles/laender/nie) -> an/aus
        e["ton"] = e.get("ton") != "nie"
    e.pop("benachrichtigung", None)
    if e.get("akzent") == "standard":                  # gibt es nicht mehr, Blau ist fast derselbe Ton
        e["akzent"] = "blau"
    return e


def einstellungen_speichern(e):
    p = os.path.join(daten_ordner(), "einstellungen.json")
    with open(p + ".neu", "w", encoding="utf-8") as fh:
        json.dump(e, fh, ensure_ascii=False, indent=1)
    os.replace(p + ".neu", p)
