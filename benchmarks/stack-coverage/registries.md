# D03.2c · Image registries in a clean environment

## Decision rule

Use the pinned projects from [D03.2b](module-comparison.json). Show the registry under services for
preparation, with its source. Preserve the difference between an explicit authority and Docker's
[default registry](https://docs.docker.com/reference/cli/docker/image/tag/). A clean environment
starts without local images. No declaration establishes a successful pull or an application connection.

The existing Compose observations identify the following controls for the new projection.

| Project | Source | Expected preparation service |
|---|---|---|
| Linkding | `scripts/test-environments/postgres/compose.yml:7` | Docker Hub by default |
| CTFd | `docker-compose.yml:67` | Docker Hub by default |
| Kuvasz | `localdev/docker-compose.yml:84` | GitHub Container Registry, explicit |
| Paperless-ngx | `docker/compose/docker-compose.mariadb-tika.yml:48` | GitHub Container Registry, explicit |
| Paperless-ngx | `docker/compose/docker-compose.mariadb-tika.yml:33` | Docker Hub, explicit |
| GeoLibre | `docker-compose.yml:8` | Ambiguous local build and image tag, no inferred registry |
| GeoLibre | `docker-compose.yml:119` | Docker Hub by default |

Keep the original image, private registry ports and file evidence. Check build outputs,
[pull policy](https://docs.docker.com/reference/compose-file/services/#pull_policy), unresolved
registries, exclusions, CI service images, external Dockerfile stages and inherited stages separately.
Require at least two independent projects for the default and GitHub cases. Keep runtime contacts,
security package identities and approval of network access independent.

## Result on 21 December 2026

[Seven of seven sites](image-registries.json) match in five projects. Three default names resolve to
Docker Hub, one explicitly names Docker Hub and two name GitHub Container Registry. GeoLibre's web
image has a build and no forced pull. The tag alone supplies no registry evidence there. All 43
original and 12 additional Step 3 expectations still match. No new Kiri run was needed.

Step 4 uses the existing Compose reader, CI services and external BuildKit stages. It qualifies
short names with `container.qualified`, the same function preparation uses. The service list of the
pre-map shows the host and basis beside its source. `image_registries` is separate from application
connections. No contact is inferred, no host is authorized and no text is sent to a model.

The [CI cases](../../tests/test_image_registries.py) also cover private registries with ports, invalid
authorities, variables in tags, local builds, excluded paths, CI services and Dockerfile stages.
No new package identity is needed. Step 9 still consumes the original Docker image references, with
their version or digest where available. The registry name identifies a service and cannot establish
an installed image or version. Missing model facts, unresolved registry variables and references
outside the recorded image sources remain outside this measurement.

Use the [fast scan procedure](ownership.md#reproduce-the-comparison) on the pinned checkouts with
the product at `6fc441996` or `727f6ea7e`. Both have the same product code. Keep the two JSON reports
beside the respective `snapshots` directories, then run

```sh
python -I -B benchmarks/stack-coverage/image_registries.py --reports "$base/fast.json" "$extra/extra.json" \
  --out "$base/image-registries.json"
```
