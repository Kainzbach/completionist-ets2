# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Meldungen (Fehler, Wunsch, Frage, Sonstiges) mit Bericht-ZIP, und alles löschen."""
import logging, json, os, random, re, shutil, sys, time, zipfile
from urllib.parse import quote, urlencode

from kern.kartenindex import lade_index
from system.autostart import autostart_setzen
from system.konfig import einstellungen_laden
from system.pfade import daten_ordner, index_pfad, ist_tragbar
from system.protokoll import protokoll_lesen, protokoll_tage
from system.spielsuche import finde_profile
from system.version import REPO, VERSION

log = logging.getLogger("completionist")


def _ersetzen(text, wert, ersatz):
    """wert als ganzes Wort ersetzen, ohne Ruecksicht auf Gross-/Kleinschreibung (Windows-Pfade)."""
    return re.sub(r"(?i)(?<!\w)%s(?!\w)" % re.escape(wert), lambda _m: ersatz, text)


def _anonym(text):
    """Windows-Benutzername und ETS2-Profilnamen unkenntlich machen (nur ganze Woerter, damit z. B. ein Profil
    'Max' nicht 'Maximum' zerstoert)."""
    nutzer = os.path.expanduser("~")
    for v in {nutzer, nutzer.replace("\\", "/")}:
        if len(v) > 2 and v not in ("/", "\\"):
            text = _ersetzen(text, v, os.path.join(os.path.dirname(v), "<Benutzer>"))
    for v in {os.environ.get("USERNAME", ""), os.environ.get("USER", "")}:
        if len(v) > 2:
            text = _ersetzen(text, v, "<Benutzer>")
    for _p, name, pid in finde_profile():
        for v in (name, pid):
            if v and len(v) > 1:
                text = _ersetzen(text, v, "<Profil>")
    return text


# Meldungsarten: Buchstabe vorne in der Kennung
ARTEN = ("F", "W", "H", "S")             # Fehler, Wunsch, Hilfe/Frage, Sonstiges
# Zufallsbuchstaben ohne solche, die man mit Ziffern verwechseln kann (O 0, I/L 1, S 5, B 8, Z 2, G 6, Q 0)
KENNUNG_BUCHSTABEN = "ACDEFHJKMNPRTUVWXY"
MAIL = "completionist@kainzbach.com"


def neue_kennung(art, jetzt=None, zufall=random):
    """z. B. F261212-CXRPKA: Art, Datum JJMMTT, sechs Zufallsbuchstaben."""
    return "%s%s-%s" % (art, time.strftime("%y%m%d", time.localtime(jetzt)),
                        "".join(zufall.choice(KENNUNG_BUCHSTABEN) for _ in range(6)))


def betreff(kennung):
    return "%s – %s; v%s" % ("Completionist", kennung, VERSION)


def problembericht(ziel_ordner, zusatz="", kennung=None, spielstand=None):
    """ZIP mit Protokollen, Einstellungen, Systemangaben und Karten-Diagnose; auf Wunsch zusaetzlich der
    aktuelle Spielstand und die letzten zwei Sicherungen (spielstand = (game.sii, [Sicherungen])).
    Liefert den Pfad."""
    os.makedirs(ziel_ordner, exist_ok=True)
    name = ("Completionist_%s.zip" % kennung) if kennung else \
        ("Completionist_Bericht_%s.zip" % time.strftime("%Y%m%d-%H%M"))
    p = os.path.join(ziel_ordner, name)
    e = einstellungen_laden()
    with zipfile.ZipFile(p, "w", zipfile.ZIP_DEFLATED) as z:
        diag = os.path.join(daten_ordner(), "diagnose_karte.txt")
        if os.path.isfile(diag):
            with open(diag, encoding="utf-8", errors="replace") as fh:
                z.writestr("diagnose_karte.txt", _anonym(fh.read()))
        if spielstand:
            aktuell, sicherungen = spielstand
            if aktuell and os.path.isfile(aktuell):
                z.write(aktuell, "spielstand/aktuell_game.sii")
            for i, s_pfad in enumerate(sicherungen[:2], 1):
                if os.path.isfile(s_pfad):
                    z.write(s_pfad, "spielstand/sicherung_%d_%s" % (i, os.path.basename(s_pfad)))
        for tag in protokoll_tage()[:7]:
            z.writestr("protokolle/%s.txt" % tag, _anonym(protokoll_lesen(tag)))
        z.writestr("einstellungen.json", _anonym(json.dumps(e, ensure_ascii=False, indent=1)))
        info = ["Completionist %s (%s)" % (VERSION, "ZIP-Fassung" if ist_tragbar() else "installiert"), "Windows: %s" % (str(sys.getwindowsversion()) if os.name == "nt" else os.name),
                "Python: %s" % sys.version.split()[0], "exe: %s" % getattr(sys, "frozen", False)]
        try:
            idx = lade_index(index_pfad())
            info += ["Index: %s, %d Laender, DLCs %s" % (idx.get("erstellt"), len(idx["laender"]),
                                                       ", ".join(idx.get("index_dlcs", []))),
                     "Archive: %s" % ", ".join(sorted(idx.get("quellen", {})))]
        except Exception as f:
            info.append("Index: nicht lesbar (%s)" % f)
        if kennung:
            info.insert(0, "Kennung: %s" % kennung)
        z.writestr("system.txt", _anonym("\n".join(info) + "\n\n" + zusatz))
    return p


# Mailprogramme und Browser schneiden lange Links ab. Laengere Texte gehen ueber die Kopierfelder.
LINK_TEXT_MAX = 1500


def _link_text(text):
    text = _anonym(text or "")
    return text if len(quote(text)) <= LINK_TEXT_MAX else None


def issues_url(titel=None, text=None, ersatz=""):
    """Neue GitHub-Meldung; mit Titel/Text vorausgefuellt (ohne Vorlage), sonst die Fehler-Vorlage."""
    if titel is None:
        return "https://github.com/%s/issues/new?template=fehler.yml" % REPO
    t = _link_text(text)
    return "https://github.com/%s/issues/new?%s" % (REPO, urlencode({"title": titel, "body": ersatz if t is None else t}))


def mail_url(betreff_text, text, ersatz=""):
    t = _link_text(text)
    return "mailto:%s?subject=%s&body=%s" % (MAIL, quote(betreff_text), quote(ersatz if t is None else t))


def alles_loeschen():
    autostart_setzen(False)
    for h in list(log.handlers):
        log.removeHandler(h)
    shutil.rmtree(daten_ordner(), ignore_errors=True)
