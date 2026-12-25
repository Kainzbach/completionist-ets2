# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Dateien aus dem Internet holen (nur GitHub)."""
import urllib.parse, urllib.request

from system.version import APP, VERSION


# Nur diese Adressen werden abgerufen: GitHub selbst und die Server, auf denen GitHub Downloads ablegt
# (*.githubusercontent.com; GitHub wechselt dort gelegentlich den Namen, deshalb die ganze Domain).
ERLAUBTE_HOSTS = ("api.github.com", "github.com")
ERLAUBTE_DOMAIN = ".githubusercontent.com"

# Obergrenzen je Zweck (das Installationsprogramm hat etwa 15 MB, der Extractor etwa 37 MB)
MAX_TEXT = 64 * 1024                      # Pruefsummen-Datei
MAX_JSON = 10 * 1024 * 1024               # Antworten der GitHub-Schnittstelle
MAX_PROGRAMM = 120 * 1024 * 1024          # Setup, Extractor


def adresse_erlaubt(url):
    u = urllib.parse.urlparse(url or "")
    host = (u.hostname or "").lower()
    return u.scheme == "https" and (host in ERLAUBTE_HOSTS or host.endswith(ERLAUBTE_DOMAIN))


class _NurErlaubteUmleitungen(urllib.request.HTTPRedirectHandler):
    """Prueft jede Weiterleitung, bevor sie aufgerufen wird (GitHub leitet Downloads auf eigene Server um)."""

    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if not adresse_erlaubt(newurl):
            raise RuntimeError("Unerwartete Weiterleitung: %s" % newurl)
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def _hole(url, max_bytes, timeout=60, accept=None):
    if not adresse_erlaubt(url):
        raise RuntimeError("Unerwartete Download-Adresse: %s" % url)
    h = {"User-Agent": "%s/%s" % (APP, VERSION)}
    if accept:
        h["Accept"] = accept
    oeffner = urllib.request.build_opener(_NurErlaubteUmleitungen)
    with oeffner.open(urllib.request.Request(url, headers=h), timeout=timeout) as r:
        daten = r.read(max_bytes + 1)
    if len(daten) > max_bytes:
        raise RuntimeError("Download groesser als erwartet, abgebrochen.")
    return daten
