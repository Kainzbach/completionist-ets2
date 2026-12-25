# FAQ

[← Back to the start page](../../README.md) · [Guide](guide.md) · 🇩🇪 [Deutsch](../de/faq.md)

**Safety and Windows**
- [Windows warns when starting](#windows-warning)
- [My antivirus reports a Trojan](#antivirus)
- [Is any data sent?](#data-sent)

**Revealing**
- [Why do grey bits stay right next to a revealed city?](#grey-bits)
- [A city looks odd after revealing](#city-odd)
- [A complete country shows 99.9 % in the game statistics](#99-percent)
- [Why don't some hidden roads count?](#hidden-single)
- [Why doesn't Vík in Iceland count as a city?](#vik)
- [Why does a garage count? Which capitals?](#garage)
- [What does “near Lyon” mean under “What's missing”?](#near-city)
- [Does it work without map DLCs?](#without-dlc)
- [ProMods and other map mods](#map-mods)
- [Is this cheating?](#cheating)

**When something doesn't work**
- [Nothing happens when I save](#nothing-happens)
- [I don't see the changes in the game](#not-visible)
- [Undo didn't change anything](#undo)
- [My profile isn't found (Steam Cloud)](#cloud)
- [“Binary format” warning](#binary)
- [“Couldn't write the save”](#not-written)
- [Known issues](#known)

---

<a id="windows-warning"></a><a id="windows-note"></a>
### Windows warns when starting

Windows doesn't know Completionist yet and asks once (“Windows protected your PC”). To continue: “More info” → “Run
anyway”.

Why? Windows SmartScreen doesn't know programs without a purchased code-signing certificate until they've been
downloaded often enough. That says nothing about whether a file is dangerous.

Want to be sure? Have the file checked by many scanners at once on [VirusTotal](https://www.virustotal.com/). In the
program, the **“Check on VirusTotal”** button opens the page for your file directly.

<a id="antivirus"></a>
### My antivirus reports a Trojan

That's a false positive. Programs written in Python and packed into an .exe with PyInstaller unfortunately trigger
some scanners again and again, usually with generic names like “Generic”, “ML” or “Heuristic”. What you can check
yourself:

- **VirusTotal:** usually only a few of about 70 scanners report anything, and only with generic detections.
- **Origin:** the source code is public. GitHub builds the release files automatically from exactly this source code,
  not the author on his PC. Every file has a GitHub build attestation
  (`gh attestation verify <file> -R Kainzbach/completionist-ets2`) and a SHA-256 checksum.
- **Reported:** we submit false positives to the vendors. If your scanner reports something, please tell us via
  **Report**.

**Best:** report the file to your antivirus vendor as a false positive yourself (almost every vendor has a form on
its website). After checking, they clear the file, for everyone.

**Only as a stopgap** until then: an **exception for the program file only**
`%LOCALAPPDATA%\Programs\Completionist\Completionist.exe` (or the `Completionist.exe` of the portable version). Don't
add exceptions for whole folders. `AppData` is hidden, so first enable “View → Show → Hidden items” in Explorer. An
exception applies to the file path: if the file were replaced later, the scanner would no longer check it. So remove
the exception once your scanner has cleared the file.

Don't want to trust the .exe at all? Completely fine: you can read the code and run the program from source
([CONTRIBUTING.md](../../CONTRIBUTING.md)).

<a id="data-sent"></a>
### Is any data sent?

No telemetry. The program only connects to GitHub: to download the unpacking tool (once, after asking) and to check
for updates (can be switched off). Like any download, GitHub sees your IP address and the program version. Links such
as Ko-fi, VirusTotal or the e-mail for reports are only opened when you click them. A report is only sent if you use
**Report** yourself.

<a id="grey-bits"></a><a id="faq-grey"></a>
### Why do grey bits stay right next to a revealed city?

That comes from the game's map data, not from a bug in Completionist. Every city in ETS2 has an invisible city area.
Completionist reveals exactly what's inside it: roads, junctions, squares and company sites. A piece just outside,
such as an access road at the edge of town or a motorway passing by, doesn't belong to the city for the game and
stays grey. It's revealed when you drive it or when the country is complete under your conditions.

Example from the video: in Sarajevo all 634 parts of the city are revealed; the grey bit at the bottom left lies
outside the city area.

<a id="city-odd"></a>
### A city looks odd after revealing

For example, an orange road reaches far out of town. Every city has one or more city areas. Completionist reveals all
roads and junctions touching one of them. If only the end of a long road piece reaches in, the whole piece is
revealed. Company sites belong to the city in their name, even if they're outside. Hidden roads are never revealed
by a city visit.

<a id="99-percent"></a>
### A complete country shows 99.9 % in the game statistics

The game and Completionist assign some pieces right at border crossings to different countries. That's why
Completionist also reveals a few road pieces just across the border when a country is complete. The neighbouring
country may therefore show a small 0.1 % before you've been there. If a country still stays below 100 %, please
report it.

<a id="hidden-single"></a>
### Why don't some hidden roads count even though the box is ticked?

The game data contains single hidden road pieces that aren't connected to any other road or junction at either end,
leftovers you can't drive on. If they counted, the country could never be complete. Completionist leaves them out;
when the country is complete they're revealed anyway.

<a id="vik"></a>
### Why doesn't Vík in Iceland count as a city?

Some places are in the game data, but their city area is marked as hidden. The game shows no name there and never
counts them as visited (that's why SCS speaks of 14 cities in Iceland). Completionist leaves such places out.

<a id="garage"></a>
### Why does a garage count? Which capitals?

A large garage in the capital is a real goal in the game: it costs money and time. If you don't want it, switch the
condition off. Only the large (fully upgraded) garage counts. Capitals: Tirana, Vienna, Brussels, Sarajevo, Sofia,
Prague, Copenhagen, Berlin, Tallinn, Helsinki, Paris, Athens, London, Reykjavík, Rome, Pristina, Zagreb, Riga,
Vilnius, Luxembourg, Podgorica, Amsterdam, Skopje, Oslo, Warsaw, Lisbon, Bucharest, Stockholm, Bern, Belgrade,
Bratislava, Ljubljana, Madrid and Budapest. For Turkey (Ankara) and Russia (Moscow) the garage doesn't apply, because
these cities aren't in the game.

<a id="near-city"></a>
### What does “near Lyon” mean under “What's missing”?

Lyon is the nearest city in the same country. Hidden roads, viewpoints, dealers and agencies are assigned to a city
like that so you can find them. If something is in the middle of nowhere, the city can be 30 or 50 km away.

<a id="without-dlc"></a>
### Does it work without map DLCs?

Yes. Only the cities that exist for you count. Countries that are partly in the base game (e.g. France, Italy,
Poland) become complete once you've done their base-game cities. If you buy the DLC later, new cities are added and
the new part stays grey until you've earned it.

<a id="map-mods"></a>
### ProMods and other map mods

Not supported, only the original map and the official map DLCs. The program warns if a map mod is active.

<a id="cheating"></a>
### Is this cheating?

You decide. Completionist only reveals what you've earned under your own rules. With the “hidden roads” condition
it's even stricter than the game: ETS2 doesn't count these roads at all, Completionist makes you drive them.

<a id="nothing-happens"></a>
### Nothing happens when I save

Does the save's name start with “Completionist” (or the prefix from the settings)? Quicksaves don't count. Is
Completionist running (green dot) and is watching not paused?

<a id="not-visible"></a>
### I don't see the changes in the game

Load the save again in the game (Save & Load → Load).

<a id="undo"></a>
### Undo didn't change anything

First go to the main menu in the game without saving, then load the save. If you load straight from the drive or save
first, the old state stays. If the save slot no longer exists, the program tells you that nothing was restored.

<a id="cloud"></a>
### My profile isn't found (Steam Cloud)

It's probably in the Steam Cloud, which isn't supported yet; the assistant lists such profiles. To make it local: in
the game Profile → Edit profile → untick “Use Steam Cloud”; in Steam right-click ETS2 → Properties → turn off Steam
Cloud.

<a id="binary"></a>
### “Binary format” warning

Quit the game, open `Documents\Euro Truck Simulator 2\config.cfg` in Notepad, set the line `uset g_save_format` to
`"2"`, save, and save once more in the game.

<a id="not-written"></a>
### “Couldn't write the save”

Another program (usually an antivirus or a cloud folder) had the file locked at that moment. Nothing was changed and
no extra backup was made. Completionist tries again the next time you save. If the message keeps coming, read
[antivirus](#antivirus) and please report it.

<a id="known"></a>
### Known issues

- **Gothenburg:** after visiting the city, a short revealed piece may show in the middle of an otherwise grey hidden
  road. It's only visual.
- **Map mods** (e.g. ProMods) are not supported.
- **Steam Cloud profiles** are not found.
- The map is read from the game files without an official description of the format. After big game updates
  something may be off until Completionist is adapted. Please report it then.
