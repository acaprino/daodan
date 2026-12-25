# Give a start the file a person chooses for a path its manifests name

- **Status:** Accepted
- **Date:** 2026-12-24

## Context

A Kubernetes manifest can mount a Secret or a ConfigMap as files. The program opens them by path when it starts: a public
key, a certificate, a configuration. The [link by exact image name](2026-12-24-give-a-start-what-its-kubernetes-manifests-declare-only-over-an-exact-image-link.md)
already told the person that such a file was missing, and gave no way to supply it. A typed variable cannot replace it.

## Decision

The owner's decision of 24 December 2026: the person supplies the missing files from the App.

### Which paths

The reader of the manifests gives the path of each file, not only the folder of the mount. It takes the names from the
volume: its `items`, else the keys of the Secret or of the ConfigMap that the project holds. With `subPath` the mount
itself is the file. A folder whose files nobody names stays a folder: the recipe reports it and offers no field. So does a
mount with `subPathExpr`, which only the cluster expands. A source marked `optional` that the project does not hold is
left out, because Kubernetes starts without it.

The App offers a field for each file of the start in view. Only a path that the start's linked manifests name is ever
delivered. The check is made again at each run, so a file chosen for a manifest that has since changed goes nowhere.

**Example.** The shop's API mounts the Secret `jwt` in `/keys`, with `items: [{key: jwt.pub, path: public.pem}]`. Beside
the API's start the App shows `/keys/public.pem` and «Scegli il file». A second volume mounts a Secret the project
does not hold, with no `items`, in `/certs`: the App says that files are missing in `/certs/` and offers no field, because
nobody knows their names.

### Where the content is

The content stays in [the vault](2026-12-24-keep-what-a-person-gives-in-one-file-their-password-opens.md), encrypted, as
typed values do. It never enters the `.daodan` file, the analysis, the plan or the record of the attempts, which hold the
path alone. The name the file has on the person's disk is not kept. The limit is 1 MiB, the limit of a Kubernetes Secret.
The person can replace the file or take it away.

A file is kept as soon as it is chosen. It is given to the start at the next run the person approves, and no
earlier.

### Delivery

- An image gets the files in its own container, before it starts. The images beside it and the container of Daodan's tools
  do not.
- A process gets them in the container of the execution, after the build and the tests. The steps before it never see
  them.
- A start with a supplied file is a run with private inputs, with the rules those already have: one module to a
  copy of the project, and no image beside the CI's steps.
- What the run keeps is masked according to what the manifests say of the file. One that takes a **Secret**'s place is
  private in full: the whole content, each line of eight characters or more, and what follows the first `:` or `=` of a
  line when it has that length, with the values of a JSON object and the host and the password of an address. Only the
  container's own address (`localhost`) stays, because the pages Daodan visits
  have it. A request to a host such a file holds is refused without showing it, as for every private value.
- One that takes a **ConfigMap**'s place is configuration. Only its credentials are masked, by the classification that
  already decides which variables of a ConfigMap Daodan leaves to the person. Its hosts, paths and names stay readable, so
  the person sees the host to allow. Kubernetes itself keeps no secret in a ConfigMap. A file that both name at one path
  counts as a Secret's.
- Daodan reads the settings of a file line by line, and those of a JSON object wherever they are. Several YAML settings
  on one line are read as one.
- A piece shorter than eight characters or reworked by the program is not recognised, and neither is a file that is not
  UTF-8 text. Daodan's secret check still reads the output after the mask.

**Example.** The person chooses `public.pem` for `/keys/public.pem`. The API starts with it. If the API prints the whole
key while failing, the log shows `[file:/keys/public.pem]`. If it prints only the second line, the log shows
`[file:/keys/public.pem:2]`.

**Example.** The shop's API gets `/etc/app.yaml` from a ConfigMap, with `payments: https://pay.example.com` and
`password: long-word`. The App asks whether the API can reach `pay.example.com`. The log never shows `long-word`. Had the
file come from a Secret, Daodan would refuse the request and say that a private setting was protected.

### The recipe

A supplied file settles its `deployment_file_missing`, and the recipe lists it with the source `user`. A supplied file
does not prove that it is the right one: a start without open doubts is «ready» because nothing known is missing. A
variable that holds the path of the file keeps its own doubt.

## Alternatives considered

- **Mask every line of every file.** A `region: eu-west-1` made each request to a host with that name refused unseen, and a
  `context-path=/petclinic` broke the address of the visited pages.
- **Leave out what looks like the address of a server.** A password such as `correct.horse` looks like one.
- **Take the content from a manifest of the project.** For a Secret it contradicts the rule that secrets are manual. For a
  ConfigMap it is possible, and enters only by a decision of its own.
- **A path on the person's disk, read at each run.** The page of the App does not know the path of a chosen file, and a
  file moved since would stop the run.
- **Any file at any path.** It would turn a missing fact into a free form, and a path nobody declared cannot be checked.
- **The content inside the request that starts the run.** That request is limited to 16 KiB and holds the choices that
  are kept in the project's file.

## Consequences

- On another computer the file is there once the person has copied the vault and opened it.
- A file belongs to a folder of the project and a path, as a typed value belongs to a folder and a name. Two starts of one
  folder that mount different Secrets at the same path share it: the App shows it as saved on both, and the person changes
  it before running the other.
- A path that no manifest names any more goes to no container. Its content stays in the vault, where nothing in the App
  shows or deletes it, and is offered again if the path returns.
- Kubernetes hides what an image has in the folder of a mount. Here the chosen files are added to it.
- Files are readable by every user of the container (`0644`, Kubernetes' default). A program that demands `0600` refuses
  them, and the log says so.
- The files of a `projected` volume all count, a service account's token included. Other kinds of volume are still not
  reported.

## Evidence

- [`daodan/core/dynamic/recipe.py`](../../daodan/core/dynamic/recipe.py),
  [`daodan/core/commands.py`](../../daodan/core/commands.py) (`start_files`, `MAX_START_FILE`),
  [`viewer/app/readiness.ts`](../../viewer/app/readiness.ts)
- [`tests/test_start_recipe_supplied.py`](../../tests/test_start_recipe_supplied.py),
  [`tests/test_kubernetes_start.py`](../../tests/test_kubernetes_start.py),
  [`viewer/test/app-commands.test.ts`](../../viewer/test/app-commands.test.ts)
- [`benchmarks/start-recipe`](../../benchmarks/start-recipe/README.md#24-december-2026-the-frontend-of-bank-of-anthos-with-the-file-a-person-supplies)

## Related

- [Build a start recipe before every start](2026-12-23-build-a-start-recipe-before-every-start-and-record-its-prediction.md)
- [Leave no project file out for its name; mask secrets with Daodan's engine, and environment values by one name rule](2026-12-10-leave-no-project-file-out-for-its-name-and-mask-secrets-and-environment-values.md)
