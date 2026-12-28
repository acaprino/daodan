# Semantic modules

## Status

The question, the measure and the rule are fixed on 28 December 2026. The answers on the eight projects of the test are not asked yet.

## Question

The build files of a project say which packages it has. They do not say that the order pages, the order endpoints, the order rules and the
order tables are one thing: Orders. Which request to a model finds these modules? What must the model see for it: the names of the files,
the graph of the files that use each other, the groups that graph forms, or the names each file declares?

**Example.** The shop is built as two packages, `web` and `api`. The pages of an order are in `web/pages/orders/`, its rules in
`api/services/order_rules.py`, its tables in `db/order_tables.sql`. No folder and no build file holds the three. The model reads the names
of the files and says that there is a module Orders whose files have the word `order`. A program puts the three files under it, and the
map can show Orders across `web` and `api`.

This is what code alone gives. If every folder is taken for a module, 17 of the 102 modules of the six development projects are seen, and
one folder in ten is a module. 80 of the 102 have files in more than one folder, 31 in six or more.

## Component

Nothing in `daodan/` asks this today: a [functional module](../../docs/concepts/modules.md) is only what a person declares in
`codebase-modules.json`. The folder holds the request as step 8 would make it: `questions.py` has what the model is told and shown,
`modules_by_words.py` what a program does with the answer.

## Method

### The request

1. **What is not the software** (`scope`). The model gets the folders, numbered, and gives the numbers of those that hold tests, database
   migrations, translation texts, sample data, copied code. Their files are not shown again.
2. **The modules.** The model gets the names of the other files, folder by folder. For each module it writes what would stop working
   without it, its name, whether it is a `feature` or a `component`, and a few words that the names of its files contain.
3. **Their files.** A program gives each file to the module whose words fit its name best, with the ranking of SQLite's full-text search
   (BM25). A word that is in more than three files of four says nothing. A file that no word fits stays without a module.
4. **The picture**, only in `every+picture`: the model gets the list of the modules and puts them in 5 to 20 boxes.

No number, path or line comes from the model alone: it chooses numbers of a list, or gives words that a program looks up.

**Example.** For Orders the model writes the words `order` and `checkout`. The program finds `order_rules.py`, `order_tables.sql`, the files
under `pages/orders/` and `checkout.html`. The word `shop` is in every path of the project, so it gives nothing to anybody.

### The ways

| Way | What it asks | What it shows beside the names of the files |
| --- | --- | --- |
| `one` | One picture of the whole software, usually 5 to 20 modules | Nothing |
| `one-declares` | The same | Up to six names each file declares |
| `every` | Every responsibility, usually 10 to 30 modules, up to 60 in a large project | Nothing |
| `every-uses` | The same | The graph: up to six files each file uses |
| `every-groups` | The same | The subgraphs: the groups of files that use each other most (Louvain) |
| `every-declares` | The same | Up to six names each file declares |
| `every+picture` | The same, then the picture drawn over its list | Nothing |
| `folders` | No model: every folder is a module | |

A file that many others use is left out of the graph, because it says nothing about which files belong together.

### The projects and their lists

- **Development**: linkding, wallabag, memos, eshop-support, gui-for-singbox, notepad-next (102 modules) and Daodan itself (20). The
  questions were written while reading the answers on them.
- **Test**: flame, auto-dark-mode, atuin, robot-shop, kotaemon, pywebview-lib, postgrest, pake (135 modules). They are the first eight of
  `examples/`, in the order of the SHA-256 of `semantic-modules/<case>`, whose question names 40 to 900 files, without the 14 projects read
  while the questions were written.
- **`lists/<case>.json`** is what the answers are compared with. An AI agent wrote each list from the source alone, following
  [RULES.md](RULES.md), before any answer on that project and without seeing what Daodan finds. `check.py` says which files have no place
  yet. On three development projects a second agent wrote the list again: 54 of its 57 modules are in the first.
- **`cases/<case>.json`** is what the questions can show: the files of the project's own code, the files each one uses and the names it
  declares. They come from an analysis with no container, at the commit of `examples/<case>/source.json`. The files are those the analysis
  reads and every other one that Linguist calls programming or markup, so a language Daodan has no reader for is shown too.

### The comparison

A judge gets the list of a way and the written one side by side, without knowing which is which, and says for every entry whether the other
list has it: `same`, `parts` (several entries make it up), `inside` (it is a part of a bigger one) or `none` ([JUDGE.md](JUDGE.md)). The
judges are AI agents, one for each project and repetition, who read all the ways of that repetition.

- **There**: the written modules that the way has, as a box or as a part of one (`same`).
- **Right**: the boxes that are a written module or a part of one (`same`, `inside`).
- **F1**: the harmonic mean of the two, on the modules and boxes of all the projects together.

The files are counted too: how many files of the written modules end in a box that the judge tied to their module.

A second judge of each project reads the pages of the first repetition again, without the verdicts of the first. How far the two agree is
told as Cohen's kappa and decides nothing.

**Example.** The written list has Orders and Payments. A way shows Orders, Refunds and Utilities. Orders is there and right. Refunds is a
part of Payments, so its box is right, but Payments is not there. Utilities is wrong. There 1 of 2, right 2 of 3.

### How to run it

```sh
B=benchmarks/semantic-modules; T="flame auto-dark-mode atuin robot-shop kotaemon pywebview-lib postgrest pake"
W=one,one-declares,every,every-uses,every-groups,every-declares,every+picture
python $B/measure.py ask 5 $W $(for r in 1 2 3; do for c in $T; do echo $c:$r; done; done)      # JANURA_LLM_API_KEY, DAODAN_MUKADE
python $B/measure.py pairs <folder> $W $T       # the pages, and key.json that says which is which
python $B/measure.py keep <folder>              # the verdicts of the judges, checked
python $B/measure.py keep <folder> second       # those of the second judge, in a file of their own
python $B/measure.py meaning $W $T
python $B/measure.py files folders,$W $T
python $B/measure.py rule $T                    # the decision rule, point by point
python $B/measure.py agree
```

The model is `janura-bench` at `low` effort, asked through Mukade with the product's own call: masked, with no tool, the answer checked
against its schema. An answer is lost when it passes the endpoint's limit of 16,384 tokens, or when it lasts more than five minutes and the
call is cut off on the way (a limit of 32,768 was tried, and cut both times). A lost answer is asked once more. It counts as 16,384 tokens,
because nobody says what it cost.

### What was known before the rule

These are the figures on the development projects, one line for each repetition. They chose the questions, so they decide nothing. `every30`
is the earlier form of `every`, which stopped at `10 to 30 modules`. `fine` asks for every responsibility and the parts inside each.

| Way | Projects | Lost | There | Right | F1 |
| --- | ---: | ---: | ---: | ---: | ---: |
| `one` | 4 | 0 | 40 of 72 | 82% | 66 |
| `one-uses` | 4 | 0 | 40 of 72 | 84% | 67 |
| `one-groups` | 4 | 0 | 33 of 72 | 75% | 57 |
| `one-declares` | 4 | 0 | 49 of 72 | 94% | 79 |
| `one` | 6 | 0 | 54 of 102 | 83% | 65 |
| `every30` | 6 | 0 | 60 of 102 | 94% | 72 |
| `every30` | 6 | 0 | 61 of 102 | 96% | 74 |
| `every30-declares` | 6 | 0 | 62 of 102 | 97% | 75 |
| `every30-declares` | 6 | 0 | 67 of 102 | 94% | 78 |
| `every` | 6 | 1 | 54 of 102 | 94% | 68 |
| `every` | 6 | 0 | 64 of 102 | 96% | 76 |
| `fine` | 6 | 0 | 71 of 102 | 96% | 81 |
| `fine` | 6 | 1 | 51 of 102 | 94% | 65 |
| `fine` | 6 | 2 | 43 of 102 | 88% | 57 |
| `fine+picture` | 6 | 0 | 76 of 102 | 87% | 80 |
| `fine-docs+picture` | 6 | 0 | 69 of 102 | 83% | 75 |

- **The form of the question weighs most.** One picture hides modules inside wider ones, 22 of 102. The parts inside each module cost five
  answers of 21, at the limit of 16,384 output tokens: the model went through the files one by one before it wrote.
- **The graph and its groups add nothing.** The groups are often layers, and the model then draws the layer.
- **The names the files declare help**, the one picture more than the long list. They make the answer longer: with them 3 first answers of
  `every` were lost of 14, without them 1.
- **On large projects the list stopped at 30**, the number the question gave. With `up to 60 in a large project` the list of Daodan itself
  goes from 12 and 11 to 16 and 17 of its 20 modules.
- **Tried and left out**: a module for each file, a second look at all the files, the files given by the links, whole folders given by their
  name or their number, three answers put together, a question on what is missing.

## Decision rule

Written before any answer on the eight projects of the test.

1. **The request.** The ways are put in the order of the tokens they cost in the test, read and written, lost answers included. The
   cheapest stands first. Each dearer one, in that order, takes its place if both hold: the mean F1 of its three repetitions is at least 5
   points higher, and its mean F1 is higher in at least 5 of the 8 projects. `every+picture` does not run here: it draws the same modules in
   fewer boxes. Without lost answers, two repetitions of one question differ by 1 to 3 points on the development projects.
2. **What to show the model.** `every-uses`, `every-groups` and `every-declares` are each compared with `every` by the same two conditions,
   and `one-declares` with `one`. What does not pass is not shown.
3. **The picture.** If the request of point 1 is one of `every`, a picture is drawn over its list when the mean F1 of `every+picture` is at
   most 5 points below that of `every`.
4. **What the product does with the list.** On the mean of the three repetitions, if the winner shows at least two thirds of the written
   modules, whole or in their parts (`same` or `parts`), and at least 85% of its boxes are right, the map draws the list as it is and says
   that a model found it. Below that the list is a proposal, and the map draws a module when a person accepts it.
5. **What counts.** A lost answer shows nothing and its modules are missed. A lost picture leaves the list as it is. No repetition is added
   and no question changes after the first answer. If the gateway does not answer, nothing is kept and the same command goes on later.

Told with the result, without deciding: every repetition and every project, the outcome without each project in turn, the files, the lost
answers, the seconds and the tokens.

## Result

Not asked yet.

## Limits

- Agents wrote the lists and gave the verdicts. No person of these projects has said that their modules are these.
- The written list comes back in every page of a project, so a judge can notice which of the two lists it is.
- A list of modules has no single right form: two careful readers agree on most of it, not on all.
- The names of the files are what the model reads. A project whose files say little gives it little.
- One model, asked through one gateway that can change what it serves.
- The cases have no container run, so the graph has the links that static analysis finds.
