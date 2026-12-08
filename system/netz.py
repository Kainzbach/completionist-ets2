# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Dateien aus dem Internet holen (nur GitHub)."""
import urllib.request

from system.version import APP, VERSION


def _hole(url, timeout=60, accept=None):
    h = {"User-Agent": "%s/%s" % (APP, VERSION)}
    if accept:
        h["Accept"] = accept
    with urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=timeout) as r:
        return r.read()
