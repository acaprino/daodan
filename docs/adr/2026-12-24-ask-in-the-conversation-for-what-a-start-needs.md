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
   the manifests of the start mark as a secret and offer no value for. A name that only a cluster gives (a pod's address)
   is never asked, and neither are the two names of the login.
2. **After a start that stopped,** the variables its output names: those of the lines the gap keeps and those above them
   (a stack trace ends an output). Daodan reads the names on its own side, after the mask, in the start's log or in the
   last 200 lines of an image's log, and keeps the last 50. A word counts when the folder's sources of variables have it,
   or when it has the usual form of a name (`SHOP_JWT_SECRET`) and the project's source files hold it. With more than
   one the person picks which to give, or ends.
3. **After an exploration that met a login,** the user and the password, under the conditions of [the login](#the-login).

There are at most five more runs. What the person refuses is not asked again in that analysis, and a question nobody
answers is the last. Which names are asked is decided on names alone, in the same way for every project.

The values the vault already holds for a start reach it without a question, also for who never saved a choice of what
to run. A closed vault is asked its password before a value it may hold. A run after an answer that does not explore
a start keeps what the run before had explored of it.

An image that runs beside a CI step is asked nothing: the run would refuse it the private values whole. The conversation
names the step once, and the person can turn it off in the list of commands.

**Example.** The shop's API stops and writes `set SHOP_JWT_SECRET first`. In the conversation Daodan says that the API
stopped and shows those words as a message of their own. It then asks the value of `SHOP_JWT_SECRET`. The person types
it and the API starts again with it. Had the API written only `missing configuration`, Daodan would ask nothing: the
person adds the variable in the list of commands.

### Who sees an answer

- Every value is typed in a field that hides it, the user of a login included. While a secret is asked, the App refuses
  a free message in the conversation, which would keep it readable. A paste of several lines is refused by the field,
  which names the files of the start.
- While it waits, the answer is sealed for the process that asked: only that process has the key. The conversation keeps
  that an answer was given, and not the answer.
- It goes to [the vault](2026-12-24-keep-what-a-person-gives-in-one-file-their-password-opens.md) and to the container
  of the start. Prompts, gaps, records and reports carry the name of the variable alone, and what the run prints is
  [masked](2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md) as for every
  private value. The user of a login alone stays readable where the project's files or file names hold those letters,
  also inside a longer word (`ada` in `metadata`): the mask replaces inside words, and with `admin` masked the shop's
  `/admin` pages would go from the map. No model writes these questions or reads the conversation.
- It reaches the engine in a file that only the engine's system sees, in its memory, for as long as it creates the
  container. The words of a command line could be read by every program of the computer.

A request of an analysis that is over is ended by the App, so no answer is taken for a process that is gone.

What a program does with a value it received is the program's. If its own page shows the password, Daodan does not
hide it.

### The login

**What is asked.** A form is asked for when a standard token marks it as a sign-in or a page is sent to it. One password
field alone that no token marks and no page is sent to may be another secret's (an API key in a settings page): it is
not asked. A form with no field for a user is asked the password alone. A login of the HTTP protocol is asked only when
a browser answers its challenge with a user and a password (Basic, Digest, NTLM, Negotiate), and is answered on the
app's own address.

**Where the pair is typed.** The browser's driver types it only in a login, before a session, on the app's own origin,
and presses the form's default button. A login is a form that asks for one password and sets no new one, and that the
standard tokens mark, or that other pages are sent to, or, with neither, the first such form met once every page was
seen as a visitor. The pair is written whole or not at all: the user goes in the field the page marks with
`autocomplete="username"` or in the only text field, and text fields that do not say which is the user's get nothing.
Once a press with the pair asked the server something, the pair is not typed again. The started program gets neither
value in its environment.

**When the login counts as passed.** The page of the login is first seen as a visitor sees it. After the press, a page
that had been sent to the login is opened with what the press left: the login is passed when that page no longer ends
at a login. The pages are counted by path, so `/login?next=/orders` and `/login?next=/cart` are one login. A visit that
later ends at the login again has the same press made once more, three times a run at most. Where no page was ever sent
to the login, the login's own address is opened again; where it cannot say (it still shows its form, or it showed none
before the press, as a dialog over a public page), what follows the press is explored and the gap says `unverified`:
nothing proved a session. A page sent to the login after such a press proves nothing either: it can be closed to this
user, or opened after a «Log out».

**What the conversation says after a run with the pair.** It blames the pair, and asks once more, only when the pair was
typed and the pages behind the login still end there. Where the service that checks the login gave no answer, or the
driver found no form it could fill or no button it could press, it says so and asks nothing more. For an `unverified`
login it says that no page confirms the access, and asks nothing: the pages that followed are already in the map.

**Example.** The shop sends `/orders` to `/login`. The person gives a test account. Daodan presses «Entra» once, opens
`/orders` again and presses what it finds there. The map gains the orders page and its calls. If `/orders` still ends at
the login, Daodan says that it typed the account and was sent back, and asks once more. If the shop's `auth` service
was down, Daodan says that the login's service did not answer and asks nothing.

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
  nor one in the window of an Electron or Tauri app. The gap `login_not_passed` stays, without `signed_in`.
- On the second page of a two-page login the password is typed alone, after a user the driver invented on the first:
  it reaches the app's own server beside a user that is not the person's.
- A login page alone, with no `autocomplete` token and no page sent to it, is not asked for.
- Where no token marks a login and no page is sent to it, the first form with one password field takes the pair, on the
  app's own origin. When that form is a sign-up or a public «confirm with your password», it can create an account or
  store the password there. Hence the test account.
- A form with no submit button gives the pair to its first button that asks the server something. In a form with submit
  buttons only the first one can take it: where that one just shows the password, the pair is typed nowhere, and the
  conversation says so.
- A login whose form appears only after a press is not made again when a «Log out» ends the session: what was still to
  open stays in the gap, with `signed_in`.
- A login in a dialog over a public page that refuses the pair in words alone, with no form left, leaves no gap.
- In a run with the person's values the start's log stays in the container, so the names of a second stop are those
  of the lines kept alone.
- The exploration presses what it finds behind the login, so the question asks for a test account.
- An answer of the conversation is one line of 2,000 characters at most. A value of several lines is written in no field of
  the App: the hidden fields refuse such a paste, and a file of the start, where its manifests name one, takes it.
- A value of several lines or of 64 KiB and more still goes in the words of the engine's command line: Docker's
  environment file has no form for it.
- MCP and the command line ask nothing, and the gap stays.

## Evidence

- [`tests/test_start_dialogue.py`](../../tests/test_start_dialogue.py), [`tests/test_ui_arrival.py`](../../tests/test_ui_arrival.py)
  (the login, in a real browser) and [`tests/test_app_dialogue.py`](../../tests/test_app_dialogue.py)
- Real Kiri `0.3.2` end-to-end dialogue + encrypted vault start on 25 December 2026:
  `tests/test_kiri_dotenv.py::test_start_dialogue_vault_secret_reaches_kiri_start_without_leaking`
  ([`ap-TCY0uCSUeiDD8WYO3WqrRd`](https://modal.com/apps/alfio-caprino/main/ap-TCY0uCSUeiDD8WYO3WqrRd), `1 passed in 52.22 s`,
  3 phases `ready`, zero plaintext leaks) and real `lldap` start with temporary secrets behind the transparent gateway
  ([`ap-oBlP7bIR0BaGwmoAnuXrnz`](https://modal.com/apps/alfio-caprino/main/ap-oBlP7bIR0BaGwmoAnuXrnz), HTTP `200` on port `17170` in `90 s`)
- LLDAP and Bank of Anthos, two programs that name the variable they miss:
  [module runtime](../../benchmarks/module-runtime/README.md), [start recipe](../../benchmarks/start-recipe/README.md)

## Related

- [Keep what a person gives in one file their password opens](2026-12-24-keep-what-a-person-gives-in-one-file-their-password-opens.md)
- [Reuse the session the project's own tests create before asking for a login](2026-11-29-reuse-the-session-the-projects-tests-create-before-asking-for-a-login.md)
- [Detect login walls from standard signals, without a model or word lists](2026-11-30-detect-login-walls-from-standard-signals-without-a-model.md)
- [Build a start recipe before every start](2026-12-23-build-a-start-recipe-before-every-start-and-record-its-prediction.md)
