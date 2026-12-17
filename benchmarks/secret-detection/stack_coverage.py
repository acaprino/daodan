"""Probe the shipped mask for explicit technology/credential pairs. Never infer coverage from names."""
from __future__ import annotations

import argparse
import base64
import collections
import hashlib
import json
from pathlib import Path
import sys
import uuid

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from daodan.core import secret_mask, stack_analyser  # noqa: E402
from daodan.secrets import catalog  # noqa: E402


def probes():
    """Synthetic shapes only. The expected interval is the entire substituted value, including any delimiters
    that the reviewed policy intentionally masks. Keep fixtures independent of the catalog being measured."""
    hexes = hashlib.sha256(b"synthetic technology credential").hexdigest()
    letters = "aBcd" * 10
    for tech, identity, value in (
        ("github", "github.pat", "ghp_" + hexes[:36]),
        ("github", "github.oauth", "gho_" + hexes[:36]),
        ("github", "github.refresh-token", "ghr_" + hexes[:36]),
        ("gitlab", "gitlab.pat", "glpat-" + hexes[:20]),
        ("npm", "npm.token", "npm_" + hexes[:36]),
        ("digitalocean", "digitalocean.pat", "dop_v1_" + hexes),
        ("databricks", "databricks.api-token", "dapi" + hexes[:32]),
        ("postman", "postman.api-token", "PMAK-" + hexes[:24] + "-" + hexes[:34]),
        ("shopify", "shopify.access-token", "shpat_" + hexes[:32]),
        ("vercel", "vercel.personal-access-token", "vcp_" + hexes[:56]),
        ("cloudflare", "cloudflare.api-token", "cfut_" + hexes[:48]),
        ("stripe", "stripe.access-token", "sk_test_" + hexes[:24]),
        ("gcp", "gcp.api-key", "AIza" + hexes[:35]),
        ("huggingface", "huggingface.access-token", "hf_" + letters[:34]),
        ("linear", "linear.api-key", "lin_api_" + hexes[:32]),
        ("figma", "figma.personal-access-token", "figd_" + hexes[:40]),
        ("replicate", "replicate.api-token", "r8_" + hexes[:37]),
        ("supabase", "supabase.management-token", "sbp_" + hexes[:40]),
        ("docker", "dockerhub.personal-access-token", "dckr_pat_" + hexes[:27]),
        ("telegram", "telegram.bot-api-token", "123456789:A" + hexes[:34]),
        ("tailscale", "tailscale.api-key", "tskey-auth-" + hexes[:10] + "-" + hexes[:24]),
        ("launchdarkly", "launchdarkly.sdk-key", "sdk-" + str(uuid.UUID(hexes[:32]))),
    ):
        yield tech, identity, ".env", "TOKEN=", value
    for tech in ("postgresql", "mongodb", "mysql"):
        yield tech, "database.connection-string", ".env", "URL=", tech + "://alice:" + hexes[:12] + "@db.internal/shop"
    yield "npm", "npm.token", "app/.npmrc", "//registry.npmjs.org/:_authToken=", hexes[:26]
    yield "livekit", "livekit.api-secret", ".livekit/cli-config.yaml", "api_secret: ", hexes[:32]
    yield "terraform", "terraform.password", "infra/main.tf", "administrator_login_password = ", '"' + hexes[:14] + '"'
    # Shapes are test inputs, independent of the scanner and any downloaded rule set.
    h = hexes
    long = h * 5
    guid = str(uuid.UUID(h[:32]))
    jwt = "eyJ" + h[:32] + ".eyJ" + h + "." + h[:43]
    header = base64.urlsafe_b64encode(json.dumps({"typ": "TCV2"}).encode()).decode().rstrip("=")
    for tech, identity, key, value in (
        ("1password", "1password.secret-key", "OP_SECRET_KEY", "A3-" + "-".join(h[:n].upper() for n in (6, 11, 5, 5, 5))),
        ("adobe", "adobe.client-secret", "ADOBE_CLIENT_SECRET", "p8e-" + h[:32]),
        ("airbrake", "airbrake.user-key", "AIRBRAKE_USER_KEY", h[:40]),
        ("airtable", "airtable.pat", "AIRTABLE_API_KEY", "pat" + h[:14] + "." + h),
        ("alchemy", "alchemy.api-key", "ALCHEMY_API_KEY", h[:32]),
        ("algolia", "algolia.api-key", "ALGOLIA_API_KEY", h[:32]),
        ("alibabacloud", "alibaba.secret-key", "ALIBABA_CLOUD_ACCESS_KEY_SECRET", h[:30]),
        ("amplitude", "amplitude.secret-key", "AMPLITUDE_SECRET_KEY", h[:32]),
        ("anthropic", "anthropic.api-key", "ANTHROPIC_API_KEY", "sk-ant-api03-" + long[:93] + "AA"),
        ("apify", "apify.api-token", "APIFY_TOKEN", "apify_api_" + h[:36]),
        ("asana", "asana.client-secret", "ASANA_CLIENT_SECRET", h[:32]),
        ("atlassian", "atlassian.api-token", "ATLASSIAN_API_TOKEN", "ATATT3xFfGF0" + long[:160]),
        ("atlassian.bitbucket", "bitbucket.client-secret", "BITBUCKET_CLIENT_SECRET", h),
        ("auth0", "auth0.client-secret", "AUTH0_CLIENT_SECRET", h),
        ("aws", "aws.secret-access-key", "AWS_SECRET_ACCESS_KEY", h[:40]),
        ("aws.bedrock", "aws.amazon-bedrock-api-key-long-lived", "AWS_BEARER_TOKEN_BEDROCK", "ABSK" + long[:120]),
        ("azure", "azure.ad-client-secret", "AZURE_CLIENT_SECRET", h[:3] + "7Q~" + h[:34]),
        ("azure.openai", "azure.openai-api-key", "AZURE_OPENAI_API_KEY", h + "JQQJ" + h[:16]),
        ("azure.storage", "azure.storage-account-key", "AZURE_STORAGE_ACCOUNT_KEY", long[:86] + "=="),
        ("bitly", "bitly.access-token", "BITLY_ACCESS_TOKEN", h[:40]),
        ("box", "box.api-access-token", "BOX_ACCESS_TOKEN", h[:32]),
        ("brevo", "sendinblue.api-token", "BREVO_API_KEY", "xkeysib-" + h + "-" + h[:16]),
        ("browserstack", "browserstack.access-key", "BROWSERSTACK_ACCESS_KEY", h[:20]),
        ("circleci", "circleci.personal-token", "CIRCLE_TOKEN", "CCIPAT_" + h[:22] + "_" + h[:40]),
        ("civo", "civo.api-key", "CIVO_API_KEY", h[:50]),
        ("clerk", "clerk.secret-key", "CLERK_SECRET_KEY", "sk_test_" + h[:32]),
        ("clickhouse", "clickhouse.cloud-api-secret-key", "CLICKHOUSE_API_SECRET", "4b1d" + h[:38]),
        ("clickup", "clickup.personal-api-token", "CLICKUP_API_KEY", "pk_12345678_" + h[:32]),
        ("cloudinary", "cloudinary.api-secret", "CLOUDINARY_API_SECRET", h[:32]),
        ("cockroach-labs", "cockroachlabs.cloud-api-key", "COCKROACH_API_KEY", "CCDB1_" + h[:22] + "_" + h[:40]),
        ("codeclimate", "codeclimate.reporter-id", "CC_TEST_REPORTER_ID", h),
        ("codecov", "codecov.access-token", "CODECOV_TOKEN", guid.upper()),
        ("cohereai", "cohere.api-token", "COHERE_API_KEY", h[:40]),
        ("coinbase", "coinbase.access-token", "COINBASE_ACCESS_TOKEN", h[:32]),
        ("contentful", "contentful.personal-access-token", "CONTENTFUL_MANAGEMENT_TOKEN", "CFPAT-" + h[:43]),
        ("convexdb", "convex.deploy-key", "CONVEX_DEPLOY_KEY", "prod:quiet-fox-123|eyJ" + h),
        ("couchbase", "couchbase.capella-api-key", "COUCHBASE_CAPELLA_API_SECRET", h),
        ("coveralls", "coveralls.personal-api-token", "COVERALLS_API_TOKEN", h[:37]),
        ("coze", "coze.personal-access-token", "COZE_API_TOKEN", "pat_" + h),
        ("cypressci", "cypress.record-key", "CYPRESS_RECORD_KEY", guid),
        ("datadog", "datadog.api-key", "DD_API_KEY", h[:32]),
        ("datastax", "datastax.astra-application-token", "ASTRA_DB_APPLICATION_TOKEN", "AstraCS:" + h),
        ("deepgram", "deepgram.api-key", "DEEPGRAM_API_KEY", h[:40]),
        ("deepseek", "deepseek.api-key", "DEEPSEEK_API_KEY", "sk-" + h[:32]),
        ("denodeploy", "deno.account-token", "DENO_DEPLOY_TOKEN", "ddp_" + h[:36]),
        ("discord", "discord.client-secret", "DISCORD_CLIENT_SECRET", h[:32]),
        ("droneci", "droneci.access-token", "DRONE_TOKEN", h[:32]),
        ("dropbox", "dropbox.access-token", "DROPBOX_ACCESS_TOKEN", "sl." + long[:135]),
        ("dynatrace", "dynatrace.api-token", "DT_API_TOKEN", "dt0c01." + h[:24] + "." + h),
        ("elasticcloud", "elastic.cloud-api-key", "EC_API_KEY", "essu_" + h),
        ("elevenlabs", "elevenlabs.api-key", "ELEVENLABS_API_KEY", "sk_" + h[:48]),
        ("facebook", "facebook.page-access-token", "FACEBOOK_ACCESS_TOKEN", "EAAM" + long[:120]),
        ("fastly", "fastly.api-token", "FASTLY_API_TOKEN", h[:32]),
        ("firebase.messaging", "firebase.cloud-messaging-server-key", "FCM_SERVER_KEY", "AAAA" + h[:7] + ":" + long[:140]),
        ("firecrawl", "firecrawl.api-key", "FIRECRAWL_API_KEY", "fc-" + h[:32]),
        ("flyio", "flyio.access-token", "FLY_API_TOKEN", "FlyV1 " + long[:120]),
        ("freshdesk", "freshdesk.api-key", "FRESHDESK_API_KEY", h[:20]),
        ("gcp", "google.oauth-access-token", "GOOGLE_OAUTH_ACCESS_TOKEN", "ya29." + long[:120]),
        ("geminiai", "gcp.gemini-api", "GEMINI_API_KEY", "AQ.Ab8RN6" + h[:44]),
        ("gitea", "gitea.access-token", "GITEA_TOKEN", h[:40]),
        ("gitlab.ci", "gitlab.cicd-job-token", "CI_JOB_TOKEN", "glcbt-12_" + h[:20]),
        ("google.oauth", "google.oauth-client-secret", "GOOGLE_CLIENT_SECRET", "GOCSPX-" + h[:28]),
        ("google.recaptcha", "recaptcha.api-key", "RECAPTCHA_PRIVATE_KEY", "6LcA" + h[:36]),
        ("grafana", "grafana.service-account-token", "GRAFANA_TOKEN", "glsa_" + h[:32] + "_" + h[-8:]),
        ("groq", "groq.api-key", "GROQ_API_KEY", "gsk_" + h[:52]),
        ("hashicorp_vault", "vault.service-token", "VAULT_TOKEN", "hvs." + long[:96]),
        ("help-scout", "helpscout.oauth-client-secret", "HELP_SCOUT_CLIENT_SECRET", h[:32]),
        ("heremaps", "here.api-key", "HERE_API_KEY", h[:43]),
        ("heroku", "heroku.api-key-v2", "HEROKU_API_KEY", "HRKU-AA" + h[:58]),
        ("honeycomb", "honeycomb.api-key", "HONEYCOMB_API_KEY", h[:32]),
        ("hubspot", "hubspot.private-app-token", "HUBSPOT_ACCESS_TOKEN", "pat-na1-" + guid),
        ("ibmcloud", "ibm-cloud.user-api-key", "IBMCLOUD_API_KEY", h[:44]),
        ("influxdb", "influxdb.api-token", "INFLUXDB_TOKEN", long[:86] + "=="),
        ("inngest", "inngest.signing-key", "INNGEST_SIGNING_KEY", "signkey-prod-" + h),
        ("instagram", "instagram.graph-api-access-token", "INSTAGRAM_ACCESS_TOKEN", "IGQVJ" + h),
        ("intercom", "intercom.api-key", "INTERCOM_API_KEY", h[:60]),
        ("ionic", "ionic.personal-access-token", "IONIC_TOKEN", "ion_" + h[:42]),
        ("jenkins", "jenkins.token-or-crumb", "JENKINS_API_TOKEN", h[:34]),
        ("jfrog", "artifactory.api-key", "ARTIFACTORY_API_KEY", "AKCp" + long[:69]),
        ("klaviyo", "klaviyo.api-key", "KLAVIYO_API_KEY", "pk_" + h[:34]),
        ("kubernetes", "kubernetes.bootstrap-token", "BOOTSTRAP_TOKEN", h[:6] + "." + h[6:22]),
        ("langchain-corporate", "langchain.langsmith-personal-access-token", "LANGSMITH_API_KEY",
         "lsv2_pt_" + h[:32] + "_" + h[-10:]),
        ("line", "line.messaging-api-token", "LINE_ACCESS_TOKEN", long[:171] + "="),
        ("linkedin", "linkedin.access-token", "LINKEDIN_ACCESS_TOKEN", "AQ" + h),
        ("looker", "looker.client-secret", "LOOKER_CLIENT_SECRET", h[:24]),
        ("mailchimp", "mailchimp.api-key", "MAILCHIMP_API_KEY", h[:32] + "-us12"),
        ("mailgun", "mailgun.private-api-token", "MAILGUN_API_KEY", "key-" + h[:32]),
        ("mandrill", "mandrill.api-key", "MANDRILL_API_KEY", h[:22]),
        ("mapbox", "mapbox.secret-access-token", "MAPBOX_ACCESS_TOKEN", "sk." + h[:60] + "." + h[:22]),
        ("mattermost", "mattermost.access-token", "MATTERMOST_ACCESS_TOKEN", h[:26]),
        ("maxmind", "maxmind.license-key", "MAXMIND_LICENSE_KEY", h[:6] + "_" + h[:29] + "_mmk"),
        ("miro", "miro.client-secret", "MIRO_CLIENT_SECRET", h[:32]),
        ("mistralai", "mistral.api-key", "MISTRAL_API_KEY", h[:32].upper()),
        ("modal", "modal.oauth-client-secret", "MODAL_OAUTH_CLIENT_SECRET", h[:40]),
        ("monday", "monday.api-token", "MONDAY_API_TOKEN", jwt),
        ("mongodbatlas", "mongodb.atlas-service-account-secret", "MONGODB_CLIENT_SECRET", "mdb_sa_sk_" + h[:40]),
        ("n8n", "n8n.api-key", "N8N_API_KEY", jwt),
        ("nango", "nango.environment-api-key", "NANGO_SECRET_KEY", str(uuid.UUID(h[:32], version=4))),
        ("neondb", "neon.api-key", "NEON_API_KEY", "napi_" + h),
        ("netlify", "netlify.access-token", "NETLIFY_AUTH_TOKEN", h[:44]),
        ("newrelic", "new-relic.user-api-key", "NEW_RELIC_API_KEY", "NRAK-" + h[:27]),
        ("notion", "notion.api-token", "NOTION_TOKEN", "ntn_12345678901" + h[:35]),
        ("nuget", "nuget.api-key", "NUGET_API_KEY", "oy2" + h[:43]),
        ("okta", "okta.api-token", "OKTA_API_TOKEN", "00" + h[:40]),
        ("ollama", "ollama.api-key", "OLLAMA_API_KEY", h[:32] + "." + h[:24]),
        ("openai", "openai.api-key", "OPENAI_API_KEY", "sk-" + h[:20] + "T3BlbkFJ" + h[-20:]),
        ("openrouter", "openrouter.api-key", "OPENROUTER_API_KEY", "sk-or-v1-" + h),
        ("opsgenie", "opsgenie.api-key", "OPSGENIE_API_KEY", guid),
        ("optimizely", "optimizely.personal-access-token", "OPTIMIZELY_TOKEN", h[:54]),
        ("ovh", "ovh.application-secret", "OVH_APPLICATION_SECRET", h[:32]),
        ("paddle", "paddle.live-api-key", "PADDLE_API_KEY", "pdl_live_apikey_" + h[:26] + "_" + h[:22] + "_123"),
        ("pagerduty", "pagerduty.api-key", "PAGERDUTY_API_KEY", h[:20]),
        ("paypal", "paypal.client-secret", "PAYPAL_CLIENT_SECRET", long[:80]),
        ("perplexityai", "perplexity.api-key", "PERPLEXITY_API_KEY", "pplx-" + h[:48]),
        ("phpcomposer", "packagist.read-token", "PACKAGIST_TOKEN", "packagist_ort_" + long[:68]),
        ("pinecone", "pinecone.api-key", "PINECONE_API_KEY", "pcsk_" + h[:6] + "_" + h[:63]),
        ("planetscale", "planetscale.password", "PLANETSCALE_PASSWORD", "pscale_pw_" + h[:43]),
        ("polarsh", "polar.personal-access-token", "POLAR_ACCESS_TOKEN", "polar_pat_" + h[:32]),
        ("posthog", "posthog.personal-api-key", "POSTHOG_API_KEY", "phx_" + h[:48]),
        ("postmark", "postmark.api-token", "POSTMARK_SERVER_TOKEN", guid),
        ("pulumi", "pulumi.api-token", "PULUMI_ACCESS_TOKEN", "pul-" + h[:40]),
        ("qdrant", "qdrant.database-api-key", "QDRANT_API_KEY", h),
        ("railway", "railway.api-token", "RAILWAY_API_TOKEN", "rlwy_acct_" + h[:40]),
        ("razorpay", "razorpay.key-secret", "RAZORPAY_KEY_SECRET", h[:24]),
        ("readme", "readme.api-token", "README_API_KEY", "rdme_" + long[:70]),
        ("render", "render.api-key", "RENDER_API_KEY", "rnd_" + h[:28]),
        ("resend", "resend.api-key", "RESEND_API_KEY", "re_" + h[:8] + "_" + h[:24]),
        ("salesforce", "salesforce.access-token", "SALESFORCE_ACCESS_TOKEN", "00" + h[:13] + "!" + long[:96]),
        ("sauce-labs", "sauce.token", "SAUCE_ACCESS_KEY", guid),
        ("scaleway", "scaleway.secret-key", "SCW_SECRET_KEY", guid),
        ("segment", "segment.public-api-token", "SEGMENT_API_TOKEN", "sgp_" + h),
        ("sendgrid", "sendgrid.api-token", "SENDGRID_API_KEY", "SG." + h[:22] + "." + h[:43]),
        ("sentry", "sentry.user-token", "SENTRY_AUTH_TOKEN", "sntryu_" + h),
        ("sidekiq", "sidekiq.secret", "BUNDLE_GEMS__CONTRIBSYS__COM", h[:8] + ":" + h[-8:]),
        ("slack", "slack.bot-token", "SLACK_BOT_TOKEN", "xoxb-123456789012-123456789012-" + h[:24]),
        ("snowflake", "snowflake.programmatic-access-token", "SNOWFLAKE_PAT", long[:124]),
        ("snyk", "snyk.api-token", "SNYK_TOKEN", guid),
        ("sonarcloud", "sonarcloud.api-token", "SONARCLOUD_TOKEN", h[:40]),
        ("sonarqube", "sonar.api-token", "SONAR_TOKEN", "squ_" + h[:40]),
        ("spotify", "spotify.access-token", "SPOTIFY_ACCESS_TOKEN", "BQ" + long[:128]),
        ("squareup", "square.oauth-secret", "SQUARE_CLIENT_SECRET", "sq0csp-" + h[:43]),
        ("squarespace", "squarespace.access-token", "SQUARESPACE_API_KEY", guid),
        ("teamcity", "teamcity.api-token", "TEAMCITY_TOKEN", header + "." + h[:36] + "." + h[:48]),
        ("tinybird", "tinybird.api-token", "TINYBIRD_TOKEN", h),
        ("travisci", "travisci.access-token", "TRAVIS_TOKEN", h[:22]),
        ("tursodb", "turso.database-token", "TURSO_AUTH_TOKEN", jwt),
        ("twilio", "twilio.api-key", "TWILIO_API_KEY", "SK" + h[:32]),
        ("twitch", "twitch.api-token", "TWITCH_ACCESS_TOKEN", h[:30]),
        ("twitter", "twitter.api-secret", "TWITTER_API_SECRET", h[:50]),
        ("upstash.redis", "upstash-redis.rest-token", "UPSTASH_REDIS_REST_TOKEN", "AYNgAS" + h),
        ("vercel.ai", "vercel.ai-gateway-key", "AI_GATEWAY_API_KEY", "vck_" + h[:56]),
        ("virustotal", "virustotal.api-key", "VIRUSTOTAL_API_KEY", h),
        ("wakatime", "wakatime.api-key", "WAKATIME_API_KEY", "waka_" + h[:40]),
        ("wandb", "weights-and-biases.api-key-v1", "WANDB_API_KEY", "wandb_v1_" + long[:77]),
        ("weaviate", "weaviate.api-key", "WEAVIATE_API_KEY", h),
        ("wiz", "wiz.client-secret", "WIZ_CLIENT_SECRET", h),
        ("woocommerce", "woocommerce.consumer-secret", "WOOCOMMERCE_CONSUMER_SECRET", "cs_" + h[:40]),
        ("workos", "workos.production-api-key", "WORKOS_API_KEY", "sk_live_a2V5Xz" + long[:69]),
        ("xai", "xai.api-key", "XAI_API_KEY", "xai-" + long[:80]),
        ("xendit", "xendit.production-api-key", "XENDIT_SECRET_KEY", "xnd_production_" + h),
        ("yandex-cloud", "yandex.api-key", "YANDEX_API_KEY", "AQVN" + h[:35]),
        ("zendesk", "zendesk.secret-key", "ZENDESK_API_TOKEN", h[:40]),
    ):
        yield tech, identity, ".env", key + "=", value
    yield "github.actions", "github.app-token", ".env", "GITHUB_TOKEN=", "ghs_" + h[:36]
    yield "gitlab.oauth", "gitlab.oauth-app-secret", ".env", "GITLAB_CLIENT_SECRET=", "gloas-" + h
    yield "redis", "redis.uri-connection-string", ".env", "REDIS_URL=redis://default:", h[:24], "@db.invalid:6379/0"
    yield "rabbitmq", "rabbitmq.credential", ".env", "AMQP_URL=amqps://alice:", h[:24], "@mq.invalid:5671"
    yield "zapier", "zapier.webhook-url", ".env", "WEBHOOK=https://hooks.zapier.com/hooks/catch/123456/", h[:8], "/"
    warning = "# SECURITY WARNING: keep the secret key used in production secret!\n"
    yield "django", "django.secret-key", "settings.py", warning + "SECRET_KEY = '", h[:50], "'"
    yield "nuget", "nuget.config-password", "nuget.config", '<add key="ClearTextPassword" value="', h[:24], '" />'
    yield "gradle", "gradle.credentials", "build.gradle", "credentials {\n    password '", h[:24], "'\n}"
    yield "create-react-app", "react-app.password", ".env", "REACT_APP_PASSWORD=", h[:24]
    # Conventional settings without a prescribed detector. Require the exact value from any canonical ID.
    for tech, setting, value in (
        ("betterauth", "BETTER_AUTH_SECRET", h),
        ("cloudflare.turnstile", "TURNSTILE_SECRET_KEY", "0x" + h[:32]),
        ("elasticsearch", "ELASTIC_PASSWORD", h[:24]),
        ("ghost", "GHOST_ADMIN_API_KEY", h[:24] + ":" + h),
        ("gitguardian", "GITGUARDIAN_API_KEY", h[:40]),
        ("laravel", "APP_KEY", "base64:" + h[:43] + "="),
        ("meilisearch", "MEILI_MASTER_KEY", h[:32]),
        ("minio", "MINIO_ROOT_PASSWORD", h[:24]),
        ("mysql", "MYSQL_ROOT_PASSWORD", h[:24]),
        ("neo4j", "NEO4J_AUTH", "neo4j/" + h[:24]),
        ("nextjs", "NEXT_SERVER_ACTIONS_ENCRYPTION_KEY", h[:43] + "="),
        ("phoenix", "SECRET_KEY_BASE", h),
        ("postgresql", "POSTGRES_PASSWORD", h[:24]),
        ("pusher", "PUSHER_APP_SECRET", h[:20]),
        ("rabbitmq", "RABBITMQ_DEFAULT_PASS", h[:24]),
        ("rails", "RAILS_MASTER_KEY", h[:32]),
        ("rails", "SECRET_KEY_BASE", h * 2),
        ("strapi", "ADMIN_JWT_SECRET", h[:32]),
        ("supabase", "JWT_SECRET", h),
        ("symfony", "APP_SECRET", h[:32]),
        ("twilio", "TWILIO_AUTH_TOKEN", h[:32]),
        ("wordpress", "WORDPRESS_DB_PASSWORD", h[:24]),
    ):
        yield tech, None, ".env", setting + "=", value
    yield "flask", None, "config.py", "SECRET_KEY = '", h[:48], "'"
    yield "django", None, "settings.py", "SECRET_KEY = '", h[:50], "'"


def inventory() -> dict[str, dict]:
    """Cross-check the actual bundled CLI against the derived registry, including removed and renamed IDs."""
    rules = stack_analyser.catalogue()
    inventory = {rule["tech"]: rule for rule in rules}
    registry = json.loads((ROOT / "daodan/data/service-registry.json").read_text(encoding="utf-8"))
    if registry["versions"]["stack-analyser"] != stack_analyser.VERSION:
        raise ValueError("refresh service-registry.json for the bundled Stack Analyzer")
    technologies = {row["id"] for row in registry["entries"] if "stack-analyser" in row["from"]}
    if not technologies or technologies != inventory.keys() or len(inventory) != len(rules):
        raise ValueError("the bundled Stack Analyzer and the service registry disagree on technology IDs")
    return inventory


def check(path: str, prefix: str, value: str, suffix: str = "", identity: str | None = None) -> dict:
    """Never include samples, variables' values or matched text in the report."""
    sample = prefix + value + suffix + "\n"
    mask = secret_mask.masked(sample, path)
    expected = prefix + "*" * len(value) + suffix + "\n"  # the substituted values are ASCII
    exact = sorted({hit.rule for hit in secret_mask._engine().findings(sample, path)
                    if hit.start == len(prefix) and hit.end == len(prefix) + len(value)})
    placeholder = prefix + "${DEMO_TOKEN}" + suffix + "\n"
    return {"path": path, "id": identity, "exact_rules": exact, "hits": mask["kinds"],
            "exact_mask": mask["text"] == expected, "exact_span": identity in exact if identity else bool(exact),
            "placeholder_kept": secret_mask.masked(placeholder, path)["text"] == placeholder}


def controls(tech: str, rule: dict) -> dict:
    """Public recognition data and a separate namespace sensitivity experiment for every entry."""
    signals = [rule["name"], *rule.get("hosts", []), *rule.get("pythonImports", [])]
    signals.extend(dep["name"] for dep in rule.get("dependencies", []) if "name" in dep)
    public = "\n".join(signals) + "\n"
    env = rule.get("dotenv", [])
    namespace = next((key for key in env if key.endswith("_")), tech.upper().replace(".", "_").replace("-", "_") + "_")
    key = namespace + "API_KEY"
    placeholder = "".join(name + "=${DEMO_TOKEN}\n" for name in env if not name.endswith("_"))
    opaque = check(".env", key + "=", hashlib.sha256(tech.encode()).hexdigest()[:32])
    return {"public_kept": secret_mask.masked(public, "signals.txt")["text"] == public,
            "placeholder_kept": opaque["placeholder_kept"] and secret_mask.masked(placeholder, ".env")["text"] == placeholder,
            "variable": key, "opaque_masked": opaque["exact_mask"] and opaque["exact_span"], "hits": opaque["hits"]}


def measure() -> dict:
    technologies = inventory()
    exercised = collections.defaultdict(list)
    for tech, identity, name, prefix, value, *suffix in probes():
        if tech not in technologies:
            raise ValueError(f"unknown Stack Analyzer technology {tech}")
        result = check(name, prefix, value, *suffix, identity=identity)
        if name == ".env":
            result["variable"] = prefix.partition("=")[0]
        exercised[tech].append(result)
    failed = sum(not all(row[k] for k in ("exact_span", "exact_mask", "placeholder_kept"))
                 for rows in exercised.values() for row in rows)
    checks = {tech: controls(tech, rule) for tech, rule in technologies.items()}
    return {"stack": stack_analyser.VERSION, "catalog": catalog.read()["sha256"],
            "counts": {"technologies": len(technologies), "exercised": len(exercised),
                       "probes": sum(map(len, exercised.values())), "failed": failed},
            "controls": checks, "exercised": dict(sorted(exercised.items())),
            "unassessed": sorted(technologies.keys() - exercised.keys())}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    report = measure()
    args.out.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    print(report["counts"])
    sys.exit(int(bool(report["counts"]["failed"])))
