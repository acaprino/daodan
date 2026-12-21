# D03.2f · First five recurring technologies

## Decision rule before measurement

Use the [pinned projects](matrix.json) and the [same sites](recurring-1-cases.json)
with the shipped .23 scanner on `426870159` and its replacement. Require a missing
declaration in at least two independent projects and a nearby negative. Score
each file only if admitted and scanned. Check the exact value for npm and the
Python registry, and the package operand's line for Dockerfile installations.
The source line in a manifest is a locator for review. The npm and TOML readers
provide file evidence. Keep fast module assignments separate from file results.

| Technology | Positive evidence | Insufficient alone |
| --- | --- | --- |
| [Sass](https://sass-lang.com/install/) | npm dependency on the Sass compiler | A .scss file or sass-parser |
| [PostCSS](https://github.com/postcss/postcss) | npm dependency on postcss | CSS syntax or a plugin |
| [Radix UI](https://www.radix-ui.com/primitives/docs/overview/introduction) | The specific published primitives, even next to an already recognized label | Icons or unrelated scoped names |
| [PyPI](https://docs.astral.sh/uv/concepts/indexes/) | A package in a paired uv.lock records the official PyPI simple index | A Python manifest, another index or an artifact URL |
| [FFmpeg](https://ffmpeg.org/ffmpeg.html) | Explicit installation of the ffmpeg package in a Dockerfile for [Alpine](https://pkgs.alpinelinux.org/packages?name=ffmpeg) or [Debian](https://packages.debian.org/bookworm/ffmpeg) | A wrapper, ffprobe, an image name or a command printed as text |

Keep all existing package facts. A locked registry records a source selected
at resolution time. An install instruction records a build requirement.
Neither establishes a connection, an installed version or an observed execution.
Use static discovery only. Never run a project command.
