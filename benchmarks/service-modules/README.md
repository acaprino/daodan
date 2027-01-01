# Service modules

## Question

Daodan lists the modules that the build tools of a project declare and, beside them, the services of its Compose files. Which
module does each service start, or is it somebody else's product? Does a model say it better than a rule that asks nothing?

**Example.** The shop's Compose file starts `web` from the image `example/shop`, `jobs` from the folder `web/` and `db` from
`postgres:16`. When the model identifies the first two as starts of `shop-web`, the map draws
an inferred `on` relation from the module to each service. All entries stay visible.
The external database has no such relation.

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

A first question on the whole list was tried on 29 development projects with 158 such entries, before this folder existed. It was right on
90 of them (57%), a fixed rule on 109 (69%), and it took away 11 good modules of 170, the rule 2. Two of the 29 answers were lost. The model
was better on the services (72 of 81, the rule 65), on the groupings with no code (9 of 9, the rule 0) and on the files that a make rule
writes (9 of 9, the rule 6). It was worse where the build tool already states the relation: the targets (0 of 43, the rule 25) and the second
build tool (0 of 13, the rule 13). So those relations stay in the code, and the model is asked about the services. The script and the answers
of this trial are not kept, so it is an indication and no measure.

## Component

The question is `compose_services` of Step 4 (`daodan/core/delegated_tasks/compose_services.py`), which entered Daodan with this result
([ADR](../../docs/adr/2026-12-28-ask-a-model-which-module-each-compose-service-starts.md)). `measure.py` asks it on the facts of
`cases.json`, and holds the two rules it competes with and a third one written after the answers.

## Method

- **Cases** (`cases.json`): the 62 projects with a service among those entries, at the commits of `examples/<case>/source.json`: 22 for
  development (81 services) and 40 for the test (183 services), divided by the SHA-256 of the project's name, modulo 3. The eight projects
  of [semantic modules](../semantic-modules/README.md) are left out. Modules and services come from the container run of 27 December 2026
  (Daodan `57c49bbc`, the records in `benchmarks/step4-baseline/cases`). What each service runs was read from the text of its Compose file.
  The values of the project's `.env` and the defaults were filled in. Variables stay in some commands and in one image, `mssql` of `gorm`.
- **Values of an environment file.** In the product they stay the names of their variables: the model reads `${AD_DOCKERFILE}`, not
  `src/ad/Dockerfile`. Of the 62 projects only `otel-demo` is like this. Its services as the product reads them are the set `variables`, asked
  after the test, which decides nothing.
- **Secrets.** The start commands are masked as every text Daodan sends to a model. The mask does not know a password written as the word
  after an option, and two services of `beekeeper-studio` had one. A marker took its place after the three answers were given.
- **Answers to another question.** `score` counts two in each repetition of the test: `beekeeper-studio` for that marker, and `otel-demo`,
  whose text said `None` for five modules without a manifest. The product now leaves the word out.
- **What is right** (`wanted`): read in the sources of the project by AI agents that did not have the answers. `seen_at` is the place of the
  service in its Compose file, `why` how the file declares it. No person has judged them.
- **Two rules without a model.** *Folders*: a service built here starts the nearest module above its Dockerfile, and an image is somebody
  else's. *Names*: the same, but an image that bears the name of the project, of its owner or of a module is the project's. It
  starts the module of its own name, or the largest one that starts a program.
- **The question**: one for each project, with the name of the project, the modules and the services, numbered. One answer for each
  service: whose it is, and the number of the module it starts. An answer is right when both are.
- **The model**: `janura-bench` at `low` effort, through Mukade. An answer lost twice counts as wrong on all the services of the project.

```sh
python benchmarks/service-modules/measure.py ask 4 1,2,3 test       # JANURA_LLM_API_KEY, DAODAN_MUKADE
python benchmarks/service-modules/measure.py score test             # or development, or variables
```

**Example.** For `web` the model reads `image example/shop:latest` and, at the top, `Project: example/shop`. It answers `project`,
module 1. The rule on the folders sees an image and says `others`. The rule on the names finds `example` and `shop` in it and says module 1.

### What was known before the rule

On the 22 development projects the question is right on 78, 78 and 79 of the 81 services in three repetitions, the folders on 66, the names
on 73. An answer takes about 4 seconds and 900 tokens, read and written, and none was lost. The question and the rules were written on these
projects, so these figures decide nothing.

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

- **What it adds.** Over the rule on the names the question gains 8 services of 183 on the mean of the three repetitions (10, 9 and 6). On
  that mean it is better in 7 projects, worse in 4 and equal in 29.
- **What the map would draw.** A relation is drawn only where an answer names a module. Over the three repetitions the question draws 175,
  11 of them wrong, and misses 11 of the 180 that the sources state. The rule on the names draws 74 in one run, 19 of them wrong, and
  misses 2 of 60. This was counted after the test and decided nothing.
- **On the names of variables.** On the 20 services of `otel-demo` as the product reads them the question is right on 18 in all three
  repetitions, the same as in the test. The two rules are right on 4, where in the test the folders are right on 16 and the names on 15.
- **What it costs.** 4 seconds and about 1,050 tokens a project, read and written. No answer was lost.
- **Where it is wrong.** Nine services are wrong in all three repetitions.
  - Five answers follow the words of the question. `frontend-proxy` (Envoy) and `image-provider` (nginx) of `otel-demo` are built in the
    project's folders, and the image of `scim-test-server` of `pocket-id` bears the owner's name: the model says that they are the project's.
    `dev` and `install` of `simplenote-electron` run the project's source on a stock `node` image: the model says that they are of others.
  - `grafana-server` and `prometheus-server` of `petclinic-microservices` are products of others built in the project's folders too, and here
    the list of what is right says that they are the project's, the model that they are of others.
  - For `web` of `opengym` the list says the root module, the model the frontend. The corpus is on the side of the model: in
    `examples/opengym/commands.json` the build with `web/Dockerfile` belongs to the frontend.
  - For `actual-development` of `actual` nobody decided what is right when the list was written, so an answer that names a module is wrong. The
    corpus (`examples/actual/commands.json`) points to a script of the root module, which starts the web client. The model names the root
    module in two repetitions, and both rules name it. With it the question is right on 173, 171 and 169, the rules on 163 and 147, and the
    wrong relations are 9 of 175 and 18 of 74.
- **A better rule, found later** (`later` in `score`). It is the rule on the names with one more line, written after the answers: a service
  built from a folder that only the root module holds starts no module of the list. It is right on 76 of the 81 services of development and
  on 167 of the 183 of the test. The question stays ahead by 5, 4 and 1 services, and it draws 2, 4 and 5 wrong relations where this rule
  draws 13. This decides nothing.

## Limits

- Agents read the sources and wrote what is right. No person has checked them.
- Nine services build a product of others to add the project's own configuration. The list gives four to the project, where the reference
  keeps their folder as a unit, and five to others. The question is not told this. With one answer for all nine it is right on 172, 171 and
  168, or on 171, 170 and 170, and the rules stay on 162 and 146.
- One model, asked through one gateway that can change what it serves.
- Two projects with services, `bookstack` and `saaskit-deno`, are not in the count: their records came after the list was made.
