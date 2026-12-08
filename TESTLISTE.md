# Testliste

Hake ab, was klappt. Bei Problemen: Uhrzeit notieren und am Ende **Problem melden** benutzen.

**Sicherheit vorher:** nur ein Testprofil oder eine Kopie benutzen · Steam Cloud für das Profil aus ·
Spielordner (Steam, 227300) wird nie angefasst.

## A. Installation, erster Start und Assistent
- [ ] Virenscanner (z. B. Defender) lässt das Installationsprogramm in Ruhe – falls nicht: Name des Funds notieren
- [ ] Windows-Hinweis (SmartScreen) beim Installationsprogramm; „Weitere Informationen → Trotzdem ausführen“ klappt
- [ ] Installation ohne Administrator-Abfrage, Eintrag im Startmenü vorhanden
- [ ] Virenscanner lässt auch das gestartete Programm in Ruhe
- [ ] Schritt 1: Sprache umschalten wirkt sofort; Hell/Dunkel und Akzentfarben färben die Seite sofort um
- [ ] Schritt 2: Erklärung verständlich, „Auf VirusTotal prüfen“ öffnet die Seite mit der Prüfsumme
- [ ] Schritt 3: Spielordner automatisch gefunden
- [ ] Schritt 3: falschen Ordner wählen (z. B. Dokumente\Euro Truck Simulator 2) → freundliche Meldung
- [ ] Schritt 3: Unterordner `bin\win_x64` wählen → wird automatisch korrigiert
- [ ] Schritt 4: alle lokalen Profile mit Namen und ID sichtbar; „Erneut suchen“ klappt
- [ ] Schritt 5: Extractor wird von GitHub geladen (`werkzeug\QUELLE.txt` enthält Lizenzhinweis und SHA-256)
- [ ] Schritt 5: Blockiert der Virenscanner, kommt ein verständlicher Hinweis statt „Errno 13“
- [ ] Schritt 6: Speicherplatz wird angezeigt; Einlesen läuft mit Fortschritt durch
- [ ] Schritt 6: Dauer notieren: ____ min · im Protokoll steht „hoechster Platzbedarf … GB“: ____ GB
- [ ] Schritt 6: danach gibt es keinen Ordner `temp` mehr in `%LOCALAPPDATA%\Completionist`
- [ ] Schritt 7: Ja → Verknüpfung im Autostart-Ordner (`shell:startup`) vorhanden
- [ ] Schritt 8: zuletzt gespeicherter Spielstand richtig (Name, Zeit, Profil); „Anderen ansehen“ klappt
- [ ] Schritt 8: Vorschau-Zahlen plausibel; „Weiter“ erst nach „Verstanden“
- [ ] Schritt 8: nach dem Anlegen im Spiel erscheint „✓ Spielstand gefunden“

## B. Spielen und Aufdecken
- [ ] „Spielen“ startet ETS2; grüner Punkt
- [ ] Erstes Speichern als „Completionist“ → Karte „Erstes Mal …“, Sicherung angelegt
- [ ] Spielstand im Spiel neu laden → besuchte Städte aufgedeckt, versteckte Straßen grau
- [ ] Neue Stadt besuchen, speichern → „Neue Stadt“ + „Stadt aufgedeckt“, Ton, Benachrichtigung mit „Spielstand neu laden“
- [ ] Klick auf die Benachrichtigung holt das Fenster nach vorn
- [ ] Trophäe fotografieren, speichern → „Trophäe: <lesbarer Name>“; mehrere → „Trophäen:“
- [ ] Aussichtspunkt ansehen, speichern → „Video: …“ (Name oder „Aussichtspunkt bei …“)
- [ ] Händler/Agentur entdecken, speichern → „Fragezeichen: Händler in …“
- [ ] Versteckte Straße fahren, speichern → „Versteckte Straße: 1 entdeckt“
- [ ] Speichern ohne Neues → „Zuletzt geprüft … – nichts Neues“, das letzte Neue bleibt stehen
- [ ] Ein Land komplett machen → „Land komplett“, Spiel zeigt 100 %
- [ ] Autosave und andere Spielstände bleiben unverändert (Änderungsdatum prüfen)
- [ ] Spiel läuft ohne Ruckler beim Speichern; während das Spiel speichert, kommt kein Fehler
- [ ] Protokoll: „aktive Mods: …“ (oder „keine“) beim ersten Prüfen

## C. Anzeige
- [ ] Länder-Tabelle: Zahlen und Prozente stimmen mit dem Spiel überein; Spalte „Gesamt“
- [ ] Klick auf Überschriften sortiert (▲/▼), Dänemark vor Deutschland, Österreich bei O
- [ ] Fertige Länder: grüne Zeile mit allen Zahlen, „100 % ✓“
- [ ] Ungarn: Pécs zählt als Stadt
- [ ] Was fehlt: Namen lesbar, Händler/Agenturen mit Stadt, versteckte Straßen nach Stadt
- [ ] Englisch: alle Texte englisch
- [ ] Fenster scharf (keine verwaschene Schrift bei 125 %/150 % Skalierung)
- [ ] Fenster startet mittig, nicht größer als ~80 % des Bildschirms; Dialoge mittig darüber

## D. Darstellung
- [ ] Hell und Dunkel; im dunklen Modus ist auch die Titelleiste dunkel, alle Texte gut lesbar
- [ ] Akzentfarben: Knöpfe, Reiter und Überschriften färben sich, Kategoriefarben bleiben
- [ ] Balkenfarbe „nach Fortschritt“: rot → gelb → grün
- [ ] Flaggenfarben an/aus
- [ ] Kategorie-Farbe ändern: Tabelle und „Was fehlt“ sofort in der neuen Farbe; „Standardfarben“ setzt zurück
- [ ] Mausrad über Auswahlfeldern verstellt nichts, die Seite scrollt

## E. Einstellungen und Regeln
- [ ] Abschnitte auf- und zuklappen, Zustand bleibt nach Neustart
- [ ] Zeile „Änderungen wirken sofort …“ steht unter den Bedingungen
- [ ] Fenster schmaler ziehen: Hinweistexte brechen um, nichts wird rechts abgeschnitten
- [ ] Garage: Hauptstadt mit kleiner Garage → Land nicht komplett, Spalte zeigt „Stadt: klein“
- [ ] Garage auf groß ausbauen, speichern → „Garage: … ausgebaut“, Land komplett (wenn sonst alles erfüllt)
- [ ] Garage-Bedingung abschalten → Land wird ohne Garage komplett; Türkei: Spalte zeigt „entfällt“
- [ ] Island: „Städte“ zeigt 14/14 (Vík zählt nicht); Protokoll nennt „vik … zaehlt nicht als Stadt“
- [ ] Haken „versteckte Straßen“ aus → Land komplett, versteckte Straßen werden mit aufgedeckt
- [ ] Haken „versteckte Straßen“ an → Land erst komplett, wenn alle gefahren sind
- [ ] Alle Haken aus → Rückfrage; „Nein“ setzt den Haken wieder; „Ja“ → roter Hinweis unter der Liste
- [ ] DLC-Liste alphabetisch mit ✓, fehlende grau
- [ ] Zweiter Spielstand „Completionist B“ → Auswahl oben erscheint, beide getrennt
- [ ] Namens-Präfix ändern wird erkannt

## F. Rückgängig und Sicherungen
- [ ] Rückgängig: Tabelle mit Datum, Stand, „danach“; neueste markiert
- [ ] Rückgängig → Stand zurück, Fenster bleibt dabei bedienbar, Pause-Frage erscheint
- [ ] Nach Rückgängig im Spiel neu laden → Karte wie vorher
- [ ] Nach 11 Speichervorgängen mit Aufdecken liegen nur 10 Sicherungen im Ordner

## G. Programm
- [ ] Fenster schließen → läuft im Infobereich weiter; Hinweis einmalig
- [ ] Zweiter Start → vorhandenes Fenster kommt nach vorn
- [ ] Programm geschlossen, im Spiel gespeichert, Programm öffnen → wird nachgeholt
- [ ] Neustart von Windows mit Autostart → Programm läuft (nur Symbol)
- [ ] Protokoll: Tag wählen, „Ordner öffnen“
- [ ] Problem melden → ZIP ohne .sii, Namen unkenntlich, Formular auf GitHub öffnet sich
- [ ] Spiel-Update/DLC (falls möglich) → Karte wird automatisch neu eingelesen
- [ ] Alles löschen → Ordner und Autostart weg, Spielstände unverändert
- [ ] Deinstallieren über Windows-Einstellungen → Apps: Frage nach den Daten erscheint, Autostart weg

## H. Updates (ab der zweiten Version)
- [ ] Neue Version wird angezeigt, Hinweis mit VirusTotal-Knopf
- [ ] „Jetzt aktualisieren“ → Completionist schließt sich, wird aktualisiert und startet neu; Einstellungen bleiben
- [ ] Nach dem Update erscheint einmal „Was ist neu“; Knopf in Einstellungen → Programm zeigt alle Versionen
