# Änderungen / Changelog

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
