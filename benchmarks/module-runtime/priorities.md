# Priorities of the full run

Source: run `48579102463` at `117b77a4` (10 December 2026), 234 projects measured, 51 with a ready app. The original
ranking (30 classes, P0 to P2) was not saved; this one was rebuilt on 11 December from the run's JSON, counting for
each gap the projects that show it and those where it is the first obstacle in the order preparation, build, test,
start. Between the run and `develop` there are 86 commits: each class says whether a later commit already corrects
it. The figures are measured again with a full run at `develop`.

## Corrected after the run

| Class | Projects | Commit |
| --- | --- | --- |
| Files left out of the copy for their name (`secrets.rs`, `credentials.ts`, `*.pem`, `.npmrc`) | 65 | `89a0a521` |
| Xvfb not installed for Electron apps: the Ubuntu archives were closed | 7 | `75cca8d0` |
| mise without execute permission (Java), Node `24.x` against `node@24`, the proxy in npm, yarn and turbo scripts | | `266e7026` |
| Citations of the model's commands, gateway down | 91 / 77 | `d610d02d` |
| A start held by a test, with no gap | 18 | `13fbb8ac` |
| System libraries of a Python desktop start | 1 | `6e421450` |
| An image built from a Dockerfile no one builds, in a context that lacks a `COPY` source (P1 no. 1) | 25 (40 builds) | `c41ef009` |

## P1, open, in working order

| # | Class | Projects | Side | Official source to use |
| --- | --- | --- | --- | --- |
| 2 | System packages of a build (`gpg-error.pc`, `dbus-1.pc`, `webkit2gtk-4.1.pc`): a Rust or Tauri build stops at pkg-config | 10 | Daodan | The same Ubuntu `Contents` indexes as the library table: the `.pc` file gives the `-dev` package. |
| 3 | Hosts refused at port 80: DigiCert and Symantec CRL and OCSP (NuGet signatures), Ubuntu archives in Node runs | 31 | to verify | |
| 4 | Toolchain: two versions of one tool in one run (Go `1.19.3` against `1.25.0`), an image tag read as a version (`go alpine`) | 9 + 3 | Daodan | `go.mod` (`go`, `toolchain`) as Go reads it; mise. |
| 5 | A workspace member not installed («no workspace above names this folder») | 8 | Daodan | The workspace's manager (pnpm, yarn, npm). |
| 6 | Port: an image without `EXPOSE`, a start without a declared port | 15 + 15 | to verify | |
| 7 | Command-line and TUI programs started as servers: they exit with 0 or ask for a terminal (`fd`, `glow`, `gum`, `yazi`, ratatui's examples) | 11 | Daodan | (decision rule to write first) |
| 8 | Declared tests not resolved, tests that need the image's runner | 13 + 11 | to verify | |
| 9 | `bun` without an exact version in the pre-map | 5 | Daodan | mise, the version of `packageManager`. |

## P2: the project's or the platform's

- No start (33): libraries (`chalk`, `express`, `gin`, `requests`), macOS, iOS, Android or Windows apps. Correct.
- The project's own failing tests (25 as the first obstacle), broken or stale lockfiles (`--frozen-lockfile`,
  `--locked`), warnings treated as errors (NuGet `NU1902`), Windows apps on Linux (`NETSDK1100`).
- Model errors (112 projects): provider timeout (42), connection failed (28), output limit (27). With
  `openrouter-sonnet` they do not appear (runs `48852140626`, `48853784847`).
