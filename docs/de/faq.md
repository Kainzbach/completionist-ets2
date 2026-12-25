# FAQ

[← Zurück zur Startseite](../../README.de.md) · [Anleitung](anleitung.md) · 🇬🇧 [English](../en/faq.md)

**Sicherheit und Windows**
- [Windows warnt beim Start](#windows-warnung)
- [Mein Virenscanner meldet einen Trojaner](#virenscanner)
- [Werden Daten gesendet?](#daten-gesendet)

**Aufdecken**
- [Warum bleiben direkt neben einer aufgedeckten Stadt graue Stücke?](#graue-stuecke)
- [Eine Stadt sieht nach dem Aufdecken seltsam aus](#stadt-seltsam)
- [Ein komplettes Land steht in der Spielstatistik bei 99,9 %](#99-prozent)
- [Warum zählen manche versteckten Straßen nicht?](#versteckt-einzeln)
- [Warum zählt Vík in Island nicht als Stadt?](#vik)
- [Warum zählt eine Garage? Welche Hauptstädte?](#garage)
- [Was heißt „bei Lyon“ unter „Was fehlt“?](#bei-stadt)
- [Geht das ohne Karten-DLCs?](#ohne-dlc)
- [ProMods und andere Kartenmods](#kartenmods)
- [Ist das Schummeln?](#schummeln)

**Wenn etwas nicht klappt**
- [Es passiert nichts, wenn ich speichere](#nichts-passiert)
- [Ich sehe die Änderungen im Spiel nicht](#nicht-sichtbar)
- [Rückgängig hat nichts geändert](#rueckgaengig)
- [Mein Profil wird nicht gefunden (Steam Cloud)](#cloud)
- [„Binärformat“-Warnung](#binaer)
- [„Spielstand konnte nicht geschrieben werden“](#nicht-geschrieben)
- [Bekannte Probleme](#bekannt)

---

<a id="windows-warnung"></a>
### Windows warnt beim Start

Windows kennt Completionist noch nicht und fragt deshalb einmal nach („Der Computer wurde durch Windows geschützt“).
So geht's weiter: „Weitere Informationen“ → „Trotzdem ausführen“.

Warum? Windows SmartScreen kennt Programme ohne gekauftes Code-Signatur-Zertifikat nicht, bis sie oft genug
heruntergeladen wurden. Das sagt nichts darüber aus, ob eine Datei gefährlich ist.

Du willst sichergehen? Lass die Datei auf [VirusTotal](https://www.virustotal.com/) von vielen Virenscannern
gleichzeitig prüfen. Im Programm öffnet der Knopf **„Auf VirusTotal prüfen“** direkt die Seite zu deiner Datei.

<a id="virenscanner"></a>
### Mein Virenscanner meldet einen Trojaner

Das ist ein Fehlalarm. Programme, die mit Python geschrieben und mit PyInstaller zu einer .exe gepackt sind, schlagen
bei einigen Virenscannern leider immer wieder an, meist mit allgemeinen Namen wie „Generic“, „ML“ oder „Heuristic“.
Was du selbst prüfen kannst:

- **VirusTotal:** Meist melden nur wenige von rund 70 Scannern etwas, und zwar mit allgemeinen Erkennungen.
- **Herkunft:** Der Quellcode ist öffentlich. Die Release-Dateien baut GitHub automatisch aus genau diesem
  Quellcode, nicht der Autor auf seinem PC. Jede Datei hat eine Build-Bescheinigung von GitHub
  (`gh attestation verify <Datei> -R Kainzbach/completionist-ets2`) und eine SHA-256-Prüfsumme.
- **Gemeldet:** Fehlalarme reichen wir bei den Herstellern ein. Meldet dein Scanner etwas, sag es gern über
  **Melden**.

**Am besten:** Melde die Datei selbst beim Hersteller deines Virenscanners als Fehlalarm (fast jeder hat dafür ein
Formular auf seiner Webseite). Nach der Prüfung gibt er die Datei frei, und zwar für alle.

**Nur als Notlösung**, bis dahin: eine **Ausnahme nur für die Programmdatei**
`%LOCALAPPDATA%\Programs\Completionist\Completionist.exe` (bzw. die `Completionist.exe` der ZIP-Fassung). Lege keine
Ausnahme für ganze Ordner an. Weil `AppData` versteckt ist, schalte im Explorer vorher „Ansicht → Einblenden →
Ausgeblendete Elemente“ ein. Eine Ausnahme gilt für den Dateipfad: Würde die Datei später ersetzt, prüft der Scanner
sie nicht mehr. Nimm die Ausnahme deshalb wieder heraus, sobald dein Scanner die Datei freigegeben hat.

Du willst der .exe gar nicht vertrauen? Völlig in Ordnung: Du kannst den Code lesen und das Programm aus dem
Quellcode starten ([CONTRIBUTING.md](../../CONTRIBUTING.md)).

<a id="daten-gesendet"></a>
### Werden Daten gesendet?

Keine Telemetrie. Das Programm verbindet sich nur mit GitHub: um das Entpack-Werkzeug zu laden (einmalig, nach
Rückfrage) und um nach Updates zu fragen (abschaltbar). Dabei sieht GitHub wie bei jedem Download deine IP-Adresse
und die Programmversion. Links wie Ko-fi, VirusTotal oder die Mail beim Melden öffnet das Programm nur, wenn du sie
anklickst. Einen Bericht schickst du nur, wenn du selbst **Melden** benutzt.

<a id="graue-stuecke"></a><a id="faq-grau"></a>
### Warum bleiben direkt neben einer aufgedeckten Stadt graue Stücke?

Das liegt an den Kartendaten des Spiels, nicht an einem Fehler in Completionist. Jede Stadt hat in ETS2 eine
unsichtbare Stadtfläche. Completionist deckt genau das auf, was darin liegt: Straßen, Kreuzungen, Plätze und
Firmengelände. Liegt ein Stück knapp außerhalb, etwa eine Einfahrt am Stadtrand oder eine Autobahn, die an der
Stadt vorbeiführt, gehört es für das Spiel nicht zur Stadt und bleibt grau. Es wird aufgedeckt, wenn du es fährst
oder wenn das Land nach deinen Bedingungen komplett ist.

Beispiel aus dem Video: Bei Sarajevo sind alle 634 Teile der Stadt aufgedeckt; das graue Stück unten links liegt
außerhalb der Stadtfläche.

<a id="stadt-seltsam"></a>
### Eine Stadt sieht nach dem Aufdecken seltsam aus

Zum Beispiel reicht eine orange Straße weit aus der Stadt hinaus. Jede Stadt hat eine oder mehrere Stadtflächen.
Completionist deckt alle Straßen und Kreuzungen auf, die eine davon berühren. Ragt ein langes Straßenstück nur mit
dem Ende hinein, wird das ganze Stück aufgedeckt. Firmengelände gehören zu der Stadt in ihrem Namen, auch wenn sie
draußen liegen. Versteckte Straßen werden beim Stadtbesuch nie aufgedeckt.

<a id="99-prozent"></a>
### Ein komplettes Land steht in der Spielstatistik bei 99,9 %

Spiel und Completionist rechnen manche Stücke direkt an Grenzübergängen unterschiedlich einem Land zu. Darum deckt
Completionist beim kompletten Land auch ein paar Straßenstücke direkt hinter der Grenze mit auf. Im Nachbarland kann
dadurch ein kleiner Rest wie 0,1 % aufgedeckt sein, bevor du dort warst. Bleibt ein Land trotzdem unter 100 %, melde
es bitte.

<a id="versteckt-einzeln"></a>
### Warum zählen manche versteckten Straßen nicht, obwohl der Haken an ist?

In den Spieldaten gibt es einzelne versteckte Straßenstücke, die an keinem Ende an eine andere Straße oder Kreuzung
angeschlossen sind, also Reststücke, auf die man nicht fahren kann. Würden sie zählen, könnte das Land nie komplett
werden. Completionist lässt sie deshalb weg; ist das Land komplett, werden sie trotzdem aufgedeckt.

<a id="vik"></a>
### Warum zählt Vík in Island nicht als Stadt?

Manche Orte stehen in den Spieldaten, ihre Stadtfläche ist aber als versteckt markiert. Das Spiel zeigt dort keinen
Namen und zählt sie nie als besucht (darum spricht SCS von 14 Städten in Island). Completionist lässt solche Orte weg.

<a id="garage"></a>
### Warum zählt eine Garage? Welche Hauptstädte?

Eine große Garage in der Hauptstadt ist ein echtes Spielziel: Sie kostet Geld und Zeit. Wer das nicht will, schaltet
die Bedingung ab. Gezählt wird nur die große (voll ausgebaute) Garage. Hauptstädte: Tirana, Wien, Brüssel, Sarajevo,
Sofia, Prag, Kopenhagen, Berlin, Tallinn, Helsinki, Paris, Athen, London, Reykjavík, Rom, Pristina, Zagreb, Riga,
Vilnius, Luxemburg, Podgorica, Amsterdam, Skopje, Oslo, Warschau, Lissabon, Bukarest, Stockholm, Bern, Belgrad,
Bratislava, Ljubljana, Madrid und Budapest. Für die Türkei (Ankara) und Russland (Moskau) entfällt die Garage, weil
es diese Städte im Spiel nicht gibt.

<a id="bei-stadt"></a>
### Was heißt „bei Lyon“ unter „Was fehlt“?

Lyon ist die nächstgelegene Stadt im selben Land. Versteckte Straßen, Aussichtspunkte, Händler und Agenturen werden
so einer Stadt zugeordnet, damit du sie findest. Liegt etwas mitten in der Landschaft, kann die Stadt auch 30 oder
50 km entfernt sein.

<a id="ohne-dlc"></a>
### Geht das ohne Karten-DLCs?

Ja. Es zählen nur die Städte, die es für dich gibt. Länder, die zum Teil im Grundspiel liegen (z. B. Frankreich,
Italien, Polen), werden komplett, sobald du deren Grundspiel-Städte erledigt hast. Kaufst du das DLC später, kommen
neue Städte dazu, und der neue Teil bleibt grau, bis du ihn erspielt hast.

<a id="kartenmods"></a>
### ProMods und andere Kartenmods

Nicht unterstützt, nur die Originalkarte und die offiziellen Karten-DLCs. Ist eine Kartenmod aktiv, warnt das
Programm.

<a id="schummeln"></a>
### Ist das Schummeln?

Du entscheidest. Completionist deckt nur auf, was du dir nach deinen Regeln verdient hast. Mit der Bedingung
„versteckte Straßen“ ist es sogar strenger als das Spiel: ETS2 zählt diese Straßen gar nicht, Completionist verlangt,
dass du sie selbst fährst.

<a id="nichts-passiert"></a>
### Es passiert nichts, wenn ich speichere

Beginnt der Name des Spielstands mit „Completionist“ (bzw. mit dem Namensanfang aus den Einstellungen)? Schnell-
speichern zählt nicht. Läuft Completionist (grüner Punkt) und ist die Überwachung nicht pausiert?

<a id="nicht-sichtbar"></a>
### Ich sehe die Änderungen im Spiel nicht

Lade den Spielstand im Spiel neu (Speichern & Laden → Laden).

<a id="rueckgaengig"></a>
### Rückgängig hat nichts geändert

Geh im Spiel erst ins Hauptmenü, ohne zu speichern, und lade dann den Spielstand. Lädst du direkt aus der laufenden
Fahrt oder speicherst du vorher, bleibt der alte Stand. Gibt es den Speicherplatz nicht mehr, sagt dir das Programm,
dass nichts zurückgeholt wurde.

<a id="cloud"></a>
### Mein Profil wird nicht gefunden (Steam Cloud)

Wahrscheinlich liegt es in der Steam Cloud. Das wird noch nicht unterstützt; der Assistent nennt solche Profile. So
machst du es lokal: im Spiel Profil → Profil bearbeiten → Haken bei „Steam Cloud verwenden“ entfernen; in Steam
Rechtsklick auf ETS2 → Eigenschaften → Steam Cloud ausschalten.

<a id="binaer"></a>
### „Binärformat“-Warnung

Spiel beenden, `Dokumente\Euro Truck Simulator 2\config.cfg` mit dem Editor öffnen, die Zeile `uset g_save_format`
auf `"2"` setzen, speichern und im Spiel einmal neu speichern.

<a id="nicht-geschrieben"></a>
### „Spielstand konnte nicht geschrieben werden“

Ein anderes Programm (meist Virenscanner oder ein Cloud-Ordner) hatte die Datei in dem Moment gesperrt. Es wurde nichts
verändert, und es wurde keine zusätzliche Sicherung angelegt. Beim nächsten Speichern versucht Completionist es
erneut. Kommt die Meldung dauernd, lies [Virenscanner](#virenscanner) und melde es bitte.

<a id="bekannt"></a>
### Bekannte Probleme

- **Göteborg:** Nach dem Stadtbesuch kann ein kurzes aufgedecktes Stück mitten in einer sonst grauen versteckten
  Straße zu sehen sein. Das ist nur optisch.
- **Kartenmods** (z. B. ProMods) werden nicht unterstützt.
- **Profile in der Steam Cloud** werden nicht gefunden.
- Die Karte wird aus den Spieldateien gelesen, ohne offizielle Beschreibung des Formats. Nach großen Spiel-Updates
  kann etwas nicht stimmen, bis Completionist angepasst ist. Bitte dann melden.
