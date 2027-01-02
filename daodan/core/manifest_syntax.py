"""Source locations and literal declarations from the pinned grammars, without evaluating a project."""
from __future__ import annotations

from collections import defaultdict
from functools import partial
from pathlib import PurePosixPath
import xml.etree.ElementTree as ET
from xml.parsers import expat

from daodan.core.languages import _treesitter


def tree(language: str, text: str, *, strict: bool = True):
    """Return a root, its node text reader and its query function. Command readers check their own subtrees."""
    loaded = _treesitter.get_parser(language)
    if loaded is None and language in {"cmake", "dockerfile", "earthfile", "gomod", "scala", "git_config", "markdown", "ruby",
                                       "terraform", "zig", "groovy", "properties", "yaml"}:
        # These manifest grammars are outside the source-language catalog. Use the same verified pack.
        try:
            import tree_sitter_language_pack as pack

            with _treesitter._EPOCH_LOCK:
                if reason := _treesitter._ensure_grammars(pack):
                    raise ValueError(reason)
                loaded = (pack.get_parser(language), None)
        except Exception as exc:
            raise ValueError(f"the {language} grammar is unavailable: {exc}") from exc
    if loaded is None:
        error = ValueError if strict else LookupError
        raise error(f"the {language} grammar is not available")
    source = text.encode("utf-8")
    root = loaded[0].parse(source).root_node
    if strict and (error_detail := _treesitter.check_syntax_errors(root)):
        raise ValueError(f"{language}: {error_detail}")
    return root, partial(_treesitter.node_text, source_bytes=source), partial(_treesitter.nodes_of_types, language)


def xml(text: str):
    """Build the XML tree and retain the opening line of each element from the same Expat parse."""
    parser = expat.ParserCreate(namespace_separator="}")
    builder = ET.TreeBuilder()
    lines = {}

    def start(tag, attrs):
        element = builder.start(tag.rsplit("}", 1)[-1], attrs)
        lines[element] = parser.CurrentLineNumber

    parser.StartElementHandler = start
    parser.CharacterDataHandler = builder.data
    parser.EndElementHandler = lambda tag: builder.end(tag.rsplit("}", 1)[-1])
    parser.Parse(text, True)
    project = builder.close()
    return project, lines


# The format parser owns each fact. Use a location only for an unambiguous literal in the syntax tree.
_LOCATIONS = {
    ".toml": ("toml", ("bare_key", "quoted_key", "string")),
    ".json": ("json", ("string",)), ".jsonc": ("javascript", ("string",)),
    ".yaml": ("yaml", ("string_scalar", "single_quote_scalar", "double_quote_scalar")),
    ".gemspec": ("ruby", ("string_content",)), ".swift": ("swift", ("line_str_text",)),
    ".exs": ("elixir", ("atom", "quoted_content")), ".tf": ("terraform", ("template_literal",)),
    ".py": ("python", ("string_content",)), ".zon": ("zig", ("IDENTIFIER", "STRINGLITERALSINGLE")),
}


def literal_lines(path: str, text: str) -> dict[str, int]:
    """Ambiguous, computed or unavailable locations stay at file granularity."""
    file = PurePosixPath(path)
    suffix = ".gemspec" if file.name == "Gemfile" else file.suffix
    spec = _LOCATIONS.get(".yaml" if suffix == ".yml" else suffix)
    if not spec:
        return {}
    language, kinds = spec
    try:
        root, said, picked = tree(language, f"({text}\n)" if language == "javascript" else text)
    except ValueError:
        return {}
    sites = defaultdict(set)
    for node in picked(root, kinds):
        value = said(node).strip()
        if len(value) >= 2 and value[0] in ("'", '"') and value[-1] == value[0]:
            value = value[1:-1]
        if node.type == "atom":
            value = value.removeprefix(":")
        if value:
            site = (node.start_byte, node.start_point[0] + 1)
            sites[value].add(site)
            if language == "toml" and file.name == "pyproject.toml" and node.type == "string":
                from daodan.core.python_manifests import requirement
                parsed = requirement(value)
                if parsed:
                    sites[parsed.name].add(site)
    return {key: next(iter(lines))[1] for key, lines in sites.items() if len(lines) == 1}
