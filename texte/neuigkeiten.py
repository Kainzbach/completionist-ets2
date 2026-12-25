# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Was ist neu: Punkte je Version, für Spieler geschrieben (das technische Protokoll steht in CHANGELOG.md)."""
from system.version import version_tupel
from texte import texte as tx

# Fuer Spieler geschrieben (nicht technisch), neueste Version zuerst. Das technische Protokoll steht in CHANGELOG.md.
NEUIGKEITEN = [
    ("0.3.2", [
        ("Das Fenster stockt nicht mehr: Die Länder-Tabelle wird viel schneller gezeichnet, z. B. nach dem Speichern, "
         "beim Sortieren und beim Ändern der Fenstergröße.",
         "The window no longer stutters: the country table is drawn much faster, e.g. after saving, when sorting and "
         "when resizing the window."),
        ("Sicherer: Downloads und das Entpack-Werkzeug werden strenger geprüft.",
         "Safer: downloads and the unpacking tool are checked more strictly."),
        ("Kleinere Fehlerbehebungen, z. B. bei „Einrichtung neu starten“ und „Rückgängig“.",
         "Smaller bug fixes, e.g. for “Run setup again” and “Undo”."),
    ]),
    ("0.3.1", [
        ("Fehlerbehebungen: Es können nicht mehr zwei Completionist gleichzeitig laufen, und bei der Zeitumstellung "
         "bleiben die Sicherungen in der richtigen Reihenfolge.",
         "Bug fixes: two Completionist can no longer run at the same time, and backups stay in the right order "
         "when the clock changes."),
        ("Ein neues Karten-DLC, das Completionist noch nicht kennt, wird jetzt immer gemeldet, auch wenn es schon "
         "beim Einrichten installiert war.",
         "A new map DLC that Completionist doesn't know yet is now always reported, even if it was already "
         "installed during setup."),
        ("„Alles löschen“ friert das Fenster nicht mehr ein.",
         "“Delete everything” no longer freezes the window."),
    ]),
    ("0.3.0", [
        ("Deine Daten sind besser geschützt: Beim Melden ist der Spielstand nie mehr vorausgewählt, und auf GitHub "
         "(öffentlich) fragt Completionist vorher nach.",
         "Your data is better protected: the save is never pre-selected when reporting, and on GitHub (public) "
         "Completionist asks first."),
        ("Sicherungen sind sicherer: Ist ein Spielstand kurz gesperrt (z. B. durch den Virenscanner), werden keine "
         "älteren Sicherungen mehr verdrängt. Die allererste Sicherung bleibt immer erhalten.",
         "Backups are safer: if a save is briefly locked (e.g. by the antivirus), older backups are no longer "
         "pushed out. The very first backup is always kept."),
        ("Speicherst du zweimal schnell hintereinander, geht der neuere Stand nicht mehr verloren.",
         "If you save twice in quick succession, the newer state is no longer lost."),
        ("Nach Updates wird jetzt auch einmal am Tag gesucht, nicht nur beim Start.",
         "Updates are now also checked once a day, not only at start."),
        ("Viele kleine Verbesserungen: Namensanfang mit „Übernehmen“, Bedienung per Tastatur, kein Einfrieren beim "
         "Umschalten der Bedingungen, klarere Meldungen.",
         "Many small improvements: name prefix with “Apply”, keyboard access, no freezing when switching "
         "conditions, clearer messages."),
    ]),
    ("0.2.1", [
        ("Updates funktionieren wieder. In 0.1.0 und 0.2.0 fand Completionist neue Versionen, zeigte sie wegen eines "
         "Fehlers aber nicht an, und das Installieren brach still ab. Ab jetzt kommen Updates wieder automatisch.",
         "Updates work again. 0.1.0 and 0.2.0 found new versions but didn't show them because of a bug, and installing quit "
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
    erg = []
    for v, punkte in NEUIGKEITEN:
        if seit is not None and version_tupel(v) <= version_tupel(seit):
            continue
        if bis is not None and version_tupel(v) > version_tupel(bis):
            continue
        erg.append((v, [p[1] if tx.SPRACHE == "en" else p[0] for p in punkte]))
    return erg
