# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Nur ein Programmfenster; eine neuere Version löst eine ältere ab."""
import logging, os, socket, threading, time

from system.version import VERSION, version_tupel


log = logging.getLogger("completionist")


INSTANZ_PORT = 47227


class EineInstanz:
    """Lauscht auf 127.0.0.1. Ein zweiter Start meldet sich hier mit seiner Version:
    gleiche/aeltere Version -> das laufende Fenster kommt nach vorn, der zweite Start endet;
    neuere Version -> die laufende (alte) beendet sich und die neue startet."""

    def __init__(self, beim_zweiten_start, beim_neueren=None):
        self.sock = None
        self.ruf = beim_zweiten_start
        self.neuer = beim_neueren
        self.version = VERSION
        self.mutex = None

    def bin_erste(self):
        erste = self._erste()
        if erste:
            self._markieren()
        return erste

    def _erste(self):
        try:
            s = socket.create_connection(("127.0.0.1", INSTANZ_PORT), timeout=1)
            s.sendall(("completionist:zeigen %s\n" % self.version).encode("ascii"))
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
        threading.Thread(target=self._lauschen, daemon=True).start()
        return True

    def _lauschen(self):
        while self.sock:
            try:
                c, _ = self.sock.accept()
                daten = c.recv(64)
                if daten.startswith(b"completionist:zeigen"):
                    teile = daten.decode("ascii", "replace").split()
                    andere = teile[1] if len(teile) > 1 else ""
                    if self.neuer and andere and version_tupel(andere) > version_tupel(self.version):
                        c.sendall(b"beende\n")
                        try:                       # Gegenseite zuerst schliessen lassen, damit der Port
                            c.settimeout(2)        # sofort wieder frei ist (sonst TIME_WAIT hier)
                            c.recv(1)
                        except OSError:
                            pass
                        c.close()
                        log.info("Neuere Version %s gestartet, diese (%s) beendet sich", andere, self.version)
                        self.schliessen()
                        self.neuer()
                        break
                    c.sendall(b"ok\n")
                    self.ruf()
                try:                               # Gegenseite zuerst schliessen lassen (Port bleibt frei)
                    c.settimeout(2)
                    c.recv(1)
                except OSError:
                    pass
                c.close()
            except OSError:
                break

    def schliessen(self):
        """Port und Windows-Markierung freigeben (das Setup prueft die Markierung "CompletionistETS2")."""
        m, self.mutex = self.mutex, None
        if m:
            try:
                import ctypes
                ctypes.windll.kernel32.CloseHandle(m)
            except Exception:
                pass
        s, self.sock = self.sock, None
        if s:
            try:
                s.close()
            except OSError:
                pass
