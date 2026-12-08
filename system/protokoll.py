# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Protokoll: eine Textdatei pro Tag, 30 Tage aufbewahrt."""
import logging, glob, os, time

from system.pfade import unterordner


log = logging.getLogger("completionist")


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
        def emit(self, rec):
            try:
                p = os.path.join(ordner, time.strftime("%Y-%m-%d") + ".txt")
                with open(p, "a", encoding="utf-8") as fh:
                    fh.write(self.format(rec) + "\n")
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
        return open(os.path.join(unterordner("protokolle"), tag + ".txt"), encoding="utf-8").read()
    except OSError:
        return ""
