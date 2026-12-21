# D03.2f · Groups 3–8

## Protocol before measuring

Keep the [original order, official sources and pinned revisions](matrix.json).
For each group take the signal in the table and review the nearest negative
case on a different file. Score a site only when the file is in scope and
the specified signal is present. Inputs that are missing, ambiguous or
outside the inventory stay visible with the reason. Keep the module path and
the source location separate. Count at most one independent project per
technology per revision. Require at least two eligible misses in independent
projects before adding code. Keep package identities, registries and runtime
connections separate. A dependency feature, URL in prose or shared name
alone cannot establish a second observation.

| Group | Identity | Positive | Insufficient |
| --- | --- | --- | --- |
| 3 | [tanstack-query](https://tanstack.com/query/latest/docs/framework/react/installation) | npm:@tanstack/react-query | @tanstack/react-router alone |
| 3 | [husky](https://typicode.github.io/husky/get-started.html) | npm:husky and .husky/pre-commit | git hooks alone |
| 3 | [crates.io](https://doc.rust-lang.org/cargo/reference/source-replacement.html) | explicit registry index sparse+https://index.crates.io/ | Cargo.toml alone or an explicit replacement mirror |
| 3 | [ios](https://developer.apple.com/documentation/xcode/build-settings-reference) | iPhoneOS SDKROOT with IPHONEOS_DEPLOYMENT_TARGET | macOS target or Swift alone |
| 3 | [zustand](https://github.com/pmndrs/zustand) | npm:zustand | React alone |
| 4 | [crossterm](https://github.com/crossterm-rs/crossterm) | crates:crossterm | feature on ratatui alone is not a direct dependency |
| 4 | [i18next](https://www.i18next.com/overview/getting-started) | npm:i18next | i18n directory alone |
| 4 | [lint-staged](https://github.com/lint-staged/lint-staged) | npm:lint-staged or .lintstagedrc.json | Husky alone |
| 4 | [rustls](https://github.com/rustls/rustls) | crates:rustls | rustls-tls feature alone for a direct dependency |
| 4 | [tracing](https://github.com/tokio-rs/tracing) | crates:tracing | tracing-subscriber alone |
| 5 | [node:test](https://nodejs.org/api/test.html) | import of node:test | node:assert alone |
| 5 | [pytest-cov](https://github.com/pytest-dev/pytest-cov) | pypi:pytest-cov | coverage alone |
| 5 | [handlebars](https://handlebarsjs.com/guide/installation/) | npm:handlebars | Mustache template alone |
| 5 | [jsdelivr](https://github.com/jsdelivr/jsdelivr) | cdn.jsdelivr.net/npm/ resource | unpkg.com |
| 5 | [maven central](https://central.sonatype.org/consume/consume-apache-maven/) | explicit repo.maven.apache.org/maven2 | pom.xml alone |
| 6 | [Sonatype](https://central.sonatype.org/publish/publish-portal-ossrh-staging-api/) | publisher ossrh-staging-api.central.sonatype.com | org.sonatype.oss parent alone |
| 6 | [Quay](https://docs.redhat.com/en/documentation/red_hat_quay/3/html/about_quay_io/image-tags-overview) | OCI image quay.io/org/image:tag | ghcr.io/org/image:tag |
| 6 | [Authelia](https://www.authelia.com/integration/deployment/docker/) | docker.io/authelia/authelia | OIDC configuration alone |
| 6 | [Azure Pipelines](https://learn.microsoft.com/en-us/azure/devops/pipelines/yaml-schema/steps-task?view=azure-pipelines) | pipeline task VSBuild@1 | ci.yml alone |
| 6 | [Buildkite](https://buildkite.com/docs/pipelines/configure/defining-steps) | .buildkite/pipeline.yml with command steps | unrelated pipeline.yml |
| 7 | [Docker Swarm](https://docs.docker.com/engine/swarm/stack-deploy/) | docker stack deploy with stack file | docker compose up |
| 7 | [Istio](https://istio.io/latest/docs/reference/config/networking/gateway/) | networking.istio.io Gateway | gateway.networking.k8s.io Gateway |
| 7 | [Jina Reader](https://jina.ai/reader/) | request to https://r.jina.ai/<url> | jina.ai home page |
| 7 | [Mergify](https://docs.mergify.com/configuration/file-format/) | .mergify.yml with rules | generic GitHub merge queue |
| 7 | [OpenStack](https://docs.openstack.org/nova/latest/user/metadata.html) | /openstack/ on metadata server | link-local host alone |
| 8 | [Wasmtime](https://raw.githubusercontent.com/bytecodealliance/wasmtime/main/crates/wasmtime/Cargo.toml) | crates:wasmtime | wasm32-wasi target |

A package given by name must be a direct declaration, including aliases
resolved by its reader. For Husky report the package separately from an
active hook. For crates.io accept Cargo's canonical git index in a lock as
well as the sparse index. Both identify a package source. For iOS require
both settings in an iPhone target. For an image keep the actual registry.
For jsDelivr require an actual script or stylesheet resource. For a CI file
check its path and structured steps. Avoid inferring any command ran.

Compare the shipped scanner at .25 with its successor on identical files.
Record package changes, lost technology IDs, negative controls and unresolved
assignments. Retain the original .25 results even when a rule is deferred.

## Selection before the first run

[38 projects](recurring-rest-cases.json) include one negative control per
technology. The group number is for reporting only. Rows marked `boundary`
are unscored. They retain Quay publishing variables, a Swarm file without a
deployment command, Keystone without metadata discovery and a Wasmtime
download without a Rust dependency. Azure Pipelines already has a filename
rule (`azure.ci`). Review its actual `task` declarations under that ID.
For Sonatype the selected files declare the official
[Central publishing plugin](https://central.sonatype.org/publish/publish-portal-maven/)
with both coordinates, a publishing declaration equivalent for this purpose
to the staging endpoint. Neither proves a successful upload.

## Results on 21 December 2026

The [79 observations](recurring-rest.json) cover 38 pinned projects. The table counts a
declaration once per selected file. The report retains the original site, the literal
comparison and the sign emitted by the reader. A host mention is counted separately.
A correct negative means the named technology was absent at the control site.
The same technology can occur elsewhere in the module.

| Group | Positive sites | Original .25 | Wider inventory .25 | .26 declarations | .26 host mentions | Negative controls passed | Unscored |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 3 | 10 | 0 | 0 | 10 | 0 | 5 | 0 |
| 4 | 10 | 0 | 0 | 10 | 0 | 5 | 0 |
| 5 | 11 | 0 | 0 | 11 | 0 | 5 | 0 |
| 6 | 8 | 0 | 1 | 7 | 0 | 5 | 2 |
| 7 | 8 | 0 | 0 | 4 | 2 | 5 | 2 |
| 8 | 1 | 0 | 0 | 0 | 0 | 1 | 1 |
| Total | 48 | 0 | 1 | 42 | 2 | 26 | 5 |

The first run missed 43 declarations and could not see five files. Step 1 admitted 29
more files (20,014 to 20,043), including two Maven wrapper properties files, two Buildkite
pipelines and one Azure pipeline. The vendored label on wrapper files preserved their
evidence. The scanner comparison kept those 20,043 files and the same multiset of
5,394 package declarations. Neither change removed any prior technology ID.
All 26 controls passed at every stage.

### How to read the exceptions

The literal comparison finds 35 matches. Seven more have evidence in the pinned file.
The reference lines stay fixed. Preserve the difference when comparing another release.

- Spring Boot Admin and PDFsam report the full Maven coordinates including the group.
  Gotify reports the Docker Hub prefix on the image. These three have `missing value`
  for the shorter expected string.
- Bootzooka and Huginn locate the first rule one line below its key. Atuin locates
  the YAML command value on line 87 after the key on 86. WinUI Gallery is recognized
  from its filename in both wider scans, with no line for the task. These four have
  `wrong line` in the literal report. The file rule alone cannot identify the task.
- A null line records a file-level sign. The pinned line in the case list is a manual
  reference. Of the 42 declarations, 11 have a scanner line and 31 have only the file.
- Reflex LLM Examples and Tududi mention `r.jina.ai` on lines 16 and 339. These remain
  misses for a declaration. Neither mention proves a request.

**Four sites still lack a matching sign.** Only eShop's generic `ci.yml` needs a new
Azure rule after the inventory change. Robot Shop has a Swarm deployment command,
Glances an OpenStack metadata path and Lapce a Wasmtime dependency. Each has only one
eligible example of its kind. The five boundary observations in the selection above
supply no second project. This also leaves Quay without a qualified image site.

**Module attribution.** The fast pass places 33 of the 42 declarations in the expected
module. Nine remain at the root while the expected path is absent from the model.
These are Bootzooka (`ui`), Atuin (two in `crates/atuin`), Codex Monitor
(`src-tauri/gen/apple`), LLDAP (two in `server`, one in `app`), Yazi (`yazi-shim`)
and Microblog (`app/templates`). The expected path alone supplies no evidence of an
independent build. A native model is needed to assess the ownership. These measurements
use no project commands.

### Package and registry review

The initial .26 archive at `92159f4e5` missed Codex Monitor because its OpenStep
reader rejected an unquoted absolute shell path. The correction uses the
[project parser](https://github.com/rorkai/rork-xcode) (Apache-2.0) with a fixture
covering the shell path and both numeric and string deployment targets. The
[properties reader](https://github.com/properties-file/properties-file) is MIT.
Both are distributed in the scanner. Previous IDs, stored maps and the Daodan
version are preserved.

The repeat also detected iOS in Jellyfin's Xcode project. The fixed iOS cases were
Codex Monitor and IceCubesApp, so the extra project contributes no additional point.

Of 21 new scanner IDs, 14 add entries and seven join existing ones. D03.3 corrects
ten names retained for old maps. See the [explicit list](../../stack-analyzer/src/catalogue.ts).
The registry has 2,712 entries, of which 1,373 come from Stack Analyzer and 1,363
have detection support. A sign can be as narrow as a host mention.
The [credential review](../secret-detection/stack-review.json) adds 14 consumers and
seven pending reviews. The same 543 probes give 416 passes and 127 known misses.
These figures describe the probes, not the security of any project.

### Repeat the comparison

Use separate work directories and a clean Daodan checkout for each of the three
commits in `stages`. Keep the same pinned case list and the same commits of the projects.
The first two runs used the shipped .25. The final run uses the archive digest in the report.
Only the order of independent project scans may change.

```sh
python -I -B benchmarks/stack-coverage/module_scan.py --work "$work" \
  --cases benchmarks/stack-coverage/recurring-rest-cases.json --out "$work/report.json"
```

With the final checkout, pass the roots in stage order.

```sh
python -I -B benchmarks/stack-coverage/module_groups.py \
  "$before/report.json" "$inventory/report.json" "$after/report.json" \
  --snapshots "$before/snapshots" "$inventory/snapshots" "$after/snapshots"
```

Each `changes` pair gives the inventory delta followed by the scanner delta.
Each `observations` triple uses the same stage order. Each sign gives kind, value
and emitted line. Host lines, owner candidates and source files stay separate.
