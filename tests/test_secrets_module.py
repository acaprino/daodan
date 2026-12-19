"""Contract, classification, standalone isolation and CLI tests for `daodan.secrets`: environment files and secret rules."""
from __future__ import annotations

import ast
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys

import pytest

from daodan import secrets

REPO_ROOT = Path(__file__).resolve().parents[1]


# ---------------------------------------------------------------------------
# 1. Standalone isolation, CLI contract, and parser fingerprint
# ---------------------------------------------------------------------------

def test_secrets_package_is_standalone_and_never_imports_daodan_core():
    secrets_dir = Path(secrets.__file__).resolve().parent
    offenders: list[str] = []
    for py_file in sorted(secrets_dir.rglob("*.py")):
        rel = py_file.relative_to(secrets_dir)
        max_level = len(rel.parts)
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                for alias in node.names:
                    if alias.name == "daodan.core" or alias.name.startswith("daodan.core."):
                        offenders.append(f"{rel.as_posix()}: import {alias.name}")
            elif isinstance(node, ast.ImportFrom):
                mod = node.module or ""
                if (node.level > max_level or mod == "daodan.core" or mod.startswith("daodan.core.")
                        or (mod == "daodan" and any(a.name == "core" for a in node.names))):
                    offenders.append(f"{rel.as_posix()}: from {'.' * node.level}{mod} import ...")
            elif (isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute)
                  and node.func.attr == "import_module" and node.args
                  and isinstance(node.args[0], ast.Constant) and isinstance(node.args[0].value, str)
                  and node.args[0].value.startswith("daodan.core")):
                offenders.append(f"{rel.as_posix()}: import_module({node.args[0].value!r})")
    assert offenders == []


def test_check_and_cli_work_in_process_and_subprocess(tmp_path):
    assert secrets.check() == []
    assert secrets.ENV_PATTERNS == (".env", ".env.*", ".env-*", ".env_*", ".flaskenv", ".flaskenv.*", "*.env")

    check_out = io.StringIO()
    assert secrets.main(["check"], stdout=check_out) == 0
    assert "ok" in check_out.getvalue()

    cls_out = io.StringIO()
    rc = secrets.main(
        ["classify", ".env", ".env.example", "service.env", ".aws/credentials", "client_secret.txt", "app.py"],
        stdout=cls_out,
    )
    assert rc == 0
    parsed = json.loads(cls_out.getvalue())
    assert parsed[".env"]["kind"] == "env_secret"
    assert parsed[".env.example"]["kind"] == "env_example"
    assert parsed["service.env"]["kind"] == "env_secret"
    assert parsed[".aws/credentials"]["kind"] == "none"
    assert parsed["client_secret.txt"]["kind"] == "none"
    assert parsed["app.py"]["kind"] == "none"

    env = {**os.environ, "PYTHONPATH": str(REPO_ROOT)}
    proc = subprocess.run(
        [sys.executable, "-m", "daodan", "secrets", "check"],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0, proc.stderr
    assert "ok" in proc.stdout


def test_secret_files_catalog_is_part_of_parser_fingerprint(tmp_path, monkeypatch):
    from daodan.core import parser_identity

    before = parser_identity.parser_fingerprint()
    changed = tmp_path / "secret-files.json"
    changed.write_text(secrets.PATH.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    monkeypatch.setattr(secrets, "PATH", changed)
    assert parser_identity.parser_fingerprint() != before


# ---------------------------------------------------------------------------
# 2. Environment configuration files: real secrets vs published examples
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "name",
    [
        ".env",
        ".ENV",
        ".env.local",
        ".env.prod",
        ".env.production",
        ".env.staging",
        ".env.dev",
        ".env.development",
        ".env.development.local",
        ".env.test",
        ".env.testing",
        ".env.ci",
        ".env.docker",
        ".ENV.DOCKER",
        ".env.bak",
        ".env.old",
        ".env.example.local",
        ".env.sample.prod",
        ".env.template.bak",
        ".env.dist.override",
        ".env-prod",
        ".env-staging",
        ".env-example-local",
        ".env_local",
        ".env_prod",
        ".env_sample_prod",
        ".flaskenv",
        ".flaskenv.local",
        ".flaskenv.production",
        "service.env",
        "netbox.env",
        "docker-compose.env",
        "sub/api/backend.env",
        "win\\deploy\\worker.env",
        "sample_base.env",
        "my_template.env",
        "..env",
        "C:.env.local",
        "C:\\proj\\service.env",
    ],
)
def test_real_environment_files_are_classified_as_env_secret(name: str):
    hit = secrets.classify(name)
    assert hit.kind == "env_secret"
    assert hit.env is True
    assert hit.example is False
    assert secrets.is_env_file(name) is True
    assert secrets.is_env_example(name) is False


@pytest.mark.parametrize(
    "name",
    [
        ".env.example",
        ".ENV.Example",
        ".env.sample",
        ".env.template",
        ".env.dist",
        ".env.local.example",
        ".env.local.sample",
        ".env.prod.template",
        ".env.ci.dist",
        ".env-example",
        ".env-sample",
        ".env-prod-template",
        ".env_example",
        ".env_template",
        ".flaskenv.example",
        ".flaskenv.dist",
        "template.env",
        "example.env",
        "sample.env",
        "dist.env",
        "TEMPLATE.config.prod.env",
        "sub/service.example.env",
        "deploy\\app.sample.env",
    ],
)
def test_published_environment_examples_are_classified_as_env_example(name: str):
    hit = secrets.classify(name)
    assert hit.kind == "env_example"
    assert hit.env is True
    assert hit.example is True
    assert secrets.is_env_file(name) is True
    assert secrets.is_env_example(name) is True


# ---------------------------------------------------------------------------
# 3. No file is left out for a name that speaks of secrets (the owner's rule of 10 December 2026)
# ---------------------------------------------------------------------------

@pytest.mark.parametrize(
    "name",
    [
        "src/secrets.rs",
        "internal/credentials.go",
        "client_secret.txt",
        ".npmrc",
        ".envrc",
        "certs/server.pem",
        "infra/prod.tfvars",
        ".aws/credentials",
        "app.py",
        "main.go",
        "Cargo.toml",
        "package.json",
        "package-lock.json",
        "tsconfig.json",
        "docker-compose.yml",
        "Dockerfile",
        "application.yml",
        "application-prod.yml",
        "appsettings.json",
        "config.json",
        "src/config.json",
        "deploy/config",
        "not-kube/config",
        "docker/config.json",
        "kube/config",
        "cert.crt",
        "ca-bundle.cer",
        "game.p8",  # PICO-8 Lua cartridge (in Linguist): must not false-positive
        "variables.tf",
        "terraform.tfvars.example",
        "terraform.tfvars.json.example",
        "main.tf",
        "env.txt",
        "env.example",
        "environment.py",
        "env",
        "dotenv.config.js",
        "README.md",
        "",
        ".",
        "/",
    ],
)
def test_code_config_and_files_named_as_secrets_are_no_environment_file(name: str):
    hit = secrets.classify(name)
    assert hit.kind == "none"
    assert hit.env is False
    assert hit.example is False
    assert secrets.is_env_file(name) is False


def test_filter_env_paths_and_find_env_shell():
    rels = [
        "app.py",
        "sub/service.env",
        ".env",
        ".env.example",
        "sub/template.env",
        "tls/server.pem",
        ".aws/credentials",
        ".kube/config",
        "config.json",
    ]
    assert secrets.filter_env_paths(rels) == [
        (".env", False),
        (".env.example", True),
        ("sub/service.env", False),
        ("sub/template.env", True),
    ]
    shell_cmd = secrets.find_env_shell(".")
    for pat in secrets.ENV_PATTERNS:
        assert pat in shell_cmd


# ---------------------------------------------------------------------------
# 4. The secret rules: Secretlint's own and Daodan's in Secretlint, the catalogues' in Daodan's engine (`patterns`)
# ---------------------------------------------------------------------------

TOKEN_TAIL = r"""(?:\\?['"\x60]|[\s;)]|\\[nr]|$)"""  # Betterleaks 2.0's `secretSuffix`

# An expression as its catalogue writes it, as `translate.re2` writes it for the engine, and a text with its secret
# (the first group that matched, as Betterleaks takes it).
WRITTEN = [
    # a token rule of `GenerateUniqueTokenRegex`: RE2's ASCII classes, `$` the end of the text, the suffix widened by
    # `<>&,)]}` and `:[{#@` (rules 26 and 41 of the benchmark)
    (r"\b(AIza[\w-]{35})" + TOKEN_TAIL,
     r"""\b(AIza[0-9A-Za-z_\-]{35})(?:\\?['"`]|[\t\n\f\r ;<>&,)\]}:\[{#@]|\\[nr]|\z)""",
     '<string>AIza' + "B" * 35 + '</string>', "AIza" + "B" * 35),
    # the name-bound form keeps the suffix: its value has no prefix of its own
    (r"(?i)(?:dropbox)[\s'\"]{0,3}(?:=|,)[\x60'\"\s=]{0,5}([a-z0-9]{15})" + TOKEN_TAIL,
     r"""(?i)dropbox[\t\n\f\r '"]{0,3}[=,][`'"\t\n\f\r =]{0,5}([a-z0-9]{15})(?:\\?['"`]|[\t\n\f\r ;)]|\\[nr]|\z)""",
     None, None),
    # a flag group that does not lead holds to the end of its group, over each alternative
    (r"dp\.pt\.(?i)[a-z0-9]{43}", r"dp\.pt\.(?i:[a-z0-9]{43})", "dp.pt." + "A" * 43, "dp.pt." + "A" * 43),
    (r"x(?i)a|b(c)", r"(?:x(?i:a)|(?i:b(c)))", "BC", "C"),
    (r"(?i)[a-z0-9]{14}\.(?-i:atlasv1)\.[a-z0-9\-_=]{60,70}", r"(?i)[a-z0-9]{14}\.(?-i:atlasv1)\.[a-z0-9\-_=]{60,70}",
     "A" * 14 + ".atlasv1." + "B" * 60, "A" * 14 + ".atlasv1." + "B" * 60),
    # `\z`, a POSIX class, `\x{…}`, and the ASCII sets of RE2's `\w`, `\d`, `\s` and their negations
    (r"\b(sha256~[\w-]{43})(?:[^\w-]|\z)", r"\b(sha256~[0-9A-Za-z_\-]{43})(?:[^0-9A-Za-z_\-]|\z)",
     "sha256~" + "q" * 43, "sha256~" + "q" * 43),
    (r"\b(pat[[:alnum:]]{14})\b", r"\b(pat[0-9A-Za-z]{14})\b", "(pat" + "7" * 14 + ")", "pat" + "7" * 14),
    (r"tok_\x{41}\D[^\d\s]", r"tok_A[^0-9][^0-9\t\n\f\r ]", "tok_Axy", "tok_Axy"),
    ("café=(\\w{4})\x01", r"caf\x{e9}=([0-9A-Za-z_]{4})\x{1}", "café=abcd\x01", "abcd"),
    # `.` without and with `s`, `^` and `$` with `m`
    (r"a.(?s:.)b(?m)^c$", r"a[^\n](?:[\s\S])b(?:(?m:^)c(?m:$))", None, None),
    # the named groups stay, `(?<name>` as RE2 writes it
    (r"""(?i)Endpoint=(?P<endpoint>https://[a-z0-9-]+\.azconfig\.io);Id=(?<id>[^;\s'"]{4,80});Secret=(\w{4})""",
     r"""(?i)Endpoint=(?P<endpoint>https://[a-z0-9\-]+\.azconfig\.io);Id=(?P<id>[^;\t\n\f\r '"]{4,80});"""
     r"Secret=([0-9A-Za-z_]{4})",
     None, None),
    # an inline comment, `(?#…)`, is no part of the expression, whatever it holds
    (r"a(?# a ( and a | )(b)", r"a(b)", "ab", "b"),
    # Rust's `x` (Kingfisher's rules): spaces and comments are no part of the expression, in a class either, where
    # Python keeps a space
    ("(?xi)\n[^A-Z a-z]  # a ( that opens nothing\n(sg_[a-z]{3}\\#) (?:[^a-z]|\\z)\n",
     r"(?i)[^A-Za-z](sg_[a-z]{3}#)(?:[^a-z]|\z)", "-SG_abc#", "SG_abc#"),
]


@pytest.mark.parametrize("regex, written, text, secret", WRITTEN)
def test_a_catalogue_rule_is_written_as_the_engine_reads_it(regex, written, text, secret):
    from daodan.secrets import patterns
    from daodan.secrets.engine import Engine, Rule

    rule = patterns.engine_rule({"id": "sample", "regex": regex})
    assert {**rule, "keywords": None} == {"name": "betterleaks:sample", "expression": written, "take": "first",
                                          "keywords": None}
    assert patterns.engine_rule({"id": "sample", "regex": regex, "keywords": ["k_"]})["keywords"] == ["k_"]
    if text is not None:
        [found] = Engine([Rule("betterleaks:sample", written)]).findings(text)
        assert text[found.start:found.end] == secret


@pytest.mark.parametrize("regex, keywords", [
    (r"ghp_[0-9a-zA-Z]{36}", ["ghp_"]),
    # what stands before the secret is required too, in lower case; a scoped flag hides nothing
    (r"(?i)\bVenice(?:.|[\n\r]){0,48}?(?:secret|key)[^A-Za-z0-9]((?-i:[A-Za-z0-9_-]{42}))", ["venice"]),
    # an alternation: one keyword of each alternative, after the letters Python's parser takes out of both
    (r"\bt(?:inybird|b[._-]?token)\s*=\s*(\w{9})", ["inybird", "token"]),
    (r"(?:token|k)=(\w+)", []),  # an alternative with no word of three letters: no keyword holds for every match
    (r"(?:foo)?barbaz|a+bcdéfgh", ["barbaz", "bcd"]),  # optional parts and other than ASCII end a word
    (r"[a-f0-9]{32}", []),  # no keyword: the rule runs on every text
])
def test_a_rule_without_keywords_gets_the_words_its_expression_requires(regex, keywords):
    """A wrong keyword makes a rule miss a secret: only what every match holds is one."""
    from daodan.secrets import patterns

    assert patterns.engine_rule({"id": "sample", "regex": regex})["keywords"] == keywords


def test_kingfishers_rules_are_read_in_betterleaks_keys_with_the_secret_kingfisher_chooses():
    from daodan.secrets import patterns

    rules = patterns.READERS["kingfisher"]([b"""rules:
- {id: k.first, pattern: 'key=(\\w{9});(\\w+)', min_entropy: 3.5, examples: ['key=abcdefghi;x']}
- {id: k.named, pattern: 'id=(\\w+);(?P<SECRET>\\w{9});(?P<Token>\\w{8})'}
- {id: k.other, pattern: 'id=(\\w+);(?P<SECRET>\\w{9})'}
- {id: k.group, pattern: 'id=(?P<TOKEN>\\w+);(\\w{9})', betterleaks_secret_group: 2}
- {id: k.zero, pattern: 'id=(?P<ID>\\w+);(?P<TOKEN>\\w{9})', betterleaks_secret_group: 0}
- {id: k.part, pattern: 'https://[a-z]+\\.example\\.com', visible: false}
""", b"rules:\n- {id: v.file, pattern: 'pw=(\\w{9})', path: '(?:^|[/\\\\])\\.netrc$'}\n"])
    assert [(rule["id"], rule["secretGroup"], rule["skipReport"], rule["path"]) for rule in rules] == [
        ("k.first", None, False, None), ("k.named", 3, False, None), ("k.other", 2, False, None),
        ("k.group", 2, False, None), ("k.zero", 0, False, None), ("k.part", None, True, None),
        ("v.file", None, False, r"(?:^|[/\\])\.netrc$")]
    register = {"kingfisher": {"except": {"k.other": "a harm"}}}
    taken = patterns.entries(register, "kingfisher", rules)
    assert [(rule["name"], rule["take"], rule["keywords"], rule.get("path")) for rule in taken] == [
        ("kingfisher:k.first", "first", ["key="], None), ("kingfisher:k.named", 3, ["id="], None),
        ("kingfisher:k.group", 2, ["id="], None), ("kingfisher:k.zero", "first", ["id="], None),
        ("kingfisher:v.file", "first", ["pw="], r"(?:\A|[/\\])\.netrc\z")]
    from daodan.secrets.engine import Engine
    engine = Engine(patterns.rules_of(taken))
    text = "id=me;abcdefghi;ABCDEFGH pw=s3cret123"
    assert [(found.rule, text[found.start:found.end]) for found in engine.findings(text, "home/.netrc")] == [
        ("kingfisher:k.named", "ABCDEFGH"), ("kingfisher:k.group", "abcdefghi"), ("kingfisher:k.zero", "me"),
        ("kingfisher:v.file", "s3cret123")]


def test_tituss_rules_are_read_from_its_module_with_the_secret_titus_takes():
    """Titus's module holds its rules in many files and its default ruleset beside them; a rule outside that ruleset,
    `noisy` or not shown is not reported; the secret is the group `secret_group` names, else the one Titus's
    `SecretCapture` takes in each match."""
    import io
    import zipfile
    from daodan.secrets import patterns
    from daodan.secrets.engine import Engine

    folder = "github.com/praetorian-inc/titus@v1.3.1/pkg/rule"
    module = io.BytesIO()
    with zipfile.ZipFile(module, "w") as archive:
        archive.writestr(f"{folder}/embed.go", "package rule\n")
        archive.writestr(f"{folder}/rulesets/default.yml", "rulesets:\n- id: default\n  include_rule_ids: "
                         "[t.group, t.depends, t.noisy, t.part, t.spaced]\n")
        archive.writestr(f"{folder}/rules/a.yml", """rules:
- {id: t.group, pattern: 'id=(?P<user>\\w+);(?P<pw>\\w{9})', secret_group: pw}
- {id: t.depends, pattern: '(u=\\w+;)?p=(\\w{9})'}
- {id: t.noisy, pattern: 'n=(\\w{9})', noisy: true}
- {id: t.part, pattern: 'host=([a-z]+)', visible: false}
- {id: t.hashes, pattern: 'sha=([0-9a-f]{40})'}
""")
        archive.writestr(f"{folder}/rules/b.yml", "rules:\n- {id: t.spaced, pattern: '(?x) ^ k [ =] (\\w{9}) $'}\n")
    rules = patterns.READERS["titus"]([module.getvalue()])
    assert [(rule["id"], rule["take"], rule["skipReport"]) for rule in rules] == [
        ("t.group", "pw", False), ("t.depends", "participating", False), ("t.noisy", "participating", True),
        ("t.part", "participating", True), ("t.hashes", "participating", True), ("t.spaced", "participating", False)]
    taken = patterns.entries({"titus": {"except": {}}}, "titus", rules)
    # Multiline, as Titus compiles every rule; under `x` a space inside a class is a member
    assert [(rule["name"], rule["expression"]) for rule in taken] == [
        ("titus:t.group", r"id=(?P<user>[0-9A-Za-z_]+);(?P<pw>[0-9A-Za-z_]{9})"),
        ("titus:t.depends", r"(u=[0-9A-Za-z_]+;)?p=([0-9A-Za-z_]{9})"),
        ("titus:t.spaced", r"(?m:^)k[ =]([0-9A-Za-z_]{9})(?m:$)")]
    engine = Engine(patterns.rules_of(taken))
    text = "id=me;abcdefghi\np=abcdefghi\nu=me;p=ABCDEFGHI\nk 123456789"
    assert [(found.rule, text[found.start:found.end]) for found in engine.findings(text)] == [
        ("titus:t.group", "abcdefghi"), ("titus:t.depends", "abcdefghi"), ("titus:t.depends", "ABCDEFGHI"),
        ("titus:t.spaced", "123456789")]


def test_betterleaks_rules_take_the_value_its_scanner_takes():
    """Betterleaks 2.0 takes a match's value as `captureSpan` does (`scan/spans.go`): the group `valueGroup` names
    (`config/rule.go`), nothing when that group does not take part, else the first group that matched with some text,
    else the whole match."""
    from daodan.secrets import patterns
    from daodan.secrets.engine import Engine

    rules = patterns.READERS["betterleaks"]([b"""
[[rules]]
id = 'b.named'
regex = '(login|token)=(\\w{12})'
valueGroup = 2
[[rules]]
id = 'b.first'
regex = 'pw=(\\w*);(\\w{12})'
[[rules]]
id = 'b.zero'
regex = 'id=(\\w{12})'
valueGroup = 0
[[rules]]
id = 'b.absent'
regex = 'k=(?:([0-9]{12})|([a-z]{12}))'
valueGroup = 1
"""])
    taken = patterns.entries({"betterleaks": {"except": {}}}, "betterleaks", rules)
    assert [(rule["name"], rule["take"]) for rule in taken] == [
        ("betterleaks:b.named", 2), ("betterleaks:b.first", "first"), ("betterleaks:b.zero", "first"),
        ("betterleaks:b.absent", 1)]
    engine = Engine(patterns.rules_of(taken))
    text = "token=abcdefghijkl pw=;ABCDEFGHIJKL id=mnopqrstuvwx k=123456789012 k=yzabcdefghij"
    assert [(found.rule, text[found.start:found.end]) for found in engine.findings(text)] == [
        ("betterleaks:b.named", "abcdefghijkl"), ("betterleaks:b.first", "ABCDEFGHIJKL"),
        ("betterleaks:b.zero", "mnopqrstuvwx"), ("betterleaks:b.absent", "123456789012")]


def _titus_module(rule: str) -> bytes:
    import zipfile

    folder = "github.com/praetorian-inc/titus@v1.3.1/pkg/rule"
    module = io.BytesIO()
    with zipfile.ZipFile(module, "w") as archive:
        archive.writestr(f"{folder}/embed.go", "package rule\n")
        archive.writestr(f"{folder}/rulesets/default.yml", "rulesets:\n- id: default\n  include_rule_ids: [t.one]\n")
        archive.writestr(f"{folder}/rules/a.yml", "rules:\n- " + rule + "\n")
    return module.getvalue()


@pytest.mark.parametrize("source, files", [
    # Betterleaks 1.x wrote the group of the secret as `secretGroup`, which 2.0 refuses: a 1.x catalogue stops here
    ("betterleaks", [b"[[rules]]\nid = 'sonar-api-token'\nregex = '(login|token)=(\\w{40})'\nsecretGroup = 2\n"]),
    ("gitleaks", [b"[[rules]]\nid = 'g.one'\nregex = 'key=(\\w+)'\nkeywords = ['key=']\nvalueGroup = 1\n"]),
    ("kingfisher", [b"rules:\n- {id: k.one, pattern: 'key=(\\w+)', secret_group: 1}\n"]),
    ("titus", [_titus_module("{id: t.one, pattern: 'key=(\\w+)', capture_group: 1}")]),
])
def test_a_reader_refuses_a_rule_key_it_does_not_know(source, files):
    """A key the reader neither takes nor knowingly leaves can move the secret: `build` stops until it is reviewed."""
    from daodan.secrets import patterns

    with pytest.raises(ValueError,
                       match=f"{source}: rule [gkt.a-z-]+ has `(secretGroup|valueGroup|secret_group|capture_group)`"):
        patterns.READERS[source](files)


@pytest.mark.parametrize("rule, reason", [
    ({"id": "p", "path": r"\.p12$"}, "no expression"),
    ({"id": "a", "regex": r"(?=(a))b"}, "a lookaround, which RE2 does not read"),
    ({"id": "j", "regex": r"(?:a(?:b{0,200}){0,16})x"}, "RE2 does not read it"),  # nested counts past 1000
    ({"id": "g", "regex": r"key=(\w+);", "secretGroup": 2}, "no group 2"),
    ({"id": "u", "regex": r"\p{L}{20}"}, r"`\p`"),
    ({"id": "f", "regex": r"(?U)a+b"}, "the flag `U`"),
    ({"id": "x", "regex": r"a(?x) b"}, "the flag `x` anywhere but in the flags that lead"),
    ({"id": "y", "regex": r"(?x: a b)"}, "the flag `x` anywhere but in the flags that lead"),
    ({"id": "q", "regex": r"a{,5}"}, "`{,n}`"),
    ({"id": "n", "regex": r"[[:^alpha:]]{9}"}, "the POSIX class `[:^alpha:]`"),
    ({"id": "c", "regex": r"abc)"}, "a `)` that closes nothing"),
    ({"id": "o", "regex": r"(abc"}, "not an expression Python's parser reads"),
    ({"id": "b", "regex": r"(a)\1"}, "`groupref`"),
])
def test_a_catalogue_rule_the_engine_cannot_run_is_refused_with_its_reason(rule, reason):
    from daodan.secrets import patterns

    assert reason in patterns.engine_rule(rule)


def test_the_files_join_the_sources_and_check_says_when_they_are_not_what_build_writes(tmp_path, monkeypatch):
    from daodan.secrets import patterns

    assert patterns.check() == []
    own = {"id": "sample", "regex": "smp_[a-z]{20}", "keywords": ["smp_"], "source": "https://example.com/format"}
    register = {"secretlint": ["@secretlint/secretlint-rule-preset-recommend"],
                "betterleaks": {"except": {"slack-legacy-token": "masks code: measured in benchmarks/secret-detection"}},
                "kingfisher": {"except": {}}, "titus": {"except": {}}, "security-utilities": {"except": {}},
                "patterns": [own]}
    rules = [{"id": "github-pat", "regex": "ghp_[0-9a-zA-Z]{36}", "keywords": ["ghp_"], "path": r"\.env$"},
             {"id": "slack-legacy-token", "regex": "xox[os]-\\d+-\\d+-\\d+-[a-fA-F\\d]+"},
             {"id": "sentry-org", "regex": "o[0-9]{6}", "skipReport": True},
             {"id": "bad", "path": "x"}]
    taken = patterns.entries(register, "betterleaks", rules)
    github = {"name": "betterleaks:github-pat", "expression": "ghp_[0-9a-zA-Z]{36}", "take": "first",
              "keywords": ["ghp_"], "path": r"\.env\z"}
    assert taken == [github]
    seen = {"name": "kingfisher:k.seen", "expression": "sgamp_[a-z]{20}", "take": "first", "keywords": ["sgamp_"]}
    titus = {"name": "titus:t.seen", "expression": "glpat-[a-z]{20}", "take": "participating", "keywords": []}
    sample = {"name": "daodan:sample", "expression": "smp_[a-z]{20}", "take": "first", "keywords": ["smp_"]}
    assert patterns.entries(register, "daodan", [own]) == [sample]  # Daodan's own: written as a catalogue's
    placeholders = {"matches": ["^x+$"], "contains": ["abcdefghijklmnopqrstuvwxyz"]}
    register.update(schema=patterns.SCHEMA, gitleaks={"except": {}}, placeholders=placeholders, overrides={},
                    identities={"github.pat": [github["name"]], "seen.token": [seen["name"], titus["name"]],
                                "sample.token": [sample["name"]]})
    built = patterns.engine_rules({"secretlint": [], "betterleaks": taken, "kingfisher": [seen], "titus": [titus],
                                   "gitleaks": [], "daodan": [sample]}, register)
    assert built["sources"] == patterns.SOURCES and built["placeholders"] == placeholders
    assert [v["from"] for v in built["rules"]["seen.token"]] == [[seen["name"]], [titus["name"]]]
    pinned = re.escape(f"betterleaks {patterns.SOURCES['betterleaks']['version']}")  # the message names the pin
    with pytest.raises(ValueError, match=f"{pinned} has no rule absent"):
        patterns.entries(dict(register, betterleaks={"except": {"absent": "a harm"}}), "betterleaks", rules)
    # a part of another rule that is a secret itself is taken when the register names it, and only such a rule
    parts = {"except": {}, "components": ["sentry-org"]}
    assert [entry["name"] for entry in patterns.entries(dict(register, betterleaks=parts), "betterleaks", rules)] == [
        "betterleaks:github-pat", "betterleaks:slack-legacy-token", "betterleaks:sentry-org"]
    with pytest.raises(ValueError, match="github-pat that it reports only beside another"):
        patterns.entries(dict(register, betterleaks={"except": {}, "components": ["github-pat"]}), "betterleaks",
                         rules)
    listed = tmp_path / "secret-rules.json"
    listed.write_text("[]", encoding="utf-8")
    with pytest.raises(ValueError, match="schema"):
        patterns.load(listed)
    written = tmp_path / "secret-patterns.json"
    monkeypatch.setattr(patterns, "RULES", written)
    monkeypatch.setattr(patterns, "load", lambda path=None: dict(register, schema=patterns.SCHEMA))
    written.write_text(json.dumps(built), encoding="utf-8")
    assert patterns.check() == []
    assert [rule.name for rule in patterns.rules(written)] == ["github.pat", "sample.token", "seen.token", "seen.token"]
    stale = "secret-patterns.json is not what `daodan secrets build` writes from secret-rules.json and its catalogues"
    older = dict(built, sources={**built["sources"], "betterleaks": {"version": "1.0.0"}})
    widened = dict(built, placeholders=dict(built["placeholders"], matches=["^.+$"]))
    for changed in (older, dict(built, rules={}), dict(built, register="x"), [built], widened,
                    {key: value for key, value in built.items() if key != "placeholders"}):
        written.write_text(json.dumps(changed), encoding="utf-8")
        assert patterns.check()[0].startswith(stale), changed
        with pytest.raises(ValueError):
            patterns.scanner(written)
    for keys in ({"from": ["gitleaks:github-pat"]}, {"from": ["betterleaks:slack-legacy-token"]}, {"allows": ["ghp_"]},
                 {"expression": ""}, {"keywords": "ghp_"}, {"keywords": [""]}, {"take": None}, {"path": ""},
                 {"expression": "never"}, {"path": r"\z"}, {"keywords": ["gh"]}):
        changed = json.loads(json.dumps(built))
        changed["rules"]["github.pat"][0].update(keys)
        written.write_text(json.dumps(changed), encoding="utf-8")
        assert patterns.check()[0].startswith(stale), keys
    for broken in ({"except": {"slack-legacy-token": ""}}, {"except": ["slack-legacy-token"]}, ["slack-legacy-token"]):
        monkeypatch.setattr(patterns, "load", lambda path=None, b=broken: dict(register, schema=patterns.SCHEMA,
                                                                               betterleaks=b))
        assert "`betterleaks` must hold `except`" in patterns.check()[0], broken
    monkeypatch.setattr(patterns, "load", lambda path=None: {key: value for key, value in register.items()
                                                             if key != "kingfisher"} | {"schema": patterns.SCHEMA})
    assert "`kingfisher` must hold `except`" in patterns.check()[0]
    monkeypatch.setattr(patterns, "load", lambda path=None: dict(register, schema=patterns.SCHEMA,
                                                                 patterns=[{"id": "sample", "regex": "smp_"}]))
    assert "each of `patterns` must hold `id`, `regex`, `keywords` and `source`" in patterns.check()[0]
    other = tmp_path / "betterleaks.toml"
    other.write_text("[[rules]]\nid = 'x'\nregex = 'y'\n", encoding="utf-8")
    with pytest.raises(ValueError, match="sha256 differs"):
        patterns.build([other])


def test_a_part_of_a_rule_is_taken_or_left_out_never_both():
    """`components` takes a part of another rule that is a secret itself, `except` leaves a rule out with its harm: a
    part named in both lists is refused, so the intake reports it under one reason (INTAKE-10)."""
    from daodan.secrets import patterns

    register = patterns.load()
    patterns._validate(register)
    for source in ("betterleaks", "gitleaks", "kingfisher", "titus"):
        assert not set(register[source].get("components", ())) & set(register[source]["except"]), source
    named = register["betterleaks"]["components"][0]
    both = dict(register, betterleaks={**register["betterleaks"],
                                       "except": {**register["betterleaks"]["except"], named: "a harm"}})
    with pytest.raises(ValueError, match=f"`betterleaks` names {named} both under `components` and under `except`"):
        patterns._validate(both)


def test_check_writes_daodans_own_variants_and_the_overrides_again_and_names_the_rebuild_for_the_rest(tmp_path,
                                                                                                     monkeypatch):
    """A hand edit of the shipped catalog with its checksum written again (INTAKE-09): `check` writes Daodan's own
    variants and every override again from the register and refuses one that differs. A variant read from a pinned
    catalogue needs that file: the workflow `check` names rebuilds the catalog and compares it with the committed one."""
    import yaml
    from daodan.secrets import catalog, patterns

    said = io.StringIO()
    assert secrets.main(["check"], stdout=said) == 0
    assert f"build` in {patterns.WORKFLOW}, on each pull request into develop" in said.getvalue()
    workflow = yaml.safe_load((REPO_ROOT / patterns.WORKFLOW).read_text(encoding="utf-8"))
    pulls = workflow[True]["pull_request"]  # YAML 1.1 reads the key `on` as true
    assert pulls["branches"] == ["develop"] and "daodan/data/secret-patterns.json" in pulls["paths"]
    runs = [step.get("run", "") for job in workflow["jobs"].values() for step in job["steps"]]
    rebuilt = next(at for at, run in enumerate(runs) if "python -m daodan.secrets build" in run)
    assert any("git diff --exit-code" in run and "daodan/data/secret-patterns.json" in run for run in runs[rebuilt:])

    register, shipped = patterns.load(), catalog.read(patterns.RULES)

    def edited(ref: str, key: str, value: object) -> list[str]:
        return _check_edited(tmp_path, monkeypatch, shipped, ref, key, value)

    own = f"daodan:{register['patterns'][0]['id']}"
    variant = _variant(shipped, own)
    assert edited(own, "take", variant["take"]) == []  # the same catalog, written again
    stale = "secret-patterns.json is not what `daodan secrets build` writes from secret-rules.json and its catalogues"
    for key, value in (("expression", variant["expression"] + "never"), ("keywords", ["never"]), ("take", 9)):
        assert edited(own, key, value) == [f"{stale}: {own} is not the variant the register writes"], key
    ref, override = next((ref, held) for ref, held in register["overrides"].items() if not ref.startswith("daodan:"))
    for key in override:
        assert edited(ref, key, ["changed"]) == [f"{stale}: {ref} does not hold its override"], key


def test_check_writes_the_yaml_forms_of_a_named_setting_again(tmp_path, monkeypatch):
    """A named setting's YAML forms (`patterns.FORMS`, `daodan:<id>#<form>`) are Daodan's own variants too: `check`
    writes them again as `build` reads them and refuses a hand edit of one, as it does the setting's own pattern."""
    from daodan.secrets import catalog, patterns

    shipped = catalog.read(patterns.RULES)
    named = next(pattern["id"] for pattern in patterns.load()["patterns"] if pattern.get("dotenv") is True)
    stale = "secret-patterns.json is not what `daodan secrets build` writes from secret-rules.json and its catalogues"
    for form in patterns.FORMS:
        ref = f"daodan:{named}#{form}"
        variant = _variant(shipped, ref)
        assert _check_edited(tmp_path, monkeypatch, shipped, ref, "take", variant["take"]) == [], form
        for key, value in (("expression", variant["expression"] + "never"), ("keywords", ["never"])):
            assert _check_edited(tmp_path, monkeypatch, shipped, ref, key, value) == [
                f"{stale}: {ref} is not the variant the register writes"], (form, key)


@pytest.mark.xfail(strict=True, reason="INTAKE-09's rest: offline, `check` cannot write again a variant read from a "
                   "pinned catalogue, which needs the catalogue's file; the rebuild of `patterns.WORKFLOW` compares it "
                   "on each pull request into develop, and a direct push to develop is not rebuilt")
@pytest.mark.parametrize("key", ["expression", "keywords"])
def test_check_refuses_a_hand_edit_of_a_variant_read_from_a_pinned_catalogue(tmp_path, monkeypatch, key):
    from daodan.secrets import catalog, patterns

    register, shipped = patterns.load(), catalog.read(patterns.RULES)
    upstream = next(ref for rows in shipped["rules"].values() for row in rows for ref in row["from"]
                    if not ref.startswith("daodan:") and ref not in register["overrides"])
    value = _variant(shipped, upstream)["expression"] + "never" if key == "expression" else ["never"]
    stale = "secret-patterns.json is not what `daodan secrets build` writes from secret-rules.json and its catalogues"
    # the message that names the edited variant, so that another complaint of `check` cannot pass for this one
    assert f"{stale}: {upstream} is not the variant the register writes" in _check_edited(
        tmp_path, monkeypatch, shipped, upstream, key, value)


def _variant(data: dict, ref: str) -> dict:
    return next(variant for rows in data["rules"].values() for variant in rows if ref in variant["from"])


def _check_edited(tmp_path, monkeypatch, shipped: dict, ref: str, key: str, value: object) -> list[str]:
    """What `check` says of the `shipped` catalog with `key` of `ref`'s variant set to `value` and its checksum written
    again, as a hand edit would leave it."""
    import copy

    from daodan.secrets import catalog, patterns

    data = copy.deepcopy(shipped)
    _variant(data, ref)[key] = value
    data["sha256"] = catalog.digest({name: held for name, held in data.items() if name != "sha256"})
    path = tmp_path / "secret-patterns.json"
    path.write_text(json.dumps(data), encoding="utf-8")
    monkeypatch.setattr(patterns, "RULES", path)
    return patterns.check()


def test_build_says_in_one_line_when_the_catalogue_cannot_be_fetched(monkeypatch):
    import http.client
    from daodan.formats import catalog

    def cut_short(*_args, **_kwargs):
        raise http.client.IncompleteRead(b"[[rules]]", 1000)  # what the download raises after its retries

    monkeypatch.setattr(catalog, "_download", cut_short)
    said = io.StringIO()
    assert secrets.main(["build"], stderr=said) == 1
    assert said.getvalue().startswith("daodan secrets build: IncompleteRead")
