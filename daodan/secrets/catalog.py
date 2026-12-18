"""The single, offline Daodan secret catalog. Source names are provenance, never runtime finding IDs."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

from . import engine

SCHEMA = "daodan/secret-catalog/v1"
RULES = Path(__file__).resolve().parents[1] / "data" / "secret-patterns.json"


def digest(value: object) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode("utf-8")).hexdigest()


def strings(value: object, empty: bool = False) -> bool:
    return (isinstance(value, list) and (empty or bool(value))
            and all(isinstance(item, str) and item for item in value))


def read(path: Path = RULES) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or data.get("schema") != SCHEMA or not data.get("rules"):
        raise ValueError(f"{path.name}: expected a nonempty {SCHEMA}")
    if data.get("sha256") != digest({key: value for key, value in data.items() if key != "sha256"}):
        raise ValueError(f"{path.name}: catalog checksum differs")
    return data


def rules(data: dict, *, by_origin: bool = False) -> list[engine.Rule]:
    """Expand variants. Only intake measurements request separate detector names for each origin."""
    result = []
    seen = set()
    for name, variants in data["rules"].items():
        if not isinstance(name, str) or ":" in name or not name or not isinstance(variants, list) or not variants:
            raise ValueError(f"invalid secret rule {name}")
        for variant in variants:
            fields = dict(variant)
            origins = fields.pop("from")
            if not strings(origins) or len(set(origins)) != len(origins) or seen.intersection(origins):
                raise ValueError(f"{name}: invalid or duplicate origin")
            seen.update(origins)
            if not (isinstance(fields.get("expression"), str) and fields["expression"]
                    and strings(fields.get("keywords"), empty=True)
                    and (isinstance(fields.get("take"), str) or type(fields.get("take")) is int)
                    and ("path" not in fields or isinstance(fields["path"], str) and fields["path"])
                    and ("behind" not in fields or type(fields["behind"]) is int and fields["behind"] >= 0)
                    and ("line" not in fields or fields["line"] is True)):
                raise ValueError(f"{name}: invalid detection variant")
            fields["keywords"] = tuple(fields["keywords"])
            if by_origin:
                # Intake diagnostics measure each source independently, before attribution.
                fields.pop("prefer_over", None)
            for label in origins if by_origin else [name]:
                result.append(engine.Rule(name=label, **fields))
    return result


def compile_catalog(data: dict, *, by_origin: bool = False) -> engine.Engine:
    policy = data["placeholders"]
    if not all(strings(policy[key], empty=True) for key in ("matches", "contains")):
        raise ValueError("invalid placeholders")
    # The catalogue that masks decodes base64; the diagnostics by origin measure each source's own rules on the text.
    return engine.Engine(rules(data, by_origin=by_origin),
                         engine.Placeholders(tuple(policy["matches"]), tuple(policy["contains"])), decode=not by_origin)


def scanner(path: Path = RULES, *, by_origin: bool = False) -> engine.Engine:
    try:
        return compile_catalog(read(path), by_origin=by_origin)
    except (AttributeError, KeyError, TypeError) as error:
        raise ValueError(f"{path.name}: malformed secret catalog") from error
