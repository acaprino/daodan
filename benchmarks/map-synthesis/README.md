# The synthesis of step 8

## Status

Decision rule written on 27 December 2026, before the counts. Nothing measured yet.

## Question

With an AI engine, step 8 asks the model for link rules, a map of the whole system and cards
([proposal, section 4](../../docs/specs/proposed/ia-revisione-cumulativa.md)). What does this add to the map the code
builds alone, and how many of the additions are false?

**Example.** The code sees that the shop's checkout calls `payments.charge` and that `payments` writes `orders`. The
model adds the name «Customer payment», the arrow to the external provider and a card that says when the charge fails.
Each of the three is an addition. If the card says that the charge is retried and the code never retries it, that
statement is false.

## Component

`consolidate_links`, `consolidate_system_map` and `consolidate_cards` of
[graph_consolidation.py](../../daodan/core/graph_consolidation.py), in the order of step 8, with their own prompts and
checks. The shared call to Mukade is measured elsewhere and is not judged here.

## Method

Two projects of `examples/` with a hand-written map (`system.json`): Bank of Anthos and Linkding. The runs were prepared
with real Kiri on 22 December 2026 by Daodan `56a03e4e` (the data of
[blind-discovery](../blind-discovery/README.md)) and are kept outside the repository, because they hold the sources.

- **Arm A, code only**: the links with no rule, and the modules and stores of the pre-map taken as nodes.
- **Arm B, with the synthesis**: the three functions in a row, three repetitions for each project. Each starts from a
  fresh copy of the same run, so between repetitions no fact changes.

One call at a time to the Janura model through Mukade 0.1.22 (`janura-bench`). The script keeps every call (state, cause,
cut or not, time, tokens, answer) and the records left at the end. An answer that cannot be read counts as what Daodan
makes of it, which is nothing added. When a call fails in transport the repetition is discarded and done again, once.
If a minimal request fails too, the model is down and the run stops.

The current code refuses these runs as made by an earlier version, and asks for a new analysis. The script reads them
all the same: it replaces the checks of freshness (`premap.current`, `engine_pass.from_source`,
`engine_pass.configured_languages`, and the fingerprint of the parser in `snapshot` and `semantic_index`). The edges, the sources and the stores are read as
they were recorded.

An addition is judged by reading the project's source at its pin, with a `file:line` for each verdict, in
[judgements.json](judgements.json):

- **confirmed**: the source shows it.
- **false**: the source contradicts it.
- **not shown**: the source given neither shows nor contradicts it. It is reported and is not a gain.

What is judged: every distinct edge a model rule adds, up to 10 for each rule in the order of the SHA-256 of the edge;
every accepted event path; every declared arrow of the three maps, the arrows that rest on the model's word; of the cards,
those of the first repetition: all the flow cards, and 10 symbol cards for each project in the order of the SHA-256 of the
symbol. One line of a flow card and one item of a symbol card are one statement each.

## Decision rule

Written before the counts. What was already known then:

- With no rule Bank of Anthos has 39 entries, 21 offered routes, 10 called, 8 linked, 14 stores, and 2 entries that reach
  a write. Linkding has 52 entries, 52 offered routes, 2 called, none linked, 1 store, and no entry that reaches a write.
  So on Linkding no event path can be accepted, whatever the model answers.
- The scores of [blind-discovery](../blind-discovery/README.md) on the same projects, where a model worked with the tools
  of Daodan in a session. The functions of step 8 were never measured with a real model.

**Stage 1, no model.** It counts the room the code leaves. A function goes on to stage 2 if at least one project leaves
it something to add: a route called and not linked or a gap of the links; a reference node that no module or store
recovers; an entry with a flow or a symbol without a card.

**Stage 2, with the model.** In both projects, unless it says otherwise:

| Function | It is worth its calls if | It is not if |
| --- | --- | --- |
| Link rules | In at least two repetitions of three they add at least one confirmed edge | A repetition adds a false edge or loses an edge of the code |
| Event paths | Where at least one entry reaches a write, in at least two repetitions of three at least half of those entries have an accepted path | An accepted path is false |
| System map | In at least two repetitions of three it recovers at least half of the reference nodes, more than arm A does, with at least 2/3 of its nodes right and at least one proved path to a write of the reference | A declared arrow is false |
| Cards | At least half of the cards asked for are written | More than 5% of the judged statements are false |

The thresholds of the system map and the zero on links are those of D20.4 in
[blind-discovery](../blind-discovery/README.md). The cards have a tolerance because they are text a person reads and no
later step computes on them. If in two repetitions of three the call a function depends on cannot be read, that function
is suspended on that project: the measure says nothing of its content.

Reported without a threshold: what changes among the three repetitions, the calls, the tokens and the time.

A function that fails is not removed here. The result goes to the proposal, and what to do with it is the owner's
decision.

**Example.** If in Linkding the model writes a rule that links the browser extension to a route that does not exist, the
link rules fail, even with ten right edges in Bank of Anthos.

### Changed after the first calls

Written on 27 December 2026 at 18:00 in Italy, with four repetitions finished. Known at that point: the state, tokens and
time of each call, the reports of the three functions and how many edges were added. No answer, edge, card or map had been
read.

1. The first start stopped after two calls, on the fingerprint of the parser. Nothing of it was kept.
2. The script discarded a repetition for any failed call. The rule above discards it only for a failure in transport.
   All seven failed calls had reached the output limit of the profile, 16,384 tokens, four of them before writing
   anything. They are answers that cannot be read, so the four repetitions count. They become repetitions 1 and 2
   of each project, in the order they ran, and only the third is still asked.
3. The map of the system could not be read in either repetition of Bank of Anthos, so it is already suspended there. To
   learn whether the limit is the only reason, the links and the map are asked again with a limit of 49,152 tokens, three
   repetitions for each project. This **wide** arm follows the same rows of the table. It is reported apart and does not
   change the verdict of the product's profile.

Added later the same day, before the wide arm started and after reading the answers of repetitions 1 and 2:

4. The product offers the event paths in the order of the list and stops at 16. In Bank of Anthos the two entries that
   reach a write are the 46th and the 53rd of 58, so the model is never asked about them. The wide arm offers only the
   entries that reach a write, to learn how the model answers there.

Added at 19:00 in Italy, after six repetitions and one of the wide arm, before the repaired arm started:

5. The rules, the nodes and the flows of every answer that could be read are empty objects, `{}`. The answer schema
   declared them as `{"type": "object"}` and nothing else, and the server that decodes to the schema then lets the model
   write nothing inside. The same question with the shop asked twelve times shows it: 3 empty answers of 3 with that
   schema, none of 9 with `"additionalProperties": true`, with declared properties or with no schema. So the wide
   arm could not answer its question and was stopped after one repetition.
6. The schema is corrected in `graph_consolidation.py`. The **repaired** arm asks the links and the map again with it,
   with the profile's own limit, on the entries of point 4, three repetitions for each project. It follows the same rows
   of the table and gives the verdict on the link rules and on the map. It runs on `develop` of the same evening, while
   another measure uses the same server, so its times are not comparable with those of the first arm.

Added at 19:55 in Italy, after the repaired arm and before the last one:

7. With the corrected schema the answers are full, but the map still reached the output limit in five repetitions of six.
   Point 5 first said that the limit was not a reason: it is the second one. The **repaired-wide** arm asks the map alone
   with the corrected schema and 49,152 tokens, from the link rules the repaired arm left, three repetitions for each
   project. It gives the verdict on the content of the map. No arm is added after this one.
