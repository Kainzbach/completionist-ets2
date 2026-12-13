# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Updates: neue Version auf GitHub finden, laden, prüfen, installieren."""
import logging, glob, hashlib, json, os, re, sys

from system.konfig import einstellungen_laden
from system.netz import _hole
from system.pfade import nach_beenden_starten, programm_datei, unterordner
from system.version import REPO, VERSION, version_tupel


log = logging.getLogger("completionist")


def neueste_version(releases):
    """Hoechste Version aus der Release-Liste von GitHub. Pre-releases (Beta) zaehlen mit, Entwuerfe nicht.
    (Die Abfrage "releases/latest" wuerde Pre-releases ueberspringen.)"""
    gueltig = [r for r in releases if not r.get("draft") and version_tupel(r.get("tag_name", ""))]
    return max(gueltig, key=lambda r: version_tupel(r["tag_name"]), default=None)


def pruefe_update():
    """None oder {'version', 'url', 'name', 'sha256', 'seite'} der neuesten Version auf GitHub."""
    rel = neueste_version(json.loads(_hole("https://api.github.com/repos/%s/releases?per_page=30" % REPO, 15,
                                           "application/vnd.github+json")))
    if not rel:
        return None
    v = rel.get("tag_name", "")
    if version_tupel(v) <= version_tupel(VERSION):
        return None
    assets = rel.get("assets", [])
    setup = [a for a in assets if a["name"].lower().endswith(".exe") and "setup" in a["name"].lower()]
    if not setup:
        return None
    sha = None
    for a in assets:
        if a["name"].lower() == setup[0]["name"].lower() + ".sha256":
            try:
                sha = re.search(r"[0-9a-fA-F]{64}", _hole(a["browser_download_url"], 30).decode()).group(0).lower()
            except Exception as f:
                log.warning("Pruefsumme des Updates nicht lesbar: %s", f)
    return {"version": v, "url": setup[0]["browser_download_url"], "name": setup[0]["name"], "sha256": sha,
            "seite": rel.get("html_url")}


def update_laden(info):
    """Laedt das Installationsprogramm der neuen Version und prueft die Pruefsumme.
    Die heruntergeladenen Installationsprogramme (die letzten zwei) bleiben im Ordner "updates"."""
    if not getattr(sys, "frozen", False):
        raise RuntimeError("Updates gehen nur mit der installierten Fassung.")
    if not info.get("sha256"):
        raise RuntimeError("Keine Pruefsumme zur neuen Version gefunden. Update abgebrochen.")
    daten = _hole(info["url"], 600)
    if hashlib.sha256(daten).hexdigest() != info["sha256"]:
        raise RuntimeError("Pruefsumme stimmt nicht. Update abgebrochen.")
    ordner = unterordner("updates")
    ziel = os.path.join(ordner, os.path.basename(info["name"]))
    with open(ziel + ".neu", "wb") as fh:
        fh.write(daten)
    os.replace(ziel + ".neu", ziel)
    alle = sorted(glob.glob(os.path.join(ordner, "*.exe")), key=os.path.getmtime, reverse=True)
    for alt in alle[2:]:
        try:
            os.remove(alt)
        except OSError:
            pass
    log.info("Update %s geladen: %s", info["version"], os.path.basename(ziel))
    return ziel


def update_installieren(setup):
    """Startet das Installationsprogramm drei Sekunden nach dem Beenden von Completionist (laeuft es noch,
    bricht das unsichtbare Setup still ab – so in 0.1.0/0.2.0). Es installiert und startet Completionist neu.
    Das Protokoll des Setups liegt danach als setup-log.txt neben dem Installationsprogramm."""
    sprache = "german" if (einstellungen_laden().get("sprache") or "de") == "de" else "english"
    nach_beenden_starten(setup, "/SILENT", "/SUPPRESSMSGBOXES", "/NORESTART", "/CLOSEAPPLICATIONS",
                         "/LANG=" + sprache, '/LOG="%s"' % os.path.join(os.path.dirname(setup), "setup-log.txt"))


def sha256_datei(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def virustotal_url(p=None):
    try:
        return "https://www.virustotal.com/gui/file/" + sha256_datei(p or programm_datei())
    except OSError:
        return "https://www.virustotal.com/"
