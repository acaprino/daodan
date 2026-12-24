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

Not measured yet.
