# Service modules

## Question

Daodan lists the modules that the build tools of a project declare and, beside them, the services of its Compose files. Which
module does each service start, or is it somebody else's product? Does a model say it better than a rule that asks nothing?

**Example.** The shop's Compose file starts `web` from the image `example/shop`, `jobs` from the folder `web/` and `db` from
`postgres:16`. The first two start the module `shop-web`. The third is a database made by others. In the list of today they are
three more entries, and nothing says that two of them are the shop itself.

### Why only this is asked

The first idea was to have the model check the whole list. On 249 projects of `examples/` analysed in the container, 681 entries of
Daodan's list are not modules of the reference. Read one by one in the sources, they are:

| What the entry is | Entries | Who can say it |
| --- | ---: | --- |
| A service of a Compose file | 276 | The folder, when it is built here. Nobody, when it uses an image |
| A target of a project the reference counts once | 136 | The build tool: a target names its project |
| A file that a make rule writes | 81 | The build tool |
| The same product under a second build tool | 75 | The build tool: the two share the folder |
| A fixture, a template, a written or copied folder | 48 | Often nobody |
| Anything else | 65 | The build tool, for most |

A first question on the whole list was tried on 29 development projects with 158 such entries, before this folder existed (its script is
not kept). It was right on 90 of them (57%), a fixed rule on 109 (69%), and it took away 11 good modules of 170, the rule 2. The model was
better only on the services. So the relations that the build tools already know stay in the code, and the model is asked about the services.

## Component

Nothing in `daodan/` asks this today. `measure.py` holds the question as it would enter Step 4, and the two rules it competes with.

## Method

- **Cases** (`cases.json`): the 62 projects with a service among those entries, at the commits of `examples/<case>/source.json`: 22 for
  development (81 services) and 40 for the test (183 services). The eight projects of [semantic modules](../semantic-modules/README.md) are
  left out. Modules and services come from the container run of 27 December 2026 (Daodan `18ad3dda`), and the start commands are masked
  as every text Daodan sends to a model.
- **What is right** (`wanted`): read in the sources of the project, with the lines (`seen_at`) and the reason (`why`), by AI agents that
  did not have the answers. No person has judged them.
- **Two rules without a model.** *Folders*: a service built here starts the nearest module that holds its build folder, and an image is
  somebody else's. *Names*: the same, but an image that bears the name of the project, of its owner or of a module is the project's. It
  starts the module of its own name, or the largest one that starts a program.
- **The question**: one for each project, with the name of the project, the modules and the services, numbered. One answer for each
  service: whose it is, and the number of the module it starts. An answer is right when both are.
- **The model**: `janura-bench` at `low` effort, through Mukade. An answer lost twice counts as wrong on all the services of the project.

```sh
python benchmarks/service-modules/measure.py ask 4 1,2,3 test       # JANURA_LLM_API_KEY, DAODAN_MUKADE
python benchmarks/service-modules/measure.py score test
```

**Example.** For `web` the model reads `image example/shop:latest` and, at the top, `Project: example/shop`. It answers `project`,
module 1. The rule on the folders sees an image and says `others`. The rule on the names finds `example` and `shop` in it and says module 1.

### What was known before the rule

On the 22 development projects the question is right on 78, 78 and 79 of the 81 services in three repetitions, the folders on 66, the names
on 73. An answer takes about 4 seconds and 300 tokens, and none was lost. The question and the rules were written on these projects, so
these figures decide nothing.

## Decision rule

Written before any answer on the 40 projects of the test. The question enters Step 4 if both hold:

1. in each of the three repetitions it is right on more services than the better of the two rules;
2. in at least two of them it is right on at least 90% of the services.

Otherwise the better rule enters, which asks nothing. Nothing is changed or added after the first answer. In both cases the answer adds a
relation to an entry (`web` starts module 1, `db` is of others) and never takes one away.

## Result

28 December 2026, 40 projects, 183 services, the Janura model. **The question enters Step 4**: in all three repetitions it is right on more
services than the better rule, and on more than 90%.

| Right on | Repetition 1 | Repetition 2 | Repetition 3 |
| --- | ---: | ---: | ---: |
| The question | 172 (94%) | 171 (93%) | 168 (92%) |
| The rule on the names | 162 (89%) | 162 | 162 |
| The rule on the folders | 146 (80%) | 146 | 146 |

- **What it adds.** Over the rule on the names the question gains 8 services of 183. It is better in 7 projects, worse in 4 and equal in 29.
- **What it costs.** 4 seconds and about 1,050 tokens a project, read and written. No answer was lost.
- **Where it is wrong.** Nine services are wrong in all three repetitions. `otel-demo` builds in its own folders the products of others
  (`frontend-proxy` is Envoy), and the model says that they are the project's. `simplenote-electron` runs its own source on a stock `node`
  image, and the model says that it is of others. For `web` of `opengym` the list of what is right says the root module, the model says the
  frontend.

## Limits

- Agents read the sources and wrote what is right. No person has checked them.
- One model, asked through one gateway that can change what it serves.
- Every project here has a service that the reference does not hold as a module. A project where the two already agree is not in the count.
