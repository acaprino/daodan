"""Deterministic zero-token UI exploration planner (`Frontier` and verified idempotent replay).

Implements section 4 and open decision 2 of
`docs/plans/esplorazione-ui-guidata-dall-ai/memoria-e-stati.md`:
- Exhaust ephemeral contexts (`modal`, `menu`, `form_step`) and non-repeatable states before leaving;
- Prioritize controls reaching static call-graph declarations without dynamic observations yet;
- Balance action budget across distinct journeys (`journey_pops`);
- Return to non-current states exclusively through verified idempotent edges found via
  `daodan.core.graph_algorithms.breadth_first_search`.
"""
from __future__ import annotations

from dataclasses import dataclass

from daodan.core import graph_algorithms
from ui_memory import ControlKey, ControlSpec, SessionMemory, StateNode, normalize_route

EPHEMERAL_CONTEXTS = frozenset({"modal", "menu", "form_step"})


@dataclass(frozen=True)
class ReplayStep:
    """One verified idempotent transition along a replay path."""

    from_state: str
    to_state: str
    control: ControlKey


@dataclass(frozen=True)
class FrontierCandidate:
    """One scored candidate action `(state_id, control)` in the open exploration frontier."""

    state_id: str
    control: ControlSpec
    journey_key: str
    tier: int
    abort_rank: int
    unexplored_code: int
    journey_pops: int
    distance: int
    order_index: int
    replay_path: tuple[ReplayStep, ...] = ()

    def sort_key(self) -> tuple[int, int, int, int, int, int]:
        return (
            self.tier,
            self.abort_rank,
            -self.unexplored_code,
            self.journey_pops,
            self.distance,
            self.order_index,
        )

    def immediate_control(self) -> ControlKey:
        """The control to press right now in `current_state` (either direct or first replay hop)."""
        return self.replay_path[0].control if self.replay_path else self.control.key()


def verified_idempotent_paths(
    memory: SessionMemory,
    current_state_id: str,
) -> dict[str, tuple[ReplayStep, ...]]:
    """Shortest paths from `current_state_id` using only consistent verified idempotent edges.

    Uses `daodan.core.graph_algorithms.breadth_first_search` (Moore 1959). An `(u, control)` pair
    that ever transitioned to more than one target state or was non-idempotent is excluded.
    """
    if current_state_id not in memory.nodes:
        return {}
    outcomes_by_action: dict[tuple[str, ControlKey], set[str]] = {}
    idempotent_flag: dict[tuple[str, ControlKey], bool] = {}
    for edge in memory.edges:
        pair = (edge.from_state, edge.control)
        outcomes_by_action.setdefault(pair, set()).add(edge.to_state)
        idempotent_flag[pair] = idempotent_flag.get(pair, True) and edge.idempotent

    hop_by_states: dict[tuple[str, str], ReplayStep] = {}
    neighbors: dict[str, list[str]] = {}
    for (src, ctrl_key), targets in outcomes_by_action.items():
        if not idempotent_flag.get((src, ctrl_key)) or len(targets) != 1:
            continue
        dst = next(iter(targets))
        if dst == src or src not in memory.nodes or dst not in memory.nodes:
            continue
        src_node = memory.nodes[src]
        ctrl = src_node.controls.get(ctrl_key)
        if ctrl is None or ctrl.disabled or ctrl.is_abort() or ctrl_key not in src_node.slot_refs:
            continue
        if (src, dst) not in hop_by_states:
            hop_by_states[(src, dst)] = ReplayStep(from_state=src, to_state=dst, control=ctrl_key)
            neighbors.setdefault(src, []).append(dst)

    bfs_tree = graph_algorithms.breadth_first_search(
        [current_state_id],
        lambda state: neighbors.get(str(state), ()),
    )
    paths: dict[str, tuple[ReplayStep, ...]] = {}
    for target_state, (_, parent) in bfs_tree.items():
        target = str(target_state)
        if target == current_state_id:
            paths[target] = ()
            continue
        chain: list[ReplayStep] = []
        cursor: str | None = target
        while cursor is not None and cursor != current_state_id:
            prev = bfs_tree[cursor][1]
            if prev is None:
                break
            chain.append(hop_by_states[(str(prev), cursor)])
            cursor = str(prev)
        chain.reverse()
        paths[target] = tuple(chain)
    return paths


def _state_has_open_local_controls(memory: SessionMemory, node: StateNode) -> bool:
    for ck, rec in node.ledger.items():
        ctrl = node.controls[ck]
        if rec.status == "pending" and not ctrl.target and memory.families.eligible_in_state(node, ctrl):
            return True
    return False


def _route_useful(memory: SessionMemory, current_node: StateNode, control: ControlSpec) -> bool:
    """Check whether a link's destination route holds or bridges to unvisited states or open local controls."""
    if not control.target:
        return True
    target_norm = control.target_pattern()
    if control.target == current_node.signature.raw_location:
        return False
    visited_nodes = [n for n in memory.nodes.values() if n.signature.container == target_norm]
    if not visited_nodes:
        return True
    if memory.route_has_open_controls(target_norm):
        return True
    current_targets = {c.target_pattern() for c in current_node.controls.values() if c.target}
    reachable_ids: set[str] = set()
    for vnode in visited_nodes:
        reachable_ids.update(verified_idempotent_paths(memory, vnode.state_id))
    for sid in reachable_ids:
        rnode = memory.nodes[sid]
        if (
            rnode.signature.container != current_node.signature.container
            and _state_has_open_local_controls(memory, rnode)
        ):
            return True
        for ck, rec in rnode.ledger.items():
            ctrl = rnode.controls[ck]
            if (
                rec.status == "pending"
                and ctrl.target
                and ctrl.target_pattern() not in current_targets
                and memory.families.eligible_in_state(rnode, ctrl)
            ):
                return True
    return False


class Frontier:
    """Balances and ranks open UI actions across journeys, code coverage, and replay safety."""

    def __init__(self) -> None:
        self.journey_pops: dict[str, int] = {}
        self.state_journey: dict[str, str] = {}
        self.active_journey: str = ""

    def journey_of(self, state_node: StateNode, control: ControlSpec) -> str:
        if control.target:
            norm = normalize_route(control.target)
            if norm and norm != "/":
                return norm
        inherited = self.state_journey.get(state_node.state_id)
        if inherited:
            return inherited
        if state_node.signature.raw_location:
            norm_loc = normalize_route(state_node.signature.raw_location)
            if norm_loc and norm_loc != "/":
                return norm_loc
        return control.group or control.name

    def bind_arrival(self, state_id: str, journey_key: str) -> None:
        if journey_key and state_id not in self.state_journey and state_id != "st0":
            self.state_journey[state_id] = journey_key

    def record_pop(self, state_node: StateNode, control: ControlSpec) -> str:
        jkey = self.journey_of(state_node, control)
        self.journey_pops[jkey] = self.journey_pops.get(jkey, 0) + 1
        self.active_journey = jkey
        return jkey

    @staticmethod
    def _leaves_container(current_node: StateNode, control: ControlSpec) -> bool:
        return bool(control.target and control.target_pattern() != current_node.signature.container)

    def _tier_for(
        self,
        memory: SessionMemory,
        current_node: StateNode,
        control: ControlSpec,
        distance: int,
        abort_rank: int,
    ) -> int:
        if abort_rank:
            return 3
        if distance == 0 and not self._leaves_container(current_node, control):
            if current_node.signature.context in EPHEMERAL_CONTEXTS:
                return 0
            if not memory.is_repeatable(current_node.state_id):
                return 1
        return 2

    def rank(self, memory: SessionMemory, current_state_id: str) -> list[FrontierCandidate]:
        """Compute all open, safely reachable candidates ordered by the 4-key Frontier rule."""
        if current_state_id not in memory.nodes:
            return []
        current_node = memory.nodes[current_state_id]
        replay_paths = verified_idempotent_paths(memory, current_state_id)
        candidates: list[FrontierCandidate] = []
        seq = 0

        for state_id, path in replay_paths.items():
            node = memory.nodes[state_id]
            distance = len(path)
            for ck, ctrl in node.controls.items():
                rec = node.ledger[ck]
                if rec.status != "pending" or ck not in node.slot_refs:
                    continue
                if not memory.families.eligible_in_state(node, ctrl):
                    continue
                if distance == 0 and not _route_useful(memory, current_node, ctrl):
                    rec.status = "duplicate"
                    rec.reason = "route_exhausted"
                    continue
                if distance > 0 and ctrl.is_abort():
                    continue
                abort_rank = 1 if ctrl.is_abort() else 0
                jkey = self.journey_of(node, ctrl)
                candidates.append(
                    FrontierCandidate(
                        state_id=state_id,
                        control=ctrl,
                        journey_key=jkey,
                        tier=self._tier_for(memory, current_node, ctrl, distance, abort_rank),
                        abort_rank=abort_rank,
                        unexplored_code=memory.code.unexplored_reach(ctrl),
                        journey_pops=self.journey_pops.get(jkey, 0),
                        distance=distance,
                        order_index=seq,
                        replay_path=path,
                    )
                )
                seq += 1

        candidates.sort(key=FrontierCandidate.sort_key)
        return candidates

    def eligible_controls_in_current_state(
        self,
        memory: SessionMemory,
        current_state_id: str,
    ) -> tuple[list[ControlKey], list[ControlKey]]:
        """Return `(offered_keys, recommended_keys)` in `current_state_id`."""
        ranked = self.rank(memory, current_state_id)
        if not ranked:
            return [], []
        current_node = memory.nodes[current_state_id]
        ordered_immediate: list[ControlKey] = []
        seen: set[ControlKey] = set()
        for cand in ranked:
            imm = cand.immediate_control()
            if imm in current_node.slot_refs and imm not in seen:
                seen.add(imm)
                ordered_immediate.append(imm)
        # Also keep direct link bridges to repeatable visited routes that still hold open local controls
        # even when no direct edge from current_state_id to that route was traversed yet.
        for ck, ctrl in current_node.controls.items():
            if ck in seen or ck not in current_node.slot_refs or ctrl.disabled or ctrl.is_abort():
                continue
            if ctrl.target and ctrl.is_idempotent() and memory.route_has_open_controls(ctrl.target):
                if ctrl.target != current_node.signature.raw_location:
                    seen.add(ck)
                    ordered_immediate.append(ck)
        recommended = [ck for ck in ordered_immediate if not current_node.controls[ck].is_abort()][:3]
        return ordered_immediate, recommended
