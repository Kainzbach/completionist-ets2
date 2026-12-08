# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Programmname, Version, Projektseite."""
import re


APP = "Completionist"


VERSION = "0.1.0"


# Repository fuer Updates und "Problem melden". Fuer die Veroeffentlichung anpassen.
REPO = "Kainzbach/completionist-ets2"


STEAM_SPIELEN = "steam://rungameid/227300"


def version_tupel(v):
    return tuple(int(x) for x in re.findall(r"\d+", v or "0")[:3])
