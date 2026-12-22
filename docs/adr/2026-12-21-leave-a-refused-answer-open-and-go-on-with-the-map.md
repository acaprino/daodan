# Leave a refused answer open and go on with the map

- **Status:** Accepted
- **Date:** 2026-12-21

## Context

The App maps a system by asking the model one closed question per engine turn: code shapes, then entries. An answer
can break its form while the model still understands the task: a JSON object inside a code fence, a note after it, a
reason a few characters over the limit. On Bank of Anthos one such answer ended the whole map and left up to 186
entries never asked. A map that stopped for this reason also read like one that had found no flow.

## Decision

`flow_questions.Review` returns a refused answer to the model once, with the exact violation. After a second refusal
it records nothing for that question, leaves it open and asks the next one. Decisions already recorded stay.

- Three questions in a row without an answer that can be taken (`IN_A_ROW`) end the review.
- The state names the open questions, their sites and causes (`discovery.unanswered`, at most `SHOWN`, beside their
  count). The next map asks them again. The counts are read from the service once more at the end, because a later turn
  can answer an open question with the tool.
- `App.map` tells a partial map from one whose entries are all answered and prove no flow, entry by entry or with the
  whole map. When the links prove no write that an entry can reach it says so, also beside a finished map, with the link
  session's cause if its engine failed.

- The system's parts are asked after the entries, whatever the entries proved. A project whose links prove no write
  still has a product and parts to name. If they are not recorded, the cause says so beside the others.

## Alternatives considered

- Strip fences and notes, or shorten the reason. The App would decide which part of a text is the answer.
- Record a refused entry as `unresolved`. That is a decision of the model, and it gave none that can be taken.
- Ask for the parts only once a flow is proved. On Linkding 154 of 155 entries stayed unresolved, and the map had no
  node.
- Ask until the answer is valid. Each turn is paid, and a model that does not follow the form never ends.

## Consequences

A map can end `incomplete` with entries nobody answered, and says which. A model that never follows the form costs six
turns before the review ends. An engine that fails, instead of answering badly, still ends the map with its cause.
The next map asks the open questions first. A model that breaks the form again on the same three never reaches the
entries after them.

## Evidence

- [Tests on the recorded answers](../../tests/test_map_refused_answers.py)
- [The five runs on Bank of Anthos](../../benchmarks/blind-discovery/README.md#result)
- [Review](../../daodan/core/flow_questions.py) and [`App.map`](../../daodan/core/app.py)

## Related

- [Let code gather facts, the model judge and only a person confirm](2026-12-22-separate-a-model-proposal-from-permission-to-run-it.md)
- [Keep cards, the system map and entry decisions as versioned records of the .daodan](2026-12-12-keep-cards-the-system-map-and-entry-decisions-as-versioned-records-of-the-daodan.md)
