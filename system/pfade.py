# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Ordner des Programms (Daten, Index) und Öffnen von Ordnern und Adressen."""
import logging, json, os, subprocess, sys

from system.version import APP


log = logging.getLogger("completionist")


def json_lesen(pfad):
    with open(pfad, encoding="utf-8") as fh:
        return json.load(fh)


def programm_datei():
    return os.path.abspath(sys.executable if getattr(sys, "frozen", False) else sys.argv[0])


def daten_ordner():
    basis = os.environ.get("LOCALAPPDATA") or os.path.join(os.path.expanduser("~"), ".local", "share")
    p = os.path.join(basis, APP)
    os.makedirs(p, exist_ok=True)
    return p


def unterordner(name):
    p = os.path.join(daten_ordner(), name)
    os.makedirs(p, exist_ok=True)
    return p


def index_pfad():
    return os.path.join(unterordner("index"), "karten_index.gz")


def ordner_oeffnen(p):
    try:
        if os.name == "nt":
            os.startfile(p)
        else:
            subprocess.Popen(["xdg-open", p])
    except Exception:
        log.exception("Ordner oeffnen")


def oeffne_url(url):
    import webbrowser
    try:
        if url.startswith("steam://") and os.name == "nt":
            os.startfile(url)
        else:
            webbrowser.open(url)
    except Exception:
        log.exception("Adresse oeffnen")
