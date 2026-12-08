# Completionist für ETS2

**deine Karte auf 100 %, ehrlich erspielt** · *your map to 100 %, earned the honest way*

🇩🇪 [Deutsch](#deutsch) · 🇬🇧 [English](#english)

> Hobby-Projekt, nicht verbunden mit SCS Software. „Euro Truck Simulator 2“ ist eine Marke von SCS Software.
> Hobby project, not affiliated with SCS Software. “Euro Truck Simulator 2” is a trademark of SCS Software.

> **Beta:** Completionist läuft im Alltag, ist aber erst auf wenigen Rechnern getestet. Vor jeder Änderung legt es
> eine Sicherung an (die letzten 10, Knopf „Rückgängig“). Benutze trotzdem am besten einen eigenen Spielstand.
> **Beta:** Completionist works in daily use but has only been tested on a few PCs. It makes a backup before every
> change (the last 10, “Undo” button). Still, best use a dedicated save.

> **Mit KI-Hilfe entstanden:** Idee, Regeln, Entscheidungen und Tests im Spiel stammen von mir; ein großer Teil des
> Codes wurde mit KI (Claude von Anthropic) geschrieben und von mir geprüft und getestet.
> **Built with AI help:** idea, rules, decisions and in-game testing are mine; a large part of the code was written
> with AI (Claude by Anthropic) and reviewed and tested by me.

<!-- SCREENSHOT: Hauptfenster / main window -->

---

<a id="deutsch"></a>
## Deutsch

### Worum geht's?

In ETS2 deckst du die Karte auf, indem du Straßen fährst. Für 100 % müsstest du jede Gasse in jeder Stadt
abfahren – auch Ecken, in die nie ein Auftrag führt. Completionist nimmt dir genau das ab, aber nur für das,
was du dir verdient hast:

- **Stadt besucht → Stadt aufgedeckt.** Sobald eine Stadt in deinem Spielstand als besucht gilt, wird alles
  aufgedeckt, was auf der Karte zu dieser Stadt gehört: Straßen, Kreuzungen, Plätze und Firmengelände.
  Versteckte Straßen und ihre Übergangsstücke bleiben dabei grau.
- **Land geschafft → Land aufgedeckt.** Ein Land wird komplett aufgedeckt, wenn du dort alles erledigt hast:
  1. alle Städte besucht,
  2. alle Trophäen fotografiert (Fotoalbum),
  3. alle Aussichtspunkte („Videos“) angesehen,
  4. alle Fragezeichen entdeckt (Händler und Agenturen),
  5. in der Hauptstadt eine große Garage (gibt es die Hauptstadt im Spiel nicht, wie bei der Türkei und Russland,
     entfällt das).

  Die versteckten Straßen werden dann mit aufgedeckt. Wer jede davon selbst fahren will, kann das als sechste
  Bedingung einschalten. Jede Bedingung kann in den Einstellungen ein- oder ausgeschaltet werden.

Geändert wird **nur die Karte** in deinem Spielstand – kein Geld, keine Erfahrung, keine Aufträge. Und nur in
Spielständen, deren Name mit **„Completionist“** beginnt. Alle anderen Spielstände und die Autosaves fasst
das Programm nie an.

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
- Euro Truck Simulator 2 (Steam)
- ein **lokales** Profil (Profile in der Steam Cloud werden noch nicht unterstützt, siehe FAQ)
- Spielstände im Textformat (`g_save_format "2"`, siehe FAQ). Das Binärformat wird nicht unterstützt;
  das Programm sagt dir, wie du umstellst.
- ca. 3 GB freier Platz während der Einrichtung (danach etwa 5 MB)

### Herunterladen und installieren

1. Lade `Completionist-Setup-x.y.z.exe` unter [Releases](../../releases) herunter.
2. Starte es und klick dich durch. Administratorrechte sind nicht nötig; installiert wird nur für dich nach
   `%LOCALAPPDATA%\Programs\Completionist`.
3. Danach findest du Completionist im Startmenü.

Zu jeder Version steht die **SHA-256-Prüfsumme** auf der Release-Seite. In PowerShell prüfst du sie mit
`Get-FileHash .\Completionist-Setup-x.y.z.exe`.

<a id="windows-hinweis"></a>
### Windows-Hinweis

Kurzer Hinweis: Windows kennt Completionist noch nicht und fragt deshalb einmal nach. Das ist bei kostenlosen
Hobby-Programmen ganz normal. So geht's weiter: „Weitere Informationen“ → „Trotzdem ausführen“.

Du willst sichergehen? Lass die Datei von vielen bekannten Virenscannern gleichzeitig prüfen:
[VirusTotal](https://www.virustotal.com/) – im Programm gibt es dafür den Knopf **„Auf VirusTotal prüfen“**,
der direkt die Seite zur Prüfsumme deiner Datei öffnet.

Schlägt dein Virenscanner an? Das passiert bei kleinen, mit Python gebauten Programmen leider ab und zu
(Fehlalarm). Melde es gern über **Problem melden**; wir reichen die Datei dann beim Hersteller als Fehlalarm ein.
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
4. **Profile** – zeigt alle lokalen Profile, z. B. „Kainzbach (4B61696E7A62616368)“. Du musst keins
   auswählen; beobachtet werden alle.
5. **Entpack-Werkzeug** – der freie [SCS Extractor](https://github.com/sk-zk/Extractor) wird nach Rückfrage
   von seiner offiziellen GitHub-Seite geladen. Du kannst auch eine eigene `extractor.exe` wählen.
6. **Karte einlesen** – dauert ein paar Minuten. Die entpackten Daten werden danach gelöscht.
7. **Autostart** – soll Completionist mit Windows starten? Ohne Autostart musst du es vor dem Spielen selbst
   öffnen.
8. **Spielstand „Completionist“ anlegen** – im Spiel: Esc → Speichern & Laden → Speichern → Neuer
   Speicherstand → Name `Completionist`. Der Assistent zeigt dir vorher, wie viele Städte und Länder beim
   ersten Mal sofort aufgedeckt würden.
9. **Fertig.**

<!-- SCREENSHOT: Assistent Schritt 8 -->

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
- **Verlauf** (aufklappbar) zeigt alle Aufdeckungen mit einem **Rückgängig**-Knopf pro Eintrag.
- **Protokoll** zeigt die technischen Details der letzten 30 Tage.
- Mehrere Spielstände: „Completionist A“, „Completionist 2“ usw. werden alle erkannt und einzeln behandelt.
  Dann erscheint oben eine Auswahl.
- Schließt du das Fenster, läuft Completionist unten rechts im Infobereich weiter. Beenden über das Symbol.

<!-- SCREENSHOT: Was fehlt -->

### Rückgängig und Sicherungen

Vor jeder Änderung legt Completionist eine Sicherung an (die letzten 10 pro Spielstand). Die Liste unter
**Rückgängig** zeigt zu jeder Sicherung Datum und Uhrzeit, was darin steht (z. B. „65 Städte · 32 Fotos · 1 Land
komplett“) und was danach passiert ist (z. B. „aufgedeckt: Reykjavík, Akureyri“). Der jetzige Stand wird vor dem
Zurückholen selbst gesichert. Danach den Spielstand im Spiel neu laden.

Wichtig: Beim nächsten Speichern deckt Completionist wieder auf, was die Regeln erlauben. Deshalb fragt das
Programm nach dem Zurückholen, ob es die Überwachung pausieren soll – oder du änderst vorher die Einstellungen.

### Einstellungen

Von oben nach unten, das Wichtigste zuerst. Jeder Abschnitt lässt sich auf- und zuklappen:

- **Sprache** – ganz oben, Deutsch oder Englisch.
- **Ein Land gilt als komplett, wenn …** – die Bedingungen, jede einzeln ein- oder ausschaltbar. Die sechste,
  „alle versteckten Straßen selbst gefahren“, ist standardmäßig aus. Sind alle Bedingungen aus, wird jedes Land
  aufgedeckt, sobald du darin eine Stadt besucht hast; davor warnt das Programm und fragt nach. Bereits
  Aufgedecktes bleibt aufgedeckt, zurück geht es nur über „Rückgängig“.
- **Spiel und Spielstände** – Name der Spielstände (Standard „Completionist“), Spielordner, wann die Karte
  eingelesen wurde, welche Karten-DLCs dabei sind (✓) und welche fehlen, **Karte neu einlesen** (passiert nach
  einem Spiel-Update oder neuem DLC auch automatisch).
- **Benachrichtigungen** – Ton und Windows-Benachrichtigung beim Aufdecken.
- **Darstellung** – Hell oder Dunkel; Akzentfarbe (Standard, Grün, Blau, Lila, Rot, Orange, Türkis,
  Pink, Gelb); Balkenfarbe wie die Kategorie oder nach Fortschritt (rot → gelb → grün); Flaggenfarben in der
  Länder-Tabelle; Farben der Kategorien.
- **Programm** – Autostart, Update-Suche, Version und **Was ist neu** (alle Versionen im Überblick; nach einem
  Update erscheint das Fenster einmal von selbst).
- **Daten** – Datenordner öffnen, alles löschen.

Gezählt wird nur, was in deinem Spielstand aktiv ist. „Heart of Russia“ wird nie gezählt.

### Wo liegen die Daten?

Alles liegt in `%LOCALAPPDATA%\Completionist\`:

| Datei / Ordner | Inhalt |
|---|---|
| `einstellungen.json` | deine Einstellungen |
| `index\karten_index.gz` | die eingelesene Kartenübersicht (nur auf deinem PC) |
| `werkzeug\` | SCS Extractor mit Lizenz und Herkunft (`QUELLE.txt`) |
| `updates\` | die zuletzt geladenen Installationsprogramme |
| `sicherungen\` | die letzten 10 Sicherungen pro Spielstand |
| `protokolle\` | ein Protokoll pro Tag, 30 Tage lang |
| `verlauf.json`, `zustand.json` | Verlauf und was schon geprüft wurde |

Sicherungen liegen bewusst **nicht** im Spielordner, damit das Spiel sie nicht als Spielstände anzeigt.

### Deinstallieren

Windows-Einstellungen → Apps → „Completionist für ETS2“ → Deinstallieren. Dabei wirst du gefragt, ob auch
deine Completionist-Daten gelöscht werden sollen. Der Autostart wird immer entfernt. Deine Spielstände bleiben,
wie sie sind. (Nur die Daten löschen geht auch im Programm: Einstellungen → **Alles löschen …**.)

### Updates

Beim Start fragt Completionist bei GitHub nach einer neuen Version (abschaltbar). Mit **Jetzt aktualisieren**
wird das Installationsprogramm der neuen Version geladen und seine Prüfsumme kontrolliert. Dann schließt sich
Completionist kurz, wird aktualisiert und startet neu. Deine Einstellungen bleiben. Die letzten zwei
Installationsprogramme bleiben im Datenordner unter `updates\`; ältere Versionen gibt es jederzeit unter
[Releases](../../releases).

### FAQ

**Mein Profil wird nicht gefunden.** Wahrscheinlich liegt es in der Steam Cloud. Das wird noch nicht
unterstützt. So machst du es lokal: im Spiel Profil → Profil bearbeiten → Haken bei „Steam Cloud verwenden“
entfernen; in Steam Rechtsklick auf ETS2 → Eigenschaften → Steam Cloud ausschalten.

**Es passiert nichts, wenn ich speichere.** Heißt der Spielstand genau „Completionist“ (bzw. beginnt der
Name damit)? Autosaves und Schnellspeichern zählen nicht. Läuft Completionist (grüner Punkt)?

**Ich sehe die Änderungen im Spiel nicht.** Lade den Spielstand im Spiel neu (Speichern & Laden → Laden).

**„Binärformat“-Warnung.** Spiel beenden, `Dokumente\Euro Truck Simulator 2\config.cfg` mit dem Editor
öffnen, die Zeile `uset g_save_format` auf `"2"` setzen, speichern und im Spiel einmal neu speichern.

**Funktioniert das mit ProMods oder anderen Kartenmods?** Nein, nur mit der Originalkarte und den offiziellen
Karten-DLCs.

**Warum zählt Vík in Island nicht als Stadt?** Manche Orte stehen zwar in den Spieldaten, ihre Stadtfläche ist
aber als versteckt markiert. Das Spiel zeigt dort keinen Namen und zählt sie nie als besucht (darum spricht SCS
auch von 14 Städten in Island). Completionist lässt solche Orte deshalb weg. Welche das sind, steht nach dem
Einlesen im Protokoll.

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
und die Regeln kannst du selbst festlegen.

**Werden Daten gesendet?** Nein. Keine Telemetrie. Die einzigen Verbindungen sind GitHub (Extractor laden,
Update-Prüfung) – und nur, wenn du „Problem melden“ nutzt, öffnet sich GitHub im Browser.

### Bekannte Probleme

- **Göteborg:** Nach dem Stadtbesuch kann ein kurzes aufgedecktes Straßenstück mitten in einer sonst grauen
  versteckten Straße zu sehen sein. Das ist nur optisch und ändert nichts am Fortschritt.
- **Kartenmods** (z. B. ProMods) werden nicht unterstützt; das Programm warnt, wenn eine aktiv ist.
- **Profile in der Steam Cloud** werden nicht gefunden (siehe FAQ).
- Die Karte wird aus den Spieldateien gelesen, ohne offizielle Beschreibung des Formats. Nach großen Spiel-Updates
  kann etwas nicht stimmen, bis Completionist angepasst ist. Bitte dann melden.

### Problem melden

Knopf **Problem melden**: Es wird eine ZIP-Datei mit Protokollen und Einstellungen erstellt – ohne
Spielstände. Benutzername und Profilnamen werden unkenntlich gemacht (`C:\Users\<Benutzer>\…`, `<Profil>`).
Danach öffnet sich ein kurzes [Formular auf GitHub](../../issues/new?template=fehler.yml). Beschreib, was passiert ist, und zieh die ZIP hinein.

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

Das Installationsprogramm baut GitHub Actions (`.github/workflows/bauen.yml`): PyInstaller (Ordner-Version,
nicht als Einzeldatei – das löst deutlich weniger Fehlalarme bei Virenscannern aus) und Inno Setup
(`installer.iss`). Dabei wird es auch testweise installiert, gestartet und wieder deinstalliert.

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

In ETS2 you reveal the map by driving roads. For 100 % you'd have to drive every alley in every city – even
corners no job ever takes you to. Completionist takes care of exactly that, but only for what you've earned:

- **City visited → city revealed.** As soon as a city counts as visited in your save, everything the map assigns
  to that city is revealed: roads, junctions, squares and company sites. Hidden roads and their transition
  pieces stay grey for now.
- **Country done → country revealed.** A country is fully revealed once you've done everything there:
  1. visited all cities,
  2. photographed all trophies (photo album),
  3. watched all viewpoints (“videos”),
  4. discovered all question marks (dealers and agencies),
  5. bought a large garage in the capital (if the capital isn't in the game, as for Turkey and Russia, this doesn't
     apply).

  The hidden roads are revealed along with it. If you want to drive every one of them yourself, you can switch
  that on as a sixth condition. Each condition can be switched on or off in the settings.

**Only the map** in your save is changed – no money, no XP, no jobs. And only in saves whose name starts with
**“Completionist”**. The program never touches any other save or the autosaves.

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
- Euro Truck Simulator 2 (Steam)
- a **local** profile (Steam Cloud profiles aren't supported yet, see FAQ)
- saves in text format (`g_save_format "2"`, see FAQ). The binary format isn't supported; the program tells
  you how to switch.
- about 3 GB free space during setup (about 5 MB afterwards)

### Download and install

Download `Completionist-Setup-x.y.z.exe` from [Releases](../../releases) and run it. No admin rights needed;
it installs only for you into `%LOCALAPPDATA%\Programs\Completionist`. Then find Completionist in the start
menu. Each release lists the **SHA-256 checksum** (`Get-FileHash .\Completionist-Setup-x.y.z.exe`).

<a id="windows-note"></a>
### Windows note

Quick note: Windows doesn't know Completionist yet, so it asks once. That's normal for free hobby projects.
To continue: “More info” → “Run anyway”.

Want to be sure? Have the file checked by many well-known virus scanners at once:
[VirusTotal](https://www.virustotal.com/) – the program has a **“Check on VirusTotal”** button that opens the
page for your file's checksum directly.

Does your antivirus complain? That unfortunately happens now and then with small programs built with Python
(false positive). Please tell us via **Report a problem** so we can submit the file to the vendor.

Why does Windows ask? Windows SmartScreen doesn't know programs without a purchased code-signing certificate
that haven't been downloaded often yet. That says nothing about whether a file is dangerous. The full source
code is in this repository, and the .exe is built automatically by GitHub from it (see `.github/workflows`).

### Setup (assistant)

On first start an assistant guides you through nine short steps: language, what Completionist is for, game
folder (found automatically via Steam; otherwise Steam → Library → right-click ETS2 → Manage → “Browse local
files” – *not* the profile folder in “Documents”), profiles (all local profiles are watched), unpacking tool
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
- Several saves: “Completionist A”, “Completionist 2” etc. are all recognised and handled separately.
- Closing the window keeps Completionist running in the notification area. Quit via the icon.

### Undo and backups

Before every change a backup is made (last 10 per save). The **Undo** list shows the date and time of each
backup, what it contains (e.g. “65 cities · 32 photos · 1 country complete”) and what happened next. The current
state is backed up first. Then reload the save in the game. On the next save Completionist reveals again what the rules
allow, so after restoring it offers to pause watching.

### Settings

From top to bottom, most important first. Each section can be expanded and collapsed:

- **Language** – at the very top, German or English.
- **A country counts as complete when …** – the conditions, each can be switched on or off. The sixth, “all
  hidden roads driven yourself”, is off by default. With all conditions off, every country is revealed as soon as
  you've visited one city in it; the program warns and asks first. Anything already revealed stays revealed; the
  only way back is “Undo”.
- **Game and saves** – save name (default “Completionist”), game folder, when the map was read, which map DLCs
  are included (✓) and which are missing, **Read map again** (also happens automatically after a game update
  or new DLC).
- **Notifications** – sound and Windows notification when revealing.
- **Appearance** – light or dark; accent colour (default, green, blue, purple, red, orange,
  turquoise, pink, yellow); bar colour like the category or by progress (red → yellow → green); flag colours in the
  country table; category colours.
- **Program** – autostart, update check, version and **What's new** (all versions at a glance; after an update the
  window appears once by itself).
- **Data** – open data folder, delete everything.

Only what's active in your save counts. “Heart of Russia” is never counted.

### Where is the data?

Everything is in `%LOCALAPPDATA%\Completionist\` (settings, map summary, extractor, backups, logs, downloaded
updates). Backups are deliberately **not** in the game folder. To uninstall: Windows Settings → Apps →
“Completionist for ETS2” → Uninstall; you'll be asked whether to delete your Completionist data too. Your saves
stay as they are.

### Updates

At start Completionist asks GitHub for a new version (can be switched off). **Update now** downloads the new
installer, checks its checksum, then Completionist closes briefly, is updated and restarts. Your settings are
kept. Older versions are always available under [Releases](../../releases).

### FAQ

**My profile isn't found.** It's probably in the Steam Cloud, which isn't supported yet. Make it local: in the
game Profile → Edit profile → untick “Use Steam Cloud”; in Steam right-click ETS2 → Properties → turn off Steam
Cloud.

**Nothing happens when I save.** Is the save called exactly “Completionist” (or does its name start with it)?
Autosaves and quicksaves don't count. Is Completionist running (green dot)?

**I don't see the changes in the game.** Reload the save in the game.

**“Binary format” warning.** Quit the game, open `Documents\Euro Truck Simulator 2\config.cfg` in a text
editor, set `uset g_save_format` to `"2"`, save, and save once again in the game.

**Does it work with ProMods or other map mods?** No, only with the original map and the official map DLCs.

**Why doesn't Vík in Iceland count as a city?** Some places exist in the game data, but their city area is
marked as hidden. The game shows no name there and never counts them as visited (that's why SCS speaks of 14 cities
in Iceland). Completionist leaves such places out; the log lists them after reading the map.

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
rules.

**Is any data sent?** No. No telemetry. The only connections are to GitHub (extractor download, update check).

### Known issues

- **Gothenburg (Göteborg):** after visiting the city, a short revealed road piece may show up in the middle of an
  otherwise grey hidden road. It's only visual and doesn't affect progress.
- **Map mods** (e.g. ProMods) are not supported; the program warns when one is active.
- **Profiles in Steam Cloud** are not found (see FAQ).
- The map is read from the game files without an official format description. After big game updates something may
  be off until Completionist is adjusted. Please report it then.

### Report a problem

The **Report a problem** button creates a ZIP with logs and settings – without saves, with user and profile
names anonymised – and opens a short [form on GitHub](../../issues/new?template=fehler.yml). Describe what happened
and drag the ZIP in.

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
