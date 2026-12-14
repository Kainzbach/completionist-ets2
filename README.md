# Completionist for ETS2

**Your Euro Truck Simulator 2 map to 100 %, earned the honest way.** Visit a city and it's revealed. Finish a
country by your own rules and the whole country is revealed.

🇬🇧 English · 🇩🇪 [Deutsch](README.de.md)

## **[⬇ Download (Windows, free)](../../releases/latest)**

<a id="english"></a>
[![Completionist video: map before, Completionist, map after](https://img.youtube.com/vi/GRHKj3m-Lyg/maxresdefault.jpg)](https://youtu.be/GRHKj3m-Lyg)

![Before and after: Croatia from 12 % to 25 %, Bosnia added, new cities, trophies and hidden roads](docs/bilder/forum_vergleich.png)

> [!NOTE]
> **Early Access, testers wanted.** Completionist works and is still being developed. So far it has been tested on
> one PC with ETS2 1.62. If something looks wrong or a country stays below 100 %, please use **Report** in the
> program.

## Get started in 3 steps

1. **Install.** Run `Completionist-Setup-x.y.z.exe` (no admin rights needed) or unpack the portable ZIP.
   Windows may warn once because the program is new: “More info” → “Run anyway” ([why?](docs/en/faq.md#windows-warning)).
2. **Click through the assistant.** It finds the game, reads the map once (a few minutes) and asks a few
   questions.
3. **Create a new save in the game whose name starts with `Completionist`** and drive with that one. Whenever you
   save, Completionist reveals what you've earned. Load the save again to see it.

**Your other saves are never touched.** Only saves whose name starts with “Completionist” are changed.

## What counts

- **City visited → city revealed:** everything the game's map data counts as part of the city (roads, junctions,
  squares, company sites). Hidden roads are not.
- **Country finished → country revealed.** You choose what “finished” means: all cities, trophies (photo album),
  viewpoints (videos), question marks (dealers and agencies), a large garage in the capital, and optionally every
  hidden road. Each condition can be switched off.
- Works with the base map and the official map DLCs, all 36 countries including Iceland. **Not with ProMods or other
  map mods.**
- Revealing can unlock the Steam achievements “I am a GPS” and “Pathfinder”, not the city achievements.

<a id="windows-note"></a><a id="windows-hinweis"></a><a id="faq-grey"></a><a id="faq-grau"></a>

## Is it safe?

- **A backup before every change.** Undo with one click. The very first state of each save is kept for good.
- **Not a mod:** no mod manager, no game files changed, nothing in the Steam folder.
- **Open source** (GPL-3.0). The release files are built by GitHub from exactly this source code, with a SHA-256
  checksum and a GitHub build attestation for every file.
- **No telemetry.** The program only talks to GitHub (map tool download, update check); GitHub sees your IP address
  and the program version, as with any download.
- Antivirus warning or “Trojan”? → [FAQ](docs/en/faq.md#antivirus). Grey bits next to a revealed city? →
  [FAQ](docs/en/faq.md#grey-bits).

## More

- 📖 [Guide](docs/en/guide.md): setup, daily use, settings, backups, updates, data folder, uninstalling
- ❓ [FAQ](docs/en/faq.md)
- 🐞 Bugs and wishes: **Report** in the program, or [on GitHub](../../issues/new?template=fehler.yml)
- 🔒 [Security](SECURITY.md) · 🛠 [Contributing and running from source](CONTRIBUTING.md) ·
  📜 [Changes](CHANGELOG.md)
- ♥ Completionist is free and stays free. If you like it: [buy me a coffee on Ko-fi](https://ko-fi.com/kainzbach)

Built with a lot of help from AI (Claude by Anthropic): the idea, the rules and the testing in the game are mine, a
large part of the code was written by AI and checked by me.

Licence: GPL-3.0-or-later. Uses [SCS Extractor](https://github.com/sk-zk/Extractor) by sk-zk (GPL-2.0, downloaded
during setup, not bundled). Third-party licences ship with the program (`THIRD-PARTY-NOTICES.txt`). Map data
extracted from the game stays on your PC.

<sub>Hobby project, not affiliated with SCS Software. “Euro Truck Simulator 2” is a trademark of SCS Software.</sub>
