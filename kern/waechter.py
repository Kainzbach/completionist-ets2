# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Überwachung: findet Completionist-Speicherstände, prüft sie nach jedem Speichern und deckt auf."""
import logging, hashlib, json, os, time

from kern.aufdecken import bearbeite
from kern.kartenindex import sicht
from kern.regeln import Fortschritt, STANDARD_PRAEFIX, land_fehlt, neu_seit, neu_text, regeln_aus, stand, zusammenfassung
from kern.sicherungen import Sicherungen
from spiel.dlc import DLC_NAMEN, KARTEN_DLCS, aktive_dlcs, mod_warnungen, mods_aus
from spiel.spielstand import SpielstandFehler, lese_spielstand, lies_album, lies_info, profil_anzeigename, spielstand_vollstaendig
from system.pfade import json_lesen

log = logging.getLogger("completionist")


STAND_VERSION = 1          # Aufbau von letzter_stand.json (unabhaengig von der Kartenuebersicht)


def _hash(text):
    return hashlib.sha1(text.encode("utf-8")).hexdigest()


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
            tmp = self.vorher_pfad + ".neu"
            with open(tmp, "w", encoding="utf-8") as fh:
                json.dump({"stand_version": STAND_VERSION,
                           "plaetze": {k: _kodieren(v) for k, v in self.vorher.items() if v is not None}}, fh)
            os.replace(tmp, self.vorher_pfad)
        except (OSError, TypeError, ValueError):
            log.exception("Letzter Stand konnte nicht gespeichert werden")

    def _zustand_speichern(self):
        tmp = self.zustand_pfad + ".neu"
        with open(tmp, "w", encoding="utf-8") as fh:
            json.dump(self.zustand, fh)
        os.replace(tmp, self.zustand_pfad)

    def regeln(self):
        return regeln_aus(self.einst())

    def _laden(self, prof, ordner):
        _, abh = lies_info(ordner)
        aktiv = aktive_dlcs(abh)
        mods = mods_aus(abh)
        if self._mods_gemeldet.get(ordner) != mods:      # einmal je Änderung ins Protokoll (für Problemberichte)
            self._mods_gemeldet[ordner] = mods
            log.info("%s/%s: aktive Mods: %s", os.path.basename(prof), os.path.basename(ordner),
                     ", ".join(mods) if mods else "keine")
        text = lese_spielstand(os.path.join(ordner, "game.sii"))
        f = Fortschritt(text, lies_album(os.path.join(prof, "album", "landmarks.sii")))
        return text, f, sicht(self.index, aktiv), self._warnungen(aktiv, abh)

    def _warnungen(self, aktiv, abh):
        w = []
        if aktiv is not None:
            fehlt = sorted(d for d in aktiv & KARTEN_DLCS if d not in set(self.index.get("index_dlcs", [])))
            if fehlt:
                w.append(("dlc_fehlt_im_index", ", ".join(DLC_NAMEN.get(d, d) for d in fehlt)))
        w.extend(mod_warnungen(mods_aus(abh)))
        return w

    def plaetze_aktuell(self):
        return finde_plaetze(self.profile_quelle(), self.einst().get("praefix", STANDARD_PRAEFIX))

    def schritt(self):
        ev = []
        plaetze = self.plaetze_aktuell()
        schl = [p[0] for p in plaetze]
        if self.plaetze is None or schl != [p[0] for p in self.plaetze]:
            ev.append({"typ": "plaetze", "plaetze": [(p[0], profil_anzeigename(p[1]), p[3]) for p in plaetze]})
            for key, prof, ordner, name in plaetze:
                if key not in self.vorher:
                    try:
                        _, f, ans, _ = self._laden(prof, ordner)
                        self._vorher_setzen(key, stand(f, ans, self.regeln()))
                    except Exception:
                        self.vorher[key] = None
        self.plaetze = plaetze
        for key, prof, ordner, name in plaetze:
            g = os.path.join(ordner, "game.sii")
            try:
                st = os.stat(g)
            except OSError:
                continue
            stp = (st.st_mtime, st.st_size)
            if self.stempel.get(key) == stp:
                continue
            time.sleep(1.5)                       # warten, bis das Spiel fertig geschrieben hat
            try:
                st2 = os.stat(g)
            except OSError:
                continue
            if (st2.st_mtime, st2.st_size) != stp:
                continue
            e = self._bearbeite_platz(key, prof, ordner, name)
            self.stempel[key] = self._stempel(g)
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

    def _bearbeite_platz(self, key, prof, ordner, name):
        g = os.path.join(ordner, "game.sii")
        try:
            text, f, ans, warn = self._laden(prof, ordner)
        except SpielstandFehler as fehler:
            log.warning("%s: %s", key, fehler)
            return {"typ": "fehler", "art": fehler.art, "platz": key, "name": name}
        except Exception as fehler:
            log.exception("Lesefehler %s", key)
            return {"typ": "fehler", "art": "lesen", "platz": key, "name": name, "text": str(fehler)}
        if not spielstand_vollstaendig(text):
            # Das Spiel schreibt vermutlich noch. Nichts anfassen; sobald die Datei fertig ist, aendert sie sich
            # erneut und wird dann geprueft.
            log.warning("%s: Spielstand unvollstaendig, wird spaeter erneut geprueft", key)
            return None
        h = _hash(text)
        z = self.zustand.get(key, {})
        if z.get("hash") == h:
            return None                            # schon bearbeitet oder eigene Aenderung
        if not self.index_pruefen():
            return {"typ": "neu_einrichten", "platz": key, "name": name}
        regeln = self.regeln()
        erstes_mal = not z.get("bearbeitet")
        try:
            text_neu, st_auf, la_auf, n_firmen = bearbeite(text, ans, f.album, regeln)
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
        if text_neu is not None:
            sicherung = self.sich.anlegen(key, g, {"staedte": st_auf, "laender": la_auf, "art": "vor_aufdecken",
                                                   **zusammenfassung(f, jetzt)})
            tmp = g + ".neu"
            with open(tmp, "wb") as fh:
                fh.write(text_neu.encode("utf-8"))
            os.replace(tmp, g)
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
        self.zustand[key] = {"hash": h, "bearbeitet": True, "zeit": time.strftime("%Y-%m-%d %H:%M:%S")}
        self._zustand_speichern()
        self._vorher_setzen(key, jetzt)
        return {"typ": "gespeichert", "zeit": time.strftime("%H:%M"), "platz": key, "name": name,
                "profil": profil_anzeigename(prof), "erstes_mal": erstes_mal and text_neu is not None,
                "staedte": st_auf, "laender": komplett, "firmen": n_firmen, "neu": neu,
                "geschrieben": text_neu is not None, "stand": jetzt, "warnungen": warn, "sicherung": sicherung}

    def was_fehlt(self, key):
        for k, prof, ordner, name in (self.plaetze or self.plaetze_aktuell()):
            if k == key:
                text, f, ans, _ = self._laden(prof, ordner)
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
                    _, f0, ans0, _ = self._laden(prof, ordner)
                    meta.update(zusammenfassung(f0, stand(f0, ans0, self.regeln())))
                except Exception:
                    log.warning("%s: Stand vor dem Zurueckholen nicht lesbar", key, exc_info=True)
                with open(sicherung_pfad, "rb") as fh:     # erst lesen: das Anlegen unten räumt alte Sicherungen auf
                    daten = fh.read()
                self.sich.anlegen(key, g, meta, schonen=sicherung_pfad)
                tmp = g + ".neu"
                with open(tmp, "wb") as fh:
                    fh.write(daten)
                os.replace(tmp, g)
                os.utime(g, None)
                text = lese_spielstand(g)
                self.zustand[key] = {"hash": _hash(text), "bearbeitet": True,
                                     "zeit": time.strftime("%Y-%m-%d %H:%M:%S")}
                self._zustand_speichern()
                self.stempel[key] = self._stempel(g)
                try:
                    _, f, ans, _ = self._laden(prof, ordner)
                    self._vorher_setzen(key, stand(f, ans, self.regeln()))
                except Exception:
                    log.warning("%s: Stand nach dem Zurueckholen nicht lesbar", key, exc_info=True)
                log.info("%s: Sicherung zurueckgeholt (%s)", key, os.path.basename(sicherung_pfad))
                return True
        return False
