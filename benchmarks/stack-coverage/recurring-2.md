# D03.2f · Second group of recurring technologies

## Decision rule before measurement

Use the [same sites](recurring-2-cases.json) at the [pinned revisions](matrix.json).
Measure the shipped .24 scanner before any changes. Count a result only when
the file reached the scanner and the declaration has the expected value in
that file. Keep the module shown by fast discovery separate from recognition.
Require a reproducible miss in two independent projects before changing a rule.

| Technology | Positive evidence | Insufficient alone |
| --- | --- | --- |
| [jsdom](https://github.com/jsdom/jsdom) | Direct npm dependency on jsdom | Jest environment name or jest-environment-jsdom |
| [CocoaPods](https://guides.cocoapods.org/using/using-cocoapods.html) | Podfile.lock with a COCOAPODS version and a Podfile alongside it | An iOS app property list |
| [Uvicorn](https://www.uvicorn.org/installation/) | Python dependency including optional groups and the standard extra | Import of a FastAPI middleware |
| [Google Fonts](https://developers.google.com/fonts/docs/css2) | HTML stylesheet link to the Google Fonts CSS API with a family | Local fonts.css or a preconnect hint |
| [reqwest](https://docs.rs/reqwest/latest/reqwest/) | A Cargo dependency, directly or inherited by a member from its workspace | A different HTTP client such as gloo-net |

Neither mobile project needs a literal Ruby `pod` call. Both record the
resolver directly in the lockfile. Do not execute a Podfile. Check the
HTML stylesheet independently from the preconnect links in Codex Monitor.
The source is a declaration. Runtime requests, installed versions and
native module assignments require separate observations.

## Extension before testing two more pages

The eight-project run at `03b460dee` classified Codex Monitor's page as
documentation. Keep it in the report. LLDAP was the only eligible page
in that sample. Apply the same rule to the application pages in Litestar
Fullstack and SvelteKit RealWorld, which link to the current and previous
versions of the [CSS API](https://developers.google.com/fonts/docs/getting_started).
The latter uses a scheme-relative URL. Score the original and additional
projects separately.
