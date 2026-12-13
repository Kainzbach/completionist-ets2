# Completionist für ETS2

**deine Karte auf 100 %, ehrlich erspielt** · *your map to 100 %, earned the honest way*

**[⬇ Herunterladen / Download](../../releases/latest)** · 🇩🇪 [Deutsch](#deutsch) · 🇬🇧 [English](#english) ·
**[♥ Unterstützen / Support](https://ko-fi.com/kainzbach)**

> [!NOTE]
> **Early Access:** Completionist ist fertig benutzbar und wird weiterentwickelt. Vor jeder Änderung wird der
> Spielstand gesichert. Fehler, Wünsche und Fragen bitte über **Melden** im Programm. **Tester gesucht:** Bisher
> ist alles auf einem PC getestet – sieht bei dir etwas komisch aus oder bleibt ein Land unter 100 %, melde es bitte.
>
> **Early Access:** Completionist is ready to use and still being developed. Your save is backed up before every
> change. Please send bugs, wishes and questions via **Report** in the program. **Testers wanted:** so far
> everything has been tested on one PC – if something looks odd or a country stays below 100 %, please report it.

> [!IMPORTANT]
> **Du hast 0.1.0 oder 0.2.0?** Diese Versionen zeigen wegen eines Fehlers kein Update an. Bitte einmal von Hand
> die [neueste Version](../../releases/latest) installieren (einfach drüber, Einstellungen bleiben). Ab 0.2.1 kommen
> Updates wieder automatisch.
>
> **Using 0.1.0 or 0.2.0?** Because of a bug these versions don't show updates. Please install the
> [latest version](../../releases/latest) once by hand (just over the old one, settings are kept). From 0.2.1 on,
> updates come automatically again.

Einmal durch Eindhoven gefahren → Completionist deckt die ganze Stadt auf.
*Drove through Eindhoven once → Completionist reveals the whole city.*

| Vorher / before | Nachher / after |
|---|---|
| ![Eindhoven vorher](docs/bilder/eindhoven_vorher.png) | ![Eindhoven nachher](docs/bilder/eindhoven_nachher.png) |

| Island komplett / Iceland complete | Ungarn komplett, Nachbarn noch nicht / Hungary complete, neighbours not yet |
|---|---|
| ![Island](docs/bilder/island.png) | ![Ungarn](docs/bilder/ungarn.png) |

![Übersicht / overview](docs/bilder/uebersicht.png)

**Video (81 s):** Fahrt Bologna – Ancona – Split – Sarajevo, speichern, Completionist prüft, laden.
*Drive Bologna – Ancona – Split – Sarajevo, save, Completionist checks, load.*

<!-- VIDEO: Diese Zeile im GitHub-Editor markieren und die Datei completionist_video_github.mp4 hierher ziehen. -->

Graues Stück bei Sarajevo? Das liegt an den Kartendaten des Spiels, nicht an einem Fehler in Completionist –
[warum das so ist](#faq-grau).
*Grey bit near Sarajevo? That comes from the game's map data, not from a bug in Completionist –
[why that is](#faq-grey).*

---

<a id="deutsch"></a>
## Deutsch

### Worum geht's?

Completionist ist ein kleines Programm, das neben dem Spiel läuft. Du spielst ganz normal und speicherst. Danach
ist auf deiner Karte alles aufgedeckt, was du dir verdient hast.

In ETS2 deckst du die Karte auf, indem du Straßen fährst. Für 100 % müsstest du jede Gasse in jeder Stadt
abfahren – auch Ecken, in die nie ein Auftrag führt. Completionist nimmt dir genau das ab, aber nur für das,
was du dir verdient hast:

- **Stadt besucht → Stadt aufgedeckt.** Sobald eine Stadt in deinem Spielstand als besucht gilt, wird alles
  aufgedeckt, was auf der Karte zu dieser Stadt gehört: Straßen, Kreuzungen, Plätze und Firmengelände.
  Versteckte Straßen und ihre Übergangsstücke werden dabei nicht aufgedeckt.
- **Land geschafft → Land aufgedeckt.** Ein Land wird komplett aufgedeckt, wenn du dort alles erledigt hast:
  1. alle Städte besucht,
  2. alle Trophäen fotografiert (Fotoalbum),
  3. alle Aussichtspunkte („Videos“) angesehen,
  4. alle Fragezeichen entdeckt (Händler und Agenturen),
  5. in der Hauptstadt eine große Garage (gibt es die Hauptstadt im Spiel nicht, wie bei der Türkei und Russland,
     entfällt das).

  Für die versteckten Straßen gibt es eine sechste Bedingung: Ist sie an, musst du jede davon selbst fahren. Ist sie
  aus, werden sie mit dem Land aufgedeckt. Jede Bedingung kannst du in den Einstellungen ein- oder ausschalten.

Geändert wird **nur die Karte** in deinem Spielstand – kein Geld, keine Erfahrung, keine Aufträge. Und nur in
Spielständen, deren Name mit **„Completionist“** beginnt. Alle anderen Spielstände und die Autosaves fasst
das Programm nie an. Completionist ist **keine Mod**: Es kommt nicht in den Mod-Manager und ändert keine
Spieldateien, deshalb stört es auch keinen Konvoi.

Ein Beispiel für eine ganze Fahrt – Route geplant, gefahren, gespeichert:

![Geplante Route Southampton – London – Dover – Calais](docs/bilder/kanal_route.png)
![Letzte Prüfung nach der Fahrt](docs/bilder/letzte_pruefung.png)

> Mit KI-Hilfe entstanden: Idee, Regeln, Entscheidungen und Tests im Spiel stammen von mir; ein großer Teil des
> Codes wurde mit KI (Claude von Anthropic) geschrieben und von mir geprüft und getestet.

### Was es nicht macht

- Es liest keine Daten aus dem Internet außer: dem SCS Extractor (einmalig, nach Rückfrage) und der Frage nach
  einer neuen Version (abschaltbar). **Keine Telemetrie**, es wird nichts über dich gesendet.
- Es verändert keine Spieldateien im Steam-Ordner.
- Es kennt keine Kartenmods (z. B. ProMods). Mit Kartenmods sind die Ergebnisse unvollständig; das Programm
  warnt dann.

### Steam-Erfolge

Durch das Aufdecken können die Erfolge **„I am a GPS“** (60 % der Karte) und **„Pathfinder“** (100 %)
freigeschaltet werden. Die Stadt-Erfolge nicht – Städte musst du selbst besuchen. Wenn dir das wichtig ist,
nutze Completionist erst, nachdem du diese Erfolge selbst erreicht hast, oder in einem eigenen Profil.

### Voraussetzungen

- Windows 10 oder 11
- Euro Truck Simulator 2 (Steam), getestet mit Version 1.62
- ein **lokales** Profil (Profile in der Steam Cloud werden noch nicht unterstützt, siehe FAQ)
- Spielstände im Textformat (`g_save_format "2"`, siehe FAQ). Das Binärformat wird nicht unterstützt;
  das Programm sagt dir, wie du umstellst.
- ca. 3 GB freier Platz während der Einrichtung (danach etwa 5 MB)

### Herunterladen und installieren

Unter [Releases](../../releases/latest) gibt es zwei Wege, das Programm darin ist dasselbe:

| | Mit Installation | Ohne Installation |
|---|---|---|
| Datei | `Completionist-Setup-x.y.z.exe` | `Completionist-x.y.z-portable.zip` |
| So geht's | starten und durchklicken | entpacken, wohin du willst, dann `Completionist.exe` starten |
| Startmenü | ja | nein |
| Updates | „Jetzt aktualisieren“ im Programm | Hinweis im Programm, neue ZIP selbst laden |
| Entfernen | Windows → Apps → Deinstallieren | Ordner löschen |

Administratorrechte sind in beiden Fällen nicht nötig. Installiert wird nur für dich nach
`%LOCALAPPDATA%\Programs\Completionist`. Einstellungen und Sicherungen liegen bei beiden Wegen an derselben Stelle
(siehe „Wo liegen die Daten?“), du kannst also jederzeit wechseln.

Die Dateien „Source code (zip)“ und „Source code (tar.gz)“ hängt GitHub an jedes Release an. Das ist nur der
Quellcode; zum Spielen brauchst du sie nicht.

Zu jeder Datei stehen auf der Release-Seite die **SHA-256-Prüfsumme** (prüfen in PowerShell mit
`Get-FileHash .\<Datei>`) und eine **Build-Bescheinigung** von GitHub. Sie belegt, dass die Datei von GitHub aus
genau diesem Quellcode gebaut wurde (prüfen mit `gh attestation verify <Datei> -R Kainzbach/completionist-ets2`).

<a id="windows-hinweis"></a>
### Windows-Hinweis

Kurzer Hinweis: Windows kennt Completionist noch nicht und fragt deshalb einmal nach. Das ist bei kostenlosen
Hobby-Programmen ganz normal. So geht's weiter: „Weitere Informationen“ → „Trotzdem ausführen“.

Du willst sichergehen? Lass die Datei von vielen bekannten Virenscannern gleichzeitig prüfen:
[VirusTotal](https://www.virustotal.com/) – im Programm gibt es dafür den Knopf **„Auf VirusTotal prüfen“**,
der direkt die Seite zur Prüfsumme deiner Datei öffnet.

Schlägt dein Virenscanner an? Das passiert bei kleinen, mit Python gebauten Programmen leider ab und zu
(Fehlalarm). Melde es gern über **Melden**; wir reichen die Datei dann beim Hersteller als Fehlalarm ein.
Bis dahin hilft eine Ausnahme im Virenscanner für die Ordner `%LOCALAPPDATA%\Programs\Completionist` (Programm)
und `%LOCALAPPDATA%\Completionist` (Daten und Entpack-Werkzeug). Weil `AppData` versteckt ist, musst du im
Explorer vorher „Ansicht → Einblenden → Ausgeblendete Elemente“ einschalten, damit du die Ordner auswählen kannst.

Warum fragt Windows? Programme ohne gekauftes Code-Signatur-Zertifikat, die noch nicht oft heruntergeladen
wurden, kennt Windows SmartScreen nicht. Das sagt nichts darüber aus, ob eine Datei gefährlich ist. Der
komplette Quellcode liegt hier im Repository, und die .exe wird automatisch von GitHub aus diesem Quellcode
gebaut (siehe `.github/workflows`).

### Einrichtung (Assistent)

Beim ersten Start führt dich ein Assistent durch neun kurze Schritte:

1. **Sprache** – Deutsch oder Englisch.
2. **Wozu Completionist?** – die Erklärung von oben. Später jederzeit über den **?**-Knopf.
3. **Spielordner** – wird über Steam automatisch gefunden. Falls nicht: Steam → Bibliothek → Rechtsklick auf
   ETS2 → Verwalten → „Lokale Dateien durchsuchen“. Achtung, das ist *nicht* der Profilordner in „Dokumente“.
4. **Profile** – zeigt alle lokalen Profile, z. B. „Max (4D6178)“. Du musst keins auswählen; beobachtet
   werden alle. Liegen Profile in der Steam Cloud, nennt der Assistent sie und zeigt, wie du sie auf lokal umstellst.
5. **Entpack-Werkzeug** – der freie [SCS Extractor](https://github.com/sk-zk/Extractor) wird nach Rückfrage
   von seiner offiziellen GitHub-Seite geladen. Du kannst auch eine eigene `extractor.exe` wählen.
6. **Karte einlesen** – dauert ein paar Minuten. Die entpackten Daten werden danach gelöscht.
7. **Autostart** – soll Completionist mit Windows starten? Ohne Autostart musst du es vor dem Spielen selbst
   öffnen.
8. **Spielstand „Completionist“ anlegen** – im Spiel: Esc → Speichern & Laden → Speichern → Neuer
   Speicherstand → Name `Completionist`. Der Assistent zeigt dir vorher, wie viele Städte und Länder beim
   ersten Mal sofort aufgedeckt würden.
9. **Fertig.**

### Benutzung

- **Spielen** startet ETS2 über Steam. Die Überwachung läuft automatisch (grüner Punkt).
- Speichere im Spiel in deinen Spielstand **„Completionist“**. Completionist prüft ihn sofort und deckt auf,
  was du dir verdient hast. **Lade den Spielstand danach im Spiel neu**, um die Änderungen zu sehen.
- **Letzte Prüfung** zeigt, was neu ist – farbig nach Art: Stadt aufgedeckt, Land komplett, neue Stadt besucht,
  Video, Fragezeichen, Trophäe, versteckte Straße, Garage, nichts Neues, Warnung. Die Farben kannst du ändern.
- **Länder** zeigt pro Land und Bedingung den Stand, z. B. „7/8 · 87,50 %“, und bei der Garage die Hauptstadt mit
  ihrer Stufe, z. B. „Oslo: klein“. Die Spalte **Gesamt** zeigt den Durchschnitt aller eingeschalteten
  Bedingungen. Ein Klick auf eine Überschrift sortiert danach (nochmal klicken dreht um). Fertige Länder haben eine
  grüne Zeile. Jede Kategorie hat überall dieselbe Farbe.
- **Was fehlt** listet pro Land die fehlenden Städte, Trophäen, Videos, Händler und Agenturen (mit Stadt)
  und die versteckten Straßen, gruppiert nach der nächsten Stadt.

  ![Was fehlt](docs/bilder/was_fehlt.png)

- **Verlauf** (aufklappbar) zeigt alle Aufdeckungen mit einem **Rückgängig**-Knopf pro Eintrag.
- **Protokoll** zeigt die technischen Details der letzten 30 Tage.
- Mehrere Spielstände: „Completionist A“, „Completionist 2“ usw. werden alle erkannt und einzeln behandelt.
  Dann erscheint oben eine Auswahl („Profil · Spielstand“, nach Profil sortiert).
- Schließt du das Fenster, läuft Completionist unten rechts im Infobereich weiter. Beenden über das Symbol – nicht,
  solange die Karte eingelesen oder ein Update geladen wird. Versteckt Windows das Symbol hinter dem Pfeil „^“,
  zieh es in die Leiste.

### Rückgängig und Sicherungen

Vor jeder Änderung legt Completionist eine Sicherung an (die letzten 20 pro Spielstand). Die Liste unter
**Rückgängig** zeigt zu jeder Sicherung Datum und Uhrzeit, was darin steht (z. B. „65 Städte · 32 Fotos · 1 Land
komplett“, gezählt nach den Regeln, die damals galten) und was danach passiert ist (z. B. „aufgedeckt: Reykjavík,
Akureyri“). Der jetzige Stand wird vor dem Zurückholen selbst gesichert. Danach im Spiel ins Hauptmenü gehen,
**ohne zu speichern**, und den Spielstand laden. Wer vorher speichert, überschreibt den zurückgeholten Stand wieder.

Wichtig: Beim nächsten Speichern deckt Completionist wieder auf, was die Regeln erlauben. Deshalb fragt das
Programm nach dem Zurückholen, ob es die Überwachung pausieren soll – oder du änderst vorher die Einstellungen.

### Einstellungen

Von oben nach unten, das Wichtigste zuerst. Jeder Abschnitt lässt sich auf- und zuklappen:

- **Sprache** – ganz oben, Deutsch oder Englisch.
- **Ein Land gilt als komplett, wenn …** – die Bedingungen, jede einzeln ein- oder ausschaltbar. Sind alle aus, wird jedes Land
  aufgedeckt, sobald du darin eine Stadt besucht hast; davor warnt das Programm und fragt nach. Bereits
  Aufgedecktes bleibt aufgedeckt, zurück geht es nur über „Rückgängig“. Die Bedingungen gelten für **alle**
  Completionist-Spielstände in allen Profilen; wer zum Ausprobieren alles abschaltet, pausiert vorher besser.
- **Spiel und Spielstände** – Name der Spielstände (Standard „Completionist“), Spielordner, wann die Karte
  eingelesen wurde, welche Karten-DLCs dabei sind (✓) und welche fehlen, **Karte neu einlesen** (passiert nach
  einem Spiel-Update oder neuem DLC auch automatisch).
- **Darstellung** – Hell oder Dunkel; Akzentfarbe (Rot, Orange, Gelb, Lime, Grün, Türkis, Blau, Indigo, Lila,
  Pink, Grau); Balkenfarbe wie die Kategorie oder nach Fortschritt (rot → gelb → grün); Flaggenfarben in der
  Länder-Tabelle; Farben der Kategorien.
- **Programm** – Autostart, Update-Suche, **Ton** bei neuen Städten und kompletten Ländern, Version und
  **Was ist neu** (alle Versionen im Überblick; nach einem
  Update erscheint das Fenster einmal von selbst).
- **Daten** – Datenordner öffnen, alles löschen.

Gezählt wird nur, was in deinem Spielstand aktiv ist. „Heart of Russia“ wird nie gezählt.

![Einstellungen](docs/bilder/einstellungen.png)
![Darstellung](docs/bilder/darstellung.png)

### Wo liegen die Daten?

Alles liegt in `%LOCALAPPDATA%\Completionist\`:

| Datei / Ordner | Inhalt |
|---|---|
| `einstellungen.json` | deine Einstellungen |
| `index\karten_index.gz` | die eingelesene Kartenübersicht (nur auf deinem PC) |
| `werkzeug\` | SCS Extractor mit Lizenz und Herkunft (`QUELLE.txt`) |
| `updates\` | die zuletzt geladenen Installationsprogramme |
| `sicherungen\` | die letzten 20 Sicherungen pro Spielstand |
| `protokolle\` | ein Protokoll pro Tag, 30 Tage lang |
| `verlauf.json`, `zustand.json` | Verlauf und was schon geprüft wurde |

Sicherungen liegen bewusst **nicht** im Spielordner, damit das Spiel sie nicht als Spielstände anzeigt.

### Deinstallieren

Windows-Einstellungen → Apps → „Completionist für ETS2“ → Deinstallieren. Dabei wirst du gefragt, ob auch
deine Completionist-Daten gelöscht werden sollen. Der Autostart wird immer entfernt. Deine Spielstände bleiben,
wie sie sind. Im Programm geht es auch: Einstellungen → **Alles löschen …** – dort wählst du „Nur Daten
löschen“ oder „Daten und Programm löschen“. In Euro Truck Simulator 2 wird dabei nichts gelöscht.

### Updates

Beim Start fragt Completionist bei GitHub nach einer neuen Version (abschaltbar). Mit **Jetzt aktualisieren**
wird das Installationsprogramm der neuen Version geladen und seine Prüfsumme kontrolliert. Dann schließt sich
Completionist kurz, wird aktualisiert und startet neu. Deine Einstellungen bleiben. Die letzten zwei
Installationsprogramme bleiben im Datenordner unter `updates\`; ältere Versionen gibt es jederzeit unter
[Releases](../../releases). In der Fassung ohne Installation zeigt das Programm stattdessen einen Hinweis mit Link:
neue ZIP laden, entpacken, alten Ordner ersetzen. **Ausnahme:** 0.1.0 und 0.2.0 zeigen wegen eines Fehlers kein
Update an – von dort bitte einmal von Hand installieren.

Braucht eine neue Version eine neu eingelesene Karte, passiert das nach dem Update einmal von selbst. Solange
steht oben rot „Karte wird eingelesen … – Aufdecken wartet“; danach geht es ohne dein Zutun weiter.

### FAQ

**Geht das auch ohne Karten-DLCs?** Ja. Es zählen nur die Städte, die es für dich gibt. Länder, die zum Teil im
Grundspiel liegen (z. B. Frankreich, Italien, Polen), werden komplett, sobald du deren Grundspiel-Städte erledigt
hast; aufgedeckt werden dann die Straßen der Grundkarte. Kaufst du das DLC später, kommen neue Städte dazu und
der neue Teil bleibt grau, bis du ihn erspielt hast.

**Mein Profil wird nicht gefunden.** Wahrscheinlich liegt es in der Steam Cloud. Das wird noch nicht
unterstützt; der Assistent nennt solche Profile. So machst du es lokal: im Spiel Profil → Profil bearbeiten →
Haken bei „Steam Cloud verwenden“ entfernen; in Steam Rechtsklick auf ETS2 → Eigenschaften → Steam Cloud ausschalten.

**Es passiert nichts, wenn ich speichere.** Heißt der Spielstand genau „Completionist“ (bzw. beginnt der
Name damit)? Autosaves und Schnellspeichern zählen nicht. Läuft Completionist (grüner Punkt)?

**Ich sehe die Änderungen im Spiel nicht.** Lade den Spielstand im Spiel neu (Speichern & Laden → Laden).

**Rückgängig hat nichts geändert.** Geh im Spiel erst ins Hauptmenü, ohne zu speichern, und lade dann den
Spielstand. Lädst du direkt aus der laufenden Fahrt oder speicherst du vorher, bleibt der alte Stand.

**Ein komplettes Land steht in der Spielstatistik bei 99,9 %.** Spiel und Completionist rechnen manche Stücke
direkt an Grenzübergängen unterschiedlich einem Land zu. Darum deckt Completionist beim kompletten Land auch ein paar
Straßenstücke direkt hinter der Grenze mit auf. Im Nachbarland kann dadurch ein kleiner Rest wie 0,1 % aufgedeckt
sein, bevor du dort warst.

**„Binärformat“-Warnung.** Spiel beenden, `Dokumente\Euro Truck Simulator 2\config.cfg` mit dem Editor
öffnen, die Zeile `uset g_save_format` auf `"2"` setzen, speichern und im Spiel einmal neu speichern.

**Funktioniert das mit ProMods oder anderen Kartenmods?** Nein, nur mit der Originalkarte und den offiziellen
Karten-DLCs.

**Eine Stadt sieht nach dem Aufdecken seltsam aus.** Zum Beispiel reicht eine orange Straße weit aus der Stadt
hinaus, oder ein Stück, das gefühlt dazugehört, bleibt grau. Das liegt daran, wie SCS die Städte im Spiel angelegt
hat: Jede Stadt hat eine oder mehrere Stadtflächen. Completionist deckt alle Straßen und Kreuzungen auf, die eine
davon berühren – ragt ein langes Straßenstück nur mit dem Ende hinein, wird das ganze Stück aufgedeckt.
Firmengelände gehören zu der Stadt in ihrem Namen, auch wenn sie draußen liegen. Versteckte Straßen werden beim
Stadtbesuch nie aufgedeckt; was später mit ihnen passiert, legst du in den Einstellungen fest.

**Was heißt „bei Lyon“ unter „Was fehlt“?** Lyon ist die nächstgelegene Stadt im selben Land. Versteckte Straßen,
Aussichtspunkte, Händler und Agenturen werden so einer Stadt zugeordnet, damit du sie findest. Liegt etwas mitten in
der Landschaft, kann die Stadt auch 30 oder 50 km entfernt sein.

**Warum zählt Vík in Island nicht als Stadt?** Manche Orte stehen zwar in den Spieldaten, ihre Stadtfläche ist
aber als versteckt markiert. Das Spiel zeigt dort keinen Namen und zählt sie nie als besucht (darum spricht SCS
auch von 14 Städten in Island). Completionist lässt solche Orte deshalb weg. Welche das sind, steht nach dem
Einlesen im Protokoll.

<a id="faq-grau"></a>
**Warum bleiben direkt neben einer aufgedeckten Stadt graue Straßenstücke?** Das liegt an den Kartendaten des
Spiels, nicht an einem Fehler in Completionist. Jede Stadt hat in ETS2 eine unsichtbare Stadtfläche. Completionist
deckt genau das auf, was darin liegt: Straßen, Kreuzungen, Plätze und Firmengelände. Liegt ein Stück knapp
außerhalb – etwa eine Einfahrt am Stadtrand oder eine Autobahn, die an der Stadt vorbeiführt –, gehört es für das
Spiel nicht zur Stadt und bleibt grau. Es wird aufgedeckt, wenn du es fährst oder wenn das Land nach deinen
Bedingungen komplett ist. Beispiel aus dem Video: Bei Sarajevo sind alle 634 Teile der Stadt aufgedeckt; das graue
Stück unten links liegt außerhalb der Stadtfläche.

**Warum zählen manche versteckten Straßen nicht, obwohl der Haken an ist?** In den Spieldaten gibt es einzelne versteckte Straßenstücke, die an
keinem Ende an eine andere Straße oder Kreuzung angeschlossen sind – Reststücke, auf die man nicht fahren kann.
Würden sie zählen, könnte das Land nie komplett werden. Completionist lässt solche Einzelstücke deshalb weg; wenn das
Land komplett ist, werden sie trotzdem aufgedeckt. Wie viele es pro Land sind, steht nach dem Einlesen im Protokoll.

**Warum zählt eine Garage?** Eine große Garage in der Hauptstadt ist ein echtes Spielziel. Sie kostet Geld und
Zeit, deshalb gehört sie zum „ehrlich erspielt“. Wer das nicht will, schaltet die Bedingung in den Einstellungen ab.
Als Hauptstädte gelten: Tirana, Wien, Brüssel, Sarajevo, Sofia, Prag, Kopenhagen, Berlin, Tallinn, Helsinki, Paris,
Athen, London, Reykjavík, Rom, Pristina, Zagreb, Riga, Vilnius, Luxemburg, Podgorica, Amsterdam, Skopje, Oslo,
Warschau, Lissabon, Bukarest, Stockholm, Bern, Belgrad, Bratislava, Ljubljana, Madrid und Budapest. Für die Türkei
(Ankara) und Russland (Moskau) entfällt die Garage, weil es diese Städte im Spiel nicht gibt. Gezählt wird nur die
große Garage (voll ausgebaut), nicht die kleine.

**Ist das Schummeln?** Du entscheidest. Completionist deckt nur auf, was du dir nach den Regeln verdient hast,
und die Regeln kannst du selbst festlegen. Mit der Bedingung „versteckte Straßen“ ist es sogar strenger als das
Spiel: ETS2 zählt diese Straßen gar nicht, Completionist verlangt, dass du sie selbst fährst.

**Werden Daten gesendet?** Nein. Keine Telemetrie. Die einzigen Verbindungen sind GitHub (Extractor laden,
Update-Prüfung). Nur wenn du selbst **Melden** benutzt, schickst du einen Bericht – per E-Mail oder GitHub.

### Bekannte Probleme

- **Göteborg:** Nach dem Stadtbesuch kann ein kurzes aufgedecktes Straßenstück mitten in einer sonst grauen
  versteckten Straße zu sehen sein. Das ist nur optisch und ändert nichts am Fortschritt (siehe FAQ „Eine Stadt
  sieht nach dem Aufdecken seltsam aus“).
- **Kartenmods** (z. B. ProMods) werden nicht unterstützt; das Programm warnt, wenn eine aktiv ist.
- **Profile in der Steam Cloud** werden nicht gefunden (siehe FAQ).
- Die Karte wird aus den Spieldateien gelesen, ohne offizielle Beschreibung des Formats. Nach großen Spiel-Updates
  kann etwas nicht stimmen, bis Completionist angepasst ist. Bitte dann melden.

### Melden (Fehler, Wunsch, Frage)

Knopf **Melden** oben rechts: Wähle **Fehler**, **Wunsch**, **Hilfe / Frage** oder **Sonstiges** und beschreib
kurz, worum es geht. Completionist erstellt dazu einen Bericht als ZIP (Protokolle der letzten 7 Tage,
Einstellungen, Systemangaben, Karten-Diagnose; dein Windows-Benutzername wird unkenntlich gemacht). Bei Fehlern
kann auf Wunsch der Spielstand mit, das hilft sehr bei der Fehlersuche.

- **Per E-Mail** an **completionist@kainzbach.com** – ohne Konto. Betreff mit Kennung, z. B.
  `Completionist – F261212-CXRPKA; v0.2.0` (F = Fehler, W = Wunsch, H = Hilfe/Frage, S = Sonstiges); die ZIP
  anhängen. Das Programm füllt alles vor und zeigt es zum Kopieren an.
- **Auf GitHub** – mit GitHub-Konto, [Formular](../../issues/new?template=fehler.yml).

### Unterstützen

Completionist ist kostenlos und bleibt es. Wenn es dir gefällt, kannst du mir auf
**[Ko-fi](https://ko-fi.com/kainzbach)** einen Kaffee ausgeben – freiwillig, ohne Konto. Danke!

### Aus dem Quellcode starten

```
pip install -r requirements.txt
python completionist.py
python -m unittest discover -s tests -v
```

### Aufbau des Codes

| Ordner | Inhalt |
|---|---|
| `completionist.py` | Startdatei |
| `spiel/` | Spieldateien lesen: Spielstände (`spielstand.py`), Kartendateien (`karte.py`), Definitionen und Sprachdateien (`defs.py`), DLC-Namen (`dlc.py`) |
| `kern/` | Was Completionist eigentlich tut: Regeln „Land komplett“ (`regeln.py`), Kartenübersicht bauen (`kartenindex.py`), aufdecken (`aufdecken.py`), Spielstände beobachten (`waechter.py`), Sicherungen (`sicherungen.py`) |
| `system/` | Rund ums Programm: Pfade, Einstellungen, Protokoll, Spiel finden, Extractor, Updates, Autostart, Problembericht |
| `oberflaeche/` | Das Fenster: `app.py` hält alles zusammen, je Reiter eine Datei (`uebersicht.py`, `fehlt.py`, `protokoll_seite.py`, `einstellungen_seite.py`), Assistent, Dialoge, Aussehen, Flaggen |
| `texte/` | Alle Texte Deutsch/Englisch (`texte.py`) und „Was ist neu“ (`neuigkeiten.py`) |
| `tests/` | Tests mit einer winzigen, selbst erzeugten Testkarte (keine Spieldaten) |

Abhängigkeiten zeigen in eine Richtung: `oberflaeche` → `kern` → `spiel`; `system/` sind Helfer. `spiel/` und `kern/` kennen kein Fenster und lassen sich ohne Tkinter testen. Wer mitmachen will: [CONTRIBUTING.md](CONTRIBUTING.md).

Installationsprogramm und ZIP baut GitHub Actions (`.github/workflows/bauen.yml`): PyInstaller (Ordner-Version,
nicht als Einzeldatei – das löst deutlich weniger Fehlalarme bei Virenscannern aus) und Inno Setup
(`installer.iss`). Dabei wird beides testweise gestartet, das Setup außerdem installiert, aktualisiert und wieder
deinstalliert.

### Lizenz und Drittsoftware

Completionist steht unter der **GNU General Public License v3.0 oder später** (siehe `LICENSE`).

- [SCS Extractor](https://github.com/sk-zk/Extractor) von sk-zk, GPL-2.0 – wird nicht mitgeliefert, sondern
  bei der Einrichtung von der offiziellen Seite geladen.
- [pycryptodome](https://github.com/Legrandin/pycryptodome) (BSD/Public Domain),
  [Pillow](https://python-pillow.org/) (HPND), [pystray](https://github.com/moses-palmer/pystray) (LGPL-3.0).

Aus dem Spiel entpackte Kartendaten bleiben auf deinem PC und werden nirgends veröffentlicht.

---

<a id="english"></a>
## English

### What's this about?

Completionist is a small program that runs next to the game. You play as usual and save. Afterwards everything
you've earned is revealed on your map.

In ETS2 you reveal the map by driving roads. For 100 % you'd have to drive every alley in every city – even
corners no job ever takes you to. Completionist takes care of exactly that, but only for what you've earned:

- **City visited → city revealed.** As soon as a city counts as visited in your save, everything the map assigns
  to that city is revealed: roads, junctions, squares and company sites. Hidden roads and their transition
  pieces are not revealed.
- **Country done → country revealed.** A country is fully revealed once you've done everything there:
  1. visited all cities,
  2. photographed all trophies (photo album),
  3. watched all viewpoints (“videos”),
  4. discovered all question marks (dealers and agencies),
  5. bought a large garage in the capital (if the capital isn't in the game, as for Turkey and Russia, this doesn't
     apply).

  There's a sixth condition for hidden roads: when it's on, you have to drive each of them yourself; when it's
  off, they're revealed with the country. Each condition can be switched on or off in the settings.

**Only the map** in your save is changed – no money, no XP, no jobs. And only in saves whose name starts with
**“Completionist”**. The program never touches any other save or the autosaves. Completionist is **not a mod**:
it doesn't go into the mod manager and doesn't change game files, so it doesn't affect convoys either.

An example of a whole trip – route planned, driven, saved: see the pictures in the German section above
(Southampton – London – Dover – Calais).

> Built with AI help: idea, rules, decisions and in-game testing are mine; a large part of the code was written
> with AI (Claude by Anthropic) and reviewed and tested by me.

### What it doesn't do

- It doesn't fetch anything from the internet except the SCS Extractor (once, after asking) and the check for
  a new version (can be switched off). **No telemetry**, nothing about you is sent.
- It doesn't change any game files in the Steam folder.
- It doesn't know map mods (e.g. ProMods). With map mods the results are incomplete; the program warns you.

### Steam achievements

Revealing can unlock **“I am a GPS”** (60 % of the map) and **“Pathfinder”** (100 %). Not the city
achievements – you have to visit cities yourself. If that matters to you, use Completionist only after you've
earned those achievements yourself, or in a separate profile.

### Requirements

- Windows 10 or 11
- Euro Truck Simulator 2 (Steam), tested with version 1.62
- a **local** profile (Steam Cloud profiles aren't supported yet, see FAQ)
- saves in text format (`g_save_format "2"`, see FAQ). The binary format isn't supported; the program tells
  you how to switch.
- about 3 GB free space during setup (about 5 MB afterwards)

### Download and install

[Releases](../../releases/latest) offers two ways; the program inside is the same:

| | With installation | Without installation |
|---|---|---|
| File | `Completionist-Setup-x.y.z.exe` | `Completionist-x.y.z-portable.zip` |
| How | run it and click through | unpack anywhere, then start `Completionist.exe` |
| Start menu | yes | no |
| Updates | “Update now” in the program | notice in the program, download the new ZIP yourself |
| Remove | Windows → Apps → Uninstall | delete the folder |

No admin rights needed either way; the installer installs only for you into
`%LOCALAPPDATA%\Programs\Completionist`. Settings and backups live in the same place for both, so you can switch
any time. “Source code (zip/tar.gz)” is added to every release by GitHub – that's only the source; you don't need
it to play.

Each release lists the **SHA-256 checksum** of every file (`Get-FileHash .\<file>`) and a GitHub **build
attestation** proving the file was built by GitHub from exactly this source
(`gh attestation verify <file> -R Kainzbach/completionist-ets2`).

<a id="windows-note"></a>
### Windows note

Quick note: Windows doesn't know Completionist yet, so it asks once. That's normal for free hobby projects.
To continue: “More info” → “Run anyway”.

Want to be sure? Have the file checked by many well-known virus scanners at once:
[VirusTotal](https://www.virustotal.com/) – the program has a **“Check on VirusTotal”** button that opens the
page for your file's checksum directly.

Does your antivirus complain? That unfortunately happens now and then with small programs built with Python
(false positive). Please tell us via **Report** so we can submit the file to the vendor.

Why does Windows ask? Windows SmartScreen doesn't know programs without a purchased code-signing certificate
that haven't been downloaded often yet. That says nothing about whether a file is dangerous. The full source
code is in this repository, and the .exe is built automatically by GitHub from it (see `.github/workflows`).

### Setup (assistant)

On first start an assistant guides you through nine short steps: language, what Completionist is for, game
folder (found automatically via Steam; otherwise Steam → Library → right-click ETS2 → Manage → “Browse local
files” – *not* the profile folder in “Documents”), profiles (all local profiles are watched; profiles in the Steam
Cloud are named, with how to switch them to local), unpacking tool
([SCS Extractor](https://github.com/sk-zk/Extractor), downloaded from its official page after asking, or your
own `extractor.exe`), reading the map (a few minutes, unpacked data is deleted afterwards), autostart, creating
the “Completionist” save (in game: Esc → Save & Load → Save → New save → name `Completionist`; you see
beforehand how many cities and countries would be revealed right away), done.

### Usage

- **Play** starts ETS2 via Steam. Watching runs automatically (green dot).
- Save to your **“Completionist”** save in the game. Completionist checks it right away and reveals what you've
  earned. **Then reload the save in the game** to see the changes.
- **Last check** shows what's new, coloured by kind (colours can be changed).
- **Countries** shows the progress per country and condition, e.g. “7/8 · 87.50 %”, and for the garage the
  capital with its level, e.g. “Oslo: small”. The **Total** column shows the average of all enabled conditions.
  Clicking a heading sorts by it (click again to reverse). Completed countries have a green row. Each category has
  the same colour everywhere.
- **What's missing** lists missing cities, trophies, videos, dealers and agencies (with city) and hidden
  roads grouped by nearest city.
- **History** (expandable) lists every reveal with an **Undo** button.
- **Log** shows technical details for the last 30 days.
- Several saves: “Completionist A”, “Completionist 2” etc. are all recognised and handled separately. A selection
  appears at the top then (“profile · save”, sorted by profile).
- Closing the window keeps Completionist running in the notification area. Quit via the icon – not while the map
  is being read or an update downloads. If Windows hides the icon behind the “^” arrow, drag it onto the taskbar.

### Undo and backups

Before every change a backup is made (last 20 per save). The **Undo** list shows the date and time of each
backup, what it contains (e.g. “65 cities · 32 photos · 1 country complete”, counted under the rules at the time)
and what happened next. The current state is backed up first. Then go to the main menu in the game **without
saving** and load the save. Saving first overwrites the restored state again. On the next save Completionist reveals again what the rules
allow, so after restoring it offers to pause watching.

### Settings

From top to bottom, most important first. Each section can be expanded and collapsed:

- **Language** – at the very top, German or English.
- **A country counts as complete when …** – the conditions, each can be switched on or off. With all off, every country is revealed as soon as
  you've visited one city in it; the program warns and asks first. Anything already revealed stays revealed; the
  only way back is “Undo”. The conditions apply to **all** Completionist saves in all profiles; if you switch
  everything off to try it out, better pause first.
- **Game and saves** – save name (default “Completionist”), game folder, when the map was read, which map DLCs
  are included (✓) and which are missing, **Read map again** (also happens automatically after a game update
  or new DLC).
- **Appearance** – light or dark; accent colour (red, orange, yellow, lime, green, turquoise, blue, indigo,
  purple, pink, grey); bar colour like the category or by progress (red → yellow → green); flag colours in the
  country table; category colours.
- **Program** – autostart, update check, **sound** for new cities and completed countries, version and
  **What's new** (all versions at a glance; after an update the
  window appears once by itself).
- **Data** – open data folder, delete everything.

Only what's active in your save counts. “Heart of Russia” is never counted.

### Where is the data?

Everything is in `%LOCALAPPDATA%\Completionist\` (settings, map summary, extractor, backups, logs, downloaded
updates). Backups are deliberately **not** in the game folder. In the program: Settings → **Delete everything …**
(“data only” or “data and program”; nothing in Euro Truck Simulator 2 is deleted). To uninstall: Windows Settings → Apps →
“Completionist for ETS2” → Uninstall; you'll be asked whether to delete your Completionist data too. Your saves
stay as they are.

### Updates

At start Completionist asks GitHub for a new version (can be switched off). **Update now** downloads the new
installer, checks its checksum, then Completionist closes briefly, is updated and restarts. Your settings are
kept. Older versions are always available under [Releases](../../releases). The version without installation
shows a notice with a link instead: download the new ZIP, unpack it, replace the old folder. **Exception:** 0.1.0
and 0.2.0 don't show updates because of a bug – please install once by hand from those.

If a new version needs the map read again, that happens once by itself after the update. Meanwhile the top shows
in red “Reading the map … – revealing waits”; afterwards it carries on by itself.

### FAQ

**Does it work without map DLCs?** Yes. Only the cities you have count. Countries that are partly in the base
game (e.g. France, Italy, Poland) become complete once you've done their base-game cities; the base map's roads
are revealed then. If you buy the DLC later, new cities are added and the new part stays grey until you've
played it.

**My profile isn't found.** It's probably in the Steam Cloud, which isn't supported yet (the assistant names such
profiles). Make it local: in the
game Profile → Edit profile → untick “Use Steam Cloud”; in Steam right-click ETS2 → Properties → turn off Steam
Cloud.

**Nothing happens when I save.** Is the save called exactly “Completionist” (or does its name start with it)?
Autosaves and quicksaves don't count. Is Completionist running (green dot)?

**I don't see the changes in the game.** Reload the save in the game.

**Undo didn't change anything.** In the game, go to the main menu first without saving, then load the save.
Loading straight from a running drive, or saving first, keeps the old state.

**A complete country shows 99.9 % in the game's statistics.** The game and Completionist assign some pieces right
at border crossings to different countries. So for a complete country Completionist also reveals a few road pieces
just across the border. The neighbouring country may then show a small amount like 0.1 % before you've been there.

**“Binary format” warning.** Quit the game, open `Documents\Euro Truck Simulator 2\config.cfg` in a text
editor, set `uset g_save_format` to `"2"`, save, and save once again in the game.

**Does it work with ProMods or other map mods?** No, only with the original map and the official map DLCs.

**A city looks odd after revealing.** For example an orange road reaches far out of the city, or a piece that
feels like part of it stays grey. That's down to how SCS built the cities: each city has one or more city areas.
Completionist reveals every road and junction touching one of them – if a long road piece only just reaches in,
the whole piece is revealed. Company sites belong to the city in their name, even if they're outside. Hidden roads
are never revealed by visiting a city; what happens to them later is up to your settings.

**What does “near Lyon” in “What's missing” mean?** Lyon is the nearest city in the same country. Hidden roads,
viewpoints, dealers and agencies are assigned to a city that way so you can find them. If something is out in the
countryside, that city may be 30 or 50 km away.

**Why doesn't Vík in Iceland count as a city?** Some places exist in the game data, but their city area is
marked as hidden. The game shows no name there and never counts them as visited (that's why SCS speaks of 14 cities
in Iceland). Completionist leaves such places out; the log lists them after reading the map.

<a id="faq-grey"></a>
**Why do grey road pieces stay right next to a revealed city?** That comes from the game's map data, not from a
bug in Completionist. Every city in ETS2 has an invisible city area. Completionist reveals exactly what lies inside
it: roads, junctions, squares and company sites. If a piece is just outside – like an entrance at the edge of town
or a motorway passing by – the game doesn't count it as part of the city, so it stays grey. It gets revealed when
you drive it or when the country is complete under your conditions. Example from the video: in Sarajevo all 634
parts of the city are revealed; the grey bit at the bottom left lies outside the city area.

**Why don't some hidden roads count even with the box ticked?** The game data contains single hidden road pieces that aren't connected to
any other road or junction at either end – leftovers you can't drive on. If they counted, the country could never be
completed. Completionist leaves out such isolated pieces; once the country is complete they're revealed anyway. The
log shows how many there are per country after reading the map.

**Why does a garage count?** A large garage in the capital is a real in-game goal that costs money and time, so it
fits “earned the honest way”. If you don't want it, switch the condition off in the settings. Capitals: Tirana,
Vienna, Brussels, Sarajevo, Sofia, Prague, Copenhagen, Berlin, Tallinn, Helsinki, Paris, Athens, London, Reykjavík,
Rome, Pristina, Zagreb, Riga, Vilnius, Luxembourg, Podgorica, Amsterdam, Skopje, Oslo, Warsaw, Lisbon, Bucharest,
Stockholm, Bern, Belgrade, Bratislava, Ljubljana, Madrid and Budapest. For Turkey (Ankara) and Russia (Moscow) the
garage doesn't apply because those cities aren't in the game. Only the large (fully upgraded) garage counts.

**Is this cheating?** Your call. Completionist only reveals what you've earned under the rules – and you set the
rules. With the “hidden roads” condition it's even stricter than the game: ETS2 doesn't count those roads at all,
Completionist makes you drive them yourself.

**Is any data sent?** No. No telemetry. The only connections are to GitHub (extractor download, update check).

### Known issues

- **Gothenburg (Göteborg):** after visiting the city, a short revealed road piece may show up in the middle of an
  otherwise grey hidden road. It's only visual and doesn't affect progress (see FAQ “A city looks odd”).
- **Map mods** (e.g. ProMods) are not supported; the program warns when one is active.
- **Profiles in Steam Cloud** are not found (see FAQ).
- The map is read from the game files without an official format description. After big game updates something may
  be off until Completionist is adjusted. Please report it then.

### Report (bug, wish, question)

The **Report** button at the top right: choose **Bug**, **Wish**, **Help / question** or **Other** and describe it
briefly. Completionist creates a report ZIP (logs of the last 7 days, settings, system details, map diagnosis; your
Windows user name is anonymised). For bugs the save can be included, which helps a lot.

- **By e-mail** to **completionist@kainzbach.com** – no account needed. Subject with a reference such as
  `Completionist – F261212-CXRPKA; v0.2.0`; attach the ZIP. The program fills everything in for you.
- **On GitHub** – with a GitHub account, [form](../../issues/new?template=fehler.yml).

### Support

Completionist is free and stays free. If you like it, you can buy me a coffee on
**[Ko-fi](https://ko-fi.com/kainzbach)** – voluntary, no account needed. Thank you!

### Running from source

```
pip install -r requirements.txt
python completionist.py
python -m unittest discover -s tests -v
```

### Code layout

| Folder | Contents |
|---|---|
| `completionist.py` | entry point |
| `spiel/` | reading game files: saves, map files, definitions and language files, DLC names |
| `kern/` | the core: "country complete" rules, building the map index, revealing, watching saves, backups |
| `system/` | around the program: paths, settings, log, finding the game, Extractor, updates, autostart, problem report |
| `oberflaeche/` | the window: `app.py` ties it together, one file per tab, setup assistant, dialogs, appearance, flags |
| `texte/` | all German/English texts and "What's new" |
| `tests/` | tests with a tiny self-made test map (no game data) |

Identifiers and comments are in German. Dependencies point one way: `oberflaeche` → `kern` → `spiel`; `system/` holds helpers. `spiel/` and `kern/` never touch the window and can be tested without Tkinter. Want to help? See [CONTRIBUTING.md](CONTRIBUTING.md).

### Licence and third-party software

Completionist is licensed under the **GNU General Public License v3.0 or later** (see `LICENSE`).
[SCS Extractor](https://github.com/sk-zk/Extractor) by sk-zk (GPL-2.0) is not bundled but downloaded from its
official page during setup. Uses pycryptodome (BSD/Public Domain), Pillow (HPND), pystray (LGPL-3.0).
Map data extracted from the game stays on your PC and is never published.

---

<sub>Hobby-Projekt, nicht verbunden mit SCS Software. „Euro Truck Simulator 2“ ist eine Marke von SCS Software. ·
Hobby project, not affiliated with SCS Software. “Euro Truck Simulator 2” is a trademark of SCS Software.</sub>
