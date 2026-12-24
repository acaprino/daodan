# Protect a saved copy of the project file with a password

- **Status:** Accepted
- **Date:** 2026-12-24

## Context

A `.daodan` is made to be passed on. Whoever has the file reads the map of the project, its history with the authors, the
commands and the names of the variables. The values a person gave are
[not in it](2026-12-24-keep-what-a-person-gives-in-one-file-their-password-opens.md). The owner's decision of 24 December
2026: ask the user whether to protect the `.daodan` with a password.

## Decision

- **Daodan asks as the copy is saved.** «Salva una copia del file di progetto…» has a switch, «Proteggi con una password»,
  off at first. The new password is written twice and has at least eight characters.
- **The whole copy is sealed.** Inside is the same SQLite file. The password seals it with the recipe of the vault, scrypt
  and Fernet (`daodan/core/sealing.py`, `project_file.copy`). The name still ends in `.daodan`.
- **The working file stays as it is.** The App writes `project.daodan` in the clear, and a copy saved without a password is
  the same as before.
- **A protected file waits for its password.** The App recognises it, asks in a window and leaves on the screen what was
  there until the file opens (`App.project_unlock`).
- **Nothing of it is written in the clear.** Daodan keeps the file sealed in its work folder, opens it in memory and seals
  each edit again. The sealed file is flushed to the disk before it replaces the old one, and the replacement waits for
  a program that holds the file open. The page keeps in the browser's storage nothing that names things of the project.
- **Daodan does not keep the password.** The key made from it stays in the memory of the App while the file is shown. The
  next time the App opens, it asks for the password again. The window then says that the file may hold the changes made
  since it was opened (`locked_file_edited`), and closes only with the password or with «Abbandona le modifiche».
- **A copy of a protected file is protected too.** It keeps the same password, unless the person writes another or turns
  the switch off.

**Example.** Ada saves a copy of the shop with a password and sends the file to Bob. Bob's App asks for the password, which
Ada gives by phone, and shows the map with its history. Someone else finds the file in a shared folder and, without the
password, reads nothing. On Ada's PC the shop is as before and opens without a password.

## Alternatives considered

- **A SQLite that encrypts a database in place**: SQLCipher ([`sqlcipher3`](https://pypi.org/project/sqlcipher3/)) or SQLite3
  Multiple Ciphers ([`apsw-sqlite3mc`](https://pypi.org/project/apsw-sqlite3mc/)). It is a second SQLite in the runtime, with
  connections and errors of its own beside those of `sqlite3`. The files are of a few MB, which `sqlite3` turns into bytes
  and back by itself, and `cryptography` is already in the runtime.
- **A password on the App's working file.** The sources, the analysis and the indexes stay readable beside it. The
  encryption of the disk covers them all.
- **Opening the file through a temporary one.** It leaves a copy in the clear on the disk.
- **The password of the vault.** This one is told to others, and would open the values too.

## Consequences

- The password protects the copy, not the project on the PC that saved it, nor another copy saved without one.
- Whoever has the file and the password has everything in it, and can save a copy without a password.
- Nobody can recover a lost password. The PC that saved the copy still has the project and can save another.
- Someone who takes the file can try passwords on it with no limit, as with the vault. A longer phrase is better.
- A protected file is a third larger than the project in it. The page sends at most 64 MiB, so a project over about 48 MB
  is opened from its path.
- Each edit seals the whole file again: about 15 ms for 5 MB, half a second for 64 MB.
- Other SQLite programs do not open a protected file, and a Daodan from before this decision says it is not a project file.

## Evidence

- [`tests/test_protected_copy.py`](../../tests/test_protected_copy.py): on the App's routes, a copy saved and opened again, the
  wrong password, an edit, a copy of the copy, what is on the disk
- [`tests/test_codebase_map_project_file.py`](../../tests/test_codebase_map_project_file.py): the file itself, damaged ones,
  two writers

## Related

- [Keep each repository's map and its history in one SQLite `.daodan` file, outside the checkout](2026-11-28-keep-each-repositorys-map-and-history-in-one-sqlite-daodan-file.md)
- [Keep what a person gives in one file their password opens](2026-12-24-keep-what-a-person-gives-in-one-file-their-password-opens.md)
- [Keep a person's approvals on their computer, and never rewrite an author in the `.daodan`](2026-12-12-keep-a-persons-approvals-on-their-computer-and-never-rewrite-an-author-in-the-daodan.md)
