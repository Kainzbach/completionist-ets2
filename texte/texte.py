# -*- coding: utf-8 -*-
# SPDX-License-Identifier: GPL-3.0-or-later
# Completionist für ETS2 – Copyright (C) 2026 Kainzbach und Mitwirkende. Siehe LICENSE.
"""Alle Texte der Oberflaeche auf Deutsch und Englisch."""
import logging, re

SPRACHE = "de"


def setze_sprache(s):
    global SPRACHE
    SPRACHE = "en" if s == "en" else "de"


def tr(key, *args, **kw):
    """Text in der aktuellen Sprache. Fehlt ein Text oder passt das Format nicht, kommt der Schlüssel zurück –
    nie ein Absturz (0.1.0/0.2.0 konnten wegen eines fehlenden Textes kein Update anzeigen)."""
    try:
        de, en = T[key]
        s = en if SPRACHE == "en" else de
        if args or kw:
            s = s.format(*args, **kw)
        return s
    except (KeyError, IndexError, ValueError, TypeError):
        logging.getLogger("completionist").warning("Text fehlt oder passt nicht: %s", key)
        return key + ("" if not args else " " + " ".join(str(a) for a in args))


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
        "• Für versteckte Straßen entscheidest du selbst in den Einstellungen: mit dem Land aufdecken oder "
        "jede selbst fahren.\n\n"
        "Geändert wird nur die Karte in deinem Spielstand – sonst nichts: kein Geld, keine Erfahrung, "
        "keine Aufträge. Und nur in Spielständen, deren Name mit „Completionist“ beginnt (einstellbar). Alle "
        "anderen Spielstände fasst das Programm nie an.\n\n"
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
        "• For hidden roads you decide in the settings: reveal them with the country or drive each one "
        "yourself.\n\n"
        "Only the map in your save is changed – nothing else: no money, no XP, no jobs. And only in saves "
        "whose name starts with “Completionist” (adjustable). The program never touches any other save.\n\n"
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
        "werden nur Spielstände, deren Name mit „Completionist“ beginnt.",
        "Completionist watches all your local profiles. You don't have to pick one – only saves whose name "
        "starts with “Completionist” are edited."),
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
    "a4_cloud_gefunden": ("Diese Profile liegen in der Steam Cloud und werden deshalb nicht bearbeitet. "
                          "Stell sie wie unten beschrieben auf lokal um:\n{}",
                          "These profiles are in the Steam Cloud and are therefore not edited. "
                          "Switch them to local as described below:\n{}"),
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
        "die Datei fälschlich für gefährlich hält. Gib genau diese Datei im Virenscanner frei (nicht den ganzen "
        "Ordner) und versuch es erneut.",
        "Windows refused to save the file ({}). Usually the antivirus is behind it (e.g. Bitdefender), wrongly "
        "treating the file as dangerous. Allow exactly this file in your antivirus (not the whole folder) and try "
        "again."),
    "a5_fehler": ("Laden fehlgeschlagen: {}\nDu kannst ihn auch selbst laden und hier auswählen.",
                  "Download failed: {}\nYou can also download it yourself and select it here."),

    "a6_titel": ("Karte einlesen", "Reading the map"),
    "a6_text": (
        "Jetzt wird die Karte einmalig eingelesen. Das dauert ein paar Minuten. Die entpackten Daten "
        "werden danach gelöscht, übrig bleibt nur eine kleine Übersicht (ca. 5 MB).",
        "Now the map is read once. This takes a few minutes. The unpacked data is deleted afterwards; "
        "only a small summary (about 5 MB) remains."),
    "a6_platz": ('Freier Speicherplatz: {} GB (zeitweise werden bis zu {} GB gebraucht).', 'Free disk space: {} GB (up to {} GB are needed for a while).'),
    "a6_zu_wenig": ("⚠ Zu wenig Platz. Mach etwas Platz frei und versuch es erneut.",
                    "⚠ Not enough space. Free up some space and try again."),
    "a6_start": ("Einlesen starten", "Start reading"),
    "a6_entpacken": ("Entpacke {} ({}/{}) …", "Unpacking {} ({}/{}) …"),
    "a6_dlc": ("Prüfe weitere DLCs ({}/{}) …", "Checking other DLCs ({}/{}) …"),
    "a6_karte": ("Lese Kartenteile ({}/{}) …", "Reading map parts ({}/{}) …"),
    "a6_schritt": ('Werte die Karte aus …', 'Analysing the map …'),
    "a6_fertig": ("✓ Fertig: {} Länder, {} Städte.", "✓ Done: {} countries, {} cities."),
    "a6_fehler": ("Das hat nicht geklappt: {}", "That didn't work: {}"),

    "a7_titel": ("Autostart", "Autostart"),
    "a7_text": (
        "Soll Completionist mit Windows starten? Dann läuft es unauffällig im Hintergrund (Symbol unten "
        "rechts) und ist immer bereit, wenn du spielst. Tipp: Versteckt Windows das Symbol hinter dem Pfeil „^“, "
        "zieh es mit der Maus in die Leiste, dann bleibt es sichtbar.\n\n"
        "⚠ Ohne Autostart musst du Completionist vor dem Spielen selbst öffnen. Sonst wird erst beim "
        "nächsten Öffnen nachgeholt, was du inzwischen gespeichert hast.",
        "Should Completionist start with Windows? It then runs quietly in the background (icon at the "
        "bottom right) and is always ready when you play. Tip: if Windows hides the icon behind the “^” arrow, "
        "drag it onto the taskbar so it stays visible.\n\n"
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
    "uebernehmen": ("Übernehmen", "Apply"),
    "a8_liest": ("Spielstand wird gelesen …", "Reading the save …"),
    "a8_trotzdem": ("Verstanden – ich stelle das um und lege den Spielstand danach an",
                    "Understood – I'll change that and create the save afterwards"),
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
    "problem": ("Melden", "Report"),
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
    "k_land": ("Land komplett", "Country complete"), "k_gesamt": ("Gesamt", "Total"),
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
    "w_dlc_karte_unbekannt": ("Diese DLC-Datei enthält Kartendaten, die Completionist noch nicht kennt: {}. Ist das "
                              "ein Karten-DLC (neues Land), fehlen dessen Städte und Straßen in der Übersicht; schau "
                              "nach einem Update von Completionist oder melde es.",
                              "This DLC file contains map data that Completionist doesn't know yet: {}. If it's a "
                              "map DLC (a new country), its cities and roads are missing from the overview; look "
                              "for a Completionist update or report it."),
    "w_entpack_fehler": ("Beim Einlesen der Karte meldete der Extractor einen Fehler bei: {}. Es können Stadt- oder "
                         "Trophäennamen fehlen. Lies die Karte in den Einstellungen neu ein; hilft das nicht, melde "
                         "es bitte.",
                         "While reading the map, the extractor reported an error for: {}. City or trophy names may "
                         "be missing. Read the map again in the settings; if that doesn't help, please report it."),
    "w_dlc_unbekannt": ("Neue DLC-Datei seit dem Einlesen der Karte: {}. Ist das ein neuer Karten-DLC, kennt "
                        "Completionist dessen Straßen noch nicht; schau nach einem Update von Completionist. "
                        "Lackierungen und Zubehör sind kein Problem.",
                        "New DLC file since the map was read: {}. If it's a new map DLC, Completionist doesn't "
                        "know its roads yet; look for a Completionist update. Paint jobs and accessories are "
                        "fine."),
    "w_mods": ("Mods aktiv ({}). Das ist meist kein Problem.", "Mods active ({}). Usually not a problem."),
    "w_binaer": ("Der Spielstand ist im Binärformat gespeichert, das kann Completionist nicht lesen. So stellst du "
                 "um: Spiel beenden → „Dokumente\\Euro Truck Simulator 2\\config.cfg“ mit dem Editor öffnen → die "
                 "Zeile  uset g_save_format  auf  \"2\"  setzen → speichern → im Spiel einmal neu speichern.",
                 "The save is in binary format, which Completionist can't read. To switch: quit the game → open "
                 "“Documents\\Euro Truck Simulator 2\\config.cfg” in a text editor → set the line  uset "
                 "g_save_format  to  \"2\"  → save → save once again in the game."),
    "w_lesen": ("Spielstand konnte nicht gelesen werden: {}", "Couldn't read the save: {}"),
    "w_schreiben": ("Spielstand konnte nicht geschrieben werden (vielleicht kurz von einem anderen Programm "
                    "gesperrt). Nichts wurde verändert. Beim nächsten Speichern versucht Completionist es erneut. "
                    "({})",
                    "Couldn't write the save (maybe briefly locked by another program). Nothing was changed. "
                    "Completionist tries again the next time you save. ({})"),
    "w_unvollstaendig": ("Der Spielstand sieht unvollständig aus und wurde nicht verändert. Speichere im Spiel "
                         "noch einmal; bleibt die Meldung, melde es bitte über „Melden“.",
                         "The save looks incomplete and was not changed. Save again in the game; if this message "
                         "stays, please report it via “Report”."),
    "index_veraltet": ("Neue Version: Die Karte wird einmal neu eingelesen. Das dauert ein paar Minuten, danach "
                       "geht es von selbst weiter.",
                       "New version: the map is read once more. This takes a few minutes, then it carries on by "
                       "itself."),
    "beschaeftigt": ("Completionist liest gerade die Karte ein oder lädt ein Update. Bitte warte, bis das fertig ist, "
                     "dann kannst du beenden.",
                     "Completionist is reading the map or downloading an update. Please wait until it's done, then "
                     "you can quit."),
    "gespeichert": ("Gespeichert", "Saved"),
    "profile_gesucht": ("Gesucht um {}: {} Profil(e) gefunden", "Searched at {}: {} profile(s) found"),
    "einlesen_fehlgeschlagen": ("Die Karte konnte nicht eingelesen werden:\n{}\n\nBis das klappt, deckt Completionist "
                                "nichts auf. Versuch es erneut oder starte die Einrichtung neu.",
                                "The map couldn't be read:\n{}\n\nUntil that works, Completionist reveals nothing. "
                                "Try again or run setup again."),
    "autostart_fehler": ("Die Verknüpfung für den Autostart konnte nicht angelegt werden. Completionist startet "
                         "deshalb nicht mit Windows. Details stehen im Protokoll.",
                         "The autostart shortcut couldn't be created, so Completionist won't start with Windows. "
                         "Details are in the log."),
    "praefix_frage": ("Namensanfang von „{0}“ auf „{1}“ ändern?\n\n"
                      "Ab dann bearbeitet Completionist nur noch Spielstände, deren Name mit „{1}“ anfängt. "
                      "Spielstände mit dem alten Namen bleiben, wie sie sind, und werden nicht mehr angefasst.\n\n"
                      "Der neue Name trifft {2} Spielstand/Spielstände:",
                      "Change the name start from “{0}” to “{1}”?\n\n"
                      "From then on Completionist only edits saves whose name starts with “{1}”. Saves with the old "
                      "name stay as they are and aren't touched any more.\n\nThe new name matches {2} save(s):"),
    "praefix_keine": ("(noch keiner – leg im Spiel einen Spielstand mit diesem Namen an)",
                      "(none yet – create a save with this name in the game)"),
    "praefix_warnung": ("Achtung: Dieser Name ist sehr kurz oder trifft Autosaves bzw. viele Spielstände. Alle "
                        "Treffer würden bearbeitet (mit Sicherung). Sicher?",
                        "Careful: this name is very short or matches autosaves or many saves. All matches would be "
                        "edited (with a backup). Are you sure?"),
    "kofi_kurz": ("♥ Unterstützen", "♥ Support"),
    "kofi": ("♥ Completionist unterstützen", "♥ Support Completionist"),
    "projektseite": ("Projektseite auf GitHub", "Project page on GitHub"),
    "einlesen_status": ("Karte wird eingelesen ({} %) – Aufdecken wartet", "Reading the map ({} %) – revealing waits"),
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
    "u_text": ('Wähle einen Stand. Der jetzige wird vorher gesichert.\nDanach im Spiel ins Hauptmenü gehen, ohne zu speichern, und „{}“ laden.', 'Choose a state. The current one is backed up first.\nThen go to the main menu in the game without saving, and load “{}”.'),
    "u_sp_zeit": ("Zeitpunkt", "Time"), "u_sp_stand": ("Stand (nach den Regeln von damals)", "State (under the rules at the time)"),
    "u_sp_danach": ("Danach passiert", "What happened next"),
    "u_stand": ("{} Städte · {} Fotos · {}", "{} cities · {} photos · {}"),
    "u_land1": ("1 Land komplett", "1 country complete"),
    "u_laender": ("{} Länder komplett", "{} countries complete"),
    "u_danach_auf": ("aufgedeckt: {}", "revealed: {}"), "u_danach_zurueck": ("Sicherung zurückgeholt", "backup restored"),
    "u_neueste": ("neueste", "latest"),
    "neu_titel": ("Was ist neu", "What's new"),
    "neu_seit": ("Seit deiner letzten Version hat sich das geändert:", "Here's what changed since your last version:"),
    "neu_alle": ("Alle Versionen im Überblick:", "All versions at a glance:"),
    "u_platz_weg": ("Der Speicherplatz „{}“ existiert nicht mehr. Es wurde nichts zurückgeholt.",
                    "The save slot “{}” no longer exists. Nothing was restored."),
    "u_ok": ("Zurückgeholt. Geh im Spiel ins Hauptmenü, ohne zu speichern, und lade „{}“.", "Restored. Go to the main menu in the game without saving, and load “{}”."),
    "u_pause": ('Beim nächsten Speichern deckt Completionist wieder auf, was die Regeln erlauben. Jetzt pausieren?', 'On the next save Completionist reveals again what the rules allow. Pause now?'),
    "heute": ("Heute", "Today"), "gestern": ("Gestern", "Yesterday"),

    "fehlt_waehlen": ("Noch keine Daten. Speichere einmal im Spiel.", "No data yet. Save once in the game."),
    "fehlt_alles": ("In allen begonnenen Ländern ist alles geschafft. 🎉",
                    "Everything done in all started countries. 🎉"),
    "f_staedte": ("Städte", "Cities"), "f_trophaeen": ("Trophäen", "Trophies"), "f_videos": ("Videos", "Videos"),
    "f_frage": ("Fragezeichen", "Question marks"), "f_versteckt": ("Versteckte Straßen", "Hidden roads"),
    "f_versteckt_stadt": ("bei {}: {}", "near {}: {}"),
    "f_album": ("Fotoalbum nicht gefunden oder nicht lesbar", "Photo album not found or not readable"),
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
    "akzent_gruen": ("Grün", "Green"), "akzent_blau": ("Blau", "Blue"),
    "akzent_lila": ("Lila", "Purple"), "akzent_rot": ("Rot", "Red"),
    "akzent_orange": ("Orange", "Orange"), "akzent_tuerkis": ("Türkis", "Turquoise"),
    "akzent_pink": ("Pink", "Pink"), "akzent_gelb": ("Gelb", "Yellow"),
    "akzent_lime": ("Lime", "Lime"), "akzent_indigo": ("Indigo", "Indigo"), "akzent_grau": ("Grau", "Grey"),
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
    "e_unterstuetzen": ("Knopf „♥ Unterstützen“ oben anzeigen (im „?“ bleibt er immer)",
                        "Show the “♥ Support” button at the top (it always stays in “?”)"),
    "e_ton": ("Ton bei neuen Städten und kompletten Ländern", "Sound for new cities and completed countries"),
    "e_autostart": ("Mit Windows starten", "Start with Windows"),
    "e_updates": ("Nach Updates suchen (beim Start und einmal am Tag)", "Check for updates (at start and once a day)"),
    "e_farben": ("Farben der Kategorien", "Category colours"),
    "e_farben_zurueck": ("Standardfarben", "Default colours"),
    "e_spiel": ("Spiel und Spielstände", "Game and saves"),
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
    "e_version": ('Version {} · Lizenz GPL v3 · keine Telemetrie', 'Version {} · licence GPL v3 · no telemetry'),
    "upd_da": ("Version {} ist da", "Version {} is available"),
    "upd_spaeter": ("Später", "Later"),
    "upd_jetzt": ("Jetzt aktualisieren", "Update now"),
    "upd_veraltet": ("Version {} hat bekannte Fehler und verändert deshalb keine Spielstände mehr. Bitte auf "
                     "mindestens {} aktualisieren. Ansehen, Rückgängig und Sicherungen funktionieren weiter.",
                     "Version {} has known bugs and therefore no longer changes saves. Please update to at least "
                     "{}. Viewing, undo and backups still work."),
    "w_veraltet": ("Nicht aufgedeckt: Diese Version ist zu alt (bekannte Fehler). Bitte aktualisieren.",
                   "Not revealed: this version is too old (known bugs). Please update."),
    "upd_tragbar": ("Du benutzt die ZIP-Fassung ohne Installation. Lade die neue ZIP von der Download-Seite, "
                    "entpacke sie und ersetze damit den alten Ordner. Deine Einstellungen und Sicherungen bleiben, "
                    "sie liegen nicht im Programmordner.",
                    "You're using the ZIP version without installation. Download the new ZIP from the download "
                    "page, unpack it and replace the old folder with it. Your settings and backups stay, they "
                    "aren't stored in the program folder."),
    "upd_seite": ("Download-Seite öffnen", "Open download page"),
    "upd_laedt": ("Update wird geladen …", "Downloading update …"),
    "upd_fehler": ("Update fehlgeschlagen: {}", "Update failed: {}"),
    "upd_nur_exe": ("Updates gehen nur mit der installierten Fassung.",
                    "Updates only work with the installed version."),
    "upd_info": ("Das Installationsprogramm der neuen Version wird geladen und geprüft. Completionist schließt "
                 "sich dann kurz, wird aktualisiert und startet von selbst neu. Deine Einstellungen bleiben.",
                 "The installer of the new version is downloaded and checked. Completionist then closes "
                 "briefly, is updated and restarts by itself. Your settings are kept."),
    "m_titel": ("Melden", "Report"),
    "m_art": ("Was möchtest du melden?", "What would you like to report?"),
    "m_art_F": ("Fehler", "Bug"), "m_art_W": ("Wunsch", "Wish"), "m_art_H": ("Hilfe / Frage", "Help / question"),
    "m_art_S": ("Sonstiges", "Other"),
    "m_info_F": ("Etwas funktioniert nicht oder sieht falsch aus.", "Something doesn't work or looks wrong."),
    "m_info_W": ("Eine Idee, was Completionist noch können sollte.", "An idea for what Completionist should do."),
    "m_info_H": ("Du kommst nicht weiter oder willst wissen, ob etwas normal ist.",
                 "You're stuck or want to know whether something is normal."),
    "m_info_S": ("Lob, Rückmeldung oder alles andere.", "Praise, feedback or anything else."),
    "m_frage_F": ("Was hast du gemacht? Was ist passiert? Was hättest du erwartet?",
                  "What did you do? What happened? What did you expect?"),
    "m_frage_W": ("Was soll Completionist können? Wofür brauchst du das?",
                  "What should Completionist be able to do? What do you need it for?"),
    "m_frage_H": ("Wobei kommst du nicht weiter?", "Where are you stuck?"),
    "m_frage_S": ("Was möchtest du sagen?", "What would you like to say?"),
    "m_spielstand": ("Spielstand und die zwei letzten Sicherungen mitschicken (ca. {} MB)",
                     "Include the save and its two latest backups (approx. {} MB)"),
    "m_spielstand_i": ("Hilft sehr bei der Fehlersuche. Spielstand und Sicherungen werden nicht verändert und "
                       "enthalten u. a. Profil- und Firmennamen, Geld, Fahrer und Fahrzeuge.",
                       "Helps a lot when looking for bugs. The save and backups are sent unchanged and contain, "
                       "among other things, your profile and company name, money, drivers and trucks."),
    "m_github_oeffentlich": ("Meldungen auf GitHub sind öffentlich. Wenn du den Spielstand mitschickst, kann ihn "
                             "samt Sicherungen jeder herunterladen – mit Profil- und Firmennamen.\n\nTrotzdem mit Spielstand auf "
                             "GitHub melden? Sicherer ist der Weg per E-Mail.",
                             "Reports on GitHub are public. If you include the save, anyone can download it and its "
                             "backups – including your profile and company name.\n\nReport on GitHub with the save anyway? "
                             "E-mail is the safer way."),
    "m_bericht_info": ("Completionist legt einen Bericht als ZIP bei: Protokolle der letzten 7 Tage, Einstellungen, "
                       "Systemangaben und Karten-Diagnose. Windows-Benutzer- und Profilnamen werden darin unkenntlich "
                       "gemacht (nicht im Spielstand).",
                       "Completionist adds a report as a ZIP: logs of the last 7 days, settings, system details and "
                       "the map diagnosis. Windows user and profile names are anonymised in it (not in the save)."),
    "m_mail": ("Per E-Mail senden", "Send by e-mail"),
    "m_zu_kurz": ("Bitte etwas genauer beschreiben (mind. 15 Zeichen).", "Please describe it in a bit more detail "
                  "(at least 15 characters)."),
    "m_github": ("Auf GitHub melden (Konto nötig)", "Report on GitHub (account needed)"),
    "m_github_anhang": ("Bericht: bitte die Datei {} hier hineinziehen.", "Report: please drag the file {} in here."),
    "m_text_einfuegen": ("(Bitte den Text aus Completionist hier einfügen.)",
                         "(Please paste the text from Completionist here.)"),
    "m_fertig_titel": ("Fast fertig", "Almost done"),
    "m_fertig_mail": ("Fast fertig! So soll deine Mail aussehen. Öffnet sich kein Mailprogramm, schreib sie einfach "
                      "im Browser:",
                      "Almost done! This is what your e-mail should look like. If no mail program opens, just write "
                      "it in your browser:"),
    "m_fertig_github": ("Fast fertig! Zieh die markierte ZIP-Datei in das Textfeld auf GitHub und sende die Meldung ab.",
                        "Almost done! Drag the highlighted ZIP file into the text box on GitHub and submit."),
    "m_an": ("An:", "To:"), "m_betreff": ("Betreff:", "Subject:"), "m_textzeile": ("Text:", "Text:"),
    "m_anhaengen": ("Anhängen:", "Attach:"),
    "m_anhang_wo": ("{} (im geöffneten Ordner markiert)", "{} (highlighted in the opened folder)"),
    "m_kopieren": ("Kopieren", "Copy"), "m_kopiert": ("Kopiert", "Copied"),
    "m_kennung": ("Deine Kennung: {}", "Your reference: {}"), "m_fertig": ("Fertig", "Done"),
    "l_warnung1": ("Alle Completionist-Daten löschen?\n\nGelöscht werden nur die Daten von Completionist: "
                   "Einstellungen, Sicherungen, Kartenübersicht und Protokolle (Ordner {}) sowie der Autostart.\n\n"
                   "In Euro Truck Simulator 2 wird nichts gelöscht und nichts verändert. Deine Spielstände bleiben "
                   "genau so, wie sie sind – auch mit allem, was Completionist dort schon aufgedeckt hat.",
                   "Delete all Completionist data?\n\nOnly Completionist's own data is deleted: settings, backups, "
                   "map summary and logs (folder {}) and the autostart.\n\nNothing is deleted or changed in Euro "
                   "Truck Simulator 2. Your saves stay exactly as they are – including everything Completionist "
                   "has already revealed there."),
    "l_warnung2": ("Bist du sicher? Mit den Sicherungen geht auch „Rückgängig“ verloren. Danach lässt sich nichts "
                   "mehr zurückholen.",
                   "Are you sure? With the backups, “Undo” is gone too. Nothing can be restored afterwards."),
    "l_rueckmeldung": ("Schade, dass du gehst. Hattest du ein Problem, oder hat dir etwas gefehlt? Eine kurze "
                       "Meldung hilft, Completionist besser zu machen.",
                       "Sorry to see you go. Did you have a problem, or was something missing? A short report helps "
                       "make Completionist better."),
    "l_melden": ("Problem melden", "Report a problem"), "l_ueberspringen": ("Überspringen", "Skip"),
    "l_auswahl": ("Was soll gelöscht werden?\n\n„Nur Daten löschen“: Completionist bleibt installiert und startet "
                  "beim nächsten Mal wie neu.\n„Daten und Programm löschen“: danach öffnet sich die "
                  "Windows-Deinstallation für Completionist.",
                  "What should be deleted?\n\n“Delete data only”: Completionist stays installed and starts fresh next "
                  "time.\n“Delete data and program”: the Windows uninstaller for Completionist opens afterwards."),
    "l_auswahl_zip": ("Die Daten werden gelöscht. Weil du die ZIP-Fassung benutzt, löschst du das Programm danach "
                      "einfach selbst: Der Programmordner öffnet sich, du kannst ihn dann in den Papierkorb ziehen.",
                      "The data will be deleted. Since you use the ZIP version, you delete the program yourself "
                      "afterwards: the program folder opens and you can move it to the recycle bin."),
    "l_nur_daten": ("Nur Daten löschen", "Delete data only"), "l_alles": ("Daten und Programm löschen",
                                                                       "Delete data and program"),
    "l_beschaeftigt": ("Completionist bearbeitet gerade noch einen Spielstand. Es wurde nichts gelöscht – "
                       "versuch es in einer Minute noch einmal.",
                       "Completionist is still working on a save. Nothing was deleted – please try again in a "
                       "minute."),
    "l_tschuess_titel": ("Tschüss", "Goodbye"),
    "l_tschuess_daten": ("Alles gelöscht. Danke, dass du Completionist ausprobiert hast – gute Fahrt!",
                         "Everything deleted. Thanks for trying Completionist – drive safe!"),
    "l_tschuess_alles": ("Alles gelöscht. Danke, dass du Completionist ausprobiert hast – gute Fahrt!\n\n"
                         "Gleich öffnet sich die Deinstallation.",
                         "Everything deleted. Thanks for trying Completionist – drive safe!\n\nThe uninstaller "
                         "opens next."),
    "l_tschuess_zip": ("Alles gelöscht. Danke, dass du Completionist ausprobiert hast – gute Fahrt!\n\n"
                       "Gleich öffnet sich der Programmordner, den kannst du jetzt löschen.",
                       "Everything deleted. Thanks for trying Completionist – drive safe!\n\nThe program folder "
                       "opens next; you can delete it now."),
    "l_deinst_fehler": ("Die Deinstallation ließ sich nicht starten. Entferne Completionist über Windows-Einstellungen "
                        "→ Apps.", "The uninstaller couldn't be started. Remove Completionist via Windows Settings "
                        "→ Apps."),
    "tray_oeffnen": ("Öffnen", "Open"), "tray_beenden": ("Beenden", "Quit"),
    "noti_titel": ("Completionist", "Completionist"),
    "im_hintergrund": ("Completionist läuft im Hintergrund weiter (Symbol unten rechts).",
                       "Completionist keeps running in the background (icon at the bottom right)."),
}

# Standardfarben der Kategorien. Stadt (Gold), Video (Lila), Fragezeichen (Grau) und Garage (Braun) nach den
# Symbolen der Spielkarte; jede Farbe ist auf hellem und dunklem Hintergrund lesbar, jeder Farbton nur einmal.
FARBEN_STANDARD = {
    "stadt": "#c8962e", "land": "#4f9a2a", "video": "#a23fd0", "frage": "#8a8a8a",
    "trophaee": "#3d85d8", "versteckt": "#d64f8f", "garage": "#a0582a", "gesamt": "#1a9e94",
    "nichts": "#7d93ab", "warnung": "#d92b2b",
}
FARB_TEXT = {"stadt": "k_stadt", "land": "k_land", "video": "k_video",
             "frage": "k_frage", "trophaee": "k_trophaee", "versteckt": "k_versteckt", "garage": "k_garage",
             "gesamt": "k_gesamt", "nichts": "k_nichts", "warnung": "k_warnung"}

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
    "uk": ("Großbritannien", "United Kingdom"),
}


def ist_farbe(v):
    """True fuer Farben wie '#a1b2c3' (alles andere aus einer von Hand geaenderten Einstellungsdatei wird
    ignoriert, sonst stuerzt das Zeichnen ab)."""
    return isinstance(v, str) and re.fullmatch(r"#[0-9a-fA-F]{6}", v) is not None


def sortier_name(name):
    """Sortierschluessel ohne Umlaut-Probleme: Österreich bei O, Dänemark vor Deutschland."""
    import unicodedata
    return unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode().casefold()


def land_name(k):
    p = LAENDER.get(k)
    if not p:
        return k.replace("_", " ").title()
    return p[1] if SPRACHE == "en" else p[0]
