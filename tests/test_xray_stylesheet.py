"""The stylesheet adapter and the cascade scanner.

A stylesheet decides whether a screen renders, scrolls and can be completed.
Until codebase-map 4.1.0 the Codebase Map did not record one at all, and until 4.2.0
it recorded one only as a hash. The
motivating case is an incident of 2026-09-14 in a private project: the rule
`.dark #root > div:first-child { position: relative; }` reached the consent
modal, the first child of the React root, and replaced its `position: fixed`,
so on mobile in dark theme the modal could not scroll and nobody could enter
the app. Every build and lint check accepted both rules.

Two properties are pinned here. The adapter turns every rule into a symbol
with an exact span, so an incremental run marks stale the claims about the
rule that changed and the symbols enclosing it, never those about its siblings. The scanner finds that exact signature mechanically: a
rule that reaches the root's untargeted children and sets a layout property,
next to the class rules it can silently override.

Most cases after the first set come from two adversarial reviews, one case per
confirmed defect. The one that mattered most: on that project's real tree the
scanner found the dark-theme rule and missed the modal, because the modal's
`position: fixed` was written `@apply fixed`, and in that tree
90% of the applied rules used `@apply`.
"""

import json
import shutil
import subprocess
import sys
import tempfile
import textwrap
import time
import unittest
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = REPO_ROOT / "daodan/core"

from daodan.core.languages import SUPPORTED_EXTENSIONS, get_adapter  # noqa: E402
from read_manifest import read_manifest  # noqa: E402

THEME_CSS = textwrap.dedent(
    """\
    /* Ambient glow for the dark theme. */
    .dark-ambient-glow {
      position: relative;
    }

    .dark #root > div:first-child {
      position: relative;
    }
    """
)

MODAL_CSS = textwrap.dedent(
    """\
    .terms-acceptance-modal {
      position: fixed;
      inset: 0;
      display: flex;
      flex-direction: column;
    }

    .terms-acceptance-modal__body {
      overflow-y: auto;
    }
    """
)


def write(directory: Path, rel: str, content: str) -> Path:
    path = directory / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return path


def parse(content: str, name: str = "sheet.scss"):
    return get_adapter("css").parse(content, name)


def symbols(result):
    return [(c.name, c.kind, c.line_number, c.end_line) for c in result.classes]


def names(result):
    return [c.name for c in result.classes]


def styled(content: str, name: str):
    from daodan.core.languages.stylesheet import dialect_for, iter_styled_blocks, parse_sheet

    return [
        (node.selectors, [(d.property, d.value) for d in node.declarations])
        for node in iter_styled_blocks(parse_sheet(content, dialect_for(name)))
    ]


def scratch(test: unittest.TestCase, prefix: str) -> Path:
    tmp = Path(tempfile.mkdtemp(prefix=prefix))
    test.addCleanup(shutil.rmtree, tmp, True)
    return tmp


def xray(*args):
    """Invoke snapshot.py as the workflows do; return (code, combined output)."""
    proc = subprocess.run(
        [sys.executable, "-m", "daodan.core.snapshot", *[str(a) for a in args]],
        cwd=SCRIPTS.parents[1],
        capture_output=True,
        text=True,
    )
    return proc.returncode, proc.stdout + proc.stderr


class StylesheetRegistryTests(unittest.TestCase):
    def test_stylesheet_extensions_map_to_the_css_adapter(self):
        # Indented Sass is read as the SCSS its indentation implies, PostCSS sheets as CSS.
        for suffix in (".css", ".scss", ".sass", ".less", ".pcss", ".postcss"):
            self.assertEqual(SUPPORTED_EXTENSIONS.get(suffix), "css")

    def test_parse_file_dispatches_a_stylesheet(self):
        from daodan.core.ast_parser import parse_file

        result = parse_file(write(scratch(self, "xray-css-"), "theme.css", THEME_CSS))
        self.assertEqual(result.language, "css")
        self.assertTrue(result.notes[0].startswith("parser=stylesheet"), result.notes)


class StylesheetAdapterTests(unittest.TestCase):
    def test_each_top_level_rule_is_a_symbol_with_an_exact_span(self):
        self.assertEqual(symbols(parse(THEME_CSS, "theme.css")), [
            (".dark-ambient-glow", "rule", 2, 4),
            (".dark #root > div:first-child", "rule", 6, 8),
        ])

    def test_an_at_rule_encloses_its_rules_under_qualified_names(self):
        source = textwrap.dedent(
            """\
            @media (max-width: 600px) {
              .a { color: red; }
              .b,
              .c { color: blue; }
            }
            """
        )
        self.assertEqual(symbols(parse(source, "m.css")), [
            ("@media (max-width: 600px)", "at-rule", 1, 5),
            ("@media (max-width: 600px) { .a }", "rule", 2, 2),
            ("@media (max-width: 600px) { .b, .c }", "rule", 3, 4),
        ])

    def test_nesting_is_flattened_into_the_selector_it_applies_as(self):
        source = textwrap.dedent(
            """\
            .card {
              color: red;
              &:hover { color: blue; }
              .title, &__body { margin: 0; }
              > .icon { width: 1px; }
              @media (min-width: 10px) {
                .x { top: 0; }
              }
            }
            .a, .b {
              .c { color: red; }
            }
            """
        )
        rule_names = [name for name, kind, _, _ in symbols(parse(source)) if kind == "rule"]
        self.assertEqual(rule_names, [
            ".card",
            ".card:hover",
            ".card .title, .card__body",
            ".card > .icon",
            "@media (min-width: 10px) { .card .x }",
            ".a, .b",
            ".a .c, .b .c",
        ])

    def test_native_css_nesting_substitutes_the_parent_list_once(self):
        # CSS Nesting gives `&` the meaning of :is(<parent list>); Sass substitutes each parent.
        source = ".a, .b {\n  & + & { position: relative; }\n}\n"
        self.assertEqual(names(parse(source, "n.css")), [".a, .b", ":is(.a, .b) + :is(.a, .b)"])
        self.assertEqual(names(parse(source, "n.scss")), [".a, .b", ".a + .a, .b + .b"])

    def test_strings_comments_urls_and_interpolation_do_not_break_blocks(self):
        source = textwrap.dedent(
            """\
            .a::before { content: "}{;"; }
            /* .ghost { color: red; } */
            // .ghost2 { color: red; }
            .b { background: url(data:image/png;base64,AAA//BBB); }
            .c-#{$name} { color: red; }
            .d { color: red }
            """
        )
        self.assertEqual(symbols(parse(source)), [
            (".a::before", "rule", 1, 1),
            (".b", "rule", 4, 4),
            (".c-#{$name}", "rule", 5, 5),
            (".d", "rule", 6, 6),
        ])

    def test_a_comment_inside_parentheses_does_not_swallow_the_rest_of_the_file(self):
        rule = ".dark #root > div:first-child {\n  position: relative;\n}\n"
        for comment in ("// above toasts (see _toast.scss", "// above toasts /* legacy"):
            with self.subTest(comment=comment):
                source = f"$z: (\n  modal: 100, {comment}\n  toast: 50,\n);\n" + rule
                self.assertEqual(symbols(parse(source, "theme.scss")), [
                    ("$z", "variable", 1, 4),
                    (".dark #root > div:first-child", "rule", 5, 7),
                ])
        source = ".a { background: image-set(url(//cdn.example.com/a.png) 1x); }\n.b { color: red; }\n"
        self.assertEqual(names(parse(source, "u.scss")), [".a", ".b"])

    def test_a_byte_order_mark_is_not_part_of_the_first_statement(self):
        result = parse('\ufeff@use "variables";\n.page { margin: 0; }\n', "main.scss")
        self.assertEqual([(i.module, i.is_internal) for i in result.imports], [("./variables", True)])
        media = parse("\ufeff@media (max-width: 600px) {\n  #app > div { overflow: hidden; }\n}\n", "bp.css")
        self.assertEqual(symbols(media), [
            ("@media (max-width: 600px)", "at-rule", 1, 3),
            ("@media (max-width: 600px) { #app > div }", "rule", 2, 2),
        ])

    def test_html_comment_delimiters_are_discarded(self):
        self.assertEqual(names(parse("<!--\n.a { x: y; }\n-->\n.b { x: y; }\n", "c.css")), [".a", ".b"])

    def test_a_repeated_selector_keeps_one_symbol_per_occurrence(self):
        source = ".dup {\n  color: red;\n}\n.middle {\n  color: green;\n}\n.dup {\n  margin: 0;\n}\n"
        self.assertEqual(symbols(parse(source, "a.css")), [
            (".dup", "rule", 1, 3),
            (".middle", "rule", 4, 6),
            (".dup (2)", "rule", 7, 9),
        ])

    def test_definitions_and_keyframes_are_not_applied_rules(self):
        source = textwrap.dedent(
            """\
            @mixin center($w) {
              .inner { margin: auto; }
            }
            @function double($n) { @return $n * 2; }
            @keyframes spin {
              from { transform: rotate(0); }
              to { transform: rotate(360deg); }
            }
            .e { @include center(1px); }
            """
        )
        result = parse(source)
        self.assertEqual(
            [(f.name, f.line_number, f.end_line) for f in result.functions],
            [("center", 1, 3), ("double", 4, 4)],
        )
        self.assertEqual([p.name for p in result.functions[0].parameters], ["$w"])
        self.assertEqual(symbols(result), [
            ("@keyframes spin", "at-rule", 5, 8),
            (".e", "rule", 9, 9),
        ])

    def test_imports_custom_properties_variables_and_class_names(self):
        source = textwrap.dedent(
            """\
            @use "sass:math";
            @use "variables" as v;
            @import url("./reset.css") screen;
            @import 'https://fonts.example.com/inter.css';
            $gap: 4px;
            :root { --brand: #fff; }
            .btn-primary, #app .x { color: var(--brand); }
            """
        )
        result = parse(source)
        self.assertEqual([(i.module, i.is_internal) for i in result.imports], [
            ("sass:math", False),
            ("./variables", True),
            ("./reset.css", True),
            ("https://fonts.example.com/inter.css", False),
        ])
        self.assertEqual(result.constants, ["$gap", "--brand"])
        self.assertEqual(result.exported_symbols, ["btn-primary", "app", "x"])
        # A top-level variable is a symbol, so editing its value is a change.
        self.assertIn(("$gap", "variable", 5, 5), symbols(result))

    def test_every_class_and_id_of_a_compound_is_exported(self):
        source = textwrap.dedent(
            """\
            .btn.active { color: red; }
            div.foo { x: y; }
            a#main { x: y; }
            .card { &.is-open { x: y; } }
            html.dark #root > div { x: y; }
            """
        )
        self.assertEqual(
            parse(source, "s.scss").exported_symbols,
            ["btn", "active", "foo", "main", "card", "is-open", "dark", "root"],
        )

    def test_escaped_class_names_are_exported_decoded(self):
        source = "\n".join([
            r".md\:hover\:bg-red-500:hover { x: y; }",
            r".-mt-\[3px\] { x: y; }",
            r".\32xl\:p-4 { x: y; }",
            r".\!mt-0 { x: y; }",
            r".\[mask-type\:luminance\] { x: y; }",
        ]) + "\n"
        self.assertEqual(
            parse(source, "t.css").exported_symbols,
            ["md:hover:bg-red-500", "-mt-[3px]", "2xl:p-4", "!mt-0", "[mask-type:luminance]"],
        )

    def test_interpolated_names_and_guards_export_nothing_invented(self):
        scss = "@each $k in a, b {\n  .icon-#{$k} { x: y; }\n}\n@for $i from 1 through 3 { .m-#{$i} { x: y; } }\n"
        self.assertEqual(parse(scss, "s.scss").exported_symbols, [])
        less = ".col-@{i} { x: y; }\n.guard when (@mode = #fff) { x: y; }\n"
        result = parse(less, "s.less")
        self.assertEqual(result.exported_symbols, ["guard"])
        self.assertEqual(names(result), [".col-@{i}", ".guard"])

    def test_an_ampersand_inside_a_string_is_text(self):
        source = '.a {\n  [title="R&D"] { x: y; }\n  &[data-x="&"] { x: y; }\n}\n'
        self.assertEqual(names(parse(source, "s.scss")), [".a", '.a [title="R&D"]', '.a[data-x="&"]'])

    def test_interpolated_parent_and_at_root_queries_resolve_as_sass_does(self):
        self.assertEqual(names(parse(".card {\n  #{&}__elem { x: y; }\n}\n", "s.scss")), [".card", ".card .card__elem"])
        source = ".a {\n  @media (x) {\n    @at-root (without: media) {\n      .b { top: 0; }\n    }\n  }\n}\n"
        self.assertEqual(names(parse(source, "s.scss")), [".a", ".a .b"])

    def test_sass_nested_properties_become_declarations_of_the_rule(self):
        source = ".info {\n  margin: auto {\n    bottom: 10px;\n  }\n}\n.panel {\n  overflow: {\n    y: auto;\n  }\n}\n"
        self.assertEqual(names(parse(source, "s.scss")), [".info", ".panel"])
        self.assertEqual(styled(source, "s.scss"), [
            ([".info"], [("margin", "auto"), ("margin-bottom", "10px")]),
            ([".panel"], [("overflow-y", "auto")]),
        ])

    def test_less_variables_mixins_and_imports(self):
        source = textwrap.dedent(
            """\
            @import (reference) "base.less";
            @primary: #333;
            .bordered(@width) { border: @width solid @primary; }
            .box { .bordered(2px); }
            """
        )
        result = parse(source, "theme.less")
        self.assertEqual([(i.module, i.is_internal) for i in result.imports], [("./base.less", True)])
        self.assertEqual(result.constants, ["@primary"])
        self.assertEqual([f.name for f in result.functions], [".bordered"])
        self.assertEqual(symbols(result), [
            ("@primary", "variable", 2, 2),
            (".box", "rule", 4, 4),
        ])

    def test_a_guarded_less_mixin_keeps_its_parameters_apart_from_the_guard(self):
        result = parse(".m(@a) when (iscolor(@a)) { color: @a; }\n", "s.less")
        self.assertEqual([(f.name, [p.name for p in f.parameters]) for f in result.functions], [(".m", ["@a"])])

    def test_less_detached_rulesets_are_variables_that_style_nothing_where_defined(self):
        source = "@detached: {\n  background: red;\n  .inner { position: fixed; }\n};\n.top {\n  @detached();\n}\n"
        result = parse(source, "s.less")
        self.assertEqual(symbols(result), [("@detached", "variable", 1, 4), (".top", "rule", 5, 7)])
        self.assertEqual(result.constants, ["@detached"])
        self.assertEqual(styled(source, "s.less"), [([".top"], [])])
        self.assertEqual(styled(".top {\n  @r: { position: fixed; };\n  @r();\n}\n", "s.less"), [([".top"], [])])

    def test_a_custom_property_may_hold_a_block(self):
        result = parse(":root {\n  --x: {a: b};\n  --y: ;\n  --z:{};\n}\n", "s.css")
        self.assertEqual(result.constants, ["--x", "--y", "--z"])
        self.assertEqual(symbols(result), [(":root", "rule", 1, 5)])

    def test_layers_register_their_parents_and_anonymous_layers_stay_distinct(self):
        from daodan.core.languages.stylesheet import parse_sheet

        source = "@layer a.b, c;\n@layer c { .x { top: 0; } }\n@layer a { .y { top: 0; } }\n"
        self.assertEqual(parse_sheet(source, "css").layers, ["a", "a.b", "c"])
        minified = "@layer{#root>div{position:relative}}@layer{.modal{position:fixed}}"
        self.assertEqual(len(parse_sheet(minified, "css").layers), 2)

    def test_tailwind_is_detected_and_its_import_is_a_package(self):
        from daodan.core.languages.stylesheet import parse_sheet

        v4 = parse_sheet('@import "tailwindcss";\n@import "./theme.css";\n', "css")
        self.assertEqual(v4.tailwind, "v4")
        self.assertEqual([(i.module, i.is_internal) for i in v4.imports], [("tailwindcss", False), ("./theme.css", True)])
        self.assertEqual(parse_sheet("@tailwind base;\n@tailwind utilities;\n", "css").tailwind, "v3")
        self.assertIsNone(parse_sheet(".a { color: red; }\n", "css").tailwind)

    def test_at_root_still_resolves_the_parent_reference(self):
        source = ".card {\n  @at-root {\n    &__title { position: fixed; }\n  }\n  @at-root #{&}__body { top: 0; }\n  @at-root &__foot { top: 0; }\n  @at-root .plain { top: 0; }\n}\n"
        result = parse(source, "s.scss")
        self.assertEqual(names(result), [".card", ".card__title", ".card__body", ".card__foot", ".plain"])
        self.assertEqual(result.exported_symbols, ["card", "card__title", "card__body", "card__foot", "plain"])

    def test_at_root_queries_decide_the_layer_too(self):
        from daodan.core.languages.stylesheet import iter_styled_blocks, parse_sheet

        source = "@layer base {\n  .x {\n    @at-root (without: all) {\n      .a { top: 0; }\n    }\n    @at-root {\n      .b { top: 0; }\n    }\n  }\n}\n"
        layers = {tuple(node.selectors): node.layer for node in iter_styled_blocks(parse_sheet(source, "scss"))}
        self.assertEqual((layers[(".a",)], layers[(".b",)], layers[(".x",)]), (None, "base", "base"))

    def test_bracketed_lists_and_custom_properties_keep_their_comments_straight(self):
        rule = ".dark #root > div:first-child {\n  position: relative;\n}\n"
        self.assertEqual(names(parse("$bp: [sm, // phones (portrait\n md];\n" + rule, "t.scss")), ["$bp", ".dark #root > div:first-child"])
        one_line = ":root { --cdn: //cdn.example.com; } .dark #root > div { position: relative; }\n"
        self.assertEqual(names(parse(one_line, "t.scss")), [":root", ".dark #root > div"])
        self.assertEqual(parse(":root {\n  --cdn: //cdn.example.com;\n  --brand: red;\n}\n", "t.scss").constants, ["--cdn", "--brand"])

    def test_a_custom_property_block_may_follow_other_tokens_and_hold_comments(self):
        first = parse(":root {\n  --x: foo { a: b };\n}\n.b { top: 0 }\n", "a.css")
        self.assertEqual((first.constants, names(first)), (["--x"], [":root", ".b"]))
        second = parse(":root {\n  --x: { /* } */ a: b };\n  --y: 1;\n}\n.b { top: 0 }\n", "a.css")
        self.assertEqual((second.constants, symbols(second)), (["--x", "--y"], [(":root", "rule", 1, 4), (".b", "rule", 5, 5)]))

    def test_plain_css_drops_declarations_and_media_blocks_containing_double_slash(self):
        from daodan.core.languages.stylesheet import iter_styled_blocks, parse_sheet

        source = "#root > div {\n  position: relative // was fixed\n}\n@media // x (min-width: 1px) {\n  #root > nav { overflow: hidden; }\n}\n.ok { background: url(//cdn/a.png); }\n"
        self.assertEqual(
            [(node.selectors, [(d.property, d.value) for d in node.declarations]) for node in iter_styled_blocks(parse_sheet(source, "css"))],
            [(["#root > div"], []), ([".ok"], [("background", "url(//cdn/a.png)")])],
        )

    def test_a_suffix_never_collides_with_a_real_name(self):
        source = "@include columns {\n  .x { top: 0 }\n}\n@include columns {\n  .y { top: 0 }\n}\n.z { top: 0 }\n@include columns (2) {\n  .w { top: 0 }\n}\n"
        top = [name for name, kind, _, _ in symbols(parse(source, "g.scss")) if kind == "at-rule"]
        self.assertEqual(top, ["@include columns", "@include columns (3)", "@include columns (2)"])

    def test_class_names_may_start_with_two_hyphens_or_a_non_ascii_letter(self):
        source = ".--modifier { top: 0 }\n.card { &.--active { top: 0 } }\n.caf\u00e9 { top: 0 }\n.\u65e5\u672c { top: 0 }\n"
        self.assertEqual(parse(source, "e.scss").exported_symbols, ["--modifier", "card", "--active", "caf\u00e9", "\u65e5\u672c"])
        self.assertEqual(parse(".\\D800 x { top: 0 }\n", "e.css").exported_symbols, ["\ufffdx"])

    def test_import_layers_declare_their_order(self):
        from daodan.core.languages.stylesheet import parse_sheet

        sheet = parse_sheet('@import "reset.css" layer(base);\n@import url(theme.css) layer;\n@layer components { .a { top: 0 } }\n@layer base { .b { top: 0 } }\n', "css")
        self.assertEqual(sheet.layers, ["base", "(anonymous layer 1)", "components"])
        self.assertFalse(sheet.imports_before_layers)

    def test_counting_and_comments_follow_the_dialect_of_the_path(self):
        adapter = get_adapter("css")
        source = ".a { color: red; }\n// .legacy { position: fixed; }\n.b { top: 0; }\n"
        self.assertEqual((adapter.extract_comments(source, "a.css"), adapter.strip_comments_and_blanks(source, "a.css")), ([], 3))
        self.assertEqual((len(adapter.extract_comments(source, "a.scss")), adapter.strip_comments_and_blanks(source, "a.scss")), (1, 2))

    def test_comments_and_code_lines(self):
        adapter = get_adapter("css")
        comments = adapter.extract_comments(THEME_CSS + ".x { color: red; } // trailing\n", "theme.scss")
        self.assertEqual(
            [(c.line_number, c.text, c.is_block, c.is_inline) for c in comments],
            [(1, "Ambient glow for the dark theme.", True, False), (9, "trailing", False, True)],
        )
        self.assertEqual(adapter.strip_comments_and_blanks(THEME_CSS), 6)


class TailwindApplyTests(unittest.TestCase):
    """`@apply` inlines a utility's declarations into the rule, at the rule's specificity."""

    def declarations(self, source):
        from daodan.core.languages.stylesheet import iter_styled_blocks, parse_sheet

        return [
            (d.property, d.value, d.important, d.line, d.condition)
            for node in iter_styled_blocks(parse_sheet(source, "css"))
            for d in node.declarations
        ]

    def test_layout_utilities_become_declarations(self):
        source = ".m {\n  @apply fixed inset-0 z-50 bg-background flex flex-col overflow-y-auto h-[100dvh] !overflow-hidden;\n}\n"
        self.assertEqual(self.declarations(source), [
            ("position", "fixed", False, 2, ""),
            ("inset", "0", False, 2, ""),
            ("display", "flex", False, 2, ""),
            ("overflow-y", "auto", False, 2, ""),
            ("height", "100dvh", False, 2, ""),
            ("overflow", "hidden", True, 2, ""),
        ])

    def test_variants_trailing_important_transforms_and_filters(self):
        source = ".x {\n  @apply dark:relative md:hidden fixed! -translate-x-1/2 transform-none backdrop-blur-sm;\n}\n"
        self.assertEqual(self.declarations(source), [
            ("position", "relative", False, 2, "dark"),
            ("display", "none", False, 2, "md"),
            ("position", "fixed", True, 2, ""),
            ("transform", "-translate-x-1/2", False, 2, ""),
            ("transform", "none", False, 2, ""),
            ("backdrop-filter", "backdrop-blur-sm", False, 2, ""),
        ])

    def test_utilities_that_set_nothing_the_scan_reads_are_not_invented(self):
        source = ".x {\n  @apply translate-none rotate-none scale-none perspective-origin-center inset-shadow-sm inset-ring-2 h-(--modal-h) will-change-[transform] contain-[paint];\n}\n"
        self.assertEqual(self.declarations(source), [
            ("translate", "none", False, 2, ""),
            ("rotate", "none", False, 2, ""),
            ("scale", "none", False, 2, ""),
            ("height", "var(--modal-h)", False, 2, ""),
            ("will-change", "transform", False, 2, ""),
            ("contain", "paint", False, 2, ""),
        ])

    def test_the_declaration_names_the_utility_it_came_from(self):
        from daodan.core.languages.stylesheet import iter_styled_blocks, parse_sheet

        node = next(iter_styled_blocks(parse_sheet(".m { @apply fixed; }\n", "css")))
        self.assertEqual(node.declarations[0].origin, "@apply fixed")


class StylesheetSnapshotTests(unittest.TestCase):
    def setUp(self):
        self.src = scratch(self, "xray-css-snapshot-") / "src"
        write(self.src, "styles/theme.css", THEME_CSS)
        write(self.src, "styles/_variables.scss", "$gap: 4px;\n")
        write(self.src, "styles/main.scss", '@use "variables";\n.page { margin: $gap; }\n')
        write(self.src, "styles/dup.css", ".dup {\n  color: red;\n}\n.middle {\n  color: green;\n}\n.dup {\n  margin: 0;\n}\n")
        from daodan.core import snapshot

        self.snapshot = snapshot
        self.manifest = read_manifest(self.src)

    def key(self, suffix):
        return next(k for k in self.manifest["files"] if k.endswith(suffix))

    def changes(self):
        files = self.snapshot.compare_files(self.manifest, self.src)
        found = self.snapshot.compare_symbols(self.manifest, files)
        index = self.snapshot.build_import_index(self.manifest, files, found)
        return found, self.snapshot.blast_radius(index, files, found)

    def test_every_rule_is_a_manifest_symbol(self):
        entry = self.manifest["files"][self.key("styles/theme.css")]
        self.assertEqual(entry["language"], "css")
        rule = entry["symbols"][".dark #root > div:first-child"]
        self.assertEqual((rule["kind"], rule["start"], rule["end"]), ("rule", 6, 8))

    def test_editing_one_rule_changes_only_that_rule(self):
        (self.src / "styles/theme.css").write_text(
            THEME_CSS.replace(
                ".dark #root > div:first-child {\n  position: relative;",
                ".dark #root > div:first-child {\n  position: static;",
            ),
            encoding="utf-8",
        )
        found, _ = self.changes()
        self.assertEqual([item["symbol"] for item in found["changed"]], [".dark #root > div:first-child"])

    def test_editing_a_rule_between_two_repeats_changes_only_that_rule(self):
        path = self.src / "styles/dup.css"
        path.write_text(path.read_text(encoding="utf-8").replace("green", "lime"), encoding="utf-8")
        found, _ = self.changes()
        self.assertEqual([item["symbol"] for item in found["changed"]], [".middle"])

    def test_a_sass_partial_puts_its_importer_in_the_radius(self):
        (self.src / "styles/_variables.scss").write_text("$gap: 8px;\n", encoding="utf-8")
        _, importers = self.changes()
        self.assertTrue(
            any(entry["file"].endswith("styles/main.scss") for entry in importers), importers
        )

    def test_a_multi_line_variable_spans_to_its_semicolon(self):
        (self.src / "styles/_variables.scss").write_text("$gap: (\n  sm: 4px,\n  md: 8px,\n);\n", encoding="utf-8")
        self.manifest = read_manifest(self.src)
        entry = self.manifest["files"][self.key("styles/_variables.scss")]
        self.assertEqual((entry["symbols"]["$gap"]["start"], entry["symbols"]["$gap"]["end"]), (1, 4))
        (self.src / "styles/_variables.scss").write_text("$gap: (\n  sm: 4px,\n  md: 12px,\n);\n", encoding="utf-8")
        found, importers = self.changes()
        self.assertEqual([item["symbol"] for item in found["changed"]], ["$gap"])
        self.assertTrue(any(entry["file"].endswith("styles/main.scss") for entry in importers), importers)

    def test_a_minified_stylesheet_is_a_file_level_entry(self):
        rules = "".join(f".c{i}{{color:#{i:06x};margin:{i % 9}px}}" for i in range(1500))
        write(self.src, "public/app.min.css", rules)
        manifest = read_manifest(self.src)
        entry = next(v for k, v in manifest["files"].items() if k.endswith("public/app.min.css"))
        self.assertEqual((entry["language"], entry["symbols"]), ("css", {}))

    def test_a_stylesheet_import_prefers_its_own_partial_and_its_dialect(self):
        known = self.snapshot._by_basename([
            "styles/index.scss", "styles/_tokens.scss", "themes/kit/styles/tokens.scss",
            "styles/main.scss", "styles/x.css", "styles/_x.scss",
            "less/site.less", "less/vars.less", "less/vars.scss",
            "plain/site.css", "plain/theme.css", "plain/theme.scss",
        ])
        resolve = self.snapshot.resolve_module
        self.assertEqual(resolve("./tokens", "styles/index.scss", known), "styles/_tokens.scss")
        self.assertEqual(resolve("./x", "styles/main.scss", known), "styles/_x.scss")
        self.assertEqual(resolve("./vars", "less/site.less", known), "less/vars.less")
        self.assertEqual(resolve("./theme", "plain/site.css", known), "plain/theme.css")

    def test_stylesheet_resolution_is_only_for_stylesheet_importers(self):
        known = self.snapshot._by_basename([
            "src/App.tsx", "src/theme/index.ts", "src/theme.css", "src/_variables.scss",
            "app/__init__.py", "app/static/app.css", "tests/test_app.py",
            "styles/main.scss", "styles/_variables.scss",
        ])
        resolve = self.snapshot.resolve_module
        self.assertEqual(resolve("./theme", "src/App.tsx", known), "src/theme/index.ts")
        self.assertIsNone(resolve("./variables", "src/App.tsx", known))
        self.assertEqual(resolve("app", "tests/test_app.py", known), "app/__init__.py")
        self.assertEqual(resolve("./variables", "styles/main.scss", known), "styles/_variables.scss")


class StylesheetIncrementalRunTests(unittest.TestCase):
    """The diff, carry and check subcommands, run as the workflow runs them."""

    def setUp(self):
        tmp = scratch(self, "xray-css-run-")
        self.tree, self.parent, self.run = tmp / "tree", tmp / "parent", tmp / "run"
        (self.parent / "snapshot").mkdir(parents=True)
        write(self.parent, "state.json", '{"status": "complete"}')

    def snapshot_parent(self):
        code, out = xray("write", self.tree, "--format", "json", "--out", self.parent / "snapshot" / "manifest.json")
        self.assertEqual(code, 0, out)

    def test_the_publication_gate_accepts_a_quoted_stylesheet_citation(self):
        write(self.tree, "theme.css", ".a {\n  color: red;\n}\n")
        self.snapshot_parent()
        write(self.tree, "theme.css", ".a {\n  color: red;\n}\n.center {\n  margin: 0;\n}\n@media (max-width: 600px) {\n  .card { margin: 0; }\n}\n")
        self.assertEqual(xray("diff", self.parent, self.tree, "--out", self.run)[0], 0)
        self.assertEqual(xray("carry", self.parent, self.run)[0], 0)
        code, out = xray("check", self.run)
        self.assertNotEqual(code, 0, out)
        write(self.run, "01-structure.md", (
            "# Structure\n\n"
            "- `theme.css::.center` centers content at theme.css:4.\n"
            "- `theme.css::@media (max-width: 600px)` holds `theme.css::@media (max-width: 600px) { .card }` at theme.css:7.\n"
        ))
        code, out = xray("check", self.run)
        self.assertEqual(code, 0, out)

    def test_a_quoted_citation_of_a_changed_rule_is_marked_stale(self):
        write(self.tree, "theme.css", ".dark #root > div:first-child {\n  position: relative;\n}\n.modal {\n  position: fixed;\n}\n")
        write(self.tree, "util.py", "def helper():\n    return 1\n")
        write(self.parent, "03-flows.md", (
            "# Flows\n\n"
            "- Root override: `theme.css::.dark #root > div:first-child`.\n"
            "- The modal is fixed: `theme.css::.modal`.\n"
            "- Helper: `util.py::helper`.\n"
        ))
        self.snapshot_parent()
        write(self.tree, "theme.css", ".dark #root > div:first-child {\n  position: static;\n}\n.modal {\n  position: absolute;\n}\n")
        self.assertEqual(xray("diff", self.parent, self.tree, "--out", self.run)[0], 0)
        claims = json.loads((self.run / "changes.json").read_text(encoding="utf-8"))["claims"]
        self.assertEqual({(c["line"], c["reason"]) for c in claims}, {(3, "symbol-changed"), (4, "symbol-changed")})

    def test_a_quoted_selector_is_not_also_cited_by_its_leading_word(self):
        from daodan.core import snapshot

        self.assertEqual(
            snapshot.cited_symbols("See `theme.css::body > div` and `svc.py::Service.run`."),
            [("svc.py", "Service.run"), ("theme.css", "body > div")],
        )
        write(self.tree, "theme.css", "body > div {\n  position: relative;\n}\n")
        self.snapshot_parent()
        write(self.tree, "theme.css", "body > div {\n  position: relative;\n}\nbody {\n  overflow: hidden;\n}\n")
        self.assertEqual(xray("diff", self.parent, self.tree, "--out", self.run)[0], 0)
        self.assertEqual(xray("carry", self.parent, self.run)[0], 0)
        write(self.run, "02-interfaces.md", "# Interfaces\n\n- `theme.css::body > div` at theme.css:1.\n")
        code, out = xray("check", self.run)
        self.assertNotEqual(code, 0, out)
        self.assertIn("theme.css::body", out)

    def test_a_symbol_citation_into_a_file_level_stylesheet_falls_back_to_the_file(self):
        rules = "".join(f".m{i}{{color:red}}" for i in range(2000))
        write(self.tree, "public/app.min.css", rules)
        write(self.parent, "01-structure.md", "# S\n\n- Symbol only: `app.min.css::.m5` in `public/app.min.css`.\n")
        self.snapshot_parent()
        write(self.tree, "public/app.min.css", rules.replace(".m5{color:red}", ".m5{position:fixed}"))
        self.assertEqual(xray("diff", self.parent, self.tree, "--out", self.run)[0], 0)
        claims = json.loads((self.run / "changes.json").read_text(encoding="utf-8"))["claims"]
        self.assertEqual([(c["line"], c["reason"]) for c in claims], [(3, "file-modified")])

    def test_a_pipe_in_a_symbol_does_not_break_the_changes_table(self):
        write(self.tree, "a.css", 'svg|rect, [lang|="en"] {\n  fill: red;\n}\n')
        self.snapshot_parent()
        write(self.tree, "a.css", 'svg|rect, [lang|="en"] {\n  fill: blue;\n}\n')
        self.assertEqual(xray("diff", self.parent, self.tree, "--out", self.run)[0], 0)
        table = (self.run / "changes.md").read_text(encoding="utf-8")
        self.assertIn(r"svg\|rect", table)
        self.assertNotIn("`svg|rect", table)


class StylesheetScaleTests(unittest.TestCase):
    def test_many_custom_properties_and_one_line_comments_parse_in_linear_time(self):
        tokens = ":root{\n" + "".join(f"  --token-{i}: {i}px;\n" for i in range(40000)) + "}\n"
        comments = "".join(f"/*c{i}*/.a{i}{{x:y}}" for i in range(40000))
        for label, source in (("tokens", tokens), ("comments", comments)):
            with self.subTest(case=label):
                start = time.perf_counter()
                parse(source, "t.css")
                self.assertLess(time.perf_counter() - start, 8.0)

    def test_a_long_top_level_selector_list_parses_in_linear_time(self):
        source = ",\n".join(f".icon-{i}" for i in range(8000)) + " { display: inline-block; }\n"
        start = time.perf_counter()
        parse(source, "i.css")
        self.assertLess(time.perf_counter() - start, 5.0)

    def test_deep_nesting_does_not_exhaust_the_stack(self):
        source = "".join(f".l{i} {{\n" for i in range(1200)) + "x: y;\n" + "}\n" * 1200
        self.assertEqual(len(parse(source, "d.scss").classes), 1200)


class NeighbourScriptTests(unittest.TestCase):
    def test_a_hyphenated_class_name_is_a_valid_usage_symbol(self):
        from daodan.core import usage_finder

        self.assertEqual(usage_finder.validate_symbol("dark-ambient-glow"), "dark-ambient-glow")
        with self.assertRaises(ValueError):
            usage_finder.validate_symbol("-rf")

    def test_usages_are_found_in_markup_and_matched_literally(self):
        from daodan.core import usage_finder

        tmp = scratch(self, "xray-css-usage-")
        write(tmp, "Glow.vue", '<template><div class="dark-ambient-glow"></div></template>\n')
        write(tmp, "app.component.html", '<div class="dark-ambient-glow"></div>\n')
        write(tmp, "B.tsx", 'export const B = () => <div className="w-125" />;\n')
        found = {Path(u.file_path).name for u in usage_finder.find_usages_with_grep("dark-ambient-glow", [tmp])}
        self.assertEqual(found, {"Glow.vue", "app.component.html"})
        self.assertEqual(usage_finder.find_usages_with_grep("w-1.5", [tmp]), [])

    def test_a_class_name_usage_search_cannot_refuse_does_not_abort_the_analysis(self):
        from daodan.core.analyze_file import analyze_single_file, format_as_markdown

        tmp = scratch(self, "xray-css-analyze-")
        path = write(tmp, "src/tw.css", ".-mt-4 { margin-top: -1rem; }\n.md\\:flex { display: flex; }\n.card { color: red; }\n")
        result = analyze_single_file(path, find_usages=True, project_root=tmp)
        self.assertIn("error", result["usages"]["-mt-4"])
        self.assertIn("count", result["usages"]["card"])
        self.assertIn("card", format_as_markdown(result))

    def test_a_stylesheet_is_analyzed_but_never_rewritten(self):
        from daodan.core.comment_rewriter import CommentRewriter, CommentRewriterError

        path = write(scratch(self, "xray-css-comments-"), "theme.css", THEME_CSS)
        self.assertEqual(len(CommentRewriter().analyze_file(path).comments), 1)
        with self.assertRaises(CommentRewriterError):
            CommentRewriter().rewrite_file(path, dry_run=True)


    def test_a_stylesheet_verification_marker_is_validated_against_its_rules(self):
        from daodan.core.doc_review import DocReviewer

        tmp = scratch(self, "xray-css-markers-")
        write(tmp, "src/modal.css", ".modal {\n  position: fixed;\n}\n@media (max-width: 600px) {\n  .modal { inset: 0; }\n}\n")
        write(tmp, "docs/modal.md", (
            "Fixed [VERIFIED: modal.css::.modal], narrow [VERIFIED: modal.css::@media (max-width: 600px) { .modal }], "
            "gone [VERIFIED: modal.css::.gone].\n"
        ))
        statuses = [v.status for v in DocReviewer(str(tmp)).validate_markers("docs/")]
        self.assertEqual(statuses, ["valid", "valid", "stale_symbol"])

    def test_a_marker_for_an_attribute_selector_is_read_whole(self):
        from daodan.core.doc_review import DocReviewer

        tmp = scratch(self, "xray-css-attr-markers-")
        write(tmp, "src/form.css", 'input[type="text"] {\n  border: 0;\n}\n[data-theme=dark] .x {\n  top: 0;\n}\n')
        write(tmp, "docs/m.md", '[VERIFIED: form.css::input[type="text"]] and [VALIDATED: form.css::[data-theme=dark] .x]\n')
        self.assertEqual([v.status for v in DocReviewer(str(tmp)).validate_markers("docs/")], ["valid", "valid"])

    def test_comment_analysis_reads_a_css_double_slash_as_code(self):
        from daodan.core.comment_rewriter import CommentRewriter

        path = write(scratch(self, "xray-css-dialect-"), "a.css", ".a { color: red; }\n// .legacy { position: fixed; }\n.b { top: 0; }\n")
        self.assertEqual(len(CommentRewriter().analyze_file(path).comments), 0)


if __name__ == "__main__":
    unittest.main()
