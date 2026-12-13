# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Was ist neu: Punkte je Version, für Spieler geschrieben (das technische Protokoll steht in CHANGELOG.md)."""
from texte import texte as tx

# Fuer Spieler geschrieben (nicht technisch), neueste Version zuerst. Das technische Protokoll steht in CHANGELOG.md.
NEUIGKEITEN = [
    ("0.2.1", [
        ("Updates funktionieren wieder. In 0.2.0 fand Completionist neue Versionen, zeigte sie wegen eines "
         "Fehlers aber nicht an, und das Installieren brach still ab. Ab jetzt kommen Updates wieder automatisch.",
         "Updates work again. 0.2.0 found new versions but didn't show them because of a bug, and installing quit "
         "silently. From now on, updates come automatically again."),
        ("Gibt es eine neue Version, fragt ein Fenster einmal nach: „Jetzt aktualisieren“ oder „Später“ (dann "
         "wieder nach 7 Tagen).",
         "When there's a new version, a window asks once: “Update now” or “Later” (then again after 7 days)."),
    ]),
    ("0.2.0", [
        ("Komplette Länder stehen jetzt auch in der Spielstatistik auf 100 % – geprüft mit allen 36 Ländern. Dafür "
         "werden ein paar Straßenstücke direkt hinter der Grenze mit aufgedeckt.",
         "Complete countries now show 100 % in the game's statistics too – checked with all 36 countries. A few road "
         "pieces just across the border are revealed for that."),
        ("Nach dem Update liest Completionist die Karte einmal neu ein. Solange steht oben ein roter Hinweis, danach "
         "geht es von selbst weiter.",
         "After the update Completionist reads the map once. A red notice shows at the top meanwhile; then it "
         "carries on by itself."),
        ("Die Spielstand-Auswahl zeigt jetzt zuerst das Profil.", "The save selection now shows the profile first."),
        ("„Melden“ geht jetzt auch ohne GitHub-Konto per E-Mail – für Fehler, Wünsche und Fragen.",
         "“Report” now also works by e-mail without a GitHub account – for bugs, wishes and questions."),
        ("Rückgängig: Jetzt 20 Sicherungen, auch die älteste lässt sich zurückholen. Danach im Spiel erst ohne "
         "Speichern ins Hauptmenü, dann laden.",
         "Undo: now 20 backups, and the oldest can be restored too. Afterwards go to the main menu without saving, "
         "then load."),
        ("Neu: Completionist gibt es auch als ZIP ohne Installation.",
         "New: Completionist is also available as a ZIP without installation."),
        ("Beim Aufdecken gibt es jetzt nur noch den Ton (Einstellungen → Programm). Windows-Meldungen zeigt "
         "Windows im Vollbild-Spiel ohnehin nicht an.",
         "Revealing now only plays a sound (Settings → Program). Windows doesn't show notifications during a "
         "full-screen game anyway."),
        ("Der Assistent nennt Profile, die in der Steam Cloud liegen, und zeigt, wie du sie umstellst.",
         "The assistant names profiles that are in the Steam Cloud and shows how to switch them."),
        ("Alle Flaggen überarbeitet: ganz sichtbar und mit vereinfachten Wappen, damit keine zwei gleich aussehen.",
         "All flags reworked: fully visible and with simplified emblems so no two look alike."),
        ("Neue Akzentfarben: Lime, Indigo und Grau. „Einrichtung neu starten“ lässt sich abbrechen.",
         "New accent colours: lime, indigo and grey. “Run setup again” can be cancelled."),
        ("Neue Standardfarben für die Kategorien, angelehnt an die Spielkarte; „Gesamt“ hat jetzt eine eigene Farbe. "
         "Selbst gewählte Farben bleiben.",
         "New default category colours based on the game map; “Total” now has its own colour. Your own colours "
         "are kept."),
    ]),
    ("0.1.0", [
        ("Erste öffentliche Beta. Danke fürs Ausprobieren!", "First public beta. Thanks for trying it out!"),
        ("Fehler oder Ideen? Knopf „Problem melden“ oben rechts.",
         "Bugs or ideas? Use the “Report a problem” button at the top right."),
    ]),
]


def neuigkeiten(seit=None, bis=None):
    """[(version, [Text, ...])] in der aktuellen Sprache, neueste zuerst; nur Versionen > seit und <= bis."""
    import re as _re

    def tup(v):
        return tuple(int(x) for x in _re.findall(r"\d+", v or "0")[:4])
    erg = []
    for v, punkte in NEUIGKEITEN:
        if seit is not None and tup(v) <= tup(seit):
            continue
        if bis is not None and tup(v) > tup(bis):
            continue
        erg.append((v, [p[1] if tx.SPRACHE == "en" else p[0] for p in punkte]))
    return erg
