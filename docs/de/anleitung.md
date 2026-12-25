# Anleitung

[← Zurück zur Startseite](../../README.de.md) · [FAQ](faq.md) · 🇬🇧 [English](../en/guide.md)

- [Voraussetzungen](#voraussetzungen)
- [Herunterladen und installieren](#installieren)
- [Einrichtung (Assistent)](#einrichtung)
- [Benutzung](#benutzung)
- [Rückgängig und Sicherungen](#sicherungen)
- [Einstellungen](#einstellungen)
- [Updates](#updates)
- [Wo liegen die Daten?](#daten)
- [Melden (Fehler, Wunsch, Frage)](#melden)
- [Deinstallieren](#deinstallieren)

<a id="voraussetzungen"></a>
## Voraussetzungen

- Windows 10 oder 11
- Euro Truck Simulator 2 (Steam), getestet mit Version 1.62
- ein **lokales** Profil (Profile in der Steam Cloud werden noch nicht unterstützt, siehe [FAQ](faq.md#cloud))
- Spielstände im Textformat (`g_save_format "2"`). Beim Binärformat sagt dir das Programm, wie du umstellst
  ([FAQ](faq.md#binaer)).
- ca. 3 GB freier Platz während der Einrichtung, danach etwa 5 MB

<a id="installieren"></a>
## Herunterladen und installieren

Unter [Releases](https://github.com/Kainzbach/completionist-ets2/releases/latest) gibt es zwei Wege, das Programm darin ist dasselbe:

| | Mit Installation | Ohne Installation |
|---|---|---|
| Datei | `Completionist-Setup-x.y.z.exe` | `Completionist-x.y.z-portable.zip` |
| So geht's | starten und durchklicken | entpacken, wohin du willst, dann `Completionist.exe` starten |
| Startmenü | ja | nein |
| Updates | „Jetzt aktualisieren“ im Programm | Hinweis im Programm, neue ZIP selbst laden |
| Entfernen | Windows → Apps → Deinstallieren | Ordner löschen |

Administratorrechte sind nicht nötig. Installiert wird nur für dich nach `%LOCALAPPDATA%\Programs\Completionist`.
Einstellungen und Sicherungen liegen bei beiden Wegen an derselben Stelle, du kannst also jederzeit wechseln.

„Source code (zip)“ und „Source code (tar.gz)“ hängt GitHub an jedes Release an. Das ist nur der Quellcode; zum
Spielen brauchst du sie nicht.

Zu jeder Datei stehen auf der Release-Seite die **SHA-256-Prüfsumme** (prüfen in PowerShell mit
`Get-FileHash .\<Datei>`) und eine **Build-Bescheinigung** von GitHub. Sie belegt, dass GitHub die Datei aus genau
diesem Quellcode gebaut hat (prüfen mit `gh attestation verify <Datei> -R Kainzbach/completionist-ets2`).
Warnt Windows oder dein Virenscanner: [FAQ](faq.md#windows-warnung).

<a id="einrichtung"></a>
## Einrichtung (Assistent)

Beim ersten Start führt dich ein Assistent durch neun kurze Schritte:

1. **Sprache:** Deutsch oder Englisch.
2. **Wozu Completionist?** Kurz erklärt. Später jederzeit über den **?**-Knopf.
3. **Spielordner:** wird über Steam automatisch gefunden. Falls nicht: Steam → Bibliothek → Rechtsklick auf ETS2 →
   Verwalten → „Lokale Dateien durchsuchen“. Achtung, das ist *nicht* der Profilordner in „Dokumente“.
4. **Profile:** zeigt alle lokalen Profile. Du musst keins auswählen, beobachtet werden alle. Liegen Profile in der
   Steam Cloud, nennt der Assistent sie und zeigt, wie du sie auf lokal umstellst.
5. **Entpack-Werkzeug:** der freie [SCS Extractor](https://github.com/sk-zk/Extractor) wird nach Rückfrage von
   seiner offiziellen GitHub-Seite geladen und an seiner Prüfsumme erkannt. Du kannst auch eine eigene
   `extractor.exe` wählen; die wird nur benutzt, solange sie unverändert ist.
6. **Karte einlesen:** dauert ein paar Minuten. Die entpackten Daten werden danach gelöscht.
7. **Autostart:** Soll Completionist mit Windows starten? Ohne Autostart musst du es vor dem Spielen selbst öffnen.
8. **Spielstand anlegen:** im Spiel Esc → Speichern & Laden → Speichern → Neuer Speicherstand → Name
   `Completionist`. Der Assistent zeigt dir vorher, wie viele Städte und Länder beim ersten Mal sofort aufgedeckt
   würden. Ist dein letzter Spielstand nicht lesbar (z. B. Binärformat), geht es erst weiter, wenn du das bestätigst.
9. **Fertig.**

<a id="benutzung"></a>
## Benutzung

| Vorher | Nachher (einmal durch Eindhoven gefahren) |
|---|---|
| ![Eindhoven vorher](../bilder/eindhoven_vorher.png) | ![Eindhoven nachher](../bilder/eindhoven_nachher.png) |

| Island komplett | Ungarn komplett, Nachbarn noch nicht |
|---|---|
| ![Island](../bilder/island.png) | ![Ungarn](../bilder/ungarn.png) |

![Übersicht](../bilder/uebersicht.png)

Eine ganze Fahrt, Route geplant, gefahren, gespeichert:

![Geplante Route Southampton – London – Dover – Calais](../bilder/kanal_route.png)
![Letzte Prüfung nach der Fahrt](../bilder/letzte_pruefung.png)

- **Spielen** startet ETS2 über Steam. Die Überwachung läuft automatisch (grüner Punkt).
- Speichere im Spiel in deinen Completionist-Spielstand. Completionist prüft ihn sofort und deckt auf, was du dir
  verdient hast. **Lade den Spielstand danach im Spiel neu**, um die Änderungen zu sehen.
- **Letzte Prüfung** zeigt, was neu ist, farbig nach Art: Stadt aufgedeckt, Land komplett, neue Stadt besucht,
  Video, Fragezeichen, Trophäe, versteckte Straße, Garage, nichts Neues, Warnung.
- **Länder** zeigt pro Land und Bedingung den Stand, z. B. „7/8 · 87,50 %“. **Gesamt** ist der Durchschnitt aller
  eingeschalteten Bedingungen. Ein Klick auf eine Überschrift sortiert danach (nochmal klicken dreht um); mit der
  Tastatur geht das über Tab und Enter.
- **Was fehlt** listet pro Land die fehlenden Städte, Trophäen, Videos, Händler und Agenturen (mit Stadt) und die
  versteckten Straßen, gruppiert nach der nächsten Stadt.

  ![Was fehlt](../bilder/was_fehlt.png)

- **Verlauf** (aufklappbar) zeigt alle Aufdeckungen mit einem **Rückgängig**-Knopf pro Eintrag.
- **Protokoll** zeigt die technischen Details der letzten 30 Tage.
- Mehrere Spielstände wie „Completionist A“ und „Completionist 2“ werden alle erkannt und einzeln behandelt. Oben
  erscheint dann eine Auswahl.
- Schließt du das Fenster, läuft Completionist unten rechts im Infobereich weiter. Beenden über das Symbol. Solange
  die Karte eingelesen oder ein Update geladen wird, bleibt es offen.

<a id="sicherungen"></a>
## Rückgängig und Sicherungen

Vor jeder Änderung legt Completionist eine Sicherung an: die letzten 20 pro Spielstand, dazu dauerhaft die
allererste (der Stand, bevor Completionist den Spielstand zum ersten Mal verändert hat). Ist der Spielstand seit der
letzten Sicherung unverändert, entsteht keine weitere Kopie.

Die Liste unter **Rückgängig** zeigt zu jeder Sicherung, was darin steht (z. B. „65 Städte · 32 Fotos · 1 Land
komplett“, gezählt nach den Regeln, die damals galten) und was danach passiert ist. Der jetzige Stand wird vor dem
Zurückholen selbst gesichert. Danach im Spiel ins Hauptmenü gehen, **ohne zu speichern**, und den Spielstand laden.

Wichtig: Beim nächsten Speichern deckt Completionist wieder auf, was die Regeln erlauben. Deshalb fragt das Programm
nach dem Zurückholen, ob es die Überwachung pausieren soll.

<a id="einstellungen"></a>
## Einstellungen

Jeder Abschnitt lässt sich auf- und zuklappen (auch per Tab und Enter):

- **Sprache:** Deutsch oder Englisch.
- **Ein Land gilt als komplett, wenn …:** die Bedingungen, jede einzeln abschaltbar. Sind alle aus, wird jedes Land
  aufgedeckt, sobald du darin eine Stadt besucht hast; davor warnt das Programm. Bereits Aufgedecktes bleibt
  aufgedeckt, zurück geht es nur über „Rückgängig“. Die Bedingungen gelten für **alle** Completionist-Spielstände in
  allen Profilen.
- **Spiel und Spielstände:** Namensanfang der Spielstände (Standard „Completionist“, ändern mit **Übernehmen**),
  Spielordner, wann die Karte eingelesen wurde, welche Karten-DLCs dabei sind, **Karte neu einlesen** (passiert nach
  einem Spiel-Update oder neuem DLC auch automatisch).
- **Darstellung:** Hell oder Dunkel, Akzentfarbe, Balkenfarbe, Flaggenfarben in der Länder-Tabelle, Farben der
  Kategorien.
- **Programm:** Autostart, Update-Suche, Ton bei neuen Städten und
  kompletten Ländern, Knopf „Unterstützen“ ein- oder ausblenden, Version und **Was ist neu**.
- **Daten:** Datenordner öffnen, alles löschen.

Gezählt wird nur, was in deinem Spielstand aktiv ist. „Heart of Russia“ wird nie gezählt.

![Einstellungen](../bilder/einstellungen.png)
![Darstellung](../bilder/darstellung.png)

<a id="updates"></a>
## Updates

Completionist fragt beim Start und danach einmal am Tag bei GitHub nach einer neuen Version (abschaltbar).
Mit **Jetzt aktualisieren** wird
das Installationsprogramm geladen und seine Prüfsumme kontrolliert. Dann schließt sich Completionist, wird
aktualisiert und startet neu. Deine Einstellungen bleiben. Das Protokoll des Setups liegt danach als
`setup-log.txt` im Datenordner unter `updates\`.

In der Fassung ohne Installation zeigt das Programm stattdessen einen Hinweis mit Link: neue ZIP laden, entpacken,
alten Ordner ersetzen.

Hat eine ältere Version einen bekannten Fehler, der Spielstände beschädigen kann, erscheint oben ein roter Balken.
Bis zum Update verändert Completionist dann keine Spielstände mehr; Ansehen, Rückgängig und Sicherungen
funktionieren weiter. Ohne Internet oder mit abgeschalteter Update-Suche wird nichts gesperrt.

Braucht eine neue Version eine neu eingelesene Karte, passiert das nach dem Update einmal von selbst. Kommt eine
DLC-Datei dazu, die beim Einlesen der Karte noch nicht da war und die Completionist nicht kennt (etwa ein neuer
Karten-DLC), zeigt es einmal einen Hinweis. Hinweise zu aktiven Mods kommen ebenfalls nur einmal pro Spielstand,
außer bei bekannten Kartenmods wie ProMods.

<a id="daten"></a>
## Wo liegen die Daten?

Alles liegt in `%LOCALAPPDATA%\Completionist\`:

| Datei / Ordner | Inhalt |
|---|---|
| `einstellungen.json` | deine Einstellungen |
| `index\karten_index.gz` | die eingelesene Kartenübersicht (nur auf deinem PC) |
| `diagnose_karte.txt` | was beim Einlesen übersprungen oder anders zugeordnet wurde |
| `werkzeug\` | SCS Extractor mit Lizenz und Herkunft (`QUELLE.txt`) |
| `updates\` | die zuletzt geladenen Installationsprogramme und `setup-log.txt` |
| `sicherungen\` | die Sicherungen pro Spielstand |
| `protokolle\` | ein Protokoll pro Tag, 30 Tage lang |
| `berichte\` | die ZIP-Dateien, die du über **Melden** erstellt hast |
| `temp\` | nur während des Einlesens, danach gelöscht |
| `verlauf.json`, `zustand.json`, `letzter_stand.json` | Verlauf, was schon geprüft wurde, letzter bekannter Stand |
| `instanz.ausweis` | Zufallswert, damit nur deine eigenen Completionist-Starts das Programm ablösen können |

Sicherungen liegen bewusst **nicht** im Spielordner, damit das Spiel sie nicht als Spielstände anzeigt.

<a id="melden"></a>
## Melden (Fehler, Wunsch, Frage)

Knopf **Melden** oben rechts: Wähle **Fehler**, **Wunsch**, **Hilfe / Frage** oder **Sonstiges** und beschreib
kurz, worum es geht. Completionist erstellt dazu eine ZIP mit Protokollen der letzten 7 Tage, Einstellungen,
Systemangaben und Karten-Diagnose. Windows-Benutzer- und Profilnamen werden darin unkenntlich gemacht.

Den **Spielstand** kannst du zusätzlich mitschicken, das hilft sehr bei der Fehlersuche. Das Häkchen ist nie
vorausgewählt: Der Spielstand wird zusammen mit seinen **zwei letzten Sicherungen** unverändert beigelegt und enthält
u. a. Profil- und Firmennamen.

- **Per E-Mail** an **completionist@kainzbach.com**, ohne Konto. Das Programm füllt Betreff und Text vor und zeigt
  alles zum Kopieren an; die ZIP hängst du an.
- **Auf GitHub**, mit GitHub-Konto. **Meldungen dort sind öffentlich.** Willst du dort den Spielstand mitschicken,
  fragt das Programm vorher ausdrücklich nach.

<a id="deinstallieren"></a>
## Deinstallieren

Windows-Einstellungen → Apps → „Completionist für ETS2“ → Deinstallieren. Dabei wirst du gefragt, ob auch deine
Completionist-Daten gelöscht werden sollen. Der Autostart wird immer entfernt. Deine Spielstände bleiben, wie sie
sind.

Im Programm geht es auch: Einstellungen → **Alles löschen …**, dort wählst du „Nur Daten löschen“ oder „Daten und
Programm löschen“. In Euro Truck Simulator 2 wird dabei nichts gelöscht.
