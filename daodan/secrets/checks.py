"""Python checks for ported Secretlint rules and Daodan's scoped credential literals.

Secretlint's rules (`@secretlint/core`, `src/builtin/rules/<rule>/index.ts`) report a match only after a check in
their `report`: a checksum, a decoded payload, a placeholder. `daodan.secrets.secretlint` reads each rule's expressions
from Secretlint's own source; what its `report` checks is here, one function per check, each a port of the function it
names, with the same order of tests. The engine calls a rule's check (`Rule.check`) with the match and keeps the match
only if the check passes. `secretlint.PORTS` holds, for each rule, the sha256 of the file these checks were ported
from: a release that changes the file makes `daodan secrets build` fail until the port is read again.

Evaluated: running Secretlint's `report` functions in its own JavaScript engine (a JavaScript runtime per text, which
this package removes); a regular expression for each check (a checksum or a decoded JSON is not one). The expressions
below run on the text of a match, which has no grammar.
"""
from __future__ import annotations

import base64
import binascii
import json
import math
import re
import zlib
from collections.abc import Callable
from dataclasses import dataclass

# JavaScript's `\s` (ECMA-262 WhiteSpace and LineTerminator), as Secretlint's checks read it.
JS_SPACE = "\t\n\v\f\r \xa0  -     　﻿"
BASE64 = frozenset("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/")
BASE62 = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz"


@dataclass(frozen=True)
class Match:
    """A match of a rule, as a check reads it: the RE2 match on the text's UTF-8 bytes, its secret's span, and the
    name the text comes under."""

    match: object
    start: int
    end: int
    name: str

    def group(self, key: int | str) -> str | None:
        """A group as JavaScript's `match.groups` or `match.captures` gives it: its text, or None if it took no part.
        By number, JavaScript's own: group 0 of the RE2 match is around the lookarounds, group 1 is the secret."""
        found = self.match.group(key + 1 if isinstance(key, int) else key.encode("utf-8"))  # a bytes pattern
        return None if found is None else found.decode("utf-8", "surrogatepass")

    @property
    def text(self) -> str:
        """JavaScript's `match.text`, the secret."""
        return self.group(0) or ""


def _atob(text: str) -> str:
    """JavaScript's `atob` (WHATWG forgiving-base64 decode), whose result is a string of one character per byte.
    Raises `ValueError` where `atob` throws."""
    text = text.translate({ord(char): None for char in "\t\n\f\r "})
    if len(text) % 4 == 0 and text.endswith("="):
        text = text[:-2] if text.endswith("==") else text[:-1]
    if len(text) % 4 == 1 or not set(text) <= BASE64:
        raise ValueError("not base64")
    try:
        return base64.b64decode(text + "=" * (-len(text) % 4)).decode("latin-1")
    except binascii.Error as error:
        raise ValueError(str(error)) from None


def _btoa(text: str) -> str:
    return base64.b64encode(text.encode("latin-1")).decode("ascii")


def _json(text: str):
    """JavaScript's `JSON.parse`, which reads no `NaN` or `Infinity`. Raises `ValueError`."""
    def refuse(constant: str):
        raise ValueError(constant)
    return json.loads(text, parse_constant=refuse)


def _finite_number(value) -> bool:
    """Whether a value of `JSON.parse` is a JavaScript number that `Number.isFinite` accepts."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return False
    try:
        return math.isfinite(float(value))
    except OverflowError:  # an integer past a double: Infinity in JavaScript
        return False


def onepassword(match: Match) -> bool:
    """`is1PasswordServiceAccountToken` of the rule `1password`: the token's base64 is a JSON object or array."""
    try:
        value = _json(_atob((match.group(1) or "").replace("-", "+").replace("_", "/")))
    except ValueError:
        return False
    return isinstance(value, (dict, list))


def aws_secret_access_key(match: Match) -> bool:
    """The rule `aws`, its secret access key: not the key of AWS's own example (`BUILTIN_IGNORED`)."""
    return (match.group(1) or "") != "wJalrXUtnFEMI/K7MDENG/bPxRfiCYEXAMPLEKEY"


BASICAUTH_IGNORED = ("localhost", "127.0.0.1", "password", "mypassword", "myusername", "{password}", "${password}",
                     "{{password}}", "{username}", "${username}", "{{username}}", "YOUR_PASSWORD", "YOUR_USERNAME",
                     "REPLACE_WITH_PASSWORD", "REPLACE_WITH_USERNAME")
_BASICAUTH_IGNORED_LOWER = tuple(word.lower() for word in BASICAUTH_IGNORED)
VARIABLES = tuple(re.compile(expression) for expression in (
    r"\$\{[^}]{1,50}\}", r"\{\{[^}]{1,50}\}\}", r"\{[^}]{1,50}\}", r"%[A-Z_]{1,30}%", r"\$[A-Z_]{1,30}"))
CONNECTION_VARIABLES = (*VARIABLES, re.compile(r"\$\([^)]{1,50}\)"))
REPEATED = re.compile(r"(.)\1{3,}")  # JavaScript's `^(.)\1{3,}$`, on a password without line breaks


def basicauth(match: Match) -> bool:
    """`isLikelyRealUsername` and `isLikelyRealPassword` of the rule `basicauth`."""
    username, password = match.group("user"), match.group("password")
    if not username or not password:
        return False
    if len(username) < 2 or any(pattern.search(username) for pattern in VARIABLES):
        return False
    username_lower = username.lower()
    if any(word in username_lower for word in _BASICAUTH_IGNORED_LOWER):
        return False
    if len(password) < 4 or any(pattern.search(password) for pattern in VARIABLES):
        return False
    password_lower = password.lower()
    if any(word in password_lower for word in _BASICAUTH_IGNORED_LOWER):
        return False
    return not REPEATED.fullmatch(password)


CONNECTION_IGNORED = ("localhost", "127.0.0.1", "example.com", "example.org", "test.com", "password", "username",
                      "secret", "mypassword", "myusername", "root", "admin", "user", "pass", "{password}",
                      "${password}", "{{password}}", "{username}", "${username}", "{{username}}", "YOUR_PASSWORD",
                      "YOUR_USERNAME", "REPLACE_WITH_PASSWORD")
_CONNECTION_IGNORED_LOWER = frozenset(word.lower() for word in CONNECTION_IGNORED)


def connection_string(match: Match) -> bool:
    """`isLikelyRealCredential` of the rule `database-connection-string`."""
    username, password = match.group("username"), match.group("password")
    if not username or not password or username == password or len(password) < 4:
        return False
    if any(pattern.search(password) for pattern in CONNECTION_VARIABLES):
        return False
    if password.lower() in _CONNECTION_IGNORED_LOWER:
        return False
    return not REPEATED.fullmatch(password)


def _package_file(name: str) -> bool:
    return not name or name.endswith(("package.json", "package-lock.json"))


def npm_package_file(match: Match) -> bool:
    """`isPackageFile` of the rule `npm`, its token in a URL: only in a `package.json` or `package-lock.json`."""
    return _package_file(match.name)


def npm_npmrc(match: Match) -> bool:
    """The rule `npm`, its `_authToken`: only in a `.npmrc` (`isNpmrc`), never in a package file."""
    return not _package_file(match.name) and match.name.endswith(".npmrc")


def nuntiq(match: Match) -> bool:
    """`checksum` of the rule `nuntiq`: the CRC32 (IEEE) of the random part, as 6 base62 digits."""
    value, digits = zlib.crc32((match.group("random") or "").encode("utf-8")), ""
    for _ in range(6):
        digits, value = BASE62[value % 62] + digits, value // 62
    return digits == match.group("sum")


PEM_SPACE = re.compile(f"[{JS_SPACE}]|\\\\n")  # `/\s|\\n/g` of the rule `privatekey`
PEM_MAGIC = ("MI", "b3BlbnNzaC1rZXktdjE")  # ASN.1's SEQUENCE and `openssh-key-v1`, in base64


def privatekey(match: Match) -> bool:
    """`validateBase64KeyContent` of the rule `privatekey`: base64, at least 100 characters, and the magic bytes of
    a key."""
    content = PEM_SPACE.sub("", match.group(1) or "")
    unpadded = content.rstrip("=")
    if not unpadded or not set(unpadded) <= BASE64 or len(content) < 100:
        return False
    return content.startswith(PEM_MAGIC)


def sendgrid(match: Match) -> bool:
    """The rule `sendgrid`: a key is 69 characters long (`match.text.length`, in UTF-16 units)."""
    return len(match.text.encode("utf-16-le")) // 2 == 69


def sentry_organization(match: Match) -> bool:
    """`isOrganizationPayload` of the rule `sentry`: the payload is base64 that encodes itself again, of a JSON object
    with a finite number `iat`."""
    encoded = (match.group("payload") or "").replace("-", "+").replace("_", "/")
    try:
        decoded = _atob(encoded)
        if _btoa(decoded).rstrip("=") != encoded.rstrip("="):
            return False
        data = _json(decoded)
    except ValueError:
        return False
    return isinstance(data, dict) and "iat" in data and _finite_number(data["iat"])


GCP_PRIVATE_KEY = re.compile(f"-----BEGIN[{JS_SPACE}]?(DSA|RSA|EC|PGP|OPENSSH)?[{JS_SPACE}]?PRIVATE KEY")  # its own


def gcp_service_account(match: Match) -> bool:
    """`reportIfFoundPrivateKeyJSONFormat` of the rule `gcp`: the whole text is the JSON of a service account key,
    with `private_key_id` and a `private_key` that holds a private key."""
    content = match.text
    if "private_key_id" not in content:
        return False
    try:
        data = _json(content)
    except ValueError:
        return False
    if not isinstance(data, dict) or "private_key_id" not in data or "private_key" not in data:
        return False
    key = data["private_key"]
    return isinstance(key, str) and GCP_PRIVATE_KEY.search(key) is not None


# Placeholder words can follow a provider prefix in the captured token.
EXAMPLE_MARKER = re.compile(r"(?:^|[_-])your[_-](?:api[_-])?(?:key|token|password)[_-]here(?:[_-]|$)", re.I)


def configured_literal(match: Match) -> bool:
    """Keep long literal tokens at explicit credential settings. RE2 cannot pair quotes by backreference.

    With quotes the captures are opening quote, value and closing quote. A delimited value such as
    a Maven server password has one capture. Exclude plain words, numeric IDs and common references.
    A leading `/` is no reference: base64 (RFC 4648) writes `/` for 63, so one random value in 64 starts with it,
    and the placeholder policy already leaves the absolute paths of common folders alone.
    """
    if match.match.re.groups == 3:
        if match.group(0) != match.group(2):
            return False
        value = match.group(1)
    else:
        value = match.text
    if not value or value.lower().startswith(("your_", "your-", "replace_", "replace-", "example_", "example-",
                                               "process.env.", "os.environ.", "secrets.", "env.", "file:")):
        return False
    # A fixed token prefix can supply the only letters in a placeholder such as cs_ plus forty zeros.
    if EXAMPLE_MARKER.search(value):
        return False
    payload = value.rsplit("_", 1)[-1]
    if len(payload) >= 20 and len(set(payload.lower())) == 1:
        return False
    return any(c.isdigit() for c in value) and any(c.isalpha() for c in value)


def mnemonic(match: Match) -> bool:
    """Mask the English BIP-39 shape at named settings. No dictionary, checksum or key derivation."""
    return match.group(0) == match.group(2) and len((match.group(1) or "").split()) in (12, 15, 18, 21, 24)


CHECKS: dict[str, Callable[[Match], bool]] = {
    "mnemonic": mnemonic,
    "configured_literal": configured_literal,
    "onepassword": onepassword, "aws_secret_access_key": aws_secret_access_key, "basicauth": basicauth,
    "connection_string": connection_string, "npm_package_file": npm_package_file, "npm_npmrc": npm_npmrc,
    "nuntiq": nuntiq, "privatekey": privatekey, "sendgrid": sendgrid, "sentry_organization": sentry_organization,
    "gcp_service_account": gcp_service_account,
}
