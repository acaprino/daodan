# Registry notices

`service-registry.json` is built by `daodan/core/registry_build.py` from the sources below, at the versions recorded in the file's `versions` field.

## Mercury manager metadata and lockfile readers

The [manager metadata](../../mercury/src/managers.json) records identifiers, categories and the presence
of default file criteria from [Renovate](https://github.com/renovatebot/renovate) 44.239.1, AGPL-3.0-only.
Mercury maintains its own selectors. Daodan does not ship, install or run Renovate.

[OSV-Scalibr](https://github.com/google/osv-scalibr), Apache-2.0, supplies the lockfile readers that Mercury
ships as WebAssembly, at the revision of [its Go module](../../mercury/scalibr/go.mod). Its license and those of
the Go modules compiled with it are in `scalibr/LICENSES.txt` of `mercury.tgz`. Each npm package of that archive
has its license in its own folder or, when the published package carries none, in [`licenses/`](../../mercury/licenses).
That folder also has the licenses of the code compiled into the WebAssembly of a package.

The [pins](../../mercury/upstream/sources.json) identify the archives of the two projects that maintenance
compares. Their hashes stay outside the runtime package.

## Mercury (serialized as stack-analyser)

The ids, names, types and hosts of entries made from a rule come from [Daodan's Mercury](../../mercury/), derived from [specfy/stack-analyser](https://github.com/specfy/stack-analyser). The registry records the bundled version in `versions`. The module holds the detection rules.

```
The MIT License

Copyright (c) 2023 Specfy (https://www.specfy.io)

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in
all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
THE SOFTWARE.
```

## CNCF Landscape

Names, categories and sites of entries marked `cncf-landscape` come from the [CNCF Landscape](https://github.com/cncf/landscape) (`landscape.yml` at commit `75b47639d132b3a7afa31ecc84a90f61b8072dd6`), © the Cloud Native Computing Foundation and contributors, licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Changes: categories are mapped to node types, member and certified-vendor categories are left out, entries are merged by name with the other sources.

## Simple Icons 16.37.0

The files in `marks/` named by an entry whose `from` has `simple-icons` are the SVGs of [Simple Icons](https://simpleicons.org/), released under CC0-1.0, reduced to drawing by `registry_build.py` (`clean_svg`) with the collection's brand colour as `fill`. The marks themselves remain the property of their owners; see the project's [disclaimer](https://github.com/simple-icons/simple-icons/blob/develop/DISCLAIMER.md) before showing them.

## Daodan's tiles

Each file in `marks/` is a tile: Daodan's own frame (a white rounded panel, a grey border, a magenta accent) around the mark, which keeps the shape of its source (Simple Icons, Rune Icons Brands, or the owner's SVG for an official mark) and the brand colour its source records. A mark too light for white (under 3:1, or a Rune brand whose `tone` is `dark`) has the dark panel. `registry_build.py` makes the tile (`tile`). The frame is Daodan's; the mark inside remains the property of its owner, under the terms of its source above and below.

## Rune Icons Brands 0.1.0

Sites and marks of the entries whose `from` has `rune-brands` come from [Rune Icons Brands](https://www.runeicons.com/brands) (npm `runeicons-brands` 0.1.0, <https://github.com/Runeicons/runeicons/tree/main/packages/runeicons-brands>): the brand's `site` where the entry has none and the site is a page (a site that names an image, the source of the logo, is left out), and its SVG, reduced to drawing by `clean_svg` and put in Daodan's tile, clipped to the mark's own box, where neither Simple Icons nor an official mark gives one. The mark of such an entry is Rune's when Simple Icons is not in its `from` and `registry-additions.json` gives it none.

The package's notice: the Apache License 2.0 of Rune Icons covers only the package's code, not the logos. "Every logo is a trademark of its owner, included only so developers can identify the brand. Rune Icons is not affiliated with, sponsored by, or endorsed by any of them. Each logo keeps the license it was published under", which the package writes in the `license` field of the brand, with the owner's `guidelines` where it has them; the license of each file is the one the pinned package lists for its slug. The marks remain the property of their owners. They are used as published until Daodan draws them again ([ADR](../../docs/adr/2026-11-29-use-rune-brand-marks-as-published-until-redrawn.md)).

## Official marks

Marks of services that Simple Icons does not have, published by their owner and shipped in `marks/` (named by the entry's `mark`), reduced to drawing by `clean_svg`. `registry-additions.json` keeps the same record (`mark_origin`: URL, terms page, the day the file was taken). The marks remain the property of their owners.

- `checkov`: <https://raw.githubusercontent.com/bridgecrewio/checkov/main/docs/web/images/checkov-logo.svg>, taken 2026-11-18. Terms: <https://github.com/bridgecrewio/checkov/blob/main/LICENSE>. Apache-2.0: the Contributors grant "a perpetual, worldwide, non-exclusive, no-charge, royalty-free, irrevocable copyright license to reproduce, prepare Derivative Works of, publicly display, publicly perform, sublicense, and distribute the Work"; section 6 grants no trademark rights "except as required for reasonable and customary use in describing the origin of the Work".
- `dokku`: <https://raw.githubusercontent.com/dokku/dokku/master/docs/assets/dokku-logo.svg>, taken 2026-11-18. Terms: <https://github.com/dokku/dokku/blob/master/LICENSE>. MIT licence of the repository, which holds the file (docs/assets): the right "to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies"; no trademark statement found.
- `expodev`: <https://raw.githubusercontent.com/expo/logos/main/svg/logo-type-a.svg>, taken 2026-11-18. Terms: <https://expo.dev/brand>. "Use a permitted Expo logo to inform others that your project integrates with Expo."
- `pinecone`: <https://www.pinecone.io/images/brand/pinecone-logomark-black.svg>, taken 2026-11-18. Terms: <https://www.pinecone.io/brand/>. "You may: Use the Pinecone name and logo to refer to Pinecone and its products accurately. Show that your product uses, integrates with, or is built on Pinecone."
- `supabase.auth`: <https://supabase.com/brand-assets/supabase-icon-green-transparent.svg>, taken 2026-11-18. Terms: <https://supabase.com/brand-assets>. "Use the Supabase logos only to refer to Supabase. Do not change the files or the logo colors." The file is the owner's, reduced to drawing by `clean_svg` with the shapes and colours as published.
- `supabase.functions`: <https://supabase.com/brand-assets/supabase-icon-green-transparent.svg>, taken 2026-11-18. Terms: <https://supabase.com/brand-assets>. "Use the Supabase logos only to refer to Supabase. Do not change the files or the logo colors." The file is the owner's, reduced to drawing by `clean_svg` with the shapes and colours as published.
- `supabase.postgres`: <https://supabase.com/brand-assets/supabase-icon-green-transparent.svg>, taken 2026-11-18. Terms: <https://supabase.com/brand-assets>. "Use the Supabase logos only to refer to Supabase. Do not change the files or the logo colors." The file is the owner's, reduced to drawing by `clean_svg` with the shapes and colours as published.
- `supabase.realtime`: <https://supabase.com/brand-assets/supabase-icon-green-transparent.svg>, taken 2026-11-18. Terms: <https://supabase.com/brand-assets>. "Use the Supabase logos only to refer to Supabase. Do not change the files or the logo colors." The file is the owner's, reduced to drawing by `clean_svg` with the shapes and colours as published.
- `supabase.storage`: <https://supabase.com/brand-assets/supabase-icon-green-transparent.svg>, taken 2026-11-18. Terms: <https://supabase.com/brand-assets>. "Use the Supabase logos only to refer to Supabase. Do not change the files or the logo colors." The file is the owner's, reduced to drawing by `clean_svg` with the shapes and colours as published.
- `twentycrm`: <https://raw.githubusercontent.com/twentyhq/twenty/main/packages/twenty-website/public/images/core/logo.svg>, taken 2026-11-18. Terms: <https://twenty.com/terms>. "Please do not use the Twenty name or logo in a way that suggests endorsement or affiliation without our permission; using them to truthfully refer to the open-source project is fine." The same section grants no rights in the trademarks.

## Daodan's pictograms of the cloud services

The marks of the services of AWS, Azure and Google Cloud (an entry of `registry-additions.json` whose `by` is `daodan`) are drawings of Daodan's: a pictogram drawn from nothing on Daodan's tile, in the colours the provider's own icon of that service has. No path of a provider's icon is in them, and none is the provider's icon or its logo; the names of the services remain their owners'. The providers' icon packages are not shipped ([ADR](../../docs/adr/2026-11-18-draw-cloud-service-pictograms-instead-of-shipping-provider-icons.md)).

- AWS, 47: `aws.amplifyhosting`, `aws.apigateway`, `aws.athena`, `aws.bedrock`, `aws.cloudfront`, `aws.cloudsearch`, `aws.cloudwatch`, `aws.codebuild`, `aws.codepipeline`, `aws.cognito`, `aws.comprehend`, `aws.documentdb`, `aws.dynamodb`, `aws.ebs`, `aws.ec2`, `aws.ecr`, `aws.ecs`, `aws.efs`, `aws.eks`, `aws.elasticache`, `aws.fargate`, `aws.glacier`, `aws.glue`, `aws.kafka`, `aws.kinesis`, `aws.kms`, `aws.lambda`, `aws.lightsail`, `aws.memorydb`, `aws.mq`, `aws.neptune`, `aws.opensearch`, `aws.polly`, `aws.rds`, `aws.redshift`, `aws.rekognition`, `aws.s3`, `aws.sagemaker`, `aws.secretsmanager`, `aws.ses`, `aws.sfn`, `aws.sns`, `aws.sqs`, `aws`, `aws.timestream`, `aws.transcribe`, `aws.translate`.
- Azure, 14: `azure.aks`, `azure.ci`, `azure.cosmosdb`, `azure.functions`, `azure.maps`, `azure.mariadb`, `azure.mysql`, `azure.openai`, `azure.postgres`, `azure.redis`, `azure.sql`, `azure.staticwebapps`, `azure.storage`, `azure`.
- Google Cloud, 29: `gcp.aiplatform`, `gcp.appengine`, `gcp.artifactregistry`, `gcp.bigquery`, `gcp.bigtable`, `gcp.cloudbuild`, `gcp.cloudrun`, `gcp.dataflow`, `gcp.dataproc`, `gcp.datastore`, `gcp.dialogflow`, `gcp.dns`, `gcp.functions`, `gcp.gce`, `gcp.gcs`, `gcp.gke`, `gcp.kms`, `gcp.language`, `gcp.logging`, `gcp.memorystore`, `gcp.pubsub`, `gcp.secretmanager`, `gcp.spanner`, `gcp.speech`, `gcp.sql`, `gcp`, `gcp.tasks`, `gcp.vertex`, `gcp.vision`.

## Additions

`registry-additions.json` holds the entries and the fields the catalogs lack. Each record says where it comes from in
`by`:

- `catalog`: curated. `category` says whether an entry is a framework, library, tool or service; `surface` says what an
  app of a framework or toolkit runs on (`web`, `webview`, `desktop`, `tui`, `android`, `ios`, `windows`, or a list of
  them).
- `corpus`: names and categories of technologies found in analysed projects.
- `model`: names, types and sites proposed by a model.
- `official`: the owner's mark of an entry (see «Official marks»).
- `daodan`: a pictogram drawn by Daodan (see «Daodan's pictograms of the cloud services»).

No record holds a detection sign: `registry_build.py` refuses `signs` and `wrong_signs`, because recognition is Stack
Analyzer's.

## Linguist (the catalogue of file formats)

`daodan/formats/data/linguist-catalog.json` is built by `daodan/formats/catalog.py` (`python -m daodan.formats build`) from `lib/linguist/languages.yml`, `vendor.yml` and `documentation.yml` of the [github-linguist](https://github.com/github-linguist/linguist) gem, at the version and sha256 recorded in the file's `source` field. It keeps the names and types of Linguist's languages and its path expressions as a static initial base alongside `daodan/formats/data/file-formats.json`; no rule, sample, code or grammar of Linguist is copied or executed.

```
Copyright (c) 2017 GitHub, Inc.

Permission is hereby granted, free of charge, to any person
obtaining a copy of this software and associated documentation
files (the "Software"), to deal in the Software without
restriction, including without limitation the rights to use,
copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the
Software is furnished to do so, subject to the following
conditions:

The above copyright notice and this permission notice shall be
included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND,
EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES
OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND
NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT
HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY,
WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING
FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR
OTHER DEALINGS IN THE SOFTWARE.
```

## Secretlint (rules in the secret masking configuration)

`daodan/data/secret-patterns.json` also holds rules written by `daodan/secrets/patterns.py` (`daodan secrets build`) from the rule files of [Secretlint](https://github.com/secretlint/secretlint) (`src/builtin/rules/*/index.ts` of its npm package `@secretlint/core`, at the version and sha256 of `patterns.SOURCES`). For each rule the register names it holds the rule's id and its expressions, changed by Daodan: rewritten from JavaScript into RE2's syntax, with the lookarounds at their edges written as groups around the secret. `daodan/secrets/checks.py` ports to Python what each rule's `report` checks, and names the function it ports. No code of Secretlint is executed.

```
The MIT License (MIT)

Copyright (c) 2020 azu

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## Betterleaks (rules in the secret masking configuration)

`daodan/data/secret-patterns.json` is written by `daodan/secrets/patterns.py` (`daodan secrets build`) from `config/betterleaks.toml` of [Betterleaks](https://github.com/betterleaks/betterleaks), at the version and sha256 of `patterns.SOURCES`. It holds, for each rule it takes (all those RE2 compiles but the ones `daodan/secrets/data/secret-rules.json` leaves out), that rule's id, its expression in RE2's syntax and its keywords; no code of Betterleaks is copied or executed.

```
MIT License

Copyright (c) 2026 Zachary Rice

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## Gitleaks

Daodan uses matching detection patterns from [Gitleaks](https://github.com/gitleaks/gitleaks)
`config/gitleaks.toml` at the version and checksum in `patterns.SOURCES`. The catalog records
Gitleaks alongside the other origins of each shared variant.

```
MIT License

Copyright (c) 2019 Zachary Rice

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

## Kingfisher and Veles (rules in the secret masking configuration)

`daodan/data/secret-patterns.json` also holds rules written by `daodan/secrets/patterns.py` (`daodan secrets build`) from two files of [Kingfisher](https://github.com/mongodb/kingfisher) (`crates/kingfisher-rules/generated/rules/kingfisher.yml` and `veles.yml`, at the version and sha256 of `patterns.SOURCES`). For each rule it takes (all those RE2 compiles but the ones `daodan/secrets/data/secret-rules.json` leaves out) it holds the rule's id and its expression, changed by Daodan: rewritten in RE2's syntax (Rust's flag `x` written out), with the group that holds the secret, with keywords Daodan finds in the expression and without the rule's entropy, requirements and validation. No code of Kingfisher is copied or executed.

- `kingfisher.yml`: Kingfisher's own rules. Copyright 2025-2026 MongoDB, Inc. (<https://www.mongodb.com>), source repository <https://github.com/mongodb/kingfisher>, licensed under the Apache License, Version 2.0. Kingfisher's `NOTICE` says that its scanning engine derives from [Nosey Parker](https://github.com/praetorian-inc/noseyparker) (Copyright 2022 Praetorian Security, Inc), which «no longer supplies Kingfisher's candidate detector catalog».
- `veles.yml`: rules Kingfisher adapted from the Veles detectors of [OSV-SCALIBR](https://github.com/google/osv-scalibr). Copyright 2026 Google LLC, licensed under the Apache License, Version 2.0; changed by Kingfisher's importer (`crates/kingfisher-rules/generated/NOTICES.txt` and `provenance.json` of Kingfisher name each source file and its revision).

The Apache License, Version 2.0, is reproduced in [`daodan/security/NOTICE.txt`](../security/NOTICE.txt) and at <http://www.apache.org/licenses/LICENSE-2.0>.

## Titus (rules in the secret masking configuration)

`daodan/data/secret-patterns.json` also holds rules written by `daodan/secrets/patterns.py` (`daodan secrets build`) from the rule files of [Titus](https://github.com/praetorian-inc/titus) (`pkg/rule/rules/*.yml` of its Go module at the version and sha256 of `patterns.SOURCES`). For each rule it takes it holds the rule's id and its expression, changed by Daodan in the same way as Kingfisher's (RE2's syntax with regexp2's `Multiline` written out, keywords Daodan finds, without entropy, requirements, scores and validation). No code of Titus is copied or executed.

Titus's `NOTICE`, as Titus 1.3.1 ships it:

> Titus. Copyright 2026 Praetorian Security, Inc. This product includes software developed at Praetorian Security, Inc. (https://www.praetorian.com/).
>
> Detection rules in pkg/rule/rules/ are derived from NoseyParker (https://github.com/praetorian-inc/noseyparker), which is licensed under the Apache License, Version 2.0. NoseyParker. Copyright 2023-2026 Praetorian Security, Inc.
>
> Additional detection rules in pkg/rule/rules/ (prefixed with "kingfisher.") are derived from Kingfisher (https://github.com/mongodb/kingfisher), which is licensed under the Apache License, Version 2.0. Kingfisher. Copyright MongoDB, Inc.

Titus is licensed under the Apache License, Version 2.0, reproduced in [`daodan/security/NOTICE.txt`](../security/NOTICE.txt) and at <http://www.apache.org/licenses/LICENSE-2.0>.

## Microsoft security-utilities (rules in the secret masking configuration)

`daodan/data/secret-patterns.json` also holds rules written by `daodan/secrets/patterns.py` (`daodan secrets build`) from `GeneratedRegexPatterns/PreciselyClassifiedSecurityKeys.json` of [Microsoft security-utilities](https://github.com/microsoft/security-utilities), at the commit and sha256 of `patterns.SOURCES`. For each pattern it takes it holds the pattern's `Id` and `Name` and its expression, in RE2's syntax as upstream writes it, with the group `refine` as the secret and keywords from its `Signatures`, without the checksum and the other checks of upstream's scanner. No code of security-utilities is copied or executed.

security-utilities's `LICENSE`, at that commit:

```
MIT License

Copyright (c) Microsoft Corporation.

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE
```
