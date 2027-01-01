"""The first line of an error leaves a script of the entry points whole: its source checks it for secrets on the host, then
shortens it. A script that cut it would leave a part of a token that no rule reads, and the gap would show it.

The scripts run here with this machine's Node on stand-ins of the framework's packages, written below: no code of a project.
`next_routes.mjs` has its own test beside its own stand-ins (`tests/test_codebase_map_premap_nextjs.py`).
"""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest
from secret_formats import BY_NAME
from test_codebase_map_container_runner import entry_points, manifest_of, premap

from daodan.core import preparation

TOKEN = BY_NAME["github-classic-pat"].value("entry-scripts")
TOKENS = f" {TOKEN}" * 12  # a cut within 490 characters of either end of the message falls in a token, or between two
THROW = "throw new Error(process.env.SAID);"  # `SAID`: the message of the error
ANGULAR = {
    "package.json": '{"dependencies": {"@angular/core": "22.3.0"}}', "tsconfig.json": "{}",
    "a.component.ts": "import { Component } from '@angular/core';\n"
                      "@Component({selector: 'a', templateUrl: './a.html'})\nexport class A {}\n"
                      "@Component({selector: 'b', templateUrl: './b.html'})\nexport class B {}\n",
    "a.html": "throws\n", "b.html": '<b (click)="cart.add()"></b>\n',
    # an error that `parseTemplate` reports quotes only a part of the template when it is printed (`ParseError.toString`, from 14.3.0 to 22.3.0)
    "node_modules/@angular/compiler/index.js": """
      class ImplicitReceiver {}
      class PropertyRead { constructor(receiver, name) { this.receiver = receiver; this.name = name; } }
      exports.RecursiveAstVisitor = class { visit(call) { this.visitCall(call); } visitCall() {} };
      exports.TmplAstRecursiveVisitor = class {};
      exports.R3TargetBinder = class { bind() { return { getExpressionTarget() {} }; } };
      exports.tmplAstVisitAll = (visitor, events) => events.forEach((event) => visitor.visitBoundEvent(event));
      exports.parseTemplate = (text) => {
        if (text.includes('throws')) throw new Error(process.env.SAID);
        const add = { receiver: new PropertyRead(new PropertyRead(new ImplicitReceiver(), 'cart'), 'add') };
        return {
          errors: [{ msg: process.env.SAID, span: { start: 'b.html@0:3' }, toString() { return this.msg.slice(-100); } }],
          nodes: [{ sourceSpan: { start: { line: 0, col: 3, offset: 3 } }, handler: { ast: add, source: 'cart.add()' },
                    keySpan: { start: { offset: 4 }, end: { offset: 9 } } }],
        };
      };""",
    "node_modules/@angular/compiler-cli/index.js": THROW,
}
ASTRO = {
    "package.json": '{"dependencies": {"astro": "7.0.0"}}', "a.astro": "throws\n", "b.astro": "<p></p>\n",
    "node_modules/astro/package.json": '{"version": "7.0.0", "dependencies": {"@astrojs/compiler-rs": "1.0.0"}}',
    "node_modules/astro/astro-jsx.d.ts": "interface DOMAttributes { onclick?: string }",
    "node_modules/@astrojs/compiler-rs/package.json": '{"version": "1.0.0"}',
    "node_modules/@astrojs/compiler-rs/index.js": """exports.parse = (text) => {
      if (text.includes('throws')) throw new Error(process.env.SAID);
      return { ast: {}, diagnostics: [{ severity: 'error', text: process.env.SAID, labels: [{ line: 9 }] }] };
    };""",
}
NUXT = {"package.json": '{"dependencies": {"nuxt": "4.6.4"}}'}
CASES = {  # name -> the source, the project with its packages, how many times the message is printed, and the gaps and rows that quote it
    # `parseTemplate` throws, it reports an error, the type-checker does not load: a gap each, and the row of the call
    "angular": (entry_points.angular, ANGULAR, 3, 4),
    "angular, the program does not build": (entry_points.angular, {
        **ANGULAR, "node_modules/typescript/index.js": "exports.sys = {}; exports.readConfigFile = () => ({});",
        "node_modules/@angular/compiler-cli/index.js": """
          exports.readConfiguration = () => ({ rootNames: ['a.component.ts'], options: {} });
          exports.createCompilerHost = () => ({});
          exports.createProgram = () => { throw new Error(process.env.SAID); };""",
    }, 3, 3),  # the third is the row alone
    "angular, the compiler does not load": (entry_points.angular, {**ANGULAR, "node_modules/@angular/compiler/index.js": THROW}, 2, 1),
    "astro": (entry_points.astro, ASTRO, 2, 2),
    "astro, the compiler does not load": (entry_points.astro, {**ASTRO, "node_modules/@astrojs/compiler-rs/index.js": THROW}, 1, 1),
    "nuxt": (entry_points.nuxt, {**NUXT, "node_modules/@nuxt/kit/index.js":
        f"exports.loadNuxt = async () => {{ {THROW} }}; exports.buildNuxt = async () => {{}};"}, 1, 1),
    "nuxt, the build fails": (entry_points.nuxt, {**NUXT, "node_modules/@nuxt/kit/index.js":
        f"exports.loadNuxt = async () => ({{ hook() {{}} }}); exports.buildNuxt = async () => {{ {THROW} }};"}, 1, 1),
}


@pytest.mark.skipif(not shutil.which("node"), reason="needs node")
@pytest.mark.parametrize("at", (0, 20))  # what falls between two tokens in one falls in a token in the other
@pytest.mark.parametrize("case", CASES)
def test_a_secret_in_an_error_is_masked_wherever_a_cut_would_fall(tmp_path, monkeypatch, case, at):
    source, files, printed, kept = CASES[case]
    said, answers = f"refused {'x' * at}{TOKENS} {'y' * 900}{TOKENS}", []
    monkeypatch.setenv("SAID", said)
    project, manifest = manifest_of(tmp_path, files)
    [script] = Path(source.__file__).parent.glob(f"{source.NAME}_*.mjs")

    def run(commands):
        for command in commands:
            argv, answer = command["argv"], {"root": "/work", "returncode": 1, "stdout": "", "stderr": ""}
            for name, text in command.get("inputs", {}).items():
                (tmp_path / name).write_text(text, encoding="utf-8")
            if source.SCRIPT in argv:  # the others are the framework's own
                given = [arg.replace(preparation.IN, str(tmp_path)) for arg in argv[argv.index(source.SCRIPT) + 1:]]
                done = subprocess.run([shutil.which("node"), str(script), *given], cwd=project, capture_output=True, encoding="utf-8", timeout=60)
                answer.update(returncode=done.returncode, stdout=done.stdout, stderr=done.stderr)
            answers.append(answer)
        return answers

    premap.write(manifest)
    record = entry_points.write(manifest, sources=(source,), runner=run)
    assert "".join(answer["stdout"] + answer["stderr"] for answer in answers).count(said) == printed  # the script cut nothing
    assert sum("*" * len(TOKEN) in json.dumps(item) for item in (*record["gaps"], *record.get("framework_entries", ()))) == kept
    record = json.dumps(record)
    assert TOKEN[:4] not in record and TOKEN[-4:] not in record  # no part of a token
    assert "y" * 900 not in record  # the host shortens what it keeps
