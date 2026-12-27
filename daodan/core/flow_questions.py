"""Bounded questions on the still-unclassified forms of a snapshot."""
from __future__ import annotations

import hashlib
import json

from daodan.core import entries, flow_paths
from daodan.core.delegated_tasks import CUT
from daodan.core.system_brief import LIMIT


def page(manifest, rules, offset, limit, *, budget=LIMIT - 256):
    rows = entries.shape_questions(entries.cached_syntax(manifest), rules)
    # A row number is only meaningful in the inventory the model actually saw.
    identity = hashlib.sha256(json.dumps(rows, ensure_ascii=True, sort_keys=True).encode()).hexdigest()
    shown = []
    answer = {"id": identity, "offset": offset, "count": len(rows), "next_offset": None,
              "allowed": [*entries.ENTRY_KINDS, entries.NO_ENTRY], "questions": shown,
              "prompt": "Classify the numbered shapes with shape_answers={id,answers:{row:kind}}."}
    size = len(json.dumps(answer)) + 128
    for row in rows[offset:offset + limit]:
        # Keep the identifier bound to the full row even if its display text is shortened.
        width = 600
        while True:
            visible = {**row, "shape": row["shape"][:width],
                       "example": {k: v[:width] if isinstance(v, str) else v for k, v in row["example"].items()}}
            length = len(json.dumps(visible)) + 2
            if shown or size + length <= budget or width == 0:
                break
            width //= 2
        if shown and size + length > budget:
            break
        shown.append(visible)
        size += length
    if offset + len(shown) < len(rows):
        answer["next_offset"] = offset + len(shown)
    return answer, rows


def answered(manifest, rules, decision):
    if not isinstance(decision, dict) or set(decision) != {"id", "answers"}:
        raise ValueError("shape_answers must contain a question id and answers by row")
    question, rows = page(manifest, rules, 0, 1)
    if decision["id"] != question["id"]:
        raise ValueError("shape question changed; read shape_offset=0 again")
    if not isinstance(decision["answers"], dict) or not 1 <= len(decision["answers"]) <= 1000:
        raise ValueError("give one to 1000 answers to numbered shapes")
    return entries.shape_rules(rows, decision["answers"])


NOT_JSON = "the answer is not one JSON object with nothing around it"
NOT_TEXT = "the answer holds half of an escaped character"  # valid JSON that can be neither recorded nor shown
IN_A_ROW = 3  # questions left unanswered one after the other: the model does not follow the form, and each turn is paid
SHOWN = 20  # unanswered questions the state names, beside how many they are


class Review:
    """One closed question per independent engine turn. Decisions and evidence belong to the run store.
    A question whose answer the App cannot take is asked once more with the cause; a second refusal records nothing,
    leaves it open for the next review and goes on to the following one. `IN_A_ROW` of them end the review."""

    def __init__(self, service, run):
        self.service, self.run = service, run
        self.current = None
        self.shape = None
        self.shapes_done = False
        self.counts = {}
        self.refused = None  # why the last answer to the current question was not taken
        self.asked_again = None  # the question already asked a second time
        self.about = {}  # what the current question is about, as the state names it
        self.open_shapes, self.open_cards = {}, {}  # the questions refused twice in this review, by row and by card
        self.shapes_left = 0
        self.in_a_row = 0

    def _forms(self):
        """The first code shape this review has not left open, by its row, which is stable for the snapshot."""
        offset = 0
        last = {"questions": []}
        while offset is not None:
            forms = self.service.flows(self.run, shape_offset=offset, limit=20)
            last = forms
            for item in forms.get("questions") or ():
                if str(item["row"]) not in self.open_shapes:
                    return {**forms, "questions": [item]}
            offset = forms.get("next_offset")
        return {**last, "questions": []}

    def _queue(self):
        aside = {"set_aside": list(self.open_cards)} if self.open_cards else {}
        return self.service.flows(self.run, next_question=True, **aside)

    def _leave_open(self, cause):
        left, key = (self.open_shapes, self.shape[1]) if self.shape else (self.open_cards, self.current)
        left[key] = {**self.about, "cause": cause}
        self.in_a_row += 1
        self._count(self.counts)
        if self.in_a_row == IN_A_ROW:
            raise ValueError(f"{IN_A_ROW} questions in a row had no answer that could be taken, the last because {cause}")

    def _count(self, counts):
        """Keep `counts` with the questions left open, in a new dict: the page may be reading the last one."""
        left = [*self.open_shapes.values(), *self.open_cards.values()]
        self.counts = {**{k: v for k, v in counts.items() if k not in ("unanswered", "remaining_shapes")},
                       **({"remaining_shapes": self.shapes_left} if self.shapes_left else {}),
                       **({"unanswered": {"count": len(left), "questions": left[:SHOWN]}} if left else {})}

    def _count_queue(self, queue):
        if "still_aside" in queue:
            self.open_cards = {card: self.open_cards[card] for card in queue["still_aside"]}
        self._count({k: queue[k] for k in ("count", "remaining", "reviewed", "effect_coverage") if k in queue})

    def recount(self):
        """Read the counts again at the end: a later turn can answer, through the tool, a question left open."""
        if not self.open_shapes and not self.open_cards:
            return
        rows, offset = set(), 0
        while offset is not None:
            forms = self.service.flows(self.run, shape_offset=offset, limit=100)
            if "questions" not in forms:
                return  # the snapshot changed meanwhile: the counts stay as they were read
            rows.update(str(row["row"]) for row in forms["questions"])
            offset = forms.get("next_offset")
        self.shapes_left = forms["count"]
        self.open_shapes = {row: about for row, about in self.open_shapes.items() if row in rows}
        if not self.shapes_done:
            return self._count({})
        queue = self._queue()
        if "count" in queue:
            self._count_queue(queue)

    def prompt(self, *, forms=None, queue=None):
        previous, refused, self.refused = self.current, self.refused, None
        question = self._question(forms, queue)
        if self.current is None or self.current != previous:
            self.in_a_row = 0
            return question
        cause = refused or "the question is still unanswered"
        if self.asked_again != self.current:
            self.asked_again = self.current
            return f"Your last answer was not taken: {cause}. Answer again as the question says.\n{question}"
        self._leave_open(cause)
        return self._question()

    def _question(self, forms=None, queue=None):
        """The first open question, which becomes the current one, or None."""
        if not self.shapes_done:
            if forms is None:
                forms = self._forms()
            if "questions" not in forms:
                raise ValueError(forms.get("reason", "entry forms unavailable"))
            self.shapes_left = forms["count"]
            if forms["questions"]:
                row = forms["questions"][0]
                self.shape = (forms["id"], str(row["row"]))
                self.current = f"shape:{forms['id']}:{row['row']}"
                self.about = {"question": f"{row['reader']} {row['shape']}"[:200], "site": row["example"].get("site")}
                self._count({})
                return (f"Run {self.run}. Classify this code shape. Its example is evidence from the snapshot.\n"
                        f"{json.dumps(row, ensure_ascii=False)}\nAllowed answers: {', '.join(forms['allowed'])}. "
                        'Which kind of entry does this shape declare? Answer only with {"kind":"..."}, '
                        "with no code fence and no text around it.")

            self.shape = None
            self.shapes_done = True
        if queue is None:
            queue = self._queue()
        if queue.get("status") not in ("pending", "complete"):
            raise ValueError(queue.get("reason", "entry evidence unavailable"))
        self._count_queue(queue)
        card = queue.get("question")
        self.current = card["card_id"] if card else None
        if self.current is None:
            return None
        self.about = {"question": card.get("handler"), "site": card.get("site")}
        from daodan.core import system_map
        evidence = self.service.flows(self.run, trace_id=self.current, limit=12)
        return (f"Run {self.run}. Each numbered step belongs to this event's snapshot. "
                "A lacuna is where the proof stops. Follow the direction from the handler to an effect. "
                f"Use trace_id={self.current} and trace_offset=next_offset for more steps if needed. "
                f"Areas: {', '.join(system_map.AREAS)}. Types: {', '.join(system_map.FLOW_TYPES)}.\n"
                f"{json.dumps(evidence, ensure_ascii=False)}\n"
                "What behavior is proved? Answer only with one JSON object, "
                "with no code fence and no text around it: name, area, types, steps (numbers) "
                "and data (a list of one short label per step). If proof stops, "
                'answer {"disposition":"unresolved","reason":"..."}; for a non-entry, '
                '{"disposition":"excluded","reason":"..."}; '
                f"a reason is 1 to {flow_paths.REASON_LIMIT} characters.")

    def advance(self, outcome):
        if self.current is None:
            return None
        try:
            decision = json.loads(outcome.get("text") or "")
            json.dumps(decision, ensure_ascii=False).encode()
            broken = None if isinstance(decision, dict) else NOT_JSON
        except UnicodeEncodeError as error:
            broken = f"{NOT_TEXT} ({error})"
        except (ValueError, RecursionError) as error:
            broken = f"{NOT_JSON} ({error})"
        if outcome.get("truncated"):
            broken = CUT
        if broken:
            self.refused = broken
        else:
            if self.shape:
                question_id, row = self.shape
                # The tool-capable engine can write its answer before it returns
                # the same JSON. Only apply the text to the still-open question.
                forms = self._forms()
                if forms.get("id") != question_id:
                    return self.prompt(forms=forms)
                kind = decision.get("kind")
                if kind in forms["allowed"]:
                    self.service.flows(self.run, shape_offset=0, limit=1,
                                       shape_answers={"id": question_id, "answers": {row: kind}})
                else:
                    self.refused = f"the kind {kind!r:.80} is not one of the allowed answers"
            else:
                queue = self._queue()
                if (queue.get("question") or {}).get("card_id") != self.current:
                    return self.prompt(queue=queue)
                result = self.service.flows(self.run, trace_decision={**decision, "card_id": self.current})
                if result["status"] not in ("accepted", "excluded", "unresolved"):
                    self.refused = result.get("reason", "entry decision refused")
        # A tool-capable model may already have recorded the decision in this turn.
        return self.prompt()
