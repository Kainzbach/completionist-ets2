# Contributing to Completionist for ETS2

Thanks for wanting to help! This is a small hobby project, so please keep changes small and focused.

## Language

- **Code, comments and commit messages are in German.** Variable and function names stay German
  (`staedte`, `aufdecken`, `Sicherungen` …). Please follow that, even if you write the rest in English.
- **Issues and pull requests** may be written in German or English.
- **Every text the user sees** must exist in both languages: add it to `texte/texte.py` as
  `"key": ("Deutsch", "English")` and use it with `tr("key")`. A test checks that nothing is missing.

## Getting started

1. Install Python 3.12 (Windows is the target; the logic and tests also run on Linux).
2. `pip install -r requirements.txt`
3. Run the program: `python completionist.py`
4. Run the tests: `python -m unittest discover -s tests -v`

The installer is built by GitHub Actions (`.github/workflows/bauen.yml`) on every push. You don't need
PyInstaller or Inno Setup locally.

## Code layout

| Folder | What lives there |
|---|---|
| `spiel/` | reading game files: saves, map files (`*.base`), definitions, language files, DLC names |
| `kern/` | the core: rules ("country complete"), building the map index, revealing, watching saves, backups |
| `system/` | helpers: paths, settings, log, finding the game, Extractor download, updates, autostart, problem report |
| `oberflaeche/` | the Tkinter window: `app.py` ties it together, one file per tab, setup assistant, dialogs |
| `texte/` | all German/English texts and the "What's new" list |
| `tests/` | tests with a tiny self-made map – no SCS game data |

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
- **No telemetry.** The only network access is GitHub (Extractor download, update check).

## Pull requests

- One topic per pull request; describe what changes for the player.
- Add or update a test when you fix a bug in `spiel/` or `kern/`.
- `python -m pyflakes spiel kern system oberflaeche texte tests` should report nothing.
- Add a line to `CHANGELOG.md`; if players notice the change, also to `texte/neuigkeiten.py`.
- If you used AI tools, that's fine – just say so in the pull request and make sure you understand and tested
  the change.

## Licence

By contributing you agree that your contribution is licensed under the GNU GPL v3.0 or later, like the rest of the
project.
