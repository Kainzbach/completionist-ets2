# Contributing to Completionist for ETS2

Thanks for wanting to help! This is a small hobby project, so please keep changes small and focused.

## Language

- **Code, comments and commit messages are in German.** Variable and function names stay German
  (`staedte`, `aufdecken`, `Sicherungen` …). Please follow that, even if you write the rest in English.
- **Issues and pull requests** may be written in German or English.
- **Every text the user sees** must exist in both languages: add it to `texte/texte.py` as
  `"key": ("Deutsch", "English")` and use it with `tr("key")`. A test checks that nothing is missing.

## Getting started (running from source)

1. Install Python 3.12 (Windows is the target; the logic and tests also run on Linux).
2. `pip install -r requirements.txt`
3. Run the program: `python completionist.py`
4. Run the tests: `python -m unittest discover -s tests -v`

The installer is built by GitHub Actions (`.github/workflows/bauen.yml`) on every push that changes code (pushes
that only touch `docs/` or `*.md` files don't build). You don't need PyInstaller or Inno Setup locally.

## Build and dependencies

- `requirements.txt` / `requirements-bau.txt`: pinned versions for running and building.
- `requirements-lock.txt`: the same packages plus all their dependencies, each with the SHA-256 of the Windows
  wheel. The build installs only from this file (`pip install --require-hashes`), so a changed package on PyPI
  stops the build instead of slipping in. **After changing a version** in the two files above, regenerate it:
  `pip download --dest w --platform win_amd64 --python-version 3.12 --only-binary=:all: -r requirements.txt
  -r requirements-bau.txt`, add `pefile` and `pywin32-ctypes` the same way with `--no-deps` (Windows-only
  dependencies of PyInstaller that `pip download` skips on other systems), drop `python-xlib` (Linux only), and write
  one `name==version --hash=sha256:…` line per wheel.
- GitHub Actions are pinned to commit SHAs (the comment shows the version). Update SHA and comment together.
- `bau/lizenzen_sammeln.py` writes `THIRD-PARTY-NOTICES.txt` into the program folder during the build; the build
  fails if a licence text is missing.
- Releases: push a tag `vX.Y.Z`. The build attestation is created before the release; if it fails, there is no
  release.

## Minimum version (known bugs in old versions)

If an old version has a bug that can damage saves, put an invisible line into the text of the new release:
`<!-- mindestversion: 0.3.1 -->`. Versions older than that (from 0.3.0 on) then show a red bar and stop changing
saves until they're updated; viewing, undo and backups keep working. Without internet or with the update check
switched off nothing is blocked. Use it only for real data risks, not for every update. A minimum version only
counts once a finished (non-pre-release) release with that version or newer exists, so a typo can't lock
everyone out.

## Before every release

Work through `TESTLISTE.md`, including the section on failure cases and the **update test with a probe build**
(the update path changes rarely, but when it breaks, users are stuck on the old version).

## Code layout

| Folder | What lives there |
|---|---|
| `spiel/` | reading game files: saves, map files (`*.base`), definitions, language files, DLC names |
| `kern/` | the core: rules ("country complete"), building the map index, revealing, watching saves, backups |
| `system/` | helpers: paths, settings, log, finding the game, Extractor download, updates, autostart, problem report |
| `oberflaeche/` | the Tkinter window: `app.py` ties it together, one file per tab, setup assistant, dialogs |
| `texte/` | all German/English texts and the "What's new" list |
| `tests/` | tests with a tiny self-made map – no SCS game data |
| `bau/` | build helpers (third-party licence notices) |
| `docs/` | guide and FAQ in German (`de/`) and English (`en/`), images |

Dependencies point one way: `oberflaeche` → `kern` → `spiel`, and everyone may use `system`. Code in `spiel/`
and `kern/` must never import Tkinter, so it stays testable without a window.

## Rules that must not be broken

- **Only saves whose name starts with the configured prefix** (default "Completionist") are ever written.
- **Always back up before writing**, and never write a result that is shorter or incomplete (see
  `kern/waechter.py`).
- **Never modify the game folder** (Steam, app 227300) or anything outside the user's profile saves and the
  program's own data folder.
- **No game data in the repository.** Extracted SCS map or definition files (and those of map mods) must not be
  committed or attached to issues. Tests build their own tiny map (`tests/test_logik.py`, `baue_testwelt`).
- **No telemetry.** The only network access is GitHub (Extractor download, update check), and only to GitHub
  hosts (`system/netz.py`).
- **Never write a file in place.** Use `atomar_schreiben` (`system/pfade.py`): temp file, fsync, replace.
- **Personal data stays opt-in.** The save is never attached to a report by default.

## Pull requests

- One topic per pull request; describe what changes for the player.
- Add or update a test when you fix a bug in `spiel/` or `kern/`.
- `python -m pyflakes spiel kern system oberflaeche texte tests bau` should report nothing.
- Every bug fix gets a test that fails without the fix (failure cases too, not only the happy path).
- Add a line to `CHANGELOG.md`; if players notice the change, also to `texte/neuigkeiten.py`.
- If you used AI tools, that's fine – just say so in the pull request and make sure you understand and tested
  the change.

## Licence

By contributing you agree that your contribution is licensed under the GNU GPL v3.0 or later, like the rest of the
project.
