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
