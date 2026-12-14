# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Protokoll: eine Textdatei pro Tag, 30 Tage aufbewahrt."""
import logging, glob, os, time

from system.pfade import unterordner


log = logging.getLogger("completionist")

PROTOKOLL_MAX = 5 * 1024 * 1024


def protokoll_starten():
    ordner = unterordner("protokolle")
    grenze = time.time() - 30 * 86400
    for f in glob.glob(os.path.join(ordner, "*.txt")):
        try:
            if os.path.getmtime(f) < grenze:
                os.remove(f)
        except OSError:
            pass

    class TagesDatei(logging.Handler):
        """Schreibt in die Datei des Tages. Gleiche Meldungen direkt hintereinander werden zusammengefasst, und
        eine Tagesdatei waechst nicht ueber PROTOKOLL_MAX (sonst koennte ein Dauerfehler die Platte fuellen)."""
        letzte, wiederholt = None, 0

        def emit(self, rec):
            try:
                text = self.format(rec)
                kern = (rec.levelno, rec.getMessage(), rec.exc_info is not None)
                if kern == self.letzte:
                    self.wiederholt += 1
                    return
                p = os.path.join(ordner, time.strftime("%Y-%m-%d") + ".txt")
                groesse = os.path.getsize(p) if os.path.exists(p) else 0
                if groesse > PROTOKOLL_MAX:
                    return
                with open(p, "a", encoding="utf-8") as fh:
                    if self.wiederholt:
                        fh.write("          (vorige Meldung noch %dx wiederholt)\n" % self.wiederholt)
                    fh.write(text + "\n")
                    if groesse + len(text) > PROTOKOLL_MAX:
                        fh.write("          (Protokoll fuer heute voll, weitere Meldungen werden verworfen)\n")
                self.letzte, self.wiederholt = kern, 0
            except Exception:
                pass
    h = TagesDatei()
    h._completionist = True
    h.setFormatter(logging.Formatter("%(asctime)s  %(levelname)-7s %(message)s", "%H:%M:%S"))
    log.handlers = [x for x in log.handlers if not getattr(x, "_completionist", False)]
    log.addHandler(h)
    log.setLevel(logging.INFO)
    return ordner


def protokoll_tage():
    return sorted((os.path.basename(f)[:-4] for f in glob.glob(os.path.join(unterordner("protokolle"), "*.txt"))),
                  reverse=True)


def protokoll_lesen(tag):
    try:
        with open(os.path.join(unterordner("protokolle"), tag + ".txt"), encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return ""
