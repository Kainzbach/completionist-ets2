# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Spiel und Profile finden, Spielordner prüfen, Kartenarchive, Fingerabdruck der Spieldateien."""
import logging, os, re, shutil

from spiel.dlc import KARTEN_DLCS, quelle_dlc
from spiel.spielstand import profil_anzeigename


log = logging.getLogger("completionist")


GRUND_ARCHIVE = ["base_map.scs", "base.scs", "base_share.scs", "def.scs", "locale.scs"]


def dokumente_ordner():
    if os.name == "nt":
        try:
            import ctypes
            buf = ctypes.create_unicode_buffer(260)
            if ctypes.windll.shell32.SHGetFolderPathW(None, 5, None, 0, buf) == 0:   # CSIDL_PERSONAL
                return buf.value
        except Exception:
            log.info("Dokumente-Ordner nicht ueber Windows ermittelt", exc_info=True)
    return os.path.join(os.path.expanduser("~"), "Documents")


def _steam_wurzeln():
    wurzeln = []
    if os.name == "nt":
        try:
            import winreg
            for hive, pfad in ((winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam"),
                               (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Valve\Steam")):
                try:
                    with winreg.OpenKey(hive, pfad) as k:
                        for name in ("SteamPath", "InstallPath"):
                            try:
                                wurzeln.append(winreg.QueryValueEx(k, name)[0])
                            except OSError:
                                pass
                except OSError:
                    pass
        except ImportError:
            pass
        wurzeln += [r"C:\Program Files (x86)\Steam", r"C:\Program Files\Steam"]
    else:
        wurzeln += [os.path.expanduser("~/.steam/steam"), os.path.expanduser("~/.local/share/Steam")]
    return [os.path.normpath(w) for w in wurzeln]


def _steam_bibliotheken():
    bib = []
    for wz in _steam_wurzeln():
        if wz not in bib:
            bib.append(wz)
        vdf = os.path.join(wz, "steamapps", "libraryfolders.vdf")
        try:
            with open(vdf, encoding="utf-8", errors="replace") as fh:
                inhalt = fh.read()
            for p in re.findall(r'"path"\s+"([^"]+)"', inhalt):
                p = os.path.normpath(p.replace("\\\\", "\\"))
                if p not in bib:
                    bib.append(p)
        except OSError:
            pass
    return bib


def pruefe_spielordner(p):
    """None = in Ordnung, sonst ein Grund: 'leer', 'fehlt', 'profilordner', 'falsch', 'ats', 'unterordner'."""
    if not p:
        return "leer"
    if not os.path.isdir(p):
        return "fehlt"
    tief = p.replace("\\", "/").lower()
    # zuerst ATS ausschliessen: American Truck Simulator hat dieselben Grunddateien wie ETS2
    if os.path.isfile(os.path.join(p, "bin", "win_x64", "amtrucks.exe")) or "american truck simulator" in tief:
        return "ats"
    if any(os.path.isfile(os.path.join(p, a)) for a in ("def.scs", "base.scs")):
        return None
    if os.path.isdir(os.path.join(p, "profiles")) or tief.endswith("/profiles") or "/profiles/" in tief \
            or os.path.isfile(os.path.join(p, "config.cfg")):
        return "profilordner"
    oben = os.path.dirname(os.path.dirname(p))
    if os.path.isfile(os.path.join(oben, "def.scs")):
        return "unterordner"                       # z. B. bin\win_x64 gewaehlt
    return "falsch"


def unterordner_korrigieren(p):
    oben = os.path.dirname(os.path.dirname(p))
    return oben if os.path.isfile(os.path.join(oben, "def.scs")) else p


def finde_spielordner():
    for b in _steam_bibliotheken():
        p = os.path.join(b, "steamapps", "common", "Euro Truck Simulator 2")
        if pruefe_spielordner(p) is None:
            return p
    return None


def finde_profile():
    """[(Ordner, Anzeigename, Profil-ID)] lokaler Profile, neuestes zuerst."""
    basis = os.path.join(dokumente_ordner(), "Euro Truck Simulator 2", "profiles")
    erg = []
    if os.path.isdir(basis):
        for d in os.listdir(basis):
            p = os.path.join(basis, d)
            if os.path.isdir(os.path.join(p, "save")):
                erg.append((os.path.getmtime(p), p, profil_anzeigename(p), d))
    return [(p, n, d) for _, p, n, d in sorted(erg, reverse=True)]


def finde_cloud_profile():
    """[(Anzeigename, Profil-ID)] der Profile, die in der Steam Cloud liegen und deshalb nicht unterstützt werden.
    Ein Cloud-Profil hat im Dokumente-Ordner nur einen kleinen lokalen Teil unter "steam_profiles"
    (Steuerung, Grafik). Die Cloud-Ordner von Steam (userdata) werden dafür nicht gelesen.
    Profile, die es (nach dem Umstellen) auch lokal unter "profiles" gibt, zählen nicht."""
    basis = os.path.join(dokumente_ordner(), "Euro Truck Simulator 2")
    lokal = {d for _, _, d in finde_profile()}
    erg = []
    sp = os.path.join(basis, "steam_profiles")
    if os.path.isdir(sp):
        for d in sorted(os.listdir(sp)):
            if os.path.isdir(os.path.join(sp, d)) and d not in lokal:
                erg.append((profil_anzeigename(os.path.join(sp, d)), d))
    return erg


def karten_archive(spielordner):
    """Archive mit Karte, Definitionen oder Namen: [(Dateiname, Pfad, DLC oder None)]."""
    erg = []
    for a in GRUND_ARCHIVE:
        p = os.path.join(spielordner, a)
        if os.path.isfile(p):
            erg.append((a, p, None))
    for f in sorted(os.listdir(spielordner)):
        if f.lower().startswith("dlc_") and f.lower().endswith(".scs"):
            d = quelle_dlc(f)
            if d in KARTEN_DLCS:
                erg.append((f, os.path.join(spielordner, f), d))
    return erg


def fingerabdruck(spielordner):
    return {a: [os.path.getsize(p), int(os.path.getmtime(p))] for a, p, _ in karten_archive(spielordner)}


def dlc_dateien(spielordner):
    """Alle dlc_*.scs im Spielordner (kleingeschrieben, sortiert). Wird beim Einlesen der Karte gemerkt."""
    try:
        return sorted(f.lower() for f in os.listdir(spielordner)
                      if f.lower().startswith("dlc_") and f.lower().endswith(".scs"))
    except OSError:
        return []


def neue_dlc_dateien(spielordner, beim_einlesen):
    """DLC-Dateien, die seit dem Einlesen der Karte dazugekommen sind und die Completionist nicht als Karten-DLC
    kennt (z. B. ein neuer Karten-DLC). beim_einlesen None (aeltere Kartenuebersicht): keine Aussage moeglich."""
    if beim_einlesen is None:
        return []
    bekannt = set(beim_einlesen)
    return [f for f in dlc_dateien(spielordner) if f not in bekannt and quelle_dlc(f) is None]


def index_passt(index, spielordner):
    """False, wenn sich Spieldateien (Update oder DLC) seit der Einrichtung geaendert haben. Laesst es sich
    nicht pruefen (Spielordner fehlt oder ist gerade gesperrt, z. B. waehrend Steam aktualisiert), gilt der
    Index als passend; das steht im Protokoll."""
    q = (index or {}).get("quellen") or {}
    if not q or not spielordner or not os.path.isdir(spielordner):
        log.info("Kartenuebersicht: Abgleich mit den Spieldateien nicht moeglich (Ordner: %s)", spielordner)
        return True
    try:
        return q == fingerabdruck(spielordner)
    except OSError as f:
        log.warning("Kartenuebersicht: Spieldateien nicht lesbar, Abgleich uebersprungen: %s", f)
        return True


def freier_platz(p):
    try:
        return shutil.disk_usage(p).free
    except OSError:
        return None
