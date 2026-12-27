# Step 4 without a model: the zero line

## Question

What do the tools of steps 1 to 4 find by themselves on every case of [`examples/`](../../examples/), with no model
set, and how much is left for each of the four AI tasks of step 4 (`daodan.ui`, `runnable`, `stack_review`, `hosts`)?

## Decision rule

Written on 2026-12-27, before any count.

1. **What is compared.** A task's answer is compared with the zero line of the same case, `commit`, `daodan_commit` and
   `scan_mode`. A `fast` record never stands in for a `container` one: it runs no build tool, so it says what the map
   holds before the container and leaves more to find than an analysis does. Only `container` records promote or switch
   off a task.
2. **Gain.** For a task on a case, net gain is the items it corrects minus the items it breaks, median of three runs.
   An item is a unit's start (`runnable`), a pair of folder and surface (`daodan.ui`) or a technology of a module
   (`stack_review`), as `compare` counts it.
3. **On.** A task stays on, or is promoted, when its net gain is above zero in at least two projects, the sum over all
   projects is above zero, and pooled precision falls by no more than two points below the zero line.
4. **Off.** A task is proposed to the owner for switching off when its net gain is zero or less over all projects, or
   when the room the zero line leaves it is under 5% of the expected items: there is nothing worth a call.
5. **`hosts`** adds no item: it says in which context a site stands. The zero line gives the sites it is asked about,
   and with no site on a case its call is not worth making there.

**Example.** The zero line of a shop finds a start for 6 of its 8 programs and gives one to its test project. A
`runnable` answer gives the two missing programs their start and takes away the wrong one, but calls a library a
program. Its net gain there is 3 − 1 = 2.
