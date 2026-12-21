# D03.2b · File evidence and module ownership

## Decision rule

Keep the [43 original expectations](module-cases.json) and their pinned revisions. Score the
14 assignments missing a unit separately from the four scanner-only controls. Inspect the GeoLibre
root control separately. A virtual tree can hold a file without proving that a build unit owns it.
Require an actual unit at the expected root for a verdict about that unit. An excluded declaration
or an unavailable model leaves its assignment open. A passing negative needs a unit to inspect.

Use [two additional projects](module-boundaries.json) as independent checks. Bottom and Kuvasz declare
MkDocs and Material in their documentation dependencies. Kuvasz also has a nested uv project and
a Gradle root. A root must not inherit a tool solely from a nested build. Compare the inventory,
files offered to the scanner, declared signs and actual recipients separately.

Change a product rule only if the same loss occurs on at least two independent projects. Preserve
explicit exclusions, negative controls and unrelated module assignments. Leave tool selection to D04.4.
Count a change of recipient only when the evidence file is known. A comparison of fast scans cannot
establish what a missing build model would return.
