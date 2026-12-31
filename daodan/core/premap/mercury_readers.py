"""Mercury's offline CI and Yarn readers for Kiri. Keep the tools outside the project tree."""
from urllib.parse import urlsplit

from daodan.core.analysis_services import quoted
from daodan.core.preparation import T

HOME = f"{T}/mercury"
ENV = {"DAODAN_MERCURY": HOME}

WORKFLOWS = ".github/workflows"  # where GitHub reads a repository's workflows
# Forgejo Actions and Gitea Actions run the same workflow language with a runner built on `act`, each from its own
# folder (Forgejo's ListWorkflows and Gitea's: `modules/actions/workflows.go`). Each forge runs the first folder it
# finds, `.github/workflows` last. The checkout does not say which forge runs it, so Daodan reads them all.
WORKFLOW_FOLDERS = (WORKFLOWS, ".forgejo/workflows", ".gitea/workflows")
GITLAB = ".gitlab-ci.yml"  # where GitLab reads a project's pipeline, unless the project's settings name another
SOURCEHUT = ".build.yml"  # where SourceHut Builds reads a root manifest (man.sr.ht/builds.sr.ht)
SOURCEHUT_DIR = ".builds"  # where SourceHut Builds reads up to four `*.yml` / `*.yaml` manifests
# Mercury pins yaml, @actions/expressions and @yarnpkg/parsers in the archive Daodan ships.
# GitHub's own parser, @actions/workflow-parser 0.3.61, was measured against it (https://github.com/acaprino/daodan/tree/3e5513e9/benchmarks/ci-workflows, T3.B.4):
# it reads every valid workflow and gives the schema's errors, but its converted model drops each step's
# `working-directory` and `shell` and the `defaults` they come from, and rewrites a line with `${{ }}` as
# `format(...)`: what this reader takes of a step. So the workflows stay on this library, with the rules here.
YAML = '"$DAODAN_MERCURY/node_modules/yaml/bin.mjs"'
# The library's visitor (its CLI's `--visit`) that prints GitLab's `!reference [path]`, a tag the library does
# not know and would print as the path itself, as `{"!reference": [path]}`, which the reader resolves.
REFERENCE = ('export default { Seq(_, node) { if (node.tag !== "!reference") return;'
             ' const Scalar = node.items[0]?.constructor;'
             ' if (Scalar) return new Scalar({ "!reference": node.toJSON() }); } };')
VISITOR = "/tmp/daodan-reference.mjs"
# Each workflow of the copy, then its document as JSON, or `null` and the library's message on stderr.
EACH = (f"cat > {VISITOR} <<'EOF'\n{REFERENCE}\nEOF\n"
        f'for f in {" ".join(f"{folder}/*.yml {folder}/*.yaml" for folder in WORKFLOW_FOLDERS)} '
        f'{GITLAB} {SOURCEHUT} {SOURCEHUT_DIR}/*.yml {SOURCEHUT_DIR}/*.yaml;'
        ' do [ -f "$f" ] && [ ! -L "$f" ] || continue; '
        # neither the file's folder nor the dot folder that holds it is a link (`.forgejo/workflows`, `.forgejo`)
        'd="${f%/*}"; [ ! -L "$d" ] && [ ! -L "${d%/*}" ] || continue; echo "$f"; '
        f'{{ node {YAML} --json --single --strict --merge --visit {VISITOR} < "$f" > /tmp/daodan-workflow.json && '
        f'case "$f" in "{GITLAB}"|"{SOURCEHUT}"|{SOURCEHUT_DIR}/*) cat /tmp/daodan-workflow.json;; '
        '*) node "$DAODAN_MERCURY/workflow_linux.mjs" < /tmp/daodan-workflow.json;; esac; } 2> /tmp/daodan-yaml.err'
        ' || { echo null; sed "s|^|$f: |" /tmp/daodan-yaml.err >&2; }; done')
# Mercury ships Yarn's lockfile parser. Each lock returns one object, with
# JSON per lock: the folder descriptors and, by package, the origins of Yarn Classic's resolved and Berry's resolution
# URLs. null for a lock Yarn cannot read, and the others are still read. Berry (`berry`) writes the address of a package
# only where it is not its registry's usual one: its other packages come from the registry of `.yarnrc.yml`.
# Yarn's structUtils is not in the image. Compare the protocol in each parsed descriptor with the folder protocols.
YARN_PARSERS = "3.1.0"
YARN_SCRIPT = "/tmp/daodan-yarn-locks.cjs"
YARN_READ = ("const [dir, ...locks] = process.argv.slice(2); const fs = require('fs');\n"
             "const version = require(dir + '/package.json').version;\n"
             f"if (version !== '{YARN_PARSERS}') {{ console.error(`@yarnpkg/parsers ${{version}}, not {YARN_PARSERS}`);"
             " process.exit(2); }\n"
             "const { parseSyml } = require(dir); const out = {};\n"
             "const range = d => d.slice(d.indexOf('@', 1) + 1), name = d => d.slice(0, d.indexOf('@', 1));\n"
             "for (const lock of locks) try {\n"
             "  const entries = parseSyml(fs.readFileSync(lock, 'utf8'));\n"
             "  const descriptors = Object.keys(entries).flatMap(key => key.split(', '))"
             ".filter(d => ['file:', 'link:', 'portal:'].some(p => range(d).startsWith(p)));\n"
             "  const origins = new Map();\n"
             "  for (const [key, entry] of Object.entries(entries)) {\n"
             "    const said = entry?.resolved || (entry?.resolution && range(entry.resolution)) || '';\n"
             "    const value = new URLSearchParams(said.split('::')[1]).get('__archiveUrl') || said;\n"
             "    const url = URL.canParse(value) ? new URL(value) : // Git's user@host:path, also after git+ssh://\n"
             "      {protocol: 'ssh:', host: value.match(/^(?:[^@/]+:\\/\\/)?[^@/]+@([^:/]+):/)?.[1]};\n"
             "    const pair = [name(key), url.protocol + '//' + url.host];\n"
             "    if (url.host) origins.set(pair.join(' '), pair);\n"
             "  }\n"
             "  out[lock] = {descriptors, origins: [...origins.values()], ...(entries.__metadata && {berry: true})};\n"
             "} catch { out[lock] = null; }\n"
             "process.stdout.write(JSON.stringify(out));")
YARN_LOCKS = (f"cat > {YARN_SCRIPT} <<'EOF'\n{YARN_READ}\nEOF\n"
              f'node {YARN_SCRIPT} "$DAODAN_MERCURY/node_modules/@yarnpkg/parsers"'
              ' "$@"')
YARN_NAME = "daodan-yarn-locks"  # shell $0, followed by the inventory paths in "$@"


CANON = {"nodejs": "node", "golang": "go", "rustc": "rust", "cpython": "python", "jdk": "java", "jre": "java",
         "temurin": "java", "openjdk": "java", "node.js": "node", "gradle-wrapper": "gradle",
         "hashicorp/terraform": "terraform", "dotnet-sdk": "dotnet"}


def _tool(name) -> str:
    value = str(name or "").strip().lower()
    return CANON.get(value, value)


def _safe_include(value):
    """Strip URL credentials and mask secret-shaped text in GitLab `include` items before persisting in gaps."""
    if isinstance(value, str):
        try:
            parts = urlsplit(value)
        except ValueError:
            parts = None
        if parts and parts.scheme and parts.netloc:
            value = parts._replace(netloc=parts.netloc.rpartition("@")[2], query="", fragment="").geturl()
        return quoted(value)
    if isinstance(value, dict):
        return {str(k): _safe_include(v) for k, v in value.items()}
    if isinstance(value, list):
        return [_safe_include(v) for v in value]
    return value
