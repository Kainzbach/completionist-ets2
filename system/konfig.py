# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Einstellungen laden und speichern."""
import logging, json, os

from kern.regeln import STANDARD_PRAEFIX, STANDARD_REGELN, regeln_aus
from system.pfade import daten_ordner, json_schreiben

log = logging.getLogger("completionist")


STANDARD_EINSTELLUNGEN = {
    "sprache": None, "spielordner": None, "praefix": STANDARD_PRAEFIX,
    "bedingungen": dict(STANDARD_REGELN["bedingungen"]), "balken": "kategorie",
    "ton": True, "autostart": False, "updates": True, "unterstuetzen": True, "flaggen": False,
    "farben": {}, "eingerichtet": False, "extractor_eigen": None, "extractor_eigen_sha256": None, "modus": None,
    "akzent": "blau", "einst_offen": ["e_bedingungen"], "tabelle_sort": {"spalte": "land", "ab": False},
    "update_spaeter": {}, "zuletzt_version": None, "fenster": None, "tray_hinweis_gezeigt": False,
}


def _passt(standard, wert):
    """Hat ein geladener Wert die erwartete Art? (Eine von Hand geaenderte oder kaputte Einstellungsdatei darf
    den Start nie verhindern.)"""
    if standard is None:
        return wert is None or isinstance(wert, str)
    if isinstance(standard, bool):
        return isinstance(wert, bool)
    if isinstance(standard, list):
        return isinstance(wert, list) and all(isinstance(x, str) for x in wert)
    return isinstance(wert, type(standard))


def einstellungen_laden():
    e = json.loads(json.dumps(STANDARD_EINSTELLUNGEN))
    try:
        with open(os.path.join(daten_ordner(), "einstellungen.json"), encoding="utf-8") as fh:
            gel = json.load(fh)
        if not isinstance(gel, dict):
            raise ValueError("kein JSON-Objekt")
        for k, v in gel.items():
            if k == "ton" and isinstance(v, str):      # alte Stufen-Werte (alles/laender/nie) -> an/aus
                v = v != "nie"
            if k in e and not _passt(e[k], v):
                log.warning("Einstellung %s hat einen ungueltigen Wert (%r), Standard wird benutzt", k, v)
                continue
            if isinstance(v, dict) and isinstance(e.get(k), dict):
                e[k].update(v)
            else:
                e[k] = v
    except FileNotFoundError:
        pass
    except (OSError, ValueError) as f:
        log.warning("Einstellungen nicht lesbar, Standardwerte werden benutzt: %s", f)
    e["bedingungen"] = regeln_aus(e)["bedingungen"]
    e.pop("benachrichtigung", None)
    e.pop("beta", None)                                # gab es nur in Testfassungen von 0.3.0
    if e.get("akzent") == "standard":                  # gibt es nicht mehr, Blau ist fast derselbe Ton
        e["akzent"] = "blau"
    return e


def einstellungen_speichern(e):
    p = os.path.join(daten_ordner(), "einstellungen.json")
    json_schreiben(p, e, ensure_ascii=False, indent=1)
