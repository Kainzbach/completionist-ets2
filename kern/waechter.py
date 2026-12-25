# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Überwachung: findet Completionist-Speicherstände, prüft sie nach jedem Speichern und deckt auf."""
import contextlib, logging, hashlib, os, time

from kern.aufdecken import bearbeite
from kern.kartenindex import sicht
from kern.regeln import Fortschritt, STANDARD_PRAEFIX, land_fehlt, neu_seit, neu_text, regeln_aus, stand, zusammenfassung
from kern.sicherungen import Sicherungen
from spiel.dlc import DLC_NAMEN, KARTEN_DLCS, aktive_dlcs, mod_warnungen, mods_aus
from spiel.spielstand import SpielstandFehler, lese_spielstand, lies_album, lies_info, profil_anzeigename, spielstand_vollstaendig
from system.pfade import atomar_schreiben, json_lesen, json_schreiben
from system.spielsuche import neue_dlc_dateien

log = logging.getLogger("completionist")


STAND_VERSION = 1          # Aufbau von letzter_stand.json (unabhaengig von der Kartenuebersicht)


def _hash(text):
    """Nur zum Erkennen von Aenderungen, keine Sicherheitsfunktion."""
    return hashlib.sha1(text.encode("utf-8"), usedforsecurity=False).hexdigest()


def _kodieren(o):
    """Mengen und Tupel JSON-tauglich machen (fuer den gespeicherten letzten Stand)."""
    if isinstance(o, set):
        return {"__menge__": sorted((_kodieren(x) for x in o), key=lambda x: (str(type(x)), str(x)))}
    if isinstance(o, tuple):
        return {"__tupel__": [_kodieren(x) for x in o]}
    if isinstance(o, dict):
        return {k: _kodieren(v) for k, v in o.items()}
    if isinstance(o, list):
        return [_kodieren(x) for x in o]
    return o


def _dekodieren(o):
    if isinstance(o, dict):
        if "__menge__" in o:
            return {_dekodieren(x) for x in o["__menge__"]}
        if "__tupel__" in o:
            return tuple(_dekodieren(x) for x in o["__tupel__"])
        return {k: _dekodieren(v) for k, v in o.items()}
    if isinstance(o, list):
        return [_dekodieren(x) for x in o]
    return o


def finde_plaetze(profile, praefix):
    """Alle Speicherstaende, deren Name mit praefix beginnt: [(Schluessel, Profilordner, Platzordner, Name)]."""
    erg = []
    p = praefix.strip().lower()
    for prof in profile:
        sv = os.path.join(prof, "save")
        if not os.path.isdir(sv):
            continue
        for d in sorted(os.listdir(sv)):
            o = os.path.join(sv, d)
            if not os.path.isdir(o) or not os.path.isfile(os.path.join(o, "game.sii")):
                continue
            name = (lies_info(o)[0] or "").strip()
            if p and name.lower().startswith(p):
                erg.append(("%s/%s" % (os.path.basename(prof), d), prof, o, name))
    return erg


def liste_spielstaende(profile):
    """Normale Speicherstaende (keine Autosaves), neuester zuerst: [(mtime, Pfad, Profilname, Name)]."""
    erg = []
    for prof in profile:
        sv = os.path.join(prof, "save")
        if not os.path.isdir(sv):
            continue
        for d in os.listdir(sv):
            g = os.path.join(sv, d, "game.sii")
            if d.lower().startswith(("autosave", "multiplayer")) or not os.path.isfile(g):
                continue
            erg.append((os.path.getmtime(g), g, profil_anzeigename(prof), lies_info(os.path.dirname(g))[0] or d))
    return sorted(erg, reverse=True)


def vorschau(index, spielstand_pfad, regeln):
    """Fuer den Assistenten: wie viele Staedte/Laender wuerden beim ersten Mal aufgedeckt?"""
    ordner = os.path.dirname(spielstand_pfad)
    prof = os.path.dirname(os.path.dirname(ordner))
    _, abh = lies_info(ordner)
    ans = sicht(index, aktive_dlcs(abh))
    f = Fortschritt(lese_spielstand(spielstand_pfad), lies_album(os.path.join(prof, "album", "landmarks.sii")))
    staedte = len([s for s in f.besucht if s in ans["staedte"]])
    laender = [l for l, ld in ans["laender"].items()
               if any(s in f.besucht for s in ld["staedte"]) and not land_fehlt(ld, f, regeln)]
    return staedte, laender


class Waechter:
    """Beobachtet alle Completionist-Speicherstaende aller Profile. schritt() liefert Ereignisse."""

    def __init__(self, profile_quelle, index, einstellungen, datenordner, index_pruefen=None):
        self.profile_quelle = profile_quelle      # Funktion -> Liste der Profilordner
        self.index = index
        self.einst = einstellungen                # Funktion -> aktuelles Einstellungs-Woerterbuch
        self.datenordner = datenordner
        self.index_pruefen = index_pruefen or (lambda: True)
        self.sich = Sicherungen(os.path.join(datenordner, "sicherungen"))
        self.zustand_pfad = os.path.join(datenordner, "zustand.json")
        try:
            self.zustand = json_lesen(self.zustand_pfad)
        except (OSError, ValueError):
            self.zustand = {}
        self.plaetze = None
        self._mods_gemeldet = {}
        self.stempel = {}
        self._neu_pruefen = False
        self.schreibsperre = None         # Mindestversion (von der Update-Suche): dann nichts in Spielstaende schreiben
        # letzter bekannter Stand je Speicherplatz; wird dauerhaft gespeichert, damit nach einem Neustart
        # (Update, PC neu gestartet) Fotos/Videos von davor trotzdem als neu gemeldet werden
        self.vorher_pfad = os.path.join(datenordner, "letzter_stand.json")
        self.vorher = {}
        try:
            d = json_lesen(self.vorher_pfad)
            if d.get("stand_version", 1) == STAND_VERSION:
                self.vorher = {k: _dekodieren(v) for k, v in d.get("plaetze", {}).items()}
        except (OSError, ValueError, AttributeError, TypeError):
            self.vorher = {}

    def _vorher_setzen(self, key, wert):
        self.vorher[key] = wert
        try:
            json_schreiben(self.vorher_pfad, {"stand_version": STAND_VERSION,
                                              "plaetze": {k: _kodieren(v) for k, v in self.vorher.items()
                                                          if v is not None}})
        except (OSError, TypeError, ValueError):
            log.exception("Letzter Stand konnte nicht gespeichert werden")

    def _zustand_speichern(self):
        json_schreiben(self.zustand_pfad, self.zustand)

    def regeln(self):
        return regeln_aus(self.einst())

    def _laden(self, prof, ordner, gemeldet=()):
        """(Text, Fortschritt, Sicht, Warnungen, Hinweis-Schluessel). gemeldet: Hinweise ("mod:Name",
        "dlc:datei.scs"), die fuer diesen Spielstand schon gezeigt wurden und nicht noch einmal kommen sollen."""
        _, abh = lies_info(ordner)
        aktiv = aktive_dlcs(abh)
        mods = mods_aus(abh)
        if self._mods_gemeldet.get(ordner) != mods:      # einmal je Änderung ins Protokoll (für Problemberichte)
            self._mods_gemeldet[ordner] = mods
            log.info("%s/%s: aktive Mods: %s", os.path.basename(prof), os.path.basename(ordner),
                     ", ".join(mods) if mods else "keine")
        text = lese_spielstand(os.path.join(ordner, "game.sii"))
        f = Fortschritt(text, lies_album(os.path.join(prof, "album", "landmarks.sii")))
        w, hinweise = self._warnungen(aktiv, abh, gemeldet)
        return text, f, sicht(self.index, aktiv), w, hinweise

    def _warnungen(self, aktiv, abh, gemeldet=()):
        """Warnungen fuer die Letzte Pruefung und die Schluessel der einmaligen Hinweise (siehe _laden)."""
        schon = set(gemeldet)
        w = []
        if aktiv is not None:
            fehlt = sorted(d for d in aktiv & KARTEN_DLCS if d not in set(self.index.get("index_dlcs", [])))
            if fehlt:
                w.append(("dlc_fehlt_im_index", ", ".join(DLC_NAMEN.get(d, d) for d in fehlt)))
        neu = neue_dlc_dateien(self.einst().get("spielordner") or "", self.index.get("dlc_dateien"))
        if [d for d in neu if "dlc:" + d not in schon]:
            w.append(("dlc_unbekannt", ", ".join(d for d in neu if "dlc:" + d not in schon)))
        karte_unbekannt = [d for d in self.index.get("dlc_karte_unbekannt") or [] if "dlc:" + d not in schon]
        if karte_unbekannt:
            w.append(("dlc_karte_unbekannt", ", ".join(karte_unbekannt)))
        entpack = [a for a in self.index.get("entpack_fehler") or [] if "entpack:" + a not in schon]
        if entpack:
            w.append(("entpack_fehler", ", ".join(entpack)))
        mods = mods_aus(abh)
        w.extend(mod_warnungen(mods, {s[4:] for s in schon if s.startswith("mod:")}))
        return w, (["dlc:" + d for d in neu + list(self.index.get("dlc_karte_unbekannt") or [])]
                   + ["entpack:" + a for a in self.index.get("entpack_fehler") or []] + ["mod:" + m for m in mods])

    def alles_neu_pruefen(self):
        """Beim naechsten Durchlauf alle Staende neu pruefen (z. B. nach geaenderten Regeln)."""
        self._neu_pruefen = True

    def plaetze_aktuell(self):
        return finde_plaetze(self.profile_quelle(), self.einst().get("praefix", STANDARD_PRAEFIX))

    def schritt(self, sperre=None):
        """Ein Durchlauf: geaenderte Speicherstaende finden und bearbeiten. sperre (optional) wird nur fuer das
        Bearbeiten gehalten, nicht fuer das Warten, bis das Spiel fertig geschrieben hat."""
        sperre = sperre or contextlib.nullcontext()
        if self._neu_pruefen:
            self._neu_pruefen = False
            self.stempel.clear()
            for z in self.zustand.values():
                z["hash"] = None
        ev = []
        plaetze = self.plaetze_aktuell()
        with sperre:
            if self.plaetze is None or [p[0] for p in plaetze] != [p[0] for p in self.plaetze]:
                ev.append({"typ": "plaetze", "plaetze": [(p[0], profil_anzeigename(p[1]), p[3]) for p in plaetze]})
                for key, prof, ordner, name in plaetze:
                    if key not in self.vorher:
                        try:
                            _, f, ans, _, _ = self._laden(prof, ordner)
                            self._vorher_setzen(key, stand(f, ans, self.regeln()))
                        except Exception:
                            self.vorher[key] = None
            self.plaetze = plaetze
        geaendert = []
        for platz in plaetze:
            stp = self._stempel(os.path.join(platz[2], "game.sii"))
            if stp is not None and self.stempel.get(platz[0]) != stp:
                geaendert.append((platz, stp))
        if geaendert:
            time.sleep(1.5)                       # warten, bis das Spiel fertig geschrieben hat
        for (key, prof, ordner, name), stp in geaendert:
            if self._stempel(os.path.join(ordner, "game.sii")) != stp:
                continue                          # schreibt noch: naechster Durchlauf
            with sperre:
                try:
                    e = self._bearbeite_platz(key, prof, ordner, name, stp)
                except Exception as fehler:       # unerwartet: einmal melden, erst nach erneutem Speichern wieder
                    log.exception("Unerwarteter Fehler %s", key)
                    self.stempel[key] = stp
                    e = {"typ": "fehler", "art": "bearbeiten", "platz": key, "name": name, "text": str(fehler)}
            if e:
                ev.append(e)
        return ev

    @staticmethod
    def _stempel(g):
        try:
            st = os.stat(g)
            return (st.st_mtime, st.st_size)
        except OSError:
            return None

    def _bearbeite_platz(self, key, prof, ordner, name, stp):
        """Prueft einen gespeicherten Stand und deckt auf. stp: (Aenderungszeit, Groesse) beim Einlesen. Der Stempel
        wird nur gemerkt, wenn der Stand fertig behandelt ist (auch bei Fehlern: dann erst nach dem naechsten
        Speichern ein neuer Versuch, nicht alle paar Sekunden)."""
        g = os.path.join(ordner, "game.sii")
        self.stempel[key] = stp
        try:
            gemeldet = self.zustand.get(key, {}).get("hinweise_gemeldet", [])
            text, f, ans, warn, hinweise = self._laden(prof, ordner, gemeldet)
        except SpielstandFehler as fehler:
            log.warning("%s: %s", key, fehler)
            return {"typ": "fehler", "art": fehler.art, "platz": key, "name": name}
        except Exception as fehler:
            log.exception("Lesefehler %s", key)
            return {"typ": "fehler", "art": "lesen", "platz": key, "name": name, "text": str(fehler)}
        if not spielstand_vollstaendig(text):
            # Das Spiel schreibt vermutlich noch. Nichts anfassen; sobald die Datei fertig ist, aendert sie sich
            # erneut und wird dann geprueft. Bleibt sie so, wird es einmal gemeldet.
            log.warning("%s: Spielstand unvollstaendig, wird beim naechsten Speichern erneut geprueft", key)
            return {"typ": "fehler", "art": "unvollstaendig", "platz": key, "name": name}
        h = _hash(text)
        z = self.zustand.get(key, {})
        if z.get("hash") == h:
            return None                            # schon bearbeitet oder eigene Aenderung
        if not self.index_pruefen():
            return {"typ": "neu_einrichten", "platz": key, "name": name}
        regeln = self.regeln()
        erstes_mal = not z.get("bearbeitet")
        try:
            text_neu, st_auf, la_auf, n_firmen = bearbeite(text, ans, f.album, regeln, f)
        except Exception as fehler:
            log.exception("Bearbeitungsfehler %s", key)
            return {"typ": "fehler", "art": "bearbeiten", "platz": key, "name": name, "text": str(fehler)}
        jetzt = stand(f, ans, regeln)
        neu = neu_seit(self.vorher.get(key), jetzt)
        sicherung = None
        if text_neu is not None and (len(text_neu) < len(text) or not spielstand_vollstaendig(text_neu)):
            # Completionist fuegt nur hinzu. Ein kuerzeres oder unvollstaendiges Ergebnis heisst: beim Lesen ist
            # etwas schiefgegangen. Dann wird nicht geschrieben. (Aeltere Staende ins Completionist-Fach zu
            # speichern ist davon nicht betroffen: verglichen wird nur das Gelesene mit dem zu Schreibenden.)
            log.error("%s: Ergebnis unplausibel (gelesen %d, neu %d Zeichen), nicht geschrieben",
                      key, len(text), len(text_neu))
            return {"typ": "fehler", "art": "bearbeiten", "platz": key, "name": name,
                    "text": "Ergebnis unplausibel, Spielstand nicht veraendert"}
        if text_neu is not None and self.schreibsperre:
            log.warning("%s: nicht geschrieben, Version aelter als Mindestversion %s", key, self.schreibsperre)
            return {"typ": "fehler", "art": "veraltet", "platz": key, "name": name}
        if text_neu is not None:
            if self._stempel(g) != stp:
                # Das Spiel hat waehrend der Bearbeitung neu gespeichert: nichts schreiben, sonst ginge der neuere
                # Stand verloren. Der naechste Durchlauf bearbeitet ihn.
                log.info("%s: waehrend der Bearbeitung neu gespeichert, wird erneut geprueft", key)
                self.stempel.pop(key, None)
                return None
            sicherung, neu_angelegt = self.sich.anlegen(
                key, g, {"staedte": st_auf, "laender": la_auf, "art": "vor_aufdecken", **zusammenfassung(f, jetzt)})
            try:
                atomar_schreiben(g, text_neu.encode("utf-8"))
            except OSError as fehler:
                # z. B. Datei kurz vom Virenscanner gesperrt: die gerade angelegte Sicherung wieder entfernen und
                # erst beim naechsten Speichern erneut versuchen (der Stempel ist gesetzt)
                if neu_angelegt:
                    self.sich.entfernen(sicherung)
                log.warning("%s: Spielstand konnte nicht geschrieben werden: %s", key, fehler)
                return {"typ": "fehler", "art": "schreiben", "platz": key, "name": name, "text": str(fehler)}
            self.stempel[key] = self._stempel(g)
            jetzt = stand(Fortschritt(text_neu, f.album), ans, regeln)
            h = _hash(text_neu)
            log.info("%s: aufgedeckt Staedte=%s Laender=%s Firmen=%d (Sicherung %s)",
                     key, st_auf, la_auf, n_firmen, os.path.basename(sicherung))
        else:
            log.info("%s: geprueft, nichts aufzudecken", key)
        if neu:
            try:                                   # nur Protokoll: darf die Pruefung nie abbrechen
                log.info("%s: neu seit letzter Pruefung: %s", key, neu_text(neu))
            except Exception:
                log.exception("Protokollzeile fehlgeschlagen %s", key)
        alt = self.vorher.get(key) or {}
        komplett = sorted(set(la_auf) | {l for l, d in jetzt.items()
                                         if d["erledigt"] and not (alt.get(l) or {}).get("erledigt")})
        # gezeigte Hinweise (Mods, neue DLC-Dateien) merken: beim naechsten Speichern kommen sie nicht noch einmal
        self.zustand[key] = {"hash": h, "bearbeitet": True, "zeit": time.strftime("%Y-%m-%d %H:%M:%S"),
                             "hinweise_gemeldet": sorted(set(gemeldet) | set(hinweise))}
        self._zustand_speichern()
        self._vorher_setzen(key, jetzt)
        return {"typ": "gespeichert", "zeit": time.strftime("%H:%M"), "platz": key, "name": name,
                "profil": profil_anzeigename(prof), "erstes_mal": erstes_mal and text_neu is not None,
                "staedte": st_auf, "laender": komplett, "firmen": n_firmen, "neu": neu,
                "geschrieben": text_neu is not None, "stand": jetzt, "warnungen": warn, "sicherung": sicherung}

    def was_fehlt(self, key):
        for k, prof, ordner, name in (self.plaetze or self.plaetze_aktuell()):
            if k == key:
                text, f, ans, _, _ = self._laden(prof, ordner)
                regeln = self.regeln()
                return {land: land_fehlt(ld, f, regeln) | {"_video_stadt": ld["video_stadt"]}
                        for land, ld in ans["laender"].items() if any(s in f.besucht for s in ld["staedte"])}
        return None

    def stand_von(self, key):
        return self.vorher.get(key)

    def zurueckholen(self, key, sicherung_pfad):
        """Stellt eine Sicherung wieder her (vorher wird der aktuelle Stand gesichert)."""
        for k, prof, ordner, name in self.plaetze_aktuell():
            if k == key:
                g = os.path.join(ordner, "game.sii")
                meta = {"art": "vor_zurueckholen"}
                try:
                    _, f0, ans0, _, _ = self._laden(prof, ordner)
                    meta.update(zusammenfassung(f0, stand(f0, ans0, self.regeln())))
                except Exception:
                    log.warning("%s: Stand vor dem Zurueckholen nicht lesbar", key, exc_info=True)
                with open(sicherung_pfad, "rb") as fh:     # erst lesen: das Anlegen unten räumt alte Sicherungen auf
                    daten = fh.read()
                self.sich.anlegen(key, g, meta, schonen=sicherung_pfad)
                atomar_schreiben(g, daten)
                os.utime(g, None)
                text = lese_spielstand(g)
                self.zustand[key] = {"hash": _hash(text), "bearbeitet": True,
                                     "zeit": time.strftime("%Y-%m-%d %H:%M:%S"),
                                     "hinweise_gemeldet": self.zustand.get(key, {}).get("hinweise_gemeldet", [])}
                self._zustand_speichern()
                self.stempel[key] = self._stempel(g)
                try:
                    _, f, ans, _, _ = self._laden(prof, ordner)
                    self._vorher_setzen(key, stand(f, ans, self.regeln()))
                except Exception:
                    log.warning("%s: Stand nach dem Zurueckholen nicht lesbar", key, exc_info=True)
                log.info("%s: Sicherung zurueckgeholt (%s)", key, os.path.basename(sicherung_pfad))
                return True
        return False
