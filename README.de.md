# Completionist für ETS2

**Deine Euro-Truck-Simulator-2-Karte auf 100 %, ehrlich erspielt.** Stadt besucht, Stadt aufgedeckt. Land nach
deinen Regeln geschafft, ganzes Land aufgedeckt.

🇩🇪 Deutsch · 🇬🇧 [English](README.md)

## **[⬇ Herunterladen (Windows, kostenlos)](../../releases/latest)**

<a id="deutsch"></a>
[![Video zu Completionist: Karte vorher, Completionist, Karte nachher](https://img.youtube.com/vi/GRHKj3m-Lyg/maxresdefault.jpg)](https://youtu.be/GRHKj3m-Lyg)

![Vorher und nachher: Kroatien von 12 % auf 25 %, Bosnien dazu, neue Städte, Trophäen und versteckte Straßen](docs/bilder/forum_vergleich.png)

> [!NOTE]
> **Early Access, Tester gesucht.** Completionist funktioniert und wird weiterentwickelt. Bisher ist es auf einem PC
> mit ETS2 1.62 getestet. Sieht etwas falsch aus oder bleibt ein Land unter 100 %, melde es bitte über **Melden** im
> Programm.

## In 3 Schritten loslegen

1. **Installieren.** `Completionist-Setup-x.y.z.exe` starten (ohne Administratorrechte) oder die ZIP-Fassung
   entpacken. Windows warnt eventuell einmal, weil das Programm neu ist: „Weitere Informationen“ → „Trotzdem
   ausführen“ ([warum?](docs/de/faq.md#windows-warnung)).
2. **Assistent durchklicken.** Er findet das Spiel, liest die Karte einmal ein (ein paar Minuten) und stellt ein
   paar Fragen.
3. **Im Spiel einen neuen Spielstand anlegen, dessen Name mit `Completionist` beginnt**, und damit fahren. Bei jedem
   Speichern deckt Completionist auf, was du dir verdient hast. Spielstand danach neu laden, dann siehst du es.

**Deine anderen Spielstände werden nie angefasst.** Geändert werden nur Spielstände, deren Name mit
„Completionist“ beginnt.

## Was zählt

- **Stadt besucht → Stadt aufgedeckt:** alles, was laut Kartendaten des Spiels zur Stadt gehört (Straßen,
  Kreuzungen, Plätze, Firmengelände). Versteckte Straßen nicht.
- **Land geschafft → Land aufgedeckt.** Was „geschafft“ heißt, legst du fest: alle Städte, Trophäen (Fotoalbum),
  Aussichtspunkte (Videos), Fragezeichen (Händler und Agenturen), eine große Garage in der Hauptstadt und auf Wunsch
  jede versteckte Straße. Jede Bedingung lässt sich abschalten.
- Funktioniert mit der Grundkarte und den offiziellen Karten-DLCs, alle 36 Länder inklusive Island. **Nicht mit
  ProMods oder anderen Kartenmods.**
- Durch das Aufdecken können die Steam-Erfolge „I am a GPS“ und „Pathfinder“ freigeschaltet werden, die
  Stadt-Erfolge nicht.

<a id="windows-hinweis"></a><a id="windows-note"></a><a id="faq-grau"></a><a id="faq-grey"></a>

## Ist das sicher?

- **Vor jeder Änderung eine Sicherung.** Rückgängig mit einem Klick. Der allererste Stand jedes Spielstands bleibt
  immer erhalten.
- **Keine Mod:** kein Mod-Manager, keine Spieldateien geändert, nichts im Steam-Ordner.
- **Open Source** (GPL-3.0). Die Release-Dateien baut GitHub aus genau diesem Quellcode, zu jeder Datei gibt es eine
  SHA-256-Prüfsumme und eine Build-Bescheinigung von GitHub.
- **Keine Telemetrie.** Das Programm spricht nur mit GitHub (Entpack-Werkzeug laden, Update-Prüfung); GitHub sieht
  dabei wie bei jedem Download deine IP-Adresse und die Programmversion.
- Virenscanner meldet etwas oder sogar „Trojaner“? → [FAQ](docs/de/faq.md#virenscanner). Graue Stücke neben einer
  aufgedeckten Stadt? → [FAQ](docs/de/faq.md#graue-stuecke).

## Mehr

- 📖 [Anleitung](docs/de/anleitung.md): Einrichtung, Benutzung, Einstellungen, Sicherungen, Updates, Datenordner,
  Deinstallieren
- ❓ [FAQ](docs/de/faq.md)
- 🐞 Fehler und Wünsche: **Melden** im Programm oder [auf GitHub](../../issues/new?template=fehler.yml)
- 🔒 [Sicherheit](SECURITY.md) · 🛠 [Mitmachen und aus dem Quellcode starten](CONTRIBUTING.md) ·
  📜 [Änderungen](CHANGELOG.md)
- ♥ Completionist ist kostenlos und bleibt es. Wenn es dir gefällt: [Kaffee auf Ko-fi ausgeben](https://ko-fi.com/kainzbach)

Mit viel Hilfe von KI gebaut (Claude von Anthropic): Idee, Regeln und Tests im Spiel sind von mir, ein großer Teil
des Codes wurde von der KI geschrieben und von mir geprüft.

Lizenz: GPL-3.0 oder später. Nutzt den [SCS Extractor](https://github.com/sk-zk/Extractor) von sk-zk (GPL-2.0, wird
bei der Einrichtung geladen, nicht mitgeliefert). Die Lizenzen der übrigen Bausteine liegen dem Programm bei
(`THIRD-PARTY-NOTICES.txt`). Aus dem Spiel entpackte Kartendaten bleiben auf deinem PC.

<sub>Hobby-Projekt, nicht verbunden mit SCS Software. „Euro Truck Simulator 2“ ist eine Marke von SCS Software.</sub>
