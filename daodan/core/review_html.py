"""Render review findings as one standalone HTML page with a navigable index.

The page is a view of records that already exist: it reads `retained_findings`
(final-report) or `findings` (reviewer-result) and their `gaps`, and adds no
finding, field or judgement. Each finding opens with its `example`, the plain
explanation through one realistic case. A missing field is shown as `unknown`; a field the
page has no place for is listed under "Other fields". With `--root` each finding
also shows the cited source lines. The page is a file a person opens and may share, so what it shows goes through the
secret check (`secret_mask`), as every text that leaves Daodan for a model does: the records' texts once for the page
(a reviewer can quote a credential in its evidence or fix, a tool's gap can quote a line), and each cited file under its
own name and the name it is cited by (a link), an environment file like any other (no file is withheld for its name, the
owner's rule of 10 December 2026, `daodan.secrets`: a short chosen value such as `PORT=8000` is shown as the project
wrote it, while the named settings mask a long one); a secret found in a cited file is masked wherever a record
quotes it. A text the check cannot read is `Not shown`. Reviewer results
precede verification, and the page says so. The page needs no server and no Daodan UI: the reader accepts or rejects
each fix on it and pastes the reply block back.

Usage:

    python review_html.py render RESULT.json [RESULT.json ...] --out REPORT.html
        [--root PROJECT_ROOT] [--title TEXT]
"""

import argparse
import functools
import json
import posixpath
import sys
from html import escape
from pathlib import Path

from daodan.core import secret_mask
from daodan.core.container import Gap

SEVERITIES = ["Critical", "High", "Medium", "Low"]
SHOWN = {"file", "line", "title", "severity", "confidence", "evidence_class", "premise_provenance", "reviewer",
         "introduced_by_candidate", "example", "premise", "trigger", "evidence", "counterevidence_checked", "fix"}
CONTEXT_LINES = 2

CSS = """
:root{color-scheme:light dark;--line:#d9dde3;--soft:#f4f5f7;--muted:#57606a;--link:#1d4ed8;--bad:#b42318;--warn:#b45309}
@media(prefers-color-scheme:dark){:root{--line:#30363d;--soft:#161b22;--muted:#9aa4af;--link:#7aa7ff;--bad:#ff8577;--warn:#f0a35e}}
*{box-sizing:border-box}
body{margin:0;font:16px/1.6 system-ui,sans-serif}
a{color:var(--link)}
code,pre{font:13px/1.6 ui-monospace,Menlo,Consolas,monospace}
pre{margin:0;padding:12px;background:var(--soft);border:1px solid var(--line);border-radius:6px;white-space:pre-wrap;overflow-wrap:anywhere}
header,.layout{max-width:1200px;margin:0 auto;padding:24px 16px}
header{padding-bottom:0}
h1{margin:0;font-size:28px;line-height:1.25}
h2{margin:0;font-size:20px;line-height:1.35}
h3{margin:20px 0 6px;font-size:13px;letter-spacing:.06em;text-transform:uppercase;color:var(--muted)}
p,ul,dl{margin:0}
.muted{color:var(--muted)}
.layout{display:flex;flex-wrap:wrap;align-items:flex-start;gap:24px}
nav{flex:1 1 260px}
main{flex:999 1 520px;min-width:0}
nav ol,nav ul{list-style:none;margin:0 0 16px;padding:0}
nav a{display:block;padding:8px;border-radius:6px;text-decoration:none}
nav a:hover{background:var(--soft)}
article,section.block{margin-bottom:16px;padding:20px;border:1px solid var(--line);border-radius:8px}
dl{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:8px 16px;margin-top:12px;padding:12px;background:var(--soft);border-radius:6px}
dt{font-size:12px;color:var(--muted)}
dd{margin:0;font-weight:600}
.sev-Critical,.sev-High{color:var(--bad)}
.sev-Medium{color:var(--warn)}
mark{background:none;color:inherit;font-weight:700}
fieldset{margin:20px 0 0;padding:12px;border:1px solid var(--line);border-radius:6px}
label{display:inline-flex;align-items:center;gap:6px;min-height:44px;margin-right:16px}
"""

JS = """
const reply = () => {
  document.getElementById('reply').textContent = [...document.querySelectorAll('article[data-ref]')].map((a) => {
    const pick = a.querySelector('input:checked');
    return a.dataset.ref + '  fix ' + (pick ? pick.value : 'undecided');
  }).join('\\n');
};
document.addEventListener('change', reply);
reply();
"""


def as_list(value):
    """A record's list field: a single value is one item, never split into characters."""
    if value is None or value == "" or value == []:
        return []
    return value if isinstance(value, list) else [value]


def load(paths, *, accounting=None):
    """Return findings, declared gaps and whether every input is a final report.

    Keep per-report totals separate. Retained findings may still be contested.
    """
    findings, gaps, final = [], [], True
    for path in paths:
        record = json.loads(Path(path).read_text(encoding="utf-8"))
        if not isinstance(record, dict):
            raise ValueError(f"{path}: not a JSON object")
        final = final and "retained_findings" in record
        items = record.get("retained_findings", record.get("findings"))
        if not isinstance(items, list):
            raise ValueError(f"{path}: no retained_findings or findings list")
        for item in items:
            if not isinstance(item, dict):
                raise ValueError(f"{path}: a finding is not an object")
            findings.append({"reviewer": record.get("reviewer"), **item})
        declared = list(as_list(record.get("gaps")))
        incomplete = []
        for member in as_list(record.get("member_results")):
            if isinstance(member, dict):
                if member.get("status") != "delivered" or member.get("coverage") != "complete":
                    incomplete.append(member.get("specialist_id") or "unknown")
                for gap in as_list(member.get("gaps")):
                    if gap not in declared:
                        declared.append(gap)
        gaps.extend(declared)
        for dimension in as_list(record.get("degraded_dimensions")):
            gaps.append({"degraded dimension": dimension})
        if accounting is not None:
            data = {key: record[key] for key in ("reviewer", "coverage", "knowledge_coverage", "partial", "status")
                    if key in record and record[key] is not None}
            if incomplete:
                data["incomplete members"] = incomplete
            if "filtered_findings" in record:
                filtered = record["filtered_findings"]
                data["filtered by verification"] = len(filtered) if isinstance(filtered, list) else filtered
            if data:
                accounting.append(data)
    return findings, gaps, final


def text(value):
    """A field as escaped text: `unknown` when absent, JSON when it is not a string."""
    if value is None or value == "":
        return "unknown"
    return escape(value if isinstance(value, str) else json.dumps(value, ensure_ascii=False))


def rank(finding):
    severity = finding.get("severity")
    order = SEVERITIES.index(severity) if severity in SEVERITIES else len(SEVERITIES)
    line = finding.get("line")
    return order, str(finding.get("file")), line if isinstance(line, int) else 0


NOT_SHOWN = f"Not shown: {secret_mask.UNAVAILABLE}"


def without(item, secrets):
    """`item` with each of `secrets` masked wherever one of its texts, or a field's name, holds it, longest first."""
    if isinstance(item, str):
        for secret in secrets:
            item = item.replace(secret, "*" * len(secret))
        return item
    if isinstance(item, list):
        return [without(part, secrets) for part in item]
    if isinstance(item, dict):
        return {without(name, secrets): without(part, secrets) for name, part in item.items()}
    return item


def checked_records(findings, gaps, quoted=()):
    """The findings and gaps as the page shows them: every text of the records with the secrets the secret check finds
    masked, in one scan for the page (`secret_mask.tool_result`, as the MCP server checks a result). A rule that reads a
    file for its name (a `.env`'s named settings) finds a secret only there, so each secret the check of a cited file
    found (`quoted`) is masked first wherever a record quotes it. When the check cannot read them, each text is `Not
    shown`, and so are the fields the page has no place for, whose names are texts too."""
    secrets = sorted(quoted, key=len, reverse=True)
    result = secret_mask.tool_result({"findings": without(findings, secrets), "gaps": without(gaps, secrets)})
    if "findings" in result:
        return result["findings"], result["gaps"]
    return ([{name: value if (name == "severity" and value in SEVERITIES) or not isinstance(value, (str, list, dict))
              else NOT_SHOWN for name, value in finding.items() if name in SHOWN} for finding in findings],
            [NOT_SHOWN for _ in gaps])


def source_lines(root, finding, read_lines):
    """The cited line and its neighbours as escaped HTML, or the reason the scan failed. The file is checked under the
    name it is cited by and under the name of the file it is (a link, `.env` to `settings.conf`, or the reverse), so the
    rules a file's name brings apply whichever of the two that name is."""
    file, line = finding.get("file"), finding.get("line")
    if root is None or not isinstance(file, str) or not isinstance(line, int):
        return None
    path = (root / file).resolve()
    if not path.is_relative_to(root.resolve()) or not path.is_file():
        return None
    lines = read_lines(path, posixpath.normpath(file.replace("\\", "/")))
    if isinstance(lines, str):
        return escape(f"Not shown: {lines}")
    rows = []
    for number in range(max(1, line - CONTEXT_LINES), min(len(lines), line + CONTEXT_LINES) + 1):
        row = f"{number:>4}  {escape(lines[number - 1])}"
        rows.append(f"<mark>{row}</mark>" if number == line else row)
    return "\n".join(rows) or None


def section(title, body):
    return f"<h3>{title}</h3>{body}"


def details(item):
    """Render a checked record as readable fields, including the scope, reason and remedy when present."""
    if not isinstance(item, dict) or not item:
        return text(item)
    return "<dl>" + "".join(f"<div><dt>{text(key)}</dt><dd>{text(value)}</dd></div>"
                           for key, value in item.items()) + "</dl>"


def article(ref, anchor, finding, excerpt):
    severity = text(finding.get("severity"))
    place = f"{text(finding.get('file'))}:{text(finding.get('line'))}"
    facts = [("Severity", f'<span class="sev-{severity}">{severity}</span>'),
             ("Confidence", text(finding.get("confidence"))),
             ("Evidence class", text(finding.get("evidence_class"))),
             ("Premise provenance", text(finding.get("premise_provenance"))),
             ("Reviewer", text(finding.get("reviewer")))]
    if "introduced_by_candidate" in finding:
        facts.append(("Introduced by the change", text(finding["introduced_by_candidate"])))
    parts = [f'<article id="{anchor}" data-ref="{ref}  {place}">',
             f"<h2>{ref} · {text(finding.get('title') or finding.get('premise'))}</h2>",
             f"<p><code>{place}</code></p>",
             "<dl>" + "".join(f"<div><dt>{name}</dt><dd>{value}</dd></div>" for name, value in facts) + "</dl>",
             section("In plain words, with an example", f"<p>{text(finding.get('example'))}</p>"),
             section("Premise", f"<p>{text(finding.get('premise'))}</p>"),
             section("Trigger", f"<p>{text(finding.get('trigger'))}</p>"),
             section("Evidence", f"<pre>{text(finding.get('evidence'))}</pre>")]
    if excerpt:
        parts.append(section("Source", f"<pre>{excerpt}</pre>"))
    checked = finding.get("counterevidence_checked")
    if isinstance(checked, list) and checked:
        parts.append(section("Counterevidence checked", "<ul>" + "".join(f"<li>{text(item)}</li>" for item in checked) + "</ul>"))
    others = {name: value for name, value in finding.items() if name not in SHOWN}
    if others:
        parts.append(section("Other fields", "<ul>" + "".join(
            f"<li><code>{escape(name)}</code>: {text(value)}</li>" for name, value in others.items()) + "</ul>"))
    parts.append(f"<fieldset><legend>Fix</legend><p>{text(finding.get('fix'))}</p>"
                 f'<label><input type="radio" name="{anchor}" value="accepted"> Accept</label>'
                 f'<label><input type="radio" name="{anchor}" value="rejected"> Reject</label></fieldset>')
    parts.append("</article>")
    return "".join(parts)


def render(findings, gaps, title="Review findings", root=None, verified=True, accounting=()):
    """The whole page for these findings, ordered by severity, file and line; unverified ones say so."""
    quoted = set()  # the secrets the cited files hold, masked wherever a record quotes them

    # Adjacent findings share one scan (including a failure) for this page alone.
    @functools.lru_cache(maxsize=1)
    def read_lines(path: Path, cited: str) -> list[str] | str:
        if secret_mask.key_store(path.read_bytes()):
            return "a PKCS#12 key store is withheld whole."
        source = path.read_text(encoding="utf-8", errors="replace")
        real = path.relative_to(root.resolve()).as_posix()
        try:
            return secret_mask.masked(source, real, *{cited} - {real}, secrets=quoted)["text"].splitlines()
        except Gap as gap:
            return gap.cause

    order = sorted(range(len(findings)), key=lambda index: rank(findings[index]))
    excerpts = {index: source_lines(root, findings[index], read_lines) for index in order}
    shown, checked = checked_records(findings, [*gaps, *accounting], quoted)
    gaps, accounting = checked[:len(gaps)], checked[len(gaps):]
    ordered = [shown[index] for index in order]
    width = max(2, len(str(len(ordered))))
    # The page shows the checked record; the cited lines are read from the file the record names.
    entries = [(f"F-{number:0{width}}", f"f-{number:0{width}}", shown[index], excerpts[index])
               for number, index in enumerate(order, 1)]
    counts = [f"{sum(1 for f in ordered if f.get('severity') == name)} {name}" for name in SEVERITIES
              if any(f.get("severity") == name for f in ordered)]
    by_finding = "".join(
        f'<li><a href="#{anchor}"><b class="sev-{text(f.get("severity"))}">{ref} · {text(f.get("severity"))}</b><br>'
        f'{text(f.get("title") or f.get("premise"))}<br><code>{text(f.get("file"))}:{text(f.get("line"))}</code></a></li>'
        for ref, anchor, f, _ in entries)
    files = {}
    for ref, anchor, finding, _ in entries:
        files.setdefault(text(finding.get("file")), []).append(f'<a href="#{anchor}">{ref}</a>')
    by_file = "".join(f"<li><code>{file}</code>{''.join(links)}</li>" for file, links in sorted(files.items()))
    totals = "".join(f"<li>{details(item)}</li>" for item in accounting)
    accounting_section = (f'<section class="block" id="coverage"><h2>Coverage and verification</h2>'
                          f'<ul>{totals}</ul></section>') if totals else ""
    gap_items = "".join(f"<li>{details(gap)}</li>" for gap in gaps) or "<li>none declared</li>"
    summary = f"{len(ordered)} findings" + (f" ({', '.join(counts)})" if counts else "") + f" · {len(gaps)} gaps"
    if any(isinstance(item, dict) and item.get("impact") == "required" for item in gaps):
        summary += " · required checks remain open"
    if not verified:
        summary += " · before verification: some may be filtered in the final report"
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width, initial-scale=1"><title>{escape(title)}</title>'
            f"<style>{CSS}</style></head><body>"
            f'<header><h1>{escape(title)}</h1><p class="muted">{summary}</p></header><div class="layout">'
            f'<nav aria-label="Index"><h3>Findings</h3><ol>{by_finding}</ol><h3>By file</h3><ul>{by_file}</ul>'
            f'<ul><li><a href="#gaps">Coverage gaps</a></li><li><a href="#reply-block">Reply for the agent</a></li></ul></nav>'
            f"<main>{''.join(article(ref, anchor, finding, excerpt) for ref, anchor, finding, excerpt in entries)}"
            f'{accounting_section}<section class="block" id="gaps"><h2>Coverage gaps</h2><ul>{gap_items}</ul></section>'
            f'<section class="block" id="reply-block"><h2>Reply for the agent</h2>'
            f'<p class="muted">Paste this block into the session.</p><pre id="reply"></pre></section>'
            f"</main></div><script>{JS}</script></body></html>\n")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    commands = parser.add_subparsers(dest="command", required=True)
    command = commands.add_parser("render")
    command.add_argument("results", nargs="+")
    command.add_argument("--out", required=True)
    command.add_argument("--root")
    command.add_argument("--title", default="Review findings")
    args = parser.parse_args(argv)
    try:
        accounting = []
        findings, gaps, final = load(args.results, accounting=accounting)
    except (OSError, ValueError) as error:
        print(f"review_html: {error}", file=sys.stderr)
        return 1
    page = render(findings, gaps, args.title, Path(args.root) if args.root else None, verified=final, accounting=accounting)
    Path(args.out).write_text(page, encoding="utf-8")
    print(json.dumps({"output_path": args.out, "findings": len(findings), "gaps": len(gaps)}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
