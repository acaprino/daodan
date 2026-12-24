# What a start takes from its Kubernetes manifests

## Question

In how many projects does the image name of a manifest equal a name the project itself builds? Where it does, are the
port and the variables right, and does every credential stay out?

## Component

`daodan/core/dynamic/deployment.py` over the facts of `daodan/core/premap/profiles.py` and `compose.py`
([how it works](../../docs/reference/build-tools/families/kubernetes-profiles.md#what-a-start-takes-from-the-manifests)).

## Method

[measure.py](measure.py) reads the 16 projects of `examples/` whose reference names Kubernetes files, each at the commit of its
reference, with the official tools in Daodan's container. It starts no app and asks no model. For each start it writes
the linked containers, the port, the names of the values given and of those left to the person. `unlinked` lists the
images that belong to no start. No value is written.

```
uv run --with 'modal[api-proxy-support]' modal run tests/modal_engine_pytest.py \
  --command "python benchmarks/kubernetes-starts/measure.py" --fetch benchmarks/kubernetes-starts/results/links.json
```

One VM worker, at most an hour. Names after `measure.py` limit the run to those projects.

**Example.** The shop's `web` has no port of its own and its Deployment runs `web` behind port 8080. The result shows the
start with `deployed: 8080`. If the reference of the shop said 3000, the link would be wrong, and one case is enough to
correct it.

The names are compared with `environment` of `examples/<case>/commands.json`: `marked_secret` lists those given in clear
that the reference marks `secret`. The ports are compared by hand with the manifests and the code.

## Decision rule

Written on 24 December 2026, before any run, in the
[ADR](../../docs/adr/2026-12-24-give-a-start-what-its-kubernetes-manifests-declare-only-over-an-exact-image-link.md#the-measure-and-what-each-outcome-decides).

## Result

24 December 2026, [links.json](results/links.json): 16 projects of 16 read, in 13 minutes of cases on one VM worker.

| Project | Image starts | Linked | Port given | Against the manifests and the reference |
| --- | --- | --- | --- | --- |
| Bank of Anthos | 7 | 6 | 5 | 8080 for `frontend`, `contacts` and `userservice`, 5432 for the two databases: each is the `targetPort` of its Service. `loadgenerator` opens none |
| opengym | 5 | 3 | 2 | `api` 3000, as its reference. `web` 8080, with `NGINX_PORT=8080` from the same manifest |
| pocket-id | 2 | 1 | 1 | `lldap` 3890, the port its Service opens |
| robot-shop | 14 | 1 | 0 | `payment` declares 8080 in Compose, and the manifests agree |

The rule, outcome by outcome:

1. No port and no value given is contradicted. The link stays as it is. opengym's reference runs the `web` image of the
   CI on port 80, the default of its Dockerfile: port and variable change together, so both are right.
2. No variable the reference marks `secret` is given in clear.
3. The links are in four projects, not in Bank of Anthos alone.
4. Not measured: no start ran. A start that worked before and stops with the new variables would be seen by a new run of
   [start-recipe](../start-recipe/README.md).

**What still waits for the person in Bank of Anthos.** The `frontend` has eleven variables chosen and four offered:
`PUB_KEY_PATH` and the addresses of the three ledger services. The project deploys itself in several ways, and their
ConfigMaps give different values (`balancereader:8080`, or a virtual machine for the ledger monolith). The passwords are
asked. The key that `PUB_KEY_PATH` names comes from a Secret, so the recipe says that a file is missing.

**Why twelve projects have no link.** Most of their manifests run a published image, such as `apache/answer`, and no
file Daodan reads for this says which build makes it. For two, bootzooka and opengist, Helm gives no container.

**Found and left as it is.** The Compose file of robot-shop names its images `${REPO}/rs-cart`, with `REPO` in a tracked
`.env` file. Daodan does not take values out of those files, so nine starts of that file that declare no port have no
link. It is one project: by the rule against overfitting it gets no code.

## Limits

The harness does not ask for the approval that Maven needs, so the three ledger services of Bank of Anthos, built by Jib,
have no start here and their images stay unlinked. The values are not in the result: the ports and the names were
compared, and the values of Bank of Anthos were read in its manifests.
