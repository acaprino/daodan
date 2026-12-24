"""What a start needs from the person, asked in the app's chat (`ui_dialogue`): the variables known to be missing before
it runs, those the program names when it stops, and the user and the password of a login the exploration meets.

`explore` runs the starts through `run` and asks between two runs, never while a container waits. A value is asked in the
field that hides it, whatever it is, and goes where the values written in the App go: `commands.set_env_values` keeps it
in the vault, the choice names it (`dynamic.USER_ENV`), the run delivers it and masks it. Where the App has not opened the
vault its password is asked here (`opened`). No model is called here, none reads the chat, and nothing here returns a
value: what follows the run sees the names alone.

Which variables are asked is decided on names alone, for every project the same way:
- before a start, the ones the person said they would write and did not, and the ones its manifests mark as a secret
  and give no value for (`missing`);
- after a stop, the ones the program's own output names (`named`), where the project's code names them too.
  With more than one the person picks among them; one alone is asked at once, and the person can refuse it. A word
  that only looks like a variable (the name of a setting, an error code) is asked like the others.

shortcut: a variable the program does not name, or names in lower case only, is not asked; «Aggiungi variabile» in the
App gives it. Read the project's declared variables instead when more than one project stops without naming one.

Memory and CPU: no process is started here.
"""
from __future__ import annotations

import logging
import os
import re
import sqlite3
import time
import unicodedata
from collections.abc import Callable, Iterable

from daodan.core import commands, dynamic, egress, vault
from daodan.core.container import LOGIN_PASSWORD, LOGIN_USER, NAMED, PLACED
from daodan.core.dynamic import deployment, module_runtime, runner, ui_dialogue
from daodan.core.dynamic.recipe import LOGIN, Needs
from daodan.core.premap import profiles

logger = logging.getLogger(__name__)

ROUNDS = 5  # the most runs after the first: each one follows an answer of the person
PASSWORDS = 3  # tries for the vault's password
STOPPED = ("app_not_started", "not_ready", "port_not_declared")  # the gaps that end with what the program printed
BUSY = 2  # seconds a vault's file that another program holds is read again
ENOUGH = "Basta così"
SHUT = "La cassaforte resta chiusa: i valori che dai valgono solo per questa analisi."
KEPT = "Il valore va solo al programma avviato: Daodan non lo dà mai all’IA e non lo scrive nella conversazione."
# What the run with the person's pair says of a login it is not past (the driver's marks on the gap).
TYPED = ("Ho inserito i dati che hai dato, ma le pagine dietro l’accesso mi rimandano ancora al login: i dati non sono "
         "giusti, oppure l’app tiene la sessione dove non riesco a conservarla.")
UNANSWERED = "Il servizio che controlla l’accesso non risponde accanto a questo avvio."
UNVERIFIED = ("Ho inserito i dati che hai dato e ho esplorato ciò che segue, ma nessuna pagina conferma che l’accesso sia "
              "riuscito.")
NOT_TYPED = "Non sono riuscito a compilare questo accesso: resta fuori dall’esplorazione."
# Why a value is asked before the first run.
OWN = "Hai scelto di scriverlo tu e non ha ancora un valore."
OF_MANIFESTS = "Nei manifest di Kubernetes è un segreto: Daodan non lo riporta."


def attended() -> bool:
    """Whether a person reads the chat: the app's analyses. The flag that allows every host answers for the network
    alone (`egress.flagged`)."""
    return os.environ.get(egress.ANSWERS) == "app"


class Talk:
    """The questions of one analysis. The conversation starts with the first thing said or asked, so an analysis that
    asks nothing leaves the earlier one to be read. A question nobody answers in time is the last."""

    def __init__(self, project: str):
        self.project, self.open, self.silent = project, False, False

    def _begin(self) -> None:
        if not self.open:
            ui_dialogue.begin(self.project)
            self.open = True

    def say(self, text: str) -> None:
        self._begin()
        ui_dialogue.say(self.project, text)

    def ask(self, need: dict) -> str | None:
        if self.silent:
            return None
        self._begin()
        answer = ui_dialogue.ask(self.project, need)
        self.silent = answer["state"] not in ("answered", "declined")
        return answer.get("value")

    def secret(self, question: str, context: str = "") -> str | None:
        return self.ask({"kind": "secret", "question": question, "context": f"{context}\n{KEPT}".strip()})

    def password(self, part: str, question: str, context: str) -> str | None:
        return self.ask({"kind": "secret", "question": question, "context": context, "password": part})

    def end(self) -> None:
        if self.open:
            ui_dialogue.end(self.project)


def missing(needs: Needs, start: dict) -> dict[str, str]:
    """The names known before the start to lack a value only the person has, each with why it is asked: one the person
    chose to write, or one that the manifests mark as a secret and give no value for. What only a cluster gives (a pod's
    address) no person has, and the login's two names stop no start: the app is explored without them and `_of_login`
    asks."""
    folder = dynamic.slot(start)[0]
    given = (start.get("image") or {}).get("env") or {}
    written = needs.values(folder)
    found = {}
    for item in needs.variables(folder)["items"]:
        name = item["name"]
        if item["chosen"] == dynamic.USER_ENV:
            if name not in written and name not in LOGIN:
                found[name] = OWN
        elif (name not in given and not item["chosen"] and not item.get("left_out")
              and item.get("manual") == profiles.SECRET and not item["options"]):
            found[name] = OF_MANIFESTS
    return found


def beside(needs: Needs, start: dict) -> list[str]:
    """The CI steps that run beside an image, by the names the list of commands shows. With them the run refuses the
    image's private values (`container.not_isolated`, as `recipe._undeliverable` predicts): nothing is asked of it."""
    from daodan.core.dynamic import app
    entry = next(iter(app._picked(needs.record, [{**start, "root": dynamic.slot(start)[0]}]).values()), start)
    if not entry.get("image"):  # a pick has the words of the start alone: the record says whether it is an image
        return []
    return [step.get("name") or step["declared_in"] for step in needs.of(entry).get("steps") or ()]


def named(text: str, known: Iterable[str], sources: Callable[[], Iterable[str]]) -> list[str]:
    """The variables `text`, a program's output or the names found in it, names: a `known` one, or a word with the
    form of a name (`container.NAMED`) that the project's `sources` hold too. In the order of the text."""
    known = set(known)
    # a log line has no grammar; what stands in place of a private value (`container.PLACED`) is no word of the program
    words = list(dict.fromkeys(re.findall(r"\w+", PLACED.sub(" ", text))))
    asked = {word for word in words if NAMED.fullmatch(word)} - known
    found = set()
    for source in sources() if asked else ():
        found |= {word for word in asked - found if word in source}
        if found == asked:
            break
    return [word for word in words if word in known or word in found]


def chosen(choices: list[dict] | None, start: dict, names: Iterable[str]) -> list[dict]:
    """`choices` where the exact words of `start` get `names` from the person."""
    row = {"kind": "starts", "root": dynamic.slot(start)[0], "runner": start.get("runner"), "source": dynamic.source(start),
           "declared_in": start.get("declared_in"), "argv": list(start["argv"]) if start.get("argv") else None}
    held = next((one for one in choices or () if one.get("kind") == "starts" and dynamic._same(one, {**start, **row})), None)
    kept = held or row
    return [*(one for one in choices or () if one is not held),
            {**kept, "argv": row["argv"], "env": {**(kept.get("env") or {}), **dict.fromkeys(names, dynamic.USER_ENV)}}]


def _state() -> str:
    """The vault's state, where a file that cannot be read is `unreadable`: it holds nothing back from the starts. A
    file another program holds for an instant (a backup, a copy) is read again for `BUSY` seconds; a damaged one is not."""
    until = time.monotonic() + BUSY
    while True:
        try:
            return vault.state()
        except ValueError:
            return "unreadable"
        except OSError:
            if time.monotonic() >= until:
                return "unreadable"
            time.sleep(ui_dialogue.POLL)


def _typed(password: str) -> str:
    """A password as the vault counts and compares it (`sealing.key_of`): an accent has more than one form."""
    return unicodedata.normalize("NFC", password)


def opened(talk: Talk) -> None:
    """Open the vault with the password the person gives, or make it. Where it stays closed, whatever the reason, the
    chat says so once and what the person gives is kept in this process alone, until the analysis ends."""
    said = ""
    for _ in range(PASSWORDS):
        state = _state()  # at each try: the person can make the vault in the App while the chat asks for its password
        if state in ("open", "memory"):
            return
        if state == "unreadable":
            talk.say("Daodan non riesce a leggere la cassaforte: i valori che dai valgono solo per questa analisi.")
            return vault.only_here()
        if state == "locked":
            password = talk.password("open", "Password della cassaforte di Daodan",
                                     said or "Contiene i valori che hai già dato. Daodan non la conserva.")
        else:
            password = talk.password("new", "Scegli la password della cassaforte di Daodan", said or (
                f"Daodan terrà i valori che dai in un file cifrato con questa password: almeno {vault.LEAST_PASSWORD} "
                "caratteri. Se la perdi, dovrai reinserirli. Se non rispondi, valgono solo per questa analisi."))
        if password is None:
            break
        if state == "locked" and _state() == "none":
            said = ""
            continue  # set aside in the App while the chat asked: the answer is a new password, to be written twice
        if state == "none":
            if len(_typed(password)) < vault.LEAST_PASSWORD:
                said = f"Servono almeno {vault.LEAST_PASSWORD} caratteri."
                continue
            again = talk.password("again", "Ripeti la password della cassaforte",
                                  "Così un errore di battitura si vede subito.")
            if again is None:
                break
            if _typed(again) != _typed(password):
                said = "Le due password non sono uguali. Riprova."
                continue
        try:
            vault.unlock(password)
        except vault.WrongPassword:
            said = "La password non apre la cassaforte. Riprova."
            continue
        except (ValueError, OSError, MemoryError) as error:  # a full disk, no memory for the key, a file replaced meanwhile
            logger.warning("the vault is not opened: %s", type(error).__name__)
            break
        try:
            commands.into_vault()
        except OSError as error:  # what the plain files hold stays there, for the next opening
            logger.warning("the plain files are not moved into the vault: %s", type(error).__name__)
        return
    talk.say(SHUT)
    vault.only_here()


def keep(talk: Talk, project: str, choices: list[dict] | None, start: dict, values: dict[str, str]) -> list[dict]:
    """Keep what the person wrote for `start`, and its choice where the person already chose what to run. The choices
    of this analysis, with it. A vault that can no longer be written stops nothing: the chat says so, and what it held
    stays in this process with the new values."""
    entry = [{"kind": "starts", "root": dynamic.slot(start)[0], "values": values}]
    try:
        commands.set_env_values(project, entry)
    except (OSError, vault.Locked) as error:
        logger.warning("the vault is not written: %s", type(error).__name__)
        held = vault.read()
        talk.say(SHUT)
        vault.only_here()
        with vault.changed() as content:
            content.update(held)
        commands.set_env_values(project, entry)
    if (saved := commands.chosen(project)) is not None:
        try:
            commands.choose(project, chosen(saved, start, values))
        except (ValueError, OSError, sqlite3.Error) as error:  # this analysis goes on with it all the same
            logger.warning("the choice of the variables is not kept: %s", type(error).__name__)
    return chosen(choices, start, values)


def _held(record: dict, project: str, choices: list[dict] | None, starts: Iterable[dict]) -> list[dict] | None:
    """`choices` where each of `starts` gets from the person the names the vault holds for it; `choices` itself where
    they are all there. For who saved no choice: the values kept reach the next analysis without one. An image beside
    a CI step gets none: the run would refuse it whole (`beside`)."""
    needs = Needs(record, project, choices)
    for start in starts:
        folder = dynamic.slot(start)[0]
        asked = ((needs.choice(folder) or {}).get("env") or {}).items()
        names = set(needs.values(folder)) - {name for name, source in asked if source == dynamic.USER_ENV}
        if names and not beside(needs, start):
            choices = chosen(choices, start, sorted(names))
    return choices


def _place(start: dict) -> str:
    folder = dynamic.slot(start)[0]
    return "progetto" if folder == "." else folder


def _its(gap: dict, start: dict) -> bool:
    """Whether the run said `gap` of `start`: by the folder the run gives each gap of a start (`root`), which two starts
    of one file do not share and a page's gap, whose path is its address, has too."""
    return (dynamic.slot(gap)[0] == dynamic.slot(start)[0] if "root" in gap
            else gap.get("path") == start.get("declared_in"))


def _said(seen: dict, start: dict, kinds: Iterable[str]) -> list[dict]:
    """The gaps of `kinds` of one start."""
    return [gap for gap in seen["gaps"] if gap["kind"] in kinds and _its(gap, start)]


def _stop(needs: Needs, start: dict, seen: dict, settled: set[str], sources) -> tuple[str, list[str]] | None:
    """What a start that stopped printed and, of the names its output has, those not settled; None where there is none.
    The names are those of the lines kept and those the run found above them (`names`: a stack trace ends an output)."""
    folder = dynamic.slot(start)[0]
    # not the gap of a run that stopped whole: its words are Daodan's cause, which names what the person already gave
    gaps = [gap for gap in _said(seen, start, STOPPED)
            if not ("root" in gap and str(gap.get("detail")).startswith(runner.stopped_whole(gap["root"])))]
    printed = "\n".join(str(gap.get("detail") or "") for gap in gaps)
    above = " ".join(name for gap in gaps for name in gap.get("names") or ())
    known = (item["name"] for item in needs.variables(folder)["items"])
    left = [name for name in named("\n".join(filter(None, (printed, above))), known, sources) if name not in settled]
    return (printed, left) if left else None


def _of_stop(talk: Talk, start: dict, printed: str, left: list[str], settled: set[str]) -> dict[str, str]:
    """What the person gives a start that stopped, among the names `left` of its output. What the program printed is a
    message of the conversation of its own, a line each (the runs join its lines with " | ": `runner.tail`,
    `container.log_end`): under the field of a secret there is room for one sentence, and the App draws a message of
    several lines as the program's text, Daodan's sentence with it."""
    talk.say(f"L’avvio di {_place(start)} si è fermato. Il programma ha scritto:")
    talk.say(printed[-1200:].replace(" | ", "\n"))
    values = {}
    while left and not talk.silent:
        name = left[0]
        if len(left) > 1 or values:
            shown = left[:ui_dialogue.OPTIONS - 1]
            name = talk.ask({"kind": "choice", "question": f"Quale variabile vuoi dare a {_place(start)}?",
                             "options": [*shown, ENOUGH]})
            if name in (None, ENOUGH):
                break
        value = talk.secret(f"Valore di {name} per {_place(start)}")
        if value is not None:
            values[name] = value
        settled.add(name)
        left.remove(name)
    settled.update(left)
    return values


def _opens(gap: dict) -> bool:
    """Whether a user and a password can open the login `gap` says: a form, or a 401 whose challenge a browser answers
    (`answerable`: a token is not asked as a pair). One password field alone that no token marks as a sign-in, and to
    which no route is sent, may be another secret's (an API key in a settings page): it is not asked."""
    kinds = set(gap.get("kinds") or ())
    if "form" not in kinds:
        return "http" in kinds and bool(gap.get("answerable"))
    return not (gap.get("pages") and gap.get("unmarked") == gap["pages"] and not gap.get("redirected"))


def walls(seen: dict, start: dict) -> list[dict]:
    """The logins of `start` that a user and a password open and that the exploration is not past."""
    return [gap for gap in _said(seen, start, ("login_not_passed",)) if not gap.get("signed_in") and _opens(gap)]


def _of_login(talk: Talk, start: dict, wall: dict, tried: bool) -> dict[str, str]:
    """The user and the password of the login `wall` says, or the password alone where its forms have no field for a
    user (`user`). After a run with the person's pair (`tried`) the chat blames the pair only where it was typed, and
    asks no more where the pair cannot be judged: no answer to its press (`unanswered`), no form it could fill (`typed`
    false, which the driver writes only when it had a pair), or an arrival that no page confirms and that was explored
    all the same (`unverified`)."""
    pages = ", ".join(wall.get("examples") or ())
    place, head = _place(start), f"{_place(start)} chiede un accesso" + (f": {pages}." if pages else ".")
    if tried and (apart := UNANSWERED if wall.get("unanswered") else NOT_TYPED if wall.get("typed") is False
                  else UNVERIFIED if wall.get("unverified") else None):
        talk.say(f"{head} {apart}")
        return {}
    talk.say(f"{head} {TYPED if wall.get('typed') else 'Con i dati che hai dato non sono entrato.'}" if tried else head)
    trial = "Usa un account di prova: l’esplorazione preme i comandi che trova."
    if wall.get("user") is False:
        password = talk.secret(f"Password per entrare in {place}", trial)
        return {LOGIN_PASSWORD: password} if password is not None else {}
    user = talk.secret(f"Utente per entrare in {place}", trial)
    password = talk.secret(f"Password per entrare in {place}") if user is not None else None
    return {LOGIN_USER: user, LOGIN_PASSWORD: password} if password is not None else {}


def _explored(outcome: dict) -> set[str]:
    """The folders of the starts a run explored."""
    return {dynamic.slot(one)[0] for one in outcome["apps"] if "explored" in one}


def merged(seen: dict, again: dict, starts: list[dict]) -> dict:
    """The outcome of the run before with that of `starts`, run `again`, in place of theirs. A start that was explored
    and is not now keeps what the run before said of it, as its pages are kept (`app.record`), with the new gaps beside."""
    if again["state"] != "ran":
        return {**seen, "gaps": [*seen["gaps"], *again["gaps"], {
            "kind": "explore_failed", "detail": f"the start with the person's values did not run: {again.get('cause')}"}]}
    stay = _explored(seen) - _explored(again)
    gone = [one for one in starts if dynamic.slot(one)[0] not in stay]
    roots = {dynamic.slot(one)[0] for one in gone}
    old = [one for one in seen["apps"] if dynamic.slot(one)[0] in roots]
    left = [gap for gap in seen["gaps"] if not any(_its(gap, one) for one in gone)]
    return {**{key: value for key, value in seen.items() if key != "reused"},
            "apps": [*(one for one in seen["apps"] if one not in old),
                     *(one for one in again["apps"] if dynamic.slot(one)[0] not in stay)],
            "gaps": [*left, *(gap for gap in again["gaps"] if gap not in left)],
            "kept": seen["kept"] - sum("explored" in one for one in old) + again["kept"],
            **({"sites": again["sites"]} if "sites" in again else {})}


def explore(run: Callable[..., dict], record: dict, picks: list[dict],
            choices: list[dict] | None, project: str, sources: Callable[[], Iterable[str]]) -> tuple[dict, dict]:
    """`run(picks, choices)`, with what the person gives asked before it and after each stop: the whole outcome, and
    that of the last run, the one whose logs are in the folder. A run that follows an answer is told so
    (`run(picks, choices, True)`). Where nobody reads the chat it only runs."""
    if not attended():
        seen = run(picks, choices)
        return seen, seen
    talk = Talk(project)
    settled = {id(start): set() for start in picks}  # the names given or refused, for each start
    logins = {id(start): 0 for start in picks}
    own = choices is None  # the person saved no choice: what the vault holds for a start is its choice (`_held`)
    told = set()  # the starts said to be beside a CI step

    def barred(start: dict) -> bool:
        """Whether nothing the person gives can reach `start`, said once with the step that prevents it."""
        steps = beside(Needs(record, project, choices), start)
        if steps and id(start) not in told:
            told.add(id(start))
            shown = ", ".join(f"«{step}»" for step in steps)
            talk.say(f"Non posso dare a {_place(start)} un valore o un accesso: accanto al suo avvio "
                     + (f"gira il passo CI {shown}. Puoi spegnerlo" if len(steps) == 1 else f"girano i passi CI {shown}. "
                        "Puoi spegnerli") + " nell’elenco dei comandi.")
        return bool(steps)
    try:
        needs = Needs(record, project, choices)
        if _state() == "locked" and any(missing(needs, start) and not beside(needs, start)
                                        or deployment.manual(record, start)["files"] for start in picks):
            opened(talk)  # what lacks a value can have it there
        if own:
            choices = _held(record, project, choices, picks)
        for start in picks:
            values = {}
            lacking = missing(Needs(record, project, choices), start)
            for name, why in () if lacking and barred(start) else lacking.items():
                value = talk.secret(f"Valore di {name} per {_place(start)}", why)
                settled[id(start)].add(name)
                if value is not None:
                    values[name] = value
            if values:
                opened(talk)
                choices = keep(talk, project, choices, start, values)
        seen = last = run(picks, choices)
        for _ in range(ROUNDS):
            if seen["state"] != "ran" or last["state"] != "ran" or talk.silent:
                break
            states = {dynamic.slot(one)[0]: one["state"] for one in seen["apps"]}
            answered = []
            for start in picks:
                state = states.get(dynamic.slot(start)[0])
                stop = state == "not_started" and _stop(Needs(record, project, choices), start, seen, settled[id(start)],
                                                        sources)
                met = state in module_runtime.STARTED and logins[id(start)] < 2 and walls(seen, start)
                if not (stop or met) or barred(start):
                    continue
                folder = dynamic.slot(start)[0]
                had = set(Needs(record, project, choices).values(folder))
                if _state() == "locked":
                    opened(talk)  # what the start lacks can be there: its password comes before a value it may hold
                if own:
                    choices = _held(record, project, choices, [start])
                needs = Needs(record, project, choices)
                if (set(needs.values(folder)) - had) & {name for name, source in (
                        (needs.choice(folder) or {}).get("env") or {}).items() if source == dynamic.USER_ENV}:
                    answered.append(start)  # the vault had it: the start runs again without a question
                    continue
                if stop:
                    values = _of_stop(talk, start, *stop, settled[id(start)])
                else:
                    # the driver's marks say that the run had a pair, also the one an earlier analysis kept
                    values = _of_login(talk, start, met[0], bool(logins[id(start)]) or "typed" in met[0]
                                       or bool(met[0].get("unanswered")))
                    logins[id(start)] += 1 if values else 2  # a slip of the hand has a second try, a refusal none
                if values:
                    opened(talk)
                    choices = keep(talk, project, choices, start, values)
                    answered.append(start)
            if not answered:
                break
            # A run replaces what an earlier security scan said of the other starts.
            again = picks if any(one.get("passive_scan") for one in choices or ()) else answered
            talk.say("Riprovo l’avvio con i valori che hai dato.")
            before = _explored(seen)
            last = run(again, choices, True)
            seen = merged(seen, last, again)
            for start in again if last["state"] == "ran" else ():
                if dynamic.slot(start)[0] in before - _explored(last):
                    logins[id(start)] = 2  # not explored this time: nothing says that the pair is wrong
        return seen, last
    finally:
        talk.end()
