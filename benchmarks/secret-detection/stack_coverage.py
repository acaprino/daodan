"""Probe the shipped mask for explicit technology/credential pairs. Never infer coverage from names."""
from __future__ import annotations

import argparse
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


def measure() -> dict:
    technologies = inventory()
    exercised = collections.defaultdict(list)
    for tech, identity, name, prefix, value in probes():
        if tech not in technologies:
            raise ValueError(f"unknown Stack Analyzer technology {tech}")
        sample = prefix + value + "\n"
        checked = secret_mask.masked(sample, name)
        expected = prefix + "*" * len(value) + "\n"  # synthetic samples use ASCII
        span = any(hit.rule == identity and hit.start == len(prefix) and hit.end == len(sample) - 1
                   for hit in secret_mask._engine().findings(sample, name))
        placeholder = prefix + "${DEMO_TOKEN}\n"
        clean = secret_mask.masked(placeholder, name)["text"] == placeholder
        exercised[tech].append({"id": identity, "path": name, "exact_span": span,
                                "exact_mask": checked["text"] == expected, "placeholder_kept": clean})
    failed = sum(not all(row[k] for k in ("exact_span", "exact_mask", "placeholder_kept"))
                 for rows in exercised.values() for row in rows)
    return {"stack": stack_analyser.VERSION, "catalog": catalog.read()["sha256"],
            "counts": {"technologies": len(technologies), "exercised": len(exercised),
                       "probes": sum(map(len, exercised.values())), "failed": failed},
            "signals": {tech: {"type": rule["type"], "dotenv": rule.get("dotenv", [])}
                        for tech, rule in technologies.items()},
            "exercised": dict(sorted(exercised.items())), "unassessed": sorted(technologies.keys() - exercised.keys())}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    report = measure()
    args.out.write_text(json.dumps(report, indent=1) + "\n", encoding="utf-8")
    print(report["counts"])
    sys.exit(int(bool(report["counts"]["failed"])))
