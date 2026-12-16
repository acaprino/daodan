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
# 4. The secret rules Secretlint runs: Secretlint's, Betterleaks's and Kingfisher's converted, Daodan's own (`patterns`)
# ---------------------------------------------------------------------------

TOKEN_TAIL = r"""(?:\\?['"\x60]|[\s;]|\\[nr]|$)"""  # Betterleaks's `secretSuffix`
AHEAD = r"""(?=\\?['"`]|[\t\n\f\r ;]|\\[nr]|$)"""  # the same, written for JavaScript after the secret

# RE2 expression, `secretGroup`, the JavaScript pattern, and a text with its secret where Python's `re` reads the
# pattern as JavaScript does (not a lookbehind of free length, which the pinned Secretlint reads on Modal).
WRITTEN = [
    # a token rule of `GenerateUniqueTokenRegex`: the closing alternatives become a lookahead
    (r"\b(AIza[\w-]{35})" + TOKEN_TAIL, None, r"/\bAIza[0-9A-Za-z_\-]{35}" + AHEAD + "/",
     '{"current_key": "AIza' + "B" * 35 + '"}', "AIza" + "B" * 35),
    (r"(?i)\b(pul-[a-f0-9]{40})" + TOKEN_TAIL, None, r"/\bpul-[a-f0-9]{40}" + AHEAD + "/i",
     "token: PUL-" + "a" * 40 + "\n", "PUL-" + "a" * 40),
    # no group: the match is the secret
    (r"ghp_[0-9a-zA-Z]{36}", None, r"/ghp_[0-9a-zA-Z]{36}/", "x=ghp_" + "c" * 36 + ";", "ghp_" + "c" * 36),
    # a rule of `GenerateSemiGenericRegex`: the key and its operator become a lookbehind
    (r"""(?i)(?:key)(?:[ \t\w.-]{0,20})[\s'"]{0,3}(?:=|>|:{1,3}=)[\x60'"\s=]{0,5}([a-f0-9]{32})""" + TOKEN_TAIL, None,
     r"""/(?<=key[ \t0-9A-Za-z_.\-]{0,20}[\t\n\f\r '"]{0,3}(?:=|>|:{1,3}=)[`'"\t\n\f\r =]{0,5})[a-f0-9]{32}"""
     + AHEAD + "/i", None, None),
    # a flag group that does not lead holds to the end of its group, over each alternative
    (r"dp\.pt\.(?i)[a-z0-9]{43}", None, r"/dp\.pt\.(?i:[a-z0-9]{43})/", "dp.pt." + "A" * 43, "dp.pt." + "A" * 43),
    (r"x(?i)a|b(c)", None, r"/(?:x(?i:a)|(?<=(?i:b))(?i:c))/", "BC", "C"),
    # the context of a secret inside a flag group stays one lookbehind and one lookahead, each part under its flags
    (r"a(?i:b(c)d)e", None, r"/(?<=a(?i:b))(?i:c)(?=(?i:d)e)/", "aBCDe", "C"),
    (r"(?i)[a-z0-9]{14}\.(?-i:atlasv1)\.[a-z0-9\-_=]{60,70}", None,
     r"/[a-z0-9]{14}\.(?-i:atlasv1)\.[a-z0-9\-_=]{60,70}/i", "A" * 14 + ".atlasv1." + "B" * 60, "A" * 14 + ".atlasv1." + "B" * 60),
    # `\z`, a POSIX class, `\x{…}`, and the ASCII sets of RE2's `\w`, `\d`, `\s` and their negations
    (r"\b(sha256~[\w-]{43})(?:[^\w-]|\z)", None, r"/\bsha256~[0-9A-Za-z_\-]{43}(?=[^0-9A-Za-z_\-]|$)/",
     "sha256~" + "q" * 43, "sha256~" + "q" * 43),
    (r"\b(pat[[:alnum:]]{14})\b", None, r"/\bpat[0-9A-Za-z]{14}\b/", "(pat" + "7" * 14 + ")", "pat" + "7" * 14),
    (r"tok_\x{41}\D[^\d\s]", None, r"/tok_A[^0-9][^0-9\t\n\f\r ]/", "tok_Axy", "tok_Axy"),
    # `.` without and with `s`, `^` and `$` with `m`
    (r"a.(?s:.)b(?m)^c$", None, r"/a[^\n](?:[\s\S])b(?:(?<![^\n])c(?![^\n]))/", None, None),
    # a context that ends in any characters, up to a count: a lookahead for the secret stands before the lookbehind,
    # so the engine tries the lookbehind only where a secret can start; not for a secret without an end
    (r"(?i)\bkey\b(?:.{0,24}?)([a-z0-9]{86}==)", None, r"/(?=[a-z0-9]{86}==)(?<=\bkey\b[^\n]{0,24}?)[a-z0-9]{86}==/i",
     None, None),
    (r"\bkey\b.{0,24}?([a-z0-9]{86,})", None, r"/(?<=\bkey\b[^\n]{0,24}?)[a-z0-9]{86,}/", None, None),
    # so does a context that ends in an alternation with such an alternative, and not one of fixed words
    (r"(?:id=\w{4}|key.{0,8})([a-z]{8})", None, r"/(?=[a-z]{8})(?<=id=[0-9A-Za-z_]{4}|key[^\n]{0,8})[a-z]{8}/",
     None, None),
    (r"(?:key|token)([a-z]{8})", None, r"/(?<=key|token)[a-z]{8}/", None, None),
    # the group the rule names, after two named ones
    (r"""(?i)Endpoint=(?P<endpoint>https://[a-z0-9-]+\.azconfig\.io);Id=(?<id>[^;\s'"]{4,80});Secret=([A-Za-z0-9+/]{43}=)""",
     3, r"""/(?<=Endpoint=(?:https:\/\/[a-z0-9\-]+\.azconfig\.io);Id=(?:[^;\t\n\f\r '"]{4,80});Secret=)"""
     r"""[A-Za-z0-9+\/]{43}=/i""", None, None),
    # an inline comment, `(?#…)`, is no part of the expression, whatever it holds
    (r"a(?# a ( and a | )(b)", None, r"/(?<=a)b/", "ab", "b"),
    # Rust's `x` (Kingfisher's rules): spaces and comments are no part of the expression, in a class either, where
    # Python keeps a space
    ("(?xi)\n[^A-Z a-z]  # a ( that opens nothing\n(sg_[a-z]{3}\\#) (?:[^a-z]|\\z)\n", None,
     r"/(?<=[^A-Za-z])sg_[a-z]{3}#(?=[^a-z]|$)/i", "-SG_abc#", "SG_abc#"),
    # an alternation with a group in each alternative: each is narrowed to its own
    (r"""pw=(?:"((?:\\.|[^"\\\r\n]){5,250})"|'([^'\r\n]{5,250})')""", None,
     r"""/(?:(?<=pw=")(?:\\[^\n]|[^"\\\r\n]){5,250}(?=")|(?<=pw=')[^'\r\n]{5,250}(?='))/""",
     "pw='hunter22' # x", "hunter22"),
]


@pytest.mark.parametrize("regex, group, pattern, text, secret", WRITTEN)
def test_a_betterleaks_rule_is_written_so_the_match_is_the_secret(regex, group, pattern, text, secret):
    from daodan.secrets import patterns

    rule = {"id": "sample", "regex": regex, **({"secretGroup": group} if group else {})}
    entry = patterns.convert(rule)
    assert {**entry, "keywords": None} == {"name": "betterleaks:sample", "patterns": [pattern], "keywords": None}
    assert patterns.convert(dict(rule, keywords=["k_"]))["keywords"] == ["k_"]
    if text is not None:
        body, flags = pattern[1:].rsplit("/", 1)
        match = re.search(body, text, re.IGNORECASE if flags == "i" else 0)
        assert match and match.group(0) == secret


@pytest.mark.parametrize("regex, keywords", [
    (r"ghp_[0-9a-zA-Z]{36}", ["ghp_"]),
    # what stands before the secret is required too, in lower case; a scoped flag hides nothing (Secretlint 14.1.0
    # finds no keyword in an expression that has one)
    (r"(?i)\bVenice(?:.|[\n\r]){0,48}?(?:secret|key)[^A-Za-z0-9]((?-i:[A-Za-z0-9_-]{42}))", ["venice"]),
    # an alternation: one keyword of each alternative, after the letters Python's parser takes out of both
    (r"\bt(?:inybird|b[._-]?token)\s*=\s*(\w{9})", ["inybird", "token"]),
    (r"(?:token|k)=(\w+)", None),  # an alternative with no word of three letters: no keyword holds for every match
    (r"(?:foo)?barbaz|a+bcd\u00e9fgh", ["barbaz", "bcd"]),  # optional parts and other than ASCII end a word
    (r"[a-f0-9]{32}", None),
])
def test_a_rule_without_keywords_gets_the_words_its_expression_requires(regex, keywords):
    """A wrong keyword makes a rule miss a secret: only what every match holds is one."""
    from daodan.secrets import patterns

    assert patterns.convert({"id": "sample", "regex": regex}).get("keywords") == keywords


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
    assert patterns.entries(register, "kingfisher", rules) == [
        {"name": "kingfisher:k.first", "patterns": [r"/(?<=key=)[0-9A-Za-z_]{9}(?=;(?:[0-9A-Za-z_]+))/"],
         "keywords": ["key="]},
        {"name": "kingfisher:k.named", "patterns": [r"/(?<=id=(?:[0-9A-Za-z_]+);(?:[0-9A-Za-z_]{9});)[0-9A-Za-z_]{8}/"],
         "keywords": ["id="]},
        {"name": "kingfisher:k.group", "patterns": [r"/(?<=id=(?:[0-9A-Za-z_]+);)[0-9A-Za-z_]{9}/"],
         "keywords": ["id="]},
        {"name": "kingfisher:k.zero", "patterns": [r"/(?<=id=)[0-9A-Za-z_]+(?=;(?:[0-9A-Za-z_]{9}))/"],
         "keywords": ["id="]},
    ]  # `v.file`: its path says more than how a path ends
    assert "file-name endings" in patterns.convert(rules[-1], "kingfisher")


def test_tituss_rules_are_read_from_its_module_with_the_secret_titus_takes():
    """Titus's module holds its rules in many files and its default ruleset beside them; a rule outside that ruleset,
    `noisy` or not shown is not reported; the secret is the group Titus's `SecretCapture` takes, and a rule where that
    is not the same group in every match is refused."""
    import io
    import zipfile
    from daodan.secrets import patterns

    folder = "github.com/praetorian-inc/titus@v1.3.1/pkg/rule"
    module = io.BytesIO()
    with zipfile.ZipFile(module, "w") as archive:
        archive.writestr(f"{folder}/embed.go", "package rule\n")
        archive.writestr(f"{folder}/rulesets/default.yml", "rulesets:\n- id: default\n  include_rule_ids: "
                         "[t.group, t.token, t.one, t.second, t.alternatives, t.depends, t.noisy, t.part, t.spaced]\n")
        archive.writestr(f"{folder}/rules/a.yml", """rules:
- {id: t.group, pattern: 'id=(?P<user>\\w+);(?P<pw>\\w{9})', secret_group: pw}
- {id: t.token, pattern: 'id=(?P<user>\\w+);(?P<Token>\\w{9})'}
- {id: t.one, pattern: '(\\w+)=(?P<pw>\\w{9})'}
- {id: t.second, pattern: '(user)=(\\w+):(\\w{9})'}
- {id: t.alternatives, pattern: '(?:a=(\\w{9})|b=(\\w{9}))'}
- {id: t.depends, pattern: '(u=\\w+;)?p=(\\w{9})'}
- {id: t.noisy, pattern: 'n=(\\w{9})', noisy: true}
- {id: t.part, pattern: 'host=([a-z]+)', visible: false}
- {id: t.hashes, pattern: 'sha=([0-9a-f]{40})'}
""")
        archive.writestr(f"{folder}/rules/b.yml", "rules:\n- {id: t.spaced, pattern: '(?x) ^ k [ =] (\\w{9}) $'}\n")
    rules = patterns.READERS["titus"]([module.getvalue()])
    assert [(rule["id"], rule["secretGroup"], rule["skipReport"], bool(rule["refused"])) for rule in rules] == [
        ("t.group", 2, False, False), ("t.token", 2, False, False), ("t.one", 2, False, False),
        ("t.second", 2, False, False), ("t.alternatives", None, False, False), ("t.depends", None, False, True),
        ("t.noisy", None, True, False), ("t.part", None, True, False), ("t.hashes", None, True, False),
        ("t.spaced", None, False, False)]
    entries = {entry["name"]: entry["patterns"][0] for entry in patterns.entries({"titus": {"except": {}}}, "titus", rules)}
    assert entries == {
        "titus:t.group": r"/(?<=id=(?:[0-9A-Za-z_]+);)[0-9A-Za-z_]{9}/",
        "titus:t.token": r"/(?<=id=(?:[0-9A-Za-z_]+);)[0-9A-Za-z_]{9}/",
        "titus:t.one": r"/(?<=(?:[0-9A-Za-z_]+)=)[0-9A-Za-z_]{9}/",
        "titus:t.second": r"/(?<=(?:user)=)[0-9A-Za-z_]+(?=:(?:[0-9A-Za-z_]{9}))/",
        "titus:t.alternatives": r"/(?:(?<=a=)[0-9A-Za-z_]{9}|(?<=b=)[0-9A-Za-z_]{9})/",
        # Multiline, as Titus compiles every rule; under `x` a space inside a class is a member
        "titus:t.spaced": r"/(?<=(?<![^\n])k[ =])[0-9A-Za-z_]{9}(?![^\n])/"}
    assert "not the same in every match" in patterns.convert(rules[5], "titus")


@pytest.mark.parametrize("path, globs", [
    (r"(?i)\.(?:tf|hcl)$", ["**/*.[tT][fF]", "**/*.[hH][cC][lL]"]),
    (r"\.ya?ml$", ["**/*.yml", "**/*.yaml"]),
    (r"(?i)nuget\.config$", ["**/*[nN][uU][gG][eE][tT].[cC][oO][nN][fF][iI][gG]"]),
    (r"(?i)\.ks$", ["**/*.[kK\u212a][sS\u017f]"]),  # RE2 folds U+212A to `k` and U+017F to `s`
])
def test_the_path_of_a_betterleaks_rule_is_written_as_the_globs_of_how_a_path_ends(path, globs):
    """Which files each glob selects is Secretlint's (picomatch): the pinned one says so in
    `test_the_real_secretlint_loads_nothing_of_the_project`."""
    from daodan.secrets import patterns

    entry = patterns.convert({"id": "sample", "regex": "x{9}", "path": path, "keywords": ["x"]})
    assert entry == {"name": "betterleaks:sample", "patterns": ["/x{9}/"], "filePathGlobs": globs, "keywords": ["x"]}


@pytest.mark.parametrize("rule, reason", [
    ({"id": "p", "path": r"\.p12$"}, "no expression"),
    ({"id": "r", "regex": r"(?:x(a))+"}, "a group inside a repetition or an assertion"),
    ({"id": "a", "regex": r"(?=(a))b"}, "a group inside a repetition or an assertion"),
    ({"id": "e", "regex": r"key=(\w*);"}, "a secret that can be empty"),
    ({"id": "g", "regex": r"key=(\w+);", "secretGroup": 2}, "no such group"),
    ({"id": "u", "regex": r"\p{L}{20}"}, r"`\p`"),
    ({"id": "f", "regex": r"(?U)a+b"}, "the flag `U`"),
    ({"id": "x", "regex": r"a(?x) b"}, "the flag `x` anywhere but in the flags that lead"),
    ({"id": "y", "regex": r"(?x: a b)"}, "the flag `x` anywhere but in the flags that lead"),
    ({"id": "q", "regex": r"a{,5}"}, "`{,n}`"),
    ({"id": "n", "regex": r"[[:^alpha:]]{9}"}, "the POSIX class `[:^alpha:]`"),
    ({"id": "c", "regex": r"abc)"}, "a `)` that closes nothing"),
    ({"id": "o", "regex": r"(abc"}, "not an expression Python's parser reads"),
    ({"id": "b", "regex": r"(a)\1"}, "`groupref`"),
    # a path that says more than how a path ends: the entry would read files the rule does not
    ({"id": "d", "regex": "x{9}", "path": r"(?:^|/)[^/]+\.p12$"}, "not a finite set of file-name endings"),
    ({"id": "s", "regex": "x{9}", "path": r"^secrets/"}, "does not say how a path ends"),
    ({"id": "m", "regex": "x{9}", "path": r"\.[a-z]{1,40}$"}, "not a finite set of file-name endings"),
])
def test_a_betterleaks_rule_the_translator_cannot_write_is_refused_with_its_reason(rule, reason):
    from daodan.secrets import patterns

    assert reason in patterns.convert(rule)


def test_the_configuration_joins_the_sources_and_check_says_when_it_is_not_what_build_writes(tmp_path, monkeypatch):
    from daodan.secrets import patterns

    assert patterns.check() == []
    own = {"name": "daodan:sample", "patterns": ["/smp_[a-z]{20}/"]}
    register = {"secretlint": ["@secretlint/secretlint-rule-preset-recommend"],
                "betterleaks": {"except": {"slack-legacy-token": "masks code: measured in benchmarks/secret-detection"}},
                "kingfisher": {"except": {}}, "titus": {"except": {}}, "patterns": [own]}
    rules = [{"id": "github-pat", "regex": "ghp_[0-9a-zA-Z]{36}", "keywords": ["ghp_"], "path": r"\.env$"},
             {"id": "slack-legacy-token", "regex": "xox[os]-\\d+-\\d+-\\d+-[a-fA-F\\d]+"},
             {"id": "sentry-org", "regex": "o[0-9]{6}", "skipReport": True},
             {"id": "bad", "path": "x"}]
    taken = patterns.entries(register, "betterleaks", rules)
    seen = {"name": "kingfisher:k.seen", "patterns": ["/sgamp_[a-z]{20}/"], "keywords": ["sgamp_"]}
    titus = {"name": "titus:t.seen", "patterns": ["/glpat-[a-z]{20}/"], "keywords": ["glpat-"]}
    built = patterns.configuration(register, {"betterleaks": taken, "kingfisher": [seen], "titus": [titus]})
    github = {"name": "betterleaks:github-pat", "patterns": ["/ghp_[0-9a-zA-Z]{36}/"], "filePathGlobs": ["**/*.env"],
              "keywords": ["ghp_"]}
    assert built == {**{source: {**pinned, "rules": 1, "entries": built[source]["entries"]}
                        for source, pinned in patterns.SOURCES.items()},
                     "rules": [{"id": "@secretlint/secretlint-rule-preset-recommend"},
                               {"id": patterns.PATTERN_RULE, "options": {"patterns": [github, seen, titus, own]}}]}
    assert set(patterns.SOURCES["kingfisher"]) == {"version", "files"} and built["betterleaks"] != built["kingfisher"]
    with pytest.raises(ValueError, match="betterleaks 1.10.1 has no rule absent"):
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
    written = tmp_path / "secretlintrc.json"
    monkeypatch.setattr(patterns, "CONFIG", written)
    monkeypatch.setattr(patterns, "load", lambda path=None: dict(register, schema=patterns.SCHEMA))
    written.write_text(json.dumps(built), encoding="utf-8")
    assert patterns.check() == []
    stale = "secretlintrc.json is not what `daodan secrets build` writes from secret-rules.json and its catalogues"
    turned_off = json.loads(json.dumps(built))
    turned_off["rules"][1]["disabled"] = True  # a key Secretlint honours, which the register never writes
    older = dict(built, betterleaks=dict(built["betterleaks"], version="1.0.0"))
    fewer = dict(built, betterleaks=dict(built["betterleaks"], rules=0))
    moved = dict(built, betterleaks=dict(built["betterleaks"], rules=2), kingfisher=dict(built["kingfisher"], rules=0))
    for changed in ({"rules": [{"id": "@secretlint/secretlint-rule-preset-recommend"}]}, turned_off, older, fewer, moved,
                    {"rules": ["@secretlint/secretlint-rule-preset-recommend"]}, [built]):
        written.write_text(json.dumps(changed), encoding="utf-8")
        assert patterns.check()[0].startswith(stale), changed
    # a catalogue's entry renamed, left out, widened, one Secretlint refuses to load, or one changed after `build`
    for keys in ({"name": "gitleaks:github-pat"}, {"name": "betterleaks:slack-legacy-token"}, {"allows": ["/ghp_/"]},
                 {"patterns": []}, {"keywords": "ghp_"}, {"keywords": [""]}, {"keywords": ["ghp\u00e9"]},
                 {"filePathGlobs": "**/*.env"}, {"filePathGlobs": [""]}, {"patterns": ["/never/"]},
                 {"filePathGlobs": ["**/*"]}, {"keywords": ["gh"]}):
        changed = json.loads(json.dumps(built))
        changed["rules"][1]["options"]["patterns"][0].update(keys)
        written.write_text(json.dumps(changed), encoding="utf-8")
        assert patterns.check()[0].startswith(stale), keys
    for keys in ({"name": "betterleaks:k.seen"}, {"patterns": ["/never/"]}, {"keywords": []}):
        changed = json.loads(json.dumps(built))
        changed["rules"][1]["options"]["patterns"][1].update(keys)
        written.write_text(json.dumps(changed), encoding="utf-8")
        assert patterns.check()[0].startswith(stale), keys
    for broken in ({"except": {"slack-legacy-token": ""}}, {"except": ["slack-legacy-token"]}, ["slack-legacy-token"]):
        monkeypatch.setattr(patterns, "load", lambda path=None, b=broken: dict(register, schema=patterns.SCHEMA,
                                                                               betterleaks=b))
        assert "`betterleaks` must hold `except`" in patterns.check()[0], broken
    monkeypatch.setattr(patterns, "load", lambda path=None: {key: value for key, value in register.items()
                                                             if key != "kingfisher"} | {"schema": patterns.SCHEMA})
    assert "`kingfisher` must hold `except`" in patterns.check()[0]
    other = tmp_path / "betterleaks.toml"
    other.write_text("[[rules]]\nid = 'x'\nregex = 'y'\n", encoding="utf-8")
    with pytest.raises(ValueError, match="sha256 differs"):
        patterns.build([other])


def test_build_says_in_one_line_when_the_catalogue_cannot_be_fetched(monkeypatch):
    import http.client
    from daodan.formats import catalog

    def cut_short(*_args, **_kwargs):
        raise http.client.IncompleteRead(b"[[rules]]", 1000)  # what the download raises after its retries

    monkeypatch.setattr(catalog, "_download", cut_short)
    said = io.StringIO()
    assert secrets.main(["build"], stderr=said) == 1
    assert said.getvalue().startswith("daodan secrets build: IncompleteRead")
