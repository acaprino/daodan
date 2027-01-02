#!/usr/bin/env python3
# /// script
# requires-python = ">=3.12"
# ///
"""Write the tree of the pipeline: for each step, what runs, when, with which tool at which version, where, and what it
gives. A development tool: it reads the code's own declarations and runs nothing of a project.

What is declared is read from the code (`declared`): the sources of the pre-map and of the entry points (`premap.SOURCES`,
`entry_points.SOURCES`), the analyzers
(`indexers.analyzers`), the observers (`dynamic.observers`), the languages and their rules (`daodan.formats`) and the
pins of the tools. What each one is for is a line of Italian written here, by its name.
`check` says what the two disagree on: a source with no line, a line whose source is gone, a file a line names that is
not there, and a page's data that is not what `build` writes. The page is `viewer/pipeline/` (Sigrid's `Steps` and `ItemList`),
built by the Viewer workflow into `docs/pipeline/`.

Today's order is the code's; the plan's is `docs/specs/pipeline-contract.md` («The nine steps»). The tie
between a language and its build tools, and between a framework and its languages, is this file's own (`CHOICES`).

    python pipeline_tree.py build
    python pipeline_tree.py check
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from daodan.core import languages

SCRIPT_DIR = Path(__file__).resolve().parent

OUT = SCRIPT_DIR.parents[1] / "viewer" / "pipeline" / "data.ts"
HEAD = ("// Written by daodan/core/pipeline_tree.py from the code's declarations: not edited by hand. `python pipeline_tree.py build`\n"
        "// writes it again, and `check` (tests/test_codebase_map_pipeline_tree.py) fails when it is behind.\n"
        "import type { Data } from './tree.ts';\n\n// The steps alone, which the app imports by their `id`: the bundle leaves `DATA` out.\n"
        "export const STEPS: Data['steps'] = ")


def _is_release(value: str) -> bool:
    """A source's VERSION that is a tool's release, not `daodan/premap/v3`."""
    parts = value.removeprefix("v").split(".")
    return len(parts) > 1 and all(part.isascii() and part.isdigit() for part in parts)


def declared() -> dict:
    """What the code declares: sources, analyzers, observers, languages, and the version of each tool by the name of its row."""
    from daodan.core import container
    from daodan.core import dynamic
    from daodan.core import engine_tools
    from daodan.core import entry_points
    from daodan.core import analyzer_strategy
    from daodan.core import premap
    from daodan.core import preparation
    from daodan.core import registry_build
    from daodan.core import secret_mask
    from daodan.core import stack_analyser
    from daodan.core.dynamic import app as dynamic_app, callgrind
    from daodan.core.indexers import components, python as scip_python, runtime
    from daodan.formats import catalog as format_catalog, detection as detect, register as file_formats
    sources = (*premap.SOURCES, *entry_points.SOURCES)
    reader_paths = set(registry_build.READERS.values())
    gated = sorted(
        {name for names in premap.BUILD_TOOLS.values() for name in names}
        | {source.NAME for source in entry_points.SOURCES if entry_points._reader(source) in reader_paths}
    )
    versions = {source.NAME: str(source.VERSION) for source in sources if _is_release(str(source.VERSION))}
    analyzers = []
    for strategy in analyzer_strategy.strategies():
        d = strategy.descriptor
        analyzers.append({"module": d.indexer, "name": d.name, "languages": list(d.emits_languages),
                          "container": d.needs_container})
        version = d.release or strategy.version()
        if version:
            versions[d.name] = str(version)
    observers = [{"module": observer.__name__.rsplit(".", 1)[-1], "name": observer.NAME, "languages": list(observer.LANGUAGES)}
                 for observer in dynamic.observers()]
    for observer in observers:
        if "callgrind" in observer["name"]:
            versions[observer["name"]] = "Valgrind " + callgrind.VALGRIND_VERSION
    readers = {language: f"languages/{module}.py" for language, module in READERS.items()}
    read = [{"id": language, "extensions": [e for e, l in file_formats.SOURCES.items() if l == language], "reader_module": readers[language]}
            for language in languages.SUPPORTED_LANGUAGES if language in readers]
    mise = next((part for part in preparation.MISE[0].split("/") if part.startswith("v") and _is_release(part)), None)
    versions.update({"Mercury": stack_analyser.VERSION, "buchi di Python": "Pyright " + scip_python.PYRIGHT,
                     "componenti": "Volar " + components.PIN.rsplit("@", 1)[1], "esplorazione": "Playwright " + dynamic_app.PLAYWRIGHT,
                     "mascheratura dei segreti": secret_mask.VERSION, "ambienti Python": engine_tools.UV_VERSION,
                     "Node di Daodan": runtime.NODE_VERSION, "motore di container": "Kiri " + container.KIRI_VERSION,
                     **({"toolchain del progetto": mise} if mise else {})})
    return {"sources": [source.NAME for source in sources], "gated": gated, "analyzers": analyzers, "observers": observers,
            "formats_source": f"GitHub Linguist {format_catalog.VERSION}",
            "languages": read, "supported": list(languages.SUPPORTED_LANGUAGES),
            "rules": sorted({rule.id for group in detect.RULES.values() for rule in group}), "versions": versions}


READERS = {name: entry[0] for name, entry in languages.READERS.items()}


def tree(decl: dict) -> dict:
    """The data of the page: the rows (one per thing a step uses), the steps in the two orders, and the choices."""
    JS, NPM = ["javascript", "typescript"], ["javascript", "typescript", "vue", "svelte", "astro"]
    rows = []
    def row(today, plan, name, file, kind, where, tool, does, langs=(), fam=(), fw=(), all=False, status=None, declared=None):
        rows.append({"today": today, "plan": plan, "name": name, "file": file, "kind": kind, "where": where, "tool": tool,
                     "does": does, "langs": list(langs), "fam": list(fam), "fw": list(fw), "all": all, "status": status, "declared": declared})

    # 1 elenco dei file
    n_langs = len(decl["supported"])
    n_exts = sum(len(item["extensions"]) for item in decl["languages"])
    row("s1", "p1", "perimetro", "tree_scope.py", "regola", "host", "Git: git ls-files --others --ignored", "Decide dove non entrare: ciò che Git ignora, cartelle con il punto, dipendenze e build, link.", all=True)
    row("s1", "p1", "Registro di raccolta", "formats/data/file-criteria.json", "regola", "host", "Registro di daodan.formats, scritto da daodan formats criteria",
        "Dice quali file elencare e chi ne ha bisogno: ogni criterio una volta sola, chiesto dai moduli di Daodan e da Mercury.", all=True)
    row("s1", "p1", "Daodan Formats", "formats/data/file-formats.json + formats/data/linguist-catalog.json",
        "strumento", "host", "Registro e regole di daodan.formats",
        f"Riconosce il formato e il linguaggio dei file ({n_langs} linguaggi, {n_exts} estensioni). "
        f"Il registro integra dati statici estratti da {decl['formats_source']}.", all=True)
    row("s1", "p1", "ts.xml-document", "formats/data/language-rules.toml", "regola", "host", "Confronto letterale sul testo (daodan.formats)", "Un .ts che inizia come XML è una traduzione Qt, non TypeScript: non si legge.", langs=["typescript"])
    row("s1", "p1", "sql.oracle-words", "formats/data/language-rules.toml", "regola", "host", "Confronto letterale sul testo (daodan.formats)", "Un .sql con parole solo di Oracle è PL/SQL.", langs=["sql", "plsql"])
    row("s1", "p1", "sql.anchored-type", "formats/rules/sql_rowtype.py", "regola", "host", "Classe con un'espressione regolare (daodan.formats)", "%TYPE e %ROWTYPE dopo un nome: PL/SQL.", langs=["sql", "plsql"])
    row("s1", "p1", "h.syntax-tree", "formats/rules/header.py", "regola", "host", "Albero sintattico C/C++ (tree-sitter); regex per Objective-C (daodan.formats)", "Un .h è C, C++ oppure Objective-C (che non si legge).", langs=["c", "cpp"])

    # 2 lettura del codice
    READ = {"python": ("ast della libreria standard di Python", "Classi, funzioni, import e chiamate."),
            "java": ("tree-sitter, grammatica Java", "Classi, metodi, import e chiamate."),
            "javascript": ("tree-sitter, grammatica JavaScript", "Funzioni, classi, import e chiamate; anche JSX."),
            "typescript": ("tree-sitter, grammatiche TypeScript e TSX", "Come JavaScript, più interfacce, enum e alias di tipo."),
            "sql": ("Lettore SQL nostro (deroga 27 nov 2026: tree-sitter e sqlglot valutati)", "Tabelle, viste e i riferimenti fra loro."),
            "plsql": ("Lettore PL/SQL nostro", "Package, body, cursori, eccezioni."),
            "rust": ("tree-sitter, grammatica Rust", "Funzioni, impl, trait, use e chiamate."),
            "go": ("tree-sitter, grammatica Go", "Funzioni, metodi come Receiver.Method, import e chiamate."),
            "css": ("Lettore dei fogli di stile nostro (CSS, SCSS, LESS)", "Un simbolo per ogni regola."),
            "kotlin": ("tree-sitter, grammatica Kotlin", "Classi, funzioni, import e chiamate."),
            "csharp": ("tree-sitter, grammatica C#", "Classi, metodi, using e chiamate."),
            "vue": ("Blocco <script> ai lettori JS/TS; template con la grammatica Vue di tree-sitter", "Script e template del componente."),
            "svelte": ("Blocco <script> ai lettori JS/TS; template con la grammatica Svelte di tree-sitter", "Script e template del componente."),
            "astro": ("Frontmatter ai lettori JS/TS", "Script del file .astro."),
            "markup": ("Lettore dei blocchi <style>", "Le regole di stile dentro HTML e template."),
            "c": ("tree-sitter, grammatica C", "Funzioni, struct, include e chiamate."),
            "cpp": ("tree-sitter, grammatica C++", "Classi, funzioni, namespace, include e chiamate.")}
    for lang in decl["languages"]:
        tool, does = READ.get(lang["id"], ("", ""))
        row("s2", "p2", f"lettore {lang['id']}", lang["reader_module"], "lettore", "host", tool, does + " Estensioni: " + " ".join(lang["extensions"]), langs=[lang["id"]])
    row("s2", "p2", "Python più nuovo", "languages/python_newer.py", "lettore", "host", "L'interprete che uv dà per la versione che il progetto dichiara", "Rilegge un file che il Python di Daodan rifiuta, senza pacchetti e fuori dal progetto.", langs=["python"])
    row("s2", "p2", "collegamenti lessicali", "resolution.py", "regola", "host", "Codice nostro", "Lega una chiamata solo quando il nome ha un unico candidato. Nessun tipo inferito.", all=True)

    # 3 tecnologie (recognize_stack)
    row("s3", "p3", "Mercury", "stack_analyser.py, stack_recognition.py", "strumento", "host", "Mercury con il Node di Daodan", "Riconosce le tecnologie e distingue le dipendenze dichiarate dalle versioni selezionate nei lockfile, anche con i lettori di OSV-SCALIBR. Non esegue il progetto.", all=True)

    # 4 moduli (find_modules)
    row("s4", "p4", "dipendenze dello stack", "premap/stack_packages.py", "dato", "host", "Risultato del passo 3", "Unisce alle altre fonti le dichiarazioni e le versioni dei lockfile già raccolte, con file, vincoli, gruppi e condizioni.", all=True, declared="stack-analyser")
    row("s4", "p4", "lettori dei manifest", "build_units.py, module_derive.py, premap/module_graph.py", "lettore", "host", "Parser dei formati, Tree-sitter, packaging e poetry-core", "Una lettura dei manifest conserva vincoli, gruppi e posizioni. Le unità npm, Cargo, Go, Maven e .NET richiedono il modello nel container. Se manca, resta la causa.", all=True, declared="modules.py")
    B = [("python-build", "python_build.py", "lettore", "host", "File di configurazione della build Python", "Le cartelle dei pacchetti e gli script di avvio che la build dichiara.", ["python"]),
         ("requirements", "requirements.py", "lettore", "host", "File requirements, letti come li legge pip", "I pacchetti dichiarati.", ["python"]),
         ("python-tests", "python_tests.py", "lettore", "host", "pyproject.toml, tox.ini, setup.cfg, Makefile", "Come si lanciano i test.", ["python"]),
         ("uv", "uv.py", "comando", "container", "uv, dal uv.lock, senza rifare il lock e offline", "Il modello del progetto Python e i pacchetti locali.", ["python"]),
         ("poetry", "poetry.py", "comando", "container", "Poetry: poetry show --format json", "Il grafo dei pacchetti dal poetry.lock, senza creare ambienti.", ["python"]),
         ("uv-pip", "uv_pip.py", "comando", "container", "uv: uv pip compile --universal", "Il grafo risolto dei file requirements.txt.", ["python"]),
         ("tox", "tox.py", "comando", "container", "tox: tox list e tox config -e ALL", "Ambienti di test dichiarati in tox.ini o pyproject.toml e comandi tox run.", ["python"]),
         ("npm-files", "npm_lock.py", "lettore", "host", "package.json e lockfile", "Come si installa il progetto.", ["npm"]),
         ("npm-tests", "npm_tests.py", "lettore", "host", "package.json", "Come si lanciano i test.", ["npm"]),
         ("npm-start", "npm_start.py", "lettore", "host", "package.json", "Come parte e come si costruisce un pacchetto (web, Electron, Tauri e bersagli dichiarati).", ["npm"]),
         ("npm", "npm.py", "comando", "container", "npm: npm query \":root, .workspace\"", "Pacchetti, membri del workspace e script come li vede npm.", ["npm"]),
         ("npm-installed", "npm_installed.py + premap/npm_installed.cjs", "comando", "container", "npm Arborist e npm-package-arg", "Legge le versioni installate in Kiri e verifica i tag sul registro npm pubblico.", ["npm"]),
         ("nx", "nx.py", "comando", "container", "Nx del workspace, nx show projects e nx show project", "I target dei progetti, compresi quelli inferiti dai plugin.", ["npm"]),
         ("lerna", "lerna.py", "comando", "container", "Lerna: lerna list --all --json e --graph", "Membri del workspace Lerna, dipendenze interne e nodi lerna run.", ["npm"]),
         ("turbo", "turbo.py", "comando", "container", "Turborepo: turbo run --dry=json", "Task dichiarati in turbo.json, dipendenze, build, avvii e test.", ["npm"]),
         ("tsc", "tsc.py", "comando", "container", "TypeScript: tsc --showConfig", "Ogni tsconfig come lo risolve il compilatore.", ["npm"]),
         ("angular-workspace", "angular_workspace.py", "comando", "container", "@angular-devkit/core del progetto: workspaces.readWorkspace", "Come parte e come si costruisce ogni progetto di un workspace Angular.", ["npm"]),
         ("jvm-files", "jvm_files.py", "lettore", "host", "File di Gradle e Maven", "Gli strumenti e le versioni che la build chiede.", ["jvm"]),
         ("gradle", "gradle.py", "comando", "container", "Gradle, con un init script mentre configura la build", "Il modello dei progetti Gradle e i comandi di avvio.", ["jvm"]),
         ("maven", "maven.py", "comando", "container", "Maven: help:effective-pom", "Il reactor, i moduli e i comandi di avvio.", ["jvm"]),
         ("ant", "ant.py", "comando", "container", "Ant: ProjectHelper e Project.getTargets()", "I target dichiarati, i loro import e le dipendenze.", ["jvm"]),
         ("sbt", "sbt.py", "comando", "container", "sbt: show thisProject", "I progetti della build sbt.", ["jvm"]),
         ("clojure", "clojure.py", "comando", "container", "Clojure CLI con tools.deps", "Gli alias eseguibili espliciti da deps.edn, con la cartella del modulo.", ["jvm"]),
         ("go", "go.py", "comando", "container", "Il comando go", "Il modello e gli avvii di ogni modulo Go, anche annidato.", ["go"]),
         ("cargo", "cargo.py", "comando", "container", "Cargo: cargo metadata", "Crate, workspace, grafo dei pacchetti, build e avvii.", ["cargo"]),
         ("nextest", "nextest.py", "lettore", "host", ".config/nextest.toml di cargo-nextest", "I profili dei test che il progetto dichiara. Da soli non sono una suite.", ["cargo"]),
         ("dotnet", "dotnet.py", "comando", "container", "MSBuild: dotnet msbuild -getProperty -getItem", "Ogni progetto .NET e i suoi avvii come li valuta MSBuild.", ["dotnet"]),
         ("project-files", "project_files.py", "lettore", "host", "Package.swift, .csproj, Directory.Build.props", "La versione del linguaggio dichiarata.", ["dotnet"]),
         ("cmake", "cmake.py", "comando", "container", "CMake: file API codemodel-v2 dopo il configure", "I target e i comandi di compilazione.", ["native"]),
         ("meson", "meson.py", "comando", "container", "Meson: meson introspect", "Target e informazioni del progetto.", ["native"]),
         ("bazel", "bazel.py", "comando", "container", "Bazel: bazel query, bazel mod graph", "Il modello della build.", ["native"]),
         ("make", "make.py", "comando", "container", "GNU Make: make -pn", "Il database delle regole e i target invocabili.", ["native"]),
         ("zig", "zig.py", "comando", "container", "Zig: zig build --list-steps", "I target invocabili dichiarati da ogni build.zig, con le descrizioni del compilatore.", ["native"]),
         ("just", "task_commands.py", "comando", "container", "Just: just --dump --dump-format json", "Le ricette e i moduli di Just.", ["native"]),
         ("mise", "task_commands.py", "comando", "container", "Mise: mise tasks ls --json", "I task di Mise con il file che li dichiara.", ["native"]),
         ("task", "task_commands.py", "comando", "container", "Task: task --list-all --json", "I task di Taskfile con la riga di origine.", ["native"]),
         ("autotools", "autotools.py", "lettore", "host", "configure.ac e Makefile.am", "La build Autotools, letta come file.", ["native"]),
         ("autotools-model", "autotools.py", "comando", "container", "Autotools: autoconf --trace, autoreconf, configure e make -pnk", "Il modello della build Autotools, i target Make e i comandi di test/build.", ["native"]),
         ("vcpkg", "vcpkg.py", "lettore", "host", "vcpkg.json", "I pacchetti C/C++ dichiarati nel manifest vcpkg.", ["native"]),
         ("compose", "compose.py", "comando", "container", "Docker Compose: docker compose config", "Servizi, profili e avvii. Se manca il modello completo, l'elenco dei servizi conserva i candidati.", ["docker"]),
         ("profiles", "profiles.py", "comando", "container", "Skaffold, Kustomize e Helm (render/build/template)", "I profili di avvio e distribuzione e la loro configurazione dagli strumenti ufficiali.", ["docker"]),
         ("profiles-files", "profiles.py", "lettore", "host", "Manifest Kubernetes ConfigMap multi-cartella (PyYAML)", "I profili da ConfigMap divergenti tra cartelle e le lacune per meccanismi non supportati.", ["docker"]),
         ("buildkit", "dockerfile.py", "comando", "container", "Il frontend di BuildKit (e Compose per i contesti di build)", "Gli stadi, i contesti Compose e gli avvii di ogni Dockerfile.", ["docker"])]
    for name, file, kind, where, tool, does, fam in B:
        row("s4", "p4", name, "premap/" + file, kind, where, tool, does, fam=fam, declared=name)
    row("s4", "p4", "gitmodules", "premap/gitmodules.py", "lettore", "host", ".gitmodules", "I submodule Git dichiarati.", all=True, declared="gitmodules")
    row("s4", "p4", "documented-setup", "premap/documented_setup.py", "lettore", "host", "README in Markdown, con la grammatica di Bash", "Propone gli script locali che un README fa lanciare. Li sceglie la persona.", all=True, declared="documented-setup")
    row("s4", "p4", "composer-scripts", "premap/composer_scripts.py", "lettore", "host", "composer.json, con la grammatica JSON e di Bash", "Gli script utente, i test PHPUnit/Pest e gli avvii PHP, separati dagli hook di installazione.", all=True, declared="composer-scripts")
    row("s4", "p4", "procfile", "premap/procfile.py", "lettore", "host", "Procfile e Procfile.dev, con la grammatica di Bash", "L'avvio web e i processi dichiarati per Foreman, Honcho e Overmind.", all=True, declared="procfile")
    row("s4", "p4", "devcontainer", "premap/devcontainer.py", "lettore", "host", "devcontainer.json (JSON con commenti), con le grammatiche JavaScript e Bash", "I comandi del ciclo di vita di Dev Containers. Solo quelli che servono l'applicazione sono avvii.", all=True, declared="devcontainer")
    row("s4", "p4", "mercury-ci-files", "premap/mercury_ci_files.py", "lettore", "host", "Mercury", "Segnala le pipeline non lette e gli avvii di Compose negli script di test.", all=True, declared="mercury-ci-files")
    row("s4", "p4", "mercury-ci", "premap/mercury_ci.py", "comando", "container", "Mercury, YAML ed espressioni Actions", "Legge workflow, servizi, strumenti e passaggi di test.", all=True, declared="mercury-ci")
    row("s4", "p4", "mercury-yarn", "premap/mercury_yarn.py", "comando", "container", "Mercury, parser Yarn", "Controlla le origini e i percorsi locali dei pacchetti in yarn.lock.", all=True, declared="mercury-yarn")
    row("s4", "p4", "mercury-manifests", "premap/mercury_manifests.py", "lettore", "host", "Mercury", "Legge vincoli degli strumenti, immagini e dichiarazioni dai file inventariati.", all=True, declared="mercury-manifests")
    row("s4", "p4", "tecnologie per modulo", "technologies.py", "regola", "host", "Codice nostro", "Assegna a ogni modulo le tecnologie dichiarate nei suoi file, dopo i moduli.", all=True)

    # 5 chiamate (link_calls)
    A = {"scip-python": ("scip-python (Pyright sotto)", "Dove punta ogni chiamata Python."),
         "scip-typescript": ("scip-typescript (il compilatore TypeScript sotto)", "Dove punta ogni chiamata JS e TS, anche dentro Vue e Svelte."),
         "scip-java": ("scip-java, dentro la build Maven o Gradle", "Dove punta ogni chiamata Java."),
         "scip-kotlin": ("scip-java nella build Gradle + Kotlin Analysis API (KotlinAsk.kt) per gli overload fra moduli", "Dove punta ogni chiamata Kotlin."),
         "scip-dotnet": ("scip-dotnet", "Dove punta ogni chiamata C#."),
         "scip-go": ("scip-go", "Dove punta ogni chiamata Go."),
         "scip-rust": ("rust-analyzer, uscita SCIP; lancia cargo check e le macro", "Dove punta ogni chiamata Rust."),
         "scip-clang": ("scip-clang, sul database di compilazione di CMake", "Dove punta ogni chiamata C e C++."),
         "stylesheet": ("Grafo nostro, con i compilatori dei dialetti", "Lega classi, id, variabili e animazioni alle regole che le dichiarano. Nessun indice SCIP.")}
    for a in decl["analyzers"]:
        tool, does = A.get(a["name"], ("", ""))
        langs = ["css", "markup", "vue", "svelte", "astro"] if a["name"] == "stylesheet" else a["languages"]
        row("s5", "p5", a["name"], f"indexers/{a['module']}.py", "analizzatore", "container" if a["container"] else "host", tool, does, langs=langs)
    row("s5", "p5", "buchi di Python", "indexers/python_unbound.py", "analizzatore", "host", "Il language server di Pyright, interrogato su ogni accesso x.y", "Dà la causa di una chiamata che l'indice non lega (Any, Unknown).", langs=["python"])
    row("s5", "p5", "buchi di TypeScript", "indexers/typescript_unbound.js", "analizzatore", "container", "Il type checker di TypeScript", "Dà la causa di un membro che l'indice non lega.", langs=JS)
    row("s5", "p5", "tipi mancanti", "indexers/typescript_types.py", "analizzatore", "container", "npm, pacchetti @types", "Installa a parte i tipi che il progetto non ha, senza toccarne l'albero.", langs=JS)
    row("s5", "p5", "componenti", "indexers/components.py", "analizzatore", "container", "Vue: @vue/language-core (Volar). Svelte: svelte2tsx", "Traduce i componenti in TypeScript perché scip-typescript li indicizzi.", langs=["vue", "svelte"], fw=["nuxt", "sveltekit"])
    row("s5", "p5", "dialetti CSS", "indexers/css_*.py", "analizzatore", "host", "Sass, Less, Stylus, Tailwind, css-tree", "Compila ogni dialetto per leggere le regole che produce.", langs=["css", "markup", "vue", "svelte", "astro"])
    row("s5", "p5", "lettore dell'indice", "code_graph.py", "regola", "host", "Codice nostro, con tree-sitter per il nodo di ogni occorrenza", "Trasforma un indice SCIP in archi e buchi, uguale per ogni linguaggio.", all=True)

    # 6 punti di ingresso (find_entry_points)
    F = [("next", "nextjs.py", "Il next del progetto: l'elenco da cui parte next build, e next typegen per i layout", "Ogni rotta con il file che la serve.", ["next"], JS),
         ("react-router", "react_router.py", "react-router routes --json, remix routes --json", "Le rotte di React Router e Remix.", ["react-router"], JS),
         ("nuxt", "nuxt.py", "nuxt prepare e @nuxt/kit del progetto", "Rotte server di Nitro e pagine.", ["nuxt"], JS + ["vue"]),
         ("sveltekit", "sveltekit.py", "svelte-kit sync", "I file di ogni rotta.", ["sveltekit"], JS + ["svelte"]),
         ("angular", "angular.py", "Il compilatore di Angular (parseTemplate) e il suo type checker dei template", "Gli eventi dei template e che cosa chiamano.", ["angular"], ["typescript", "markup"]),
         ("astro", "astro.py", "Il compilatore di Astro (@astrojs/compiler)", "Gli eventi nei file .astro.", ["astro-fw"], JS + ["astro"])]
    for name, file, tool, does, fw, langs in F:
        row("s6", "p6", name, "entry_points/" + file, "comando", "container", tool, does, langs=langs, fw=fw, fam=["npm"], declared=name)
    row("s6", "p6", "noir", "entry_points/noir.py", "comando", "container", "Noir, scanner di rotte (OWASP)", "Le rotte dei backend, senza eseguire il progetto.", all=True, declared="noir")
    row("after", "p6", "lettori degli ingressi", "entries.py + data/entry-queries.json", "lettore", "host", "tree-sitter, una query per grammatica (le query sono dati)", "Dove può partire un flusso: un onClick nel JSX, un decoratore, un gestore di evento.", langs=JS + ["vue", "svelte", "python", "java", "kotlin", "go", "rust", "csharp"], fw=["react", "next", "react-router", "nuxt", "sveltekit", "angular", "astro-fw", "backend"])
    row("s6", "p6", "legatore", "binder.py", "regola", "host", "Codice nostro", "Lega ogni rotta o evento trovato alla funzione dello snapshot.", all=True)

    # 7 esecuzione (run_and_observe)
    APP_LANGS = NPM + ["python", "rust", "go", "csharp", "java", "kotlin"]
    APP_FAMS = ["npm", "python", "cargo", "go", "dotnet", "jvm", "docker"]
    APP_FWS = ["react", "next", "react-router", "nuxt", "sveltekit", "angular", "astro-fw", "backend"]
    O = {"dynamic-record-python": ("I test del progetto (o comandi generici) sotto un registratore (sys.monitoring)", "Le chiamate che avvengono davvero nei test."),
         "dynamic-record-javascript": ("I test del progetto (o comandi generici) sotto un registratore nostro", "Le chiamate osservate nei test JS e TS."),
         "dynamic-record-jvm": ("I test Gradle o Maven (o comandi generici) sotto un agente Java", "Le chiamate osservate in Java e Kotlin."),
         "dynamic-record-go": ("I test dei moduli, su una copia dei sorgenti riscritta", "Le chiamate osservate in Go."),
         "dynamic-record-dotnet": ("dotnet test sotto un registratore nostro", "Le chiamate osservate in C#."),
         "dynamic-callgrind-rust": ("cargo test (o comandi generici) sotto Callgrind di Valgrind", "Le chiamate osservate in Rust. Le suite di cargo-nextest girano con cargo test."),
         "dynamic-callgrind-clang": ("CTest (o comandi generici) sotto Callgrind di Valgrind", "Le chiamate osservate in C e C++.")}
    for o in decl["observers"]:
        tool, does = O.get(o["name"], ("", ""))
        row("s7", "p7", o["name"], f"dynamic/{o['module']}.py", "osservatore", "container", tool, does, langs=o["languages"])
    row("s7", "p7", "avvio dell'app", "dynamic/app.py, dynamic/app.cjs", "osservatore", "container", "Container per Node (npm, pnpm, Yarn, Bun), Cargo, Go, .NET, Python, Gradle, Maven, Angular e immagini Docker/Compose (BuildKit)", "Avvia l'app scelta (web, webview Electron e Tauri, desktop Linux su Xvfb) con servizi/passi CI, variabili scelte e registratori; le superfici differite emettono ui_execution_deferred.", langs=APP_LANGS, fam=APP_FAMS, fw=APP_FWS)
    row("s7", "p7", "esplorazione", "dynamic/explore.cjs, dynamic/webkit.cjs, dynamic/login_wall.cjs", "osservatore", "container", "Chromium con Playwright (web/Electron CDP), WebKitGTK Web Inspector (Tauri su Xvfb), login_wall.cjs", "Legge i controlli di ogni pagina o finestra, rileva muri di login (login_not_passed), li preme uno per uno e registra funzioni e chiamate partite.", langs=APP_LANGS, fam=APP_FAMS, fw=APP_FWS)

    row("s7", "p7", "test Playwright del progetto", "dynamic/playwright_prepare.cjs", "osservatore", "container", "La CLI Playwright del progetto stesso", "Legge la configurazione dei test Playwright che il progetto dichiara e installa il browser della revisione giusta.", langs=NPM, fam=["npm"], fw=["react", "next", "react-router", "nuxt", "sveltekit", "angular", "astro-fw"])
    row("s7", "p7", "controlli nei test Playwright", "dynamic/playwright_controls.cjs", "osservatore", "container", "Un preload di Node dentro i test Playwright del progetto", "Registra lo stato del controllo che ogni test aziona davvero, con lo stesso lettore del DOM dell'esplorazione.", langs=NPM, fam=["npm"], fw=["react", "next", "react-router", "nuxt", "sveltekit", "angular", "astro-fw"])
    row("s7", "p7", "funzioni partite", "dynamic/control_coverage.js", "osservatore", "container", "La coverage precisa di V8 e il debugger di Chrome", "Dice quale funzione del progetto parte quando un controllo viene premuto.", langs=NPM, fam=["npm"], fw=["react", "next", "react-router", "nuxt", "sveltekit", "angular", "astro-fw"])

    # 8 grafo finale (assemble_graph)
    row("s8", "p8", "archi fra moduli", "modules.py", "regola", "host", "Codice nostro", "Import e chiamate fra un modulo e l'altro, dagli archi provati.", all=True)
    row("s8", "p8", "legami HTTP statici", "flows.py, http_wrappers.py, data/http-clients.json", "regola", "host", "Tabella client HTTP (data/http-clients.json) e wrapper provati dal compilatore (http_wrappers.py)", "Collega le chiamate HTTP statiche alle rotte offerte da find_entry_points e segnala le chiamate senza rotta.", all=True)
    row("s8", "p8", "lacune", "pipeline/__init__.py", "regola", "host", "Codice nostro", "Dice cosa manca: file fuori dall'indice, linguaggi senza analizzatore, chiamate fra linguaggi separati, copertura osservata e controlli UI.", all=True)

    # 9 sicurezza delle dipendenze (check_dependencies)
    row("s9", "p9", "sicurezza delle dipendenze", "../security/scan.py, versions.py", "regola", "host", "Catalogo locale di sicurezza", "Distingue versioni installate, risolte e dichiarate. Segnala compromissioni, vulnerabilità, aggiornamenti e limiti della verifica.", all=True)

    # dopo la pipeline
    row("after", "pafter", "schede e regole di collegamento", "engines.py", "strumento", "host", "Un motore LLM a scelta tramite Mukade CLI (servizio API o harness locale scoperta da Vago CLI)", "Scrive le schede semantiche e le regole dei collegamenti, legate all'impronta dello snapshot.", all=True)
    row("after", "pafter", "mascheratura dei segreti", "secret_mask.py, ../secrets/engine.py, ../secrets/catalog.py", "regola", "host",
        "Motore Python di Daodan (RE2) e catalogo unico delle regole",
        "Maschera i segreti prima di inviare testo a un modello. Integra regole proprie e di Secretlint, Betterleaks, Gitleaks, Kingfisher, Titus e Microsoft security-utilities.", all=True)
    row("after", "pafter", "flussi", "flows.py", "regola", "host", "Codice nostro", "Collega chi scrive, chi legge e le azioni dell'utente lungo il grafo.", all=True)
    row("after", "pafter", "file di progetto .daodan", "project_file.py, project_schema.sql", "dato", "host", "SQLite (schema versionato project_schema.sql)", "Salva grafo, flussi, storia delle revisioni, edit manuali, risposte di rete e comandi del progetto.", all=True)
    row("after", "pafter", "embedding", "embedding_worker.py", "strumento", "host", "onnxruntime e tokenizers, facoltativi e offline", "Ricerca per significato sulla mappa.", all=True, status="facoltativo")

    # servizi comuni
    C = [("motore di container", "container.py", "Kiri di Daodan (Windows con WSL 2 e Linux come root; altrove una lacuna)", "Dove gira ogni comando che esegue codice del progetto. Senza motore il passo è una lacuna."),
         ("immagine di base", "preparation/", "debian:trixie-slim, fissata per digest", "Il sistema di ogni container."),
         ("proxy e firewall di rete", "container.py, egress.py", "Proxy HTTP/HTTPS nostro su python:3.13-alpine (porta 443, solo IP pubblici)", "Ogni fase (preparazione ed esecuzione) esce solo da qui: registri in data/package-managers.json e host approvati nel .daodan passano, gli altri chiedono nell'App o si bloccano."),
         ("piano unico", "pipeline/plan.py", "Codice nostro su store, giornale ed egress", "Espone passi, azioni, alternative dei comandi, politiche e lacune per App, MCP e riga di comando."),
         ("comandi del progetto", "commands.py", "Tabella commands e command_choice nel file .daodan", "Conserva comandi di test, avvio e build confermati dalla persona o proposti dall'assistente, e le scelte di esecuzione."),
         ("toolchain del progetto", "preparation/", "mise", "Installa le versioni che il progetto dichiara (Node, Python, Go, Rust…)."),
         ("ambienti Python", "preparation/, engine_tools.py", "uv, scaricato e fissato da Daodan", "Ripristina i pacchetti Python e fa girare gli stadi con i pacchetti dello snapshot."),
         ("Node di Daodan", "indexers/runtime.py", "Node da nodejs.org", "Fa girare Mercury, scip-python e i motori dei fogli di stile sull'host."),
         ("JDK", "preparation/", "Temurin 17, più quello che la build chiede", "Per Gradle, Maven, sbt e scip-java."),
         ("SDK Android", "preparation/", "sdkmanager di Google", "I pacchetti dell'SDK che una build Android dichiara."),
         ("dipendenze native", "preparation/", "vcpkg e Conan", "Ripristina le librerie C e C++ che una radice CMake dichiara."),
         ("lanciatore dei comandi", "container_runner.py", "Codice nostro sopra il motore di container", "Esegue i comandi delle sorgenti in un container e ne riporta l'uscita, fuori dalla pre-mappa; analizzatori e osservatori passano da container.run_in_container.")]
    HOST_COMMON = {"Node di Daodan", "motore di container", "piano unico", "comandi del progetto"}
    for name, file, tool, does in C:
        row("common", "common", name, file, "strumento", "host" if name in HOST_COMMON else "container", tool, does, all=True)


    ALWAYS = "sempre"
    WHEN = {"sicurezza delle dipendenze": ALWAYS, "perimetro": ALWAYS, "Registro di raccolta": ALWAYS, "Daodan Formats": ALWAYS, "ts.xml-document": "per ogni file .ts",
            "sql.oracle-words": "per ogni file .sql, .ddl, .dml", "sql.anchored-type": "per ogni file .sql, .ddl, .dml", "h.syntax-tree": "per ogni file .h",
            "Python più nuovo": "se un .py non si legge con il Python di Daodan", "collegamenti lessicali": ALWAYS,
            "lettori dei manifest": "per ogni manifest nell'elenco dei file", "python-build": "se c'è una configurazione di build Python",
            "requirements": "se c'è un file requirements", "python-tests": "se c'è pyproject.toml, tox.ini, setup.cfg o un Makefile", "uv": "se c'è uv.lock",
            "poetry": "se c'è poetry.lock", "uv-pip": "se c'è un file requirements", "tox": "se c'è tox.ini o [tool.tox] in pyproject.toml",
            "npm-files": "se c'è package.json", "npm-tests": "se c'è package.json", "npm-start": "se c'è package.json", "npm": "se c'è package.json", "npm-installed": "se package.json dichiara dipendenze", "nx": "se c'è nx.json",
            "lerna": "se c'è lerna.json", "turbo": "se c'è turbo.json o turbo.jsonc",
            "tsc": "se c'è un tsconfig", "angular-workspace": "se c'è angular.json", "jvm-files": "se c'è una build Gradle o un pom.xml", "gradle": "se c'è settings.gradle o build.gradle",
            "maven": "se c'è pom.xml", "ant": "se c'è build.xml", "sbt": "se c'è build.sbt", "go": "se c'è go.mod", "cargo": "se c'è Cargo.toml", "nextest": "se c'è .config/nextest.toml", "dotnet": "se c'è un progetto .NET",
            "clojure": "se c'è deps.edn",
            "project-files": "se c'è Package.swift, .csproj o Directory.Build.props", "cmake": "se c'è CMakeLists.txt", "meson": "se c'è meson.build",
            "bazel": "se è dichiarato un workspace Bazel", "make": "se c'è un makefile che GNU Make legge",
            "zig": "se c'è build.zig", "autotools": "se c'è configure.ac o Makefile.am",
            "autotools-model": "se c'è configure.ac o configure.in", "vcpkg": "se c'è vcpkg.json",
            "just": "se l'inventario contiene un Justfile", "mise": "se l'inventario contiene un file di configurazione di Mise",
            "task": "se l'inventario contiene un Taskfile",
            "compose": "se un passo della CI o un file Compose dichiara servizi o profili",
            "profiles": "se ci sono skaffold.yaml, kustomization.yaml o Chart.yaml",
            "profiles-files": "se ci sono manifest Kubernetes multi-cartella o altri file di profilo dichiarati",
            "buildkit": "se c'è un Dockerfile o Compose con build", "gitmodules": "se c'è .gitmodules",
            "documented-setup": "se l'inventario contiene uno script .sh o .bash",
            "composer-scripts": "se c'è composer.json",
            "procfile": "se c'è Procfile o Procfile.dev",
            "devcontainer": "se c'è un devcontainer.json in uno dei percorsi della specifica",
            "mercury-ci-files": "sui file inventariati e sugli script di test",
            "mercury-ci": "se trova workflow Actions, GitLab CI o SourceHut",
            "mercury-yarn": "se trova yarn.lock vicino a package.json",
            "mercury-manifests": "se ci sono manifesti, immagini o versioni degli strumenti", "next": "se un package.json dichiara next",
            "react-router": "se un package.json dichiara @react-router/dev o @remix-run/dev", "nuxt": "se un package.json dichiara nuxt",
            "sveltekit": "se un package.json dichiara @sveltejs/kit", "angular": "se un package.json dichiara @angular/core",
            "astro": "se un package.json dichiara astro", "noir": "sempre, se c'è il container",
            "lettori degli ingressi": "per ogni file letto",
            "legatore": "per ogni rotta o evento trovato", "Mercury": ALWAYS,
            "dipendenze dello stack": "se Mercury trova dichiarazioni, strumenti o lockfile",
            "tecnologie per modulo": ALWAYS, "buchi di Python": "dopo scip-python", "buchi di TypeScript": "dopo scip-typescript",
            "tipi mancanti": "se un pacchetto non ha i suoi tipi", "componenti": "se ci sono file .vue o .svelte",
            "dialetti CSS": "se ci sono fogli Sass, Less, Stylus o Tailwind", "lettore dell'indice": "per ogni indice prodotto",
            "avvio dell'app": "se il passo è attivo e un avvio web/webview è scelto", "esplorazione": "se l'app è partita",
            "archi fra moduli": ALWAYS, "legami HTTP statici": ALWAYS, "lacune": ALWAYS,
            "test Playwright del progetto": "se il progetto dichiara test Playwright", "controlli nei test Playwright": "durante i test Playwright del progetto",
            "funzioni partite": "a ogni controllo premuto", "schede e regole di collegamento": "quando la mappa è pronta",
            "mascheratura dei segreti": "prima di inviare un testo fuori dalla macchina o a un modello", "flussi": "quando gli archi sono freschi",
            "file di progetto .daodan": "nell'App o con un file .daodan aperto", "embedding": "se attivati",
            "motore di container": "per ogni comando che esegue il progetto", "immagine di base": "per ogni container",
            "proxy e firewall di rete": "per ogni container (preparazione ed esecuzione)",
            "piano unico": "a ogni lettura dello stato", "comandi del progetto": "quando persona o assistente impostano o scelgono comandi",
            "toolchain del progetto": "se il progetto dichiara una versione", "ambienti Python": "se c'è un progetto Python", "Node di Daodan": "al primo uso",
            "JDK": "se c'è una build JVM", "SDK Android": "se una build dichiara Android", "dipendenze native": "se una radice CMake dichiara vcpkg o Conan",
            "lanciatore dei comandi": "per ogni comando di una sorgente"}
    FOUND = {"requirements": "Python", "python-tests": "Python", "uv": "uv", "poetry": "Poetry", "uv-pip": "Python o pip", "tox": "Python",
             "npm-files": "Node.js", "npm-tests": "Node.js", "npm-start": "Node.js", "npm": "Node.js", "npm-installed": "Node.js", "lerna": "Lerna", "turbo": "Turborepo",
             "tsc": "TypeScript", "angular-workspace": "Angular", "jvm-files": "Gradle o Maven", "gradle": "Gradle", "maven": "Maven", "ant": "Ant", "sbt": "sbt",
             "go": "Go", "cargo": "Cargo", "dotnet": ".NET", "project-files": ".NET o Swift", "cmake": "CMake", "meson": "Meson", "bazel": "Bazel",
             "make": "Make", "zig": "Zig", "autotools": "Autotools", "autotools-model": "Autotools", "vcpkg": "vcpkg", "compose": "Docker Compose", "buildkit": "Docker", "next": "Next.js", "react-router": "React Router o Remix",
             "nuxt": "Nuxt", "sveltekit": "SvelteKit", "angular": "Angular", "astro": "Astro", "lettori dei manifest": "uno strumento di build, senza container"}
    gated = set(decl.get("gated", ()))
    for r in rows:
        name = r["name"]
        if name.startswith("lettore ") and name not in WHEN:
            exts = r["does"].split("Estensioni: ")[1]
            r["when"] = "per ogni file " + exts
        elif r["kind"] == "analizzatore" and name not in WHEN:
            r["when"] = "se ci sono file " + ", ".join(r["langs"]) + (" e c'è il container" if r["where"] == "container" else "")
        elif r["kind"] == "osservatore" and name not in WHEN:
            r["when"] = "se il passo è attivo e il comando di test è scelto (o preselezionato)"
        elif r["declared"] in gated and name in FOUND:
            r["when"] = "se il passo 3 ha trovato " + FOUND[name]
        else:
            r["when"] = WHEN.get(name, "")
        r["when_plan"] = ("se il passo 3 ha trovato " + FOUND[name]) if name in FOUND else r["when"]
    WRITES = {"pafter": "flussi, schede e file .daodan", "common": "", "s1": "l'elenco dei file", "s2": "lo snapshot: simboli, import, chiamate",
              "s3": "stack.json, con tecnologie e dipendenze per file", "s4": "modules.json, premap.json e technologies.json",
              "s6": "entry-points.json (rotte, eventi dei template e legami alle funzioni)", "s5": "gli archi provati (engine-edges.sqlite)",
              "s7": "gli archi osservati e observed-controls.json", "s8": "il grafo completo", "s9": "security.json", "after": "flussi, schede e file .daodan",
              "p1": "l'elenco dei file", "p2": "lo snapshot: simboli, import, chiamate", "p3": "le tecnologie, con il file che prova ogni voce",
              "p4": "il modello di build: moduli, dipendenze, comandi", "p6": "i punti di ingresso, legati alle funzioni",
              "p5": "gli archi provati", "p7": "gli archi osservati e i controlli premuti", "p8": "il grafo completo", "p9": "security.json"}

    for r in rows:
        r["ver"] = decl["versions"].get(r["name"], "")

    STEPS = {"today": [("s1", "Elenco dei file", "list_files", "Percorre la cartella. Di ogni file: hash e linguaggio."),
                       ("s2", "Lettura del codice", "read_code", "Apre ogni file dell'elenco: simboli, import, chiamate."),
                       ("s3", "Tecnologie", "recognize_stack", "Riconosce strumenti di build, framework, librerie e servizi dai file, senza moduli."),
                       ("s4", "Moduli", "find_modules", "Moduli, pre-mappa (le sorgenti in build-tools.json solo se trovate al passo 3) e tecnologie per modulo."),
                       ("s5", "Chiamate", "link_calls", "Per ogni linguaggio, l'analizzatore ufficiale dice dove punta ogni chiamata."),
                       ("s6", "Punti di ingresso", "find_entry_points", "Noir e gli strumenti dei framework trovati al passo 3; lega le rotte alle funzioni dello snapshot."),
                       ("s7", "Esecuzione", "run_and_observe", "Esegue test e app nel container e registra le chiamate. Puoi disattivarlo prima di avviare l’analisi."),
                       ("s8", "Grafo finale", "assemble_graph", "Unisce archi fra moduli, legami HTTP statici, copertura osservata e dice cosa manca."),
                       ("s9", "Sicurezza dipendenze", "check_dependencies", "Confronta le versioni raccolte con il catalogo locale anche quando il passo 7 non viene eseguito."),
                       ("after", "Dopo la pipeline", "flussi, schede e file .daodan", "Ingressi tree-sitter, flussi, schede del modello, mascheratura segreti, file .daodan."),
                       ("common", "Servizi comuni", "container, rete e piano", "Ciò che ogni step usa: motore di container, immagine, firewall di rete con approvazione, piano unico, comandi, toolchain.")],
             "plan": [("p1", "Elenco dei file", "1_list_files", "Percorre la cartella. Di ogni file: hash e linguaggio."),
                      ("p2", "Lettura del codice", "2_read_code", "Apre ogni file dell'elenco: simboli, import, chiamate."),
                      ("p3", "Tecnologie", "3_recognize_stack", "Solo analisi: quali strumenti di build, framework e tecnologie ci sono, e dove. Nessun modulo."),
                      ("p4", "Moduli", "4_find_modules", "Per ogni strumento di build trovato al 3, il suo adattatore dà moduli, dipendenze, comandi."),
                      ("p5", "Chiamate", "5_link_calls", "Per ogni linguaggio, l'analizzatore ufficiale dice dove punta ogni chiamata."),
                      ("p6", "Punti di ingresso", "6_find_entry_points", "Per ogni framework trovato al 3, il suo strumento dà rotte, pagine ed eventi, legati alle funzioni."),
                      ("p7", "Esecuzione", "7_run_and_observe", "Esegue test e app nel container e registra le chiamate. Puoi disattivarlo prima di avviare l’analisi."),
                      ("p8", "Grafo finale", "8_assemble_graph", "Unisce e dice cosa manca."),
                      ("p9", "Sicurezza dipendenze", "9_check_dependencies", "Confronta le versioni raccolte con il catalogo locale anche quando il passo 7 non viene eseguito."),
                      ("pafter", "Dopo la pipeline", "flussi, schede e file .daodan", "Flussi, schede del modello e file .daodan, sul grafo completo."),
                      ("common", "Servizi comuni", "container, rete e piano", "Ciò che ogni step usa: motore di container, immagine, firewall di rete con approvazione, piano unico, comandi, toolchain.")]}
    LANG_NAMES = {"python": "Python", "java": "Java", "javascript": "JavaScript", "typescript": "TypeScript", "sql": "SQL", "plsql": "PL/SQL", "rust": "Rust", "go": "Go", "css": "CSS e dialetti", "kotlin": "Kotlin", "csharp": "C#", "vue": "Vue (.vue)", "svelte": "Svelte (.svelte)", "astro": "Astro (.astro)", "markup": "HTML e template", "c": "C", "cpp": "C++"}
    # what a choice brings with it: a language its build family, a framework its languages and family
    CHOICES = [("Linguaggi", [(f"lang:{k}", v, {"langs": [k], "fam": {"python": ["python"], "javascript": ["npm"], "typescript": ["npm"], "vue": ["npm"], "svelte": ["npm"], "astro": ["npm"], "java": ["jvm"], "kotlin": ["jvm"], "go": ["go"], "rust": ["cargo"], "csharp": ["dotnet"], "c": ["native"], "cpp": ["native"]}.get(k, []), "fw": []}) for k, v in LANG_NAMES.items()]),
               ("Strumenti di build", [("fam:npm", "npm, tsc", {"langs": [], "fam": ["npm"], "fw": []}), ("fam:python", "pip, uv", {"langs": [], "fam": ["python"], "fw": []}), ("fam:jvm", "Gradle, Maven, sbt", {"langs": [], "fam": ["jvm"], "fw": []}), ("fam:go", "Go modules", {"langs": [], "fam": ["go"], "fw": []}), ("fam:cargo", "Cargo", {"langs": [], "fam": ["cargo"], "fw": []}), ("fam:dotnet", ".NET, MSBuild", {"langs": [], "fam": ["dotnet"], "fw": []}), ("fam:native", "CMake, Meson, Bazel, Make, Autotools", {"langs": [], "fam": ["native"], "fw": []}), ("fam:docker", "Docker Compose, Dockerfile", {"langs": [], "fam": ["docker"], "fw": []})]),
               ("Framework", [("fw:react", "React (senza router con comando)", {"langs": JS, "fam": ["npm"], "fw": ["react"]}), ("fw:next", "Next.js", {"langs": JS, "fam": ["npm"], "fw": ["next"]}), ("fw:react-router", "React Router, Remix", {"langs": JS, "fam": ["npm"], "fw": ["react-router"]}), ("fw:nuxt", "Nuxt", {"langs": JS + ["vue"], "fam": ["npm"], "fw": ["nuxt"]}), ("fw:sveltekit", "SvelteKit", {"langs": JS + ["svelte"], "fam": ["npm"], "fw": ["sveltekit"]}), ("fw:angular", "Angular", {"langs": ["typescript", "markup"], "fam": ["npm"], "fw": ["angular"]}), ("fw:astro-fw", "Astro", {"langs": JS + ["astro"], "fam": ["npm"], "fw": ["astro-fw"]}), ("fw:backend", "Backend con rotte (Django, FastAPI, Flask, Spring…)", {"langs": [], "fam": [], "fw": ["backend"]})])]

    # a numbered step of the plan is a step of the pipeline: its `id` is the code's (`pipeline.IDS`), which the app reads
    steps = {mode: [{"key": key, "title": title, "code": code, "what": what, "writes": WRITES.get(key, ""),
                     **({"id": code.partition("_")[2]} if mode == "plan" and code[0].isdigit() else {})}
                    for key, title, code, what in listed] for mode, listed in STEPS.items()}
    choices = [{"id": key, "name": name, "group": group, **tags} for group, items in CHOICES for key, name, tags in items]
    return {"rows": rows, "steps": steps, "choices": choices}


def text(data: dict) -> str:
    """The page's data as it is written: a TypeScript module, one row per line."""
    def lines(items: list) -> str:
        return "[\n" + ",\n".join("    " + json.dumps(item, ensure_ascii=False) for item in items) + ",\n  ]"
    steps = "{\n" + "".join(f"    {mode}: {lines(listed).replace(chr(10) + '    ', chr(10) + '      ').replace(chr(10) + '  ]', chr(10) + '    ]')},\n"
                             for mode, listed in data["steps"].items()) + "  }"
    return (HEAD + steps.replace("\n  ", "\n") + ";\n\nexport const DATA: Data = {\n  rows: " + lines(data["rows"]) + ",\n  steps: STEPS,\n  choices: "
            + lines(data["choices"]) + ",\n};\n")


def check(decl: dict | None = None, written: str | None = None, ids: tuple[str, ...] | None = None) -> list[str]:
    """What the tree and the code disagree on, one line each; empty when they agree. `ids` are the pipeline's steps in
    their order (`pipeline.IDS`), which the numbered steps of the plan carry."""
    decl = declared() if decl is None else decl
    if ids is None:
        from daodan.core import pipeline
        ids = pipeline.IDS
    data = tree(decl)
    rows, problems = data["rows"], []
    carried = [step["id"] for step in data["steps"]["plan"] if "id" in step]
    if carried != list(ids):
        problems.append(f"plan: the numbered steps carry {', '.join(carried)}, not the pipeline's {', '.join(ids)}")
    today_codes = [step["code"] for step in data["steps"]["today"] if step["key"].startswith("s") and step["key"][1:].isdigit()]
    if today_codes != list(ids):
        problems.append(f"today: the numbered steps carry {', '.join(today_codes)}, not the pipeline's {', '.join(ids)}")
    names = [row["name"] for row in rows]
    problems += [f"{name}: two rows have this name" for name in sorted({n for n in names if names.count(n) > 1})]
    told = {row["declared"] for row in rows if row["declared"]}
    problems += [f"{name}: a source of the pre-map with no row here" for name in sorted(set(decl["sources"]) - told)]
    problems += [f"{name}: a row for a source the pre-map no longer has" for name in sorted(told - set(decl["sources"]))]
    problems += [f"{language}: a language with no reader named in READERS" for language in decl["supported"] if language not in READERS]
    problems += [f"{row['name']}: no words say what it is for" for row in rows if not row["tool"] or not row["does"] or not row["when"]]
    said = {row["name"] for row in rows}
    problems += [f"{rule}: a rule of the language with no row here" for rule in decl["rules"] if rule not in said]
    keys = {mode: {step["key"] for step in listed} for mode, listed in data["steps"].items()}
    for row in rows:
        for mode in keys:
            if row[mode] not in keys[mode]:
                problems.append(f"{row['name']}: `{row[mode]}` is no step of `{mode}`")
        for part in row["file"].replace(" + ", ", ").split(", "):
            base = SCRIPT_DIR.parent if part.startswith(("data/", "formats/")) else SCRIPT_DIR
            if not (any(base.glob(part)) if "*" in part else (base / part).exists()):
                problems.append(f"{row['name']}: names {part}, which is not there")
    for choice in data["choices"]:
        for language in choice["langs"]:
            if language not in decl["supported"]:
                problems.append(f"{choice['id']}: names the language {language}, which the snapshot does not read")
    written = OUT.read_text(encoding="utf-8") if written is None and OUT.is_file() else written
    if written != text(data):
        problems.append(f"{OUT.name}: not what `pipeline_tree.py build` writes")
    return problems


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("command", choices=("build", "check"))
    args = parser.parse_args(argv)
    decl = declared()
    if args.command == "build":
        OUT.parent.mkdir(parents=True, exist_ok=True)
        OUT.write_text(text(tree(decl)), encoding="utf-8", newline="\n")
    problems = check(decl)
    print("\n".join(problems) or f"{OUT.name}: holds", file=sys.stderr if problems else sys.stdout)
    return 1 if problems else 0


if __name__ == "__main__":
    raise SystemExit(main())
