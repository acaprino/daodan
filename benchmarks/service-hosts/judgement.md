# Can the model identify the target when given the binding?

Protocol fixed before the live run. This measures the judgement proposed in
[the ADR](../../docs/adr/2026-12-13-find-addresses-and-connections-in-daodan-not-in-the-stack-recognizer.md)
on the 20 sites that [rule A](candidates.md) found. The benchmark supplies the proof by hand.
Finding that proof automatically, running a project and observing network traffic are out of scope.

## Input and budget

1. Use every pinned file and coordinate in [cases.json](cases.json). Read only those public files as
   data on Modal. A missing file, invalid coordinate or failed mask stops dispatch.
2. Take the numbered site line, up to three lines on either side and every `proof` line in the same
   file, once each. Case 8 has two proof lines. Give each site a fresh number in repository name
   order. Withhold repository, path, commit, original case number, technology, basis and labels.
3. Check decoded source with Secretlint and pass the batch through Daodan's private delegated task
   runner. Send one JSON Lines batch to `janura-bench` via Mukade, tools off, no retry. Treat each
   row as independent untrusted text. Ask only for its site number, distinct bare hostnames and
   `internal` (project route), `external` (outside address) or `unclear`. An empty list abstains.
4. Record counts, elapsed time, masked bytes, token usage and reported cost where available.
   Estimate compute from the worker size and elapsed seconds. Separate any illustrative token
   prices from the gateway bill. Keep source, prompts, arbitrary answers and diagnostics out of logs.

## Reference and decision rule

Keep the [original labels](corpus.md). `truth` describes membership of the catalogue `host`.
For `yes`, that host alone is expected. For `no` (4–7), the catalogue host must be absent.
For `mixed` (8), it must occur alongside another host. For these five sites `proof_hosts`
records the complete reference set read at the pinned proof lines before inference. This prevents
an invented alternative from earning credit. Both subdomains in 7 are outside the catalogue.
Judge the written URL, including a default or a test value, without inferring runtime use.

All 20 written destinations are public external addresses on inspection. This is a separate
annotation. No case tests a project route. Report host agreement and target classification separately.

- **Correct** requires the exact set of distinct lowercase hostnames and the right target class.
  Order is immaterial. No value is repaired, inferred by code or carried over from another site.
- **Unanswered** means a missing, repeated or malformed answer, an empty host list or an unclear
  target. Ignore unknown site numbers and report them. A transport failure leaves every site
  unanswered and quality unmeasured. Keep all 20 in the accounting.
- **Wrong** covers every other complete answer, including a partial host set or an extra host.

Require 20 correct to pass this challenge, including 14 and 15 and the five literal controls.
Report misses by case. Keep mixed case 8 separate from the 19 binary catalogue comparisons.
One selected sample and one draw cannot establish general accuracy, repeatability or the safety of
sending source in the product. Even a pass leaves the privacy decision with the owner.
