"""Reviewed synthetic inputs for stack_coverage. No project data or calls to authentication services."""

import base64
import hashlib
import json
import uuid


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
        # A legacy shape: the Basic Display API's token (Titus's `np.instagram.1`), retired on 4 December 2024.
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
    # Django draws its keys from this alphabet (django/core/management/utils.py, get_random_secret_key).
    chars = "abcdefghijklmnopqrstuvwxyz0123456789!@#$%^&*(-_=+)"
    drawn = "".join(chars[int(long[i:i + 2], 16) % len(chars)] for i in range(0, 100, 2))
    yield ("django", "django.secret-key", "settings.py", 'SECRET_KEY = "', "django-insecure-" + drawn, '"',
           "django-alphabet")
    yield "nuget", "nuget.config-password", "nuget.config", '<add key="ClearTextPassword" value="', h[:24], '" />'
    yield "gradle", "gradle.credentials", "build.gradle", "credentials {\n    password '", h[:24], "'\n}"
    yield "create-react-app", "react-app.password", ".env", "REACT_APP_PASSWORD=", h[:24]
    # Alternative contexts for the same credentials. Preserve both the hit and the miss.
    yield "droneci", "droneci.access-token", ".env", "DRONECI_TOKEN=", h[:32]
    yield "heremaps", "here.api-key", ".env", "HEREAPI_KEY=", h[:43]
    yield "influxdb", "influxdb.api-token", "influx.ini", "[influxdb]\ntoken=", long[:86] + "=="
    yield "pagerduty", "pagerduty.api-key", ".env", "PAGERDUTY_TOKEN=", h[:20]
    yield "snowflake", "snowflake.programmatic-access-token", ".env", "SNOWFLAKE_TOKEN=", long[:124]
    yield "woocommerce", "woocommerce.consumer-secret", ".env", "WOO_CONSUMER_SECRET=", "cs_" + h[:40]
    yield "supabase", "supabase.project-api-key", ".env", "SUPABASE_SECRET_KEY=", "sb_secret_" + h[:31]
    # Instagram's Basic Display API, whose `IGQVJ` tokens the case above holds, ended on 4 December 2024
    # (https://developers.facebook.com/blog/post/2024/09/04/update-on-instagram-basic-display-api/). Its replacement,
    # the Instagram API with Instagram Login, documents no token format. `IGAA` and base64url is the shape the review's
    # coverage matrix probes for its tokens, and no rule reads it: a known miss (stack-review.json).
    yield ("instagram", "instagram.graph-api-access-token", ".env", "INSTAGRAM_ACCESS_TOKEN=",
           "IGAA" + base64.urlsafe_b64encode(bytes.fromhex(long[:240])).decode(), "", "instagram-login")
    # A short-term Bedrock key is the base64 of a presigned bedrock.amazonaws.com URL; the signature sits past the
    # fixed prefix (https://github.com/aws/aws-bedrock-token-generator-python, token_generator.py).
    presigned = ("bedrock.amazonaws.com/?Action=CallWithBearerToken&X-Amz-Algorithm=AWS4-HMAC-SHA256&X-Amz-Credential=ASIA"
                 + h[:16].upper() + "%2F20261217%2Fus-east-1%2Fbedrock%2Faws4_request&X-Amz-Expires=43200"
                 "&X-Amz-Signature=" + h + "&Version=1")
    yield ("aws.bedrock", "aws.amazon-bedrock-api-key-short-lived", ".env", "AWS_BEARER_TOKEN_BEDROCK=",
           "bedrock-api-key-" + base64.b64encode(presigned.encode()).decode(), "", "short-lived")

    # Protocol-only cases have no issuer. Assign them to the explicitly reviewed clients in stack-review.json.
    basic = base64.b64encode(("alice:" + h[:24]).encode()).decode()
    yield None, "http.basic-auth", "request.http", "Authorization: Basic ", basic
    yield None, "curl.auth-header", "example.sh", 'curl -H "Authorization: Bearer ', h, '" https://api.invalid/'
    yield None, "connection-string.password.odbc-braced", ".env", "DSN=warehouse;PWD={", h[:20], "};"
    # Shared formats only. Each label names a different transport on the wire.
    for label, field in (
        ("api-key", "Api-Key: "),
        ("x-api-key", "X-API-Key: "),
        ("x-auth-token", "X-Auth-Token: "),
        ("token", "Token: "),
        ("auth-token", "Authorization: Token "),
        ("authorization", "Authorization: "),
        ("emby-token", "X-Emby-Token: "),
        ("joomla-token", "X-Joomla-Token: "),
    ):
        yield None, "curl.auth-header", "example.sh", 'curl -H "' + field, h, '" https://api.invalid/', "curl-" + label
    yield None, "jwt.token", "request.http", "Authorization: Bearer ", jwt, "", "jwt"
    # Deliberately outside the BIP-39 word list.
    alphabet = str.maketrans("0123456789", "ghijklmnop")
    words = " ".join("z" + long[i:i + 4].translate(alphabet) for i in range(0, 96, 4))
    yield None, "wallet.mnemonic", ".env", 'WALLET_MNEMONIC="', words, '"', "mnemonic"
    pem = "-----BEGIN PRIVATE KEY-----\nMI" + long[:126] + "\n-----END PRIVATE KEY-----"
    yield None, "private-key.pem", "client.pem", "", pem, "", "pem"
    registry = '{"auths":{"registry.invalid":{"auth":"'
    yield None, "docker.registry-credentials", "auth.json", registry, basic, '"}}}', "registry"
    # The upstream Ansible capture begins with the separator. Newlines survive the mask.
    yield "ansible", "ansible.vault-encrypted-secret", "vault.yml", "$ANSIBLE_VAULT;1.1;AES256", "\n" + long[:80]
    yield "microstrategy", "microstrategy.auth-token", "request.http", "X-MSTR-AuthToken: ", h[:32]
    yield "internet-archive", "internet-archive.s3-secret", "request.http", "Authorization: LOW " + h[:16] + ":", h[:16]

    # Explicit setting identities for opaque values do not assert provider-specific token shapes.
    for tech, identity, setting, value in (
        ("aftership", "dotenv.api-key", "AFTERSHIP_API_KEY", h[:32]),
        ("agora", "dotenv.client-secret", "AGORA_APP_CERTIFICATE", h[:32]),
        ("algorand", "dotenv.access-token", "ALGOD_TOKEN", h),
        ("apache_cassandra", "dotenv.password", "CASSANDRA_PASSWORD", h[:24]),
        ("appwrite", "dotenv.api-key", "APPWRITE_API_KEY", long[:120]),
        ("atlassian.trello", "dotenv.access-token", "TRELLO_TOKEN", h),
        ("browerbase", "browserbase.api-key", "BROWSERBASE_API_KEY", "bb_live_" + h[:36]),
        ("browserless", "dotenv.access-token", "BROWSERLESS_TOKEN", h[:32]),
        ("builtwithfern", "dotenv.access-token", "FERN_TOKEN", h[:40]),
        ("bunq", "dotenv.api-key", "BUNQ_API_KEY", h),
        ("chromadb", "dotenv.api-key", "CHROMA_API_KEY", h[:40]),
        ("contentstack", "dotenv.access-token", "CONTENTSTACK_MANAGEMENT_TOKEN", h[:40]),
        ("d-wave-systems", "dotenv.access-token", "DWAVE_API_TOKEN", "DEV-" + h[:40]),
        ("dapr", "dotenv.access-token", "DAPR_API_TOKEN", h[:32]),
        ("databuddy", "dotenv.api-key", "DATABUDDY_API_KEY", h[:32]),
        ("datadome", "dotenv.private-key", "DATADOME_SERVER_SIDE_KEY", h[:32]),
        ("deepsource", "dotenv.access-token", "DEEPSOURCE_ACCESS_TOKEN", h[:40]),
        ("evernote", "dotenv.client-secret", "EVERNOTE_CONSUMER_SECRET", h[:32]),
        ("gatling", "dotenv.access-token", "GATLING_ENTERPRISE_API_TOKEN", h[:32]),
        ("huawei-obs", "dotenv.private-key", "HUAWEICLOUD_SECRET_KEY", h[:40]),
        ("ifttt", "dotenv.private-key", "IFTTT_WEBHOOK_KEY", h[:32]),
        ("keeper", "dotenv.private-key", "KSM_CONFIG", long[:248]),
        ("laravel-nightwatch", "dotenv.access-token", "NIGHTWATCH_TOKEN", h),
        ("lastfm", "dotenv.client-secret", "LASTFM_API_SECRET", h[:32]),
        ("magic", "magic.secret-key", "MAGIC_SECRET_KEY", "sk_live_" + h[:36]),
        ("maptiler", "dotenv.api-key", "MAPTILER_API_KEY", h[:20]),
        ("meilisearchcloud", "dotenv.api-key", "MEILISEARCH_API_KEY", h),
        ("milvusdb", "dotenv.access-token", "MILVUS_TOKEN", h[:40]),
        ("mix", "dotenv.api-key", "HEX_API_KEY", h[:32]),
        ("omdb", "omdb.api-key", "OMDB_API_KEY", h[:8]),
        ("opencage", "dotenv.api-key", "OPENCAGE_API_KEY", h[:32]),
        ("pagertree", "dotenv.api-key", "PAGERTREE_API_KEY", h[:32]),
        ("pushover", "dotenv.access-token", "PUSHOVER_API_TOKEN", h[:30]),
        ("relativeci", "dotenv.private-key", "RELATIVE_CI_KEY", h[:32]),
        ("replit.database", "replit.database-url", "REPLIT_DB_URL", "https://kv.replit.com/v0/" + h),
        ("rethinkdb", "dotenv.password", "RETHINKDB_PASSWORD", h[:24]),
        ("roboflow", "dotenv.api-key", "ROBOFLOW_API_KEY", h[:32]),
        ("rocket", "dotenv.signing-secret", "ROCKET_SECRET_KEY", h[:43] + "="),
        ("shortcut", "dotenv.access-token", "SHORTCUT_API_TOKEN", guid),
        ("signoz", "dotenv.api-key", "SIGNOZ_API_KEY", h[:32]),
        ("splitio", "dotenv.api-key", "SPLIT_API_KEY", h[:32]),
        ("sqreen", "dotenv.access-token", "SQREEN_TOKEN", h[:40]),
        ("storyblok", "dotenv.access-token", "STORYBLOK_OAUTH_TOKEN", h[:40]),
        ("swiftype", "dotenv.api-key", "SWIFTYPE_API_KEY", h[:32]),
        ("tencent-cos", "dotenv.private-key", "COS_SECRET_KEY", h[:32]),
        ("tencentcloud", "dotenv.private-key", "TENCENTCLOUD_SECRET_KEY", h[:32]),
        ("ticketmaster", "dotenv.api-key", "TICKETMASTER_API_KEY", h[:32]),
        ("typesensecloud", "dotenv.api-key", "TYPESENSE_CLOUD_API_KEY", h[:32]),
        ("upstash.kafka", "dotenv.password", "UPSTASH_KAFKA_REST_PASSWORD", h[:32]),
        ("veriff", "dotenv.client-secret", "VERIFF_SHARED_SECRET", h[:32]),
        ("what3words", "dotenv.api-key", "WHAT3WORDS_API_KEY", h[:24]),
        ("wolframalpha", "wolframalpha.app-id", "WOLFRAM_ALPHA_APPID", h[:6].upper() + "-" + h[-10:].upper()),
        ("adonisjs", "dotenv.encryption-key", "APP_KEY", h[:32]),
        ("adyen", "dotenv.api-key", "ADYEN_API_KEY", h),
        ("akamai", "dotenv.client-secret", "AKAMAI_CLIENT_SECRET", h[:44]),
        ("appsignal", "dotenv.private-key", "APPSIGNAL_PUSH_API_KEY", h[:32]),
        ("atlasgo", "dotenv.access-token", "ATLAS_TOKEN", h[:32]),
        ("azure.ci", "azure.devops-pat", "AZURE_DEVOPS_EXT_PAT", h[:52]),
        ("backblaze", "dotenv.private-key", "B2_APPLICATION_KEY", h[:31]),
        ("betterstack", "dotenv.access-token", "LOGTAIL_SOURCE_TOKEN", h[:32]),
        ("binance", "dotenv.client-secret", "BINANCE_API_SECRET", h),
        ("blackfire", "dotenv.access-token", "BLACKFIRE_SERVER_TOKEN", h),
        ("cargo", "dotenv.access-token", "CARGO_REGISTRY_TOKEN", h[:32]),
        ("chromatic", "dotenv.access-token", "CHROMATIC_PROJECT_TOKEN", h[:32]),
        ("cloudbees.codeship", "dotenv.api-key", "CODESHIP_API_KEY", h[:32]),
        ("crowdin", "dotenv.access-token", "CROWDIN_PERSONAL_TOKEN", h),
        ("dbt", "dotenv.api-key", "DBT_CLOUD_API_KEY", h[:32]),
        ("deepl", "deepl.auth-key", "DEEPL_AUTH_KEY", guid),
        ("depotdev", "dotenv.access-token", "DEPOT_TOKEN", h[:32]),
        ("directus", "dotenv.password", "ADMIN_PASSWORD", h[:24]),
        ("giphy", "dotenv.api-key", "GIPHY_API_KEY", h[:32]),
        ("graylog", "dotenv.signing-secret", "GRAYLOG_PASSWORD_SECRET", long[:96]),
        ("healthchecksio", "dotenv.signing-secret", "SECRET_KEY", h[:50]),
        ("helm", "dotenv.password", "HELM_REPO_PASSWORD", h[:24]),
        ("honeybadger", "dotenv.api-key", "HONEYBADGER_API_KEY", h[:24]),
        ("hyperdx", "dotenv.api-key", "HYPERDX_API_KEY", h[:32]),
        ("immich", "dotenv.password", "DB_PASSWORD", h[:24]),
        ("instana", "dotenv.private-key", "INSTANA_AGENT_KEY", h[:22]),
        ("k6", "dotenv.access-token", "K6_CLOUD_TOKEN", h[:32]),
        ("kaggle", "dotenv.private-key", "KAGGLE_KEY", h[:32]),
        ("kibana", "dotenv.password", "ELASTICSEARCH_PASSWORD", h[:24]),
        ("logstash", "dotenv.password", "LOGSTASH_KEYSTORE_PASS", h[:24]),
        ("mailtrap", "dotenv.access-token", "MAILTRAP_API_TOKEN", h[:32]),
        ("matomo", "dotenv.password", "MATOMO_DATABASE_PASSWORD", h[:24]),
        ("memcached", "dotenv.password", "MEMCACHED_PASSWORD", h[:24]),
        ("metabase", "dotenv.encryption-key", "MB_ENCRYPTION_SECRET_KEY", h[:32]),
        ("mixpanel", "dotenv.client-secret", "MIXPANEL_API_SECRET", h[:32]),
        ("mlflow", "dotenv.password", "MLFLOW_TRACKING_PASSWORD", h[:24]),
        ("mongoexpress", "dotenv.password", "ME_CONFIG_BASICAUTH_PASSWORD", h[:24]),
        ("nhost", "dotenv.private-key", "NHOST_ADMIN_SECRET", h[:32]),
        ("nomad", "nomad.acl-token", "NOMAD_TOKEN", guid),
        ("nxcloud", "dotenv.access-token", "NX_CLOUD_ACCESS_TOKEN", h[:40]),
        ("openldap", "dotenv.password", "LDAP_ADMIN_PASSWORD", h[:24]),
        ("openstack.swift", "dotenv.password", "OS_PASSWORD", h[:24]),
        ("pact", "dotenv.access-token", "PACT_BROKER_TOKEN", h),
        ("papertrail", "dotenv.access-token", "PAPERTRAIL_API_TOKEN", h[:40]),
        ("payloadcms", "dotenv.signing-secret", "PAYLOAD_SECRET", h[:32]),
        ("percy", "dotenv.access-token", "PERCY_TOKEN", h),
        ("pingdom", "dotenv.access-token", "PINGDOM_API_TOKEN", h[:32]),
        ("platformsh", "dotenv.access-token", "PLATFORMSH_CLI_TOKEN", h[:40]),
        ("poetry", "dotenv.password", "POETRY_HTTP_BASIC_PRIVATE_PASSWORD", h[:24]),
        ("pushbullet", "dotenv.access-token", "PUSHBULLET_ACCESS_TOKEN", h[:32]),
        ("renovate", "dotenv.access-token", "RENOVATE_TOKEN", h[:40]),
        ("scoutapm", "dotenv.api-key", "SCOUT_KEY", h[:40]),
        ("shopify.hydrogen", "dotenv.access-token", "PRIVATE_STOREFRONT_API_TOKEN", h[:32]),
        ("sparkpost", "dotenv.api-key", "SPARKPOST_API_KEY", h[:40]),
        ("splunk", "dotenv.password", "SPLUNK_PASSWORD", h[:24]),
        ("spring-boot", "dotenv.password", "SPRING_DATASOURCE_PASSWORD", h[:24]),
        ("spring-cloud-config", "dotenv.password", "SPRING_CLOUD_CONFIG_PASSWORD", h[:24]),
        ("spring-security", "dotenv.password", "SPRING_SECURITY_USER_PASSWORD", h[:24]),
        ("stytch", "dotenv.client-secret", "STYTCH_SECRET", h[:32]),
        ("supertokens", "dotenv.api-key", "SUPERTOKENS_API_KEY", h[:32]),
        ("upstash.qstash", "dotenv.access-token", "QSTASH_TOKEN", h),
        ("uv", "dotenv.password", "UV_PUBLISH_PASSWORD", h[:24]),
        ("vercel.blob", "dotenv.access-token", "BLOB_READ_WRITE_TOKEN", h),
        ("yarn", "dotenv.access-token", "YARN_NPM_AUTH_TOKEN", h[:36]),
        ("airbyte", "dotenv.client-secret", "AIRBYTE_CLIENT_SECRET", h[:32]),
        ("apache_airflow", "dotenv.encryption-key", "AIRFLOW__CORE__FERNET_KEY", h[:43] + "="),
        ("bugsnag", "dotenv.api-key", "BUGSNAG_API_KEY", h[:32]),
        ("consul", "consul.http-token", "CONSUL_HTTP_TOKEN", guid),
        ("datocms", "dotenv.access-token", "DATOCMS_API_TOKEN", h[:32]),
        ("fastapi-cloud", "dotenv.access-token", "FASTAPI_CLOUD_TOKEN", h),
        ("fastlane", "dotenv.password", "FASTLANE_PASSWORD", h[:20]),
        ("friendly-captcha", "dotenv.api-key", "FRIENDLY_CAPTCHA_API_KEY", h[:32]),
        ("grafana", "dotenv.password", "GF_SECURITY_ADMIN_PASSWORD", h[:24]),
        ("hcaptcha", "dotenv.private-key", "HEXPM_HCAPTCHA_SECRET", "0x" + h[:40]),
        ("jupyter", "dotenv.access-token", "JUPYTER_TOKEN", h[:48]),
        ("keycloak", "dotenv.password", "KC_BOOTSTRAP_ADMIN_PASSWORD", h[:24]),
        ("mailchannels", "dotenv.api-key", "NEXT_PRIVATE_MAILCHANNELS_API_KEY", h),
        ("mailjet", "dotenv.private-key", "MJ_APIKEY_PRIVATE", h[:32]),
        ("nextcloud", "dotenv.password", "NEXTCLOUD_ADMIN_PASSWORD", h[:24]),
        ("paystack", "paystack.secret-key", "PAYSTACK_SECRET_KEY", "sk_test_" + h[:40]),
        ("rollbar", "dotenv.access-token", "ROLLBAR_ACCESS_TOKEN", h[:32]),
        ("sanity", "dotenv.access-token", "SANITY_API_TOKEN", "sk" + long[:78]),
        ("typesense", "dotenv.api-key", "TYPESENSE_API_KEY", h[:32]),
        ("betterauth", "dotenv.signing-secret", "BETTER_AUTH_SECRET", h),
        ("cloudflare.turnstile", "dotenv.private-key", "TURNSTILE_SECRET_KEY", "0x" + h[:32]),
        ("elasticsearch", "dotenv.password", "ELASTIC_PASSWORD", h[:24]),
        ("ghost", "ghost.admin-api-key", "GHOST_ADMIN_API_KEY", h[:24] + ":" + h),
        ("gitguardian", "dotenv.api-key", "GITGUARDIAN_API_KEY", h[:40]),
        ("laravel", "laravel.app-key", "APP_KEY", "base64:" + h[:43] + "="),
        ("meilisearch", "dotenv.private-key", "MEILI_MASTER_KEY", h[:32]),
        ("minio", "dotenv.password", "MINIO_ROOT_PASSWORD", h[:24]),
        ("mysql", "dotenv.password", "MYSQL_ROOT_PASSWORD", h[:24]),
        ("neo4j", "neo4j.auth", "NEO4J_AUTH", "neo4j/" + h[:24]),
        ("nextjs", "dotenv.encryption-key", "NEXT_SERVER_ACTIONS_ENCRYPTION_KEY", h[:43] + "="),
        ("phoenix", "dotenv.signing-secret", "SECRET_KEY_BASE", h),
        ("postgresql", "dotenv.password", "POSTGRES_PASSWORD", h[:24]),
        ("pusher", "dotenv.client-secret", "PUSHER_APP_SECRET", h[:20]),
        ("rabbitmq", "dotenv.password", "RABBITMQ_DEFAULT_PASS", h[:24]),
        ("rails", "rails.master-key", "RAILS_MASTER_KEY", h[:32]),
        ("rails", "dotenv.signing-secret", "SECRET_KEY_BASE", h * 2),
        ("strapi", "dotenv.signing-secret", "ADMIN_JWT_SECRET", h[:32]),
        ("supabase", "dotenv.signing-secret", "JWT_SECRET", h),
        ("symfony", "dotenv.signing-secret", "APP_SECRET", h[:32]),
        ("twilio", "twilio.auth-token", "TWILIO_AUTH_TOKEN", h[:32]),
        ("wordpress", "dotenv.password", "WORDPRESS_DB_PASSWORD", h[:24]),
    ):
        yield tech, identity, ".env", setting + "=", value
    yield "flask", "flask.secret-key", "config.py", "SECRET_KEY = '", h[:48], "'", "config.py"
    yield "django", "django.secret-key", "settings.py", "SECRET_KEY = '", h[:50], "'", "settings.py"
    yield "maven", "maven.server-password", "settings.xml", "<server><id>demo</id><password>", h[:24], "</password></server>", "settings.xml"
    yield "dotnet", "dotnet.network-credentials", "Client.cs", 'new NetworkCredential("alice", "', h[:20], '");'
