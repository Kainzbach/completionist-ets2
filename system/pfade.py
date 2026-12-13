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


def ist_tragbar(exe=None):
    """True für die ZIP-Fassung ohne Installation: neben der Programmdatei liegt kein Deinstallationsprogramm
    (das legt nur das Installationsprogramm an). Aus dem Quellcode gestartet: False."""
    if exe is None:
        if not getattr(sys, "frozen", False):
            return False
        exe = sys.executable
    return not os.path.exists(os.path.join(os.path.dirname(os.path.abspath(exe)), "unins000.exe"))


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


def datei_zeigen(p):
    """Ordner oeffnen und die Datei darin markieren (Windows); sonst nur den Ordner."""
    try:
        if os.name == "nt":
            subprocess.Popen(["explorer", "/select,", os.path.normpath(p)])
            return
    except Exception:
        log.exception("Datei zeigen")
    ordner_oeffnen(os.path.dirname(p))


def ablage_ordner():
    """Ordner fuer Dateien, die den Datenordner ueberleben sollen (Downloads, sonst Desktop, sonst Home)."""
    home = os.path.expanduser("~")
    for d in ("Downloads", "Desktop"):
        if os.path.isdir(os.path.join(home, d)):
            return os.path.join(home, d)
    return home


def nach_beenden_starten(exe, *args, sekunden=3):
    """Startet ein Programm erst ein paar Sekunden später – nachdem Completionist sich beendet hat.
    Setup und Deinstallation brechen sonst ab, weil Completionist noch läuft."""
    teile = " ".join(['"%s"' % exe] + list(args))
    subprocess.Popen('cmd /c timeout /t %d /nobreak >nul & start "" %s' % (sekunden, teile),
                     creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))


def oeffne_url(url):
    import webbrowser
    try:
        if url.startswith("steam://") and os.name == "nt":
            os.startfile(url)
        else:
            webbrowser.open(url)
    except Exception:
        log.exception("Adresse oeffnen")
