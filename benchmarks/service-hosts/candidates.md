# Can a scan with no rules offer every call site to the model?

Status: protocol only. Nothing here has been measured.

[The proposed decision](../../docs/adr/2026-12-13-find-addresses-and-connections-in-daodan-not-in-the-stack-recognizer.md)
has a scan that finds candidate sites and decides nothing, and a model that judges each one. Its first open choice
is what makes an expression a candidate. Two forces pull apart: a site the scan loses is one the model never sees,
and the cost of the judgement grows with the number of sites.

## Protocol fixed before running the scan

Use the 20 projects of [cases.json](cases.json) at their pinned commits, with the labels of [corpus.md](corpus.md)
unchanged. Read regular source and configuration files from the inventory. Never run a project.

A candidate is a string node, with or without interpolated parts, selected by grammar from the syntax tree
(`daodan/core/languages/_treesitter.py`), outside comments, whose fixed text satisfies one of these rules. No rule
names a service, a library, a function or an identifier.

| Rule | A candidate when the fixed text |
|---|---|
| A, scheme | contains `://` |
| B, authority | has a dot-separated name that the standard URL parser accepts as a hostname with a public suffix shape, and no whitespace |
| C, path | starts with `/` and has a second `/` or an interpolated part |

Measure each of A, A+B and A+B+C, on Modal, once per project:

- candidates per project and per 1,000 inventoried files, and the bytes of the rows a model would receive with three
  lines of context on each side;
- for each of the 20 labelled sites: whether its line is a candidate, and whether the line of its `proof` (the
  binding or the literal) is a candidate;
- scan time and peak memory of the Python worker.

## Decision rule

- A rule set is kept only if the labelled line or its proof line is a candidate in all 20 projects, cases 8, 14 and
  15 included. One missed project rejects the set.
- Among the sets kept, take the one with the fewest candidates.
- If no set is kept, the missed sites are reported with their syntax and the rules are not widened to fit them: a
  case seen on one project gets no rule of its own.
- If the smallest kept set gives more than 500 candidates on the median project, the count is reported as a cost
  the owner has to accept before anything is built.

## What this cannot show

The 20 projects were chosen by searching for interpolated Telegram, OpenAI, GitHub and Twilio hostnames. They say
whether the scan loses known sites. They do not estimate recall on a random repository, nor how well a model judges
a site: that is a second measure, on the same labels, after a rule set is kept.
