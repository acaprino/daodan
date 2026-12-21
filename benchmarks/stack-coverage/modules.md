# D03.2a · Recognition by site and module

## Decision rule

Freeze [the expected sites](module-cases.json) before the fast scan. Record the inventory, declared sign at the cited
file, module assignment and source selection separately. A missing physical unit in fast mode leaves its final
assignment pending. Record virtual recipients as observed. Do not count an absent module as a passing control.
For a control module, inspect the whole assignment, including signs from outside its folder. Change a rule only
for a scanner defect reproduced in at least two independent projects. Preserve the controls and keep routing in D04.4.

- [uv](https://docs.astral.sh/uv/concepts/projects/layout/) creates a lock beside the project file. The locked
  local package has the manifest name and source directory `.` in each pair. A [standard Python lock](https://packaging.python.org/en/latest/specifications/pylock-toml/)
  alone cannot identify uv. NormCap cases 15 and 26 are historical comparisons only.
- [Compose](https://docs.docker.com/compose/intro/compose-application-model/) declares services. Require the Compose
  and Docker signs at the same file. Linkding's two test stacks have their own files in addition to the root stack.
  The isolated Dockerfile should declare Docker alone.
- [MkDocs](https://www.mkdocs.org/user-guide/configuration/) and [Zensical](https://zensical.org/docs/setup/basics/)
  both accept `mkdocs.yml`. NormCap and GeoLibre declare and invoke Zensical. Paperless uses its TOML configuration.
  Atuin declares [Material](https://squidfunk.github.io/mkdocs-material/getting-started/), locks MkDocs and runs
  `mike deploy` in `docs`. Its Cargo root must not inherit the documentation stack.

The first scan found Atuin's three documentation files in the inventory, marked as documentation and withheld
from the recognizer. Before editing its rules, add two isolated controls with identical configuration. Only one
declares `mkdocs-material`. Require both MkDocs and Material there, neither on the configuration alone.
