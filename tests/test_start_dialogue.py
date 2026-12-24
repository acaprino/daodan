"""What a start needs is asked in the chat (`start_dialogue`): which names, between which runs, where the values go and
that no model and no output sees them. The person answers through the same functions as the App's routes."""
import json
import threading
import time

import pytest

from daodan.core import commands, container, dynamic, egress, sealing, vault
from daodan.core.container import LOGIN_PASSWORD, LOGIN_USER
from daodan.core.dynamic import runner, start_dialogue, ui_dialogue

START = {"kind": "starts", "root": "api", "runner": "npm", "source": "project", "declared_in": "api/package.json#scripts.start",
         "argv": ["npm", "run", "start"]}
RECORD = {"starts": [START], "units": [{"path": "api"}]}
SOURCES = ['const secret = process.env.SHOP_JWT_SECRET;']


@pytest.fixture
def person(tmp_path, monkeypatch):
    """Answers each request of the conversation with the next of `person.answers`, or with what it returns when it is a
    function; what was asked is in `asked`."""
    shared = tmp_path / "shared"
    for module in (egress, ui_dialogue, commands):
        monkeypatch.setattr(module, "shared_cache_dir", lambda: shared)
    monkeypatch.setenv(egress.ANSWERS, "app")
    monkeypatch.setattr(ui_dialogue, "POLL", 0.01)
    monkeypatch.setattr(sealing, "COST", {"n": 2**4, "r": 8, "p": 1})
    project = tmp_path / "project"
    project.mkdir()
    one = type("Person", (), {})()
    one.project, one.answers, one.asked, one.over, one.shared = str(project), [], [], False, shared

    def answer():
        while not one.over:
            for ask in ui_dialogue.messages(one.project)["messages"]:
                if ask["kind"] == "ask" and ask["state"] == "waiting" and ask.get("id"):
                    one.asked.append((ask["ask"]["kind"], ask["text"], ask["ask"].get("options"), ask["ask"].get("context", "")))
                    given = one.answers.pop(0) if one.answers else None
                    ui_dialogue.reply(one.project, ask["id"], given() if callable(given) else given)
            time.sleep(0.01)
    thread = threading.Thread(target=answer, daemon=True)
    thread.start()
    yield one
    one.over = True
    thread.join(5)


def stopped(text):
    return {"state": "ran", "kept": 0, "apps": [{**START, "state": "not_started"}], "gaps": [
        {"kind": "app_not_started", "path": START["declared_in"], "detail": f"npm run start in api ended: {text}"}]}


READY = {"state": "ran", "kept": 1, "gaps": [], "apps": [{**START, "state": "ready", "explored": {}}]}


def wall(**more):
    return {**READY, "gaps": [{"kind": "login_not_passed", "path": START["declared_in"], "detail": "a login", "kinds": ["form"],
                               "examples": ["http://localhost:3000/login"], **more}]}


WORD = "-".join(("invented", "pair", "7"))  # an invented value, built so that no scanner reads it as a real one
PAIR = {LOGIN_USER: "ada", LOGIN_PASSWORD: WORD}
SHUT = "La cassaforte resta chiusa: i valori che dai valgono solo per questa analisi."


def said(person):
    """What the chat told the person, without its questions."""
    return [item["text"] for item in ui_dialogue.messages(person.project)["messages"] if item["kind"] == "update"]


def passwords(person):
    """Which password of the vault each question asked, None for another question."""
    return [item["ask"].get("password") for item in ui_dialogue.messages(person.project)["messages"] if item["kind"] == "ask"]


def play(person, outcomes, choices=None, start=START, record=RECORD):
    """`explore` over `outcomes`, and what each run was given."""
    given = []

    def run(picks, choices, again=False):
        values = commands.env_values(person.project).get(commands.env_slot_key("starts", "api")) or {}
        given.append(({name for one in choices or () for name, source in (one.get("env") or {}).items() if source == dynamic.USER_ENV}, values))
        return outcomes[min(len(given), len(outcomes)) - 1]
    seen, last = start_dialogue.explore(run, {**record, "starts": [start]}, [start], choices, person.project, lambda: SOURCES)
    return seen, last, given


def test_a_variable_the_stopped_program_names_is_asked_and_the_start_runs_again_with_it(person):
    person.answers = ["jwt-value"]
    seen, last, given = play(person, [stopped("set SHOP_JWT_SECRET first"), READY])
    assert [(kind, text) for kind, text, *_ in person.asked] == [("secret", "Valore di SHOP_JWT_SECRET per api")]
    assert person.asked[0][3] == start_dialogue.KEPT  # under the field the short sentence alone
    assert given == [(set(), {}), ({"SHOP_JWT_SECRET"}, {"SHOP_JWT_SECRET": "jwt-value"})]
    assert last is READY and seen["apps"][0]["state"] == "ready" and seen["gaps"] == [] and seen["kept"] == 1
    assert "jwt-value" not in json.dumps([seen, last])
    assert "jwt-value" not in (person.shared / ui_dialogue.FILE).read_text()


def test_what_the_stopped_program_printed_is_a_message_of_the_chat_with_its_lines(person):
    person.answers = ["SHOP_JWT_SECRET", "jwt-value", start_dialogue.ENOUGH]
    SOURCES.append("LC_ALL")
    try:
        play(person, [stopped("Error: boom | at start (server.js:3:9) | set LC_ALL=C or SHOP_JWT_SECRET"), READY])
    finally:
        SOURCES.pop()
    # two messages: the App draws one of several lines as the program's text, and the first sentence is Daodan's
    assert said(person)[:2] == ["L’avvio di api si è fermato. Il programma ha scritto:",
                                "npm run start in api ended: Error: boom\nat start (server.js:3:9)\nset LC_ALL=C or SHOP_JWT_SECRET"]
    assert [(kind, context) for kind, _, _, context in person.asked] == [
        ("choice", ""), ("secret", start_dialogue.KEPT), ("choice", "")]


def test_a_variable_named_above_the_lines_kept_of_the_output_is_asked(person):
    """A program that throws ends with stack frames: the name is in the whole output, which the gap gives as `names`."""
    frames = "at Module._compile (node:internal/modules/cjs/loader:1554:14) | at node:internal/main/run_main_module:36:49"
    first = stopped(frames)
    first["gaps"][0]["names"] = ["NODE_ENV", "SHOP_JWT_SECRET"]  # only what the project's code names too is asked
    person.answers = ["jwt-value"]
    _, _, given = play(person, [first, READY])
    assert [text for _, text, *_ in person.asked] == ["Valore di SHOP_JWT_SECRET per api"]
    assert given[1] == ({"SHOP_JWT_SECRET"}, {"SHOP_JWT_SECRET": "jwt-value"})


def test_among_several_names_the_person_picks_and_can_stop(person):
    person.answers = ["SHOP_JWT_SECRET", "jwt-value", start_dialogue.ENOUGH]
    SOURCES.append("LC_ALL")
    try:
        _, _, given = play(person, [stopped("LC_ALL=C or SHOP_JWT_SECRET"), READY])
    finally:
        SOURCES.pop()
    assert [kind for kind, *_ in person.asked] == ["choice", "secret", "choice"][:len(person.asked)]
    assert person.asked[0][2] == ["LC_ALL", "SHOP_JWT_SECRET", start_dialogue.ENOUGH]
    assert given[1] == ({"SHOP_JWT_SECRET"}, {"SHOP_JWT_SECRET": "jwt-value"})


def test_a_name_refused_is_not_asked_again_and_the_start_does_not_run_again(person):
    person.answers = [None]
    seen, _, given = play(person, [stopped("SHOP_JWT_SECRET")])
    assert len(person.asked) == 1 and len(given) == 1 and seen["apps"][0]["state"] == "not_started"


def test_a_word_the_project_does_not_hold_is_not_a_variable(person):
    play(person, [stopped("ERR_MODULE_NOT_FOUND and ECONNREFUSED")])
    assert person.asked == [] and ui_dialogue.messages(person.project)["messages"] == []


def test_the_rounds_end_when_each_run_names_another_variable(person, monkeypatch):
    names = [f"SHOP_KEY_{letter}" for letter in "ABCDEFGH"]
    monkeypatch.setattr(start_dialogue, "named", lambda text, known, sources: [text.rsplit(" ", 1)[-1]])
    person.answers = ["v"] * 8
    _, _, given = play(person, [stopped(name) for name in names])
    assert len(given) == start_dialogue.ROUNDS + 1


IMAGE = {**START, "runner": "docker", "argv": None, "declared_in": "docker-compose.yml#services.api", "image": {
    "dockerfile": "api/Dockerfile", "context": "api", "args": {}, "compose_service": "api",
    "compose_file": "docker-compose.yml", "env": {"SHOP_TOKEN": ""}}}  # Compose names the variable and gives it no value


@pytest.mark.parametrize("start", [START, IMAGE])
def test_a_variable_the_person_said_they_would_write_is_asked_before_the_start(person, start):
    person.answers = ["early"]
    _, _, given = play(person, [READY], [{**start, "env": {"SHOP_TOKEN": dynamic.USER_ENV}}], start)
    assert [(text, context) for _, text, _, context in person.asked] == [
        ("Valore di SHOP_TOKEN per api", f"{start_dialogue.OWN}\n{start_dialogue.KEPT}")]
    assert given == [({"SHOP_TOKEN"}, {"SHOP_TOKEN": "early"})]


def test_a_login_the_vault_does_not_give_is_never_a_missing_variable(person):
    login = {LOGIN_USER: dynamic.USER_ENV, LOGIN_PASSWORD: dynamic.USER_ENV}
    _, _, given = play(person, [READY], [{**START, "env": login}])
    assert person.asked == [] and given == [(set(login), {})]  # the app is explored as a visitor


@pytest.mark.parametrize("state", ["ready", "not_verified"])  # a test of its module that failed stops no start
def test_a_login_is_asked_as_two_secrets_and_a_slip_is_asked_once_more(person, state):
    person.answers = ["ada", "wrong", "ada", "right"]
    met = {**wall(), "apps": [{**READY["apps"][0], "state": state}]}
    _, _, given = play(person, [met, met, met])
    assert [kind for kind, *_ in person.asked] == ["secret"] * 4 and len(given) == 3
    assert given[1][1] == {LOGIN_USER: "ada", LOGIN_PASSWORD: "wrong"}
    assert given[2][1] == {LOGIN_USER: "ada", LOGIN_PASSWORD: "right"}


def test_a_login_refused_is_not_asked_again_when_another_start_runs_again(person):
    web = {**START, "root": "web", "declared_in": "web/package.json#scripts.start"}
    first = stopped("SHOP_JWT_SECRET")
    first = {**first, "apps": [*first["apps"], {**web, "state": "ready", "explored": {}}],
             "gaps": [*first["gaps"], {**wall()["gaps"][0], "path": web["declared_in"]}]}
    outcomes, ran = [first, READY], []

    def run(picks, choices, again=False):
        ran.append([one["root"] for one in picks])
        return outcomes.pop(0)
    person.answers = ["jwt-value", None]
    seen, _ = start_dialogue.explore(run, {"starts": [START, web], "units": [{"path": "api"}, {"path": "web"}]}, [START, web],
                                     None, person.project, lambda: SOURCES)
    assert [text for _, text, *_ in person.asked] == ["Valore di SHOP_JWT_SECRET per api", "Utente per entrare in web"]
    assert ran == [["api", "web"], ["api"]] and [gap["kind"] for gap in seen["gaps"]] == ["login_not_passed"]


# Not asked: a login already passed, one of another site, a 401 no browser answers (a token), and one password field
# that no token marks as a sign-in and to which no route is sent (the field of another secret).
@pytest.mark.parametrize("met", [wall(signed_in=True), wall(kinds=["external"]), wall(kinds=["http"]),
                                 wall(kinds=["http"], answerable=False), wall(pages=1, unmarked=1, redirected=0)])
def test_a_login_already_passed_or_that_a_pair_does_not_open_is_not_asked(person, met):
    play(person, [met])
    assert person.asked == []


@pytest.mark.parametrize("met", [wall(kinds=["http"], answerable=True), wall(pages=1, unmarked=1, redirected=1),
                                 wall(pages=2, unmarked=1, redirected=0), wall(kinds=["form", "http"], pages=1, unmarked=0)])
def test_a_login_a_pair_opens_is_asked(person, met):
    play(person, [met])
    assert [text for _, text, *_ in person.asked] == ["Utente per entrare in api"]


def test_a_pair_typed_that_does_not_pass_is_said_so_and_asked_once_more(person):
    person.answers = [*PAIR.values(), *PAIR.values()]
    _, _, given = play(person, [wall(), wall(typed=True), wall(typed=True)])
    assert len(person.asked) == 4 and len(given) == 3
    assert [start_dialogue.TYPED in text for text in said(person) if "chiede un accesso" in text] == [False, True]
    assert not any("non sono entrato" in text for text in said(person))


@pytest.mark.parametrize("mark, sentence", [({"unanswered": True}, start_dialogue.UNANSWERED),
                                            ({"unanswered": True, "typed": True}, start_dialogue.UNANSWERED),
                                            ({"typed": False}, start_dialogue.NOT_TYPED),
                                            ({"typed": True, "unverified": True}, start_dialogue.UNVERIFIED)])
def test_a_login_the_pair_did_not_reach_is_not_asked_again_and_the_pair_is_not_blamed(person, mark, sentence):
    person.answers = list(PAIR.values())
    _, _, given = play(person, [wall(), wall(**mark)])
    assert len(person.asked) == 2 and len(given) == 2
    assert said(person)[-1].endswith(sentence) and not any("non sono entrato" in text or start_dialogue.TYPED in text
                                                           for text in said(person))


def test_a_login_of_one_password_is_asked_the_password_alone(person):
    person.answers = [WORD]
    _, _, given = play(person, [wall(user=False), READY])
    assert [text for _, text, *_ in person.asked] == ["Password per entrare in api"]
    assert given[1] == ({LOGIN_PASSWORD}, {LOGIN_PASSWORD: WORD})


# An image beside a CI step of its folder: the run refuses its private values (`container.not_isolated`).
BESIDE_CI = {**RECORD, "tests": [{"kind": "tests", "root": "api", "runner": "npm", "declared_in": "api/package.json#scripts.test",
                                  "argv": ["npm", "test"]}],
             "ci_steps": [{"tests": "api/package.json#scripts.test", "declared_in": ".github/workflows/ci.yml#jobs.test.steps[2]",
                           "cwd": "api", "run": "npx prisma generate", "name": "Generate client"}]}


@pytest.mark.parametrize("first, choices", [
    (wall(), None), (stopped("SHOP_JWT_SECRET"), None),
    (READY, [{**START, "runner": "docker", "argv": None, "declared_in": "docker-compose.yml#services.api",
              "env": {"SHOP_TOKEN": dynamic.USER_ENV}}])])
def test_an_image_beside_a_ci_step_is_not_asked_what_it_cannot_receive_and_the_chat_names_the_step(person, first, choices):
    of_image = {**first, "apps": [{**IMAGE, "state": one["state"]} for one in first["apps"]],
                "gaps": [{**gap, "path": IMAGE["declared_in"], "root": "api"} for gap in first["gaps"]]}
    _, _, given = play(person, [of_image, READY], choices, IMAGE, BESIDE_CI)
    assert person.asked == [] and len(given) == 1
    assert [("Generate client" in text, "elenco dei comandi" in text) for text in said(person)] == [(True, True)]
    person.asked = []
    person.answers = [None]
    play(person, [of_image, READY], choices, IMAGE, {**BESIDE_CI, "ci_steps": []})  # without the step it is asked
    assert len(person.asked) == 1


@pytest.mark.parametrize("record, got", [(RECORD, {"SHOP_REGION"}), (BESIDE_CI, set())])
def test_what_the_vault_holds_is_not_given_to_an_image_that_would_be_refused_with_it(person, record, got):
    commands.set_env_values(person.project, [{"kind": "starts", "root": "api", "values": {"SHOP_REGION": "eu"}}])
    _, _, given = play(person, [READY], None, IMAGE, record)
    assert [names for names, _ in given] == [got] and said(person) == []


def test_an_image_beside_a_ci_step_is_known_from_the_record_as_the_analysis_picks_it(person):
    """The picks of an analysis have the words of the start alone (`dynamic.picked`), never its `image`: the record
    says that it is one. Nothing is asked of it, and what the vault holds is not given to it, which the run would
    refuse whole."""
    record = {**BESIDE_CI, "starts": [IMAGE]}
    picks = dynamic.picked(dynamic.offered(None, record), None)
    assert "image" not in picks[0]
    commands.set_env_values(person.project, [{"kind": "starts", "root": "api", "values": {"SHOP_REGION": "eu"}}])
    of_image = {**wall(), "apps": [{**IMAGE, "state": "ready", "explored": {}}],
                "gaps": [{**wall()["gaps"][0], "path": IMAGE["declared_in"], "root": "api"}]}
    given = []

    def run(picks, choices, again=False):
        given.append({name for one in choices or () for name in one.get("env") or {}})
        return of_image
    start_dialogue.explore(run, record, picks, None, person.project, lambda: SOURCES)  # `play` gives the pick as the record's start
    assert person.asked == [] and given == [set()]
    assert ["Generate client" in text for text in said(person)] == [True]


def test_a_login_kept_in_a_closed_vault_reaches_the_start_of_a_saved_choice_without_being_asked_again(person):
    """The person pressed the button of the list, so the choice is saved and names the login. The next day the vault
    is closed: its password is asked, and the start runs again with the pair it holds."""
    vault.close()
    commands.choose(person.project, [{**START}])
    person.answers = [*PAIR.values(), "long enough", "long enough"]
    play(person, [wall(), READY], commands.chosen(person.project))
    vault.close()
    person.asked, person.answers = [], ["long enough"]
    _, _, given = play(person, [wall(), READY], commands.chosen(person.project))
    assert [text for _, text, *_ in person.asked] == ["Password della cassaforte di Daodan"]
    assert [values for _, values in given] == [{}, PAIR]


@pytest.mark.parametrize("marks, sentence, asked", [({"typed": True}, start_dialogue.TYPED, 2),
                                                    ({"typed": True, "unanswered": True}, start_dialogue.UNANSWERED, 0),
                                                    ({"typed": False}, start_dialogue.NOT_TYPED, 0)])
def test_the_marks_of_a_first_run_that_had_the_kept_pair_are_said_as_after_an_answer(person, marks, sentence, asked):
    """The pair an earlier analysis kept reaches the first run: what the driver says of it counts as it does after an
    answer of this analysis, so a login that does not answer is not asked again at every analysis."""
    commands.set_env_values(person.project, [{"kind": "starts", "root": "api", "values": dict(PAIR)}])
    person.answers = [None]
    play(person, [wall(**marks)])
    assert len(person.asked) == min(asked, 1) and sentence in said(person)[0]


def test_what_daodan_says_of_a_run_that_stopped_whole_is_not_shown_as_the_program_s_words(person):
    whole = {"state": "ran", "kept": 0, "apps": [{**START, "state": "not_started"}], "gaps": [
        {"kind": "app_not_started", "path": START["declared_in"], "root": "api",
         "detail": runner.stopped_whole("api", "missing selected value for SHOP_JWT_SECRET")}]}
    _, _, given = play(person, [whole])
    assert person.asked == [] and said(person) == [] and len(given) == 1


def test_what_stands_in_place_of_a_private_value_names_no_variable_to_ask():
    """`[user:SHOP_REGION]` is Daodan's text, of a variable that has a value: also inside a word of the program."""
    printed = "bad region que[user:SHOP_REGION] | [.env:DB_URL,user:DB_URL] refused | set SHOP_JWT_SECRET"
    assert start_dialogue.named(printed, ["DB_URL"], lambda: ["SHOP_REGION SHOP_JWT_SECRET"]) == ["SHOP_JWT_SECRET"]


def test_the_name_of_a_file_a_person_gave_is_not_asked():
    printed = container.masker({"file:/run/secrets/SHOP_DB_PASSWORD": {"1": "a-given-line"}})("no access with a-given-line")
    assert "SHOP_DB_PASSWORD" in printed and not start_dialogue.named(printed, ["SHOP_DB_PASSWORD"], list)


@pytest.mark.parametrize("pad", range(36))
def test_an_output_is_shortened_between_two_words(pad):
    """Half of a name, or of what stands in place of a value, is no name to ask. The lengths move over the cuts."""
    printed = "x" * pad + " db [user:SHOP_JWT_SECRET] refused;" * 60
    for short in (container.clipped(printed, 600, first=400), container.clipped(printed, 400)):
        assert len(short) <= 1003 and "refused" in short
        assert not start_dialogue.named(short, (), lambda: ["SHOP_JWT_SECRET"])


def test_an_output_without_a_white_space_keeps_its_end():
    assert container.clipped("y" * 900, 400) == "y" * 400 and container.clipped("short", 400) == "short"


def test_nothing_is_asked_where_nobody_reads_the_chat(person, monkeypatch):
    monkeypatch.delenv(egress.ANSWERS)
    seen, _, given = play(person, [stopped("SHOP_JWT_SECRET")])
    assert person.asked == [] and len(given) == 1 and seen["state"] == "ran"


def test_the_first_value_makes_the_vault_and_the_next_analysis_opens_it(person):
    vault.close()
    person.answers = ["jwt-value", "short", "long enough", "another one", "long enough", "long enough"]
    play(person, [stopped("SHOP_JWT_SECRET"), READY])
    assert vault.state() == "open" and not person.answers
    assert [item["ask"].get("password") for item in ui_dialogue.messages(person.project)["messages"] if item["kind"] == "ask"] == [
        None, "new", "new", "again", "new", "again"]
    assert "long enough" not in (person.shared / ui_dialogue.FILE).read_text()
    vault.close()
    person.answers = ["not this one", "long enough"]
    _, _, given = play(person, [READY], [{**START, "env": {"SHOP_JWT_SECRET": dynamic.USER_ENV}}])
    assert given == [({"SHOP_JWT_SECRET"}, {"SHOP_JWT_SECRET": "jwt-value"})]


def test_a_vault_made_in_the_app_while_the_chat_asks_for_one_is_opened_with_its_own_password(person):
    vault.close()

    def made_in_the_app():
        vault.unlock("made in the app")
        vault.close()
        return "long enough"
    person.answers = ["jwt-value", made_in_the_app, "long enough", "made in the app"]
    _, _, given = play(person, [stopped("SHOP_JWT_SECRET"), READY])
    assert person.asked[-1][3] == "La password non apre la cassaforte. Riprova." and not person.answers
    assert vault.state() == "open" and given[1][1] == {"SHOP_JWT_SECRET": "jwt-value"}


def test_a_vault_that_cannot_be_read_stops_no_start_and_stays_as_it_is(person):
    vault.close()
    person.shared.mkdir(exist_ok=True)
    vault.path().write_text("{}")
    person.answers = ["jwt-value"]
    _, _, given = play(person, [stopped("SHOP_JWT_SECRET"), READY])
    assert [text for _, text, *_ in person.asked] == ["Valore di SHOP_JWT_SECRET per api"]
    assert given[1][1] == {"SHOP_JWT_SECRET": "jwt-value"} and vault.path().read_text() == "{}"
    assert any("non riesce a leggere la cassaforte" in item["text"] for item in ui_dialogue.messages(person.project)["messages"])


def test_without_a_password_the_value_serves_this_analysis_alone(person):
    vault.close()
    person.answers = ["jwt-value", None]
    _, _, given = play(person, [stopped("SHOP_JWT_SECRET"), READY])
    assert given[1][1] == {"SHOP_JWT_SECRET": "jwt-value"} and not vault.path().exists()
    assert "jwt-value" not in "".join(path.read_text(errors="replace") for path in person.shared.rglob("*") if path.is_file())


def test_a_run_after_an_answer_that_does_not_start_keeps_what_the_visitor_explored(person):
    person.answers = list(PAIR.values())
    gone = {"kind": "app_not_started", "path": START["declared_in"], "root": "api", "detail": "npm run start in api ended: boom"}
    after, runs = {"state": "ran", "kept": 0, "apps": [{**START, "state": "not_started"}], "gaps": [gone]}, []

    def run(picks, choices, again=False):
        runs.append(again)
        return after if again else wall()
    seen, last = start_dialogue.explore(run, RECORD, [START], None, person.project, lambda: SOURCES)
    assert runs == [False, True] and last is after  # the run is told that it follows an answer (`app.record`)
    assert seen["apps"] == wall()["apps"] and seen["kept"] == 1
    assert seen["gaps"] == [*wall()["gaps"], gone]
    assert len(person.asked) == 2 and not any("non sono entrato" in text for text in said(person))


def test_two_starts_the_person_typed_are_each_asked_their_own(person):
    api = {**START, "declared_in": commands.FILE}
    gateway = {**api, "root": "api-gateway"}
    record = {"starts": [api, gateway], "units": [{"path": "api"}, {"path": "api-gateway"}]}

    def ended(start, text):
        return {"kind": "app_not_started", "path": commands.FILE, "root": start["root"],
                "detail": f"npm run start in {start['root']} ended: {text}"}
    outcomes, ran = [
        {"state": "ran", "kept": 0, "apps": [{**api, "state": "not_started"}, {**gateway, "state": "not_started"}],
         "gaps": [ended(api, "boom"), ended(gateway, "set SHOP_JWT_SECRET first")]},
        {"state": "ran", "kept": 1, "apps": [{**gateway, "state": "ready", "explored": {}}], "gaps": []}], []

    def run(picks, choices, again=False):
        ran.append([one["root"] for one in picks])
        return outcomes.pop(0)
    person.answers = ["jwt-value"]
    seen, _ = start_dialogue.explore(run, record, [api, gateway], None, person.project, lambda: SOURCES)
    assert [text for _, text, *_ in person.asked] == ["Valore di SHOP_JWT_SECRET per api-gateway"]
    assert list(commands.env_values(person.project)) == [commands.env_slot_key("starts", "api-gateway")]
    assert ran == [["api", "api-gateway"], ["api-gateway"]] and seen["gaps"] == [ended(api, "boom")]

    ready = [{**one, "state": "ready", "explored": {}} for one in (api, gateway)]
    met = {"state": "ran", "kept": 2, "apps": ready, "gaps": [{**wall()["gaps"][0], "path": commands.FILE, "root": "api-gateway"}]}
    person.answers, person.asked = [None], []
    start_dialogue.explore(lambda picks, choices, again=False: met, record, [api, gateway], None, person.project, lambda: SOURCES)
    assert [text for _, text, *_ in person.asked] == ["Utente per entrare in api-gateway"]


def test_the_gaps_of_the_pages_seen_as_a_visitor_leave_with_the_run_that_passed_the_login(person):
    first = wall(root="api")
    first = {**first, "gaps": [*first["gaps"], {"kind": "explore_page_failed", "path": "http://localhost:3000/", "root": "api",
                                                "detail": "http://localhost:3000/ returned HTTP 401"}]}
    person.answers = ["ada", "right"]
    seen, _, given = play(person, [first, READY])
    assert len(given) == 2 and seen["gaps"] == []


# --- what the vault holds, and a vault that stays closed ----------------------------------------------------------------

@pytest.mark.parametrize("first, answers, names", [(stopped("SHOP_JWT_SECRET"), ["jwt-value"], {"SHOP_JWT_SECRET"}),
                                                   (wall(), list(PAIR.values()), set(PAIR))])
def test_what_the_vault_holds_reaches_the_next_analyses_without_a_saved_choice(person, first, answers, names):
    vault.close()
    person.answers = [*answers, "long enough", "long enough"]
    play(person, [first, READY])
    assert commands.chosen(person.project) is None  # the person never pressed the button of the list
    person.asked = []
    _, _, given = play(person, [READY])
    assert person.asked == [] and [got for got, _ in given] == [names]
    vault.close()  # the next day: what the first run lacks can be in the closed vault, so its password comes first
    person.answers = ["long enough"]
    _, _, given = play(person, [first, READY])
    assert [text for _, text, *_ in person.asked] == ["Password della cassaforte di Daodan"]
    assert [got for got, _ in given] == [set(), names] and set(given[1][1]) == names


def test_the_first_question_of_an_analysis_starts_its_conversation(person):
    ui_dialogue.begin(person.project)
    ui_dialogue.say(person.project, "the analysis before")
    ui_dialogue.end(person.project)
    shown = []

    def early():
        shown.extend(item["text"] for item in ui_dialogue.messages(person.project)["messages"])
        return "early"
    person.answers = [early, None, "jwt-value"]
    play(person, [stopped("SHOP_JWT_SECRET"), READY], [{**START, "env": {"SHOP_TOKEN": dynamic.USER_ENV}}])
    assert shown == ["Valore di SHOP_TOKEN per api"]
    texts = [item["text"] for item in ui_dialogue.messages(person.project)["messages"]]
    assert {"Valore di SHOP_TOKEN per api", "Valore di SHOP_JWT_SECRET per api"} <= set(texts)


ASKED_FIRST = [{**START, "env": {"SHOP_TOKEN": dynamic.USER_ENV}}]  # a name with no value: with a closed vault, its password is asked first


@pytest.mark.parametrize("answers", [["not this", "nor this", "nor that"], [None]])
def test_a_vault_that_stays_closed_is_said_once_with_what_becomes_of_the_value(person, answers):
    vault.close()
    vault.unlock("long enough")
    vault.close()
    person.answers = [*answers, "early", "jwt-value"]
    _, _, given = play(person, [stopped("SHOP_JWT_SECRET"), READY], ASKED_FIRST)
    assert said(person).count(SHUT) == 1 and vault.state() == "memory"
    assert given[1] == ({"SHOP_TOKEN", "SHOP_JWT_SECRET"}, {"SHOP_TOKEN": "early", "SHOP_JWT_SECRET": "jwt-value"})


def test_two_new_passwords_that_never_agree_leave_the_vault_closed_and_the_chat_says_so(person):
    vault.close()
    person.answers = ["early", *["long enough", "another one"] * start_dialogue.PASSWORDS]
    _, _, given = play(person, [READY], ASKED_FIRST)
    assert said(person).count(SHUT) == 1 and not vault.path().exists() and given[0][1] == {"SHOP_TOKEN": "early"}


def test_who_does_not_repeat_the_new_password_is_not_asked_it_again(person):
    vault.close()
    person.answers = ["early", "long enough", None]
    play(person, [READY], ASKED_FIRST)
    assert passwords(person) == [None, "new", "again"] and said(person) == [SHUT]


def test_a_new_password_is_counted_as_the_vault_counts_it(person):
    vault.close()
    apart = "e\u0301" * (vault.LEAST_PASSWORD // 2)  # four letters with their accents apart: eight code points, four characters (NFC)
    person.answers = ["early", apart, apart, "long enough", "long enough"]
    _, _, given = play(person, [READY], ASKED_FIRST)
    assert passwords(person) == [None, "new", "new", "new", "again"] and vault.state() == "open"
    assert person.asked[2][3] == f"Servono almeno {vault.LEAST_PASSWORD} caratteri." and given[0][1] == {"SHOP_TOKEN": "early"}


@pytest.mark.parametrize("new", ["short", "long enough"])
def test_a_vault_set_aside_while_the_chat_asks_for_its_password_has_a_new_one_written_twice(person, new):
    vault.close()
    vault.unlock("the one forgotten")
    vault.close()

    def set_aside():  # «Password dimenticata» in the App, then an answer to the question still waiting in the chat
        vault.restart()
        return new
    person.answers = [set_aside, "long enough", "long enough", "early"]
    _, _, given = play(person, [READY], ASKED_FIRST)
    assert passwords(person) == ["open", "new", "again", None] and vault.state() == "open"
    assert given == [({"SHOP_TOKEN"}, {"SHOP_TOKEN": "early"})]


@pytest.mark.parametrize("error", [MemoryError("Not enough memory to derive key"), PermissionError(13, "refused")])
def test_a_vault_that_cannot_be_opened_stops_no_start(person, monkeypatch, error):
    def refuse(password):
        raise error
    vault.close()
    monkeypatch.setattr(vault, "unlock", refuse)
    person.answers = ["jwt-value", "long enough", "long enough"]
    seen, _, given = play(person, [stopped("SHOP_JWT_SECRET"), READY])
    assert seen["apps"][0]["state"] == "ready" and given[1][1] == {"SHOP_JWT_SECRET": "jwt-value"}
    assert said(person).count(SHUT) == 1


def test_a_vault_that_cannot_be_written_stops_no_start_and_keeps_here_what_it_held(person, monkeypatch):
    vault.close()
    vault.unlock("long enough")
    commands.set_env_values(person.project, [{"kind": "starts", "root": "api", "values": {"SHOP_REGION": "eu"}}])

    def full(*parts):
        raise OSError(28, "No space left on device")
    monkeypatch.setattr(vault, "_write", full)
    person.answers = ["jwt-value"]
    seen, _, given = play(person, [stopped("SHOP_JWT_SECRET"), READY])
    assert seen["apps"][0]["state"] == "ready" and said(person).count(SHUT) == 1
    assert given[1][1] == {"SHOP_REGION": "eu", "SHOP_JWT_SECRET": "jwt-value"}


def test_a_vault_another_program_holds_for_an_instant_keeps_its_key_and_gets_the_value(person, monkeypatch):
    vault.close()
    vault.unlock("long enough")
    commands.set_env_values(person.project, [{"kind": "starts", "root": "api", "values": {"SHOP_REGION": "eu"}}])
    state, busy = vault.state, []

    def read():
        if busy:
            busy.clear()
            raise PermissionError(13, "the file is in use")  # a backup, a copy, an antivirus
        return state()
    monkeypatch.setattr(vault, "state", read)

    def given_while_busy():
        busy.append(True)
        return "jwt-value"
    person.answers = [given_while_busy]
    _, _, given = play(person, [stopped("SHOP_JWT_SECRET"), READY])
    both = {"SHOP_REGION": "eu", "SHOP_JWT_SECRET": "jwt-value"}
    assert given[1][1] == both and vault.state() == "open"
    assert commands.env_values(person.project)[commands.env_slot_key("starts", "api")] == both
