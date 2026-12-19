"""Secretlint's own rules, read from its source for Daodan's engine (`daodan.secrets.secretlint`).

The owner's decision of 16 December 2026: Secretlint's built-in rules run in Daodan's engine, as the catalogues' do,
and Secretlint's executable leaves Daodan. A rule of Secretlint (`src/builtin/rules/<rule>/index.ts` of the npm
package `@secretlint/core`, MIT) is a list of `patterns`, each a JavaScript regular expression literal with its
`keywords`, its `scope` (`line`: it runs on each line that holds a keyword; `file`: on the whole text) and a `report`
that may check the match first. `read` takes the patterns from the source itself, with TypeScript's tree-sitter
grammar: the literal of `pattern`, or of the `const` it names; the strings of `keywords`, or the `keyword` of a
keyword object; `scope`; `when`, which names an option Daodan never sets, so such a pattern does not run, as in
Secretlint with its default options. `translate.javascript` writes each expression for RE2.

What a source cannot give is in `PORTS`, rule by rule, with the sha256 of the file it was read from: the check of a
`report` that is code (`daodan.secrets.checks`), the group a `report` takes as the secret where it is not the whole
match (`take`, JavaScript's number), an expression that the file builds at run time (`new RegExp`), and the rule
`gcp`, which reads a whole JSON file in its own `create`. A rule whose file has another sha256 than `PORTS` says, a
release that changed it, makes `read` fail until its port is read again: the expressions come from the source, but a
check is a port.

Not taken: `filter-comments`, which turns rules off by the project's own comments (Daodan never lets a project's text
turn its masking off); `gcp`'s reading of a `.p12` file, which is binary and never a text Daodan masks; `azure` and
`pattern`, in neither preset Daodan names.

Evaluated: running Secretlint's rules in its JavaScript engine (a JavaScript runtime per text, which the owner's
decision removes); writing the expressions in Python by hand (a copy that a release would leave behind).
"""
from __future__ import annotations

import hashlib
import io
import tarfile

from . import translate

VERSION = "14.1.0"
URL = f"https://registry.npmjs.org/@secretlint/core/-/core-{VERSION}.tgz"
SHA256 = "d10f866ea45c0c1aa6ceb73c6052cad9b2219e56dd24e7abb96a0d67de62d538"
FOLDER = "package/src/builtin/rules/"
PRESET = "@secretlint/secretlint-rule-preset-recommend"
PREFIX = "@secretlint/secretlint-rule-"
SKIPPED = {"filter-comments": "it turns rules off by the project's own comments"}

# For each rule Daodan takes: the sha256 of its `index.ts`, and what its source cannot give, by the place of the
# pattern (`patterns`) or as patterns of its own (`create`).
PORTS: dict[str, dict] = {
    "1password": {"sha256": "3fbc4fbffdb7f3992510b3268e1baa0fd32ce0e7f52cc0e7de97306082fd6aa0",
                  "patterns": {0: {"check": "onepassword"}}},
    "anthropic": {"sha256": "b7321e9aaa92223b019980dfe6853c45c58765fb63739f37768edce99feab9ed"},
    "aws": {"sha256": "be7aa3e41086e3c02a01d045ba01f624bdd909b120786d863c9447aac8f9168c",
            # `AWSSecretAccessKeyPattern`, which the file builds with `new RegExp` from its parts
            "patterns": {2: {"pattern": "/[\"']?(?:AWS|aws|Aws)?_?(?:SECRET|secret|Secret)_?(?:ACCESS|access|Access)"
                                        "_?(?:KEY|key|Key)[\"']?\\s*(?::|=>|=)\\s*[\"']?([A-Za-z0-9/\\+=]{40})"
                                        "[\"']?\\b/g",
                             "take": 1, "check": "aws_secret_access_key"}}},
    "basicauth": {"sha256": "84c688e785bee10f8639b233c3fa9a7ed012b55073bb4e58113c02aaad0f2fdd",
                  "patterns": {0: {"check": "basicauth"}}},
    "cloudflare": {"sha256": "bab3076573f1089b5b208403f6cfc50e6ee911ed47ff10cc11ae4ef07f6bf0b0"},
    "database-connection-string": {
        "sha256": "dd65d00c9d6a4376b6030fc4e8e817cae8b18ca149db2a202184d4bae2db3cfe",
        "patterns": {index: {"check": "connection_string"} for index in range(3)}},
    "databricks": {"sha256": "aee417f287085eaa3260c6814ed92c01008aee45051f95980bac049a2c102089"},
    "digitalocean": {"sha256": "56410e3581f573e5532ca0e69541852fbeb4eb6cf7f9bcd015affdbc99e97373"},
    "docker": {"sha256": "8f472e74251d231808c72f4d0e6d1c938ba4e09577ed4ade21efc62bfeea7406"},
    "doppler": {"sha256": "539de527a9fd50c239f6d5b78b66a797eefe891cf3226560b07bb6c173bbe32f"},
    "figma": {"sha256": "1ac90c29e7f5f8f90dab81249fd2acd32e56f949878143ec949d458323722d6a"},
    "filter-comments": {"sha256": "f79939f3c77dc470c7757533e3d4d9109d200b4a482110957c63efdc0fa085c1"},
    "gcp": {"sha256": "d675adf7e5eaf80b5aa7e734e01f08d2c98fe707ad59ccc0f14a73355aa11de6",
            # `reportIfFoundPrivateKeyJSONFormat`: the whole text of a `.json` file (`source.ext`), with its keyword
            "create": [{"pattern": "/^[\\s\\S]+$/", "keywords": ["private_key_id"], "scope": "file",
                        "path": "\\.json\\z", "check": "gcp_service_account"}]},
    "github": {"sha256": "d382929586379e211d7fb65624a006dcb2535f557a786379f3baf2a9ab601448"},  # its checksum: true
    "gitlab": {"sha256": "80e22d1e0dd0b724570268c0a53966e1335c407ade1a9721b8c5089e0df5292d"},
    "grafana": {"sha256": "56451297a026cbd3fbcf9bd743309cd9e56b1b45e0af750c1d4e9cdbf5ab43de"},
    "groq": {"sha256": "130aba6d9e902c85a6c64c8d26858dca4e67962fe2a92743bc1c5cadca321c17"},
    "hashicorp-vault": {"sha256": "439306b17bc35caa179d653da2a51a07d4ae141f7f3a6bb5f21907e3e9b4c7dc"},
    "huggingface": {"sha256": "ea4a2795c8085c32b89d06ed43cfb6739d79274c8f95e993a732e1291e52f081"},
    "linear": {"sha256": "3c5953b143b4166340cac1f4d643b4ef623e0153467e23d6631230a5e1f636e7"},
    "notion": {"sha256": "defacff94ca2d9f8fdb93901ab1e2c74e9cd2c7516c3648a19cfa4c7d1f87aed"},
    "npm": {"sha256": "5074fedb0504f445c7522342ccc1c6c55519e77cd37aaffe4b1606f0db7ff911",
            "patterns": {0: {"take": 1, "check": "npm_package_file"}, 1: {"take": 1, "check": "npm_npmrc"}}},
    "nuntiq": {"sha256": "bd0753ae1cada0b94b60be3bdb7a0e896602cc3552553cf214ee4f675dce2488",
               "patterns": {0: {"check": "nuntiq"}}},
    "openai": {"sha256": "46f18a0618aceff2a696e7a0ea22fbbd4ecce1e7d0147b3d408559f7688451ef"},
    "postman": {"sha256": "35f43bf75b21650ae0da95f9adf7875b9ff3012aae60f23cb07b05647b1a23ec"},
    "privatekey": {"sha256": "7709073fb0b392007a1b03b9ff00ad5bece01c98a82637a9e276ab6585693362",
                   "patterns": {0: {"check": "privatekey"}}},
    "pypi": {"sha256": "cff3a290f97c9caebaafe43b8585e0082bcb5401717f8afa3d658ff301bceb1a"},
    "replicate": {"sha256": "3c14c0f71dc4effacfa8471b33497dc0a87b5ad7ac1e33dd88f0cf1bce9899a0"},
    "rubygems": {"sha256": "d486b37e9b99ead080fde3f51ff396b6fcf0cc5db288028173eb7f874c5ecae5"},
    "sendgrid": {"sha256": "776c629461f474f75f59002d3491f92a852747c49f0a2604307147e66dce9e69",
                 "patterns": {0: {"check": "sendgrid"}}},
    "sentry": {"sha256": "6a25a343455a5dba87c380a5205ce89d5f1ab23b0bd08f078f834de77b8a7cb8",
               "patterns": {0: {"check": "sentry_organization"}}},
    "shopify": {"sha256": "39d3d764c035db99247da881374ea92bf0bc00f267b917d2475fd2f8af36cdda"},
    "slack": {"sha256": "74cf50548594dac0934080bfa75391a57d5a85a06c0d39f5492fad9a989762f2"},
    "stripe": {"sha256": "d821a738dff1d28958b8fa9b54e131fd62ce29428c18f61305f3c76637d9e5bb"},
    "supabase": {"sha256": "c451f2a3c032538f198f713c5da63a5c0fa892a598c5be5b4d34acc45b462e7d"},
    "tailscale": {"sha256": "45eb49bd4d304154f7bdb0991dbcb32ab178b5a2cd5cbfcd68c414028526e124"},
    "telegram": {"sha256": "b790ed664f3e0301a33dabdc57e8b99fa41910761ed81e9f2a6c0b4dad34897c"},
    "vercel": {"sha256": "96de20b38434a41a2e1af7b4424346c3bdd2a2762dc29e51126c20d7b4aecb90"},
}


def _string(node) -> str | None:
    return node.text.decode("utf-8")[1:-1] if node.type == "string" else None


def _pairs(node) -> dict:
    """The properties of an object literal, by name: their value nodes."""
    pairs = {}
    for pair in node.named_children:
        if pair.type == "pair":
            pairs[pair.child_by_field_name("key").text.decode("utf-8")] = pair.child_by_field_name("value")
    return pairs


# tree-sitter queries on TypeScript's grammar: each `const`, and the object that has `meta` (the rule's creator)
CONSTS = "(variable_declarator name: (identifier) @name value: (_) @value)"
CREATOR = '(object (pair key: (property_identifier) @key (#eq? @key "meta") value: (object))) @creator'


def source_rule(text: bytes) -> dict:
    """What one rule file says: its id (`meta.id`), whether the recommended preset holds it (`meta.recommended`),
    and its patterns, each with what is not a literal named by its node type (`?call_expression`)."""
    import tree_sitter
    import tree_sitter_language_pack
    parser = tree_sitter_language_pack.get_parser("typescript")  # a development tool: the pack's own grammars
    root = parser.parse(text).root_node

    def captured(query: str) -> list[dict]:
        cursor = tree_sitter.QueryCursor(tree_sitter.Query(parser.language, query))
        return [found for _index, found in cursor.matches(root)]

    consts = {found["name"][0].text.decode("utf-8"): found["value"][0] for found in captured(CONSTS)}
    rule = {"id": None, "recommended": False, "patterns": None}
    for found in captured(CREATOR):
        pairs = _pairs(found["creator"][0])
        meta = _pairs(pairs["meta"])
        rule["id"] = _string(meta["id"]) if "id" in meta else None
        rule["recommended"] = "recommended" in meta and meta["recommended"].type == "true"
        if "patterns" in pairs and pairs["patterns"].type == "array":
            rule["patterns"] = [_pattern(item, consts) for item in pairs["patterns"].named_children
                                if item.type == "object"]
    return rule


def _pattern(node, consts: dict) -> dict:
    found = {}
    for key, value in _pairs(node).items():
        if value.type == "identifier" and value.text.decode("utf-8") in consts:
            value = consts[value.text.decode("utf-8")]
        if key == "pattern":
            found["pattern"] = value.text.decode("utf-8") if value.type == "regex" else f"?{value.type}"
        elif key == "keywords" and value.type == "array":
            found["keywords"] = [_keyword(item) for item in value.named_children]
        elif key in ("scope", "when"):
            found[key] = _string(value) or f"?{value.type}"
    return found


def _keyword(node) -> str:
    if node.type == "object" and "keyword" in _pairs(node):
        return _string(_pairs(node)["keyword"]) or "?keyword"
    return _string(node) or f"?{node.type}"


def _parsed_taken(named: list[str], files: dict[str, bytes]) -> list[tuple[str, dict]]:
    chosen = []
    for folder, source in files.items():
        rule = source_rule(source)
        if folder not in SKIPPED and (rule["id"] in named or PRESET in named and rule["recommended"]):
            chosen.append((folder, rule))
    return chosen


def taken(named: list[str], text: bytes) -> list[str]:
    """The rules, by folder, that `named` (the register's `secretlint`: the recommended preset and rules by id) takes
    from the package `text` (`@secretlint/core`'s tarball), but `SKIPPED`."""
    return [folder for folder, _rule in _parsed_taken(named, _files(text))]


def _files(text: bytes) -> dict[str, bytes]:
    with tarfile.open(fileobj=io.BytesIO(text), mode="r:gz") as package:
        return {member.name[len(FOLDER):-len("/index.ts")]: package.extractfile(member).read()
                for member in sorted(package.getmembers(), key=lambda member: member.name)
                if member.isfile() and member.name.startswith(FOLDER) and member.name.endswith("/index.ts")}


def read(named: list[str], text: bytes) -> list[dict]:
    """The patterns of the rules `named` takes, in the order of the rules and of their patterns, in Betterleaks's keys
    and the engine's (`regex` in the dialect `javascript`, `take`, `keywords`, `line`, `check`, `path`). Raises
    `ValueError` where a rule's file is not the one `PORTS` was read from, or a pattern is not one it can write."""
    if hashlib.sha256(text).hexdigest() != SHA256:
        raise ValueError(f"@secretlint/core {VERSION}: its sha256 differs")
    files, read_rules = _files(text), []
    for folder, rule in _parsed_taken(named, files):
        port = PORTS.get(folder)
        if port is None or hashlib.sha256(files[folder]).hexdigest() != port["sha256"]:
            raise ValueError(f"Secretlint's rule {folder} is not the one daodan.secrets.secretlint ported: "
                             f"read its index.ts again, then its check and sha256 in PORTS")
        patterns = rule["patterns"] or []
        written = [{**pattern, **port.get("patterns", {}).get(index, {})} for index, pattern in enumerate(patterns)]
        for index, pattern in enumerate(written + port.get("create", [])):
            if pattern.get("when"):
                continue  # an option Daodan does not set
            keywords = pattern.get("keywords") or []
            if any(not isinstance(value, str) or value.startswith("?") for value in
                   [pattern.get("pattern"), pattern.get("scope", "file"), *keywords]):
                raise ValueError(f"Secretlint's rule {folder}, pattern {index}: not a literal ({pattern})")
            read_rules.append({
                "id": folder, "regex": pattern["pattern"], "take": pattern.get("take", 0), "keywords": keywords,
                # Secretlint's `compilePattern`: a line is found by a keyword, so `line` needs keywords
                "line": pattern.get("scope") == "line" and bool(keywords) and all("\n" not in k for k in keywords),
                **{key: pattern[key] for key in ("check", "path") if key in pattern}})
    return read_rules


def engine_rule(rule: dict) -> dict:
    """The engine's rule (`engine.Rule`'s fields) of one pattern `read` gives. Raises `translate.Refused`."""
    expression, behind = translate.javascript(rule["regex"])
    written = {"name": f"secretlint:{rule['id']}", "expression": expression,
               "take": rule["take"] + 1 if rule["take"] else translate.SECRET,  # the secret is group 1 in RE2
               "keywords": [keyword.lower() for keyword in rule["keywords"]], "behind": behind}
    if rule["line"]:
        written["line"] = True
    for key in ("check", "path"):
        if key in rule:
            written[key] = rule[key]
    return written


# Literal token-type alternatives in the pinned ports. Each branch has a distinct keyword. The fragment
# replacement leaves the surrounding capturing groups, boundaries and checks intact.
PREFIXES = {
    "secretlint:github#1": ("gh[pousr]", ["ghp_", "gho_", "ghu_", "ghs_", "ghr_"]),
    "secretlint:shopify#1": ("shp(?:pa|ca|at|ss)", ["shppa_", "shpca_", "shpat_", "shpss_"]),
    "secretlint:slack#1": ("x(?:oxb|oxp|app|oxa|oxo|oxr)", ["xoxb-", "xoxp-", "xapp-", "xoxa-", "xoxo-", "xoxr-"]),
    "secretlint:vercel#1": ("vc[piark]", ["vcp_", "vci_", "vca_", "vcr_", "vck_"]),
    "secretlint:cloudflare#1": ("cf(?:k|ut|at)", ["cfk_", "cfut_", "cfat_"]),
}


def variants(entries: list[dict]):
    """Give each pattern a reference in the pinned port, splitting combined credential types for the register."""
    counts = {}
    for entry in entries:
        name = entry["name"]
        counts[name] = counts.get(name, 0) + 1
        origin = f"{name}#{counts[name]}"
        if origin not in PREFIXES:
            yield dict(entry, name=origin)
            continue
        fragment, keywords = PREFIXES[origin]
        if entry["expression"].count(fragment) != 1 or entry["keywords"] != keywords:
            raise ValueError(f"{origin}: review the token types")
        for keyword in keywords:
            prefix = keyword[:-1]
            yield dict(entry, name=f"{origin}.{prefix}", keywords=[keyword],
                       expression=entry["expression"].replace(fragment, prefix))
