# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Updates: neue Version auf GitHub finden, laden, prüfen, installieren."""
import logging, glob, hashlib, json, os, re, sys

from system.konfig import einstellungen_laden
from system.netz import MAX_JSON, MAX_PROGRAMM, MAX_TEXT, _hole
from system.pfade import atomar_schreiben, nach_beenden_starten, programm_datei, sha256_datei, unterordner
from system.version import REPO, VERSION, version_tupel


log = logging.getLogger("completionist")


def neueste_version(releases):
    """Hoechste fertige Version aus der Release-Liste von GitHub. Entwuerfe und Vorabversionen (Pre-release, z. B.
    ein Pruef-Build) werden nie angeboten."""
    gueltig = [r for r in releases if not r.get("draft") and not r.get("prerelease")
               and version_tupel(r.get("tag_name", ""))]
    return max(gueltig, key=lambda r: version_tupel(r["tag_name"]), default=None)


MINDEST_MUSTER = re.compile(r"<!--\s*mindestversion\s*:\s*(v?[0-9][\w.\-]*)\s*-->", re.I)


def mindestversion(releases):
    """Hoechste Mindestversion aus den Release-Texten (unsichtbare Zeile <!-- mindestversion: 0.3.0 -->).
    Aeltere Versionen veraendern dann keine Spielstaende mehr (bekannte Fehler). None, wenn keine angegeben.
    Eine Mindestversion zaehlt nur, wenn es sie (oder eine neuere) als fertiges Release schon gibt: sonst wuerde
    ein Tippfehler alle sperren, ohne dass ein Update die Sperre aufheben koennte."""
    fertig = [version_tupel(r.get("tag_name", "")) for r in releases
              if not r.get("draft") and not r.get("prerelease")]
    neueste = max([v for v in fertig if v], default=())
    werte = [m.group(1) for r in releases if not r.get("draft")
             for m in [MINDEST_MUSTER.search(r.get("body") or "")] if m and version_tupel(m.group(1))]
    erlaubt = [w for w in werte if version_tupel(w) <= neueste]
    for w in set(werte) - set(erlaubt):
        log.warning("Mindestversion %s ignoriert: so ein Release gibt es noch nicht", w)
    return max(erlaubt, key=version_tupel, default=None)


def unter_mindestversion(mindest, version=VERSION):
    return bool(mindest) and version_tupel(version) < version_tupel(mindest)


def pruefe_update():
    """(Update, Mindestversion): Update ist None oder {'version', 'url', 'name', 'sha256', 'seite'} der neuesten
    Version auf GitHub; Mindestversion siehe mindestversion()."""
    releases = json.loads(_hole("https://api.github.com/repos/%s/releases?per_page=30" % REPO, MAX_JSON, 15,
                                "application/vnd.github+json"))
    return _update_aus(releases), mindestversion(releases)


def _update_aus(releases):
    rel = neueste_version(releases)
    if not rel:
        return None
    v = rel.get("tag_name", "")
    if version_tupel(v) <= version_tupel(VERSION):
        return None
    assets = rel.get("assets", [])
    setup = [a for a in assets if a.get("name", "").lower().endswith(".exe") and "setup" in a["name"].lower()]
    if not setup:
        return None
    sha = None
    for a in assets:
        if a.get("name", "").lower() == setup[0]["name"].lower() + ".sha256":
            try:
                sha = re.search(r"[0-9a-fA-F]{64}", _hole(a["browser_download_url"], MAX_TEXT, 30).decode()).group(0).lower()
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
    daten = _hole(info["url"], MAX_PROGRAMM, 600)
    if hashlib.sha256(daten).hexdigest() != info["sha256"]:
        raise RuntimeError("Pruefsumme stimmt nicht. Update abgebrochen.")
    ordner = unterordner("updates")
    ziel = os.path.join(ordner, os.path.basename(info["name"]))
    atomar_schreiben(ziel, daten)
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


def virustotal_url(p=None):
    try:
        return "https://www.virustotal.com/gui/file/" + sha256_datei(p or programm_datei())
    except OSError:
        return "https://www.virustotal.com/"
