# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Ordner des Programms (Daten, Index) und Öffnen von Ordnern und Adressen."""
import hashlib, logging, json, os, subprocess, sys

from system.version import APP


log = logging.getLogger("completionist")

KEIN_FENSTER = 0x08000000 if os.name == "nt" else 0      # CREATE_NO_WINDOW: kein schwarzes Konsolenfenster


def json_lesen(pfad):
    with open(pfad, encoding="utf-8") as fh:
        return json.load(fh)


def atomar_schreiben(pfad, daten):
    """Schreibt erst in pfad.neu, zwingt die Daten auf die Platte und ersetzt dann in einem Schritt. Bei einem
    Fehler bleibt die alte Datei unveraendert und pfad.neu wird entfernt."""
    tmp = pfad + ".neu"
    try:
        with open(tmp, "wb") as fh:
            fh.write(daten)
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp, pfad)
    except BaseException:
        try:
            os.remove(tmp)
        except OSError:
            pass
        raise


def sha256_datei(p):
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for b in iter(lambda: fh.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def json_schreiben(pfad, daten, **kw):
    atomar_schreiben(pfad, json.dumps(daten, **kw).encode("utf-8"))


def windows_programm(*teile):
    """Voller Pfad zu einem Windows-Programm (nicht ueber PATH suchen: im Programmordner koennte eine
    gleichnamige Datei liegen)."""
    if os.name != "nt":
        return teile[-1]
    return os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), *teile)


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
            subprocess.Popen([windows_programm("explorer.exe"), "/select,", os.path.normpath(p)])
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


def nach_beenden_befehl(exe, *args, sekunden=3):
    """(Befehlszeile, Umgebung) fuer nach_beenden_starten. Pfad und Argumente gehen als Umgebungsvariablen an cmd
    und werden mit verzoegerter Erweiterung (!VAR!) erst nach dem Zerlegen der Zeile eingesetzt. So koennen
    Zeichen wie % oder & in Pfaden (z. B. im Windows-Benutzernamen) den Befehl nicht zerbrechen."""
    umgebung = dict(os.environ, COMPLETIONIST_START=exe, COMPLETIONIST_ARGS=" ".join(args))
    # Als fertige Zeile, nicht als Liste: Python wuerde die inneren Anfuehrungszeichen mit \" maskieren, das
    # versteht cmd nicht. Die Zeile selbst enthaelt nur feste Zeichen, keinen Pfad.
    befehl = ('"%s" /d /v:on /c timeout /t %d /nobreak >nul & start "" "!COMPLETIONIST_START!" !COMPLETIONIST_ARGS!'
              % (windows_programm("System32", "cmd.exe"), int(sekunden)))
    return befehl, umgebung


def nach_beenden_starten(exe, *args, sekunden=3):
    """Startet ein Programm erst ein paar Sekunden spaeter – nachdem Completionist sich beendet hat.
    Setup und Deinstallation brechen sonst ab, weil Completionist noch laeuft."""
    if not os.path.isfile(exe):
        raise FileNotFoundError(exe)
    befehl, umgebung = nach_beenden_befehl(exe, *args, sekunden=sekunden)
    subprocess.Popen(befehl, env=umgebung, creationflags=KEIN_FENSTER)


def oeffne_url(url):
    import webbrowser
    try:
        if url.startswith("steam://") and os.name == "nt":
            os.startfile(url)
        else:
            webbrowser.open(url)
    except Exception:
        log.exception("Adresse oeffnen")
