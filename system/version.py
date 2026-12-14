# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Programmname, Version, Projektseite."""
import re


APP = "Completionist"


VERSION = "0.3.0"

# Testbuilds: die Bau-Pipeline legt system/build_info.py mit der Commit-Kennung an (nicht bei Releases).
try:
    from system.build_info import BUILD
except ImportError:
    BUILD = ""
ANZEIGE_VERSION = VERSION + (" (Test %s)" % BUILD if BUILD else "")


# Repository fuer Updates und "Problem melden"
REPO = "Kainzbach/completionist-ets2"


KOFI = "https://ko-fi.com/kainzbach"

STEAM_SPIELEN = "steam://rungameid/227300"


def version_tupel(v):
    """Vergleichbare Form einer Version: "v0.3.0" -> (0, 3, 0, 1, 0); "0.3.0-rc2" -> (0, 3, 0, 0, 2), also
    kleiner als die fertige 0.3.0; "1.0" == "1.0.0". Keine Version erkennbar: () (zaehlt als falsch)."""
    m = re.match(r"\s*v?(\d+)(?:\.(\d+))?(?:\.(\d+))?(?:\.\d+)*(.*)$", v or "")
    if not m:
        return ()
    zahlen = tuple(int(x or 0) for x in m.groups()[:3])
    zusatz = m.group(4).strip(" -_.")
    if not zusatz:
        return zahlen + (1, 0)
    n = re.search(r"\d+", zusatz)
    return zahlen + (0, int(n.group(0)) if n else 0)
