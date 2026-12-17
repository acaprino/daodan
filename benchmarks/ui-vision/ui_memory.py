"""In-memory UI state graph, local exact/fuzzy identity, incremental code novelty, and sibling families.

Implements the approved design in `docs/plans/esplorazione-ui-guidata-dall-ai/memoria-e-stati.md`:
1. Multi-state GUI graph (`StateNode`, `ActionEdge`, `StateGraph`) with complete per-control ledger;
2. Zero-token local state recognition: structural skeleton, action signature, control state vector,
   and fuzzy fallback with 64-bit text SimHash (default threshold 6) and 64-bit PNG dHash (default
   threshold 8), plus experimental threshold calibration;
3. Dual novelty (`gui_novelty` and `code_novelty`) with `"unknown"` when no recorder answered,
   idle background noise subtraction, and incremental host-side call joining via Daodan's
   `daodan.core.dynamic.app._join_control_calls` and `daodan.core.graph_algorithms.reachable`;
4. Repetitive sibling families (`k = 2` non-adjacent samples, `k_max = 3` on divergence)
   distinguishing recorder-backed `"duplicate"` from GUI-only `"presumed_duplicate"`.
"""
from __future__ import annotations

from collections.abc import Callable, Iterable, Mapping
from dataclasses import dataclass, field, replace
import hashlib
from pathlib import Path
import sqlite3
import struct
from typing import Literal
from urllib.parse import urlsplit
import zlib

from daodan.core import graph_algorithms

SIMHASH_THRESHOLD = 6
DHASH_THRESHOLD = 8
FAMILY_MIN_SIZE = 3
FAMILY_MIN_SAMPLES = 2
FAMILY_MAX_SAMPLES = 3

HEX_CHARS = frozenset("0123456789abcdefABCDEF")
ABORT_WORDS = frozenset({
    "cancel", "close", "back", "logout", "log out", "logoff", "sign out", "signout", "remove account",
})

CodeNovelty = bool | Literal["unknown"]
# What the recorder said about one gesture: no usable answer, an answer with no call, an answer with calls.
IntervalKind = Literal["absent", "empty", "verified"]
ContextKind = Literal["page", "window", "modal", "menu", "form_step"]
LedgerStatus = Literal[
    "pending",
    "explored",
    "blocked",
    "duplicate",
    "presumed_duplicate",
    "no_visible_change",
    "failed",
]
MatchKind = Literal["new", "exact", "fuzzy"]
ControlKey = tuple[str, str, str, str]
FamilyKey = tuple[str, str, str, str, str]


def _is_dynamic_segment(segment: str) -> bool:
    if not segment:
        return False
    if segment.isdigit():
        return True
    if len(segment) == 36 and segment.count("-") == 4:
        compact = segment.replace("-", "")
        return len(compact) == 32 and all(ch in HEX_CHARS for ch in compact)
    return len(segment) >= 16 and all(ch in HEX_CHARS for ch in segment)


def normalize_route(location: str) -> str:
    """Strip query/fragment and canonicalize numeric, UUID, or long-hex path segments to `:id`."""
    if not location:
        return ""
    try:
        raw_path = urlsplit(location).path or "/"
    except ValueError:
        # A malformed URL must never alias a valid route.
        return ""
    parts = [":id" if _is_dynamic_segment(seg) else seg for seg in raw_path.split("/") if seg]
    return "/" + "/".join(parts) if parts else "/"


def _label_shape(name: str) -> str:
    tokens = "".join(ch.lower() if ch.isalnum() else " " for ch in name).split()
    return " ".join(":n" if tok.isdigit() else tok for tok in tokens)


def normalize_text_tokens(text: str) -> list[str]:
    """Extract lowercase alphanumeric tokens while dropping volatile pure-digit counters/timestamps."""
    words = [tok for tok in "".join(ch.lower() if ch.isalnum() else " " for ch in text).split() if not tok.isdigit()]
    shingles = [f"{words[i]}_{words[i + 1]}" for i in range(len(words) - 1)]
    return words + shingles


def simhash64(text: str) -> int:
    """Charikar (2002) 64-bit SimHash over normalized text tokens using stdlib `blake2b`.

    Evaluated third-party `simhash` package: omitted because it is not in `pyproject.toml`
    and stdlib `hashlib.blake2b` computes the exact 64-bit token projection in 14 lines.
    """
    tokens = normalize_text_tokens(text)
    if not tokens:
        return 0
    weights = [0] * 64
    for token in tokens:
        digest = int.from_bytes(hashlib.blake2b(token.encode("utf-8"), digest_size=8).digest(), "big")
        for bit in range(64):
            weights[bit] += 1 if (digest >> bit) & 1 else -1
    result = 0
    for bit, score in enumerate(weights):
        if score > 0:
            result |= 1 << bit
    return result


def _paeth(left: int, above: int, upper_left: int) -> int:
    est = left + above - upper_left
    dl, da, dul = abs(est - left), abs(est - above), abs(est - upper_left)
    if dl <= da and dl <= dul:
        return left
    return above if da <= dul else upper_left


def _unfilter_png_rows(raw: bytes, width: int, height: int, stride: int, bpp: int) -> list[bytes] | None:
    expected = height * (1 + stride)
    if len(raw) < expected:
        return None
    rows: list[bytes] = []
    prev = bytes(stride)
    offset = 0
    for _ in range(height):
        kind = raw[offset]
        line = bytearray(raw[offset + 1 : offset + 1 + stride])
        offset += 1 + stride
        if kind == 1:
            for i in range(bpp, stride):
                line[i] = (line[i] + line[i - bpp]) & 0xFF
        elif kind == 2:
            for i in range(stride):
                line[i] = (line[i] + prev[i]) & 0xFF
        elif kind == 3:
            for i in range(stride):
                left = line[i - bpp] if i >= bpp else 0
                line[i] = (line[i] + ((left + prev[i]) >> 1)) & 0xFF
        elif kind == 4:
            for i in range(stride):
                left = line[i - bpp] if i >= bpp else 0
                ul = prev[i - bpp] if i >= bpp else 0
                line[i] = (line[i] + _paeth(left, prev[i], ul)) & 0xFF
        elif kind != 0:
            return None
        prev = bytes(line)
        rows.append(prev)
    return rows


def _is_strict_int(value: object) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _read_png_chunks(png: bytes) -> tuple[int, int, int, bytes, bytes] | None:
    if not 33 <= len(png) <= 128 * 1024 or not png.startswith(b"\x89PNG\r\n\x1a\n"):
        return None
    pos = 8
    width = height = bit_depth = color_type = interlace = -1
    palette = b""
    idat = bytearray()
    while pos + 8 <= len(png):
        length, chunk_type = struct.unpack_from(">I4s", png, pos)
        pos += 8
        if pos + length + 4 > len(png):
            return None
        payload = png[pos : pos + length]
        if zlib.crc32(chunk_type + payload) != struct.unpack_from(">I", png, pos + length)[0]:
            return None
        pos += length + 4
        if chunk_type == b"IHDR" and length == 13:
            width, height, bit_depth, color_type, comp, filt, interlace = struct.unpack(">IIBBBBB", payload)
            if comp != 0 or filt != 0:
                return None
        elif chunk_type == b"PLTE":
            palette = payload
        elif chunk_type == b"IDAT":
            idat.extend(payload)
        elif chunk_type == b"IEND":
            if length or pos != len(png):
                return None
            break
    else:
        return None
    if width <= 0 or height <= 0 or bit_depth != 8 or interlace != 0 or not idat:
        return None
    return width, height, color_type, palette, bytes(idat)


def _png_luminance_grid(png: bytes) -> list[list[int]] | None:
    """Decode an 8-bit non-interlaced PNG into a 9x8 grid of cell means (luminance x 256), stdlib only.

    Evaluated `Pillow` and `imagehash`: neither is in Daodan's `pyproject.toml` dependencies.
    """
    parsed = _read_png_chunks(png)
    if parsed is None:
        return None
    width, height, color_type, palette, idat = parsed
    channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}.get(color_type)
    if channels is None or (color_type == 3 and len(palette) < 3):
        return None
    # Cap both the number of row objects and the decompressed byte count.
    if max(width, height) > 8192 or width * height > 2_097_152:
        return None
    expected = height * (1 + width * channels)
    try:
        decoder = zlib.decompressobj()
        raw = decoder.decompress(idat, expected + 1)
        if len(raw) != expected or not decoder.eof or decoder.unused_data:
            return None
    except zlib.error:
        return None
    rows = _unfilter_png_rows(raw, width, height, width * channels, channels)
    if rows is None:
        return None

    # dHash compares the mean of each cell (Krawetz 2013: shrink to 9x8, then compare neighbours).
    # One sampled pixel per cell saw 72 pixels of the crop and nothing between them.
    if color_type == 3:
        table = bytes(
            (77 * palette[i * 3] + 150 * palette[i * 3 + 1] + 29 * palette[i * 3 + 2]) >> 8
            if i * 3 + 3 <= len(palette) else 0
            for i in range(256)
        )
        rows = [row.translate(table) for row in rows]
    weights = ((77, 0), (150, 1), (29, 2)) if color_type in (2, 6) else ((256, 0),)
    edges_x = [(col * width) // 9 for col in range(10)]
    edges_y = [(r_idx * height) // 8 for r_idx in range(9)]
    grid: list[list[int]] = []
    for r_idx in range(8):
        top = min(edges_y[r_idx], height - 1)
        band = rows[top : max(top + 1, edges_y[r_idx + 1])]
        cells: list[int] = []
        for col in range(9):
            left = min(edges_x[col], width - 1)
            right = max(left + 1, edges_x[col + 1])
            total = sum(
                weight * sum(row[left * channels + offset : right * channels : channels])
                for row in band
                for weight, offset in weights
            )
            cells.append(total // ((right - left) * len(band)))
        grid.append(cells)
    return grid


def dhash64_png(png: bytes | None) -> int | None:
    """Compute a 64-bit horizontal difference hash (dHash) from PNG bytes, or None if unavailable."""
    if not png:
        return None
    grid = _png_luminance_grid(png)
    if grid is None:
        return None
    digest = 0
    bit = 0
    for row in grid:
        for col in range(8):
            if row[col] < row[col + 1]:
                digest |= 1 << bit
            bit += 1
    return digest


def hamming64(left: int, right: int) -> int:
    """Bitwise Hamming distance on 64-bit unsigned fingerprints."""
    return ((left ^ right) & 0xFFFFFFFFFFFFFFFF).bit_count()


@dataclass(frozen=True)
class IdentityConfig:
    """Fuzzy thresholds for local state equivalence (FlowState defaults: SimHash 6, dHash 8)."""

    simhash_threshold: int = SIMHASH_THRESHOLD
    dhash_threshold: int = DHASH_THRESHOLD


@dataclass(frozen=True)
class ControlSpec:
    """Canonical immutable representation of an operable or observed UI control."""

    name: str
    role: str = "button"
    target: str = ""
    checked: bool | None = None
    expanded: bool | None = None
    selected: bool | None = None
    disabled: bool = False
    group: str = ""
    discriminator: str = ""
    item_id: str = ""
    idempotent: bool | None = None

    def key(self) -> ControlKey:
        return (self.role, self.name, self.target, self.item_id)

    def target_pattern(self) -> str:
        return normalize_route(self.target) if self.target else ""

    def action_item(self) -> tuple[str, str, str]:
        target_pat = self.target_pattern()
        label = _label_shape(self.name) if target_pat and ":id" in target_pat else self.name.strip().lower()
        return (self.role, label, target_pat)

    def state_item(self) -> tuple[str, str, str, bool | None, bool | None, bool | None, bool]:
        return (
            self.role,
            self.name,
            self.target_pattern(),
            self.checked,
            self.expanded,
            self.selected,
            self.disabled,
        )

    def toggle_identity(self) -> ControlKey | None:
        if self.role in ("checkbox", "switch", "menuitemcheckbox") or self.checked is not None:
            return self.key()
        return None

    def family_key(self, state_id: str) -> FamilyKey:
        return (state_id, self.group, self.role, _label_shape(self.name), self.target_pattern())

    def is_abort(self) -> bool:
        lowered = " ".join(self.name.lower().split())
        if lowered in ABORT_WORDS:
            return True
        route = self.target_pattern().strip("/")
        return route in ("logout", "logoff", "signout")

    def is_idempotent(self) -> bool:
        # A link can change server state even with GET. Only the adapter can
        # explicitly establish replay permission for this operation.
        return self.idempotent is True and not self.disabled and not self.is_abort()


@dataclass(frozen=True)
class StateSignature:
    """Local zero-token fingerprint of a GUI observation."""

    container: str
    raw_location: str
    context: ContextKind
    structure: str
    action_signature: tuple[tuple[str, str, str], ...]
    control_states: tuple[tuple[str, str, str, bool | None, bool | None, bool | None, bool], ...]
    simhash: int
    dhash: int | None
    visual_only: bool


def build_signature(
    *,
    location: str,
    context: ContextKind,
    structure: str,
    heading: str,
    message: str,
    controls: Iterable[ControlSpec],
    png: bytes | None = None,
    dhash: int | None = None,
) -> StateSignature:
    listed = list(controls)
    container = normalize_route(location) if location else (heading.strip() or "window")
    action_sig = tuple(sorted(c.action_item() for c in listed if not c.disabled))
    # Optional flags on otherwise identical siblings may contain both None and bool.
    state_vec = tuple(sorted((c.state_item() for c in listed), key=repr))
    skeleton = structure.strip() or f"{context}:{len(listed)}:{','.join(sorted({c.role for c in listed}))}"
    computed_dhash = dhash if dhash is not None else dhash64_png(png)
    return StateSignature(
        container=container,
        raw_location=location,
        context=context,
        structure=skeleton,
        action_signature=action_sig,
        control_states=state_vec,
        simhash=simhash64(f"{heading} {message}"),
        dhash=computed_dhash,
        visual_only=not listed,
    )


def match_signatures(left: StateSignature, right: StateSignature, config: IdentityConfig) -> MatchKind | None:
    """Compare two signatures locally without model calls: `'exact'`, `'fuzzy'`, or `None`."""
    if left.container != right.container or left.context != right.context:
        return None
    if left.visual_only and right.visual_only:
        if left.dhash is not None and right.dhash is not None:
            dist = hamming64(left.dhash, right.dhash)
            if dist == 0 and left.simhash == right.simhash:
                return "exact"
            if dist <= config.dhash_threshold:
                return "fuzzy"
        # A receipt without fresh pixels does not prove a new screen. Keep
        # the previous point attempt until there is evidence of a change.
        elif left.structure == right.structure and left.simhash == right.simhash:
            return "exact"
        return None
    if left.action_signature != right.action_signature or left.control_states != right.control_states:
        return None
    if left.structure == right.structure and left.simhash == right.simhash and (
        left.dhash is None or right.dhash is None or left.dhash == right.dhash
    ):
        return "exact"
    if hamming64(left.simhash, right.simhash) > config.simhash_threshold:
        return None
    if left.dhash is not None and right.dhash is not None:
        if hamming64(left.dhash, right.dhash) > config.dhash_threshold:
            return None
    return "fuzzy"


@dataclass(frozen=True)
class CalibrationResult:
    """Experimental calibration outcome over labeled observation pairs."""

    simhash_threshold: int
    dhash_threshold: int
    false_merges: int
    false_splits: int
    total: int


def calibrate_thresholds(
    pairs: Iterable[tuple[StateSignature, StateSignature, bool]],
    simhash_candidates: Iterable[int] = (4, 6, 8, 10),
    dhash_candidates: Iterable[int] = (6, 8, 10, 12),
) -> CalibrationResult:
    """Evaluate threshold grid on labeled `(left, right, expected_same)` pairs, minimizing false merges first."""
    dataset = list(pairs)
    best: CalibrationResult | None = None
    for sim_t in simhash_candidates:
        for dh_t in dhash_candidates:
            cfg = IdentityConfig(simhash_threshold=sim_t, dhash_threshold=dh_t)
            false_merges = false_splits = 0
            for left, right, expected_same in dataset:
                matched = match_signatures(left, right, cfg) is not None
                if matched and not expected_same:
                    false_merges += 1
                elif not matched and expected_same:
                    false_splits += 1
            candidate = CalibrationResult(sim_t, dh_t, false_merges, false_splits, len(dataset))
            if best is None or (
                candidate.false_merges,
                candidate.false_splits,
                abs(sim_t - SIMHASH_THRESHOLD) + abs(dh_t - DHASH_THRESHOLD),
            ) < (
                best.false_merges,
                best.false_splits,
                abs(best.simhash_threshold - SIMHASH_THRESHOLD) + abs(best.dhash_threshold - DHASH_THRESHOLD),
            ):
                best = candidate
    return best or CalibrationResult(SIMHASH_THRESHOLD, DHASH_THRESHOLD, 0, 0, 0)


@dataclass(frozen=True)
class CodeProfile:
    """Non-idle code units attributed to a single UI gesture."""

    handler_id: str | None = None
    declarations: frozenset[str] = frozenset()
    joined_edges: frozenset[tuple[str, str, int]] = frozenset()

    def units(self) -> frozenset[str]:
        items = set(self.declarations)
        if self.handler_id:
            items.add(self.handler_id)
        for caller, callee, ref_id in self.joined_edges:
            items.add(f"{caller}->{callee}@{ref_id}")
        return frozenset(items)


@dataclass(frozen=True)
class CodeOutcome:
    """Result of evaluating code coverage novelty for one gesture.

    When no recorder answered for the interval, `novelty` is `"unknown"` and `new_units` is `None`
    (never `0` or `False`). `interval` keeps the three cases apart and `cause` says why an interval
    is absent (`no_recorder`, `invalid`, `unresolved`) or empty (`no_calls`, `idle_only`).
    """

    novelty: CodeNovelty
    new_units: frozenset[str] | None = None
    profile: CodeProfile | None = None
    interval: IntervalKind = "absent"
    cause: str = ""


class CodeTracker:
    """Incremental host-side code coverage tracker with idle noise subtraction and static reachability."""

    def __init__(
        self,
        *,
        manifest: Path | None = None,
        declared_in: str = "",
        family: str | None = None,
        static_calls: Mapping[str, Iterable[str]] | None = None,
        entrypoints: Mapping[str, Iterable[str]] | None = None,
        joiner: Callable[[dict], dict] | None = None,
    ):
        self.manifest = Path(manifest) if manifest is not None else None
        self.declared_in = declared_in
        self.family = family
        self._joiner = joiner
        self.static_calls: dict[str, tuple[str, ...]] = {
            caller: tuple(sorted(set(callees))) for caller, callees in (static_calls or {}).items()
        }
        self.entrypoints: dict[str, tuple[str, ...]] = {
            key: tuple(sorted(set(targets))) for key, targets in (entrypoints or {}).items()
        }
        self.idle_units: set[str] = set()
        self.observed_units: set[str] = set()
        self.observed_declarations: set[str] = set()
        self.unknown_intervals = 0
        # Links found by the machine: a route of step 6 bound to its function, and the handler
        # the host joined for a control already pressed. Neither comes from the driver or a model.
        self.route_entries: list[dict[str, object]] = []
        self.handler_entries: dict[tuple[str, str, str], str] = {}
        self._route_starts_of: dict[str, tuple[str, ...]] = {}
        if self.manifest is not None and not self.static_calls:
            self._load_static_graph_from_manifest()
        if self.manifest is not None:
            self._load_bound_routes()

    def _load_bound_routes(self) -> None:
        try:
            from daodan.core import entry_points

            record = entry_points.read_record(self.manifest)
        except (OSError, KeyError, TypeError, ValueError):
            return  # No record of step 6 for this snapshot: links stay unranked by code.
        self.link_routes((record.get("bound") or {}).get("rows") or ())

    def link_routes(self, rows: Iterable[Mapping[str, object]]) -> int:
        """Keep the routes step 6 bound to one function (`entry_points.bound`), keyed by `link_types.REST`.

        Sufficient evidence only: a row with its symbol and no gap, whose method a link can send.
        """
        from daodan.core.link_types import ANY_SERVICE, REST

        linked: dict[tuple, set[str]] = {}
        for row in rows:
            symbol, schema = row.get("symbol"), row.get("schema")
            if (
                not isinstance(symbol, str) or not isinstance(schema, str) or not schema
                or row.get("gap") or symbol.endswith("::<module>")
                or str(row.get("method") or "GET").upper() != "GET"
            ):
                continue
            if key := REST.key(ANY_SERVICE, "GET", schema):
                linked.setdefault(key, set()).add(symbol)
        self.route_entries = [{"key": key, "symbols": tuple(sorted(found))} for key, found in linked.items()]
        self._route_starts_of = {}
        return len(self.route_entries)

    def _route_starts(self, target: str) -> tuple[str, ...]:
        """The functions of the routes a link's target meets best: `link_types.join`, as step 7 joins a request."""
        if not target or not self.route_entries:
            return ()
        if target not in self._route_starts_of:
            from daodan.core.link_types import REST, join

            # The asking side names its service, never `*` (`_rest_meet`); a literal fills a parameter.
            asked = REST.key("ui", "GET", target)
            met = join(REST, [{"key": asked}], self.route_entries)[0][1] if asked else []
            self._route_starts_of[target] = tuple(sorted({s for entry in met for s in entry["symbols"]}))
        return self._route_starts_of[target]

    def _load_static_graph_from_manifest(self) -> None:
        if self.manifest is None or not self.manifest.is_file():
            return
        try:
            from daodan.core import code_graph, engine_pass, resolve_edges

            with code_graph.Snapshot(self.manifest) as snap:
                store = resolve_edges.default_edge_store(self.manifest)
                edges, binding, _ = resolve_edges.read_edge_store(store, snap.store)
                obsolete = engine_pass.superseded_languages((binding or {}).get("languages") or {}, manifest=self.manifest)
                adjacency: dict[str, set[str]] = {}
                for edge in edges or ():
                    if edge["language"] in obsolete:
                        continue
                    caller, callee = edge.get("caller"), edge.get("target_id")
                    if caller and callee:
                        adjacency.setdefault(caller, set()).add(callee)
                # The snapshot already records lexical bindings. Guessing by
                # bare symbol name can invent a project edge for an external call.
                if not adjacency:
                    for caller, target in snap.connection.execute(
                        "SELECT caller, target_id FROM sem_references WHERE kind = 'call' "
                        "AND caller IS NOT NULL AND target_id IS NOT NULL AND resolution = 'resolved'"
                    ):
                        adjacency.setdefault(caller, set()).add(target)
                aliases = dict(snap.connection.execute(
                    "SELECT id, file || '::' || name FROM sem_declarations "
                    "WHERE kind IN ('function','method','class') AND name IS NOT NULL"
                ))
                for caller, targets in list(adjacency.items()):
                    if caller in aliases:
                        adjacency.setdefault(aliases[caller], set()).update(aliases[t] for t in targets if t in aliases)
                self.static_calls = {k: tuple(sorted(v)) for k, v in adjacency.items()}
        except (OSError, ValueError, sqlite3.Error):
            self.static_calls = {}

    def _join_probe(self, control_meta: dict[str, object], raw: Mapping[str, object]) -> dict[str, object]:
        probe: dict[str, object] = {
            "state": "pressed",
            "role": str(control_meta.get("role") or "button"),
            "name": str(control_meta.get("name") or ""),
        }
        for field_name in ("handler", "calls", "server_sites", "server_python", "server_node"):
            if field_name in raw:
                probe[field_name] = raw[field_name]
        if self._joiner is not None:
            return self._joiner(probe)
        if self.manifest is not None and self.manifest.is_file():
            from daodan.core.dynamic import app as dynamic_app

            dynamic_app._join_control_calls(self.manifest, [{"controls": [probe]}], self.declared_in, self.family)
        return probe

    def _resolve_interval(self, control_meta: dict[str, object], raw: Mapping[str, object]) -> CodeProfile | None:
        probe = self._join_probe(control_meta, raw)
        handler_id = probe.get("handler_id") if isinstance(probe.get("handler_id"), str) else None
        decls: set[str] = set()
        joined_edges: set[tuple[str, str, int]] = set()
        for row in probe.get("joined") or ():
            if not isinstance(row, Mapping):
                continue
            caller, callee, ref_id = str(row.get("caller") or ""), str(row.get("callee") or ""), row.get("reference_id")
            decls.update(val for val in (caller, callee, row.get("caller_name"), row.get("callee_name")) if val)
            if caller and callee and _is_strict_int(ref_id):
                joined_edges.add((caller, callee, int(ref_id)))
        # Without an index both sides stay source locations, and the `server:` prefix keeps them apart:
        # the same file can run in the browser and on the server. With one, the ControlObserver joins them.
        if self.manifest is None and self._joiner is None:
            for call in raw.get("calls") or ():
                decls.add(f"{call['source']}:{call['line']}")
            for site in raw.get("server_sites") or ():
                if isinstance(site.get("file"), str) and site["file"] and _is_strict_int(site.get("line")):
                    decls.add(f"server:{site['file']}:{site['line']}")
        if not (decls or handler_id or joined_edges):
            return None
        clean_handler = handler_id if handler_id and handler_id not in self.idle_units else None
        clean_decls = frozenset(str(d) for d in decls if str(d) not in self.idle_units)
        clean_edges = frozenset(e for e in joined_edges if f"{e[0]}->{e[1]}@{e[2]}" not in self.idle_units)
        return CodeProfile(handler_id=clean_handler, declarations=clean_decls, joined_edges=clean_edges)

    def record_idle(self, raw_interval: Mapping[str, object]) -> frozenset[str]:
        """Record background/timer calls seen at rest so they never count as gesture novelty."""
        profile, _ = self._checked_interval({"role": "idle", "name": "idle"}, raw_interval)
        added = profile.units() if profile is not None else frozenset()
        self.idle_units.update(added)
        return added

    def _checked_interval(
        self, control_meta: dict[str, object], raw: Mapping[str, object] | None,
    ) -> tuple[CodeProfile | None, str]:
        """`(profile, cause)`: None with why the interval is absent, or what the recorder answered."""
        profile = self._validated_interval(control_meta, raw)
        if profile is None:
            if not raw or raw.get("recorded", True) is not True or "gap" in raw:
                return None, "no_recorder"
            return None, "unresolved" if self._well_formed(raw) else "invalid"
        return profile, ""

    @staticmethod
    def _well_formed(raw: Mapping[str, object]) -> bool:
        calls = raw.get("calls", [])
        return (
            set(raw) <= {"recorded", "calls", "handler", "server_sites", "server_python", "server_node"}
            and isinstance(calls, list)
            and bool(calls or raw.get("server_sites") or raw.get("handler"))
        )

    def _validated_interval(
        self, control_meta: dict[str, object], raw: Mapping[str, object] | None,
    ) -> CodeProfile | None:
        # A driver can supply raw evidence only. Resolved IDs and graph
        # edges belong to the host, never to the MCP or driver channel.
        if not raw or raw.get("recorded", True) is not True or "gap" in raw:
            return None
        if not set(raw) <= {"recorded", "calls", "handler", "server_sites", "server_python", "server_node"}:
            return None
        calls = raw.get("calls", [])
        if not isinstance(calls, list) or not all(
            isinstance(c, dict) and set(c) == {"source", "line", "count"}
            and isinstance(c.get("source"), str) and c["source"]
            and _is_strict_int(c.get("line")) and c["line"] > 0
            and _is_strict_int(c.get("count")) and c["count"] > 0 for c in calls
        ):
            return None
        if "handler" in raw or "server_sites" in raw:
            from daodan.core.dynamic import app
            from jsonschema import Draft202012Validator

            control = {"role": "button", "name": "gesture", **raw}
            # The compact browser interval was checked above. The full
            # exploration schema also requires a function name for each call.
            control.pop("calls", None)
            if not Draft202012Validator(app.EXPLORATION).is_valid(
                {"pages": [{"url": "/", "controls": [control]}]}
            ):
                return None
        if not (calls or raw.get("server_sites") or raw.get("handler")):
            return CodeProfile() if raw.get("recorded") is True and "calls" in raw else None
        return self._resolve_interval(control_meta, raw)

    def evaluate_gesture(
        self,
        control_meta: dict[str, object],
        raw_interval: Mapping[str, object] | None,
    ) -> CodeOutcome:
        """Incrementally join and score one gesture's interval on the host."""
        profile, cause = self._checked_interval(control_meta, raw_interval)
        if profile is None:
            self.unknown_intervals += 1
            return CodeOutcome(novelty="unknown", new_units=None, profile=None, interval="absent", cause=cause)
        units = profile.units()
        fresh = units - self.observed_units
        self.observed_units.update(fresh)
        self.observed_declarations.update(profile.declarations)
        if profile.handler_id:
            self.observed_declarations.add(profile.handler_id)
            # The same control on another screen starts from the handler the host joined here.
            self.handler_entries[(
                str(control_meta.get("role") or "button"),
                str(control_meta.get("name") or ""),
                str(control_meta.get("target") or ""),
            )] = profile.handler_id
        if not units:
            has_calls = bool(raw_interval and (raw_interval.get("calls") or raw_interval.get("server_sites")))
            return CodeOutcome(False, fresh, profile, "empty", "idle_only" if has_calls else "no_calls")
        return CodeOutcome(novelty=bool(fresh), new_units=fresh, profile=profile, interval="verified")

    def unexplored_reach(self, control: ControlSpec) -> int:
        """Count static call-graph declarations reachable from `control` not yet dynamically observed."""
        candidates = (
            control.target,
            control.target_pattern(),
            f"{control.role}:{control.name}",
            control.name,
        )
        starts: set[str] = set()
        for key in candidates:
            if key and key in self.entrypoints:
                starts.update(self.entrypoints[key])
        starts.update(self._route_starts(control.target))
        if handler := self.handler_entries.get((control.role, control.name, control.target)):
            starts.add(handler)
        if not starts:
            return 0
        reached = graph_algorithms.reachable(starts, lambda node: self.static_calls.get(node, ()))
        return len(reached - self.observed_declarations - self.idle_units)


@dataclass
class ControlRecord:
    """Explicit outcome ledger record for one control in a specific `StateNode`."""

    status: LedgerStatus = "pending"
    reason: str = ""
    family_id: str = ""
    sample_of: tuple[ControlKey, ...] = ()
    gui_novelty: bool | None = None
    code_novelty: CodeNovelty | None = None
    gui_unchanged: bool = False
    interval: IntervalKind | None = None


@dataclass(frozen=True)
class ActionEdge:
    """Directed transition `from_state -> to_state` (including self-loops with code novelty)."""

    from_state: str
    to_state: str
    author: Literal["script", "replay", "model"]
    verb: str
    control: ControlKey
    idempotent: bool
    gui_novelty: bool
    code_novelty: CodeNovelty
    gui_unchanged: bool = False
    code_profile: CodeProfile | None = None


@dataclass
class StateNode:
    """One distinct functional state of a page or window in the UI state graph."""

    state_id: str
    signature: StateSignature
    heading: str
    controls: dict[ControlKey, ControlSpec] = field(default_factory=dict)
    slot_refs: dict[ControlKey, int] = field(default_factory=dict)
    ledger: dict[ControlKey, ControlRecord] = field(default_factory=dict)
    point_attempted: bool = False
    visits: int = 1


@dataclass(frozen=True)
class FamilySample:
    """Observed outcome of one sampled member of a repetitive sibling family."""

    control_key: ControlKey
    discriminator: str
    target_struct: tuple
    code_profile: CodeProfile | None


@dataclass
class FamilyGroup:
    """Candidate family of `>= 3` structurally equivalent sibling controls in one state."""

    family_id: str
    key: FamilyKey
    members: list[ControlSpec]
    samples: list[FamilySample] = field(default_factory=list)
    collapsed: bool = False
    diverged: bool = False
    halted: bool = False

    def active_sample_keys(self, ledger: Mapping[ControlKey, ControlRecord]) -> set[ControlKey]:
        if self.collapsed or self.halted:
            return set()
        pending = [m for m in self.members if ledger[m.key()].status == "pending"]
        if not pending:
            return set()
        if not self.diverged:
            needed = max(0, FAMILY_MIN_SAMPLES - len(self.samples))
            if needed == 0:
                return set()
            if needed >= 2 and len(pending) >= 2:
                return {pending[0].key(), pending[-1].key()}
            # The model can choose either end first. Sample the other end next.
            if self.samples and self.samples[0].control_key == self.members[-1].key():
                return {pending[0].key()}
            return {pending[-1].key()}
        if len(self.samples) < FAMILY_MAX_SAMPLES:
            mid = pending[len(pending) // 2]
            return {mid.key()}
        return set()


class FamilyTracker:
    """Groups repetitive siblings, schedules non-adjacent samples, and separates verified vs presumed duplicates."""

    def __init__(self) -> None:
        self.by_state: dict[str, list[FamilyGroup]] = {}
        self.control_family: dict[tuple[str, ControlKey], FamilyGroup] = {}
        self._seq = 0

    def register_state(self, node: StateNode) -> None:
        if node.state_id in self.by_state:
            return
        buckets: dict[FamilyKey, list[ControlSpec]] = {}
        for ctrl in node.controls.values():
            if node.ledger[ctrl.key()].status == "pending":
                buckets.setdefault(ctrl.family_key(node.state_id), []).append(ctrl)
        groups: list[FamilyGroup] = []
        for fkey, members in buckets.items():
            _, grp, _, _, target_pat = fkey
            # Require either an explicit container group or a parameterized route pattern (:id).
            if len(members) < FAMILY_MIN_SIZE or (not grp and ":id" not in target_pat):
                continue
            fam = FamilyGroup(family_id=f"fam{self._seq}", key=fkey, members=members)
            self._seq += 1
            groups.append(fam)
            for member in members:
                ck = member.key()
                self.control_family[(node.state_id, ck)] = fam
                node.ledger[ck].family_id = fam.family_id
        self.by_state[node.state_id] = groups

    def eligible_in_state(self, node: StateNode, control: ControlSpec) -> bool:
        fam = self.control_family.get((node.state_id, control.key()))
        if fam is None:
            return True
        return control.key() in fam.active_sample_keys(node.ledger)

    def record_sample(
        self,
        from_node: StateNode,
        control: ControlSpec,
        to_node: StateNode,
        code_outcome: CodeOutcome,
    ) -> None:
        fam = self.control_family.get((from_node.state_id, control.key()))
        if fam is None or fam.collapsed or fam.halted:
            return
        if any(sample.control_key == control.key() for sample in fam.samples):
            return
        target_struct = (
            to_node.signature.container,
            to_node.signature.context,
            to_node.signature.structure,
            to_node.signature.action_signature,
            to_node.signature.control_states,
        )
        fam.samples.append(
            FamilySample(
                control_key=control.key(),
                discriminator=control.discriminator,
                target_struct=target_struct,
                code_profile=code_outcome.profile,
            )
        )
        if len(fam.samples) == FAMILY_MIN_SAMPLES and not fam.diverged:
            self._collapse_matching(from_node, fam, *fam.samples)
            fam.diverged = not fam.collapsed
        elif fam.diverged and len(fam.samples) >= FAMILY_MAX_SAMPLES:
            by_disc: dict[str, list[FamilySample]] = {}
            for sample in fam.samples:
                if sample.discriminator:
                    by_disc.setdefault(sample.discriminator, []).append(sample)
            for members in by_disc.values():
                # When all three samples share the discriminator but disagree,
                # choosing a matching pair would hide the counterexample.
                if len(members) == 2:
                    self._collapse_matching(from_node, fam, *members)
            fam.halted = True
            for member in fam.members:
                rec = from_node.ledger[member.key()]
                if rec.status == "pending":
                    rec.reason = "family_diverged"

    @staticmethod
    def _collapse_matching(
        node: StateNode, fam: FamilyGroup, first: FamilySample, second: FamilySample,
    ) -> None:
        if first.discriminator != second.discriminator or first.target_struct != second.target_struct:
            return
        left, right = first.code_profile, second.code_profile
        reason = "recorder_absent"
        if left is not None and right is not None:
            if left != right:
                return
            reason = "family_verified" if left.units() else "empty_interval"
        for member in fam.members:
            if member.discriminator != first.discriminator:
                continue
            rec = node.ledger[member.key()]
            if rec.status == "pending":
                rec.status = "duplicate" if reason == "family_verified" else "presumed_duplicate"
                rec.reason = reason
                rec.sample_of = (first.control_key, second.control_key)
        fam.collapsed = not any(node.ledger[m.key()].status == "pending" for m in fam.members)


class SessionMemory:
    """Owns the in-memory `StateNode` graph, `ActionEdge` history, `CodeTracker`, and `FamilyTracker`."""

    def __init__(
        self,
        *,
        identity: IdentityConfig | None = None,
        code_tracker: CodeTracker | None = None,
    ) -> None:
        self.identity = identity or IdentityConfig()
        self.code = code_tracker or CodeTracker()
        self.families = FamilyTracker()
        self.nodes: dict[str, StateNode] = {}
        self.edges: list[ActionEdge] = []
        self.intervals: list[CodeOutcome] = []
        self.match_history: list[tuple[str, MatchKind]] = []
        self.visited_containers: list[str] = []
        self.toggled_controls: set[tuple[str, ContextKind, ControlKey]] = set()

    def observe_state(
        self,
        *,
        location: str,
        context: ContextKind,
        structure: str,
        heading: str,
        message: str,
        controls: list[tuple[int, ControlSpec]],
        ambiguous_keys: set[ControlKey] | None = None,
        png: bytes | None = None,
    ) -> tuple[StateNode, MatchKind]:
        ambiguous = ambiguous_keys or set()
        specs = [spec for _, spec in controls]
        sig = build_signature(
            location=location,
            context=context,
            structure=structure,
            heading=heading,
            message=message,
            controls=specs,
            png=png,
        )
        matched_node: StateNode | None = None
        matched_kind: MatchKind = "new"
        for existing in self.nodes.values():
            verdict = match_signatures(existing.signature, sig, self.identity)
            if verdict == "exact":
                matched_node, matched_kind = existing, "exact"
                break
            if verdict == "fuzzy" and matched_node is None:
                matched_node, matched_kind = existing, "fuzzy"

        marker = location or heading
        if marker and marker not in self.visited_containers:
            self.visited_containers.append(marker)

        if matched_node is not None:
            matched_node.visits += 1
            matched_node.slot_refs = {
                spec.key(): idx for idx, spec in controls if spec.key() not in ambiguous
            }
            for _, spec in controls:
                ck = spec.key()
                if ck not in matched_node.controls and ck not in ambiguous:
                    matched_node.ledger[ck] = self._initial_record(sig, spec, location)
                matched_node.controls[ck] = spec
            self.match_history.append((matched_node.state_id, matched_kind))
            return matched_node, matched_kind

        state_id = f"st{len(self.nodes)}"
        node = StateNode(
            state_id=state_id,
            signature=sig,
            heading=heading,
        )
        for idx, spec in controls:
            ck = spec.key()
            if ck in ambiguous:
                node.controls[ck] = spec
                node.ledger[ck] = ControlRecord(status="blocked", reason="ambiguous_target")
                continue
            node.controls[ck] = spec
            node.slot_refs[ck] = idx
            node.ledger[ck] = self._initial_record(sig, spec, location)
        self.nodes[state_id] = node
        self.families.register_state(node)
        self.match_history.append((state_id, "new"))
        return node, "new"

    def _initial_record(self, sig: StateSignature, spec: ControlSpec, raw_location: str) -> ControlRecord:
        if spec.disabled:
            return ControlRecord(status="blocked", reason="disabled")
        if spec.target and raw_location and spec.target == raw_location:
            return ControlRecord(status="duplicate", reason="self_link")
        toggle_id = spec.toggle_identity()
        if toggle_id is not None and (raw_location or sig.container, sig.context, toggle_id) in self.toggled_controls:
            return ControlRecord(status="explored", reason="toggle_already_exercised")
        return ControlRecord(status="pending")

    def attach_crop_hash(self, state_id: str, png: bytes) -> int | None:
        node = self.nodes[state_id]
        dh = dhash64_png(png)
        if dh is not None and node.signature.dhash is None:
            node.signature = replace(node.signature, dhash=dh)
        return dh

    def record_transition(
        self,
        *,
        from_node: StateNode,
        to_node: StateNode,
        control: ControlSpec,
        verb: str,
        author: Literal["script", "replay", "model"],
        prev_message: str,
        new_message: str,
        raw_code_interval: Mapping[str, object] | None,
    ) -> tuple[ActionEdge, bool]:
        """Score GUI + code novelty, update graph, family tracker, and per-control ledger.

        Returns `(edge, progressed)` where `progressed` is True iff `gui_novelty` or `code_novelty is True`.
        """
        toggle_id = control.toggle_identity()
        if toggle_id is not None:
            sig = from_node.signature
            self.toggled_controls.add((sig.raw_location or sig.container, sig.context, toggle_id))
            if to_node.state_id != from_node.state_id and control.key() in to_node.ledger:
                target_rec = to_node.ledger[control.key()]
                if target_rec.status == "pending":
                    target_rec.status = "explored"
                    target_rec.reason = "toggle_already_exercised"

        changed_state = to_node.state_id != from_node.state_id
        # A second sibling can lead to the same template through a distinct,
        # previously untested action. A repeated replay is not a discovery.
        gui_novelty = changed_state and not any(
            e.from_state == from_node.state_id and e.to_state == to_node.state_id
            and e.control == control.key() for e in self.edges
        )
        # Feedback alone must not re-enable the operation that produced it
        # (for example another export after an "exported" notice).
        before, after = from_node.signature, to_node.signature
        if (changed_state and new_message != prev_message and from_node.heading == to_node.heading
                and replace(before, simhash=after.simhash) == after and control.key() in to_node.ledger):
            repeated = to_node.ledger[control.key()]
            if repeated.status == "pending":
                repeated.status = "duplicate"
                repeated.reason = "feedback_only"
        code_outcome = self.code.evaluate_gesture(
            {"role": control.role, "name": control.name, "target": control.target},
            raw_code_interval,
        )
        self.intervals.append(code_outcome)
        progressed = gui_novelty or (code_outcome.novelty is True)
        gui_unchanged = not changed_state
        idempotent = control.is_idempotent() and changed_state and (
            not control.target or control.target == to_node.signature.raw_location
        )

        edge = ActionEdge(
            from_state=from_node.state_id,
            to_state=to_node.state_id,
            author=author,
            verb=verb,
            control=control.key(),
            idempotent=idempotent,
            gui_novelty=gui_novelty,
            code_novelty=code_outcome.novelty,
            gui_unchanged=gui_unchanged,
            code_profile=code_outcome.profile,
        )
        if changed_state or progressed:
            self.edges.append(edge)

        ck = control.key()
        rec = from_node.ledger.setdefault(ck, ControlRecord())
        rec.gui_novelty = gui_novelty
        rec.code_novelty = code_outcome.novelty
        rec.gui_unchanged = gui_unchanged
        rec.interval = code_outcome.interval
        if changed_state or progressed:
            rec.status = "explored"
            rec.reason = "code_only_self_loop" if gui_unchanged else ""
        else:
            rec.status = "no_visible_change"
            rec.reason = "recorder_absent" if code_outcome.novelty == "unknown" else "zero_code_delta"

        if verb == "ui_click" and author != "replay":
            self.families.record_sample(from_node, control, to_node, code_outcome)
        return edge, progressed

    def replay_targets(self) -> dict[tuple[str, ControlKey], str]:
        """Only consistent observed transitions still allowed by the latest reading."""
        targets: dict[tuple[str, ControlKey], str] = {}
        excluded: set[tuple[str, ControlKey]] = set()
        for edge in self.edges:
            pair = (edge.from_state, edge.control)
            source = self.nodes.get(edge.from_state)
            ctrl = source.controls.get(edge.control) if source else None
            if (
                not edge.idempotent or edge.from_state == edge.to_state or edge.to_state not in self.nodes
                or not source or not ctrl or not ctrl.is_idempotent() or edge.control not in source.slot_refs
                or source.ledger[edge.control].status != "explored"
                or targets.get(pair, edge.to_state) != edge.to_state
            ):
                excluded.add(pair)
            targets[pair] = edge.to_state
        return {key: dst for key, dst in targets.items() if key not in excluded}

    def is_repeatable(self, state_id: str) -> bool:
        """Prioritize local work on screens with no safe way back."""
        return state_id == "st0" or state_id in self.replay_targets().values()

    def record_failure(self, node: StateNode | None, control: ControlSpec | None, reason: str) -> None:
        if node is None or control is None:
            return
        rec = node.ledger.setdefault(control.key(), ControlRecord())
        rec.status = "blocked" if reason == "denied" else "failed"
        rec.reason = reason

    def finalize_pending(self, reason: str, near: Iterable[str] | None = None) -> None:
        """Close the ledger: every control never pressed says why, never a bare `pending`.

        `near` are the states the session could still act in when it stopped (the current one and
        those a verified replay reaches). A link to a route already visited is the same navigation
        seen from another screen (`known_route`, presumed: never pressed and never measured). A
        control of any other state had no verified way back (`unreachable`). The rest keep `reason`.
        """
        known = {n.signature.raw_location for n in self.nodes.values() if n.signature.raw_location}
        within = None if near is None else set(near)
        for node in self.nodes.values():
            for ck, rec in node.ledger.items():
                if rec.status != "pending" or rec.reason:
                    continue
                ctrl = node.controls.get(ck)
                if (
                    ctrl is not None and ctrl.target in known and not ctrl.is_abort()
                    and (node.state_id, ck) not in self.families.control_family
                ):
                    rec.status, rec.reason = "presumed_duplicate", "known_route"
                elif within is not None and node.state_id not in within:
                    rec.reason = "unreachable"
                else:
                    rec.reason = reason

    def pending_reasons(self) -> dict[str, int]:
        """Why each control still pending was not pressed (`budget`, `unreachable`, `family_diverged`, ...)."""
        counts: dict[str, int] = {}
        for node in self.nodes.values():
            for rec in node.ledger.values():
                if rec.status == "pending":
                    counts[rec.reason or "open"] = counts.get(rec.reason or "open", 0) + 1
        return counts

    def interval_summary(self) -> dict[str, int]:
        """How many gestures had an absent, an empty and a verified code interval."""
        counts = {"absent": 0, "empty": 0, "verified": 0}
        for outcome in self.intervals:
            counts[outcome.interval] += 1
        return counts

    def ledger_summary(self) -> dict[str, int]:
        counts: dict[str, int] = {
            "explored": 0,
            "pending": 0,
            "blocked": 0,
            "duplicate": 0,
            "presumed_duplicate": 0,
            "no_visible_change": 0,
            "failed": 0,
        }
        for node in self.nodes.values():
            for rec in node.ledger.values():
                counts[rec.status] = counts.get(rec.status, 0) + 1
        return counts
