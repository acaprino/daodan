# Public catalogs of services and external projects

This note founds the service registry: `daodan/core/registry_build.py` builds `daodan/data/service-registry.json` from
the rule catalogue of the stack-analyser fork Daodan runs, Simple Icons, the CNCF Landscape, Rune Icons Brands and
`daodan/data/registry-additions.json`, each at a fixed version. The decision is in the ADR
[Build the service registry from pinned public catalogs](../adr/2026-12-12-keep-the-service-registry-as-daodans-own-data-built-from-pinned-public-catalogs.md);
recognition itself belongs to the fork
([Recognize technologies only with the stack-analyser fork](../adr/2026-11-27-recognize-the-stack-only-with-the-stack-analyser-fork-from-the-inventory-alone.md))
and the step is described in [03 · Stack recognition](../architecture/steps/03-recognize-stack.md).

**Nature of the document:** a targeted survey for the service registry, not exhaustive. The figures were counted at
the source on 12 November 2026, except where the text says otherwise.

## In short

No catalog gives alone what the registry needs: name, type, site, mark and the signs from which a service is
recognized in code. One gives the signs, one the marks, two widen the coverage. Together they exceed a thousand
entries.

## Catalogs

| Catalog | What it contains | How many entries | Licence | What is missing |
| --- | --- | --- | --- | --- |
| [specfy/stack-analyser](https://github.com/specfy/stack-analyser) | Rules that recognize a technology from code: name, type, packages per ecosystem, prefixes of configuration variables | 798 rules in `src/rules`, split by type: database 95, hosting 45, CI 33, SaaS 33, cloud 31, AI 30 and others | MIT | Site and mark. Coverage across ecosystems is uneven: the Stripe rule lists npm, PHP, Ruby and Go, not Python |
| [Simple Icons](https://github.com/simple-icons/simple-icons) 16.37.0 | Marks: name, drawing, colour | 3,470 | CC0-1.0; the marks stay their owners' | Type, site, signs in code |
| [CNCF Landscape](https://github.com/cncf/landscape) | Cloud and infrastructure products and projects: name, category, site, logo | 2,447 entries in 15 categories and 80 subcategories | Data CC BY 4.0, repository Apache-2.0 | Signs in code |
| [APIs.guru OpenAPI Directory](https://github.com/APIs-guru/openapi-directory) | Public APIs grouped by provider | 2,529 APIs of 677 providers | CC0-1.0 for the repository according to a third-party index; each definition has its own licence; asks for an attribution link | Type, signs in code |
| [enthec/webappanalyzer](https://github.com/enthec/webappanalyzer) | Technologies with category and site, recognized from a running site; continues Wappalyzer | Not counted | GPL-3.0 | Recognizes sites, not code; the licence does not allow copying its data into a plugin under another licence |

Searched and not confirmed: the integration catalogs of Pipedream, Nango and Airbyte.

## Example of a stack-analyser rule

```ts
register({
  tech: 'stripe', name: 'Stripe', type: 'payment',
  dotenv: ['STRIPE_'],
  dependencies: [{ type: 'npm', name: 'stripe' }, { type: 'ruby', name: 'stripe' }, { type: 'golang', name: 'github.com/stripe/stripe-go' }],
});
```

## Trial of stack-analyser on a real case

Version 1.27.6 (published on 18 January 2026, 12 dependencies), run on 12 November 2026 in a Modal container on the
archive of a private project (1,812 files, three folders): 1.6 seconds, no model. It reads manifests and
configuration and does not run the project.

- **It recognizes 25 technologies:** Docker, Firebase, Hugging Face, Resend, React, React Router, Tauri, Tailwind,
  Vite, Radix UI, shadcn, Zod, Phosphor Icons, Playwright, ESLint, plus languages and package managers (Python,
  TypeScript, JavaScript, Rust, Kotlin, npm, Cargo).
- **It does not recognize**, although the manifests declare them: Stripe, MongoDB (Motor and PyMongo), FastAPI,
  Pydantic, Google Gen AI, Google Cloud Secret Manager, Prometheus, Zustand, the Google Play purchases module. On the
  Python side it recognizes 2 packages out of 22.
- **It cannot see** what lives only in configuration outside the archive: Cloud Run and Pub/Sub.

Conclusion: useful as one more source, strong on npm, insufficient alone.

## Other programmatic sources evaluated

Criterion: a source enters if it is public, has a suitable licence and, in the benchmark, recognizes something the
others do not see.

| Source | What it would add | Outcome |
| --- | --- | --- |
| Configuration readers written by Daodan: docker-compose, Dockerfile, Kubernetes manifests, hosting, CI, the `catalog-info.yaml` of [Backstage](https://backstage.io/docs/features/software-catalog/descriptor-format) | The infrastructure level and the architecture the project already declares | To add: no external tool, no model |
| tech-stack-analyzer, a Go rewrite of stack-analyser (MIT according to [pkg.go.dev](https://pkg.go.dev/github.com/petrarca/tech-stack-analyzer)) | Tried on a private project in version 0.7.1: 7.5 seconds, 29 technologies; beyond stack-analyser it finds FastAPI, Pydantic and Android; it does not recognize Stripe, MongoDB and Google Gen AI either | Not adoptable: on 12 November 2026 the GitHub repository answers 404, only the copy in the Go proxy cache remains |
| [InfraMap](https://github.com/cycloidio/inframap) (MIT) | The graph of resources from Terraform | Only for projects with Terraform; better coverage on AWS, unclear maintenance. Not adopted |
| [cdxgen](https://cyclonedx.github.io/cdxgen) (Apache-2.0), commands `evinse` and `saasbom` | External services and endpoints called by the code | Needs Java 21 and long runs with data flow. Not adopted |
| [Syft](https://github.com/anchore/syft) (Apache-2.0) | An inventory of the packages of many ecosystems | Daodan already reads the manifests: it adds no recognition. It could serve the review of dependencies |

## Proposed use

- Base: the rules of stack-analyser, which already have type and signs. The tool itself runs as one more source in
  the static step: it costs a few seconds and no token.
- Marks: Simple Icons, joined by name.
- Widening: the entries of the CNCF Landscape for infrastructure.
- The model proposes only what is missing: site, type where absent, packages of the ecosystems not covered. Only what
  the machine verifies stays.
- To honour: the MIT licence notice and the CC BY 4.0 attribution.

## What the product adopted

- The registry is built from the catalogs above, with the sources and their versions in `registry_build.SOURCES` and
  in the `versions` field of the registry; Simple Icons is pinned at 16.37.0 (`SIMPLE_ICONS`) and the CNCF Landscape
  at a commit (`CNCF_COMMIT`).
- The base is the rule catalogue of the fork release Daodan runs (`stack_analyser.catalogue`), not the rules of
  specfy/stack-analyser. A registry entry holds no signs: recognizing is the release's.
- Rune Icons Brands is one more source of sites and marks, and `registry-additions.json` holds what the catalogs
  lack.
- The licence notices are in `daodan/data/REGISTRY-NOTICES.md`.

## Sources

- [specfy/stack-analyser](https://github.com/specfy/stack-analyser), README and `src/rules` tree read on 12 November
  2026
- [@specfy/stack-analyser on npm](https://www.npmjs.com/package/@specfy/stack-analyser)
- [simple-icons 16.37.0 on jsDelivr](https://cdn.jsdelivr.net/npm/simple-icons@16.37.0/package.json),
  `data/simple-icons.json`
- [cncf/landscape](https://github.com/cncf/landscape), `landscape.yml`
- [APIs.guru, metrics](https://api.apis.guru/v2/metrics.json) and
  [README of the repository](https://github.com/APIs-guru/openapi-directory/blob/main/README.md)
- [enthec/webappanalyzer](https://github.com/enthec/webappanalyzer)
