# Guide

[← Back to the start page](../../README.md) · [FAQ](faq.md) · 🇩🇪 [Deutsch](../de/anleitung.md)

- [Requirements](#requirements)
- [Download and install](#install)
- [Setup (assistant)](#setup)
- [Daily use](#use)
- [Undo and backups](#backups)
- [Settings](#settings)
- [Updates](#updates)
- [Where is the data?](#data)
- [Report (bug, wish, question)](#report)
- [Uninstalling](#uninstall)

<a id="requirements"></a>
## Requirements

- Windows 10 or 11
- Euro Truck Simulator 2 (Steam), tested with version 1.62
- a **local** profile (Steam Cloud profiles aren't supported yet, see [FAQ](faq.md#cloud))
- saves in text format (`g_save_format "2"`). With the binary format the program tells you how to switch
  ([FAQ](faq.md#binary)).
- about 3 GB of free space during setup, about 5 MB afterwards

<a id="install"></a>
## Download and install

[Releases](https://github.com/Kainzbach/completionist-ets2/releases/latest) offers two ways; the program inside is
the same:

| | With installer | Without installer |
|---|---|---|
| File | `Completionist-Setup-x.y.z.exe` | `Completionist-x.y.z-portable.zip` |
| How | run it and click through | unpack anywhere, then run `Completionist.exe` |
| Start menu | yes | no |
| Updates | “Update now” in the program | notice in the program, download the new ZIP yourself |
| Remove | Windows → Apps → Uninstall | delete the folder |

No admin rights needed. The installer installs for you only, to `%LOCALAPPDATA%\Programs\Completionist`. Settings
and backups are stored in the same place for both, so you can switch at any time.

GitHub adds “Source code (zip)” and “Source code (tar.gz)” to every release. That's only the source code; you don't
need it to play.

Every file on the release page has a **SHA-256 checksum** (check in PowerShell with `Get-FileHash .\<file>`) and a
GitHub **build attestation** proving GitHub built it from exactly this source code
(`gh attestation verify <file> -R Kainzbach/completionist-ets2`). Windows or your antivirus warns?
See the [FAQ](faq.md#windows-warning).

<a id="setup"></a>
## Setup (assistant)

On the first start an assistant walks you through nine short steps:

1. **Language:** German or English.
2. **What is Completionist for?** A short explanation. Later always available via the **?** button.
3. **Game folder:** found automatically through Steam. If not: Steam → Library → right-click ETS2 → Manage →
   “Browse local files”. Note: this is *not* the profile folder in “Documents”.
4. **Profiles:** shows all local profiles. You don't have to pick one, all are watched. Profiles in the Steam Cloud
   are listed with instructions to make them local.
5. **Unpacking tool:** the free [SCS Extractor](https://github.com/sk-zk/Extractor) is downloaded from its official
   GitHub page after you agree, and verified by its checksum. You can also choose your own `extractor.exe`; it is
   only used as long as it stays unchanged.
6. **Read the map:** takes a few minutes. The unpacked data is deleted afterwards.
7. **Autostart:** should Completionist start with Windows? Without it, open it yourself before playing.
8. **Create the save:** in the game Esc → Save & Load → Save → New save → name `Completionist`. The assistant shows
   in advance how many cities and countries would be revealed right away. If your last save can't be read (e.g.
   binary format), you can only continue after confirming.
9. **Done.**

<a id="use"></a>
## Daily use

| Before | After (drove through Eindhoven once) |
|---|---|
| ![Eindhoven before](../bilder/eindhoven_vorher.png) | ![Eindhoven after](../bilder/eindhoven_nachher.png) |

| Iceland complete | Hungary complete, neighbours not yet |
|---|---|
| ![Iceland](../bilder/island.png) | ![Hungary](../bilder/ungarn.png) |

![Overview](../bilder/uebersicht.png)

A whole trip, route planned, driven, saved:

![Planned route Southampton – London – Dover – Calais](../bilder/kanal_route.png)
![Last check after the trip](../bilder/letzte_pruefung.png)

- **Play** starts ETS2 through Steam. Watching runs automatically (green dot).
- Save in the game into your Completionist save. Completionist checks it right away and reveals what you've earned.
  **Then load the save again in the game** to see the changes.
- **Last check** shows what's new, coloured by type: city revealed, country complete, new city visited, video,
  question mark, trophy, hidden road, garage, nothing new, warning.
- **Countries** shows the state per country and condition, e.g. “7/8 · 87.50 %”. **Total** is the average of all
  enabled conditions. Click a heading to sort (again to reverse); with the keyboard use Tab and Enter.
- **What's missing** lists per country the missing cities, trophies, videos, dealers and agencies (with city) and the
  hidden roads, grouped by the nearest city.

  ![What's missing](../bilder/was_fehlt.png)

- **History** (expandable) shows every reveal with an **Undo** button.
- **Log** shows the technical details of the last 30 days.
- Several saves like “Completionist A” and “Completionist 2” are all recognised and handled separately; a selector
  appears at the top.
- Closing the window keeps Completionist running in the notification area. Quit via the icon. While the map is being
  read or an update is downloading, it stays open.

<a id="backups"></a>
## Undo and backups

Before every change Completionist makes a backup: the last 20 per save, plus the very first one for good (the state
before Completionist changed the save for the first time). If the save hasn't changed since the last backup, no
extra copy is made.

The **Undo** list shows what each backup contains (e.g. “65 cities · 32 photos · 1 country complete”, counted under
the rules at that time) and what happened next. The current state is backed up before restoring. Then go to the main
menu in the game **without saving** and load the save.

Important: on the next save Completionist reveals again what the rules allow. That's why the program asks after
restoring whether to pause watching.

<a id="settings"></a>
## Settings

Each section can be expanded and collapsed (also with Tab and Enter):

- **Language:** German or English.
- **A country counts as complete when …:** the conditions, each can be switched off. If all are off, every country
  is revealed as soon as you've visited one of its cities; the program warns first. Revealed stays revealed; only
  “Undo” goes back. The conditions apply to **all** Completionist saves in all profiles.
- **Game and saves:** name prefix of the saves (default “Completionist”, change it with **Apply**), game folder, when
  the map was read, which map DLCs are included, **Read map again** (also happens automatically after a game update
  or a new DLC).
- **Appearance:** light or dark, accent colour, bar colour, flag colours in the country table, category colours.
- **Program:** autostart, update check, sound for new cities and complete
  countries, show or hide the “Support” button, version and **What's new**.
- **Data:** open the data folder, delete everything.

Only what's active in your save counts. “Heart of Russia” never counts.

![Settings](../bilder/einstellungen.png)
![Appearance](../bilder/darstellung.png)

<a id="updates"></a>
## Updates

Completionist asks GitHub for a new version at start and then once a day (can be switched off). **Update now** downloads the installer and checks its checksum.
Completionist then closes, updates and starts again. Your settings are kept. The installer's log ends up as
`setup-log.txt` in the data folder under `updates\`.

The portable version shows a notice with a link instead: download the new ZIP, unpack, replace the old folder.

If an older version has a known bug that can damage saves, a red bar appears at the top. Until you update,
Completionist then doesn't change any saves; viewing, undo and backups keep working. Without internet or with the
update check switched off nothing is blocked.

If a new version needs the map to be read again, that happens once by itself after the update. If a DLC file
appears that wasn't there when the map was read and that Completionist doesn't know (such as a new map DLC), it shows
a hint once. Hints about active mods also appear only once per save, unless a known map mod like ProMods is active.

<a id="data"></a>
## Where is the data?

Everything is in `%LOCALAPPDATA%\Completionist\`:

| File / folder | Contents |
|---|---|
| `einstellungen.json` | your settings |
| `index\karten_index.gz` | the map summary (only on your PC) |
| `diagnose_karte.txt` | what was skipped or assigned differently while reading the map |
| `werkzeug\` | SCS Extractor with licence and origin (`QUELLE.txt`) |
| `updates\` | the most recently downloaded installers and `setup-log.txt` |
| `sicherungen\` | the backups per save |
| `protokolle\` | one log per day, kept for 30 days |
| `berichte\` | the ZIP files you created with **Report** |
| `temp\` | only while reading the map, deleted afterwards |
| `verlauf.json`, `zustand.json`, `letzter_stand.json` | history, what was already checked, last known state |
| `instanz.ausweis` | random value so only your own Completionist starts can take over from the running one |

Backups are deliberately **not** in the game folder, so the game doesn't list them as saves.

<a id="report"></a>
## Report (bug, wish, question)

**Report** button at the top right: choose **Bug**, **Wish**, **Help / question** or **Other** and describe it
briefly. Completionist creates a ZIP with the logs of the last 7 days, settings, system details and the map
diagnosis. Windows user and profile names are anonymised in it.

You can also include your **save**; that helps a lot with bugs. The box is never ticked in advance: the save is
included unchanged together with its **two latest backups** and contains, among other things, your profile and
company name.

- **By e-mail** to **completionist@kainzbach.com**, no account needed. The program pre-fills subject and text and
  shows everything to copy; you attach the ZIP.
- **On GitHub**, with a GitHub account. **Reports there are public.** If you want to include your save there, the
  program asks explicitly first.

<a id="uninstall"></a>
## Uninstalling

Windows Settings → Apps → “Completionist für ETS2” → Uninstall. You'll be asked whether to delete your
Completionist data too. Autostart is always removed. Your saves stay as they are.

In the program: Settings → **Delete everything …**, then “Delete data only” or “Delete data and program”. Nothing in
Euro Truck Simulator 2 is deleted.
