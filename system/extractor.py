# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""SCS Extractor laden und benutzen; Einrichtung: entpacken und Kartenübersicht bauen."""
import logging, hashlib, io, json, os, shutil, subprocess, sys, time, zipfile

from kern.kartenindex import baue_index, speichere_index
from system.netz import MAX_JSON, MAX_PROGRAMM, _hole
from system.pfade import KEIN_FENSTER, daten_ordner, index_pfad, sha256_datei, unterordner
from spiel.dlc import quelle_dlc
from system.spielsuche import dlc_dateien, fingerabdruck, karten_archive, pruefe_spielordner

log = logging.getLogger("completionist")


EXTRACTOR_REPO = "sk-zk/Extractor"


# Feste, mit Completionist getestete Fassung des Entpack-Werkzeugs (nicht einfach "die neueste"):
# eine neue Fassung des Werkzeugs kann sich anders verhalten. Zum Wechseln Version und Pruefsumme
# gemeinsam aendern (der GitHub-Ablauf "Extractor pruefen" zeigt beides an).
EXTRACTOR_VERSION = "2026-11-27"


EXTRACTOR_SHA256 = "d51032ddb98222f7a01c3e7f9dbe4b3e7c419a9ca9e2404f6616853de5dbd702"   # extractor-2026-11-27-win-x64.zip


# Pruefsumme der extractor.exe aus dieser ZIP; wird vor jedem Benutzen geprueft
EXTRACTOR_EXE_SHA256 = "1194383359e6b347f21e38ffcc5e5692e69b2b5ab1889ea4bce58720ad95bb1e"


EXTRACTOR_SEITE = "https://github.com/%s/releases" % EXTRACTOR_REPO


KARTE_TEIL = ["/map/europe"]


DEF_TEILE = ["/def/city", "/def/country", "/def/world", "/def/photo_album"]


LOKAL_TEILE = ["/locale/de_de", "/locale/en_us", "/locale/en_gb"]


PLATZ_BENOETIGT = 3 * 1024 ** 3          # vorsichtige Schaetzung; der echte Bedarf wird protokolliert


def werkzeug_ordner():
    return unterordner("werkzeug")


def finde_extractor(einst=None):
    """Pfad des Extractors oder None. Benutzt wird nur eine unveraenderte Datei: das selbst gewaehlte Werkzeug,
    solange es noch genau die gewaehlte Datei ist, sonst die heruntergeladene mit der festen Pruefsumme."""
    einst = einst or {}
    eigen = einst.get("extractor_eigen")
    if eigen and os.path.isfile(eigen):
        try:
            if sha256_datei(eigen) == einst.get("extractor_eigen_sha256"):
                return eigen
        except OSError:
            pass
        log.warning("Selbst gewaehlter Extractor wurde veraendert oder ist nicht lesbar, wird nicht benutzt: %s", eigen)
    p = os.path.join(werkzeug_ordner(), "extractor.exe")
    if os.path.isfile(p):
        try:
            if sha256_datei(p) == EXTRACTOR_EXE_SHA256:
                return p
        except OSError:
            pass
        log.warning("Heruntergeladener Extractor ist veraendert, veraltet oder nicht lesbar, wird nicht benutzt")
    return None


def lade_extractor():
    """Laedt die festgelegte Windows-Fassung von der offiziellen GitHub-Seite des Extractors und prueft sie."""
    version = EXTRACTOR_VERSION
    rel = json.loads(_hole("https://api.github.com/repos/%s/releases/tags/%s" % (EXTRACTOR_REPO, version), MAX_JSON, 30,
                           "application/vnd.github+json"))
    assets = rel.get("assets", [])
    wahl = [a for a in assets if "win" in a["name"].lower() and a["name"].lower().endswith((".zip", ".exe"))] or \
           [a for a in assets if a["name"].lower().endswith(".exe")]
    if not wahl:
        raise RuntimeError("Keine Windows-Datei in der Extractor-Version %s gefunden (%s)." % (version, EXTRACTOR_SEITE))
    a = wahl[0]
    daten = _hole(a["browser_download_url"], MAX_PROGRAMM, 300)
    pruef = hashlib.sha256(daten).hexdigest()
    github = (a.get("digest") or "").split(":")[-1].lower()       # Pruefsumme, die GitHub selbst angibt
    if pruef != EXTRACTOR_SHA256 or (github and pruef != github):
        raise RuntimeError("Pruefsumme des Extractors stimmt nicht. Download abgebrochen.")
    log.info("Extractor %s (%s) SHA-256 %s", version, a["name"], pruef)
    ziel = werkzeug_ordner()
    if a["name"].lower().endswith(".exe"):
        with open(os.path.join(ziel, "extractor.exe"), "wb") as fh:
            fh.write(daten)
    else:
        geschrieben = set()
        with zipfile.ZipFile(io.BytesIO(daten)) as z:
            for n in z.namelist():
                b = os.path.basename(n)                # nur der Dateiname: nichts landet ausserhalb von ziel
                if not b or n.endswith("/") or b.lower() in geschrieben:
                    continue                           # gleichnamige Datei aus einem Unterordner nie drueber
                if b.lower() == "extractor.exe" or b.lower().startswith(("license", "readme")) \
                        or b.lower().endswith((".dll", ".json")):
                    geschrieben.add(b.lower())
                    with open(os.path.join(ziel, b), "wb") as fh:
                        fh.write(z.read(n))
    with open(os.path.join(ziel, "QUELLE.txt"), "w", encoding="utf-8") as fh:
        fh.write("SCS Extractor von %s\nVersion: %s\nDatei: %s\nSHA-256: %s\nLizenz: GPL-2.0 (siehe LICENSE in "
                 "diesem Ordner)\nQuellcode: https://github.com/%s\nGeladen am: %s\n"
                 % (EXTRACTOR_SEITE, rel.get("tag_name", "?"), a["name"], pruef, EXTRACTOR_REPO,
                    time.strftime("%Y-%m-%d %H:%M")))
    p = os.path.join(ziel, "extractor.exe")
    if not os.path.isfile(p):
        raise RuntimeError("extractor.exe war nicht im Download enthalten.")
    log.info("Extractor geladen: %s (%s)", rel.get("tag_name"), a["name"])
    return p


def _starte(exe, args, timeout=3600):
    befehl = [exe] + args
    if exe.lower().endswith(".py"):
        befehl = [sys.executable] + befehl
    return subprocess.run(befehl, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout,
                          creationflags=KEIN_FENSTER)


def extractor_kann_filter(exe):
    try:
        r = _starte(exe, ["--help"], 60)
        return b"--filter" in r.stdout
    except Exception:
        return False


def entpacke(exe, archiv, ziel, teile, extra=()):
    """Entpackt die Teile; liefert True, wenn der Extractor ohne Fehlercode durchlief."""
    r = _starte(exe, [archiv, "--partial=" + ",".join(teile), "--dest=" + ziel] + list(extra))
    if r.returncode == 0:
        return True
    log.warning("Extractor (%s) meldete Code %s: %s", os.path.basename(archiv), r.returncode,
                r.stdout[-400:].decode("utf-8", "replace"))
    ok = True
    for tl in teile:                               # einzeln versuchen, falls die Komma-Liste nicht klappt
        r = _starte(exe, [archiv, "--partial=" + tl, "--dest=" + ziel] + list(extra))
        if r.returncode != 0:
            ok = False
            log.warning("Extractor (%s, %s) meldete Code %s", os.path.basename(archiv), tl, r.returncode)
    return ok


def archiv_entpacken(exe, name, pfad, ziel, filtern):
    """Karte, Definitionen und Namen aus einem Archiv. Liefert (ok, filtern): ok False, wenn der Extractor einen
    Fehler meldete; filtern wird False, wenn der Filter bei base_map.scs nichts lieferte."""
    if filtern:
        ok = entpacke(exe, pfad, ziel, KARTE_TEIL, ["--filter=*.base"])
        if name == "base_map.scs" and not _hat_base(ziel):
            log.warning("Filter lieferte keine Kartendateien, entpacke ohne Filter")
            filtern = False
            ok = entpacke(exe, pfad, ziel, KARTE_TEIL)
        ok = entpacke(exe, pfad, ziel, DEF_TEILE + LOKAL_TEILE) and ok
    else:
        ok = entpacke(exe, pfad, ziel, KARTE_TEIL + DEF_TEILE + LOKAL_TEILE)
    return ok, filtern


def unbekannte_karten_dlcs(exe, spielordner, probe, filtern, fortschritt=lambda n, gesamt: None):
    """DLC-Dateien, die Completionist nicht kennt, aber Kartendaten enthalten (z. B. ein neues Land). Lackierungen
    und Zubehoer haben keine und werden nicht gemeldet. Fehler beim Pruefen zaehlen nicht als Kartendaten."""
    erg = []
    pruefen = [f for f in dlc_dateien(spielordner) if quelle_dlc(f) is None]
    for n, f in enumerate(pruefen, 1):
        fortschritt(n, len(pruefen))
        shutil.rmtree(probe, ignore_errors=True)
        try:
            _starte(exe, [os.path.join(spielordner, f), "--partial=" + KARTE_TEIL[0], "--dest=" + probe]
                    + (["--filter=*.base"] if filtern else []), timeout=600)
            if _hat_base(probe):
                erg.append(f)
        except Exception:
            log.info("DLC-Datei %s nicht geprueft", f, exc_info=True)
        finally:
            shutil.rmtree(probe, ignore_errors=True)
    if erg:
        log.warning("Unbekannte DLC-Dateien mit Kartendaten: %s", ", ".join(erg))
    return erg


def nur_base_behalten(ordner):
    """Von der Karte werden nur die .base-Dateien gebraucht. Der Rest wird sofort geloescht."""
    for wurzel, _, fs in os.walk(ordner):
        if "europe" in wurzel.replace("\\", "/").lower().split("/"):
            for f in fs:
                if not f.lower().endswith(".base"):
                    try:
                        os.remove(os.path.join(wurzel, f))
                    except OSError:
                        pass


def _hat_base(p):
    return any(f.lower().endswith(".base") for _, _, fs in os.walk(p) for f in fs)


def ordner_groesse(p):
    n = 0
    for wurzel, _, fs in os.walk(p):
        for f in fs:
            try:
                n += os.path.getsize(os.path.join(wurzel, f))
            except OSError:
                pass
    return n


def einrichten(spielordner, fortschritt, exe):
    """fortschritt(anteil, info). Liefert den gebauten Index. Temporaere Daten werden immer geloescht."""
    if pruefe_spielordner(spielordner) is not None:
        raise RuntimeError("Kein ETS2-Spielordner: %s" % spielordner)
    if not exe or not os.path.isfile(exe):
        raise RuntimeError("Extractor fehlt.")
    archive = karten_archive(spielordner)
    temp = os.path.join(daten_ordner(), "temp")
    shutil.rmtree(temp, ignore_errors=True)        # Reste eines abgebrochenen Laufs
    os.makedirs(temp, exist_ok=True)               # (blieb etwas gesperrt stehen, wird es ueberschrieben)
    spitze = 0
    try:
        filtern = extractor_kann_filter(exe)
        log.info("Einrichtung: %d Archive, Extractor %s, Filter %s", len(archive), exe, "ja" if filtern else "nein")
        entpack_fehler = []                        # Archive, bei denen der Extractor einen Fehler meldete
        for n, (name, pfad, _dlc) in enumerate(archive, 1):
            fortschritt(0.40 * (n - 1) / len(archive), ("entpacken", name, n, len(archive)))
            ziel = os.path.join(temp, os.path.splitext(name)[0])
            ok, filtern = archiv_entpacken(exe, name, pfad, ziel, filtern)
            if not ok:
                entpack_fehler.append(name)
            spitze = max(spitze, ordner_groesse(temp))
            nur_base_behalten(ziel)
            if (name == "base_map.scs" or _dlc) and not _hat_base(ziel):
                if name == "base_map.scs":
                    raise RuntimeError("Die Karte konnte nicht entpackt werden (%s). Ist der Extractor aktuell?"
                                       % name)
                log.warning("Aus %s wurden keine Kartendateien entpackt; die Strassen dieses DLCs fehlen", name)
        if entpack_fehler:
            log.warning("Nicht vollstaendig entpackt: %s (Namen oder Trophaeen koennen fehlen)",
                        ", ".join(entpack_fehler))
        unbekannt = unbekannte_karten_dlcs(
            exe, spielordner, os.path.join(temp, "_probe"), filtern,
            lambda n, g: fortschritt(0.40 + 0.05 * (n - 1) / g, ("dlc", n, g)))
        ordner = [os.path.join(temp, d) for d in sorted(os.listdir(temp)) if os.path.isdir(os.path.join(temp, d))]
        if not any("europe" in dirs for o in ordner for _, dirs, _ in os.walk(o)):
            raise RuntimeError("Nach dem Entpacken wurde keine Karte gefunden. Ist der Extractor aktuell?")
        log.info("Entpackt: hoechster Platzbedarf %.2f GB", spitze / 1024 ** 3)

        def fs(anteil, info):
            fortschritt(0.45 + 0.55 * anteil, ("index", info))
        diagnose = []
        index = baue_index(temp, ordner, fortschritt=fs, quellen=fingerabdruck(spielordner), diagnose=diagnose)
        index["dlc_dateien"] = dlc_dateien(spielordner)   # fuer den Hinweis auf spaeter neu installierte DLCs
        index["dlc_karte_unbekannt"] = unbekannt          # schon beim Einlesen vorhandene, unbekannte Karten-DLCs
        index["entpack_fehler"] = entpack_fehler
        try:
            dpfad = os.path.join(daten_ordner(), "diagnose_karte.txt")
            with open(dpfad, "w", encoding="utf-8") as fh:
                fh.write("\n".join(diagnose) + "\n")
            log.info("Karten-Diagnose geschrieben: %s", dpfad)
        except OSError as e:
            log.warning("Karten-Diagnose nicht geschrieben: %s", e)
        speichere_index(index, index_pfad())
        log.info("Index gebaut: %d Laender, %d Objekte, %d Staedte ohne Flaeche",
                 len(index["laender"]), index["anzahl_objekte"], len(index["ohne_flaeche"]))
        return index
    finally:
        shutil.rmtree(temp, ignore_errors=True)
