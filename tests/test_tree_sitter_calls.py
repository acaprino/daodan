"""Calls in the file outline, the snapshot and the frontend-to-Rust graph."""
from pathlib import Path

import pytest

from daodan.core import analyze_file, flows, snapshot
from daodan.core.languages import _treesitter, get_adapter


def tauri_targets(tmp_path, main):
    app = tmp_path / "app"
    manifest = tmp_path / "manifest.sqlite"
    for rel, text in {
        "src/view.ts": 'import {invoke} from "@tauri-apps/api/core";\nexport function click() {return invoke("save");}\n',
        "src-tauri/src/main.rs": main,
        "src-tauri/src/backup.rs": '#[tauri::command]\npub fn save() {}\n',
    }.items():
        path = app / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")
    snapshot.read_project(app, manifest)
    return [edge["to"] for edge in flows.cached_links(manifest, [])["edges"]
            if edge.get("resolver") == "tauri-invoke" and edge["from"] == "src/view.ts::click"]


LOCAL = "#[tauri::command]\nfn save() {}\n"
START = "fn main() { tauri::Builder::default().invoke_handler(tauri::generate_handler![save]).run(tauri::generate_context!()); }\n"


@pytest.mark.parametrize("binding", ["save as save_backup", "{save as save_backup}", "save as _"])
def test_unqualified_handler_does_not_follow_renamed_import(tmp_path, binding):
    main = f"mod backup;\nuse crate::backup::{binding};\n" + LOCAL + START
    assert tauri_targets(tmp_path, main) == ["src-tauri/src/main.rs::save"]


def test_plain_import_control(tmp_path):
    main = "mod backup;\nuse crate::backup::save;\n" + START
    assert tauri_targets(tmp_path, main) == ["src-tauri/src/backup.rs::save"]


@pytest.mark.parametrize("scope", ["local", "test", "macro", "conditional", "ambiguous"])
def test_registration_needs_the_actual_tauri_builder(tmp_path, scope):
    imports = "use tauri::{Builder, generate_handler};\n"
    body = "Builder::default().invoke_handler(generate_handler![save]).run(tauri::generate_context!());"
    if scope == "local":
        body = "use other::Builder;\n" + body
    elif scope == "macro":
        body = "use other::generate_handler;\n" + body
    elif scope == "conditional":
        imports = '#[cfg(feature = "desktop")]\n' + imports
    elif scope == "ambiguous":
        imports += "use other::Builder;\n"
    else:
        imports = "#[cfg(test)]\n" + imports + "#[cfg(not(test))]\nuse other::{Builder, generate_handler};\n"
    assert tauri_targets(tmp_path, imports + LOCAL + "fn main() {\n" + body + "\n}\n") == []


@pytest.mark.parametrize("main", [
    "use tauri::{Builder, generate_handler};\n" + LOCAL
    + "fn main(){ Builder::default().invoke_handler(generate_handler![save]).run(ctx); }",
    LOCAL + "fn main(){ use tauri::{Builder as App, generate_handler as handlers}; "
    "App::default().invoke_handler(handlers![save]).run(ctx); }",
    LOCAL + START.replace("tauri::Builder", "tauri /* gui */ :: Builder"),
    "use tauri::Builder;\nfn other(){ use mock::Builder; }\n" + LOCAL + START.replace("tauri::Builder", "Builder"),
    "#[cfg(test)]\nuse mock::Builder;\n#[cfg(not(test))]\nuse tauri::Builder;\n"
    + LOCAL + START.replace("tauri::Builder", "Builder"),
], ids=["grouped", "local-alias", "comment", "unrelated-shadow", "production"])
def test_registration_uses_visible_bindings(tmp_path, main):
    assert tauri_targets(tmp_path, main) == ["src-tauri/src/main.rs::save"]


@pytest.mark.parametrize("filename,prefix,n,suffix", [
    ("main.js", "export function ok() {return 1;}\nexport function f(client){return client", 255, ";}"),
    ("main.go", "package p\nfunc ok() {}\nfunc f(client Client){client", 260, "}\n"),
    ("main.rs", "fn ok() {}\nfn f(client: Client){client", 265, ";}"),
    ("A.java", "class A {void ok(){} void f(Client client){client", 345, ";}}"),
], ids=["js", "go", "rust", "java"])
def test_chain_preserves_other_symbols(filename, prefix, n, suffix):
    entry = snapshot.file_entry(Path(filename), (prefix + ".step()" * n + suffix).encode(), 0)
    assert entry["status"] == "parsed", entry["parser_notes"]
    assert any(name.endswith("ok") for name in entry["symbols"])


@pytest.mark.parametrize("language", ["javascript", None], ids=["query", "walk"])
def test_chain_retains_call_order_without_arguments(language):
    source = b"client" + b".step('skip')" * 300 + b".finish();"
    root = _treesitter.get_parser("javascript")[0].parse(source).root_node
    names = _treesitter.extract_ast_calls(root, source, language)
    assert names == ["client" + ".step()" * 300 + ".finish"] + [
        "client" + ".step()" * count + ".step" for count in reversed(range(300))]


@pytest.mark.parametrize("language,filename,source,expected", [
    ("javascript", "a.js", "axios.get(url);\nwindow.fetch.bind(window);\nchild.exec.bind(child);\nwindow.fetch(url);",
     [("network", 1), ("network", 4)]),
    ("java", "A.java", "class A { void run() { java.net.http.HttpClient.newHttpClient(); } }", [("network", 1)]),
    ("go", "a.go", "package p\nfunc f(){ http.Get(url)\n http.Get.Reset() }", [("network", 2)]),
    ("rust", "lib.rs", "fn f(){ reqwest::blocking::get(url);\n std::fs_extra::call(); }", [("network", 1)]),
    ("csharp", "A.cs", "class A { void Run() { GrpcChannel.ForAddress(url); } }", [("network", 1)]),
    ("kotlin", "A.kt", "fun f() { OkHttpClient.Builder() }", [("network", 1)]),
    ("cpp", "a.cpp", "void run(){ config.open.clear();\n state.send.reset(); }", []),
])
def test_only_the_called_name_or_a_known_receiver_indicates_an_effect(language, filename, source, expected):
    result = get_adapter(language).parse(source, filename)
    assert [(item.call_type, item.line_number) for item in result.external_calls] == expected


@pytest.mark.parametrize("language,filename,source,expected", [
    ("csharp", "A.cs", "class A { void Run(){ db?.SaveChanges(); global::System.IO.File.ReadAllText(p); } }",
     ["db?.SaveChanges", "global::System.IO.File.ReadAllText"]),
    ("rust", "lib.rs", "fn f(){ conn?.query(sql); open_db()?.query(sql); }",
     ["conn?.query", "open_db()?.query", "open_db"]),
])
def test_wrapped_receivers_keep_their_names(language, filename, source, expected):
    result = get_adapter(language).parse(source, filename)
    functions = result.functions or result.classes[0].methods
    assert functions[0].calls_made == expected


@pytest.mark.parametrize("filename,declaration,expected", [
    ("A.cs", "class A { void F(Repo db) { db?.SaveChanges(); } }", "database"),
    ("A.cs", "class A { void F() { var c = new global::System.Net.Http.HttpClient(); } }", "network"),
    ("A.cs", 'class A { void F() { var x = global::System.IO.File.ReadAllText("a"); } }', "filesystem"),
    ("main.rs", "fn f(conn: Result<Conn, Error>) -> Result<(), Error> { conn?.query(sql); Ok(()) }", "database"),
    ("main.js", "export function make(){return fetch.bind(globalThis);}", None),
    ("main.cpp", "namespace open { void reset() {} }\nvoid run() {open::reset();}", None),
    ("main.js", "export function send(url){return fetch(url);}", "network"),
    ("main.cpp", 'void run(){std::fopen("example", "r");}', "filesystem"),
], ids=["cs-conditional", "cs-client", "cs-file", "rust-try", "bind", "namespace", "fetch-control", "fopen-control"])
def test_effect_matches_operation(tmp_path, filename, declaration, expected):
    path = tmp_path / filename
    path.write_text(declaration, encoding="utf-8")
    data = analyze_file.analyze_single_file(path, project_root=tmp_path)
    assert list(data["external_calls"]) == ([expected] if expected else [])


@pytest.mark.parametrize("filename", ["view.js", "view.ts"])
def test_dynamic_import_in_outline(tmp_path, filename):
    path = tmp_path / filename
    path.write_text('export async function load(){return import("./widget.js");}', encoding="utf-8")
    data = analyze_file.analyze_single_file(path, project_root=tmp_path)
    assert "import" in data["structure"]["functions"][0]["calls_made"]


def test_kotlin_control():
    assert get_adapter("kotlin").parse("enum class Color { Red, Blue }\n", "A.kt").classes[0].kind == "enum"

