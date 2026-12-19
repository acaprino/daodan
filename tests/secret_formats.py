"""Synthetic credentials built from each provider's published description, and the files they stand in.

Used by `tests/test_secrets_adversarial.py`. Nothing here is read from Daodan's catalogue
(`daodan/data/secret-patterns.json`, `daodan/secrets/data/secret-rules.json`): each format is written from the page
named in `url`, and each value is drawn at runtime from a hash, so the repository holds no literal a scanner or a push
protection reads as a credential. A value is never operative: the random part is a hash of the format's name.

`Format.kind`:
- `token`: the value carries a documented prefix or structure, so it is a credential wherever it stands;
- `named`: the value has no prefix (a hex or base64 run), so only a provider's own setting name makes it one;
- `uri`: a URI or a connection string whose password is the secret (`core`), inside a credential that may be masked
  whole;
- `block`: a key block (RFC 7468 and its kin), whose body is the secret.
"""
from __future__ import annotations

import base64
import hashlib
import json
import uuid
import zlib
from dataclasses import dataclass
from typing import Callable

UPPER = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
LOWER = UPPER.lower()
DIGITS = "0123456789"
ALNUM = UPPER + LOWER + DIGITS
HEX = "0123456789abcdef"
B64 = ALNUM + "+/"
B64URL = ALNUM + "-_"
BASE32 = UPPER + "234567"
BECH32 = "qpzry9x8gf2tvdw0s3jn54khce6mua7l"


class Draw:
    """A deterministic stream of characters, seeded by a format's name."""

    def __init__(self, seed: str) -> None:
        self.seed, self.counter = seed, 0

    def bytes(self, count: int) -> bytes:
        out = b""
        while len(out) < count:
            out += hashlib.sha256(f"{self.seed}/{self.counter}".encode()).digest()
            self.counter += 1
        return out[:count]

    def chars(self, alphabet: str, count: int) -> str:
        return "".join(alphabet[byte % len(alphabet)] for byte in self.bytes(count))

    def uuid(self) -> str:
        return str(uuid.UUID(bytes=self.bytes(16), version=4))


def _base62(value: int, width: int) -> str:
    digits = ""
    while value:
        digits, value = ALNUM[value % 62] + digits, value // 62  # GitHub's alphabet order is not published
    return digits.rjust(width, "0")[-width:]


def crc_token(prefix: str, draw: Draw, random: int) -> str:
    """GitHub's and npm's form: a prefix, random base62 characters, and their CRC32 in the last 6 base62 digits."""
    body = draw.chars(ALNUM, random)
    return prefix + body + _base62(zlib.crc32(body.encode()), 6)


def b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).decode().rstrip("=")


def jwt(draw: Draw) -> str:
    """RFC 7519 §3.1: base64url header, base64url claims and a base64url signature, joined by dots."""
    header = b64url(json.dumps({"alg": "HS256", "typ": "JWT"}, separators=(",", ":")).encode())
    claims = b64url(json.dumps({"sub": draw.chars(DIGITS, 10), "name": "synthetic", "iat": 1765900000},
                               separators=(",", ":")).encode())
    return f"{header}.{claims}.{b64url(draw.bytes(32))}"


PGP_LABEL = "PRIVATE " + "KEY BLOCK"  # joined at runtime: no key header stands in the source


def pem(label: str, der: bytes, headers: str = "") -> str:
    """RFC 7468 §2: the encapsulation boundaries and a base64 body in lines of 64 characters."""
    body = base64.b64encode(der).decode()
    lines = "\n".join(body[index:index + 64] for index in range(0, len(body), 64))
    return f"-----BEGIN {label}-----\n{headers}{lines}\n-----END {label}-----"


def der(draw: Draw, size: int) -> bytes:
    """A DER SEQUENCE header (0x30 0x82, length on two bytes, as RFC 8017 and RFC 5208 keys start) and random bytes."""
    return b"\x30\x82" + size.to_bytes(2, "big") + draw.bytes(size)


@dataclass(frozen=True)
class Format:
    name: str
    url: str
    kind: str  # token, named, uri, block
    namespaces: tuple[str, ...]  # an attributed Daodan ID must start with one of these and a dot
    key: str  # the setting name a configuration file gives it
    make: Callable[[Draw], str]
    core: Callable[[str], tuple[int, int]] | None = None  # the part that must be masked, when not the whole value

    def value(self, salt: str = "") -> str:
        return self.make(Draw(self.name + salt))

    def secret(self, value: str) -> tuple[int, int]:
        return (0, len(value)) if self.core is None else self.core(value)


def _after(marker: str, until: str = "@"):
    def core(value: str) -> tuple[int, int]:
        start = value.index(marker) + len(marker)
        end = value.index(until, start) if until in value[start:] else len(value)
        return start, end
    return core


def _block_body(value: str) -> tuple[int, int]:
    first = value.index("\n") + 1
    last = value.rindex("\n")
    return first, last


def _f(name, url, kind, namespaces, key, make, core=None) -> Format:
    return Format(name, url, kind, tuple(namespaces.split()), key, make, core)


FORMATS: tuple[Format, ...] = (
    # Cloud
    _f("aws-access-key-id", "https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_identifiers.html#identifiers-unique-ids",
       "token", "aws", "AWS_ACCESS_KEY_ID", lambda d: "AKIA" + d.chars(BASE32, 16)),
    _f("aws-temporary-access-key-id", "https://docs.aws.amazon.com/IAM/latest/UserGuide/reference_identifiers.html#identifiers-unique-ids",
       "token", "aws", "AWS_ACCESS_KEY_ID", lambda d: "ASIA" + d.chars(BASE32, 16)),
    _f("aws-secret-access-key", "https://docs.aws.amazon.com/IAM/latest/UserGuide/id_credentials_access-keys.html",
       "named", "aws", "AWS_SECRET_ACCESS_KEY", lambda d: d.chars(ALNUM + "/+", 40)),
    _f("google-api-key", "https://cloud.google.com/docs/authentication/api-keys#api_key_components",
       "token", "gcp google firebase", "GOOGLE_API_KEY", lambda d: "AIza" + d.chars(B64URL, 35)),
    _f("gcp-service-account-key", "https://cloud.google.com/iam/docs/keys-create-delete",
       "block", "gcp google private-key", "GOOGLE_APPLICATION_CREDENTIALS_JSON",
       lambda d: pem("PRIVATE KEY", der(d, 1214)), _block_body),
    _f("azure-storage-account-key", "https://learn.microsoft.com/en-us/purview/sit-defn-azure-storage-account-key",
       "uri", "azure", "AZURE_STORAGE_CONNECTION_STRING",
       lambda d: ("DefaultEndpointsProtocol=https;AccountName=" + d.chars(LOWER + DIGITS, 12) + ";AccountKey="
                  + d.chars(B64, 86) + "==;EndpointSuffix=core.windows.net"),
       _after("AccountKey=", ";")),
    _f("azure-ad-client-secret", "https://learn.microsoft.com/en-us/purview/sit-defn-azure-ad-client-secret",
       "token", "azure", "AZURE_CLIENT_SECRET",
       lambda d: d.chars(ALNUM, 3) + d.chars(DIGITS, 1) + "Q~" + d.chars(ALNUM + "_~.-", 34)),
    _f("azure-service-bus", "https://learn.microsoft.com/en-us/purview/sit-defn-azure-service-bus-connection-string",
       "uri", "azure", "SERVICEBUS_CONNECTION",
       lambda d: ("Endpoint=sb://" + d.chars(LOWER, 10) + ".servicebus.windows.net/;SharedAccessKeyName="
                  "RootManageSharedAccessKey;SharedAccessKey=" + d.chars(B64, 43) + "="),
       _after("SharedAccessKey=", ";")),
    _f("azure-iot-hub", "https://learn.microsoft.com/en-us/purview/sit-defn-azure-iot-connection-string",
       "uri", "azure", "IOTHUB_CONNECTION",
       lambda d: ("HostName=" + d.chars(LOWER, 10) + ".azure-devices.net;SharedAccessKeyName=iothubowner;"
                  "SharedAccessKey=" + d.chars(B64, 43) + "="),
       _after("SharedAccessKey=", ";")),
    _f("azure-redis-cache", "https://learn.microsoft.com/en-us/purview/sit-defn-azure-redis-cache-connection-string",
       "uri", "azure redis", "REDIS_CONNECTION",
       lambda d: d.chars(LOWER, 10) + ".redis.cache.windows.net:6380,password=" + d.chars(B64, 43) + "=,ssl=True",
       _after("password=", ",")),
    _f("digitalocean-pat", "https://docs.digitalocean.com/reference/api/create-personal-access-token/",
       "token", "digitalocean", "DIGITALOCEAN_TOKEN", lambda d: "dop_v1_" + d.chars(HEX, 64)),
    _f("alibaba-access-key-id", "https://www.alibabacloud.com/help/en/ram/user-guide/create-an-accesskey-pair",
       "token", "alibaba", "ALIBABA_CLOUD_ACCESS_KEY_ID", lambda d: "LTAI" + d.chars(ALNUM, 20)),
    _f("tailscale-auth-key", "https://tailscale.com/kb/1085/auth-keys",
       "token", "tailscale", "TS_AUTHKEY",
       lambda d: "tskey-auth-" + d.chars(ALNUM, 12) + "CNTRL-" + d.chars(ALNUM, 32)),
    # Version control
    _f("github-classic-pat", "https://github.blog/engineering/platform-security/behind-githubs-new-authentication-token-formats/",
       "token", "github", "GITHUB_TOKEN", lambda d: crc_token("gh" + "p_", d, 30)),
    _f("github-oauth", "https://github.blog/engineering/platform-security/behind-githubs-new-authentication-token-formats/",
       "token", "github", "GITHUB_OAUTH_TOKEN", lambda d: crc_token("gh" + "o_", d, 30)),
    _f("github-user-to-server", "https://github.blog/engineering/platform-security/behind-githubs-new-authentication-token-formats/",
       "token", "github", "GITHUB_USER_TOKEN", lambda d: crc_token("gh" + "u_", d, 30)),
    _f("github-server-to-server", "https://github.blog/engineering/platform-security/behind-githubs-new-authentication-token-formats/",
       "token", "github", "GITHUB_APP_TOKEN", lambda d: crc_token("gh" + "s_", d, 30)),
    _f("github-refresh", "https://github.blog/engineering/platform-security/behind-githubs-new-authentication-token-formats/",
       "token", "github", "GITHUB_REFRESH_TOKEN", lambda d: crc_token("gh" + "r_", d, 70)),
    _f("github-fine-grained-pat", "https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens",
       "token", "github", "GH_TOKEN",
       lambda d: "github" + "_pat_" + d.chars(ALNUM, 22) + "_" + d.chars(ALNUM, 59)),
    _f("gitlab-pat", "https://docs.gitlab.com/security/tokens/#token-prefixes",
       "token", "gitlab", "GITLAB_TOKEN", lambda d: "gl" + "pat-" + d.chars(ALNUM + "_-", 20)),
    _f("gitlab-deploy-token", "https://docs.gitlab.com/security/tokens/#token-prefixes",
       "token", "gitlab", "GITLAB_DEPLOY_TOKEN", lambda d: "gl" + "dt-" + d.chars(ALNUM + "_-", 20)),
    _f("gitlab-runner-token", "https://docs.gitlab.com/security/tokens/#token-prefixes",
       "token", "gitlab", "RUNNER_TOKEN", lambda d: "gl" + "rt-" + d.chars(ALNUM + "_-", 20)),
    _f("gitlab-trigger-token", "https://docs.gitlab.com/security/tokens/#token-prefixes",
       "token", "gitlab", "TRIGGER_TOKEN", lambda d: "gl" + "ptt-" + d.chars(HEX, 40)),
    _f("gitlab-feed-token", "https://docs.gitlab.com/security/tokens/#token-prefixes",
       "token", "gitlab", "GITLAB_FEED_TOKEN", lambda d: "gl" + "ft-" + d.chars(ALNUM + "_-", 20)),
    _f("gitlab-oauth-secret", "https://docs.gitlab.com/security/tokens/#token-prefixes",
       "token", "gitlab", "GITLAB_OAUTH_SECRET", lambda d: "gl" + "oas-" + d.chars(HEX, 64)),
    # CI/CD and infrastructure
    _f("buildkite-api-token", "https://buildkite.com/docs/apis/managing-api-tokens",
       "token", "buildkite", "BUILDKITE_API_TOKEN", lambda d: "bk" + "ua_" + d.chars(HEX, 40)),
    _f("circleci-personal-token", "https://circleci.com/docs/managing-api-tokens/",
       "token", "circleci", "CIRCLECI_TOKEN",
       lambda d: "CCI" + "PAT_" + d.chars(ALNUM, 22) + "_" + d.chars(HEX, 40)),
    _f("doppler-service-token", "https://docs.doppler.com/reference/api#authentication",
       "token", "doppler", "DOPPLER_TOKEN", lambda d: "dp" + ".st." + d.chars(LOWER + DIGITS + "_", 10) + "." + d.chars(ALNUM, 40)),
    _f("doppler-personal-token", "https://docs.doppler.com/reference/api#authentication",
       "token", "doppler", "DOPPLER_TOKEN", lambda d: "dp" + ".pt." + d.chars(ALNUM, 43)),
    _f("vault-service-token", "https://developer.hashicorp.com/vault/docs/concepts/tokens#token-prefixes",
       "token", "vault hcp", "VAULT_TOKEN", lambda d: "hv" + "s." + d.chars(ALNUM, 24)),
    _f("vault-batch-token", "https://developer.hashicorp.com/vault/docs/concepts/tokens#token-prefixes",
       "token", "vault hcp", "VAULT_TOKEN", lambda d: "hv" + "b." + d.chars(ALNUM, 138)),
    _f("pulumi-access-token", "https://www.pulumi.com/docs/pulumi-cloud/access-management/access-tokens/",
       "token", "pulumi", "PULUMI_ACCESS_TOKEN", lambda d: "pul" + "-" + d.chars(HEX, 40)),
    _f("grafana-service-account", "https://grafana.com/docs/grafana/latest/administration/service-accounts/",
       "token", "grafana", "GRAFANA_TOKEN", lambda d: "gl" + "sa_" + d.chars(ALNUM, 32) + "_" + d.chars(HEX, 8)),
    _f("new-relic-user-key", "https://docs.newrelic.com/docs/apis/intro-apis/new-relic-api-keys/",
       "token", "new-relic", "NEW_RELIC_API_KEY", lambda d: "NR" + "AK-" + d.chars(UPPER + DIGITS, 27)),
    _f("sentry-user-token", "https://docs.sentry.io/account/auth-tokens/",
       "token", "sentry", "SENTRY_AUTH_TOKEN", lambda d: "sntr" + "yu_" + d.chars(HEX, 64)),
    _f("databricks-pat", "https://docs.databricks.com/en/dev-tools/auth/pat.html",
       "token", "databricks", "DATABRICKS_TOKEN", lambda d: "da" + "pi" + d.chars(HEX, 32)),
    # Package registries
    _f("npm-access-token", "https://github.blog/changelog/2021-09-23-npm-has-a-new-access-token-format/",
       "token", "npm", "NPM_TOKEN", lambda d: crc_token("np" + "m_", d, 30)),
    _f("pypi-api-token", "https://pypi.org/help/#apitoken",
       "token", "pypi", "PYPI_TOKEN",
       lambda d: "py" + "pi-" + b64url(b"\x02\x01\x08pypi.org\x02" + d.bytes(120))),
    _f("rubygems-api-key", "https://guides.rubygems.org/api-key-scopes/",
       "token", "rubygems", "GEM_HOST_API_KEY", lambda d: "ruby" + "gems_" + d.chars(HEX, 48)),
    _f("clojars-deploy-token", "https://github.com/clojars/clojars-web/wiki/Deploy-Tokens",
       "token", "clojars", "CLOJARS_PASSWORD", lambda d: "CLO" + "JARS_" + d.chars(HEX, 60)),
    _f("shopify-admin-token", "https://shopify.dev/docs/apps/build/authentication-authorization/access-tokens/generate-app-access-tokens-admin",
       "token", "shopify", "SHOPIFY_ACCESS_TOKEN", lambda d: "sh" + "pat_" + d.chars(HEX, 32)),
    # Payments
    _f("stripe-live-secret", "https://docs.stripe.com/keys",
       "token", "stripe", "STRIPE_SECRET_KEY", lambda d: "sk" + "_live_" + d.chars(ALNUM, 99)),
    _f("stripe-test-secret", "https://docs.stripe.com/keys",
       "token", "stripe", "STRIPE_SECRET_KEY", lambda d: "sk" + "_test_" + d.chars(ALNUM, 99)),
    _f("stripe-restricted", "https://docs.stripe.com/keys",
       "token", "stripe", "STRIPE_RESTRICTED_KEY", lambda d: "rk" + "_live_" + d.chars(ALNUM, 99)),
    _f("stripe-organization-key", "https://docs.stripe.com/keys#organization-api-keys",
       "token", "stripe", "STRIPE_ORG_KEY", lambda d: "sk" + "_org_live_" + d.chars(ALNUM, 99)),
    _f("stripe-webhook-secret", "https://docs.stripe.com/webhooks#verify-events",
       "token", "stripe", "STRIPE_WEBHOOK_SECRET", lambda d: "wh" + "sec_" + d.chars(ALNUM, 32)),
    _f("paystack-secret-key", "https://paystack.com/docs/api/authentication/",
       "token", "paystack", "PAYSTACK_SECRET_KEY", lambda d: "sk" + "_live_" + d.chars(HEX, 40)),
    _f("square-access-token", "https://developer.squareup.com/docs/build-basics/access-tokens",
       "token", "square", "SQUARE_ACCESS_TOKEN", lambda d: "EA" + "AA" + d.chars(B64URL, 60)),
    _f("braintree-access-token", "https://developer.paypal.com/braintree/docs/guides/extend/oauth/access-tokens",
       "token", "paypal braintree", "BRAINTREE_ACCESS_TOKEN",
       lambda d: "access_token$production$" + d.chars(LOWER + DIGITS, 16) + "$" + d.chars(HEX, 32)),
    _f("plaid-access-token", "https://plaid.com/docs/api/items/#itempublic_tokenexchange",
       "token", "plaid", "PLAID_ACCESS_TOKEN", lambda d: "access-production-" + d.uuid()),
    _f("flutterwave-secret-key", "https://developer.flutterwave.com/docs/authentication",
       "token", "flutterwave", "FLW_SECRET_KEY", lambda d: "FLW" + "SECK-" + d.chars(HEX, 32) + "-X"),
    _f("shippo-live-token", "https://docs.goshippo.com/docs/guides_general/authentication/",
       "token", "shippo", "SHIPPO_API_KEY", lambda d: "shippo" + "_live_" + d.chars(HEX, 40)),
    _f("duffel-live-token", "https://duffel.com/docs/api/overview/making-requests/authentication",
       "token", "duffel", "DUFFEL_ACCESS_TOKEN", lambda d: "duffel" + "_live_" + d.chars(B64URL, 43)),
    # Messaging and webhooks
    _f("slack-bot-token", "https://docs.slack.dev/authentication/tokens",
       "token", "slack", "SLACK_BOT_TOKEN",
       lambda d: "xo" + "xb-" + d.chars(DIGITS, 12) + "-" + d.chars(DIGITS, 13) + "-" + d.chars(ALNUM, 24)),
    _f("slack-user-token", "https://docs.slack.dev/authentication/tokens",
       "token", "slack", "SLACK_USER_TOKEN",
       lambda d: "xo" + "xp-" + d.chars(DIGITS, 12) + "-" + d.chars(DIGITS, 12) + "-" + d.chars(DIGITS, 13) + "-" + d.chars(HEX, 32)),
    _f("slack-app-token", "https://docs.slack.dev/authentication/tokens",
       "token", "slack", "SLACK_APP_TOKEN",
       lambda d: "xa" + "pp-1-A" + d.chars(UPPER + DIGITS, 10) + "-" + d.chars(DIGITS, 13) + "-" + d.chars(HEX, 64)),
    _f("slack-webhook", "https://docs.slack.dev/messaging/sending-messages-using-incoming-webhooks",
       "token", "slack", "SLACK_WEBHOOK_URL",
       lambda d: "https://hooks.slack.com/services/T" + d.chars(UPPER + DIGITS, 10) + "/B" + d.chars(UPPER + DIGITS, 10)
       + "/" + d.chars(ALNUM, 24)),
    _f("discord-webhook", "https://discord.com/developers/docs/resources/webhook#execute-webhook",
       "token", "discord", "DISCORD_WEBHOOK_URL",
       lambda d: "https://discord.com/api/webhooks/" + d.chars(DIGITS, 19) + "/" + d.chars(B64URL, 68)),
    _f("discord-bot-token", "https://discord.com/developers/docs/reference#authentication",
       "named", "discord", "DISCORD_BOT_TOKEN",
       lambda d: b64url(d.chars(DIGITS, 18).encode()) + "." + d.chars(B64URL, 6) + "." + d.chars(B64URL, 38)),
    _f("teams-incoming-webhook", "https://learn.microsoft.com/en-us/microsoftteams/platform/webhooks-and-connectors/how-to/add-incoming-webhook",
       "token", "microsoft-teams", "TEAMS_WEBHOOK_URL",
       lambda d: ("https://" + d.chars(LOWER, 8) + ".webhook.office.com/webhookb2/" + d.uuid() + "@" + d.uuid()
                  + "/IncomingWebhook/" + d.chars(HEX, 32) + "/" + d.uuid())),
    _f("telegram-bot-token", "https://core.telegram.org/bots/api#authorizing-your-bot",
       "token", "telegram", "TELEGRAM_BOT_TOKEN", lambda d: d.chars(DIGITS, 10) + ":AA" + d.chars(B64URL, 33)),
    _f("sendgrid-api-key", "https://www.twilio.com/docs/sendgrid/ui/account-and-settings/api-keys",
       "token", "sendgrid", "SENDGRID_API_KEY", lambda d: "SG." + d.chars(B64URL, 22) + "." + d.chars(B64URL, 43)),
    _f("mailchimp-api-key", "https://mailchimp.com/developer/marketing/guides/quick-start/",
       "token", "mailchimp", "MAILCHIMP_API_KEY", lambda d: d.chars(HEX, 32) + "-us" + d.chars(DIGITS, 2)),
    _f("twilio-auth-token", "https://www.twilio.com/docs/iam/api/authtoken",
       "named", "twilio", "TWILIO_AUTH_TOKEN", lambda d: d.chars(HEX, 32)),
    # AI APIs
    _f("anthropic-admin-key", "https://docs.anthropic.com/en/api/administration-api",
       "token", "anthropic", "ANTHROPIC_ADMIN_KEY", lambda d: "sk-ant-" + "admin01-" + d.chars(B64URL, 93) + "AA"),
    _f("huggingface-token", "https://huggingface.co/docs/hub/security-tokens",
       "token", "huggingface", "HF_TOKEN", lambda d: "h" + "f_" + d.chars(UPPER + LOWER, 34)),
    _f("replicate-token", "https://replicate.com/docs/topics/security/api-tokens",
       "token", "replicate", "REPLICATE_API_TOKEN", lambda d: "r8" + "_" + d.chars(ALNUM, 37)),
    _f("openrouter-key", "https://openrouter.ai/docs/api-reference/authentication",
       "token", "openrouter", "OPENROUTER_API_KEY", lambda d: "sk-" + "or-v1-" + d.chars(HEX, 64)),
    _f("perplexity-key", "https://docs.perplexity.ai/guides/getting-started",
       "token", "perplexity", "PERPLEXITY_API_KEY", lambda d: "pp" + "lx-" + d.chars(ALNUM, 48)),
    _f("tavily-key", "https://docs.tavily.com/documentation/quickstart",
       "token", "tavily", "TAVILY_API_KEY", lambda d: "tv" + "ly-" + d.chars(ALNUM, 32)),
    # Databases
    _f("postgres-uri", "https://www.postgresql.org/docs/current/libpq-connect.html#LIBPQ-CONNSTRING-URIS",
       "uri", "connection-string database uri postgres", "DATABASE_URL",
       lambda d: "postgresql://app_" + d.chars(LOWER, 5) + ":" + d.chars(ALNUM, 24) + "@db.internal.invalid:5432/app",
       lambda v: (v.index(":", 13) + 1, v.index("@"))),
    _f("mysql-uri", "https://dev.mysql.com/doc/refman/8.4/en/connecting-using-uri-or-key-value-pairs.html",
       "uri", "connection-string database uri mysql", "DATABASE_URL",
       lambda d: "mysql://svc_" + d.chars(LOWER, 5) + ":" + d.chars(ALNUM, 24) + "@mysql.internal.invalid:3306/shop",
       lambda v: (v.index(":", 8) + 1, v.index("@"))),
    _f("mongodb-srv-uri", "https://www.mongodb.com/docs/manual/reference/connection-string/",
       "uri", "connection-string database uri mongodb", "MONGODB_URI",
       lambda d: "mongodb+srv://u" + d.chars(LOWER, 6) + ":" + d.chars(ALNUM, 24) + "@cluster0." + d.chars(LOWER, 5) + ".mongodb.net/db",
       lambda v: (v.index(":", 12) + 1, v.index("@"))),
    _f("redis-uri", "https://www.iana.org/assignments/uri-schemes/prov/redis",
       "uri", "connection-string database uri redis", "REDIS_URL",
       lambda d: "rediss://default:" + d.chars(ALNUM, 32) + "@cache.internal.invalid:6380/0",
       lambda v: (v.index(":", 9) + 1, v.index("@"))),
    _f("amqp-uri", "https://www.rabbitmq.com/docs/uri-spec",
       "uri", "connection-string database uri rabbitmq amqp", "AMQP_URL",
       lambda d: "amqps://worker:" + d.chars(ALNUM, 24) + "@mq.internal.invalid:5671/prod",
       lambda v: (v.index(":", 8) + 1, v.index("@"))),
    _f("sqlserver-ado", "https://learn.microsoft.com/en-us/dotnet/framework/data/adonet/connection-string-syntax",
       "uri", "connection-string database dotnet azure", "ConnectionStrings__Default",
       lambda d: "Server=tcp:sql.internal.invalid,1433;Database=app;User ID=svc;" + "Pass" + "word=" + d.chars(ALNUM, 24) + ";Encrypt=True;",
       _after("Password=", ";")),
    _f("jdbc-postgres-password", "https://jdbc.postgresql.org/documentation/use/#connection-parameters",
       "uri", "connection-string database jdbc uri postgres", "JDBC_URL",
       lambda d: "jdbc" + ":postgresql://" + "db.internal.invalid:5432/app?user=svc&" + "pass" + "word=" + d.chars(ALNUM, 24) + "&ssl=true",
       _after("password=", "&")),
    _f("planetscale-password", "https://planetscale.com/docs/concepts/connection-strings",
       "token", "planetscale", "DATABASE_PASSWORD", lambda d: "pscale" + "_pw_" + d.chars(B64URL, 43)),
    _f("supabase-secret-key", "https://supabase.com/docs/guides/api/api-keys",
       "token", "supabase", "SUPABASE_SECRET_KEY", lambda d: "sb" + "_secret_" + d.chars(B64URL, 31)),
    # Private keys
    _f("rsa-private-key", "https://www.rfc-editor.org/rfc/rfc7468#section-11",
       "block", "private-key", "RSA_KEY", lambda d: pem("RSA PRIVATE KEY", der(d, 1189)), _block_body),
    _f("pkcs8-private-key", "https://www.rfc-editor.org/rfc/rfc7468#section-10",
       "block", "private-key", "PRIVATE_KEY", lambda d: pem("PRIVATE KEY", der(d, 1214)), _block_body),
    _f("pkcs8-encrypted-key", "https://www.rfc-editor.org/rfc/rfc7468#section-11",
       "block", "private-key", "ENCRYPTED_KEY", lambda d: pem("ENCRYPTED PRIVATE KEY", der(d, 1310)), _block_body),
    _f("ec-private-key", "https://www.rfc-editor.org/rfc/rfc5915#section-4",
       "block", "private-key", "EC_KEY",
       lambda d: pem("EC PRIVATE KEY", b"\x30\x77\x02\x01\x01\x04\x20" + d.bytes(32) + b"\xa0\x0a\x06\x08"
                     + d.bytes(8) + b"\xa1\x44\x03\x42\x00\x04" + d.bytes(64)), _block_body),
    _f("openssh-private-key", "https://github.com/openssh/openssh-portable/blob/master/PROTOCOL.key",
       "block", "private-key", "SSH_KEY",
       lambda d: pem("OPENSSH PRIVATE KEY", b"openssh-key-v1\x00" + d.bytes(380)), _block_body),
    _f("pgp-private-key", "https://www.rfc-editor.org/rfc/rfc4880#section-6.2",
       "block", "private-key pgp", "GPG_KEY",
       lambda d: ("-----BEGIN PGP " + PGP_LABEL + "-----\n\n"
                  + "\n".join(base64.b64encode(b"\x95\x03\xc6\x04" + d.bytes(900)).decode()[i:i + 64]
                              for i in range(0, 1208, 64))
                  + "\n=" + d.chars(B64, 4) + "\n-----END PGP " + PGP_LABEL + "-----"),
       lambda v: (v.index("\n\n") + 2, v.rindex("\n="))),
    _f("age-secret-key", "https://age-encryption.org/v1",
       "token", "age", "AGE_KEY", lambda d: "AGE-" + "SECRET-KEY-1" + d.chars(BECH32, 58).upper()),
    # Tokens of other services
    _f("jwt", "https://www.rfc-editor.org/rfc/rfc7519#section-3.1",
       "token", "jwt", "JWT_TOKEN", jwt),
    _f("mapbox-secret-token", "https://docs.mapbox.com/accounts/guides/tokens/",
       "token", "mapbox", "MAPBOX_SECRET_TOKEN",
       lambda d: "sk." + b64url(json.dumps({"u": "synthetic" + d.chars(LOWER, 4), "a": d.chars(LOWER + DIGITS, 25)},
                                            separators=(",", ":")).encode()) + "." + d.chars(B64URL, 22)),
    _f("linear-api-key", "https://linear.app/developers/graphql#personal-api-keys",
       "token", "linear", "LINEAR_API_KEY", lambda d: "lin" + "_api_" + d.chars(ALNUM, 40)),
    _f("notion-token", "https://developers.notion.com/docs/authorization",
       "token", "notion", "NOTION_TOKEN", lambda d: "nt" + "n_" + d.chars(ALNUM, 46)),
    _f("airtable-pat", "https://airtable.com/developers/web/guides/personal-access-tokens",
       "token", "airtable", "AIRTABLE_TOKEN", lambda d: "pat" + d.chars(ALNUM, 14) + "." + d.chars(HEX, 64)),
    _f("postman-api-key", "https://learning.postman.com/docs/developer/postman-api/authentication/",
       "token", "postman", "POSTMAN_API_KEY", lambda d: "PM" + "AK-" + d.chars(HEX, 24) + "-" + d.chars(HEX, 34)),
    _f("contentful-management-token", "https://www.contentful.com/developers/docs/references/authentication/",
       "token", "contentful", "CONTENTFUL_MANAGEMENT_TOKEN", lambda d: "CF" + "PAT-" + d.chars(B64URL, 43)),
    _f("onepassword-service-account", "https://developer.1password.com/docs/service-accounts/",
       "token", "1password", "OP_SERVICE_ACCOUNT_TOKEN",
       lambda d: "op" + "s_" + b64url(json.dumps({"signInAddress": "my.1password.com", "userAuth": {"method": "SRPg-4096",
                                                 "alg": "PBES2g-HS256", "iterations": 650000, "salt": d.chars(B64URL, 22)},
                                                 "email": d.chars(LOWER, 10) + "@1passwordserviceaccounts.com",
                                                 "srpX": d.chars(HEX, 64), "muk": {"alg": "A256GCM", "ext": True,
                                                 "k": d.chars(B64URL, 43), "key_ops": ["encrypt", "decrypt"],
                                                 "kty": "oct", "kid": "mp"}, "secretKey": "A3-" + d.chars(UPPER + DIGITS, 30),
                                                 "throttleSecret": {"seed": d.chars(HEX, 64), "uuid": d.chars(UPPER + DIGITS, 26)},
                                                 "deviceUuid": d.chars(LOWER + DIGITS, 26)}, separators=(",", ":")).encode())),
    _f("datadog-api-key", "https://docs.datadoghq.com/account_management/api-app-keys/",
       "named", "datadog", "DD_API_KEY", lambda d: d.chars(HEX, 32)),
    _f("datadog-app-key", "https://docs.datadoghq.com/account_management/api-app-keys/",
       "named", "datadog", "DD_APP_KEY", lambda d: d.chars(HEX, 40)),
    _f("dynatrace-oauth-client-secret",
       "https://docs.dynatrace.com/docs/manage/identity-access-management/access-tokens-and-oauth-clients/access-tokens#token-format",
       "token", "dynatrace", "DT_CLIENT_SECRET",
       lambda d: "dt0" + "s02." + d.chars(UPPER + DIGITS, 24) + "." + d.chars(UPPER + DIGITS, 64)),
    _f("algolia-admin-key", "https://www.algolia.com/doc/guides/security/api-keys/",
       "named", "algolia", "ALGOLIA_ADMIN_API_KEY", lambda d: d.chars(HEX, 32)),
    _f("cloudflare-api-token", "https://developers.cloudflare.com/fundamentals/api/get-started/create-token/",
       "named", "cloudflare", "CLOUDFLARE_API_TOKEN", lambda d: d.chars(ALNUM + "_-", 40)),
)

BY_NAME = {item.name: item for item in FORMATS}


# Contexts: where a value stands in a file. `{K}` is the format's setting name, `{k}` the same in lower case, `{r}` the
# value as the file writes it (`encode`): raw, escaped for JSON or XML, percent-encoded in a URL, or base64 in a
# Kubernetes Secret's `data`.

def _json_inner(value: str) -> str:
    return json.dumps(value)[1:-1]


def _xml(value: str) -> str:
    return value.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def _percent(value: str) -> str:
    from urllib.parse import quote
    return quote(value, safe="")


def _base64(value: str) -> str:
    return base64.b64encode(value.encode()).decode()


def _identity(value: str) -> str:
    return value


def _indented(value: str) -> str:
    return value.replace("\n", "\n    ")


def _crlf(value: str) -> str:
    return value.replace("\n", "\r\n")


@dataclass(frozen=True)
class Context:
    name: str
    file: str
    template: str
    encode: Callable[[str], str] = _identity
    lines: str = "one"  # one: single-line values only; many: multi-line values only; any
    base64: bool = False  # the value is written in base64: its secret part is the groups of four that encode it
    whole_line: bool = False  # the value is part of a credential as long as its line (a URL with a user and password)

    def render(self, fmt: Format, value: str) -> tuple[str, str, tuple[int, int], tuple[int, int]]:
        """`(file, text, span, core)`: the text, where the written value (or the credential it is part of) stands, and
        where its secret part stands."""
        written = self.encode(value)
        head, tail = self.template.split("{r}")
        fill = {"K": fmt.key, "k": fmt.key.lower()}
        head, tail = head.format(**fill) if "{" in head else head, tail.format(**fill) if "{" in tail else tail
        text = head + written + tail
        start = len(head)
        span = (start, start + len(written))
        core_start, core_end = fmt.secret(value)
        if self.whole_line:
            line = (text.rfind("\n", 0, start) + 1, text.find("\n", start) % (len(text) + 1))
            return self.file, text, line, (start + len(self.encode(value[:core_start])),
                                           start + len(self.encode(value[:core_end])))
        if self.base64:
            first = len(value[:core_start].encode()) // 3 * 4
            last = min(len(written), -(-len(value[:core_end].encode()) // 3) * 4)
            return self.file, text, span, (start + first, start + last)
        core = (start + len(self.encode(value[:core_start])), start + len(self.encode(value[:core_end])))
        return self.file, text, span, core


def _c(name, file, template, encode=_identity, lines="one", base64=False, whole_line=False) -> Context:
    template = template.replace("{", "{{").replace("}", "}}").replace("{{r}}", "{r}").replace("{{K}}", "{K}") \
        .replace("{{k}}", "{k}")
    return Context(name, file, template, encode, lines, base64, whole_line)


CONTEXTS: tuple[Context, ...] = (
    _c("bare", "notes.txt", "{r}\n", lines="any"),
    _c("bare-no-newline", "notes.txt", "{r}", lines="any"),
    _c("after-text-no-newline", "notes.txt", "first line\nsecond: {r}", lines="any"),
    _c("env", ".env", "{K}={r}\n"),
    _c("env-double-quotes", ".env", "{K}=\"{r}\"\n", lines="any"),
    _c("env-single-quotes", ".env", "{K}='{r}'\n"),
    _c("env-export", ".env", "export {K}={r}\n"),
    _c("env-export-comment", ".env.production", "export {K}=\"{r}\" # rotated monthly\n"),
    _c("env-crlf", ".env", "OTHER=1\r\n{K}={r}\r\nLAST=2\r\n"),
    _c("env-bom", ".env", "\ufeff{K}={r}\n"),
    _c("unicode-before", "app.py", "# caf\u00e9 \U0001F600 \u4e2d\u6587\n{K} = \"{r}\"\n", lines="any"),
    _c("yaml", "config.yaml", "service:\n  {k}: {r}\n"),
    _c("yaml-quoted", "config.yml", "service:\n  {k}: \"{r}\"\n"),
    _c("yaml-block", "config.yaml", "service:\n  {k}: |\n    {r}\n", _indented, lines="many"),
    _c("crlf-block", "key.pem", "{r}\r\n", _crlf, lines="many"),
    _c("json", "config.json", "{\n  \"{k}\": \"{r}\"\n}\n", _json_inner, lines="any"),
    _c("json-minified", "settings.json", "{\"a\":1,\"{k}\":\"{r}\",\"b\":2}", _json_inner, lines="any"),
    _c("json-escaped-quotes", "task.json", "{\"script\": \"export {K}=\\\"{r}\\\" && run\"}\n", _json_inner),
    _c("toml", "config.toml", "[auth]\n{k} = \"{r}\"\n"),
    _c("toml-multiline", "config.toml", "[auth]\n{k} = \"\"\"\n{r}\n\"\"\"\n", lines="many"),
    _c("ini", "settings.ini", "[auth]\n{k}={r}\n"),
    _c("xml-element", "app.config", "<config>\n  <{k}>{r}</{k}>\n</config>\n", _xml, lines="any"),
    _c("xml-attribute", "web.config", "<appSettings>\n  <add key=\"{K}\" value=\"{r}\" />\n</appSettings>\n", _xml),
    _c("plist", "GoogleService-Info.plist",
       "<dict>\n\t<key>{K}</key>\n\t<string>{r}</string>\n</dict>\n", _xml, lines="any"),
    _c("plist-one-line", "Info.plist", "<key>{K}</key><string>{r}</string>", _xml),
    _c("properties", "application.properties", "app.{k}={r}\n"),
    _c("python", "settings.py", "{K} = \"{r}\"\n"),
    _c("python-call", "client.py", "client = Client(api_key='{r}', timeout=3)\n"),
    _c("python-triple", "keys.py", "{K} = \"\"\"{r}\n\"\"\"\n", lines="many"),
    _c("javascript", "app.js", "const {k} = '{r}';\n"),
    _c("typescript-template", "config.ts", "export const {k}: string = `{r}`;\n", lines="any"),
    _c("go", "main.go", "const {k} = \"{r}\"\n"),
    _c("java", "App.java", "private static final String {K} = \"{r}\";\n"),
    _c("csharp-verbatim", "Program.cs", "var {k} = @\"{r}\";\n", lines="any"),
    _c("shell-curl-bearer", "call.sh", "curl -H \"Authorization: Bearer {r}\" https://api.invalid/v1\n"),
    _c("shell-curl-header", "call.sh", "curl -H 'X-Api-Key: {r}' https://api.invalid/v1\n"),
    _c("shell-backslash-quotes", "run.sh", "echo \"{K}=\\\"{r}\\\"\" >> .env\n"),
    _c("dockerfile-env", "Dockerfile", "FROM alpine:3\nENV {K}={r}\n"),
    _c("dockerfile-arg", "Dockerfile", "ARG {K}={r}\nRUN true\n"),
    _c("compose-list", "docker-compose.yml", "services:\n  app:\n    environment:\n      - {K}={r}\n"),
    _c("compose-map", "compose.yaml", "services:\n  app:\n    environment:\n      {K}: {r}\n"),
    _c("k8s-stringdata", "secret.yaml",
       "apiVersion: v1\nkind: Secret\nmetadata:\n  name: app\nstringData:\n  {k}: {r}\n"),
    _c("k8s-stringdata-block", "secret.yaml",
       "apiVersion: v1\nkind: Secret\nmetadata:\n  name: app\nstringData:\n  {k}: |\n    {r}\n", _indented,
       lines="many"),
    _c("k8s-data-base64", "secret.yaml",
       "apiVersion: v1\nkind: Secret\nmetadata:\n  name: app\ntype: Opaque\ndata:\n  {k}: {r}\n", _base64,
       lines="any", base64=True),
    _c("terraform", "variables.tf", "variable \"{k}\" {\n  default = \"{r}\"\n}\n"),
    _c("terraform-heredoc", "main.tf", "locals {\n  {k} = <<EOT\n{r}\nEOT\n}\n", lines="many"),
    _c("github-actions", ".github/workflows/ci.yml", "jobs:\n  build:\n    env:\n      {K}: {r}\n"),
    _c("url-query", "links.txt", "https://api.invalid/v1/items?access_token={r}&page=2\n", _percent),
    _c("url-userinfo", "links.txt", "https://ci:{r}@git.invalid/org/repo.git\n", _percent, whole_line=True),
    _c("embedded-sentence", "notes.py", "msg = \"Use {r} to sign in\"\n"),
    _c("concatenated", "auth.py", "header = \"Bearer \" + \"{r}\"\n"),
    _c("html-attribute", "index.html", "<meta name=\"api-key\" content=\"{r}\">\n", _xml),
    _c("sql", "seed.sql", "INSERT INTO keys (value) VALUES ('{r}');\n"),
    _c("markdown-code", "NOTES.md", "Run it with `{r}` as the key.\n"),
)

CONTEXT_BY_NAME = {item.name: item for item in CONTEXTS}


def applies(fmt: Format, context: Context) -> bool:
    """Whether a context can hold a format's value as the provider writes it."""
    multi = fmt.kind == "block"
    if context.lines == "one" and multi or context.lines == "many" and not multi:
        return False
    if fmt.kind in ("uri",) and context.name in ("url-query", "url-userinfo"):
        return False  # a URI inside a URI's query or user is no way to write it
    return True


def utf16(text: str, offset: int) -> int:
    return len(text[:offset].encode("utf-16-le")) // 2


def verdict(text: str, name: str, span: tuple[int, int], core: tuple[int, int], fmt: Format) -> dict:
    """What Daodan does with one value in one text, against the oracle:

    - `missed`: no character of the secret part is masked; `partial`: some of it stays;
    - `over`: a mask reaches outside the written value (the text around it is changed);
    - `extra`: a mask elsewhere in a text whose only secret is this value;
    - `split`: a token (whose whole value is the credential) is masked in more than one range, or not whole;
    - `wrong-id`: masked, but no finding over the secret names the provider;
    - `ok`.
    `masked` is checked byte for byte: outside the findings the text is the same, inside each UTF-16 unit is `*`
    except line breaks, and its length in UTF-16 units is the same.
    """
    from daodan.core import secret_mask

    findings = secret_mask._engine().findings(text[1:] if text.startswith("\ufeff") else text, name)
    shift = 1 if text.startswith("\ufeff") else 0
    ranges = sorted({(item.start + shift, item.end + shift) for item in findings})
    masked = secret_mask.masked(text, name)["text"]
    covered = set()
    for start, end in ranges:
        covered.update(range(start, end))
    expected = "".join("*" if index in covered and char not in "\r\n" else char for index, char in enumerate(text))
    problems = []
    if masked != expected:
        problems.append("mask-text")
    if len(masked.encode("utf-16-le")) != len(text.encode("utf-16-le")):
        problems.append("mask-length")
    secret = set(range(*core)) - {index for index in range(*core) if text[index] in "\r\n"}
    kept = secret - covered
    over = [r for r in ranges if r[0] < span[1] and r[1] > span[0] and (r[0] < span[0] or r[1] > span[1])]
    extra = [r for r in ranges if r[1] <= span[0] or r[0] >= span[1]]
    ids = sorted({item.rule for item in findings
                  if item.start + shift < core[1] and item.end + shift > core[0]})
    if kept == secret:
        status = "missed"
    elif kept:
        status = "partial"
    elif over:
        status = "over"
    elif fmt.kind in ("token", "named") and not any(r == span for r in ranges):
        status = "split"
    elif not any(rule.split(".")[0] in fmt.namespaces for rule in ids):
        status = "wrong-id"
    elif extra:
        status = "extra"
    else:
        status = "ok"
    if problems and status == "ok":
        status = problems[0]
    return {"status": status, "ranges": ranges, "ids": ids, "span": span, "core": core, "problems": problems}
