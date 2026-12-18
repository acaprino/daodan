"""The tree of the pipeline says what the code declares: every source of the pre-map, analyzer, observer and rule has its row,
every file a row names is there, and the page's data is what the script writes."""
import sys
from pathlib import Path

from daodan.core import pipeline_tree


def test_the_tree_and_the_code_agree_and_the_page_has_the_data_the_script_writes():
    assert pipeline_tree.check() == []


def test_formats_owns_the_static_catalogue_and_the_secret_check_only_appears_at_egress():
    from daodan.core import secret_mask
    from daodan.formats import catalog

    rows = pipeline_tree.tree(pipeline_tree.declared())["rows"]
    formats, = [row for row in rows if "file-formats.json" in row["file"] or "linguist-catalog.json" in row["file"]]
    assert (formats["today"], formats["plan"], formats["name"], formats["ver"]) == ("s1", "p1", "Daodan Formats", "")
    assert f"GitHub Linguist {catalog.VERSION}" in formats["does"]
    assert not any("Linguist" in row["name"] or row["name"] == "segreti" for row in rows)
    mask, = [row for row in rows if row["name"] == "mascheratura dei segreti"]
    assert (mask["today"], mask["plan"], mask["ver"]) == ("after", "pafter", secret_mask.VERSION)
    assert "catalogo unico" in mask["tool"]


def test_the_secret_masking_row_names_every_catalogue_the_rules_are_built_from():
    from daodan.secrets import patterns

    rows = pipeline_tree.tree(pipeline_tree.declared())["rows"]
    mask, = [row for row in rows if row["name"] == "mascheratura dei segreti"]
    assert [source for source in patterns.SOURCES if source != "daodan" and source not in mask["does"].lower()] == []


def test_a_source_the_tree_has_no_row_for_and_a_row_whose_source_is_gone_are_named():
    decl = pipeline_tree.declared()
    added = {**decl, "sources": [*decl["sources"], "unlisted-build-tool"]}
    assert "unlisted-build-tool: a source of the pre-map with no row here" in pipeline_tree.check(added)
    gone = {**decl, "sources": [name for name in decl["sources"] if name != "noir"]}
    assert "noir: a row for a source the pre-map no longer has" in pipeline_tree.check(gone)


def test_an_analyzer_or_a_rule_with_no_words_is_named():
    decl = pipeline_tree.declared()
    new = {**decl, "analyzers": [*decl["analyzers"], {"module": "css", "name": "scip-zig", "languages": ["c"], "container": True}]}
    assert "scip-zig: no words say what it is for" in pipeline_tree.check(new)
    ruled = {**decl, "rules": [*decl["rules"], "md.front-matter"]}
    assert "md.front-matter: a rule of the language with no row here" in pipeline_tree.check(ruled)


def test_data_that_is_behind_the_code_is_named():
    decl = pipeline_tree.declared()
    behind = {**decl, "versions": {**decl["versions"], "noir": "9.9.9"}}
    assert "data.ts: not what `pipeline_tree.py build` writes" in pipeline_tree.check(behind)
    assert pipeline_tree.check(behind, written=pipeline_tree.text(pipeline_tree.tree(behind))) == []


def test_the_numbered_steps_of_the_plan_carry_the_pipeline_s_ids_in_order_and_one_out_of_order_or_missing_is_named():
    from daodan.core import pipeline
    steps = pipeline_tree.tree(pipeline_tree.declared())["steps"]
    plan = [step for step in steps["plan"] if "id" in step]
    today = [step for step in steps["today"] if step["key"].startswith("s") and step["key"][1:].isdigit()]
    assert [step["id"] for step in plan] == list(pipeline.IDS)
    assert [step["key"] for step in plan] == [f"p{number}" for number in range(1, len(pipeline.IDS) + 1)]
    assert [step["code"] for step in today] == list(pipeline.IDS)
    assert [step["key"] for step in today] == [f"s{number}" for number in range(1, len(pipeline.IDS) + 1)]
    ids = pipeline.IDS
    swapped = (*ids[:3], ids[4], ids[3], *ids[5:])
    assert any(line.startswith("plan: the numbered steps carry") for line in pipeline_tree.check(ids=swapped))
    assert any(line.startswith("today: the numbered steps carry") for line in pipeline_tree.check(ids=swapped))
    assert any(line.startswith("plan: the numbered steps carry") for line in pipeline_tree.check(ids=(*ids, "publish")))
    assert any(line.startswith("today: the numbered steps carry") for line in pipeline_tree.check(ids=(*ids, "publish")))
    assert not any(line.startswith(("plan:", "today:")) for line in pipeline_tree.check())


def test_gated_sources_say_step_three_today_while_ungated_sources_keep_their_manifest_trigger():
    rows = {row["name"]: row for row in pipeline_tree.tree(pipeline_tree.declared())["rows"]}
    assert rows["next"]["today"] == "s6"
    assert rows["next"]["when"] == "se il passo 3 ha trovato Next.js"
    assert rows["cargo"]["today"] == "s4"
    assert rows["cargo"]["when"] == "se il passo 3 ha trovato Cargo"
    assert rows["cmake"]["today"] == "s4"
    assert rows["cmake"]["when"] == "se c'è CMakeLists.txt"
    assert rows["cmake"]["when_plan"] == "se il passo 3 ha trovato CMake"
