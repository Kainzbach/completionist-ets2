# Testliste

Hake ab, was klappt. Bei Problemen: Uhrzeit notieren und am Ende **Melden** benutzen.

**Sicherheit vorher:** nur ein Testprofil oder eine Kopie benutzen · Steam Cloud für das Profil aus ·
Spielordner (Steam, 227300) wird nie angefasst.

## 0.3.2 – zuerst prüfen
- [ ] **Tabelle:** sieht aus wie vorher; Klick auf jede Überschrift sortiert (▲/▼), auch mit Tab und Enter
- [ ] **Tabelle:** Flaggen an und aus, Hell und Dunkel, Fenster schmal (Leiste unten) und breit, Mausrad scrollt
- [ ] **Fenster:** verschieben und Größe ändern ruckelt weniger; nach dem Speichern friert nichts ein
- [ ] **Karte neu einlesen:** klappt mit dem vorhandenen Extractor, „Prüfe weitere DLCs (…)“ zählt hoch
- [ ] **Einrichtung neu starten** bis zum Ende: danach stimmen Übersicht und „Was fehlt“
- [ ] **Rückgängig** und danach speichern: die Mod-Hinweise kommen nicht noch einmal

## 0.3.1 – zuerst prüfen
- [ ] **Update von 0.3.0:** „Jetzt aktualisieren“ → 0.3.1 startet von selbst, „Was ist neu“ zeigt 0.3.1
- [ ] **Sicherungen:** einmal speichern → im Verlauf steht die neue Sicherung oben (Reihenfolge stimmt)
- [ ] **Programmordner:** `README.md` und `README.de.md` liegen bei, die Links öffnen GitHub
- [ ] **Alles löschen** (nur im Test-Windows-Konto oder mit ZIP-Fassung): Fenster bleibt bedienbar, danach Abschied
- [ ] **Karte neu einlesen:** klappt wie vorher; kein Hinweis „Kartendaten, die Completionist nicht kennt“, solange
      kein neues Land installiert ist (sonst bitte melden, welche DLC-Datei genannt wird)

## 0.3.0 – zuerst prüfen
- [ ] **Update von 0.2.1:** in 0.2.1 „Jetzt aktualisieren“ → 0.3.0 startet von selbst, Einstellungen da, „Was ist neu“ zeigt 0.3.0
- [ ] **Update-Weg von 0.3.0 aus (wichtig, Startweg geändert):** Prüf-Build (siehe H) mit höherer
      Version → „Jetzt aktualisieren“ → Completionist schließt sich, nach ca. 3 s läuft das Setup, Completionist
      startet neu; `updates\setup-log.txt` endet mit „Installation process succeeded“; kein schwarzes Fenster
- [ ] Einmal mit einem Windows-Benutzernamen oder Ordner mit `&` oder `%` (z. B. ZIP-Fassung in `C:\Test & 100%`)
      „Alles löschen → Daten und Programm“ bzw. Update ausprobieren → startet trotzdem
- [ ] Melden: Häkchen „Spielstand mitschicken“ ist bei jeder Art **aus**; Hinweistext nennt Profil- und Firmennamen
- [ ] Melden → Häkchen an → „Auf GitHub melden“ → Warnung „öffentlich“; „Nein“ → nichts passiert, Dialog bleibt
- [ ] Melden mit sehr langem Text (mehr als eine Bildschirmseite) per E-Mail → Mail enthält „(Bitte den Text aus
      Completionist hier einfügen.)“, Text kommt über „Kopieren“
- [ ] Melden mit weniger als 15 Zeichen → Hinweis „mind. 15 Zeichen“ neben den Knöpfen
- [ ] Einstellungen → Programm: Text der Update-Suche nennt „einmal am Tag“
- [ ] Einstellungen → Spiel: Namensanfang ändern geht nur mit „Übernehmen“ oder Enter; Reiterwechsel fragt nichts
- [ ] Länder-Tabelle und Einstellungs-Abschnitte per Tab und Enter bedienbar; Sortieren/Aufklappen zeigt kein „✓ Gespeichert“
- [ ] Englische Oberfläche auf deutschem Windows: Datum im Verlauf „Dec 2, 14:32“, nicht „Dez“
- [ ] Neue Datei `THIRD-PARTY-NOTICES.txt` im Programmordner (Setup und ZIP)
- [ ] Länder-Tabelle: 36 Länder, kein Irland
- [ ] Assistent Schritt 2: Link zum Windows-Hinweis öffnet die FAQ in der richtigen Sprache
- [ ] Assistent Schritt 8: „Spielstand wird gelesen …“ erscheint kurz, das Fenster bleibt dabei bedienbar

- [ ] Mindestversion (mit dem Prüf-Build nach dem Veröffentlichen): Prüf-Build als 0.2.9, im öffentlichen Release
      steht `<!-- mindestversion: 0.3.0 -->` → roter Balken, Speichern im Spiel ändert nichts („Nicht aufgedeckt:
      Diese Version ist zu alt“), Rückgängig geht; nach dem Update ist der Balken weg

## Fehlerfälle (jede Version)
Diese Fälle sind selten, kosten aber Daten, wenn sie schiefgehen. Nur mit Test-Spielständen!
- [ ] **Gesperrter Spielstand:** im Spiel speichern, sofort danach `game.sii` im Editor öffnen und eine Weile offen
      lassen (oder schreibschützen: Rechtsklick → Eigenschaften → Schreibgeschützt), nochmal speichern →
      einmal „Spielstand konnte nicht geschrieben werden“; Ordner `sicherungen\…` hat **keine** neuen Kopien
      dazubekommen; Schreibschutz weg, speichern → wird normal aufgedeckt
- [ ] **Zweimal schnell speichern:** speichern, sofort nochmal speichern → kein Fehler, der zweite Stand ist danach
      im Spiel geladen (z. B. Geld nach einem Auftrag stimmt)
- [ ] **Kaputte Einstellungen:** Programm beenden, `einstellungen.json` mit dem Editor öffnen, Inhalt durch `[]`
      ersetzen → Programm startet trotzdem (mit Standardwerten); danach Einstellungen neu setzen
- [ ] **ATS-Ordner:** im Assistenten Schritt 3 den Ordner von American Truck Simulator wählen (falls vorhanden) →
      Meldung „sieht nach American Truck Simulator aus“
- [ ] **Bericht über GitHub:** ZIP ohne Häkchen erstellen und öffnen → kein Ordner `spielstand`
- [ ] **Speicherplatz gelöscht:** Rückgängig für einen Spielstand anbieten lassen, den Speicherplatz im Spiel löschen,
      dann „Rückgängig“ → Meldung „existiert nicht mehr“, keine Erfolgsmeldung
- [ ] **Neue Version startet, während die alte einliest:** Karte neu einlesen lassen und währenddessen die
      `Completionist.exe` einer neueren Version starten → die alte bleibt offen und kommt nach vorn
- [ ] **Keine Dauerhinweise:** mit aktiver Mod (z. B. Country Name Map) zweimal speichern → Hinweis nur beim ersten
      Mal; „Neue DLC-Datei“ erscheint bei vorhandenen DLCs (Bus, Lackierungen, …) nie
- [ ] **Neuer DLC:** (nur wenn ein neuer DLC gekauft wird) → einmal Hinweis „Neue DLC-Datei seit dem Einlesen“
- [ ] **Firmen aufdecken (offen):** in einem Test-Spielstand den Frachtmarkt einer Stadt vor und nach dem Aufdecken
      vergleichen → gleiche Aufträge? Ergebnis notieren: ________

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
- [ ] Neue Stadt besuchen, speichern → „Neue Stadt“ + „Stadt aufgedeckt“, Ton (keine Windows-Meldung)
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
- [ ] Grenzsaum: Testprofil mit kompletten Ländern einmal speichern → Spielstatistik zeigt 100 %; Nachbarn höchstens ein kleiner Rest
- [ ] Alle Länder (große Runde, nicht jede Version): Testprofil, alle Bedingungen aus, je Durchgang Länder ohne gemeinsame Grenze (1: Island, Deutschland, Italien, Ungarn, Portugal, Schweden, Estland, Bosnien, Griechenland · 2: Frankreich, Polen, Norwegen, Lettland, Serbien, Slowenien, Niederlande, Türkei, Albanien · 3: Spanien, Österreich, Belgien, Finnland, Litauen, Kroatien, Bulgarien, Kosovo · 4: Schweiz, Luxemburg, Tschechien, Russland, Rumänien, Montenegro, Nordmazedonien · 5: Slowakei, Großbritannien, Dänemark) → jedes Land der Runde 100 %

## F. Rückgängig und Sicherungen
- [ ] Rückgängig: Tabelle mit Datum, Stand, „danach“; neueste markiert
- [ ] Rückgängig → Stand zurück, Fenster bleibt dabei bedienbar, Pause-Frage erscheint
- [ ] Nach Rückgängig im Spiel neu laden → Karte wie vorher
- [ ] Nach 21 Speichervorgängen mit Aufdecken liegen 21 Sicherungen im Ordner: die letzten 20 und die allererste
- [ ] Die allererste Sicherung (unterste Zeile, Stand vor Completionist) bleibt auch nach vielen Speichervorgängen

## G. Programm
- [ ] Fenster schließen → läuft im Infobereich weiter; Hinweis einmalig
- [ ] Zweiter Start → vorhandenes Fenster kommt nach vorn
- [ ] Programm geschlossen, im Spiel gespeichert, Programm öffnen → wird nachgeholt
- [ ] Neustart von Windows mit Autostart → Programm läuft (nur Symbol)
- [ ] Protokoll: Tag wählen, „Ordner öffnen“
- [ ] Testbuild: „?“ zeigt „0.3.0 (Test xxxxxxx)“; Release-Build nur „0.3.0“
- [ ] Oben „♥ Unterstützen“ öffnet Ko-fi; in den Einstellungen ausblendbar; im „?“ immer da
- [ ] Melden: Art wählen (Fehler/Wunsch/Hilfe/Sonstiges), Leitfrage passt; Senden-Knöpfe erst aktiv mit Text
- [ ] Melden per E-Mail: ZIP „Completionist_F…-XXXXXX.zip“ im Ordner markiert, Mail an completionist@kainzbach.com mit Betreff „Completionist – F…; v0.3.0“, „Fast fertig“-Fenster mit Kopieren-Knöpfen
- [ ] Bericht-ZIP: Windows-Benutzer- und Profilnamen unkenntlich (aber Wörter wie „Maximum“ bleiben ganz), diagnose_karte.txt dabei; Spielstand nur, wenn Haken gesetzt
- [ ] Melden auf GitHub: Seite mit vorausgefülltem Titel und Text
- [ ] Alles löschen: Warnung 1 (ETS2 bleibt unberührt) → Warnung 2 → Rückmeldung (Problem melden/Überspringen) → Auswahl → Abschied; Abbrechen an jeder Stelle lässt alles, wie es ist
- [ ] „Daten und Programm löschen“ startet die Windows-Deinstallation; ZIP-Fassung: Ordner öffnet sich
- [ ] Spiel-Update/DLC (falls möglich) → Karte wird automatisch neu eingelesen
- [ ] Alles löschen → Ordner und Autostart weg, Spielstände unverändert
- [ ] Deinstallieren über Windows-Einstellungen → Apps: Frage nach den Daten erscheint, Autostart weg
- [ ] „Alles löschen → Daten und Programm“: Deinstallation läuft ohne zweite Frage nach den Daten

## H. Updates
**Prüf-Build anlegen** (ohne neuere öffentliche Version): Im privaten Repo einen Zweig anlegen, darin in
`system/version.py` eine **niedrigere** Version eintragen (z. B. 0.2.9), pushen und das Setup aus dem GitHub-Ablauf
installieren. Dann im privaten Repo ein Test-Release mit der echten, höheren Version anlegen (oder das öffentliche
Release nutzen). Der Prüf-Build findet es als Update. Prüf-Build und Test-Release danach löschen, nie veröffentlichen.
- [ ] Ein Release, das als „Pre-release“ markiert ist, wird **nicht** als Update angeboten
- [ ] Neue Version: Balken oben und einmal das Fenster „Jetzt aktualisieren / Später“ (nicht beim Einlesen,
      nicht solange nur das Tray-Symbol da ist)
- [ ] „Später“ → Fenster kommt bei den nächsten Starts nicht wieder (erst nach 7 Tagen), Balken bleibt
- [ ] „Jetzt aktualisieren“ → Completionist schließt sich, ca. 3 s später läuft das Setup, Completionist startet
      neu; Einstellungen bleiben; `updates\setup-log.txt` ist da
- [ ] Nach dem Update erscheint einmal „Was ist neu“; Knopf in Einstellungen → Programm zeigt alle Versionen
