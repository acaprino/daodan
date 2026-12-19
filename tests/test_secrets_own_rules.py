"""Daodan's own secret rules (`patterns` in `daodan/secrets/data/secret-rules.json`), in the engine with every other
rule: what each masks, and what it must leave alone.

    python -B -m pytest -q -p no:cacheprovider tests/test_secrets_own_rules.py

LaunchDarkly (the owner's decision of 16 December 2026): its documentation says only that SDK keys start with `sdk-`
and mobile keys with `mob-`, which "do not need to be kept secret", and gives API tokens no format. The rule reads
`sdk-` and a UUID, 40 characters as the catalogues' rules read after the word `launchdarkly`; a key of another shape
is not masked by it. Keys are built here from a hash, so no scanner of this repository reads one.

Amazon Bedrock short-term keys: the catalogues' rule reads only the fixed prefix `bedrock-api-key-` and the base64 of
`bedrock.amazonaws.com`, so the mask stopped there and left the presigned URL with its signature readable. AWS's token
generator writes the whole key as that prefix and the base64 of the presigned URL; the own rule takes all of it.

Django draws `SECRET_KEY` from `abcdefghijklmnopqrstuvwxyz0123456789!@#$%^&*(-_=+)` (`get_random_secret_key`); the rule
read only part of that alphabet and missed 768 of 800 such keys, so its value class holds the whole alphabet.

ADO.NET and ODBC connection strings (rules 35 and 37 of the benchmark): Titus's rule stopped a password at `$`, `%`,
`*` or `{`, which the connection string syntax allows in a value; the own rule takes it whole, to the `;`, quote or
space that ends it, as far after the server as Titus's rule reads. It leaves a value that starts with punctuation and
holds one of the four among its first four characters (a reference or a template), and Python's keyword arguments.

Named settings in YAML (rule 47 of the benchmark): the names of an environment file hold a literal in the forms their
tools write in YAML too, Compose's `environment` (a map, a list), Kubernetes's `EnvVar`, GitHub Actions's `env` and
GitLab CI's `variables`; the names, the value's shape and its checks are those of the environment file.

SQLAlchemy's URLs (rule 49): `dialect+driver://username:password@host/database`, whose password no catalogue reads
after a driver. References in Python's formats (`{password}`, `%(password)s`) are left alone: the password holds no
brace, and `%` only as URL encoding (`%40`), as SQLAlchemy asks for special characters.
"""
from __future__ import annotations

import base64
import hashlib
import uuid

import pytest

from daodan.secrets import engine, patterns


@pytest.fixture(scope="module")
def scanner():
    return patterns.scanner()


def _uuid(seed: str) -> str:
    return str(uuid.UUID(hashlib.md5(seed.encode()).hexdigest()))


SDK = "sdk" + "-" + _uuid("launchdarkly synthetic sdk key")


def masked(scanner, text: str, name: str = "a.txt") -> list[tuple[str, str]]:
    return [(finding.rule, text[finding.start:finding.end]) for finding in scanner.findings(text, name)]


@pytest.mark.parametrize("name, text", [
    (".env", f"LAUNCHDARKLY_SDK_KEY={SDK}\n"),
    (".env", f"LD_KEY={SDK}"),  # no word `launchdarkly`: the catalogues' rules miss it
    ("config.yaml", f"featureFlags:\n  sdkKey: \"{SDK}\"\n"),
    ("app.js", f"const client = LaunchDarkly.init('{SDK}');\n"),
    ("main.py", f"client = ldclient.Config(\"{SDK}\")\n"),
    ("settings.json", f"{{\"key\": \"{SDK}\\n\"}}"),
])
def test_a_launchdarkly_sdk_key_is_masked_wherever_it_stands(scanner, name, text):
    assert ("launchdarkly.sdk-key", SDK) in masked(scanner, text, name)


@pytest.mark.parametrize("text", [
    f"request_id = {_uuid('a request')}",  # a UUID alone is no key
    # "Client-side IDs do not need to be kept secret": Titus's rule for them is under `except` for it
    "LD_CLIENT_SIDE_ID=" + hashlib.md5(b"client side id").hexdigest()[:24],
    f"LD_KEY=sdk-{_uuid('not hex').replace('a', 'z').replace('b', 'y')}",  # not hexadecimal
    "LD_KEY=sdk-" + hashlib.md5(b"no dashes").hexdigest(),  # not a UUID
    f"aws-sdk-{_uuid('a longer name')}",  # part of a longer name
    f"LD_KEY={SDK}-staging",  # part of a longer token
    "LAUNCHDARKLY_SDK_KEY=YOUR_SDK_KEY",
    "sdk-key: sdk-key-123abc",  # the documentation's placeholders
    "\"@launchdarkly/node-server-sdk\": \"9.7.1\", \"sdk-version\": \"1.2.3\"",
])
def test_what_only_looks_like_a_launchdarkly_sdk_key_is_left_alone(scanner, text):
    assert [rule for rule, _ in masked(scanner, text, ".env")] == []


def test_a_mobile_key_is_not_this_rule_s_and_the_catalogues_mask_it_after_the_provider_s_name(scanner):
    """"Mobile keys do not need to be kept secret": the rule leaves `mob-` alone. Betterleaks's and Titus's rules mask
    any 40 characters after `launchdarkly`, a mobile key too: no harm (benchmark rule 10, a value of another shape),
    and they are the ones that mask an SDK key of a shape this rule does not read."""
    key = f"mob-{_uuid('a mobile key')}"
    assert masked(scanner, f"MOBILE_KEY={key}") == []
    assert {rule for rule, _ in masked(scanner, f"LAUNCHDARKLY_MOBILE_KEY={key}")} == {
        "launchdarkly.access-token"}


def test_adjacent_keys_share_the_separator(scanner):
    text = SDK + "," + SDK
    assert masked(scanner, text) == [("launchdarkly.sdk-key", SDK)] * 2


def _literal(label: str) -> str:
    return hashlib.sha256(label.encode()).hexdigest()[:32]


@pytest.mark.parametrize("path", [".env", "web/.env.local", "web/.env.template", "qa/server.env", ".flaskenv"])
def test_scoped_settings_mask_whole_literals_only(path):
    from daodan.core import secret_mask

    password, secret = _literal("db"), _literal("signing")
    text = (f"# é\r\nexport POSTGRES_PASSWORD = '{password}'  # rotate\r\n"
            f'JWT_SECRET="{secret}"\nMYSQL_ROOT_PASSWORD={password}')
    checked = secret_mask.masked(text, path)
    assert checked["text"] == text.replace(password, "*" * len(password)).replace(secret, "*" * len(secret))
    assert checked["kinds"] == ["dotenv.password", "dotenv.signing-secret"]
    assert secret_mask.read_by_name(path)


@pytest.mark.parametrize("name", ["", "notes.md", "env.py", "file.env.json", ".env/README", "en.json"])
def test_literal_settings_require_an_environment_file(scanner, name):
    assert not masked(scanner, "POSTGRES_PASSWORD=" + _literal("elsewhere"), name)


@pytest.mark.parametrize("value", [
    "changethis", "DATABASE_PASSWORD", "false", "this_is_a_password_for_tests", "0" * 24, "a" * 32,
    "${DATABASE_PASSWORD_123}", "${{ secrets.DB_PASSWORD }}", "{{ vault.database_password }}",
    "process.env.DATABASE_PASSWORD_123", "your_password_goes_here_1234", "example-not-a-secret-1234",
    "/etc/secrets/2026/password", "'unterminated" + _literal("open"), _literal("close") + '"',
    "'" + _literal("mismatch") + '"', _literal("reference") + "${SUFFIX}", _literal("space") + " extra",
])
def test_scoped_literal_negatives(scanner, value):
    assert not masked(scanner, "POSTGRES_PASSWORD=" + value, ".env.example")


GENERIC_SHAPES = ("[A-Za-z0-9_+./~=-]{20,256}", "[A-Za-z0-9!%&*+./:=?@^_~-]{20,256}")
BASE64URL_LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz-_"


def _without_digit(seed: str, length: int = 32) -> str:
    """A random value of base64url's letters, `-` and `_`: no digit, as one 20-character key in 30 is."""
    digest = hashlib.sha256(seed.encode()).digest() * 2
    return "".join(BASE64URL_LETTERS[byte % len(BASE64URL_LETTERS)] for byte in digest[:length])


@pytest.mark.xfail(strict=True, reason="`configured_literal` keeps a value only with a digit, as Gitleaks's and "
                   "Betterleaks's generic rules drop `^[a-zA-Z_.-]+$`; rule 42 of the benchmark (an entropy floor) "
                   "also masked the reference `settings.DB_PASSWORD`, and telling the two apart takes Betterleaks's "
                   "token-efficiency filter (a BPE vocabulary), which the engine does not run")
def test_a_random_value_without_a_digit_is_masked_at_every_named_setting(scanner):
    names = [key for rule in patterns.load()["patterns"] if rule.get("dotenv") and rule["regex"] in GENERIC_SHAPES
             for key in rule["keywords"]]
    assert len(names) >= 130
    missed = [key for key in names if (value := _without_digit(key)) not in {
        text for _, text in masked(scanner, f"{key}={value}\n", ".env")}]
    assert missed == []


@pytest.mark.parametrize("key", [
    "DB_PASSWORD_FILE", "OTHER_POSTGRES_PASSWORD", "POSTGRES_PASSWORD_BACKUP", "DB_USER",
    "DATABASE_ID", "GIT_COMMIT", "SOME_API_KEY", "# DB_PASSWORD", "password",
])
def test_a_long_identifier_or_comment_is_not_a_credential_setting(scanner, key):
    assert not masked(scanner, key + "=" + _literal("id"), ".env")


@pytest.mark.parametrize("name, prefix, suffix, identity", [
    ("api/settings.py", "SECRET_KEY = '", "'", "django.secret-key"),
    ("app/config.py", 'SECRET_KEY = "', '"', "flask.secret-key"),
    (".m2/settings.xml", "<password>", "</password>", "maven.server-password"),
    ("app/build.gradle.kts", 'credentials { password = "', '" }', "gradle.credentials"),
])
def test_configuration_literals_are_path_scoped(scanner, name, prefix, suffix, identity):
    token = _literal(name)
    text = prefix + token + suffix
    assert (identity, token) in masked(scanner, text, name)
    assert not masked(scanner, text, "en.json")
    assert not masked(scanner, prefix + "${SOME_PASSWORD}" + suffix, name)


def test_duplicate_named_settings_and_invalid_names_are_not_admitted():
    entry = dict(id="sample", dotenv=True, regex="[A-Za-z0-9]{32}", secretGroup=2)
    for keys in (["KEY|OTHER"], ["nested.name"], [], ["KEY", "KEY"]):
        with pytest.raises(ValueError, match="literal setting names"):
            patterns.engine_rule(dict(entry, keywords=keys), "daodan")


def test_scoped_rules_refuse_incompatible_captures_or_missing_paths():
    entry = dict(id="sample", dotenv=True, regex="(abc)[A-Za-z0-9]{32}", secretGroup=2, keywords=["ACCESS_KEY"])
    assert "configured literals need" in patterns.engine_rule(entry, "daodan")
    malformed = engine.Rule("sample", r"(abc)", 1, check="configured_literal")
    with pytest.raises(engine.Refused, match="file scope"):
        engine.Engine([malformed])


def test_woocommerce_prefix_does_not_make_a_repeated_placeholder_a_secret(scanner):
    setting = "WOOCOMMERCE_CONSUMER_SECRET="
    for repeated in ("0", "a", "f"):
        assert not masked(scanner, setting + "cs_" + repeated * 40, ".env")
    key = "cs_" + hashlib.sha256(b"synthetic consumer secret").hexdigest()[:40]
    assert masked(scanner, setting + key, ".env") == [("woocommerce.consumer-secret", key)]


@pytest.mark.parametrize("count", [11, 12, 13, 15, 18, 21, 23, 24, 25])
def test_mnemonic_shape_is_scoped_to_named_settings(scanner, count):
    from daodan.core import secret_mask

    value = " ".join(["zexample"] * count)
    text = f'export SEED_PHRASE="{value}" # example\n'
    if count in (12, 15, 18, 21, 24):
        assert masked(scanner, text, ".env") == [("wallet.mnemonic", value)]
        assert secret_mask.masked(text, ".env")["text"] == text.replace(value, "*" * len(value))
    else:
        assert not masked(scanner, text, ".env")
    assert not masked(scanner, text, "prose.txt")
    assert not masked(scanner, text.replace("SEED_PHRASE", "COMMENTS"), ".env")
    assert not masked(scanner, text.replace('"', "'", 1), ".env")


@pytest.mark.parametrize("setting, masked_too", [("ATUIN_ENCRYPTION_KEY", True), ("ATUIN_KEY", False)])
def test_atuin_reads_its_key_from_atuin_encryption_key(scanner, setting, masked_too):
    """`atuin login` reads the 24 words of its key from `ATUIN_ENCRYPTION_KEY` (`KEY_ENV` in
    `crates/atuin/src/command/client/account/login.rs`); `ATUIN_KEY` is only the key file's path in `atuin doctor`."""
    value = " ".join(["zexample"] * 24)
    found = masked(scanner, f"{setting}={value}\n", ".env")
    assert found == ([("wallet.mnemonic", value)] if masked_too else [])


def test_mnemonic_requires_the_dotenv_capture_contract():
    malformed = engine.Rule("sample", r"(abc)", 1, check="mnemonic")
    with pytest.raises(engine.Refused, match="file scope"):
        engine.Engine([malformed])
    entry = dict(id="sample", dotenv=True, regex="abc", secretGroup=2, keywords=["ACCESS_KEY"])
    with pytest.raises(ValueError, match="unsupported dotenv check"):
        patterns.engine_rule(dict(entry, check="privatekey"), "daodan")


@pytest.mark.parametrize("key, value, identity", [
    ("BROWSERBASE_API_KEY", "bb_live_" + _literal("browser"), "browserbase.api-key"),
    ("OMDB_API_KEY", "a7b3cd98", "omdb.api-key"),
    ("WOLFRAM_ALPHA_APPID", "A1B2C3-D4E5F6G7H8", "wolframalpha.app-id"),
    ("REPLIT_DB_URL", "https://kv.replit.com/v0/" + _literal("kv"), "replit.database-url"),
])
def test_specific_settings_keep_values_in_scope(scanner, key, value, identity):
    text = key + "=" + value
    assert (identity, value) in masked(scanner, text, ".env")
    assert (identity, value) not in masked(scanner, text, "notes.txt")
    assert not masked(scanner, key + "=${DEMO_TOKEN}", ".env")
    assert not masked(scanner, key + "=short", ".env")


@pytest.mark.parametrize("value", ["bb_live_your_key_here_1234567890", "bb_live_lowercase_identifier_without_digits_or_caps",
                                   "bb_test_" + _literal("wrong prefix")])
def test_browserbase_leaves_placeholders_and_other_prefixes_alone(scanner, value):
    assert not masked(scanner, "BROWSERBASE_API_KEY=" + value, ".env")


@pytest.mark.parametrize("prefix, identity", [
    ("X-MSTR-AuthToken: ", "microstrategy.auth-token"),
    ("Authorization: LOW ABCDEFGH:", "internet-archive.s3-secret"),
])
def test_header_rules_mask_only_the_value(scanner, prefix, identity):
    from daodan.core import secret_mask

    value = _literal(prefix)
    text = prefix.lower() + value + "\r\n"
    assert masked(scanner, text, "request.http") == [(identity, value)]
    assert secret_mask.masked(text, "request.http")["text"] == text.replace(value, "*" * len(value))
    for candidate in ("X-" + text, prefix + "${DEMO_TOKEN}", prefix + "short", prefix + value + " extra"):
        assert not masked(scanner, candidate, "request.http")


@pytest.mark.parametrize("key", ["JWT_SECRET", "NEXT_SERVER_ACTIONS_ENCRYPTION_KEY", "DB_PASSWORD", "INFLUXDB_TOKEN"])
def test_a_base64_value_that_starts_with_a_slash_is_masked(scanner, key):
    """RFC 4648 writes 63 as `/`: one `openssl rand -base64` value in 64 starts with it."""
    import base64

    digest = (hashlib.sha512 if key == "INFLUXDB_TOKEN" else hashlib.sha256)(key.encode()).digest()  # 86 or 43
    value = "/" + base64.b64encode(digest).decode()[1:]
    assert [text for _rule, text in masked(scanner, f"{key}={value}\n", ".env")] == [value]


def _bedrock_short_lived(seed: str) -> str:
    """`bedrock-api-key-` and the base64 of a SigV4 presigned bedrock.amazonaws.com URL, as AWS's token generator
    (aws-bedrock-token-generator-python, token_generator.py) writes it."""
    h = hashlib.sha256(seed.encode()).hexdigest()
    url = ("bedrock.amazonaws.com/?Action=CallWithBearerToken&X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=ASIA"
           + h[:16].upper() + "%2F20261217%2Fus-east-1%2Fbedrock%2Faws4_request&X-Amz-Date=20261217T120000Z"
           "&X-Amz-Expires=43200&X-Amz-SignedHeaders=host&X-Amz-Signature=" + h + "&Version=1")
    return "bedrock-api-key-" + base64.b64encode(url.encode()).decode()


@pytest.mark.parametrize("name, prefix, suffix", [
    (".env", "AWS_BEARER_TOKEN_BEDROCK=", "\n"),
    ("app.py", 'os.environ["AWS_BEARER_TOKEN_BEDROCK"] = "', '"\n'),
    ("example.sh", 'curl -H "Authorization: Bearer ', '" https://bedrock-runtime.us-east-1.amazonaws.com/model/m/converse\n'),
])
def test_a_short_term_bedrock_key_is_masked_whole(scanner, name, prefix, suffix):
    from daodan.core import secret_mask

    token = _bedrock_short_lived(name)
    text = prefix + token + suffix
    assert ("aws.amazon-bedrock-api-key-short-lived", token) in masked(scanner, text, name)
    assert secret_mask.masked(text, name)["text"] == prefix + "*" * len(token) + suffix
    assert secret_mask.masked(prefix + "bedrock-api-key-${TOKEN}" + suffix, name)["text"] == (
        prefix + "bedrock-api-key-${TOKEN}" + suffix)


DJANGO_CHARS = "abcdefghijklmnopqrstuvwxyz0123456789!@#$%^&*(-_=+)"  # django/core/management/utils.py


def _django_key(seed: str) -> str:
    digest = hashlib.sha256(seed.encode()).digest() * 2
    return "".join(DJANGO_CHARS[byte % len(DJANGO_CHARS)] for byte in digest[:50])


@pytest.mark.parametrize("quote", ["'", '"'])
@pytest.mark.parametrize("prefix", ["", "django-insecure-"])
def test_a_django_secret_key_from_its_own_alphabet_is_masked_whole(quote, prefix):
    from daodan.core import secret_mask

    keys = [prefix + _django_key(f"django synthetic key {index}") for index in range(20)]
    assert sum(bool(set(key) & set("#$()")) for key in keys) >= 10  # characters the rule used to stop at
    for key in keys:
        text = f"SECRET_KEY = {quote}{key}{quote}  # set in production\n"
        assert secret_mask.masked(text, "mysite/settings.py")["text"] == text.replace(key, "*" * len(key))
        assert secret_mask.masked(text, "mysite/urls.py")["text"] == text
    assert secret_mask.masked("SECRET_KEY = 'django-insecure-$(KEY)'\n", "settings.py")["text"] == (
        "SECRET_KEY = 'django-insecure-$(KEY)'\n")


@pytest.mark.parametrize("quote", ["", "'", '"'])
def test_a_django_secret_key_in_an_environment_file_is_masked_whole(quote):
    """Django's deployment checklist reads SECRET_KEY from the environment; the `.env` rule for that name read only
    `[A-Za-z0-9_+./~=-]`, so a key from get_random_secret_key (`!@#$%^&*()` included) was never masked there."""
    from daodan.core import secret_mask

    keys = [_django_key(f"django synthetic env key {index}") for index in range(20)]
    assert sum(bool(set(key) & set("!@#$%^&*()")) for key in keys) == 20
    for key in keys:
        text = f"SECRET_KEY={quote}{key}{quote}\n"
        assert secret_mask.masked(text, ".env")["text"] == text.replace(key, "*" * len(key))
    for placeholder in ("${SECRET_KEY}", "$(openssl rand -base64 32)", "changeme"):
        text = f"SECRET_KEY={quote}{placeholder}{quote}\n"
        assert secret_mask.masked(text, ".env")["text"] == text


# Connection strings (rule 35 of the benchmark): the connection string syntax ends a value at `;`, and a password may
# hold `$`, `%`, `*` and `{` (learn.microsoft.com/dotnet/framework/data/adonet/connection-string-syntax). Titus's
# `kingfisher.dotnet.connstring.1` stopped at them, so the rest of such a password stayed readable.
PASSWORD_CHARS = "ABCDEFGHJKLMNPQRSTUVWXYZabcdefghijkmnopqrstuvwxyz23456789$%*{}!@#^()-_=+[]?/.,:~"


def _password(seed: str, index: int) -> str:
    digest = hashlib.sha256(seed.encode()).digest()
    drawn = "".join(PASSWORD_CHARS[byte % len(PASSWORD_CHARS)] for byte in digest[:18])
    return "Q" + drawn[:8] + "$%*{"[index % 4] + drawn[8:]


@pytest.mark.parametrize("name, form", [
    ("appsettings.json", '{{"ConnectionStrings": {{"Default": "Server=tcp:db.internal.invalid,1433;Database=app;'
                         'User ID=svc;Password={pw};Encrypt=True;"}}}}\n'),
    ("Startup.cs", 'var cs = "Data Source=db.internal.invalid;Initial Catalog=app;User Id=svc;Password={pw};";\n'),
    ("odbc.ini", "Driver={{ODBC Driver 18 for SQL Server}};Server=db.internal.invalid;Uid=svc;PWD={pw};\n"),
    ("web.config", '<add name="Default" connectionString="Server=db.internal.invalid;Database=app;Password={pw}" />\n'),
])
def test_a_connection_string_password_is_masked_whole_past_dollar_percent_star_and_brace(name, form):
    from daodan.core import secret_mask

    passwords = [_password(f"connection string synthetic password {index}", index) for index in range(20)]
    for pw in passwords:
        text = form.format(pw=pw)
        assert secret_mask.masked(text, name)["text"] == text.replace(pw, "*" * len(pw)), text


@pytest.mark.parametrize("name, text", [
    ("__main__.py", "db = Server(server=instance.address, password=db_password, port=5432)\n"),
    ("__main__.py", "app = connect(server=sql_server.name, password=administrator_password)\n"),
    ("Db.cs", 'var cs = "Server=db;Database=app;Password=" + password + ";";\n'),
    ("db.ps1", "$cs = 'Server=db;Database=app;Password=$env:DB_PASSWORD;'\n"),
    ("run.cmd", "set CS=Server=db;Database=app;Password=%DB_PASSWORD%;\n"),
    ("NewPassword.cs", 'var cs = "Server=db;Database=app;NewPassword=keepsake9;";\n'),
])
def test_what_is_no_connection_string_password_is_left_alone(scanner, name, text):
    """Python's keyword arguments `server=…, password=…` (two `not_secret` of the review's extra corpus) are no
    connection string: its pairs end with `;`. A reference (`$env:…`, `%…%`) or code is no password, and a keyword is
    read only as a pair of its own."""
    assert [f for f in scanner.findings(text, name) if f.rule == "dotnet.connection-string"] == []


# Rule 37 of the benchmark: between the server's value and the password the rule reads what Titus's rule read, up to
# 200 characters outside quotes and line breaks, with any number of pairs. Rule 35's reader stopped at 10 pairs of at
# most 100 characters each, and left these passwords whole.
ORACLE_DESCRIPTOR = ("(DESCRIPTION = (ADDRESS = (PROTOCOL = TCP)(HOST = db.internal.invalid)(PORT = 1521)) "
                     "(CONNECT_DATA = (SERVICE_NAME = ORCL) (FAILOVER_MODE = (TYPE = SELECT))))")
NPGSQL_OPTIONS = ("Port=5432;Database=app;Pooling=true;Min Pool Size=0;Max Pool Size=100;Connection Lifetime=0;"
                  "Timeout=15;CommandTimeout=30;SslMode=Require;Trust Server Certificate=true;User Id=svc")
ATTACHED_FILE = (r"C:\Users\someone\Documents\Visual Studio 2022\Projects\CustomerPortal\CustomerPortal.Web"
                 r"\App_Data\CustomerPortal.mdf")


@pytest.mark.parametrize("name, form", [
    ("app.config", 'cs = "Server=db.internal.invalid;' + ";".join(f"Opt{i}=v{i}" for i in range(11))
     + ';Password={pw};"\n'),
    ("appsettings.json", '{{"Db": "Server=db.internal.invalid;' + NPGSQL_OPTIONS + ';Password={pw}"}}\n'),
    ("app.config", 'cs = "Server=db.internal.invalid;Application Name=' + "b" * 120 + ';Password={pw};"\n'),
    ("web.config", r'<add name="Db" connectionString="Data Source=.\SQLEXPRESS;AttachDbFilename=' + ATTACHED_FILE
     + ';User Instance=False;User ID=sa;Password={pw};" />\n'),
    ("web.config", '<add name="Ora" connectionString="Data Source=' + ORACLE_DESCRIPTOR
     + ';User Id=scott;Password={pw};" />\n'),
])
def test_a_connection_string_password_is_masked_whole_however_many_pairs_stand_before_it(name, form):
    from daodan.core import secret_mask

    for index in range(4):
        pw = _password(f"connection string synthetic password far {index}", index)
        text = form.format(pw=pw)
        assert secret_mask.masked(text, name)["text"] == text.replace(pw, "*" * len(pw)), text


@pytest.mark.parametrize("name, text", [
    ("db.rb", 'cs = "Server=db;Database=app;Password=#{pw};"\n'),  # Ruby: one of rule 31's code forms
    ("db.rb", "cs = \"Server=db;Database=app;Password=#{ENV['DB_PASSWORD']};\"\n"),
    ("database.rb", 'cs = "Data Source=db;User Id=app;Password=#{ENV.fetch("DB_PASSWORD")};"\n'),
    ("config.exs", 'cs = "Server=db;Database=app;Password=#{System.get_env("PW")};"\n'),  # Elixir
    ("web.config", '<add name="Db" connectionString="Server=db;Database=app;Password=#{DbPassword};" />\n'),  # Octopus
    ("web.config", '<add name="Db" connectionString="Server=db;Database=app;Password=#{DbPassword}#;" />\n'),
    ("app.yml.erb", "cs: Server=db;Database=app;Password=<%=pw%>;\n"),  # ERB
    ("database.yml.erb", "cs: Server=db;Database=app;Password=<%=ENV['DB_PASSWORD']%>;\n"),
    ("config.ini.php", 'dsn = "Server=db;Database=app;Password=<?=$pw?>;"\n'),  # PHP's short echo
    ("app.html", "<p>Server=db;Database=app;Password=[[${pw}]];</p>\n"),  # Thymeleaf
    ("app.html", "<p>Server=db;Database=app;Password=[(${pw})];</p>\n"),
    ("Db.cshtml", "<p>Server=db;Database=app;Password=@{pw};</p>\n"),  # Razor
])
def test_a_template_in_a_connection_string_is_left_as_written(name, text):
    """A value that starts with neither a letter nor a digit and holds `$`, `%`, `*` or `{` among its first four
    characters is where a reference or a template opens. Titus's rule required four characters without them at the
    start of every value, and rule 37 keeps that start; rule 35's reader masked these."""
    from daodan.core import secret_mask

    assert secret_mask.masked(text, name)["text"] == text


def _left(reason: str):
    return pytest.mark.xfail(strict=True, reason=reason)


AZURE_OPTIONS = ("Server=tcp:db.internal.invalid,1433;Database=app;Persist Security Info=False;"
                 "MultipleActiveResultSets=False;Encrypt=True;TrustServerCertificate=False;Connection Timeout=30;"
                 "Max Pool Size=200;Min Pool Size=5;Pooling=true;Application Name=App;User ID=svc")


@pytest.mark.parametrize("name, form, lead", [
    pytest.param("db.sh", "server=db.internal.invalid user=sa password={pw}\n", "", marks=_left(
        "pairs separated by a space are outside the connection string syntax, whose pairs end with `;`: "
        "Titus's rule read them after `server=`, rules 35 and 37 do not")),
    pytest.param("db.txt", "Server=db.internal.invalid, Password={pw}\n", "", marks=_left(
        "pairs separated by a comma are outside the syntax too, and Python's keyword arguments are written so "
        "(`server=…, password=…`, code: rule 9): Titus's rule read them, rules 35 and 37 do not")),
    pytest.param("app.config", 'cs = "Server=db.internal.invalid;Password={pw};"\n', "!@#$", marks=_left(
        "a value that starts with punctuation and holds `$`, `%`, `*` or `{` among its first four characters is "
        "read as a template's opening, as Titus's rule reads it (rule 37)")),
    pytest.param("appsettings.json", '{{"Db": "' + AZURE_OPTIONS + ';Password={pw};"}}\n', "", marks=_left(
        "more than 200 characters between the server's value and the password: Titus's reach, kept by rule 37")),
    pytest.param("Db.cs", 'var cs = @"Server=db.internal.invalid;\n    Database=app;\n    Password={pw};";\n', "",
                 marks=_left("a pair on a line of its own between the server and the password: the reader does not "
                             "cross a line break before the last `;`, as Titus's rule did not")),
    pytest.param("web.config", '<add name="Db" connectionString="Provider=SQLOLEDB.1;Password={pw};Persist Security '
                 'Info=True;User ID=sa;Initial Catalog=Northwind;Data Source=(local)" />\n', "", marks=_left(
                     "a password before the server: the reader looks only after `Data Source` or `Server`, as "
                     "Titus's rule did")),
    pytest.param("appsettings.json", '{{"Db": "Host=db.internal.invalid;Database=app;Username=svc;Password={pw}"}}\n',
                 "", marks=_left("Npgsql's `Host` keyword: the reader reads `Data Source` and `Server`, as Titus's "
                                 "rule did")),
    pytest.param("app.config", "cs = \"Server=db.internal.invalid;Password='{pw}';\"\n", "", marks=_left(
        "a quoted value, the syntax's form for a password that holds `;`: the reader starts no value at a quote, as "
        "Titus's rule did not")),
    pytest.param("app.config", 'cs = "Server=db.internal.invalid;Password={pw};"\n', "Kq7rTq9 ", marks=_left(
        "a value may hold a space, but the reader ends it at one, as Titus's rule did: the words after it stay "
        "readable")),
    pytest.param("Program.cs", 'var cs = "Server=db.internal.invalid;Username={pw};Password={pw};";\n', "",
                 marks=_left("a password that is also the user name stays readable at the user name: the reader "
                             "masks the password alone, where Titus's rule masked the whole string (rule 35's "
                             "correction); a chosen password in code is outside the owner's pact of 15 December")),
])
def test_what_the_connection_string_reader_leaves(name, form, lead):
    """The limits of rule 37, each a known hole with its cause (docs/upstream-gaps.md, the Titus row)."""
    from daodan.core import secret_mask

    pw = lead + _password("connection string synthetic password left", 1)
    text = form.format(pw=pw)
    assert secret_mask.masked(text, name)["text"] == text.replace(pw, "*" * len(pw))


# Rule 47 of the benchmark: each form as its tool's reference writes it, with the file names it takes.
YAML_FORMS = {
    "compose map": ("docker-compose.yml", "services:\n  db:\n    environment:\n      {key}: {value}\n"),
    "compose map, quoted": ("compose.yaml", 'services:\n  db:\n    environment:\n      "{key}": "{value}"  # rotate\n'),
    "compose list": ("compose.yml", "services:\n  db:\n    environment:\n      - {key}={value}\r\n"),
    "compose list, quoted": ("deploy/docker-compose.prod.yaml", "    environment:\n      - '{key}={value}'\n"),
    "kubernetes env": ("k8s/deployment.yaml",
                       "      containers:\n      - name: db\n        env:\n        - name: {key}\n          value: \"{value}\"\n"),
    "github actions env": (".github/workflows/ci.yml", "jobs:\n  test:\n    env:\n      {key}: {value}\n"),
    "gitlab ci variables": (".gitlab-ci.yml", "variables:\n  {key}:\n    value: '{value}'\n    description: rotate\n"),
}
SETTINGS = [  # a name of each kind of value, with the identity it is masked as
    ("POSTGRES_PASSWORD", _literal("yaml postgres"), "dotenv.password"),
    ("MARIADB_PASSWORD", _literal("yaml mariadb"), "dotenv.password"),
    ("JWT_SECRET", _literal("yaml jwt"), "dotenv.signing-secret"),
    ("NX_CLOUD_ACCESS_TOKEN", _literal("yaml nx"), "dotenv.access-token"),
    ("RAILS_MASTER_KEY", _literal("yaml rails"), "rails.master-key"),
    ("SEED_PHRASE", " ".join(["zexample"] * 12), "wallet.mnemonic"),
]


@pytest.mark.parametrize("form", sorted(YAML_FORMS))
@pytest.mark.parametrize("key, value, identity", SETTINGS)
def test_a_named_setting_is_masked_in_its_yaml_forms(form, key, value, identity):
    from daodan.core import secret_mask

    name, template = YAML_FORMS[form]
    text = template.format(key=key, value=value)
    checked = secret_mask.masked(text, name)
    assert checked["text"] == text.replace(value, "*" * len(value))
    assert checked["kinds"] == [identity]


@pytest.mark.parametrize("name, text", [
    ("docker-compose.yml", "      POSTGRES_PASSWORD: changethis\n"),  # short: it goes as written (owner, 10 December 2026)
    ("docker-compose.yml", "      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD:?set it}\n"),
    ("docker-compose.yml", "      - POSTGRES_PASSWORD=${POSTGRES_PASSWORD}\n"),
    (".github/workflows/ci.yml", "      POSTGRES_PASSWORD: ${{ secrets.POSTGRES_PASSWORD }}\n"),
    ("k8s/deployment.yaml", "        - name: POSTGRES_PASSWORD\n          valueFrom:\n            secretKeyRef: {name: db, key: pw}\n"),
    ("docker-compose.yml", "      postgres_password: " + _literal("lower case") + "\n"),  # names are exact
    ("docker-compose.yml", "      POSTGRES_USER: " + _literal("user") + "\n"),
    ("docker-compose.yml", "      POSTGRES_PASSWORD_FILE: /run/secrets/" + _literal("file") + "\n"),
    ("docker-compose.yml", "      # POSTGRES_PASSWORD: " + _literal("comment") + "\n"),
    ("docker-compose.yml", "      - POSTGRES_PASSWORD=" + "a" * 32 + "\n"),  # `configured_literal`: a digit and a letter
    ("docker-compose.yml", "      POSTGRES_PASSWORD: '" + _literal("quotes") + '"\n'),
    ("compose.json", '{"POSTGRES_PASSWORD": "' + _literal("json") + '"}\n'),  # not YAML
    ("notes.md", "      POSTGRES_PASSWORD: " + _literal("prose") + "\n"),
])
def test_yaml_forms_leave_short_values_references_and_other_files_alone(scanner, name, text):
    assert not masked(scanner, text, name)


@pytest.mark.parametrize("length", [6, 8, 14, 17, 19])
@pytest.mark.parametrize("name, template", [(".env", "POSTGRES_PASSWORD={value}\n"),
                                            ("docker-compose.yml", "      POSTGRES_PASSWORD: {value}\n")])
def test_a_short_chosen_database_password_goes_as_written(scanner, length, name, template):
    """COV-05, closed by the owner's rule of 10 December 2026: «A short chosen value such as
    POSTGRES_PASSWORD=changethis still goes as the project wrote it.» At the database images' password names
    (`POSTGRES_PASSWORD`, `MYSQL_ROOT_PASSWORD`, `MYSQL_PASSWORD`, `MARIADB_ROOT_PASSWORD`, `MARIADB_PASSWORD`) the 105
    projects of the benchmark hold 220 literals of 4 to 17 characters, 219 in the forms Daodan reads; a named password
    is read from 20."""
    assert not masked(scanner, template.format(value=_literal(f"short {length}")[:length]), name)
    value = _literal(f"twenty {length}")[:20]
    assert masked(scanner, f"POSTGRES_PASSWORD={value}\n", ".env") == [("dotenv.password", value)]


@pytest.mark.parametrize("key", ["MARIADB_ROOT_PASSWORD", "MARIADB_PASSWORD", "MYSQL_PASSWORD"])
def test_the_mariadb_and_mysql_images_passwords_are_named_settings(scanner, key):
    """Rule 49: the MariaDB image (its Knowledge Base, «MariaDB Docker Environment Variables») and the MySQL image
    (Docker's official images) document them; a literal stands at each in 4 to 6 of the 105 projects."""
    value = _literal(key)
    assert masked(scanner, f"{key}={value}\n", ".env") == [("dotenv.password", value)]
    assert masked(scanner, f"      - {key}={value}\n", "compose.yaml") == [("dotenv.password", value)]


def test_every_named_setting_brings_its_yaml_forms_with_its_identity_and_overrides():
    register = patterns.load()
    owner = {ref: name for name, refs in register["identities"].items() for ref in refs}
    named = [rule for rule in register["patterns"] if rule.get("dotenv") is True]
    assert len(patterns.READERS["daodan"]([])) == len(register["patterns"]) + len(patterns.FORMS) * len(named)
    for rule in named:
        ref = f"daodan:{rule['id']}"
        for form in patterns.FORMS:
            assert owner[f"{ref}#{form}"] == owner[ref]
            assert register["overrides"].get(f"{ref}#{form}") == register["overrides"].get(ref)
    with pytest.raises(ValueError, match="unsupported dotenv form"):
        patterns.engine_rule(dict(named[0], dotenv="json"), "daodan")


@pytest.mark.xfail(strict=True, reason="rule 47 of the benchmark reads a named setting in an environment file and in "
                   "a `.yaml` or `.yml` file's block map entry, entry with `value:` on the next line and list item, "
                   "each with its scalar on the line of its key or of its `value:`: a Dockerfile's `ENV`, JSON, TOML, "
                   "YAML's flow collections, block scalars, explicit keys, anchors and tags, a scalar on the line "
                   "after its key or its `value:`, Kubernetes's `value:` before `name:` or after a comment or blank "
                   "line, GitLab's `description:` before `value:`, Compose's `- KEY=\"value\"` and `- KEY='value'` "
                   "and YAML under another file name stay a known gap, counted in the 105 projects in rule 47's "
                   "results")
@pytest.mark.parametrize("name, template", [
    ("Dockerfile", "ENV POSTGRES_PASSWORD={value}\n"),
    ("app.json", '{{"env": {{"POSTGRES_PASSWORD": "{value}"}}}}\n'),
    ("config.toml", 'POSTGRES_PASSWORD = "{value}"\n'),
    ("compose.yaml", "      POSTGRES_PASSWORD: >-\n        {value}\n"),
    (".gitlab-ci.yml", "variables:\n  POSTGRES_PASSWORD:\n    description: rotate\n    value: '{value}'\n"),
    ("compose.yaml", '      - POSTGRES_PASSWORD="{value}"\n'),
    ("compose.yaml", "      - POSTGRES_PASSWORD='{value}'\n"),
    ("compose.yaml", "    environment: {{POSTGRES_USER: app, POSTGRES_PASSWORD: {value}}}\n"),
    ("compose.yaml", "    environment: [POSTGRES_USER=app, POSTGRES_PASSWORD={value}]\n"),
    ("compose.yaml", "      POSTGRES_PASSWORD: &password {value}\n"),
    ("compose.yaml", "      POSTGRES_PASSWORD: !!str {value}\n"),
    ("compose.yaml", "    environment:\n      ? POSTGRES_PASSWORD\n      : {value}\n"),
    ("k8s/deployment.yaml", '        - value: "{value}"\n          name: POSTGRES_PASSWORD\n'),
    ("k8s/deployment.yaml", '        - name: POSTGRES_PASSWORD\n          # rotate\n          value: "{value}"\n'),
    ("k8s/deployment.yaml", '        - name: POSTGRES_PASSWORD\n\n          value: "{value}"\n'),
    ("compose.yaml", "      POSTGRES_PASSWORD:\n        {value}\n"),
    ("compose.yaml", '      POSTGRES_PASSWORD:\n        "{value}"\n'),
    ("k8s/deployment.yaml", '        - name: POSTGRES_PASSWORD\n          value:\n            "{value}"\n'),
    (".gitlab-ci.yml", "variables:\n  POSTGRES_PASSWORD:\n    value:\n      '{value}'\n"),
    ("docker-compose.yml.example", "      POSTGRES_PASSWORD: {value}\n"),
    ("chart/values.yaml.tpl", "      POSTGRES_PASSWORD: {value}\n"),
])
def test_a_named_setting_outside_its_read_forms_is_a_known_gap(scanner, name, template):
    value = _literal("gap " + name + template)
    assert ("dotenv.password", value) in masked(scanner, template.format(value=value), name)


def _over_two_lines(scanner):
    value = _literal("gap plain scalar over two lines")
    text = f"      POSTGRES_PASSWORD: {value[:20]}\n        {value[20:]}\n"
    return value, masked(scanner, text, "compose.yaml")


def test_a_named_setting_s_plain_scalar_over_two_lines_is_masked_on_its_first_line(scanner):
    value, found = _over_two_lines(scanner)
    assert ("dotenv.password", value[:20]) in found


@pytest.mark.xfail(strict=True, reason="rule 47 of the benchmark reads a scalar on the line of its key: a plain scalar "
                   "that goes on over the next lines is masked on its first line only, a known gap (none in the 105 "
                   "projects, nor a scalar on the line after its key)")
def test_a_named_setting_s_plain_scalar_over_two_lines_is_a_known_gap(scanner):
    value, found = _over_two_lines(scanner)
    assert any(value[20:] in secret for _, secret in found)


@pytest.mark.xfail(strict=True, reason="rule 49 of the benchmark: no rule Daodan runs reads these names (all but "
                   "ORACLE_PWD only the generic rules under `except`), and none holds a literal in 2 of the 105 "
                   "projects (MSSQL_SA_PASSWORD, SA_PASSWORD and MONGO_INITDB_ROOT_PASSWORD 1 each, the others 0), "
                   "nor a Django `SECRET_KEY` in a settings package")
@pytest.mark.parametrize("name, text", [
    ("compose.yaml", "      MSSQL_SA_PASSWORD: {value}\n"),
    ("compose.yaml", "      - SA_PASSWORD={value}\n"),
    ("compose.yaml", "      MONGO_INITDB_ROOT_PASSWORD: {value}\n"),
    ("compose.yaml", "      ORACLE_PWD: {value}\n"),
    ("compose.yaml", "      CLICKHOUSE_PASSWORD: {value}\n"),
    (".env", "PGPASSWORD={value}\n"),
    (".env", "FLASK_SECRET_KEY={value}\n"),
    (".env", "HCAPTCHA_SECRET={value}\n"),
    (".env", "SANITY_AUTH_TOKEN={value}\n"),
    (".env", "X_BEARER_TOKEN={value}\n"),
    ("mysite/settings/production.py", "SECRET_KEY = '{value}'\n"),
])
def test_names_and_scopes_without_two_projects_are_a_known_gap(scanner, name, text):
    value = _literal("unread " + text)
    assert value in {found for _, found in masked(scanner, text.format(value=value), name)}


@pytest.mark.parametrize("scheme", ["postgresql+psycopg2", "postgresql+psycopg", "postgresql+asyncpg",
                                    "mysql+mysqldb", "mariadb+mariadbconnector", "oracle+oracledb", "mssql+pyodbc"])
def test_a_sqlalchemy_url_password_is_masked(scanner, scheme):
    password = _literal(scheme)[:16]
    text = f'engine = create_engine("{scheme}://scott:{password}@db.internal:5432/app")\n'
    assert ("database.connection-string", password) in masked(scanner, text, "app/db.py")
    encoded = "kx%40jj5%2F" + password[:6]
    assert ("database.connection-string", encoded) in masked(scanner, text.replace(password, encoded), "app/db.py")


@pytest.mark.parametrize("text", [
    'url = f"postgresql+asyncpg://{user}:{password}@{host}/{database}"',
    'url = "postgresql+psycopg2://%(user)s:%(password)s@%(host)s/app" % settings',
    'url = "postgresql+psycopg2://scott:%s@db/app" % password',
    'url = "postgresql+psycopg2://scott:${DB_PASSWORD}@db/app"',
    'url = "postgresql+psycopg2://scott:$DB_PASSWORD@db/app"',
    'url = "postgresql+psycopg2://scott@db/app"',
    'url = "sqlite+pysqlite:///:memory:"',
])
def test_a_sqlalchemy_url_without_a_written_password_is_left_alone(scanner, text):
    assert not masked(scanner, text + "\n", "app/db.py")


@pytest.mark.parametrize("name, text, reference", [
    ("Makefile", "DATABASE_URL = postgresql+psycopg2://app:$(DB_PASSWORD)@db.internal/app\n", "$(DB_PASSWORD)"),
    ("Makefile", "URL = jdbc:sqlserver://db.internal:1433;user=sa;password=$(SQL_PASS);database=app\n", "$(SQL_PASS)"),
    ("k8s/deployment.yaml", "        - name: DATABASE_URL\n          value: postgres://app:$(POSTGRES_PASSWORD)"
                            "@db.internal:5432/app\n", "$(POSTGRES_PASSWORD)"),
    ("k8s/deployment.yaml", "        - name: JWT_SECRET\n          value: $(JWT_SECRET_FROM_VAULT_V2)\n",
     "$(JWT_SECRET_FROM_VAULT_V2)"),
])
def test_a_make_or_kubernetes_reference_is_masked_where_a_rule_takes_its_characters(name, text, reference):
    """The placeholders are Betterleaks's filter alone (the owner's choice «Solo i segnaposto»), which has no
    `$(NAME)` form: a reference of Make, of Kubernetes's dependent variables or of Azure Pipelines' macros is masked
    where a rule's value takes `$`, `(` and `)` (`sqlalchemy-url-password`, Titus's `kingfisher.jdbc.3` and
    `np.postgres.1`, Django's alphabet in `dotenv-signing-secret-env`), as an angle-bracket placeholder is (rule 43 of
    the benchmark): no harm (rule 10), the model loses the reference's name. No finding of the benchmark's 105
    projects holds one."""
    from daodan.core import secret_mask

    assert reference not in secret_mask.masked(text, name)["text"]
