# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Programmstart und Selbsttest."""
import logging, os, sys
import tkinter as tk

from oberflaeche.app import App
from oberflaeche.helfer import dpi_scharf, symbol_bild
from system.einzelstart import EineInstanz
from system.pfade import ist_tragbar
from system.protokoll import protokoll_starten
from system.version import VERSION
from texte import texte as tx
from texte.texte import tr

log = logging.getLogger("completionist")


def selbsttest(ziel):
    """Fuer die automatische Pruefung beim Bauen: alles laden, nichts anzeigen."""
    zeilen = ["Completionist %s" % VERSION, "Fassung: " + ("tragbar" if ist_tragbar() else "installiert")]
    ok = True
    for name, pruef in (("pycryptodome", lambda: __import__("Crypto.Cipher.AES")),
                        ("Pillow", lambda: symbol_bild(32) is not None or 1 / 0),
                        ("pystray", lambda: __import__("pystray")),
                        ("tkinter", lambda: tk.Tcl().eval("info patchlevel")),
                        ("Texte", lambda: [tr(k) for k in tx.T] and all(len(v) == 2 for v in tx.T.values()) or 1 / 0)):
        try:
            pruef()
            zeilen.append("ok      " + name)
        except Exception as f:
            ok = False
            zeilen.append("FEHLER  %s: %r" % (name, f))
    zeilen.append("ERGEBNIS: " + ("OK" if ok else "FEHLER"))
    with open(ziel, "w", encoding="utf-8") as fh:
        fh.write("\n".join(zeilen) + "\n")
    return 0 if ok else 1


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if sys.stdout is None or sys.stderr is None:          # Fensterprogramm ohne Konsole
        sys.stdout = sys.stderr = open(os.devnull, "w")
    if "--selbsttest" in argv:
        return selbsttest(argv[argv.index("--selbsttest") + 1] if len(argv) > argv.index("--selbsttest") + 1
                          else "selbsttest.txt")
    protokoll_starten()
    log.info("Completionist %s startet (%s)", VERSION, " ".join(argv) or "-")
    if "--nach-update" in argv:
        log.info("Nach dem Update gestartet")
    ruf = {"f": None, "ende": None}
    instanz = EineInstanz(lambda: ruf["f"] and ruf["f"](), lambda: ruf["ende"] and ruf["ende"]())
    if not instanz.bin_erste():
        log.info("Laeuft schon, vorhandenes Fenster wird nach vorn geholt")
        return 0
    if os.name == "nt":
        try:
            import ctypes
            ruf["mutex"] = ctypes.windll.kernel32.CreateMutexW(None, False, "CompletionistETS2")
        except Exception:
            pass
    dpi_scharf()
    root = tk.Tk()
    try:
        app = App(root, argv)
    except Exception:
        log.exception("Start fehlgeschlagen")
        raise
    app.instanz = instanz
    ruf["f"] = lambda: app.q.put({"typ": "ui", "f": app.zeigen})
    ruf["ende"] = lambda: app.q.put({"typ": "ui", "f": app.beenden})
    root.mainloop()
    instanz.schliessen()
    return 0


if __name__ == "__main__":
    sys.exit(main())
