"""CI diagnostics use the Bash and Make syntax trees. Only the Compose model resolves services."""
from daodan.core.languages import _treesitter
from daodan.core.premap import compose, mercury_ci


def test_shell_words_and_shebang_select_commands():
    files = {"start": "#!/usr/bin/env -S bash -eu\nsudo MODE=ci docker 'compose' up api\n",
             "other": "#!/usr/bin/python\nprint('docker compose up')\n"}
    script = "# docker compose up\necho 'docker compose up'\n./other\n./start\n"
    assert not compose.mentions(script)
    starts, gaps = compose.started("ci", script, ".", files.get)
    assert starts == [("start", ["MODE=ci", "docker", "compose", "up", "api"])]
    assert not gaps


def test_a_shebang_requires_a_single_interpreter_invocation():
    assert compose._shell_script("#!/usr/bin/env -S 'bash' -eu\n")
    assert not compose._shell_script("#!/usr/bin/env -S bash && echo python\n")
    assert not compose._shell_script("#!/usr/bin/env -S $(echo bash)\n")


def test_make_diagnostic_uses_recipe_commands_and_prerequisites():
    files = {"Makefile": "ENGINE ?= docker\ncheck: start\nstart:\n\t@$(ENGINE) 'compose' up api\n"
                         "docs:\n\techo 'docker compose up' # docker-compose up\n"}
    assert not compose.makes("ci", "make docs", ".", files.get)
    [gap] = compose.makes("ci", "make check", ".", files.get)
    assert gap["path"] == "Makefile#start" and "Makefile:4" in gap["detail"]
    assert "CI step" in gap["remedy"]


def test_a_computed_recipe_program_is_a_gap():
    files = {"Makefile": "TOOL = $(shell echo docker)\nrun:\n\t$(TOOL) compose up\n"}
    [gap] = compose.makes("ci", "make run", ".", files.get)
    assert gap["kind"] == "compose_not_read" and "computes the program" in gap["detail"] and gap["remedy"]


def test_missing_syntax_support_has_a_remedy(monkeypatch):
    parser = _treesitter.get_parser
    files = {"Makefile": "run:\n\tdocker compose up\n"}
    for language in ("make", "bash"):
        monkeypatch.setattr(_treesitter, "get_parser", lambda name: None if name == language else parser(name))
        starts, gaps = compose.started("ci", "make run", ".", files.get)
        assert not starts
        [gap] = gaps
        assert gap["kind"] == "source_unavailable" and language in gap["detail"].lower() and gap["remedy"]


def test_gitlab_compose_diagnostic_ignores_shell_comments_and_arguments():
    pipeline = {"test": {"script": ["# docker compose up", "echo 'docker-compose up'", ["docker 'compose' up db"]]}}
    _, gaps = mercury_ci._gitlab(mercury_ci.GITLAB, pipeline)
    [gap] = gaps
    assert gap["kind"] == "compose_not_read" and "'compose' up db" in gap["detail"]


def test_a_script_a_step_reaches_twice_or_that_runs_itself_is_read_once():
    files = {"scripts/ci.sh": "./scripts/a.sh\n./scripts/b.sh\ndocker compose up db\n./scripts/ci.sh\n",
             "scripts/a.sh": "./scripts/d.sh\n", "scripts/b.sh": "./scripts/d.sh\n",
             "scripts/d.sh": "docker compose up api\n"}
    starts, gaps = compose.started("ci", "./scripts/ci.sh", ".", files.get)
    assert [(entry["declared_in"], entry["argv"]) for entry in compose.facts(starts, ".")] == [
        ("scripts/ci.sh", ["docker", "compose", "up", "db"]), ("scripts/d.sh", ["docker", "compose", "up", "api"])]
    assert not gaps


def test_a_script_two_scripts_run_is_read_past_the_one_that_does_not_change_folder_in_either_order():
    """`a.sh` changes folder, `b.sh` does not, and both run `common.sh`: its `up` runs where the step runs, through
    `b.sh`, and `a.sh` is a gap, whichever of them the step runs first."""
    files = {"a.sh": "cd sub\n./scripts/common.sh\n", "b.sh": "./scripts/common.sh\n",
             "scripts/common.sh": "docker compose up -d db\n"}
    for script in ("./a.sh\n./b.sh\n", "./b.sh\n./a.sh\n"):
        starts, gaps = compose.started("ci", script, ".", files.get)
        assert starts == [("scripts/common.sh", ["docker", "compose", "up", "-d", "db"])]
        assert [(gap["kind"], gap["path"]) for gap in gaps] == [("compose_not_read", "a.sh")]
