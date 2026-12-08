# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Alle Texte der Oberflaeche auf Deutsch und Englisch."""

SPRACHE = "de"


def setze_sprache(s):
    global SPRACHE
    SPRACHE = "en" if s == "en" else "de"


def tr(key, *args, **kw):
    de, en = T[key]
    s = en if SPRACHE == "en" else de
    if args or kw:
        s = s.format(*args, **kw)
    return s


def zahl(x, stellen=2):
    s = ("{:.%df}" % stellen).format(x)
    return s.replace(".", ",") if SPRACHE == "de" else s


T = {
    # ----------------------------------------------------------- allgemein
    "titel": ("Completionist für ETS2", "Completionist for ETS2"),
    "untertitel": ("deine Karte auf 100 %, ehrlich erspielt", "your map to 100 %, earned the honest way"),
    "weiter": ("Weiter", "Next"), "zurueck": ("Zurück", "Back"), "fertig": ("Fertig", "Finish"),
    "abbrechen": ("Abbrechen", "Cancel"), "ok": ("OK", "OK"), "ja": ("Ja", "Yes"), "nein": ("Nein", "No"),
    "schliessen": ("Schließen", "Close"), "durchsuchen": ("Durchsuchen …", "Browse …"),
    "fehler": ("Fehler", "Error"), "hinweis": ("Hinweis", "Note"),

    # ----------------------------------------------------------- Assistent
    "a_schritt": ("Schritt {} von {}", "Step {} of {}"),
    "a1_titel": ("Willkommen", "Welcome"),
    "a1_aussehen": ("Aussehen", "Appearance"),
    "a1_text": ("Wähle deine Sprache und wie Completionist aussehen soll. Beides kannst du später in den "
                "Einstellungen ändern.",
                "Choose your language and how Completionist should look. You can change both later in the settings."),
    "a2_titel": ('Wozu Completionist?', 'What does Completionist do?'),
    "wozu_text": (
        "In ETS2 deckst du die Karte auf, indem du Straßen fährst. Für 100 % müsstest du aber jede "
        "Gasse in jeder Stadt abfahren – auch Ecken, in die nie ein Auftrag führt.\n\n"
        "Completionist nimmt dir genau das ab, aber nur für das, was du dir verdient hast:\n"
        "• Sobald du eine Stadt besucht hast, wird alles aufgedeckt, was auf der Karte zu dieser Stadt "
        "gehört: Straßen, Kreuzungen, Plätze und Firmengelände.\n"
        "• Ein Land wird komplett aufgedeckt, wenn du dort alles geschafft hast: alle Städte besucht, alle "
        "Trophäen fotografiert, alle Aussichtspunkte (Videos) angesehen, alle Händler und Agenturen "
        "(Fragezeichen) entdeckt und in der Hauptstadt eine große Garage. Gibt es die Hauptstadt im Spiel "
        "nicht (Türkei, Russland), entfällt die Garage dort.\n"
        "• Versteckte Straßen werden dabei mit aufgedeckt. Wer jede davon selbst fahren will, stellt das in "
        "den Einstellungen ein.\n\n"
        "Geändert wird nur die Karte in deinem Spielstand – sonst nichts: kein Geld, keine Erfahrung, "
        "keine Aufträge. Und nur in Spielständen, die „Completionist“ heißen. Alle anderen Spielstände und "
        "die Autosaves fasst das Programm nie an.\n\n"
        "Gut zu wissen: Durch das Aufdecken können die Steam-Erfolge „I am a GPS“ (60 %) und "
        "„Pathfinder“ (100 %) freigeschaltet werden. Die Stadt-Erfolge nicht – Städte musst du selbst besuchen.",
        "In ETS2 you reveal the map by driving roads. For 100 %, though, you'd have to drive every alley in "
        "every city – even corners no job ever takes you to.\n\n"
        "Completionist takes care of exactly that, but only for what you've earned:\n"
        "• As soon as you've visited a city, everything the map assigns to that city is revealed: roads, "
        "junctions, squares and company sites.\n"
        "• A country is fully revealed once you've done everything there: visited all cities, photographed "
        "all trophies, watched all viewpoints (videos), discovered all dealers and agencies (question marks) "
        "and bought a large garage in the capital. If the capital isn't in the game (Turkey, Russia), the "
        "garage doesn't apply there.\n"
        "• Hidden roads are revealed along with it. If you want to drive every one of them yourself, you can "
        "set that in the settings.\n\n"
        "Only the map in your save is changed – nothing else: no money, no XP, no jobs. And only in saves "
        "called “Completionist”. The program never touches any other save or the autosaves.\n\n"
        "Good to know: revealing can unlock the Steam achievements “I am a GPS” (60 %) and “Pathfinder” "
        "(100 %). Not the city achievements – you have to visit cities yourself."),
    "windows_hinweis": (
        "Kurzer Hinweis: Windows kennt Completionist noch nicht und fragt deshalb einmal nach. Das ist bei "
        "kostenlosen Hobby-Programmen ganz normal. So geht's weiter: „Weitere Informationen“ → „Trotzdem "
        "ausführen“.\nDu willst sichergehen? Lass die Datei von vielen bekannten Virenscannern gleichzeitig "
        "prüfen:",
        "Quick note: Windows doesn't know Completionist yet, so it asks once. That's normal for free hobby "
        "projects. To continue: “More info” → “Run anyway”.\nWant to be sure? Have the file checked by many "
        "well-known virus scanners at once:"),
    "virustotal": ("Auf VirusTotal prüfen", "Check on VirusTotal"),
    "mehr_erfahren": ("Mehr erfahren", "Learn more"),

    "a3_titel": ("Spielordner", "Game folder"),
    "a3_text": (
        "Completionist braucht den Ordner, in dem ETS2 installiert ist. Daraus liest es einmalig die Karte.\n"
        "Das ist NICHT der Profilordner in „Dokumente“ – dort liegen deine Spielstände.",
        "Completionist needs the folder where ETS2 is installed. It reads the map from it once.\n"
        "This is NOT the profile folder in “Documents” – that's where your saves are."),
    "a3_gefunden": ("Gefunden über Steam:", "Found via Steam:"),
    "a3_nicht_gefunden": (
        "Der Spielordner wurde nicht automatisch gefunden. So findest du ihn:\n"
        "Steam → Bibliothek → Rechtsklick auf „Euro Truck Simulator 2“ → Verwalten → "
        "„Lokale Dateien durchsuchen“. Den Ordner, der sich öffnet, wählst du hier aus.",
        "The game folder wasn't found automatically. Here's how to find it:\n"
        "Steam → Library → right-click “Euro Truck Simulator 2” → Manage → “Browse local files”. "
        "Select the folder that opens here."),
    "ordner_ok": ("✓ Das ist der richtige Ordner.", "✓ That's the right folder."),
    "ordner_leer": ("Bitte wähle einen Ordner.", "Please choose a folder."),
    "ordner_fehlt": ("Diesen Ordner gibt es nicht.", "This folder doesn't exist."),
    "ordner_profilordner": (
        "Das ist der Profilordner (Dokumente). Gesucht ist der Installationsordner – siehe Anleitung oben.",
        "That's the profile folder (Documents). We need the installation folder – see the guide above."),
    "ordner_ats": ("Das sieht nach American Truck Simulator aus. Completionist ist für ETS2.",
                   "That looks like American Truck Simulator. Completionist is for ETS2."),
    "ordner_unterordner": ("Fast! Das ist ein Unterordner. Ich nehme den Ordner zwei Ebenen höher.",
                           "Almost! That's a subfolder. I'll use the folder two levels up."),
    "ordner_falsch": ("In diesem Ordner liegt kein ETS2 (def.scs fehlt).",
                      "There's no ETS2 in this folder (def.scs is missing)."),

    "a4_titel": ("Profile", "Profiles"),
    "a4_text": (
        "Completionist beobachtet alle deine lokalen Profile. Du musst keins auswählen – bearbeitet "
        "werden nur Spielstände, die „Completionist“ heißen.",
        "Completionist watches all your local profiles. You don't have to pick one – only saves called "
        "“Completionist” are edited."),
    "a4_keine": ("Keine lokalen Profile gefunden.", "No local profiles found."),
    "a4_cloud": (
        "Profile in der Steam Cloud werden noch nicht unterstützt. Wenn dein Profil fehlt, mach es lokal:\n"
        "1. Im Spiel: Profil → Profil bearbeiten → Haken bei „Steam Cloud verwenden“ entfernen.\n"
        "2. In Steam: Rechtsklick auf ETS2 → Eigenschaften → Steam Cloud ausschalten.\n"
        "Danach „Erneut suchen“.",
        "Profiles in the Steam Cloud aren't supported yet. If your profile is missing, make it local:\n"
        "1. In the game: Profile → Edit profile → untick “Use Steam Cloud”.\n"
        "2. In Steam: right-click ETS2 → Properties → turn off Steam Cloud.\n"
        "Then “Search again”."),
    "a4_cloud_gefunden": ("Es gibt Profile in der Steam Cloud – die sieht Completionist nicht.",
                          "There are profiles in the Steam Cloud – Completionist can't see those."),
    "erneut_suchen": ("Erneut suchen", "Search again"),

    "a5_titel": ("Entpack-Werkzeug", "Unpacking tool"),
    "a5_text": (
        "Um die Karte zu lesen, braucht Completionist den „SCS Extractor“ – ein freies Programm von "
        "sk-zk (Lizenz GPL-2.0). Er wird von seiner offiziellen GitHub-Seite geladen, nicht von uns "
        "mitgeliefert.",
        "To read the map, Completionist needs the “SCS Extractor” – a free program by sk-zk "
        "(GPL-2.0 license). It's downloaded from its official GitHub page, not shipped by us."),
    "a5_laden": ("Jetzt von GitHub laden", "Download from GitHub now"),
    "a5_eigen": ("Eigene extractor.exe wählen …", "Choose your own extractor.exe …"),
    "a5_vorhanden": ("✓ Extractor ist bereit: {}", "✓ Extractor is ready: {}"),
    "a5_laedt": ("Wird geladen …", "Downloading …"),
    "datei_blockiert": (
        "Windows hat das Speichern verweigert ({}). Meist steckt der Virenscanner dahinter (z. B. Bitdefender), der "
        "die Datei fälschlich für gefährlich hält. Lege dort eine Ausnahme für den Ordner "
        "„%LOCALAPPDATA%\\Completionist“ an und versuch es erneut.",
        "Windows refused to save the file ({}). Usually the antivirus is behind it (e.g. Bitdefender), wrongly "
        "treating the file as dangerous. Add an exception for the folder “%LOCALAPPDATA%\\Completionist” "
        "there and try again."),
    "a5_fehler": ("Laden fehlgeschlagen: {}\nDu kannst ihn auch selbst laden und hier auswählen.",
                  "Download failed: {}\nYou can also download it yourself and select it here."),

    "a6_titel": ("Karte einlesen", "Reading the map"),
    "a6_text": (
        "Jetzt wird die Karte einmalig eingelesen. Das dauert ein paar Minuten. Die entpackten Daten "
        "werden danach gelöscht, übrig bleibt nur eine kleine Übersicht (ca. 3 MB).",
        "Now the map is read once. This takes a few minutes. The unpacked data is deleted afterwards; "
        "only a small summary (about 3 MB) remains."),
    "a6_platz": ('Freier Speicherplatz: {} GB (zeitweise werden bis zu {} GB gebraucht).', 'Free disk space: {} GB (up to {} GB are needed for a while).'),
    "a6_zu_wenig": ("⚠ Zu wenig Platz. Mach etwas Platz frei und versuch es erneut.",
                    "⚠ Not enough space. Free up some space and try again."),
    "a6_start": ("Einlesen starten", "Start reading"),
    "a6_entpacken": ("Entpacke {} ({}/{}) …", "Unpacking {} ({}/{}) …"),
    "a6_karte": ("Lese Kartenteile ({}/{}) …", "Reading map parts ({}/{}) …"),
    "a6_schritt": ('Werte die Karte aus …', 'Analysing the map …'),
    "a6_fertig": ("✓ Fertig: {} Länder, {} Städte.", "✓ Done: {} countries, {} cities."),
    "a6_fehler": ("Das hat nicht geklappt: {}", "That didn't work: {}"),

    "a7_titel": ("Autostart", "Autostart"),
    "a7_text": (
        "Soll Completionist mit Windows starten? Dann läuft es unauffällig im Hintergrund (Symbol unten "
        "rechts) und ist immer bereit, wenn du spielst.\n\n"
        "⚠ Ohne Autostart musst du Completionist vor dem Spielen selbst öffnen. Sonst wird erst beim "
        "nächsten Öffnen nachgeholt, was du inzwischen gespeichert hast.",
        "Should Completionist start with Windows? It then runs quietly in the background (icon at the "
        "bottom right) and is always ready when you play.\n\n"
        "⚠ Without autostart you have to open Completionist yourself before playing. Otherwise what you "
        "saved in the meantime is only caught up the next time you open it."),

    "a8_titel": ("Spielstand „Completionist“ anlegen", "Create the “Completionist” save"),
    "a8_anleitung": (
        "So legst du den Spielstand an:\n"
        "1. Starte ETS2 und lade dein Profil.\n"
        "2. Drück Esc → „Speichern & Laden“ → „Speichern“.\n"
        "3. Wähle „Neuer Speicherstand“ und gib als Namen  Completionist  ein.\n"
        "4. Speichern. Ab jetzt immer diesen Spielstand laden und speichern.",
        "How to create the save:\n"
        "1. Start ETS2 and load your profile.\n"
        "2. Press Esc → “Save & Load” → “Save”.\n"
        "3. Choose “New save” and enter  Completionist  as the name.\n"
        "4. Save. From now on always load and save this save."),
    "a8_letzter": ("Dein zuletzt gespeicherter Spielstand: {} ({}, Profil {})",
                   "Your most recently saved game: {} ({}, profile {})"),
    "a8_anderer": ("Anderen Spielstand ansehen", "View another save"),
    "a8_vorschau": (
        "Bevor du loslegst: In diesem Spielstand hast du {} Städte besucht{}. Beim ersten Speichern als "
        "„Completionist“ wird all das sofort aufgedeckt.\n\n"
        "Das bleibt so – zurück geht es nur über „Rückgängig“. Vorher wird automatisch eine Sicherung "
        "angelegt. Dein bisheriger Spielstand bleibt unverändert.\n\n"
        "Willst du lieber alles von vorn erleben? Dann leg dir lieber ein neues Profil an.",
        "Before you start: in this save you've visited {} cities{}. The first time you save it as "
        "“Completionist”, all of that is revealed right away.\n\n"
        "That stays – the only way back is “Undo”. A backup is made automatically first. Your previous "
        "save stays unchanged.\n\n"
        "Rather experience everything from scratch? Then better create a new profile."),
    "a8_laender": (" und {} Länder komplett geschafft", " and fully completed {} countries"),
    "a8_verstanden": ("Verstanden", "Understood"),
    "a8_keine": ("Noch kein Spielstand gefunden – du kannst ihn auch später anlegen.",
                 "No save found yet – you can also create it later."),
    "a8_gefunden": ("✓ Spielstand gefunden: {} (Profil {})", "✓ Save found: {} (profile {})"),
    "a8_warte": ("Noch kein Spielstand „{}“ gefunden. Du kannst ihn auch später anlegen.",
                 "No “{}” save found yet. You can also create it later."),

    "a9_titel": ("Fertig!", "All done!"),
    "a9_text": (
        "Completionist ist eingerichtet. Ab jetzt:\n"
        "• Mit „Spielen“ startest du ETS2.\n"
        "• Jedes Mal, wenn du in „Completionist“ speicherst, deckt das Programm auf, was du dir verdient "
        "hast. Autosaves zählen nicht.\n"
        "• Danach im Spiel den Spielstand neu laden, um die Karte zu sehen.\n"
        "• Unter „Was fehlt“ siehst du, was dir pro Land noch fehlt.",
        "Completionist is set up. From now on:\n"
        "• “Play” starts ETS2.\n"
        "• Every time you save to “Completionist”, the program reveals what you've earned. Autosaves "
        "don't count.\n"
        "• Then reload the save in the game to see the map.\n"
        "• “What's missing” shows what you still need per country."),

    # ----------------------------------------------------------- Hauptfenster
    "spielen": ("▶  Spielen", "▶  Play"),
    "laeuft": ("Completionist läuft", "Completionist is running"),
    "laeuft_nicht": ("Completionist läuft nicht", "Completionist is not running"),
    "pausiert": ("Pausiert", "Paused"),
    "pause": ("Pausieren", "Pause"), "fortsetzen": ("Fortsetzen", "Resume"),
    "hilfe": ("?", "?"),
    "problem": ("Problem melden", "Report a problem"),
    "tab_uebersicht": ("Übersicht", "Overview"), "tab_fehlt": ('Was fehlt', "What's missing"),
    "tab_protokoll": ("Protokoll", "Log"), "tab_einst": ("Einstellungen", "Settings"),
    "platz": ("Spielstand:", "Save:"),
    "kein_platz": (
        "Noch kein Spielstand „{}“ gefunden. Speichere im Spiel unter diesem Namen (Esc → Speichern & Laden "
        "→ Speichern → Neuer Speicherstand).",
        "No “{}” save found yet. Save under this name in the game (Esc → Save & Load → Save → New save)."),
    "letzte": ("Letzte Prüfung", "Last check"),
    "danach_nichts": ("Zuletzt geprüft um {} – nichts Neues.", "Last checked at {} – nothing new."),
    "noch_keine": ("Noch nichts geprüft. Speichere im Spiel unter „Completionist“.",
                   "Nothing checked yet. Save to “Completionist” in the game."),
    "erstes_mal": ('Erstes Mal: Alles, was du dir bisher verdient hast, ist jetzt aufgedeckt. Rückgängig geht jederzeit (Verlauf).', "First time: everything you've earned so far is now revealed. You can undo this any time (History)."),
    "neu_laden": ("Lade den Spielstand im Spiel neu, um die Änderungen zu sehen.",
                  "Reload the save in the game to see the changes."),
    "k_stadt": ("Neue Stadt", "New city"), "k_staedte": ("Neue Städte", "New cities"),
    "k_land": ("Land komplett", "Country complete"),
    "k_video": ("Video", "Video"), "k_videos": ("Videos", "Videos"),
    "k_frage": ("Fragezeichen", "Question mark"), "k_fragen": ("Fragezeichen", "Question marks"),
    "k_trophaee": ("Trophäe", "Trophy"), "k_trophaeen": ("Trophäen", "Trophies"),
    "k_versteckt": ("Versteckte Straße", "Hidden road"), "k_nichts": ("Nichts Neues", "Nothing new"),
    "k_warnung": ("Warnung", "Warning"),
    "versteckt_n": ("{} entdeckt", "{} discovered"),
    "haendler_in": ("Händler in {}", "Dealer in {}"), "agentur_in": ("Agentur in {}", "Agency in {}"),
    "aussicht_bei": ("Aussichtspunkt bei {}", "Viewpoint near {}"),
    "w_dlc": ('Diese DLCs sind aktiv, aber noch nicht eingelesen: {}. Einstellungen → „Karte neu einlesen“.', 'These DLCs are active but not read in yet: {}. Settings → “Read map again”.'),
    "w_kartenmod": ('Kartenmod aktiv ({}). Completionist kennt nur die normale Karte – es kann etwas fehlen.', 'Map mod active ({}). Completionist only knows the normal map – something may be missing.'),
    "w_kartenmod_vielleicht": ("Mod aktiv: {}. Falls er Städte oder Straßen ändert, können Ergebnisse unvollständig "
                               "sein. Mods, die nur das Aussehen der Karte ändern, sind kein Problem.",
                               "Mod active: {}. If it changes cities or roads, results may be incomplete. Mods that "
                               "only change how the map looks are fine."),
    "w_mods": ("Mods aktiv ({}). Das ist meist kein Problem.", "Mods active ({}). Usually not a problem."),
    "w_binaer": ("Der Spielstand ist im Binärformat gespeichert, das kann Completionist nicht lesen. So stellst du "
                 "um: Spiel beenden → „Dokumente\\Euro Truck Simulator 2\\config.cfg“ mit dem Editor öffnen → die "
                 "Zeile  uset g_save_format  auf  \"2\"  setzen → speichern → im Spiel einmal neu speichern.",
                 "The save is in binary format, which Completionist can't read. To switch: quit the game → open "
                 "“Documents\\Euro Truck Simulator 2\\config.cfg” in a text editor → set the line  uset "
                 "g_save_format  to  \"2\"  → save → save once again in the game."),
    "w_lesen": ("Spielstand konnte nicht gelesen werden: {}", "Couldn't read the save: {}"),
    "index_veraltet": ("Neue Version: Die Karte wird einmal neu eingelesen. Das dauert ein paar Minuten, danach "
                       "geht es von selbst weiter.",
                       "New version: the map is read once more. This takes a few minutes, then it carries on by "
                       "itself."),
    "neu_einrichten_laeuft": ("Das Spiel hat sich geändert (Update oder DLC). Die Karte wird neu eingelesen …",
                              "The game has changed (update or DLC). Reading the map again …"),

    "tab_laender": ("Länder", "Countries"),
    "sp_land": ("Land", "Country"), "sp_gesamt": ("Gesamt", "Total"),
    "sp_staedte": ("Städte", "Cities"), "sp_trophaeen": ("Trophäen", "Trophies"),
    "sp_videos": ("Videos", "Videos"), "sp_frage": ("Fragezeichen", "Question marks"),
    "sp_versteckt": ("Versteckte Straßen", "Hidden roads"), "sp_garage": ("Garage", "Garage"),
    "entfaellt": ("entfällt", "doesn't apply"),
    "garage_0": ("keine", "none"), "garage_1": ("keine", "none"), "garage_2": ("klein", "small"),
    "garage_3": ("groß", "large"),
    "k_garage": ("Garage", "Garage"), "garage_ausgebaut": ("{} ausgebaut", "{} upgraded"),
    "f_garage": ('Große Garage in {} (jetzt: {})', 'Large garage in {} (now: {})'),
    "aus": ("aus", "off"), "unbekannt": ("?", "?"),
    "keine_laender": ("Noch kein Land begonnen.", "No country started yet."),

    "verlauf": ("Verlauf", "History"), "rueckgaengig": ("Rückgängig", "Undo"),
    "verlauf_leer": ("Noch nichts aufgedeckt.", "Nothing revealed yet."),
    "u_titel": ("Rückgängig", "Undo"),
    "u_frage": ('Einen früheren Stand zurückholen?', 'Restore an earlier state?'),
    "u_text": ('Wähle einen Stand. Der jetzige wird vorher gesichert.\nDanach im Spiel „{}“ neu laden.', 'Choose a state. The current one is backed up first.\nThen reload “{}” in the game.'),
    "u_sp_zeit": ("Zeitpunkt", "Time"), "u_sp_stand": ("Stand in der Sicherung", "State in the backup"),
    "u_sp_danach": ("Danach passiert", "What happened next"),
    "u_stand": ("{} Städte · {} Fotos · {}", "{} cities · {} photos · {}"),
    "u_land1": ("1 Land komplett", "1 country complete"),
    "u_laender": ("{} Länder komplett", "{} countries complete"),
    "u_danach_auf": ("aufgedeckt: {}", "revealed: {}"), "u_danach_zurueck": ("Sicherung zurückgeholt", "backup restored"),
    "u_neueste": ("neueste", "latest"),
    "neu_titel": ("Was ist neu", "What's new"),
    "neu_seit": ("Seit deiner letzten Version hat sich das geändert:", "Here's what changed since your last version:"),
    "neu_alle": ("Alle Versionen im Überblick:", "All versions at a glance:"),
    "u_ok": ("Zurückgeholt. Lade „{}“ im Spiel neu.", "Restored. Reload “{}” in the game."),
    "u_pause": ('Beim nächsten Speichern deckt Completionist wieder auf, was die Regeln erlauben. Jetzt pausieren?', 'On the next save Completionist reveals again what the rules allow. Pause now?'),
    "heute": ("Heute", "Today"), "gestern": ("Gestern", "Yesterday"),

    "fehlt_waehlen": ("Noch keine Daten. Speichere einmal im Spiel.", "No data yet. Save once in the game."),
    "fehlt_alles": ("In allen begonnenen Ländern ist alles geschafft. 🎉",
                    "Everything done in all started countries. 🎉"),
    "f_staedte": ("Städte", "Cities"), "f_trophaeen": ("Trophäen", "Trophies"), "f_videos": ("Videos", "Videos"),
    "f_frage": ("Fragezeichen", "Question marks"), "f_versteckt": ("Versteckte Straßen", "Hidden roads"),
    "f_versteckt_stadt": ("bei {}: {}", "near {}: {}"),
    "f_album": ("Fotoalbum nicht gefunden", "Photo album not found"),
    "f_unbekannt": ("Trophäen dieses Landes unbekannt", "Trophies of this country unknown"),
    "aktualisieren": ("Aktualisieren", "Refresh"),

    "p_tag": ("Tag:", "Day:"), "p_ordner": ("Ordner öffnen", "Open folder"),

    # ----------------------------------------------------------- Einstellungen
    "e_bedingungen": ("Ein Land gilt als komplett, wenn …", "A country counts as complete when …"),
    "b_staedte": ("alle Städte besucht sind", "all cities are visited"),
    "b_trophaeen": ("alle Trophäen fotografiert sind", "all trophies are photographed"),
    "b_videos": ("alle Aussichtspunkte (Videos) angesehen sind", "all viewpoints (videos) are watched"),
    "b_fragezeichen": ("alle Fragezeichen (Händler, Agenturen) entdeckt sind",
                       "all question marks (dealers, agencies) are discovered"),
    "b_garage": ("in der Hauptstadt eine große Garage steht", "there's a large garage in the capital"),
    "b_garage_i": ("Gibt es die Hauptstadt im Spiel nicht, entfällt diese Bedingung für das Land.",
                   "If the capital isn't in the game, this condition doesn't apply to that country."),
    "b_versteckt": ("alle versteckten Straßen selbst gefahren sind", "all hidden roads have been driven yourself"),
    "b_versteckt_i": ("Aus: Versteckte Straßen zählen nicht und werden mit aufgedeckt, sobald das Land komplett ist. "
                      "Auf vielen liegen ohnehin Trophäen oder Aussichtspunkte.",
                      "Off: hidden roads don't count and are revealed too once the country is complete. Many of "
                      "them have trophies or viewpoints anyway."),
    "b_alle_aus_titel": ("Alle Bedingungen aus?", "All conditions off?"),
    "b_alle_aus": ("Ohne Bedingung wird jedes Land komplett aufgedeckt, sobald du darin eine Stadt besucht hast. "
                   "Das lässt sich nur über eine Sicherung rückgängig machen.",
                   "Without any condition, every country is fully revealed as soon as you've visited one city "
                   "in it. This can only be undone with a backup."),
    "e_darstellung": ("Darstellung", "Appearance"),
    "e_modus": ("Modus", "Mode"), "e_akzent": ("Akzentfarbe", "Accent colour"),
    "modus_hell": ("Hell", "Light"), "modus_dunkel": ("Dunkel", "Dark"),
    "akzent_standard": ("Standard", "Default"), "akzent_gruen": ("Grün", "Green"), "akzent_blau": ("Blau", "Blue"),
    "akzent_lila": ("Lila", "Purple"), "akzent_rot": ("Rot", "Red"),
    "akzent_orange": ("Orange", "Orange"), "akzent_tuerkis": ("Türkis", "Turquoise"),
    "akzent_pink": ("Pink", "Pink"), "akzent_gelb": ("Gelb", "Yellow"),
    "e_balken": ("Balkenfarbe", "Bar colour"),
    "e_flaggen": ("Flaggenfarben in der Länder-Tabelle", "Flag colours in the country table"),
    "balken_kategorie": ("wie die Kategorie", "like the category"),
    "balken_fortschritt": ("nach Fortschritt (rot → gelb → grün)", "by progress (red → yellow → green)"),
    "b_sofort": ("Änderungen wirken sofort: Completionist prüft deine Spielstände gleich neu. Im Spiel siehst du "
                 "es, sobald du den Spielstand neu lädst.",
                 "Changes apply right away: Completionist re-checks your saves at once. You'll see it in the game "
                 "once you reload the save."),
    "riskant": ('Was schon aufgedeckt ist, bleibt aufgedeckt. Zurück geht es nur über „Rückgängig“.', "What's already revealed stays revealed. The only way back is “Undo”."),
    "e_praefix": ("Name der Spielstände (beginnt mit)", "Save name (starts with)"),
    "e_praefix_i": ('Auch „Completionist A“, „Completionist 2“ usw. – jeder wird für sich behandelt.', 'Also “Completionist A”, “Completionist 2” etc. – each is handled on its own.'),
    "e_ton": ("Ton beim Aufdecken", "Sound when revealing"),
    "e_benachrichtigung": ("Windows-Benachrichtigung", "Windows notification"),
    "e_autostart": ("Mit Windows starten", "Start with Windows"),
    "e_updates": ("Beim Start nach Updates suchen", "Check for updates at start"),
    "e_farben": ("Farben der Kategorien", "Category colours"),
    "e_farben_zurueck": ("Standardfarben", "Default colours"),
    "e_spiel": ("Spiel und Spielstände", "Game and saves"),
    "e_benachrichtigungen": ("Benachrichtigungen", "Notifications"),
    "e_programm": ("Programm", "Program"),
    "e_dlc_fehlt_i": ("Länder aus fehlenden DLCs kennt Completionist nicht. Nach dem Kauf: „Karte neu einlesen“.",
                      "Completionist doesn't know countries from missing DLCs. After buying: “Read map again”."),
    "e_spielordner": ("Spielordner: {}", "Game folder: {}"),
    "e_index": ("Karte eingelesen am {} · {} Länder · {} von {} Karten-DLCs",
                "Map read on {} · {} countries · {} of {} map DLCs"),
    "e_neu_einlesen": ("Karte neu einlesen", "Read map again"),
    "e_assistent": ('Einrichtung neu starten', 'Run setup again'),
    "e_daten": ("Daten", "Data"),
    "e_daten_ordner": ("Datenordner öffnen", "Open data folder"),
    "e_loeschen": ("Alles löschen …", "Delete everything …"),
    "e_loeschen_frage": (
        "Wirklich alles löschen? Entfernt werden der Ordner\n{}\n(Einstellungen, Karten-Übersicht, "
        "Sicherungen, Protokolle) und der Autostart. Deine Spielstände bleiben, wie sie sind.\n"
        "Completionist beendet sich danach. Das Programm selbst deinstallierst du über "
        "Windows-Einstellungen → Apps.",
        "Really delete everything? This removes the folder\n{}\n(settings, map summary, backups, logs) and "
        "the autostart. Your saves stay as they are.\nCompletionist closes afterwards. To uninstall the "
        "program itself, use Windows Settings → Apps."),
    "e_version": ('Version {} · Lizenz GPL v3 · keine Telemetrie', 'Version {} · licence GPL v3 · no telemetry'),
    "upd_jetzt": ("Jetzt aktualisieren", "Update now"),
    "upd_laedt": ("Update wird geladen …", "Downloading update …"),
    "upd_fehler": ("Update fehlgeschlagen: {}", "Update failed: {}"),
    "upd_nur_exe": ("Updates gehen nur mit der installierten Fassung.",
                    "Updates only work with the installed version."),
    "upd_info": ("Das Installationsprogramm der neuen Version wird geladen und geprüft. Completionist schließt "
                 "sich dann kurz, wird aktualisiert und startet von selbst neu. Deine Einstellungen bleiben.",
                 "The installer of the new version is downloaded and checked. Completionist then closes "
                 "briefly, is updated and restarts by itself. Your settings are kept."),
    "m_titel": ("Problem melden", "Report a problem"),
    "m_text": (
        "Es wird eine ZIP-Datei mit den Protokollen und Einstellungen erstellt – ohne Spielstände. Dein "
        "Benutzername und deine Profilnamen werden darin unkenntlich gemacht.\n"
        "Danach öffnet sich die GitHub-Seite für Fehlermeldungen. Beschreib dort kurz, was passiert ist, und "
        "häng die ZIP-Datei an.",
        "A ZIP file with the logs and settings is created – without saves. Your user name and profile names "
        "are anonymised.\nThen the GitHub issues page opens. Briefly describe what happened and attach the "
        "ZIP file."),
    "m_erstellen": ("ZIP erstellen und GitHub öffnen", "Create ZIP and open GitHub"),
    "tray_oeffnen": ("Öffnen", "Open"), "tray_beenden": ("Beenden", "Quit"),
    "noti_titel": ("Completionist", "Completionist"),
    "noti_stadt": ("Aufgedeckt: {} – Spielstand neu laden", "Revealed: {} – reload the save"),
    "noti_land": ("Land komplett: {} – Spielstand neu laden", "Country complete: {} – reload the save"),
    "im_hintergrund": ("Completionist läuft im Hintergrund weiter (Symbol unten rechts).",
                       "Completionist keeps running in the background (icon at the bottom right)."),
}

FARBEN_STANDARD = {
    "stadt": "#1d9e75", "land": "#5a9a2a", "video": "#7f77dd", "frage": "#ba7517",
    "trophaee": "#d4537e", "versteckt": "#d85a30", "garage": "#378add", "nichts": "#888780", "warnung": "#e24b4a",
}
FARB_TEXT = {"stadt": "k_stadt", "land": "k_land", "video": "k_video",
             "frage": "k_frage", "trophaee": "k_trophaee", "versteckt": "k_versteckt", "garage": "k_garage",
             "nichts": "k_nichts", "warnung": "k_warnung"}

LAENDER = {
    "albania": ("Albanien", "Albania"), "austria": ("Österreich", "Austria"), "belgium": ("Belgien", "Belgium"),
    "bosnia": ("Bosnien und Herzegowina", "Bosnia and Herzegovina"), "bulgaria": ("Bulgarien", "Bulgaria"),
    "croatia": ("Kroatien", "Croatia"), "czech": ("Tschechien", "Czechia"), "denmark": ("Dänemark", "Denmark"),
    "estonia": ("Estland", "Estonia"), "finland": ("Finnland", "Finland"), "france": ("Frankreich", "France"),
    "germany": ("Deutschland", "Germany"), "greece": ("Griechenland", "Greece"),
    "hungary": ("Ungarn", "Hungary"), "iceland": ("Island", "Iceland"), "italy": ("Italien", "Italy"),
    "kosovo": ("Kosovo", "Kosovo"), "latvia": ("Lettland", "Latvia"), "lithuania": ("Litauen", "Lithuania"),
    "luxembourg": ("Luxemburg", "Luxembourg"), "macedonia": ("Nordmazedonien", "North Macedonia"),
    "montenegro": ("Montenegro", "Montenegro"), "netherlands": ("Niederlande", "Netherlands"),
    "norway": ("Norwegen", "Norway"), "poland": ("Polen", "Poland"), "portugal": ("Portugal", "Portugal"),
    "romania": ("Rumänien", "Romania"), "russia": ("Russland", "Russia"), "serbia": ("Serbien", "Serbia"),
    "slovakia": ("Slowakei", "Slovakia"), "slovenia": ("Slowenien", "Slovenia"), "spain": ("Spanien", "Spain"),
    "sweden": ("Schweden", "Sweden"), "switzerland": ("Schweiz", "Switzerland"), "turkey": ("Türkei", "Turkey"),
    "uk": ("Großbritannien", "United Kingdom"), "ireland": ("Irland", "Ireland"),
}


def sortier_name(name):
    """Sortierschluessel ohne Umlaut-Probleme: Österreich bei O, Dänemark vor Deutschland."""
    import unicodedata
    return unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().casefold()


def land_name(k):
    p = LAENDER.get(k)
    if not p:
        return k.replace("_", " ").title()
    return p[1] if SPRACHE == "en" else p[0]
