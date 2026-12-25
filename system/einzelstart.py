# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Nur ein Programmfenster; eine neuere Version löst eine ältere ab."""
import logging, os, secrets, socket, threading, time

from system.pfade import daten_ordner
from system.version import VERSION, version_tupel


log = logging.getLogger("completionist")


INSTANZ_PORT = 47227


def _ausweis_pfad():
    return os.path.join(daten_ordner(), "instanz.ausweis")


def _ausweis_lesen():
    try:
        with open(_ausweis_pfad(), encoding="ascii") as fh:
            return fh.read().strip()
    except (OSError, ValueError):              # fehlt oder beschaedigt: der Start darf daran nicht scheitern
        return ""


class EineInstanz:
    """Lauscht auf 127.0.0.1. Ein zweiter Start meldet sich hier mit seiner Version:
    gleiche/aeltere Version -> das laufende Fenster kommt nach vorn, der zweite Start endet;
    neuere Version -> die laufende (alte) beendet sich und die neue startet.
    Beenden laesst sich die laufende Instanz nur mit dem Ausweis aus dem eigenen Datenordner (den koennen andere
    Windows-Benutzer nicht lesen); ohne Ausweis kommt nur das Fenster nach vorn."""

    def __init__(self, beim_zweiten_start, beim_neueren=None, darf_beenden=lambda: True):
        self.sock = None
        self.ruf = beim_zweiten_start
        self.neuer = beim_neueren
        self.darf_beenden = darf_beenden          # False, solange die Karte eingelesen oder ein Update geladen wird
        self.version = VERSION
        self.mutex = None
        self.ausweis = ""

    def bin_erste(self):
        erste = self._erste()
        if erste:
            self._markieren()
        return erste

    def _erste(self):
        try:
            s = socket.create_connection(("127.0.0.1", INSTANZ_PORT), timeout=1)
            s.sendall(("completionist:zeigen %s %s\n" % (self.version, _ausweis_lesen() or "-")).encode("ascii"))
            antwort = s.recv(64)
            s.close()
            if antwort.startswith(b"beende"):
                log.info("Aeltere Version laeuft und beendet sich, warte")
                for _ in range(80):                    # bis zu 20 s
                    time.sleep(0.25)
                    if self._binden():
                        return True
                return True                            # notfalls trotzdem starten
            if antwort.startswith(b"ok"):
                return False
        except OSError:
            pass
        self._binden()
        return True

    def _markieren(self):
        """Windows-Markierung, an der das Setup erkennt, dass Completionist laeuft."""
        if os.name == "nt":
            try:
                import ctypes
                self.mutex = ctypes.windll.kernel32.CreateMutexW(None, False, "CompletionistETS2")
            except Exception:
                self.mutex = None

    def _binden(self):
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            if os.name != "nt":                    # Linux/macOS: TIME_WAIT blockiert sonst das neue Binden
                sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            sock.bind(("127.0.0.1", INSTANZ_PORT))
            sock.listen(2)
        except OSError:
            self.sock = None                       # Port belegt: trotzdem starten
            return False
        self.sock = sock
        self.ausweis = secrets.token_hex(16)
        try:
            with open(_ausweis_pfad(), "w", encoding="ascii") as fh:
                fh.write(self.ausweis)
        except OSError:
            log.warning("Ausweis fuer den Programmstart nicht geschrieben", exc_info=True)
        threading.Thread(target=self._lauschen, daemon=True).start()
        return True

    def _lauschen(self):
        while self.sock:
            try:
                c, _ = self.sock.accept()
            except OSError:
                break                              # Socket geschlossen
            try:
                if self._bedienen(c):
                    break
            except Exception:                      # eine kaputte Anfrage darf das Lauschen nie beenden
                log.warning("Anfrage an die laufende Instanz nicht verstanden", exc_info=True)
            finally:
                try:
                    c.close()
                except OSError:
                    pass

    def _bedienen(self, c):
        """Eine Verbindung beantworten. True heisst: diese Instanz beendet sich."""
        c.settimeout(2)                            # eine stumme Verbindung darf das Lauschen nicht blockieren
        try:
            daten = c.recv(128)
        except OSError:
            return False
        if daten.startswith(b"completionist:zeigen"):
            teile = daten.split()
            andere = teile[1].decode("ascii", "replace") if len(teile) > 1 else ""
            ausweis_ok = len(teile) > 2 and bool(self.ausweis) and \
                secrets.compare_digest(teile[2], self.ausweis.encode("ascii"))
            if self.neuer and andere and ausweis_ok and version_tupel(andere) > version_tupel(self.version) \
                    and self.darf_beenden():
                c.sendall(b"beende\n")
                try:                               # Gegenseite zuerst schliessen lassen, damit der Port
                    c.recv(1)                      # sofort wieder frei ist (sonst TIME_WAIT hier)
                except OSError:
                    pass
                c.close()
                log.info("Neuere Version %s gestartet, diese (%s) beendet sich", andere, self.version)
                self.schliessen()
                self.neuer()
                return True
            c.sendall(b"ok\n")
            self.ruf()
        try:                                       # Gegenseite zuerst schliessen lassen (Port bleibt frei)
            c.recv(1)
        except OSError:
            pass
        return False

    def schliessen(self):
        """Port und Windows-Markierung freigeben (das Setup prueft die Markierung "CompletionistETS2")."""
        m, self.mutex = self.mutex, None
        if m:
            try:
                import ctypes
                ctypes.windll.kernel32.CloseHandle(m)
            except Exception:
                log.info("Windows-Markierung nicht freigegeben", exc_info=True)
        s, self.sock = self.sock, None
        if s:
            try:
                s.close()
            except OSError:
                pass
