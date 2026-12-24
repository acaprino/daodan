# Ask in the conversation for what a start needs, and give the answer to no model

- **Status:** Accepted
- **Date:** 2026-12-24

## Context

A start can lack something only the person has. LLDAP stops and names `LLDAP_JWT_SECRET`; another program shows a login
and nothing behind it is explored. Daodan wrote a gap, and the person had to read the log, find «Aggiungi variabile» and
run the analysis again. The App already had a conversation between the person and the exploration, which no analysis
used. The owner's words of 24 December 2026: Daodan asks there for every variable and every login it needs, there is no
second chat, and no model sees what the person answers.

## Decision

`daodan/core/dynamic/start_dialogue.py` asks between two runs of the starts, never while a container waits, and runs
again the starts that got an answer.

### What is asked

1. **Before the first run,** each variable known to be missing: one the person said they would write and did not, and one
   the manifests of the start leave to the person.
2. **After a start that stopped,** the variables the end of its output names. A word counts when the folder's sources of
   variables have it, or when it has the usual form of a name (`SHOP_JWT_SECRET`) and the project's source files hold it.
   With more than one the person picks which to give, or ends.
3. **After an exploration that met a login,** the user and the password. A wrong pair is asked once more.

There are at most five more runs. What the person refuses is not asked again in that analysis, and a question nobody
answers is the last. Which names are asked is decided on names alone, in the same way for every project.

**Example.** The shop's API stops and writes `set SHOP_JWT_SECRET first`. In the conversation Daodan says that the API
stopped, shows those words and asks the value of `SHOP_JWT_SECRET`. The person types it and the API starts again with it.
Had the API written only `missing configuration`, Daodan would ask nothing: the person adds the variable in the list of
commands.

### Who sees an answer

- Every value is typed in a field that hides it, the user of a login included.
- While it waits, the answer is sealed for the process that asked: only that process has the key. The conversation keeps
  that an answer was given, and not the answer.
- It goes to [the vault](2026-12-24-keep-what-a-person-gives-in-one-file-their-password-opens.md) and to the container
  of the start. Prompts, gaps, records and reports carry the name of the variable alone, and what the run prints is
  [masked](2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md) as for every
  private value. The user of a login alone stays readable where the project's own files have the same word: with `admin`
  masked, the shop's `/admin` pages would go from the map. No model writes these questions or reads the conversation.
- It reaches the engine in a file that only the engine's system sees, in its memory, for as long as it creates the
  container. The words of a command line could be read by every program of the computer.

What a program does with a value it received is the program's. If its own page shows the password, Daodan does not
hide it.

### The login

The browser's driver types the user and the password, and only in a form that asks for one password and does not set a
new one. The user goes in the field the page marks with `autocomplete="username"`, or in the only text field. A login of
the HTTP protocol is answered on the app's own address. The started program gets neither value in its environment.

The page of the login is first seen as a visitor sees it. The pages that had sent to it are then opened again with the
session that follows the login, and the rest of the exploration goes on from there.

**Example.** The shop sends `/orders` to `/login`. The person gives a test account. Daodan presses «Entra» once, opens
`/orders` again and presses what it finds there. The map gains the orders page and its calls. If the page is still a
login, Daodan says that it did not get in and asks once more.

## Alternatives considered

- **A model that reads the log and says what is missing.** The names are found without one, and the questions must work
  where no engine is configured.
- **A question while the container waits.** Variables and sessions must exist before the process starts, and a waiting
  container holds the memory of the run.
- **A model that types the login.** It would have to receive the values, or a new verb to name them. It adds nothing to a
  form the page already describes.
- **Values from sample `.env` files, or an account registered by Daodan.** The first are placeholders. The second fills
  arbitrary forms, needs confirmation messages and writes in the app's database.
- **A list of the words that programs use for a missing variable.** It would hold for the programs it was written on.

## Consequences

- A program that does not name the variable, or names it in lower case only, gets no question.
- A login of two pages is not passed, nor one whose session is kept only in `sessionStorage`, in IndexedDB or in memory,
  nor one in the window of an Electron or Tauri app. The gap `login_not_passed` stays.
- The exploration presses what it finds behind the login, so the question asks for a test account.
- An answer of the conversation is one line of 2,000 characters at most. A value of several lines is written in no field of
  the App: a file of the start, where its manifests name one, takes it.
- A value of several lines or of 64 KiB and more still goes in the words of the engine's command line: Docker's
  environment file has no form for it.
- MCP and the command line ask nothing, and the gap stays.

## Evidence

- [`tests/test_start_dialogue.py`](../../tests/test_start_dialogue.py), [`tests/test_ui_arrival.py`](../../tests/test_ui_arrival.py)
  (the login, in a real browser) and [`tests/test_app_dialogue.py`](../../tests/test_app_dialogue.py)
- LLDAP and Bank of Anthos, two programs that name the variable they miss:
  [module runtime](../../benchmarks/module-runtime/README.md), [start recipe](../../benchmarks/start-recipe/README.md)

## Related

- [Keep what a person gives in one file their password opens](2026-12-24-keep-what-a-person-gives-in-one-file-their-password-opens.md)
- [Reuse the session the project's own tests create before asking for a login](2026-11-29-reuse-the-session-the-projects-tests-create-before-asking-for-a-login.md)
- [Detect login walls from standard signals, without a model or word lists](2026-11-30-detect-login-walls-from-standard-signals-without-a-model.md)
- [Build a start recipe before every start](2026-12-23-build-a-start-recipe-before-every-start-and-record-its-prediction.md)
