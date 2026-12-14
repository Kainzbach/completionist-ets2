# Security / Sicherheit

## Reporting a vulnerability

Please **don't** open a public issue for security problems. Send an e-mail to **completionist@kainzbach.com**
with the subject `Security` and describe what you found and how to reproduce it. You'll get an answer as soon as
possible; this is a hobby project, so please allow a few days.

Interesting are, for example: ways to make Completionist write files outside its own data folder or outside saves
whose name starts with the configured prefix, to run code through files it reads, to tamper with updates, or to
leak personal data in reports.

## Schwachstelle melden

Bitte **kein** öffentliches Issue für Sicherheitsprobleme. Schreib eine E-Mail an **completionist@kainzbach.com**
mit dem Betreff `Security` und beschreib, was du gefunden hast und wie man es nachstellt. Du bekommst so bald wie
möglich eine Antwort; es ist ein Hobby-Projekt, gib mir bitte ein paar Tage.

## What Completionist does to stay safe

- Writes only saves whose name starts with the configured prefix, always with a backup first and atomically
  (temporary file, flush to disk, replace).
- Connects only to GitHub hosts, over HTTPS, with size limits. Updates are only installed if their SHA-256
  checksum matches; the SCS Extractor is pinned to a fixed version and checksum.
- Loads its map summary with a restricted loader that only accepts plain data.
- Release files are built by GitHub Actions from this repository, with pinned actions, hash-checked dependencies
  and a GitHub build attestation for every file.
- Known limitation: the program is not code-signed yet, so Windows SmartScreen warns on first start, and a takeover
  of the maintainer's GitHub account could publish a malicious release.
