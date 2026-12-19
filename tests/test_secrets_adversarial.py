"""Adversarial tests of the secret mask, written from each provider's published format and never from Daodan's
catalogue (`tests/secret_formats.py` names the page of every format; values are drawn at runtime from a hash).

    python -B -m pytest -q -p no:cacheprovider tests/test_secrets_adversarial.py

What each test asserts, through `daodan.core.secret_mask.masked`:
- the oracle: every synthetic credential, in every file it can stand in, is masked exactly (its secret part, no
  character around it), under an ID that names its provider, and the rest of the text is the same byte for byte;
- adjacency: two credentials joined by a delimiter outside their alphabet are both masked, the delimiter kept;
- properties (Hypothesis): random text around a credential is kept; masking is idempotent and monotone; the masked
  text keeps its length in UTF-16 units and its line breaks; arbitrary Unicode never raises anything but `Gap`;
- mutations of a credential (truncated, extended, cased, with a separator) are masked whole or not at all;
- public identifiers, variable references and placeholders are not masked.

A known gap is an `xfail(strict=True)` with its cause: when it is fixed the test fails, and the entry goes.
"""
from __future__ import annotations

import base64
import binascii
import dataclasses
import hashlib
import json
import re
import sys
import uuid
from pathlib import Path

import pytest
from hypothesis import HealthCheck, assume, given, settings, strategies as st

sys.path.insert(0, str(Path(__file__).resolve().parent))

import secret_formats as F  # noqa: E402
from daodan.core import secret_mask  # noqa: E402
from daodan.core.container import Gap  # noqa: E402
from daodan.secrets import checks, engine  # noqa: E402

# IDs that name the form a value is written in, not its provider: right for a value without a provider prefix.
GENERIC = {"curl", "http", "generic", "dotnet", "dotenv", "uri", "jwt", "connection-string", "database"}
NAMED = {"env", "env-double-quotes", "env-single-quotes", "env-export", "env-export-comment", "env-crlf", "env-bom",
         "unicode-before", "yaml", "yaml-quoted", "json", "json-minified", "json-escaped-quotes", "toml", "ini",
         "xml-element", "xml-attribute", "plist", "plist-one-line", "properties", "python", "javascript",
         "typescript-template", "go", "java", "csharp-verbatim", "shell-backslash-quotes", "dockerfile-env",
         "dockerfile-arg", "compose-list", "compose-map", "k8s-stringdata", "terraform", "github-actions"}

BOUNDARY = ("Betterleaks's token rules end a token at a quote, a space, `;`, an escaped line break, the end and, since "
            "rules 26 and 41 widened the generator's suffix (`patterns.SUFFIXES`), at `<>&,)]}` and `:[{#@`: another "
            "character after it (`|`, `(`, `!`, `?`, `*`, `%`, `$`, `^`, a backslash, a no-break space) loses the "
            "token; rule 41 left `(` out, since Vault's `s.` token then reads method calls of minified code")
MISSING = "no rule of the catalogue reads the provider's documented format"
CONTEXT_BOUND = ("the catalogue's rule needs the provider's name nearby, though the documented format carries a prefix "
                 "or a suffix of its own")
OVER_URI = ("Secretlint's `database-connection-string` (and Daodan's port, at parity) runs the URI to the next "
            "whitespace: a closing quote, `<` or `,\"b\":2}` after it is masked too (rule 45 of the benchmark, a row of "
            "`docs/upstream-gaps.md`)")
OVER_ESCAPE = ("Betterleaks's `jwt` takes the backslash of an escaped closing quote (`\\\\?['\"]` is outside its group; "
               "rule 45 of the benchmark, a row of `docs/upstream-gaps.md`)")
WEBHOOK_ID = ("Betterleaks's `discord-webhook-url` (2.0.3) masks the webhook's token, its `valueGroup`, and leaves the "
              "webhook's ID, a snowflake of 19 digits (https://discord.com/developers/docs/reference#snowflakes), in the "
              "URL; percent-encoded in a query the URL is not read, and in a URL's user part only as `uri.credentials`")

ALL = tuple(context.name for context in F.CONTEXTS)
EVERY_CONTEXT = "*"
KNOWN: dict[tuple[str, str], tuple[str, tuple[str, ...] | str]] = {
    ("slack-webhook", "percent-encoded"): ("a webhook URL percent-encoded inside another URL's query is not read",
                                           ("url-query",)),
    ("teams-incoming-webhook", "percent-encoded"): ("a webhook URL percent-encoded inside another URL's query is not "
                                                    "read", ("url-query",)),
    ("telegram-bot-token", "percent-encoded"): ("the `:` of the token is `%3A` in a query", ("url-query",)),
    ("discord-webhook", "id"): (WEBHOOK_ID, EVERY_CONTEXT),
    ("stripe-organization-key", "missing"): (MISSING + " (`sk_org_live_`, https://docs.stripe.com/keys)", EVERY_CONTEXT),
    ("stripe-webhook-secret", "missing"): (MISSING + " (`whsec_`, https://docs.stripe.com/webhooks)", EVERY_CONTEXT),
    ("flutterwave-secret-key", "missing"): (MISSING + ": only `FLWSECK_TEST-` is read, not the live `FLWSECK-`",
                                            EVERY_CONTEXT),
    ("braintree-access-token", "missing"): (MISSING + " (`access_token$production$`)", EVERY_CONTEXT),
    ("azure-redis-cache", "missing"): (MISSING + " (Purview's Azure Redis Cache connection string)", EVERY_CONTEXT),
    # Where `&` is written `&amp;` (XML, HTML, a property list), Titus's `kingfisher.jdbc.3` (rule 48 of the benchmark)
    # reads `;password=` as a property of the URL, and the password is masked exactly: those contexts are pinned.
    ("jdbc-postgres-password", "missing"): (MISSING + ": a `password=` query parameter of a JDBC URL (Kingfisher's "
                                            "`jdbc-query` is refused: RE2 does not read its repetition), read only "
                                            "where `&` is written `&amp;`", tuple(sorted(set(ALL) - {
                                                "html-attribute", "plist", "plist-one-line", "xml-attribute",
                                                "xml-element"}))),
    ("alibaba-access-key-id", "missing"): (MISSING + ": the AccessKey ID names a user and its secret verifies it, so "
                                           "Gitleaks's `alibaba-access-key-id` stays out by rule 23 and Betterleaks reads "
                                           "the ID only as a part of `alibaba-secret-key`", EVERY_CONTEXT),
    ("notion-token", "missing"): ("the rules read `ntn_` and 11 digits, a shape Notion does not document; the "
                                  "synthetic token has none", EVERY_CONTEXT),
    ("mapbox-secret-token", "context"): (CONTEXT_BOUND, (
        "bare", "bare-no-newline", "after-text-no-newline", "python-call", "k8s-data-base64", "url-query",
        "embedded-sentence", "concatenated", "html-attribute", "sql", "markdown-code")),
    # Rule 33 of the benchmark took Titus's `np.mailchimp.1`, which reads the key within 20 characters of `mailchimp`
    # or `mc` in any form (XML, JSON with escaped quotes, a template, a verbatim string): far from the name it stays.
    ("mailchimp-api-key", "context"): (CONTEXT_BOUND, (
        "bare", "bare-no-newline", "after-text-no-newline", "plist", "plist-one-line", "python-call",
        "k8s-data-base64", "terraform", "url-query", "embedded-sentence", "concatenated", "html-attribute", "sql",
        "markdown-code")),
    **{(name, "over"): (OVER_URI, tuple(sorted(NAMED - {"env", "env-export", "env-crlf", "env-bom", "yaml", "ini",
                                                        "properties", "dockerfile-env", "dockerfile-arg",
                                                        "compose-list", "compose-map", "k8s-stringdata",
                                                        "github-actions"}
                                               | {"shell-curl-bearer", "shell-curl-header", "python-call",
                                                  "concatenated", "html-attribute", "sql", "markdown-code"})))
       for name in ("postgres-uri", "mysql-uri", "mongodb-srv-uri")},
    ("jwt", "over"): (OVER_ESCAPE, ("json-escaped-quotes", "shell-backslash-quotes")),
    # Values without a prefix: only a provider's setting name tells them, and these settings are read at the setting's
    # own name in `.env` files and, by rule 47 of the benchmark, in YAML (Compose, GitHub Actions); a .NET `appSettings`
    # value is read under any key (`dotnet.configuration-secret`)
    ("twilio-auth-token", "named"): ("Twilio's auth token (32 hex digits) is read only at `TWILIO_AUTH_TOKEN` in `.env` "
                                     "files and in YAML's forms of rule 47 (Compose, GitHub Actions), and as a .NET "
                                     "`appSettings` value: not at `twilio_auth_token` in YAML, JSON, TOML, INI, XML, "
                                     "properties or Terraform, nor in a Dockerfile, a property list, a shell script "
                                     "or code",
                                     tuple(sorted(NAMED - {
                                         "env", "env-double-quotes", "env-single-quotes", "env-export",
                                         "env-export-comment", "env-crlf", "env-bom", "compose-list", "compose-map",
                                         "github-actions", "xml-attribute"}))),
    ("aws-secret-access-key", "named"): ("the AWS secret key's rule needs `=`, `:` or `=>` right after the name and an "
                                         "unquoted or quoted value: XML, plist and code forms lose it",
                                         ("xml-element", "xml-attribute", "plist", "plist-one-line",
                                          "typescript-template", "csharp-verbatim", "json-escaped-quotes",
                                          "shell-backslash-quotes", "terraform")),
}


def _known(fmt: str, context: str) -> str | None:
    for (name, _gap), (reason, contexts) in KNOWN.items():
        if name == fmt and (contexts == EVERY_CONTEXT or context in contexts):
            return reason
    return None


def _cases(fmt: F.Format):
    for context in F.CONTEXTS:
        if not F.applies(fmt, context) or fmt.kind == "named" and context.name not in NAMED:
            continue
        yield context


# Formats whose provider rule needs the provider's name nearby (CONTEXT_BOUND): where a generic rule masks the value
# exactly (a curl header, a .NET setting), the mask is right and only the provider's ID is missing.
NAME_BOUND = {"mailchimp-api-key", "mapbox-secret-token"}


def _verdict(fmt: F.Format, context: F.Context) -> dict:
    name, text, span, core = context.render(fmt, fmt.value())
    result = F.verdict(text, name, span, core, fmt)
    if result["status"] == "wrong-id" and (fmt.kind == "named" or fmt.name == "paystack-secret-key"
                                           or fmt.name in NAME_BOUND or context.whole_line):
        # No provider prefix (or Stripe's own shape, for Paystack's key), a provider rule bound to a name, or a password
        # of a URL masked with the URL: a generic or a sibling ID is the right one.
        accepted = GENERIC | {"stripe"}
        if any(rule.split(".")[0] in accepted for rule in result["ids"]):
            result["status"] = "ok"
    return result


@pytest.mark.parametrize("fmt", F.FORMATS, ids=lambda fmt: fmt.name)
def test_each_format_is_masked_exactly_in_every_file_it_can_stand_in(fmt):
    failed = {}
    for context in _cases(fmt):
        if _known(fmt.name, context.name):
            continue
        result = _verdict(fmt, context)
        if result["status"] != "ok":
            failed[context.name] = (result["status"], result["ids"])
    assert failed == {}


def _known_cases():
    for (name, gap), (reason, contexts) in KNOWN.items():
        fmt = F.BY_NAME[name]
        chosen = [context.name for context in _cases(fmt) if contexts == EVERY_CONTEXT or context.name in contexts]
        yield pytest.param(name, tuple(chosen), id=f"{name}-{gap}", marks=pytest.mark.xfail(strict=True, reason=reason))


@pytest.mark.parametrize("name, contexts", list(_known_cases()))
def test_known_gaps_of_the_catalogue(name, contexts):
    fmt = F.BY_NAME[name]
    assert contexts
    assert {context: _verdict(fmt, F.CONTEXT_BY_NAME[context])["status"] for context in contexts} == dict.fromkeys(
        contexts, "ok")


def _over_cases():
    """The known gaps that mask more than the secret: inexact, yet no character of the secret is in clear. The strict
    xfail above passes on any status but `ok`, so these cases also assert what they keep."""
    for (name, gap), (_reason, contexts) in KNOWN.items():
        if gap == "over":
            yield pytest.param(name, tuple(c.name for c in _cases(F.BY_NAME[name]) if c.name in contexts), id=name)


@pytest.mark.parametrize("name, contexts", list(_over_cases()))
def test_a_known_over_mask_still_masks_every_character_of_the_secret(name, contexts):
    fmt = F.BY_NAME[name]
    assert contexts
    statuses = {context: _verdict(fmt, F.CONTEXT_BY_NAME[context])["status"] for context in contexts}
    assert {context: status for context, status in statuses.items() if status in ("missed", "partial")} == {}


def _id_cases():
    """The known gaps that leave a webhook's ID readable. The strict xfail above passes on any status but `ok`, so
    these cases also assert that the token after the ID, the URL's last segment, stays masked whole: everywhere but in
    a percent-encoded query, where the reason says the URL is not read."""
    for (name, gap), (_reason, contexts) in KNOWN.items():
        if gap == "id":
            yield pytest.param(name, tuple(c.name for c in _cases(F.BY_NAME[name])
                                           if contexts == EVERY_CONTEXT or c.name in contexts), id=name)


@pytest.mark.parametrize("name, contexts", list(_id_cases()))
def test_a_known_readable_id_still_leaves_its_token_masked(name, contexts):
    token = dataclasses.replace(F.BY_NAME[name], core=lambda value: (value.rindex("/") + 1, len(value)))
    statuses = {}
    for context in contexts:
        file, text, span, core = F.CONTEXT_BY_NAME[context].render(token, token.value())
        statuses[context] = F.verdict(text, file, span, core, token)["status"]
    assert len(statuses) >= 40
    assert {context: status for context, status in statuses.items() if status in ("missed", "partial")} == {
        "url-query": "missed"}


def test_the_oracle_covers_sixty_formats_in_twelve_contexts_each():
    assert len(F.FORMATS) >= 60
    assert len({fmt.url for fmt in F.FORMATS}) >= 40
    assert all(sum(1 for _ in _cases(fmt)) >= 12 for fmt in F.FORMATS)


# Adjacent values. Delimiters that are part of some token alphabet (`-`, `_`, `.`, `+`, `/`, `=`, `~`) are left out.
DELIMITERS = (",", ";", " ", "\t", "|", "\n", "\r\n", ":", "&", '"', "'", "`", "\\", "(", ")", "<", ">", "[", "]", "{",
              "}", "#", "!", "?", "@", "*", "%", "$", "^", "\u00a0")
ENDS_AT_QUOTE_OR_SPACE = {"|", "\\", "(", "!", "?", "*", "%", "$", "^", "\u00a0"}
ADJACENT_KNOWN = {
    **{name: (BOUNDARY, ENDS_AT_QUOTE_OR_SPACE) for name in (
        "pulumi-access-token", "square-access-token", "shippo-live-token", "sendgrid-api-key",
        "anthropic-admin-key", "openrouter-key", "planetscale-password", "supabase-secret-key", "jwt")},
    "azure-ad-client-secret": ("Betterleaks's `azure-ad-client-secret` reads the secret only between its own "
                               "delimiters, and security-utilities' `SEC101/156` (rule 30) only a secret with `7Q~` "
                               "or `8Q~`: the second value has `2Q~`", {";", "|", "&", "<", "[", "]", "{", "}", "#",
                                                                          "!", "?", "@", "*", "%", "$", "^",
                                                                          "\u00a0"}),
    **{name: (CONTEXT_BOUND + ": alone on a line it is not read", set(DELIMITERS)) for name in (
        "mailchimp-api-key", "mapbox-secret-token")},
    **{name: (MISSING, set(DELIMITERS)) for name in (
        "alibaba-access-key-id", "stripe-organization-key", "stripe-webhook-secret", "braintree-access-token",
        "flutterwave-secret-key", "notion-token")},
    "discord-webhook": (WEBHOOK_ID, set(DELIMITERS)),
}


def _alphabet(fmt: F.Format) -> set[str]:
    return set().union(*(set(fmt.value(f"/{index}")) for index in range(8)))


def _adjacent(fmt: F.Format, delimiter: str) -> bool:
    one, two = fmt.value(), fmt.value("/second")
    text = one + delimiter + two
    found = secret_mask._engine().findings(text, "notes.txt")
    covered = {index for item in found for index in range(item.start, item.end)}
    masked = secret_mask.masked(text, "notes.txt")["text"]
    kept = masked[len(one):len(one) + len(delimiter)] == delimiter
    return kept and covered == set(range(len(one))) | set(range(len(one) + len(delimiter), len(text)))


def _adjacent_cases(known: bool):
    for fmt in F.FORMATS:
        if fmt.kind != "token":
            continue
        alphabet = _alphabet(fmt)
        reason, gaps = ADJACENT_KNOWN.get(fmt.name, (None, set()))
        chosen = [d for d in DELIMITERS if not set(d) & alphabet and (d in gaps) == known]
        if chosen:
            marks = [pytest.mark.xfail(strict=True, reason=reason)] if known else []
            yield pytest.param(fmt, tuple(chosen), id=fmt.name, marks=marks)


@pytest.mark.parametrize("fmt, delimiters", list(_adjacent_cases(False)))
def test_two_credentials_side_by_side_are_both_masked(fmt, delimiters):
    assert [repr(d) for d in delimiters if not _adjacent(fmt, d)] == []


@pytest.mark.parametrize("fmt, delimiters", list(_adjacent_cases(True)))
def test_known_gaps_of_adjacent_credentials(fmt, delimiters):
    assert all(_adjacent(fmt, d) for d in delimiters)


def test_a_secret_shared_separator_is_kept_for_the_next_secret():
    """A rule that reads the character after its secret must not take it from the secret that follows: the engine
    looks again from the secret's end, not from the match's end (as Go's and Rust's `FindAll` do)."""
    scanner = engine.Engine([engine.Rule("t:token", r"(?:\A|[ ,])(tok_[a-z0-9]{8})(?:[ ,]|\z)", 1)])
    one, two = "tok_" + "a1b2c3d4", "tok_" + "e5f6a7b8"
    for delimiter in (" ", ","):
        text = one + delimiter + two
        assert [text[f.start:f.end] for f in scanner.findings(text)] == [one, two]


# Base64: a credential written in a Kubernetes Secret's `data`, in a `.dockerconfigjson`, or anywhere in base64
def _b64(text: str) -> str:
    return base64.b64encode(text.encode()).decode()


def test_a_kubernetes_secret_s_data_is_masked_where_its_base64_encodes_a_credential():
    token = F.BY_NAME["github-classic-pat"].value()
    uri = F.BY_NAME["postgres-uri"].value()
    key = F.BY_NAME["rsa-private-key"].value() + "\n"
    head = "apiVersion: v1\nkind: Secret\nmetadata:\n  name: app\ntype: Opaque\ndata:\n"
    text = head + f"  token: {_b64(token)}\n  url: {_b64(uri)}\n  key.pem: {_b64(key)}\n  plain: {_b64('hello')}\n"
    checked = secret_mask.masked(text, "deploy/secret.yaml")
    lines = checked["text"].split("\n")
    assert lines[:6] == head.split("\n")[:6]
    assert lines[6] == "  token: " + "*" * len(_b64(token))
    assert lines[7] == "  url: " + "*" * len(_b64(uri))  # a URI with a password is masked whole, as in plain text
    assert set(lines[8].removeprefix("  key.pem: ")) == {"*"}
    assert lines[9] == "  plain: " + _b64("hello")
    assert "github.pat" in checked["kinds"] and checked["found"] == 3  # a value and what its base64 holds: one secret


def test_a_docker_config_json_holds_its_auth_in_base64_twice():
    token = F.BY_NAME["github-classic-pat"].value()
    config = json.dumps({"auths": {"ghcr.io": {"auth": _b64("ci:" + token)}}})
    text = f"apiVersion: v1\nkind: Secret\ntype: kubernetes.io/dockerconfigjson\ndata:\n  .dockerconfigjson: {_b64(config)}\n"
    checked = secret_mask.masked(text, "pull-secret.yaml")
    assert "github.pat" in checked["kinds"] and _b64(config) not in checked["text"]


def test_a_secret_inside_encoded_text_is_masked_at_the_groups_that_encode_it():
    token = F.BY_NAME["github-classic-pat"].value()
    config = "log_level: debug\nport: 8080\ngithub_token: " + token + "\nretries: 3\n"
    encoded = _b64(config)
    checked = secret_mask.masked(f"  config.yaml: {encoded}\n", "secret.yaml")["text"].removeprefix("  config.yaml: ")
    start = config.index(token)
    first, last = start // 3 * 4, -(-(start + len(token)) // 3) * 4
    assert checked == encoded[:first] + "*" * (last - first) + encoded[last:] + "\n"


def test_base64url_is_decoded_as_base64():
    token = F.BY_NAME["github-classic-pat"].value()
    value = token + " " * (3 - len(token) % 3) + "~~~"  # `~~~` at a multiple of three bytes: `+` in base64, `-` here
    encoded = base64.urlsafe_b64encode(value.encode()).decode()
    assert set("-_") & set(encoded)
    assert secret_mask.masked(f"auth: {encoded}\n", "config.yaml")["kinds"] == ["github.pat"]


def test_binary_and_short_runs_are_not_decoded_text():
    """As gitleaks's decoder: a run of 16 characters or more (`detect/codec/encodings.go`), kept when its value is
    printable (`detect/codec/base64.go`): here, UTF-8 text without control characters but tab and line breaks."""
    text = "port: 8080\tname: app\n"
    assert [decoded for *_, decoded in engine._decoded_runs(_b64(text).encode())] == [text]
    assert list(engine._decoded_runs(_b64("abcdefghi").encode())) == []  # 12 characters
    assert list(engine._decoded_runs(_b64("\x00\x01 password: hunter2 \x02").encode())) == []
    assert list(engine._decoded_runs(base64.b64encode(hashlib.sha512(b"x").digest()))) == []


def _decoded_by_definition(data: bytes):
    """`engine._decoded_runs` as its docstring defines it: each run of `BASE64_RUN`, decoded with base64url's `-` and
    `_` read as `+` and `/`, kept when it is UTF-8 text without control characters but tab and line breaks."""
    for match in re.finditer(engine.BASE64_RUN, data):
        body = match.group().rstrip(b"=")
        try:
            text = base64.b64decode(body + b"=" * (-len(body) % 4), b"-_", validate=True).decode("utf-8")
        except (binascii.Error, UnicodeDecodeError):
            continue
        if not any(char < " " and char not in "\t\n\r" or char == "\x7f" for char in text):
            yield match.start(), match.end(), text


def _runs_of_every_kind() -> list[bytes]:
    """Texts made of base64 and base64url of short texts (padded or not), runs that begin with each of the 66 digits,
    of every length, and what stands between them, in a deterministic order."""
    draw, digits, texts = F.Draw("runs of every kind"), F.B64 + "-_", []
    plain = F.ALNUM + " \t\n:=/-_.\u00e9\u20ac\x01\x7f\U0001F600"
    for index in range(1320):
        pieces = []
        for part in range(1 + index % 4):
            kind = (index + part) % 3
            if kind == 0:
                value = draw.chars(plain, 1 + draw.bytes(1)[0] % 40).encode()
                written = base64.b64encode(value) if index % 2 else base64.urlsafe_b64encode(value)
                pieces.append(written.rstrip(b"=") if index % 5 == 0 else written)
            elif kind == 1:
                pieces.append((digits[index % 66] + draw.chars(digits, 10 + index % 20)).encode())
            else:
                pieces.append(draw.chars(' \n=:"\u00e9.\x00', 1 + index % 3).encode())
        texts.append(b"".join(pieces))
    return texts


def test_a_run_is_decoded_as_its_definition_reads_it():
    """SEC-ADV-11: the runs that cannot be text are left out before they are decoded (`engine._runs`); what is left
    out is no text by the definition either, and what is kept is the same text at the same place."""
    texts = _runs_of_every_kind()
    found = [list(engine._decoded_runs(data)) for data in texts]
    assert found == [list(_decoded_by_definition(data)) for data in texts]
    assert sum(map(len, found)) > 300  # both sides read many runs that are text


def test_a_run_that_cannot_be_text_reaches_no_decoder(monkeypatch):
    """SEC-ADV-11: the 4.3 million runs of the 80 projects of the benchmark were each decoded, and 300 were text. A run
    whose first digit cannot begin text (`A` writes a first byte below 4) or whose length is one more than a multiple
    of four (no base64) is left out first."""
    calls, decode = [], binascii.a2b_base64
    monkeypatch.setattr(binascii, "a2b_base64", lambda data, **options: calls.append(data) or decode(data, **options))
    draw, text = F.Draw("runs that are no text"), "port: 8080\tname: app\n"
    runs = ["A" + draw.chars(F.B64, 23) for _ in range(100)] + ["c" + draw.chars(F.B64, 20) for _ in range(100)]
    found = list(engine._decoded_runs(" ".join([*runs, _b64(text)]).encode()))
    assert [decoded for *_, decoded in found] == [text] and len(calls) == 1


@pytest.mark.parametrize("text", [
    "integrity sha512-" + base64.b64encode(hashlib.sha512(b"left-pad").digest()).decode(),  # binary: not text
    "data:image/png;base64," + base64.b64encode(b"\x89PNG\r\n\x1a\n" + hashlib.sha256(b"img").digest() * 8).decode(),
    "  tls.crt: " + _b64("-----BEGIN CERTIFICATE-----\nMIIB" + "A" * 60 + "\n-----END CERTIFICATE-----\n"),
    "  username: " + _b64("postgres") + "\n  password: " + _b64("changeme"),  # a chosen password, as in plain text
    "  config: " + _b64("log_level: debug\nport: 8080\n"),
])
def test_base64_that_encodes_no_credential_is_left_as_it_is(text):
    assert secret_mask.masked(text, "secret.yaml") == {"text": text, "found": 0, "kinds": []}


# A Secret's `data` key is the name of the file it is mounted as; rules that read only some files (`Rule.path`)
FILES_BY_NAME = [(".npmrc", lambda: "//registry.npmjs.org/:_auth" + "Token=" + F.Draw("npmrc").chars(F.ALNUM, 36) + "\n"),
                 (".env", lambda: "TWILIO_AUTH" + "_TOKEN=" + F.Draw("twilio-env").chars(F.HEX, 32) + "\n")]


@pytest.mark.parametrize("name, content", FILES_BY_NAME, ids=[name for name, _ in FILES_BY_NAME])
def test_a_file_read_by_name_is_masked_under_its_own_name(name, content):
    assert secret_mask.masked(content(), name)["found"] == 1


@pytest.mark.xfail(strict=True, reason="decoded text is read under the outer file's name, so a rule that reads only "
                                       "some files does not run on a file a Secret's `data` carries in base64")
@pytest.mark.parametrize("name, content", FILES_BY_NAME, ids=[name for name, _ in FILES_BY_NAME])
def test_a_file_in_a_secret_s_data_is_masked_as_that_file(name, content):
    text = f"apiVersion: v1\nkind: Secret\nmetadata:\n  name: app\ndata:\n  {name}: {_b64(content())}\n"
    assert secret_mask.masked(text, "deploy/secret.yaml")["found"] == 1


# Properties
TOKENS = [fmt for fmt in F.FORMATS if fmt.kind == "token" and not _known(fmt.name, "bare")]
SAFE = st.text(st.characters(blacklist_categories=("Cs",), blacklist_characters="\r\n\t \u00a0"), max_size=40)
FILLER = st.text(st.characters(blacklist_categories=("Cs",)), max_size=200)
PROPERTY = settings(max_examples=150, deadline=None, suppress_health_check=[HealthCheck.too_slow])


def _covered(text: str, name: str = "notes.txt") -> set[int]:
    return {index for item in secret_mask._engine().findings(text, name) for index in range(item.start, item.end)}


@PROPERTY
@given(st.sampled_from(TOKENS), SAFE, SAFE, st.sampled_from([" ", "\n", "\r\n", "\t", " = ", ": "]))
def test_random_text_around_a_credential_is_kept_and_the_credential_masked(fmt, before, after, separator):
    value = fmt.value()
    assume(not _covered(before) and not _covered(after))
    text = before + separator + value + separator.rstrip(" =:") + "\n" + after
    start = len(before) + len(separator)
    checked = secret_mask.masked(text, "notes.txt")
    assert checked["text"][:start] == text[:start]
    assert checked["text"][start:start + len(value)] == "*" * len(value)
    assert checked["text"][start + len(value):] == text[start + len(value):] or _covered(text) > set(
        range(start, start + len(value)))


@PROPERTY
@given(st.lists(st.one_of(FILLER, st.sampled_from(TOKENS).map(lambda fmt: fmt.value())), max_size=6),
       st.sampled_from(["notes.txt", ".env", "config.yaml", "app.py", "settings.json"]))
def test_masking_is_idempotent_and_keeps_length_and_line_breaks(parts, name):
    text = "\n".join(parts)
    once = secret_mask.masked(text, name)
    twice = secret_mask.masked(once["text"], name)
    assert twice["text"] == once["text"] and twice["found"] == 0
    assert len(once["text"].encode("utf-16-le")) == len(text.encode("utf-16-le"))
    assert [i for i, c in enumerate(once["text"]) if c in "\r\n"] == [i for i, c in enumerate(text) if c in "\r\n"]
    assert all(a == b or b == "*" for a, b in zip(text, once["text"]))


@PROPERTY
@given(st.sampled_from(TOKENS), FILLER, FILLER)
def test_unrelated_text_never_removes_a_finding(fmt, before, after):
    value = fmt.value()
    alone = _covered(value)
    assert alone == set(range(len(value)))
    joined = before + "\n\n" + value + "\n\n" + after
    shift = len(before) + 2
    assert {index - shift for index in _covered(joined)} >= alone


@PROPERTY
@given(st.text(max_size=300), st.text(max_size=30))
def test_arbitrary_unicode_raises_nothing_but_gap(text, name):
    try:
        checked = secret_mask.masked(text, name)
    except Gap:
        assert any(0xD800 <= ord(c) <= 0xDFFF for c in text)  # a lone surrogate has no UTF-16 of its own
        return
    assert len(checked["text"]) == len(text)


# Mutations of a credential: masked whole, or not at all (a part of a token left in clear is a leak)
def _mutations(fmt: F.Format):
    value = fmt.value()
    alphabet = sorted(_alphabet(fmt) - set("-_.+/=~:$"))
    extra = F.Draw(fmt.name + "/extra").chars("".join(alphabet), 12)
    yield "truncated", value[:-3]
    yield "extended", value + extra
    yield "upper", value.upper()
    yield "lower", value.lower()
    yield "swapped", value[:-6] + value[-1:-7:-1]
    yield "hyphen", value[:len(value) // 2] + "-" + value[len(value) // 2:]


FIXED_LENGTH = ("a fixed-length rule without an end boundary (`ghp_` and 36 characters, `glpat-` and 20) masks the "
                "first characters of a longer run and leaves the rest in clear (rule 44 of the benchmark: a boundary "
                "would leave a token followed by a letter or a digit wholly in clear; a row of `docs/upstream-gaps.md`)")
EXTENDED_KNOWN = {"digitalocean-pat", "github-classic-pat", "github-oauth", "github-user-to-server",
                  "github-server-to-server", "github-refresh", "github-fine-grained-pat", "gitlab-deploy-token",
                  "gitlab-runner-token", "gitlab-trigger-token", "gitlab-feed-token", "gitlab-oauth-secret",
                  "circleci-personal-token", "doppler-personal-token", "grafana-service-account", "npm-access-token",
                  "clojars-deploy-token", "duffel-live-token", "teams-incoming-webhook", "age-secret-key"}


def _mutation_cases():
    for fmt in TOKENS:
        for label in ("extended", "swapped"):
            marks = [pytest.mark.xfail(strict=True, reason=FIXED_LENGTH)] if (
                label == "extended" and fmt.name in EXTENDED_KNOWN) else []
            yield pytest.param(fmt, label, id=f"{fmt.name}-{label}", marks=marks)


@pytest.mark.parametrize("fmt, label", list(_mutation_cases()))
def test_a_mutated_credential_is_masked_whole_or_not_at_all(fmt, label):
    value = dict(_mutations(fmt))[label]
    covered = _covered(f"value: {value}\n") & set(range(7, 7 + len(value)))
    assert not covered or covered == set(range(7, 7 + len(value)))


# Public identifiers, references and placeholders
def _hex(seed: str, length: int) -> str:
    return F.Draw(seed).chars(F.HEX, length)


# The example pair of https://docs.aws.amazon.com/IAM/latest/UserGuide/id_credentials_access-keys.html, joined here
AWS_DOCS = ("AKIA" + "IOSFODNN7" + "EXAMPLE", "".join(("wJalrXUtnFEMI", "/K7MDENG/", "bPxRfiCY", "EXAMPLEKEY")))
PUBLIC = [
    ("uuid", "request_id: " + str(uuid.UUID(_hex("uuid", 32))) + "\n"),
    ("git-sha", "commit " + _hex("sha1", 40) + "\nMerge: " + _hex("a", 7) + " " + _hex("b", 7) + "\n"),
    ("sha256", "sha256:" + _hex("sha256", 64) + "\n"),
    ("action-pin", "      - uses: actions/checkout@" + _hex("pin", 40) + " # v4\n"),
    ("npm-lock", json.dumps({"node_modules/left-pad": {"version": "1.3.0", "resolved":
                             "https://registry.npmjs.org/left-pad/-/left-pad-1.3.0.tgz", "integrity": "sha512-"
                             + base64.b64encode(hashlib.sha512(b"lp").digest()).decode()}}, indent=2)),
    ("yarn-lock", 'left-pad@^1.3.0:\n  version "1.3.0"\n  resolved "https://registry.yarnpkg.com/left-pad/-/left-pad-'
                  '1.3.0.tgz#' + _hex("y", 40) + '"\n  integrity sha1-' + base64.b64encode(hashlib.sha1(b"y").digest())
     .decode() + "\n"),
    ("pnpm-lock", "  /left-pad@1.3.0:\n    resolution: {integrity: sha512-" + base64.b64encode(
        hashlib.sha512(b"pnpm").digest()).decode() + "}\n"),
    ("go-sum", "github.com/pkg/errors v0.9.1 h1:" + base64.b64encode(hashlib.sha256(b"go").digest()).decode() + "\n"),
    ("cargo-lock", '[[package]]\nname = "serde"\nversion = "1.0.0"\nchecksum = "' + _hex("cargo", 64) + '"\n'),
    ("image", '<img src="data:image/png;base64,' + base64.b64encode(b"\x89PNG\r\n\x1a\n" + hashlib.sha512(b"i")
                                                                    .digest() * 4).decode() + '">\n'),
    ("svg-path", '<path d="M10.5 3.2c1.1 0 2 .9 2 2v13.6c0 1.1-.9 2-2 2H3.4c-1.1 0-2-.9-2-2V5.2c0-1.1.9-2 2-2z"/>\n'),
    ("aws-docs", "aws_access_key_id = {}\naws_secret_access_key = {}\n".format(*AWS_DOCS)),
    ("stripe-publishable", "STRIPE_PUBLISHABLE_KEY=" + "pk" + "_live_" + F.Draw("pk").chars(F.ALNUM, 99) + "\n"),
    ("supabase-publishable", "SUPABASE_KEY=" + "sb" + "_publishable_" + F.Draw("sbp").chars(F.B64URL, 31) + "\n"),
]
TRANSLATIONS = ["Password", "Passwort", "Mot de passe", "Contrase\u00f1a", "Senha", "Parola d'ordine", "Wachtwoord",
                "Has\u0142o", "\u041f\u0430\u0440\u043e\u043b\u044c", "\u30d1\u30b9\u30ef\u30fc\u30c9",
                "\u5bc6\u7801", "\ube44\ubc00\ubc88\ud638", "\u0643\u0644\u0645\u0629 \u0627\u0644\u0645\u0631\u0648\u0631",
                "\u05e1\u05d9\u05e1\u05de\u05d4", "\u015eifre", "Heslo", "Jelsz\u00f3", "Salasana", "L\u00f6senord",
                "M\u1eadt kh\u1ea9u", "Kata sandi", "\u0e23\u0e2b\u0e31\u0e2a\u0e1c\u0e48\u0e32\u0e19",
                "Enter your password", "Forgot password?", "API key", "Secret key", "Access token"]
REFERENCES = ["${DB_PASSWORD}", "$DB_PASSWORD", "{{ .Values.db.password }}", "%(db_password)s",
              "process.env.DB_PASSWORD", "os.environ['DB_PASSWORD']", "${{ secrets.DB_PASSWORD }}",
              "<%= ENV['DB_PASSWORD'] %>", "#{DB_PASSWORD}", "${env:DB_PASSWORD}", "{{DB_PASSWORD}}",
              "%DB_PASSWORD%", "@DB_PASSWORD@", "$(DB_PASSWORD)", "${var.db_password}", "var.db_password",
              "settings.DB_PASSWORD", "ENV.fetch('DB_PASSWORD')"]
PLACEHOLDERS = ["changeme", "your-api-key-here", "<YOUR_TOKEN>", "xxxxxxxxxxxxxxxx", "REPLACE_ME", "TODO", "secret",
                "password", "null", "None", "undefined", "********", "<redacted>", "your_api_key", "sk_test_..."]


# Rule 46 of the benchmark: a token of a known shape is masked wherever it is (the owner's pact of 15 December 2026),
# and a sample key found is no harm (rule 10); a public value without a shape of its own goes under `except` instead.
OVER_MASKED = {"aws-docs": "the documentation's example key pair is masked as a real one (harmless: it is public; "
                           "rule 46 keeps it)",
               "stripe-publishable": "a publishable key, public by design, is masked (harmless over-masking; rule 46 "
                                     "keeps it: a token of a known shape)"}


@pytest.mark.parametrize("label, text", [pytest.param(label, text, id=label, marks=[pytest.mark.xfail(
    strict=True, reason=OVER_MASKED[label])] if label in OVER_MASKED else []) for label, text in PUBLIC])
def test_public_identifiers_are_not_masked(label, text):
    assert secret_mask.masked(text, "package-lock.json" if label == "npm-lock" else "notes.txt")["found"] == 0


@pytest.mark.parametrize("word", TRANSLATIONS)
@pytest.mark.parametrize("form, name", [('{{"password": "{w}", "api_key": "{w}"}}', "locales/xx.json"),
                                        ("password: {w}\ntoken: {w}\n", "config/locales/xx.yml"),
                                        ("password={w}\n", "messages.properties")])
def test_translations_of_password_are_not_masked(word, form, name):
    assert secret_mask.masked(form.format(w=word), name)["found"] == 0


@pytest.mark.parametrize("value", REFERENCES + PLACEHOLDERS)
@pytest.mark.parametrize("form, name", [("DB_PASSWORD={v}\n", ".env"), ('password: "{v}"\n', "config.yaml"),
                                        ('DB_PASSWORD = "{v}"\n', "settings.py"),
                                        ("spring.datasource.password={v}\n", "application.properties"),
                                        ("<password>{v}</password>\n", "settings.xml")])
def test_references_and_placeholders_are_not_masked(value, form, name):
    assert secret_mask.masked(form.format(v=value), name)["found"] == 0


def test_an_angle_bracket_placeholder_is_masked_where_a_protocol_rule_reads_it():
    """Rule 43 of the benchmark: the placeholders are Betterleaks's filter alone (the owner's choice «Solo i
    segnaposto»), which has no angle-bracket form, so MongoDB Atlas's `<db_password>` is masked as a password: no harm
    (rule 10), the model loses the placeholder's name."""
    text = "MONGODB_URI=mongodb+srv://app:<db_password>@cluster0.example.mongodb.net/?retryWrites=true\n"
    assert "<db_password>" not in secret_mask.masked(text, "notes.txt")["text"]


# Mutants of the implementation that the earlier suite did not kill (see the review report)
def test_carriage_returns_inside_a_masked_key_block_are_kept():
    block = F.BY_NAME["rsa-private-key"].value().replace("\n", "\r\n")
    checked = secret_mask.masked(block + "\r\n", "key.pem")
    assert checked["found"] and [i for i, c in enumerate(checked["text"]) if c in "\r\n"] == [
        i for i, c in enumerate(block + "\r\n") if c in "\r\n"]


def test_a_range_that_splits_a_surrogate_pair_is_refused():
    with pytest.raises(ValueError, match="surrogate"):
        secret_mask._mask("a\U0001F600b", [(1, 2)])


def test_two_rules_on_one_interval_count_one_secret():
    value = F.BY_NAME["github-classic-pat"].value()
    checked = secret_mask.masked(f'curl -H "Authorization: Bearer {value}" https://api.invalid\n', "call.sh")
    assert checked["found"] == 1 and len(checked["kinds"]) == 2


def test_findings_nested_in_one_secret_count_one_secret():
    value = F.BY_NAME["github-refresh"].value()  # read at 40 characters and at 80: one token
    assert secret_mask.masked(f"{value} {value}\n", "notes.txt")["found"] == 2


def test_a_tool_result_that_already_says_masked_secrets_is_withheld():
    value = F.BY_NAME["github-classic-pat"].value()
    assert secret_mask.tool_result({"masked_secrets": 0, "text": value}) == {
        "status": "withheld", "error": secret_mask.UNAVAILABLE}


def test_a_rule_whose_secret_matches_empty_finds_nothing():
    scanner = engine.Engine([engine.Rule("t:empty", r"key=(\w*)", 1)])
    assert scanner.findings("key= key=abc") == [engine.Finding("t:empty", 9, 12)]


def test_the_group_named_token_wins_wherever_it_stands():
    scanner = engine.Engine([engine.Rule("t:p", r"(?P<Token>\w+):(?P<user>\w+)@", "participating")])
    text = "t0ken:user@"
    [found] = scanner.findings(text)
    assert text[found.start:found.end] == "t0ken"


def _check_match(expression: str, text: str, name: str = "a.txt") -> checks.Match:
    import re2
    match = re2.compile(expression.encode()).search(text.encode())
    return checks.Match(match, match.start(1), match.end(1), name)


def test_a_key_block_body_under_a_hundred_characters_is_no_key():
    body = "MI" + F.Draw("short").chars(F.B64, 60)
    assert checks.privatekey(_check_match(r"x(\n)([A-Za-z0-9+/=\n]+)", "x\n" + body)) is False


def test_a_connection_string_whose_password_is_its_user_is_no_credential():
    user = F.Draw("same").chars(F.LOWER, 12)
    text = "postgres" + "://" + user + ":" + user + "@db.invalid/app"
    match = _check_match("(postgres:" + r"//(?P<username>[^:]+):(?P<password>[^@]+)@)", text)
    assert checks.connection_string(match) is False
