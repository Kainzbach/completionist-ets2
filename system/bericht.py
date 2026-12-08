# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Problembericht (ohne Spielstände) und alles löschen."""
import logging, json, os, re, shutil, sys, time, zipfile

from kern.kartenindex import lade_index
from system.autostart import autostart_setzen
from system.konfig import einstellungen_laden
from system.pfade import daten_ordner, index_pfad
from system.protokoll import protokoll_lesen, protokoll_tage
from system.spielsuche import finde_profile
from system.version import REPO, VERSION

log = logging.getLogger("completionist")


def _anonym(text):
    nutzer = os.path.expanduser("~")
    for v in {nutzer, nutzer.replace("\\", "/"), os.environ.get("USERNAME", ""), os.environ.get("USER", "")}:
        if v and len(v) > 2:
            if os.sep in v or "/" in v:
                text = text.replace(v, os.path.join(os.path.dirname(v), "<Benutzer>"))
            else:
                text = re.sub(r"(?i)\b%s\b" % re.escape(v), "<Benutzer>", text)
    for p, name, pid in finde_profile():
        for v in (name, pid):
            if v and len(v) > 1:
                text = text.replace(v, "<Profil>")
    return text


def problembericht(ziel_ordner, zusatz=""):
    """ZIP mit Protokollen, Einstellungen und Systemangaben, ohne Spielstaende. Liefert den Pfad."""
    os.makedirs(ziel_ordner, exist_ok=True)
    p = os.path.join(ziel_ordner, "Completionist_Bericht_%s.zip" % time.strftime("%Y%m%d-%H%M"))
    e = einstellungen_laden()
    with zipfile.ZipFile(p, "w", zipfile.ZIP_DEFLATED) as z:
        for tag in protokoll_tage()[:7]:
            z.writestr("protokolle/%s.txt" % tag, _anonym(protokoll_lesen(tag)))
        z.writestr("einstellungen.json", _anonym(json.dumps(e, ensure_ascii=False, indent=1)))
        info = ["Completionist %s" % VERSION, "Windows: %s" % (sys.getwindowsversion() if os.name == "nt" else os.name),
                "Python: %s" % sys.version.split()[0], "exe: %s" % getattr(sys, "frozen", False)]
        try:
            idx = lade_index(index_pfad())
            info += ["Index: %s, %d Laender, DLCs %s" % (idx.get("erstellt"), len(idx["laender"]),
                                                       ", ".join(idx.get("index_dlcs", []))),
                     "Archive: %s" % ", ".join(sorted(idx.get("quellen", {})))]
        except Exception as f:
            info.append("Index: nicht lesbar (%s)" % f)
        z.writestr("system.txt", _anonym("\n".join(info) + "\n\n" + zusatz))
    return p


def issues_url():
    return "https://github.com/%s/issues/new?template=fehler.yml" % REPO


def alles_loeschen():
    autostart_setzen(False)
    for h in list(log.handlers):
        log.removeHandler(h)
    shutil.rmtree(daten_ordner(), ignore_errors=True)
