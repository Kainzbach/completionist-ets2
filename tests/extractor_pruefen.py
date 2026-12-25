# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
"""Fuer GitHub Actions: Extractor von der offiziellen Seite laden und pruefen, ob er die Optionen kennt,
die Completionist benutzt (--partial, --dest; --filter ist optional)."""
import os, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from system import extractor  # noqa: E402
os.environ["LOCALAPPDATA"] = tempfile.mkdtemp()

exe = extractor.lade_extractor()
print("Geladen:", exe)
print(open(os.path.join(os.path.dirname(exe), "QUELLE.txt"), encoding="utf-8").read())
r = extractor._starte(exe, ["--help"], 120)
hilfe = r.stdout.decode("utf-8", "replace")
print(hilfe)
fehlt = [o for o in ("--partial", "--dest") if o not in hilfe]
print("Filter (--filter) vorhanden:", extractor.extractor_kann_filter(exe))
if fehlt:
    sys.exit("Extractor kennt diese Optionen nicht: %s" % ", ".join(fehlt))
if extractor.finde_extractor() != exe:
    sys.exit("EXTRACTOR_EXE_SHA256 passt nicht zur geladenen Datei: %s" % extractor.sha256_datei(exe))
print("OK")
