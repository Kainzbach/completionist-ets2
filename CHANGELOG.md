# Änderungen / Changelog

## 0.3.2 – Early Access (2026-12)

- **Fenster stockt nicht mehr:** Die Länder-Tabelle bestand aus über 1000 einzelnen Fensterteilen. Jedes Neuzeichnen
  (Start, nach dem Speichern, Sortieren, anderer Spielstand) hielt das Fenster an, unter Windows gemessen etwa eine
  Sekunde. Jetzt wird sie auf eine einzige Zeichenfläche gemalt.
- **Einrichtung neu starten:** Nach dem Einlesen im Assistenten werden „Was fehlt“ und alle Spielstände sofort neu
  geprüft. Assistent und Einstellungen benutzen dafür jetzt denselben Ablauf.
- **Rückgängig:** Schon gezeigte Mod- und DLC-Hinweise kommen danach nicht noch einmal.
- **Karte einlesen:** Die Prüfung unbekannter DLCs zeigt ihren Fortschritt an.
- **Start:** Eine beschädigte Datei `instanz.ausweis` verhindert den Start nicht mehr.
- **Nach dem Speichern:** Der Spielstand wird nur noch einmal statt zweimal ausgewertet.
- **Sicherheit:** Jede Weiterleitung beim Herunterladen wird geprüft, bevor sie aufgerufen wird. Für jede Art von
  Download gilt eine eigene Obergrenze. Der heruntergeladene Extractor wird vor jedem Einlesen gegen eine feste
  Prüfsumme geprüft.
- Aufgeräumt: nicht benutzter Code entfernt. Bau-Zwischenergebnisse werden nur noch 5 Tage aufgehoben.

*English:* The country table is drawn on a single canvas (it froze the window for about a second on every redraw);
“Run setup again” refreshes everything right away; hints aren't repeated after “Undo”; progress is shown while
checking unknown DLCs; a damaged `instanz.ausweis` no longer prevents the start; saves are evaluated once instead of
twice. Security: every download redirect is checked before it is followed, size limits per kind of download, and the
downloaded extractor is verified against a fixed checksum before each use. Unused code removed.

## 0.3.1 – Early Access (2026-12)

**Fehlerbehebungen** aus der Prüfung von 0.3.0. Nur Fehler, die Spieler treffen können; kein Umbau.

- **Zwei Completionist gleichzeitig:** Eine Verbindung mit fremden Zeichen (z. B. ein Umlaut) legte die Erkennung
  des laufenden Programms dauerhaft lahm. Danach liefen zwei Completionist und konnten dieselben Spielstände doppelt
  bearbeiten. Jetzt wird jede Anfrage einzeln abgefangen.
- **Sicherungen bei Zeitumstellung:** Sprang die Uhr zurück (Ende der Sommerzeit), wurden Sicherungen falsch sortiert,
  doppelt angelegt und im schlimmsten Fall die neueren weggeräumt. Die Reihenfolge hängt jetzt an einer laufenden
  Nummer statt an der Uhrzeit.
- **Neue Karten-DLCs schon beim Einrichten:** Ein DLC mit Kartendaten, das Completionist nicht kennt (z. B. ein neues
  Land), wird jetzt auch gemeldet, wenn es beim Einlesen der Karte schon installiert war. Lackierungen und Zubehör
  haben keine Kartendaten und werden nicht gemeldet.
- **Entpacken:** Meldet der Extractor beim Einlesen einen Fehler, erscheint ein Hinweis (es können Stadt- oder
  Trophäennamen fehlen), statt dass er still verschluckt wird.
- **„Alles löschen“** friert das Fenster nicht mehr bis zu einer Minute ein. Ist Completionist nach einer Minute
  noch mit einem Spielstand beschäftigt, wird abgebrochen statt trotzdem gelöscht.
- **Melden:** Der Haken nennt jetzt ehrlich, dass auch die zwei letzten Sicherungen mitgehen.
- **Programmordner:** Englische und deutsche README liegen bei, mit funktionierenden Links (auch in der ZIP-Fassung).
- **FAQ Virenscanner:** Zuerst „beim Hersteller als Fehlalarm melden“; eine Ausnahme nur noch als Notlösung, die man
  danach wieder entfernt.

*English:* Bug fixes from the 0.3.0 review, only issues players can hit. A malformed local connection could disable
the single-instance check (two Completionist editing the same saves); the clock going back (end of daylight saving
time) mis-sorted backups; an unknown map DLC already installed during setup is now reported; extractor errors while
reading the map are shown; “Delete everything” no longer freezes the window and aborts instead of deleting when busy;
the report checkbox mentions the two backups; both READMEs ship with working links; antivirus FAQ recommends
reporting the false positive first.

## 0.3.0 – Early Access (2026-12)

**Robustheit und Datenschutz.** Nach einer gründlichen Prüfung des Codes (auch durch Dritte) wurden alle als schwer
eingestuften Fehler behoben. Getestet mit ETS2 1.62.

Datenschutz
- **Melden:** Der Spielstand ist nie mehr vorausgewählt. Wer ihn auf GitHub mitschicken will, wird vorher gewarnt,
  dass Meldungen dort öffentlich sind. Der Hinweistext nennt jetzt ehrlich, was im Spielstand steht.
- Profilnamen werden im Bericht nur als ganzes Wort ersetzt („Max“ macht „Maximum“ nicht mehr kaputt), Pfade auch
  in anderer Schreibweise. Lange Beschreibungen kommen nicht mehr abgeschnitten im Mail-Link an.

Spielstände und Sicherungen
- **Gesperrter Spielstand** (z. B. Virenscanner): Früher legte Completionist alle paar Sekunden eine neue Sicherung an,
  bis alle älteren verdrängt waren. Jetzt einmal eine Meldung, keine zusätzliche Kopie, neuer Versuch beim nächsten
  Speichern.
- **Speichern während der Bearbeitung:** Speichert das Spiel in genau diesem Moment neu, schreibt Completionist nicht
  mehr darüber, sondern bearbeitet den neueren Stand.
- Die allererste Sicherung (Stand vor Completionist) bleibt dauerhaft. Gleiche Stände werden nicht doppelt gesichert.
- Dateien werden auf die Platte gezwungen, bevor sie ersetzt werden (Stromausfall). Reste wie `game.sii.neu` werden
  aufgeräumt.
- Eine geschweifte Klammer in einem Namen machte den Spielstand für Completionist „unvollständig“; er wurde still
  übersprungen. Behoben; unvollständige Stände werden jetzt gemeldet.
- „Rückgängig“ meldet keinen Erfolg mehr, wenn der Speicherplatz nicht mehr existiert.

Sicherheit
- Update-Start: Pfade stehen nicht mehr in der `cmd`-Befehlszeile; `%` oder `&` im Windows-Benutzernamen machten
  ihn kaputt. Unter Windows im Bau mit einem solchen Ordner geprüft.
- Downloads nur noch von GitHub-Adressen, mit Größengrenze. Vorabversionen (Pre-releases, z. B. Prüf-Builds) werden
  nie als Update angeboten; Versionen mit Zusatz werden richtig verglichen (0.3.0-rc1 ist älter als 0.3.0).
- Ein zweiter Programmstart kann das laufende Programm nur mit einem Ausweis aus dem eigenen Datenordner beenden;
  eine hängende Verbindung blockiert nichts mehr. Liest die laufende Version gerade die Karte ein, bleibt sie offen.
- Kartenübersicht wird mit einem eingeschränkten Lader gelesen (keine Codeausführung über eine untergeschobene Datei).
- Selbst gewählter Extractor wird nur benutzt, solange er unverändert ist (Prüfsumme). Entpackte Spielstände haben
  eine Größengrenze.
- Bau: Actions auf feste Commits, Pakete mit Prüfsummen (`requirements-lock.txt`), Schreibrechte nur im
  Release-Schritt, Build-Bescheinigung vor dem Release und Pflicht, Lizenzhinweise (`THIRD-PARTY-NOTICES.txt`).

Weitere Fehler
- Ordner von American Truck Simulator wurde als ETS2 akzeptiert.
- Fenster fror ein, wenn man Bedingungen umschaltete, während Completionist wartete; Dateizugriffe in Schritt 8 des
  Assistenten laufen jetzt im Hintergrund.
- Kaputte oder von Hand geänderte Einstellungen verhindern den Start nicht mehr.
- Einlesen: Ob die Karte entpackt wurde, wird geprüft (Fehler beim Entpacken von Namen und Definitionen erst ab
  0.3.1), ein übrig gebliebener Temp-Ordner bricht nichts mehr ab, kein
  unnötiges Bremsen mehr beim Fortschritt.
- Neue DLC-Dateien seit dem Einlesen der Karte, die Completionist nicht kennt (z. B. ein neuer Karten-DLC), werden
  einmal als Hinweis gemeldet. Hinweise zu Mods kommen nur noch einmal pro Spielstand statt bei jedem Speichern
  (bekannte Kartenmods wie ProMods weiterhin jedes Mal). Irland ist aus der Länderliste, bis es das DLC gibt.
- Update-Suche auch einmal am Tag, nicht nur beim Start.
- **Mindestversion:** Steht im Release-Text eine Mindestversion, verändern ältere Versionen (ab 0.3.0) keine
  Spielstände mehr und zeigen einen roten Balken mit Update-Knopf. Ansehen, Rückgängig und Sicherungen gehen weiter,
  ohne Internet wird nichts gesperrt.
- Protokoll fasst gleiche Meldungen zusammen und wächst nicht mehr unbegrenzt.
- Oberfläche: Namensanfang mit „Übernehmen“, Tabelle und Abschnitte per Tastatur, englisches Datum unabhängig von der
  Windows-Sprache, Hinweis bei zu kurzer Meldung, Texte passen sich der Fensterbreite an.

Doku
- README aufgeteilt: Startseite auf Englisch (`README.md`) und Deutsch (`README.de.md`), Anleitung und FAQ unter
  `docs/`, neue FAQ zu Virenscanner-Fehlalarmen, `SECURITY.md`. Virenscanner-Ausnahme nur noch für die Programmdatei.

*English:* Robustness and privacy release after a thorough code review. Reports no longer include the save by
default, and GitHub (public) asks first. A locked save no longer floods and pushes out the backups; a save written by
the game during processing is no longer overwritten; the very first backup is kept for good. Safer update start
(paths no longer in the `cmd` line), GitHub-only downloads with size limits, pre-releases never offered as updates,
protected single-instance port, restricted map-index loader, pinned and hash-checked build with mandatory
attestation and third-party notices. Many smaller fixes (ATS folder, freezes, broken settings, extractor errors,
unknown DLC hint, daily update check, log size, keyboard access). New: a minimum version in the release text makes
older versions (from 0.3.0 on) stop changing saves until updated. README split into English/German start pages with
guide and FAQ under `docs/`.

## 0.2.1 – Early Access (2026-12)

**Updates funktionieren wieder.** Wer 0.1.0 oder 0.2.0 hat, installiert 0.2.1 bitte einmal von Hand; danach kommen
Updates wieder automatisch. Getestet mit ETS2 1.62.

- **Update-Hinweis:** In 0.1.0 und 0.2.0 fehlte sein Text. Completionist fand die neue Version, brach beim Anzeigen
  aber ab – der Hinweis blieb aus, und in 0.1.0 konnte das Hauptfenster danach leer bleiben.
- **Update installieren:** Das unsichtbare Setup startete, während Completionist noch lief, sah das Programm als
  geöffnet und brach still ab. Jetzt startet es erst drei Sekunden nach dem Beenden und schreibt `setup-log.txt`
  in den Ordner `updates`.
- **Neue Version als Fenster:** Gibt es ein Update, kommt einmal ein Fenster mit „Jetzt aktualisieren“ oder „Später“
  (dann wieder nach 7 Tagen). Nicht während die Karte eingelesen wird und nicht, solange nur das Tray-Symbol da ist.
  Der Balken oben bleibt wie bisher.
- Fehlt künftig ein Text, zeigt das Programm den internen Namen statt abzustürzen. Ein Test prüft, dass jeder
  benutzte Text vorhanden ist.
- Aufgeräumt: doppelten Code beim Beenden und in der Statusanzeige zusammengelegt, Unbenutztes entfernt.

*English:* Updates work again. If you have 0.1.0 or 0.2.0, please install 0.2.1 once by hand; after that, updates come
automatically. Tested with ETS2 1.62. Fixed: the update notice crashed (missing text), and the silent installer
quit because Completionist was still running – it now starts three seconds after Completionist closes and writes
`setup-log.txt` to the `updates` folder. New: a window offers the update once (“Update now” / “Later”, then again
after 7 days). Small clean-ups.

## 0.2.0 – Early Access (2026-12)

**Komplette Länder stehen jetzt auch in der Spielstatistik auf 100 %.** Geprüft mit allen 36 Ländern. Vorher blieben
viele bei 99,9x % hängen, aus mehreren Gründen:

- **DLC-Kennzeichen:** Kennzeichen an Stücken der Grundkarte wurden falsch gedeutet (z. B. galten tausende Stücke auf
  dem Balkan als „Krone“, 25 in Deutschland als „Feldbinder“). Ohne dieses DLC fehlten sie. Für das Aufdecken von
  Straßen zählt jetzt nur noch, aus welcher DLC-Kartendatei ein Stück stammt; Bedingungen (Städte, Aussichtspunkte,
  Händler) prüfen weiter alles.
- **Grenzsaum:** Spiel und Completionist rechnen Stücke an Grenzübergängen teils unterschiedlich zu. Beim kompletten
  Land werden deshalb auch die Straßenstücke bis drei Schritte hinter der Grenze aufgedeckt; im Nachbarland kann so
  ein kleiner Rest (meist unter 1 %, in kleinen Ländern einige Prozent) schon gelb sein.
- **Karte genauer gelesen:** Kam die ID eines Straßenstücks in den Kartendaten zuerst als Verweis in einem anderen
  Eintrag vor, hielt Completionist es für etwas anderes und ließ es aus (z. B. am Fähranleger Seyðisfjörður). Jetzt
  zählt der Eintrag, dessen Begrenzung zu den Knoten passt. Objekte, die keine Straße sein sollen, sich aber einen
  Kartenknoten mit einer Straße teilen, werden beim kompletten Land vorsorglich mit aufgedeckt.
- **Neu einlesen:** Nach dem Update liest Completionist die Karte einmal neu ein. Solange steht oben rot „Karte wird
  eingelesen (x %) – Aufdecken wartet“. Beim Einlesen entsteht `diagnose_karte.txt` im Datenordner (für
  Fehlerberichte).

**Rückgängig**

- Die älteste Sicherung ließ sich nicht zurückholen („Datei nicht gefunden“). Behoben.
- 20 statt 10 Sicherungen pro Spielstand.
- Das Fenster sagt, dass man im Spiel erst ohne Speichern ins Hauptmenü geht und dann lädt; die Spalte heißt
  „Stand (nach den Regeln von damals)“.

**Bedienung und Aussehen**

- **Ohne Installation:** zusätzlich `Completionist-x.y.z-portable.zip`. Das Programm erkennt diese Fassung und
  zeigt bei Updates einen Link zur Download-Seite statt das Installationsprogramm zu laden.
- **Ton statt Windows-Meldung:** Beim Aufdecken gibt es nur noch den Ton (an/aus unter Einstellungen → Programm).
  Windows zeigt Benachrichtigungen nicht an, solange ein Spiel im Vollbild läuft.
- **Spielstand-Auswahl:** Profil zuerst („ef · Completionist 2“), sortiert nach Profil und Name.
- **Einrichtung neu starten** hat auf der ersten Seite einen Knopf „Abbrechen“ (nicht mehr mitten im Einlesen).
- **Rückmeldungen:** Einstellungen zeigen kurz „✓ Gespeichert“, „Erneut suchen“ zeigt Uhrzeit und Anzahl der Profile.
- **Nicht mittendrin beenden:** Während die Karte eingelesen oder ein Update geladen wird, lässt sich Completionist
  nicht beenden. Schlägt das Einlesen fehl, kommt eine Meldung mit „Karte neu einlesen“ und „Einrichtung neu starten“.
- **Autostart:** Klappt das Anlegen der Verknüpfung nicht, gibt es eine Meldung; Tipp zum Symbol hinter dem Pfeil.
- **Hilfe (?)** zeigt die Version, einen Link zur Projektseite und „♥ Completionist unterstützen“ (Ko-fi, freiwillig).
- **♥ Unterstützen** oben neben „Melden“ führt zu Ko-fi (freiwillig); lässt sich in den Einstellungen ausblenden.
- **Melden statt „Problem melden“:** Fehler, Wunsch, Hilfe/Frage oder Sonstiges, mit Pflicht-Beschreibung und Kennung
  (z. B. F261212-CXRPKA). Senden per E-Mail an completionist@kainzbach.com – ohne GitHub-Konto – oder über GitHub.
  Der Bericht enthält jetzt auch die Karten-Diagnose; bei Fehlern auf Wunsch den Spielstand.
  Behoben: Unter Windows brach das Erstellen des Berichts mit einem Fehler ab.
- **Alles löschen** in fünf Schritten (zwei Warnungen, Rückmeldung, Auswahl „Nur Daten“ oder „Daten und Programm“,
  Abschied); „Daten und Programm“ startet die Windows-Deinstallation.
- **Namensanfang ändern:** Vorher erklärt ein Fenster, was passiert, und zeigt, welche Spielstände der neue Name trifft;
  bei sehr kurzen Namen, Autosaves oder vielen Treffern gibt es eine Warnung.
- **Während des Einlesens** bleibt das Fenster auf der Übersicht (andere Reiter gesperrt) und flüssig.
- **Steam Cloud:** Der Assistent nennt Cloud-Profile mit Namen und zeigt, wie man sie auf lokal umstellt.
- **Flaggen überarbeitet:** echte Größe (3:2), rechts weich auslaufend, vereinfachte Wappen, wo sie Flaggen
  unterscheiden (Kroatien, Slowakei, Slowenien, Serbien, Albanien, Montenegro, Nordmazedonien, Türkei, Kosovo,
  Griechenland, Portugal, Spanien), dazu Union Jack, Schweizer Kreuz und Bosnien mit Sternen.
- **Akzentfarben** nach dem Farbkreis sortiert, neu: Lime, Indigo, Grau. „Standard“ entfällt (wird zu Blau).
- **Kategorie-Farben:** neue Standardfarben nach den Symbolen der Spielkarte; „Gesamt“ hat eine eigene, einstellbare
  Farbe. Selbst gewählte Farben bleiben.
- **Mod-Namen** mit Sonderzeichen (z. B. „—“) werden richtig angezeigt.
- **Protokoll:** Geänderte Regeln werden mitgeschrieben.

**Release und README**

- Setup und ZIP mit Prüfsummen und GitHub-Build-Bescheinigung; Releases sind keine Vorab-Versionen mehr.
- Neuer Kopf mit Bildern, „Was macht das?“, zwei Download-Wege, neue FAQ (u. a. ohne Karten-DLCs, Rückgängig).

---

**Complete countries now show 100 % in the game's statistics too** (checked with all 36 countries):

- **DLC markers** on base-map pieces were misread (thousands of Balkan pieces counted as “Krone”); without that DLC
  they were missing. Revealing roads now only checks which DLC map file a piece is from; conditions still check all.
- **Border strip:** road pieces up to three steps across the border are revealed too; a small part of the
  neighbouring country may already be yellow.
- **Map read more accurately:** pieces whose ID first appeared as a reference elsewhere were skipped (e.g. the
  Seyðisfjörður ferry). Objects sharing a map node with a road are revealed too, as a precaution.
- **Read again:** after the update the map is read once; meanwhile a red notice shows at the top. A diagnosis file
  `diagnose_karte.txt` is written for reports.

**Undo:** the oldest backup can be restored again; 20 instead of 10 backups; the dialog says to go to the main menu
without saving before loading.

**Usage and look:** ZIP without installation; sound instead of Windows notifications; save selection shows the
profile first; “Run setup again” can be cancelled on its first page; short “✓ Saved” / search feedback; no quitting
while the map is read or an update downloads, and a clear message with retry if reading fails; autostart errors are
reported; help shows the version, a link to the project page and “♥ Support Completionist” (Ko-fi, voluntary); a “♥ Support” button next to “Report” can be hidden in the settings; “Report” for bugs, wishes, questions and other feedback by e-mail (no account) or GitHub, with a reference ID; “Delete everything” in five steps with optional uninstall; changing the name start asks first and lists the matching saves; while the map is read the window stays on the overview; Steam Cloud profiles named; flags reworked; new accent colours
(lime, indigo, grey); new category colours with “Total”; mod names with special characters; rule changes logged.

**Release and README:** setup and ZIP with checksums and build attestation, no longer pre-releases; new README
header and FAQ.

## 0.1.0 – Beta (2026-12)

Erste öffentliche Version / first public release.

- **Städte:** Besuchte Städte werden komplett aufgedeckt (Straßen, Kreuzungen, Plätze, Firmengelände); versteckte
  Straßen bleiben grau.
- **Länder:** Ein Land wird komplett aufgedeckt, wenn alle eingeschalteten Bedingungen erfüllt sind: Städte,
  Trophäen, Aussichtspunkte, Fragezeichen (Händler, Agenturen), große Garage in der Hauptstadt, optional alle
  versteckten Straßen selbst gefahren.
- Nur Spielstände, deren Name mit „Completionist“ beginnt; vor jeder Änderung eine Sicherung (die letzten 10),
  „Rückgängig“ jederzeit. Halb geschriebene Spielstände werden nicht angefasst.
- Übersicht mit Länder-Tabelle, „Was fehlt“, Protokoll, Einstellungen; Assistent für die Einrichtung; Deutsch und
  Englisch; Hell/Dunkel mit Akzentfarben.
- Liest die Karte einmalig mit dem SCS Extractor (feste, per SHA-256 geprüfte Version); erkennt Spiel- und
  DLC-Updates und liest dann neu ein.
- Keine Telemetrie; Verbindungen nur zu GitHub (Extractor, Update-Prüfung).

- **Cities:** visited cities are fully revealed (roads, junctions, squares, company areas); hidden roads stay grey.
- **Countries:** a country is fully revealed once all enabled conditions are met: cities, trophies, viewpoints,
  question marks (dealers, agencies), large garage in the capital, optionally all hidden roads driven.
- Only saves whose name starts with "Completionist"; a backup before every change (last 10), undo any time.
  Half-written saves are left alone.
- Overview with country table, "What's missing", log, settings; setup assistant; German and English; light/dark
  with accent colours.
- Reads the map once with the SCS Extractor (fixed version, verified by SHA-256); detects game and DLC updates and
  re-reads.
- No telemetry; connections only to GitHub (Extractor, update check).
