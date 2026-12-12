"""Source locations and literal declarations from the pinned grammars, without evaluating a project."""
from __future__ import annotations

from functools import partial
import xml.etree.ElementTree as ET
from xml.parsers import expat

from daodan.core.languages import _treesitter


def tree(language: str, text: str, *, strict: bool = True):
    """Return a root, its node text reader and its query function. Command readers check their own subtrees."""
    loaded = _treesitter.get_parser(language)
    if loaded is None and language in {"cmake", "git_config", "ruby", "terraform", "zig", "groovy", "properties"}:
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
