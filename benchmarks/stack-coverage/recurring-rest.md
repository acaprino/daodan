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
