# Tilt Avatars (`tilt-example-microservices`)

Written by `python tests/references/case_pages.py` from the references in `examples/tilt-example-microservices/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/tilt-dev/tilt-avatars |
| commit | 2223f74df7c7c2a62fe0f0dcdfd24e1d93d47894 |
| licence | NONE |
| why | Two-service Tilt sample (Python/Flask avatar API and React/Vite SPA) exercising Tiltfile live-update orchestration, Dockerfiles, Kubernetes YAML manifests, Docker Compose kind cluster wrapper, and CircleCI tilt ci verification. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 24 |
| flows | 6 |
| flow steps | 34 |
| modules | 2 |
| entry points | 17 |
| routes joined to callers | 4 |
| external calls | 13 |
| stores | 2 |
| declared commands | 19 |
| proposed commands | 2 |
| environment variables | 9 |
| of which secret | 0 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Tilt Avatars | altro |  |  |  | Two-service sample web application for customizing SVG avatars, combining a Python/Flask rendering API, a React/Vite single-page frontend, and Tilt/Kubernetes/Docker Compose development orchestration. | . | `[{"at": "README.md:1", "has": "Tilt Avatars"}, {"at": "Tiltfile:12", "has": "tilt-avatar-api"}]` |  |  |  |  |  |  |
| Web app | applicazione |  | Tilt Avatars | Browser, Kubernetes | React and Vite single-page application that lets a user customize and preview an SVG avatar, with a Vite dev proxy forwarding /api requests to the backend service. | web | `[{"at": "web/package.json:2", "has": "\"name\": \"web\""}, {"at": "web/index.html:7", "has": "<title>Tilt Avatars</title>"}]` |  |  |  |  |  |  |
| Avatar API | servizio o API |  | Tilt Avatars | Kubernetes | Python Flask HTTP service that serves avatar part specifications, renders customized SVG avatars with python-avatars and custom shirt SVGs, and answers Kubernetes readiness probes. | api | `[{"at": "api/app.py:10", "has": "flask.Flask(\"tilt-avatars-api\")"}, {"at": "deploy/api.yaml:4", "has": "name: api"}]` |  |  |  |  |  |  |
| Container and cluster orchestration | altro |  | Tilt Avatars | Tilt, Kubernetes | Tiltfile build and live-update rules, service Dockerfiles, Kubernetes Deployments and Service manifests, and the Docker Compose wrapper for local kind development. | Tiltfile, compose-dev.yaml, deploy, .dockerignore | `[{"at": "Tiltfile:4", "has": "version_settings(constraint='>=0.22.2')"}, {"at": "compose-dev.yaml:1", "has": "services:"}]` |  |  |  |  |  |  |
| Continuous integration | altro |  | Tilt Avatars | CircleCI | CircleCI pipeline that provisions a temporary kind cluster with a local container registry via ctlptl and runs tilt ci to verify the full stack. | .circleci | `[{"at": ".circleci/config.yml:3", "has": "build:"}, {"at": ".circleci/config.yml:11", "has": "tilt ci"}]` |  |  |  |  |  |  |
| Tilt Avatars editor | schermata |  | Web app | Browser | Single browser screen showing the sticky avatar SVG preview above grouped dropdown and color-swatch pickers that randomize on load and refresh the image on every selection. | web/index.html, web/src/main.jsx, web/src/App.jsx, web/src/Parts.jsx, web/src/App.css, web/src/index.css, web/src/favicon.svg | `[{"at": "web/src/App.jsx:64", "has": "alt=\"Your Tilt Avatar\""}, {"at": "web/src/Parts.jsx:35", "has": "className={\"avatar-editor\"}"}]` | GET / |  |  |  |  |  |
| Vite dev proxy | gateway |  | Web app | Kubernetes | Vite development server and reverse proxy listening on container port 5173 (forwarded from host port 5735) that forwards /api traffic to http://api and configures HMR via VITE_CLIENT_PORT. | web/vite.config.js | `[{"at": "web/vite.config.js:17", "has": "'^/api':"}, {"at": "web/vite.config.js:18", "has": "target: 'http://api'"}]` | * /api/* |  |  |  |  |  |
| Avatar routes | servizio o API |  | Avatar API |  | Flask endpoints that return the JSON catalog of avatar parts, groups, exclusions, and enum values and render customized circular SVG avatars from query parameters. | api/app.py::avatar, api/app.py::avatar_spec, api/app.py::initialize | `[{"at": "api/app.py:49", "has": "@app.route('/api/avatar')"}, {"at": "api/app.py:82", "has": "@app.route('/api/avatar/spec')"}]` | GET /api/avatar, GET /api/avatar/spec |  |  |  |  |  |
| Readiness probe route | servizio o API |  | Avatar API |  | HTTP 204 health endpoint polled by Kubernetes to mark the Avatar API pod ready for traffic. | api/app.py::ready | `[{"at": "api/app.py:107", "has": "@app.route('/ready')"}, {"at": "deploy/api.yaml:25", "has": "path: '/ready'"}]` | GET /ready |  |  |  |  |  |
| Shirt SVG assets | filesystem |  | Avatar API |  | Custom SVG shirt templates read from disk on the first HTTP request and installed into python_avatars.ClothingType for avatar rendering. | api/tilt_shirt.svg, api/docker_shirt.svg | `[{"at": "api/app.py:42", "has": "docker_shirt.svg"}, {"at": "api/app.py:46", "has": "tilt_shirt.svg"}]` |  |  |  |  |  |  |
| Tiltfile orchestration | altro |  | Container and cluster orchestration | Tilt | Starlark configuration declaring Docker builds, live_update file syncs and dependency reinstall triggers, Kubernetes manifests, and host port forwards (5734->5000 and 5735->5173). | Tiltfile | `[{"at": "Tiltfile:11", "has": "docker_build("}, {"at": "Tiltfile:71", "has": "port_forwards='5735:5173'"}]` |  |  |  |  |  |  |
| Container images and Kubernetes manifests | altro |  | Container and cluster orchestration | Kubernetes | Dockerfiles for the Python Flask API and Node/Vite frontend together with the Kubernetes Deployments and api ClusterIP Service. | deploy/api.dockerfile, deploy/web.dockerfile, deploy/api.yaml, deploy/web.yaml, .dockerignore | `[{"at": "deploy/api.dockerfile:15", "has": "CMD [ \"flask\", \"run\", \"--host\", \"0.0.0.0\" ]"}, {"at": "deploy/web.dockerfile:15", "has": "CMD [\"yarn\", \"dev\"]"}]` |  |  |  |  |  |  |
| Compose dev cluster wrapper | altro |  | Container and cluster orchestration | Docker Compose, kind | Docker Compose setup that boots a kind Kubernetes cluster and registry via docker/tilt-ctlptl and launches tilt up in a docker/tilt container sharing the kubeconfig volume and host Docker socket. | compose-dev.yaml | `[{"at": "compose-dev.yaml:2", "has": "cluster:"}, {"at": "compose-dev.yaml:39", "has": "tilt-up:"}]` |  |  |  |  |  |  |
| User | attore | external |  |  | The person who opens the Tilt Avatars web app and customizes an avatar. |  | `[{"at": "web/src/App.jsx:64", "has": "Your Tilt Avatar"}]` |  | web/src/App.jsx:64, web/src/Parts.jsx:79 |  |  |  |  |
| Developer | attore | external |  |  | The person who launches the multi-service environment locally with Tilt or Docker Compose. |  | `[{"at": "README.md:25", "has": "tilt up"}]` |  | README.md:25, Tiltfile:85, compose-dev.yaml:63 |  |  |  |  |
| Browser | dispositivo | external |  |  | The web browser that renders the React SPA and loads the generated SVG avatar image. |  | `[{"at": "web/index.html:6", "has": "width=device-width"}]` |  | web/index.html:6, web/src/main.jsx:10 |  |  |  |  |
| Kubernetes | servizio o API | external |  |  | Local Kubernetes cluster running the api and web Deployments, resolving http://api via Service DNS, and probing GET /ready. |  | `[{"at": "deploy/api.yaml:2", "has": "kind: Deployment"}, {"at": "deploy/api.yaml:28", "has": "kind: Service"}]` |  | deploy/api.yaml:1, deploy/web.yaml:1, Tiltfile:28, Tiltfile:65 | kubernetes | provider | container orchestration cluster | Deployment and Service manifests applied via Tilt and HTTP readiness probes |
| Tilt | altro | external |  |  | Development orchestrator that builds images, deploys Kubernetes manifests, live-syncs edited files, and forwards pod ports. |  | `[{"at": "Tiltfile:4", "has": "version_settings(constraint='>=0.22.2')"}]` |  | Tiltfile:4, compose-dev.yaml:48, .circleci/config.yml:11 | tilt | provider | local Kubernetes development orchestrator and CI runner | Starlark Tiltfile executed by tilt up and tilt ci |
| kind | altro | external |  |  | Containerized Kubernetes cluster provisioned by ctlptl in compose-dev.yaml and CircleCI. |  | `[{"at": "compose-dev.yaml:17", "has": "product: kind"}, {"at": ".circleci/config.yml:11", "has": "ctlptl create cluster kind"}]` |  | compose-dev.yaml:17, .circleci/config.yml:11 | kind | provider | local Kubernetes-in-Docker cluster | cluster and local registry created via ctlptl in Compose and CircleCI |
| Docker Compose | altro | external |  |  | Container runner that starts the ctlptl kind cluster and the tilt-up container together. |  | `[{"at": "compose-dev.yaml:63", "has": "docker compose run"}]` |  | compose-dev.yaml:1, compose-dev.yaml:63 | docker-compose | provider | containerized cluster and Tilt launcher | compose-dev.yaml service definitions sharing the host Docker socket |
| CircleCI | servizio o API | external |  |  | Hosted CI service that runs the build job executing ctlptl and tilt ci. |  | `[{"at": ".circleci/config.yml:5", "has": "image: tiltdev/tilt:latest"}]` |  | .circleci/config.yml:1, README.md:3 | circleci | provider | continuous integration runner | workflow configuration read on repository events |
| Docker Hub | altro | external |  |  | Default container registry supplying python:3.10-slim-bullseye, node:16-bullseye-slim, docker/tilt-ctlptl, docker/tilt, and tiltdev/tilt:latest. |  | `[{"at": "deploy/api.dockerfile:1", "has": "FROM python:3.10-slim-bullseye"}, {"at": "deploy/web.dockerfile:1", "has": "FROM node:16-bullseye-slim"}]` |  | deploy/api.dockerfile:1, deploy/web.dockerfile:1, compose-dev.yaml:3, compose-dev.yaml:40, .circleci/config.yml:5 | docker-hub | provider | container image registry | image pulls at build, Compose startup, and CI time |
| PyPI | servizio o API | external |  |  | Package index supplying flask, python-avatars, and werkzeug. |  | `[{"at": "deploy/api.dockerfile:8", "has": "pip install -r requirements.txt"}]` |  | deploy/api.dockerfile:8, Tiltfile:19 |  | provider | Python package registry | pip install during image build and Tilt live_update |
| Yarn Registry | servizio o API | external |  |  | registry.yarnpkg.com supplying the locked React, Vite, and fg-select-css packages. |  | `[{"at": "web/yarn.lock:7", "has": "registry.yarnpkg.com"}, {"at": "deploy/web.dockerfile:10", "has": "yarn install"}]` |  | deploy/web.dockerfile:10, Tiltfile:56, web/yarn.lock:7 |  | provider | JavaScript package registry | yarn install during image build and Tilt live_update |

## 4. Flows

### Initial avatar load and randomization

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Tilt Avatars editor, Vite dev proxy, Avatar routes, Shirt SVG assets |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Tilt Avatars editor | initial mount of the Tilt Avatars page |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Tilt Avatars editor | randomized SVG avatar and grouped customization controls |
| state change | Avatar routes | custom Docker and Tilt shirt parts installed into python_avatars.ClothingType on the first request |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Tilt Avatars editor | opening of the Tilt Avatars page | attiva | web/index.html:7 | Tilt Avatars |
| 2 | Tilt Avatars editor | Vite dev proxy | GET /api/avatar/spec request | chiama | web/src/App.jsx:32 | fetch("/api/avatar/spec") |
| 3 | Vite dev proxy | Avatar routes | proxied GET /api/avatar/spec to http://api | chiama | web/vite.config.js:18 | target: 'http://api' |
| 4 | Shirt SVG assets | Avatar routes | custom Docker and Tilt shirt SVG templates on first request | legge | api/app.py:42 | docker_shirt.svg |
| 5 | Avatar routes | Tilt Avatars editor | JSON catalog of parts, groups, exclusions, and enum values | trasferisce | api/app.py:104 | return flask.jsonify(resp) |
| 6 | Tilt Avatars editor | Vite dev proxy | GET /api/avatar request with randomized part query parameters | chiama | web/src/App.jsx:54 | '/api/avatar?' + new URLSearchParams(partChoices) |
| 7 | Vite dev proxy | Avatar routes | proxied GET /api/avatar to http://api | chiama | web/vite.config.js:17 | '^/api': |
| 8 | Avatar routes | Tilt Avatars editor | rendered circular SVG avatar image | trasferisce | api/app.py:79 | mimetype='image/svg+xml' |
| 9 | Tilt Avatars editor | User | randomized avatar preview and grouped part pickers | trasferisce | web/src/App.jsx:64 | alt="Your Tilt Avatar" |

### Avatar part customization

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | User, Tilt Avatars editor, Vite dev proxy, Avatar routes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Tilt Avatars editor | part dropdown or color radio change |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Tilt Avatars editor | updated avatar SVG and conditionally hidden excluded color pickers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User | Tilt Avatars editor | selection of a dropdown part option or color swatch | attiva | web/src/Parts.jsx:79 | onChange={onChange} |
| 2 | Tilt Avatars editor | Vite dev proxy | GET /api/avatar request with updated query parameters | chiama | web/src/App.jsx:54 | setAvatarURL('/api/avatar?' |
| 3 | Vite dev proxy | Avatar routes | proxied GET /api/avatar to http://api | chiama | web/vite.config.js:18 | target: 'http://api' |
| 4 | Avatar routes | Tilt Avatars editor | re-rendered SVG avatar image | trasferisce | api/app.py:79 | flask.Response(svg, mimetype='image/svg+xml') |
| 5 | Tilt Avatars editor | User | updated avatar preview and filtered dependent controls | trasferisce | web/src/Parts.jsx:53 | if (exclusion && |

### API readiness check

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Kubernetes, Readiness probe route |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Readiness probe route | GET /ready polled by Kubernetes readinessProbe |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Readiness probe route | HTTP 204 marking the api pod ready to receive Service traffic |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Kubernetes | Readiness probe route | HTTP readiness probe GET /ready on port 5000 | chiama | deploy/api.yaml:25 | path: '/ready' |
| 2 | Readiness probe route | Kubernetes | empty HTTP 204 readiness confirmation | trasferisce | api/app.py:109 | status=204 |

### Local Tilt development startup and live update

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Tiltfile orchestration, Tilt, Container images and Kubernetes manifests, Docker Hub, PyPI, Yarn Registry, Kubernetes, Avatar API, Web app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Tiltfile orchestration | tilt up |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Kubernetes | api and web Deployments running and forwarded to host ports 5734 and 5735 |
| state change | Avatar API | live-synced backend source code in container |
| state change | Web app | live-synced frontend source code with Vite HMR |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Tiltfile orchestration | tilt up invocation | attiva | README.md:25 | tilt up |
| 2 | Tiltfile orchestration | Tilt | Starlark docker_build, k8s_yaml, live_update, and port-forward rules | usa | Tiltfile:4 | version_settings(constraint='>=0.22.2') |
| 3 | Tilt | Container images and Kubernetes manifests | Docker image builds for tilt-avatar-api and tilt-avatar-web | chiama | Tiltfile:14 | dockerfile='./deploy/api.dockerfile' |
| 4 | Container images and Kubernetes manifests | Docker Hub | python:3.10-slim-bullseye and node:16-bullseye-slim base images | usa | deploy/api.dockerfile:1 | FROM python:3.10-slim-bullseye |
| 5 | Container images and Kubernetes manifests | PyPI | Python packages from api/requirements.txt | usa | deploy/api.dockerfile:8 | pip install -r requirements.txt |
| 6 | Container images and Kubernetes manifests | Yarn Registry | JavaScript packages from web/package.json and web/yarn.lock | usa | deploy/web.dockerfile:10 | yarn install |
| 7 | Tilt | Kubernetes | applied api and web manifests with port forwards 5734:5000 and 5735:5173 | chiama | Tiltfile:28 | k8s_yaml('deploy/api.yaml') |
| 8 | Tilt | Avatar API | live-synced api/ files and triggered pip reinstall | scrive | Tiltfile:17 | sync('./api/', '/app/api/') |
| 9 | Tilt | Web app | live-synced web/ files and triggered yarn reinstall | scrive | Tiltfile:54 | sync('./web/', '/app/') |

### Containerized cluster startup with Docker Compose

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Compose dev cluster wrapper, Docker Compose, Docker Hub, kind, Tiltfile orchestration |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Compose dev cluster wrapper | docker compose -f compose-dev.yaml up |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | kind | local kind cluster and registry provisioned |
| state change | Tiltfile orchestration | Tilt running inside tilt-up container against the kind cluster |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Compose dev cluster wrapper | Compose startup of cluster and tilt-up services | attiva | compose-dev.yaml:1 | services: |
| 2 | Compose dev cluster wrapper | Docker Compose | service definitions sharing kubeconfig volume and host Docker socket | usa | compose-dev.yaml:27 | kubeconfig:/root/.kube |
| 3 | Docker Compose | Docker Hub | docker/tilt-ctlptl and docker/tilt container images | usa | compose-dev.yaml:3 | image: docker/tilt-ctlptl |
| 4 | Docker Compose | kind | ctlptl provisioning of kind-tilt-avatars cluster and tilt-avatars-registry | chiama | compose-dev.yaml:18 | name: kind-tilt-avatars |
| 5 | Docker Compose | Tiltfile orchestration | tilt up exposing ports 10350, 5734, and 5735 after cluster healthcheck | chiama | compose-dev.yaml:48 | tilt up |

### CircleCI integration verification

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | CircleCI, Continuous integration, Docker Hub, kind, Tiltfile orchestration |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Continuous integration | CircleCI build job |

**Effects**

| kind | node | what |
| --- | --- | --- |
| returned value | Continuous integration | pipeline pass or fail status from tilt ci |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CircleCI | Continuous integration | build job trigger | attiva | .circleci/config.yml:3 | build: |
| 2 | Continuous integration | Docker Hub | tiltdev/tilt:latest job container image | usa | .circleci/config.yml:5 | image: tiltdev/tilt:latest |
| 3 | Continuous integration | kind | ephemeral kind cluster with ctlptl-registry | chiama | .circleci/config.yml:11 | ctlptl create cluster kind |
| 4 | Continuous integration | Tiltfile orchestration | tilt ci full-stack build, deployment, and readiness check | chiama | .circleci/config.yml:11 | tilt ci |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | no |
| integrazioni esterne | no |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| python-project | api | api/requirements.txt |
| npm-package | web | web/package.json |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | build |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | api | pip | api/requirements.txt |  | python, svg | `[{"tool": "python", "version": "3.10-slim-bullseye", "declared_in": "deploy/api.dockerfile:1"}]` | python, flask, werkzeug, python-avatars, pip, docker, kubernetes, tilt | `{"command": "flask run --host 0.0.0.0", "declared_in": "deploy/api.dockerfile:15", "port": 5000}` |  |  |
| web | web | yarn | web/package.json | web/yarn.lock | javascript, html, css, svg | `[{"tool": "node", "version": "16-bullseye-slim", "declared_in": "deploy/web.dockerfile:1"}, {"tool": "yarn", "version": "lockfile v1", "declared_in": "web/yarn.lock:2"}]` | javascript, react, react-dom, vite, vitejs-plugin-react-refresh, fg-select-css, yarn, docker, kubernetes, tilt | `{"command": "yarn dev", "declared_in": "deploy/web.dockerfile:15", "port": 5173}` |  | `{"command": "vite build", "declared_in": "web/package.json:7"}` |

## 7. Edges between modules

| kind | from | to | declared_in | via |
| --- | --- | --- | --- | --- |
| http | web | api | web/vite.config.js:17, web/src/App.jsx:32, web/src/App.jsx:54, deploy/api.yaml:30 | Vite dev proxy ^/api -> http://api (Kubernetes Service api port 80 -> targetPort 5000) |

## 8. External services and projects

| name | type | declared_in | registry | used_by | url |
| --- | --- | --- | --- | --- | --- |
| Kubernetes | servizio o API | deploy/api.yaml:1, deploy/web.yaml:1, Tiltfile:28, Tiltfile:65 | kubernetes | deploy/api.yaml, deploy/web.yaml, Tiltfile |  |
| Tilt | altro | Tiltfile:4, compose-dev.yaml:48, .circleci/config.yml:11 | tilt | Tiltfile, compose-dev.yaml, .circleci/config.yml |  |
| kind | altro | compose-dev.yaml:17, .circleci/config.yml:11 | kind | compose-dev.yaml, .circleci/config.yml |  |
| Docker Compose | altro | compose-dev.yaml:1 | docker-compose | compose-dev.yaml |  |
| CircleCI | servizio o API | .circleci/config.yml:1 | circleci | .circleci/config.yml |  |
| Docker Hub | altro | deploy/api.dockerfile:1, deploy/web.dockerfile:1, compose-dev.yaml:3, compose-dev.yaml:40, .circleci/config.yml:5 | docker-hub | deploy/api.dockerfile, deploy/web.dockerfile, compose-dev.yaml, .circleci/config.yml |  |
| PyPI | servizio o API | deploy/api.dockerfile:8, Tiltfile:19 |  | deploy/api.dockerfile, Tiltfile |  |
| Yarn Registry | servizio o API | deploy/web.dockerfile:10, Tiltfile:56, web/yarn.lock:7 |  | deploy/web.dockerfile, Tiltfile | https://registry.yarnpkg.com |

## 9. Entry points

### route

| kind | module | method | path | handler | at | literal | static |
| --- | --- | --- | --- | --- | --- | --- | --- |
|  | api | GET | /api/avatar | api/app.py::avatar | api/app.py:49 |  |  |
|  | api | GET | /api/avatar/spec | api/app.py::avatar_spec | api/app.py:82 |  |  |
|  | api | GET | /ready | api/app.py::ready | api/app.py:107 |  |  |
| SPA HTML entry served by Vite | web | GET | / | web/src/main.jsx::ReactDOM.render | web/index.html:7 | Tilt Avatars |  |
|  | web | GET | /src/favicon.svg |  | web/index.html:5 |  | web/src/favicon.svg |

### page

| module | template | title | route | rendered_by | at | components |
| --- | --- | --- | --- | --- | --- | --- |
| web | web/index.html | Tilt Avatars | / | web/src/App.jsx::App | web/src/main.jsx:8 | App, Parts, PartGroup, PartPicker, ColorPicker |

### action

| label | in | at | does | handler |
| --- | --- | --- | --- | --- |
| Part dropdown selector | web/src/Parts.jsx | web/src/Parts.jsx:79 | updates partChoices state for a non-color avatar part and triggers GET /api/avatar | web/src/Parts.jsx::PartPicker |
| Color swatch radio selector | web/src/Parts.jsx | web/src/Parts.jsx:92 | updates partChoices state for a color avatar part and triggers GET /api/avatar | web/src/Parts.jsx::ColorPicker |

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| api | api/app.py::app | api/app.py:10 | FLASK_APP=./api/app.py with flask run --host 0.0.0.0 (deploy/api.dockerfile:12, deploy/api.dockerfile:15) |
| web | web/src/main.jsx::App | web/src/main.jsx:6 | ES module script loaded by web/index.html:11 and served by vite (web/package.json:6, deploy/web.dockerfile:15) |

### hook

| module | symbol | at | runs |
| --- | --- | --- | --- |
| api | api/app.py::initialize | api/app.py:37 | Flask before_first_request hook: installs docker_shirt.svg and tilt_shirt.svg into python_avatars.ClothingType |
| web | web/src/App.jsx::App | web/src/App.jsx:30 | React useEffect on mount: fetches GET /api/avatar/spec and randomizes initial partChoices |
| web | web/src/App.jsx::App | web/src/App.jsx:49 | React useEffect on [partChoices, loading]: rebuilds avatarURL for GET /api/avatar |

### proxy

| module | prefix | target | at | to_module |
| --- | --- | --- | --- | --- |
| web | ^/api | http://api | web/vite.config.js:17 | api |

### orchestrator

| module | what | at | how |
| --- | --- | --- | --- |
|  | Tiltfile | Tiltfile:11 | tilt up / tilt ci builds tilt-avatar-api and tilt-avatar-web, applies deploy/api.yaml and deploy/web.yaml, and forwards ports 5734 and 5735 |
|  | compose-dev.yaml | compose-dev.yaml:1 | docker compose -f compose-dev.yaml up creates a kind cluster via ctlptl and runs tilt up |
|  | .circleci/config.yml | .circleci/config.yml:3 | CircleCI build job creates a kind cluster via ctlptl and runs tilt ci |

### test

None.

## 10. Routes and their callers

| kind | module | method | path | caller | handler | through | built_at | static |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | api | GET | /api/avatar/spec | web/src/App.jsx:32 | api/app.py::avatar_spec | web/vite.config.js:17 |  |  |
|  | api | GET | /api/avatar | web/src/App.jsx:64 | api/app.py::avatar | web/vite.config.js:17 | web/src/App.jsx:54 |  |
| Kubernetes readinessProbe | api | GET | /ready | deploy/api.yaml:25 | api/app.py::ready |  |  |  |
|  | web | GET | /src/favicon.svg | web/index.html:5 |  |  |  | web/src/favicon.svg |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| Docker Hub | pulls python:3.10-slim-bullseye base image at build | deploy/api.dockerfile:1 |
| Docker Hub | pulls node:16-bullseye-slim base image at build | deploy/web.dockerfile:1 |
| Docker Hub | pulls docker/tilt-ctlptl image for cluster, cluster-down, and ctlptl services | compose-dev.yaml:3 |
| Docker Hub | pulls docker/tilt image for tilt-up and tilt services | compose-dev.yaml:40 |
| Docker Hub | pulls tiltdev/tilt:latest image for CircleCI build job | .circleci/config.yml:5 |
| PyPI | installs flask, python-avatars, and werkzeug during image build | deploy/api.dockerfile:8 |
| PyPI | reinstalls requirements.txt on live_update when api/requirements.txt changes | Tiltfile:19 |
| Yarn Registry | installs locked JavaScript packages during image build | deploy/web.dockerfile:10 |
| Yarn Registry | runs yarn install on live_update when web/package.json or web/yarn.lock changes | Tiltfile:56 |
| Kubernetes | applies deploy/api.yaml and forwards host port 5734 to pod port 5000 | Tiltfile:28 |
| Kubernetes | applies deploy/web.yaml and forwards host port 5735 to pod port 5173 | Tiltfile:65 |
| kind | creates kind-tilt-avatars cluster and tilt-avatars-registry via ctlptl | compose-dev.yaml:10 |
| kind | creates ephemeral kind cluster with ctlptl-registry before tilt ci | .circleci/config.yml:11 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| files/api-shirt-svgs | SVG shirt templates loaded from disk on the first Flask request | api/docker_shirt.svg, api/tilt_shirt.svg, api/app.py:42, api/app.py:46 | filesystem |  | api/app.py::initialize |
| volume/kubeconfig | Docker Compose named volume sharing /root/.kube between cluster, tilt-up, cluster-down, and ctlptl | compose-dev.yaml:27, compose-dev.yaml:94 | filesystem | compose-dev.yaml:10 | compose-dev.yaml:22, compose-dev.yaml:33, compose-dev.yaml:48 |

## 13. Configuration

| declared_in | key | value | reads | note |
| --- | --- | --- | --- | --- |
| deploy/api.dockerfile:12 | FLASK_APP | ./api/app.py |  | read by the flask CLI when starting the API container |
| deploy/api.dockerfile:13 | FLASK_ENV | development |  | enables Flask 2.1 development reloader inside the API container |
| deploy/api.dockerfile:3 | PIP_DISABLE_PIP_VERSION_CHECK | 1 |  | read by pip during image build |
| deploy/web.dockerfile:3 | YARN_CACHE_FOLDER | /cache/yarn |  | read by yarn during image build with BuildKit cache mount |
| deploy/web.yaml:21 | VITE_CLIENT_PORT | 5735 | web/vite.config.js:14 | overrides Vite HMR WebSocket client port to match Tilt host port forward 5735 |
| compose-dev.yaml:8, compose-dev.yaml:75 | COMPOSE_PROJECT_NAME |  | compose-dev.yaml:8, compose-dev.yaml:75 | Compose project prefix used for kind Docker network and tilt-up exec lookup |
| compose-dev.yaml:8 | KIND_EXPERIMENTAL_DOCKER_NETWORK | ${COMPOSE_PROJECT_NAME}_default |  | passed to kind inside the cluster Compose service |
| compose-dev.yaml:43 | TILT_DISABLE_ANALYTICS | 1 |  | disables Tilt analytics in the tilt-up Compose container |
| compose-dev.yaml:46 | TILT_HOST | 0.0.0.0 |  | binds Tilt UI/API to 0.0.0.0 inside the tilt-up Compose container for host port 10350 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | whole_system | shell | runner | scope | needs | in_daodan | before | surface | also_in | port | port_in | ports | note | env | configured_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests |  |  |  | . | ctlptl, create, cluster, kind, --registry=ctlptl-registry, &&, tilt, ci | ci | dichiarato | .circleci/config.yml:11 | ctlptl create cluster kind --registry=ctlptl-registry && tilt ci | CircleCI verification step: provisions an ephemeral kind cluster with a local registry and runs tilt ci to verify builds and pod readiness. | yes | yes | tilt | integration | `{"tools": [{"name": "ctlptl", "at": ".circleci/config.yml:11"}, {"name": "kind", "at": ".circleci/config.yml:11"}, {"name": "tilt", "at": ".circleci/config.yml:5"}, {"name": "docker", "at": ".circleci/config.yml:9"}]}` | not measured |  |  |  |  |  |  |  |  |  |
| prepares |  |  | .circleci/config.yml:11 | . | ctlptl, create, cluster, kind, --registry=ctlptl-registry | ci | dichiarato | .circleci/config.yml:11 | ctlptl create cluster kind --registry=ctlptl-registry | Creates the ephemeral kind Kubernetes cluster and local container registry in CircleCI before running tilt ci. | yes |  |  |  | `{"tools": [{"name": "ctlptl", "at": ".circleci/config.yml:11"}, {"name": "kind", "at": ".circleci/config.yml:11"}, {"name": "docker", "at": ".circleci/config.yml:9"}]}` | not measured |  |  |  |  |  |  |  |  |  |
| tests |  |  | .circleci/config.yml:11 | . | tilt, ci | ci | dichiarato | .circleci/config.yml:11 | tilt ci | Builds both service images, deploys deploy/api.yaml and deploy/web.yaml into Kubernetes, and exits once all resources become ready. | yes |  | tilt | integration | `{"tools": [{"name": "tilt", "at": ".circleci/config.yml:5"}, {"name": "docker", "at": ".circleci/config.yml:9"}, {"name": "kubernetes", "at": "Tiltfile:28"}]}` | not measured | `[{"root": ".", "argv": ["ctlptl", "create", "cluster", "kind", "--registry=ctlptl-registry"], "declared_in": ".circleci/config.yml:11"}]` |  |  |  |  |  |  |  |  |
| starts |  | Web app |  | . | tilt, up | project | dichiarato | Tiltfile:85 | config.tilt_subcommand == 'up' | Builds tilt-avatar-api and tilt-avatar-web, deploys both Kubernetes manifests with live_update sync, and forwards host ports 5734 (API) and 5735 (Web). | yes |  |  |  | `{"tools": [{"name": "tilt", "at": "Tiltfile:4"}, {"name": "docker", "at": "Tiltfile:11"}, {"name": "kubernetes", "at": "Tiltfile:28"}]}` | not measured |  | web | README.md:25 | 5735 | Tiltfile:71 | `[{"service": "api", "port": 5734, "port_in": "Tiltfile:34"}, {"service": "web", "port": 5735, "port_in": "Tiltfile:71"}]` |  |  |  |
| prepares |  |  | compose-dev.yaml:9 | . | ctlptl, apply, -f, - | project | dichiarato | compose-dev.yaml:10 | ctlptl apply -f - | Provisions the local kind-tilt-avatars cluster and tilt-avatars-registry inside the cluster Compose service. | yes |  |  |  | `{"env": [{"name": "COMPOSE_PROJECT_NAME", "at": "compose-dev.yaml:8"}, {"name": "KIND_EXPERIMENTAL_DOCKER_NETWORK", "at": "compose-dev.yaml:8"}], "tools": [{"name": "ctlptl", "at": "compose-dev.yaml:10"}, {"name": "kind", "at": "compose-dev.yaml:17"}, {"name": "docker", "at": "compose-dev.yaml:28"}]}` | not measured |  |  |  |  |  |  | Reads the inline Registry and Cluster YAML heredoc piped on stdin in compose-dev.yaml:10-20; cannot run standalone without stdin. |  |  |
| starts |  | Web app | compose-dev.yaml:39 | . | tilt, up | project | dichiarato | compose-dev.yaml:48 | tilt up | Runs tilt up inside the tilt-up Compose container against the cluster container's kubeconfig volume, exposing ports 10350, 5734, and 5735. | yes |  |  |  | `{"services": [{"name": "cluster", "at": "compose-dev.yaml:60"}], "env": [{"name": "TILT_DISABLE_ANALYTICS", "at": "compose-dev.yaml:43"}, {"name": "TILT_HOST", "at": "compose-dev.yaml:46"}], "tools": [{"name": "tilt", "at": "compose-dev.yaml:40"}, {"name": "docker", "at": "compose-dev.yaml:28"}]}` | not measured | `[{"root": ".", "argv": ["ctlptl", "apply", "-f", "-"], "declared_in": "compose-dev.yaml:10"}]` | web |  | 5735 | compose-dev.yaml:53 | `[{"service": "tilt-ui", "port": 10350, "port_in": "compose-dev.yaml:50"}, {"service": "api", "port": 5734, "port_in": "compose-dev.yaml:52"}, {"service": "web", "port": 5735, "port_in": "compose-dev.yaml:53"}]` |  | `{"TILT_DISABLE_ANALYTICS": "1", "TILT_HOST": "0.0.0.0"}` |  |
| starts |  | Web app |  | . | docker, compose, -f, compose-dev.yaml, up | convention | dichiarato | compose-dev.yaml:1 | services: | Boots the containerized kind cluster and Tilt orchestrator together via Docker Compose. | yes |  |  |  | `{"env": [{"name": "COMPOSE_PROJECT_NAME", "at": "compose-dev.yaml:8"}], "tools": [{"name": "docker compose", "at": "compose-dev.yaml:63"}]}` | not measured |  | web |  | 5735 | compose-dev.yaml:53 | `[{"service": "tilt-ui", "port": 10350, "port_in": "compose-dev.yaml:50"}, {"service": "api", "port": 5734, "port_in": "compose-dev.yaml:52"}, {"service": "web", "port": 5735, "port_in": "compose-dev.yaml:53"}]` |  |  |  |
| prepares | api |  |  | api | pip, install, -r, requirements.txt | project | dichiarato | deploy/api.dockerfile:8 | pip install -r requirements.txt | Installs Python dependencies (flask, python-avatars, werkzeug) for the Avatar API. |  |  |  |  | `{"files": [{"name": "api/requirements.txt", "at": "deploy/api.dockerfile:6"}], "env": [{"name": "PIP_DISABLE_PIP_VERSION_CHECK", "at": "deploy/api.dockerfile:3"}], "tools": [{"name": "python", "at": "deploy/api.dockerfile:1"}]}` | not measured |  |  |  |  |  |  |  |  |  |
| prepares | api |  | Tiltfile:16 | . | pip, install, -r, /app/requirements.txt | project | dichiarato | Tiltfile:19 | pip install -r /app/requirements.txt | Re-installs Python dependencies inside the running tilt-avatar-api container when api/requirements.txt changes during Tilt live_update. |  |  |  |  | `{"files": [{"name": "api/requirements.txt", "at": "Tiltfile:20"}], "tools": [{"name": "tilt", "at": "Tiltfile:4"}, {"name": "python", "at": "deploy/api.dockerfile:1"}]}` | not measured |  |  |  |  |  |  | Tiltfile:17 syncs ./api/ to /app/api/ while line 19 runs pip against /app/requirements.txt (copied at build time by deploy/api.dockerfile:6). |  |  |
| builds | api |  |  | . | docker, build, -f, deploy/api.dockerfile, -t, tilt-avatar-api, . | convention | dichiarato | deploy/api.dockerfile:1 | FROM python:3.10-slim-bullseye | Builds the tilt-avatar-api container image from the repository root build context. |  |  |  |  | `{"tools": [{"name": "docker", "at": "Tiltfile:11"}]}` | not measured |  |  |  |  |  |  |  |  | Tiltfile:14 |
| starts | api |  |  | . | flask, run, --host, 0.0.0.0 | project | dichiarato | deploy/api.dockerfile:15 | CMD [ "flask", "run", "--host", "0.0.0.0" ] | Starts the Flask Avatar API server listening on 0.0.0.0:5000. |  |  |  |  | `{"env": [{"name": "FLASK_APP", "at": "deploy/api.dockerfile:12"}, {"name": "FLASK_ENV", "at": "deploy/api.dockerfile:13"}], "commands": [{"name": "pip install -r requirements.txt", "at": "deploy/api.dockerfile:8"}], "tools": [{"name": "python", "at": "deploy/api.dockerfile:1"}]}` | not measured | `[{"root": "api", "argv": ["pip", "install", "-r", "requirements.txt"], "declared_in": "deploy/api.dockerfile:8"}]` |  |  | 5000 | deploy/api.yaml:21 |  |  | `{"FLASK_APP": "./api/app.py", "FLASK_ENV": "development"}` |  |
| prepares | web |  |  | web | yarn, install | project | dichiarato | deploy/web.dockerfile:10 | yarn install | Installs locked JavaScript dependencies for the React/Vite web frontend. |  |  |  |  | `{"files": [{"name": "web/package.json", "at": "deploy/web.dockerfile:8"}, {"name": "web/yarn.lock", "at": "deploy/web.dockerfile:8"}], "env": [{"name": "YARN_CACHE_FOLDER", "at": "deploy/web.dockerfile:3"}], "tools": [{"name": "node", "at": "deploy/web.dockerfile:1"}, {"name": "yarn", "at": "deploy/web.dockerfile:10"}]}` | not measured |  |  | Tiltfile:56 |  |  |  |  |  |  |
| builds | web |  |  | web | yarn, build | project | dichiarato | web/package.json:7 | "build": "vite build" | Bundles the React SPA into static production assets under web/dist/. |  |  |  |  | `{"commands": [{"name": "yarn install", "at": "deploy/web.dockerfile:10"}], "tools": [{"name": "yarn", "at": "deploy/web.dockerfile:10"}]}` | not measured | `[{"root": "web", "argv": ["yarn", "install"], "declared_in": "deploy/web.dockerfile:10"}]` |  |  |  |  |  |  |  |  |
| builds | web |  | web/package.json:7 | web | vite, build | project | dichiarato | web/package.json:7 | "build": "vite build" | The Vite production build invocation run by yarn build. |  |  |  |  |  | not measured | `[{"root": "web", "argv": ["yarn", "install"], "declared_in": "deploy/web.dockerfile:10"}]` |  |  |  |  |  |  |  |  |
| builds | web |  |  | . | docker, build, -f, deploy/web.dockerfile, -t, tilt-avatar-web, . | convention | dichiarato | deploy/web.dockerfile:1 | FROM node:16-bullseye-slim | Builds the tilt-avatar-web container image from the repository root build context. |  |  |  |  | `{"tools": [{"name": "docker", "at": "Tiltfile:46"}]}` | not measured |  |  |  |  |  |  |  |  | Tiltfile:49 |
| starts | web | Web app |  | web | yarn, dev | project | dichiarato | deploy/web.dockerfile:15 | CMD ["yarn", "dev"] | Starts the Vite development server serving the Tilt Avatars SPA on port 5173 and proxying /api to http://api. |  |  |  |  | `{"services": [{"name": "api", "at": "web/vite.config.js:18"}], "env": [{"name": "VITE_CLIENT_PORT", "at": "web/vite.config.js:14"}], "commands": [{"name": "yarn install", "at": "deploy/web.dockerfile:10"}], "tools": [{"name": "node", "at": "deploy/web.dockerfile:1"}, {"name": "yarn", "at": "deploy/web.dockerfile:15"}]}` | not measured | `[{"root": "web", "argv": ["yarn", "install"], "declared_in": "deploy/web.dockerfile:10"}]` | web |  | 5173 | Tiltfile:71 |  | Tiltfile:71 forwards container port 5173 to host port 5735; deploy/web.yaml:24 still lists a stale containerPort 3000. Reaching /api requires http://api DNS resolution. |  | web/vite.config.js:12 |
| starts | web | Web app | web/package.json:6 | web | vite | project | dichiarato | web/package.json:6 | "dev": "vite" | The Vite dev server invocation declared as the dev script in web/package.json. |  |  |  |  | `{"services": [{"name": "api", "at": "web/vite.config.js:18"}], "env": [{"name": "VITE_CLIENT_PORT", "at": "web/vite.config.js:14"}]}` | not measured | `[{"root": "web", "argv": ["yarn", "install"], "declared_in": "deploy/web.dockerfile:10"}]` | web |  | 5173 | Tiltfile:71 |  |  |  | web/vite.config.js:12 |
| starts | web | Web app |  | web | yarn, serve | project | dichiarato | web/package.json:8 | "serve": "vite preview" | Serves the static production build from web/dist/ via the package.json serve script. |  |  |  |  | `{"commands": [{"name": "yarn build", "at": "web/package.json:7"}], "tools": [{"name": "yarn", "at": "deploy/web.dockerfile:10"}]}` | not measured | `[{"root": "web", "argv": ["yarn", "install"], "declared_in": "deploy/web.dockerfile:10"}, {"root": "web", "argv": ["yarn", "build"], "declared_in": "web/package.json:7"}]` | web |  |  |  |  | No project file declares its listening port (Vite default is 4173), and web/vite.config.js defines only server.proxy, not preview.proxy. |  |  |
| starts | web | Web app | web/package.json:8 | web | vite, preview | project | dichiarato | web/package.json:8 | "serve": "vite preview" | The Vite preview server invocation run by yarn serve. |  |  |  |  | `{"commands": [{"name": "yarn build", "at": "web/package.json:7"}]}` | not measured | `[{"root": "web", "argv": ["yarn", "install"], "declared_in": "deploy/web.dockerfile:10"}, {"root": "web", "argv": ["yarn", "build"], "declared_in": "web/package.json:7"}]` | web |  |  |  |  | No project file declares its listening port (Vite default is 4173), and web/vite.config.js defines only server.proxy, not preview.proxy. |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | env | port | port_in | before | needs | rests_on | note | in_daodan | surface |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | api |  | . | python, -m, debugpy, --listen, 0.0.0.0:5678, -m, flask, run, --host, 0.0.0.0, --no-reload | proposal | proposto | Starts the Flask Avatar API under debugpy listening on port 5678. | No debug command is declared; debugpy is the documented Python debugger convention wrapping the declared flask run command with --no-reload so one process is debugged. | `{"FLASK_APP": "./api/app.py", "FLASK_ENV": "development"}` | 5000 | deploy/api.yaml:21 | `[{"root": "api", "argv": ["pip", "install", "-r", "requirements.txt"], "declared_in": "deploy/api.dockerfile:8"}]` | `{"env": [{"name": "FLASK_APP", "at": "deploy/api.dockerfile:12"}, {"name": "FLASK_ENV", "at": "deploy/api.dockerfile:13"}], "tools": [{"name": "python", "at": "deploy/api.dockerfile:1"}]}` | api/app.py:10, api/requirements.txt:1, deploy/api.dockerfile:1, deploy/api.dockerfile:12, deploy/api.dockerfile:13, deploy/api.dockerfile:15, deploy/api.yaml:21 | debugpy is not in api/requirements.txt and must be installed in the environment. | not measured |  |
| debug | web | Web app | web | node, --inspect=0.0.0.0:9229, node_modules/.bin/vite | proposal | proposto | Starts the Vite development server with the Node.js inspector listening on port 9229. | No debug configuration is declared; node --inspect is the documented Node.js debugger convention for running the Vite dev server with an inspector attached. |  | 5173 | Tiltfile:71 | `[{"root": "web", "argv": ["yarn", "install"], "declared_in": "deploy/web.dockerfile:10"}]` | `{"services": [{"name": "api", "at": "web/vite.config.js:18"}], "env": [{"name": "VITE_CLIENT_PORT", "at": "web/vite.config.js:14"}], "tools": [{"name": "node", "at": "deploy/web.dockerfile:1"}]}` | web/package.json:6, web/package.json:17, deploy/web.dockerfile:1, web/vite.config.js:4, Tiltfile:71 |  | not measured | web |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| FLASK_APP | Path to the Flask application module (./api/app.py) loaded by flask run. | no | api | starts, debug | deploy/api.dockerfile:15 | yes |  | `[{"where": "dockerfile", "at": "deploy/api.dockerfile:12", "how": "literal"}]` |  |
| FLASK_ENV | Enables Flask 2.1 development mode with auto-reload inside the API container. | no | api | starts, debug | deploy/api.dockerfile:15 | no |  | `[{"where": "dockerfile", "at": "deploy/api.dockerfile:13", "how": "literal"}]` | Flask development reloader and debug mode |
| PIP_DISABLE_PIP_VERSION_CHECK | Disables pip's version check warning during container build. | no | api | prepares, builds | deploy/api.dockerfile:8 | no |  | `[{"where": "dockerfile", "at": "deploy/api.dockerfile:3", "how": "literal"}]` | suppress pip self-update version check |
| YARN_CACHE_FOLDER | Directory where Yarn stores its cache inside the Docker BuildKit cache mount. | no | web | prepares, builds | deploy/web.dockerfile:10 | no |  | `[{"where": "dockerfile", "at": "deploy/web.dockerfile:3", "how": "literal"}]` | BuildKit cache mount directory for Yarn |
| VITE_CLIENT_PORT | Overrides Vite's Hot Module Replacement client port to 5735 so browser WebSockets match Tilt's host port forward. | no | web | starts, debug | web/vite.config.js:14 | no | web/vite.config.js:14 | `[{"where": "deployment", "at": "deploy/web.yaml:21", "how": "literal"}]` | Vite HMR WebSocket port through Tilt port-forward |
| COMPOSE_PROJECT_NAME | Docker Compose project prefix used to derive the kind Docker network name and target container name for the tilt CLI helper. | no |  | prepares, starts | compose-dev.yaml:8, compose-dev.yaml:75 | no |  |  | kind Docker network naming and tilt-up container exec lookup |
| KIND_EXPERIMENTAL_DOCKER_NETWORK | Experimental kind variable selecting the Docker network attached to the cluster created by ctlptl. | no |  | prepares, starts | compose-dev.yaml:10 | no |  | `[{"where": "compose", "at": "compose-dev.yaml:8", "how": "reference"}]` | attaching kind cluster to the Compose default network |
| TILT_DISABLE_ANALYTICS | Disables Tilt analytics inside the tilt-up Compose container. | no |  | starts | compose-dev.yaml:48 | no |  | `[{"where": "compose", "at": "compose-dev.yaml:43", "how": "literal"}]` | disable Tilt telemetry |
| TILT_HOST | Binds the Tilt web UI/API to 0.0.0.0 inside the tilt-up Compose container so host port 10350 can reach it. | no |  | starts | compose-dev.yaml:48 | no |  | `[{"where": "compose", "at": "compose-dev.yaml:46", "how": "literal"}]` | expose Tilt web UI on container network interface |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| README.md, .gitignore, and web/.gitignore are documentation and Git ignore files rather than runtime parts | they are covered under the root node Tilt Avatars and hold no executable code |
| port mismatch between deploy/web.yaml (containerPort: 3000) and Tiltfile (port_forwards='5735:5173') | web/package.json upgraded to Vite 4 (default port 5173) without updating the older containerPort 3000 declaration in deploy/web.yaml:24 |
| unexposed avatar options and commented tutorial switches in api/app.py | hat_color and nose are in part_mapping (api/app.py:22,25) and accepted as /api/avatar query parameters but omitted from part_groups; accessory (api/app.py:31) is commented out in part_groups at api/app.py:16; and docker_shirt.svg is loaded on first request (api/app.py:42) but unused as default clothing unless api/app.py:68-69 are uncommented |
| no automated unit or UI test suite exists in the repository | .circleci/config.yml:11 runs tilt ci to verify container builds and Kubernetes readiness only |

### Of the graph

| what | class |
| --- | --- |
| web/src/App.jsx calls relative /api/avatar/spec and /api/avatar paths that reach api only through the Vite dev proxy in web/vite.config.js:17-20 targeting http://api (Kubernetes Service api:80 -> 5000 in deploy/api.yaml:30-37) | proxy_indirection |
| GET /api/avatar is constructed dynamically with URLSearchParams at web/src/App.jsx:54 and loaded via <img src={avatarURL}> at web/src/App.jsx:64 rather than fetch() | dynamic_url |
| deploy/web.yaml:24 declares containerPort 3000 while Vite 4 listens on 5173 by default and Tiltfile:71 forwards 5735:5173 | port_mismatch |
| neither api nor web contains automated unit or UI tests; .circleci/config.yml:11 verifies build and Kubernetes readiness only via tilt ci | no_tests |
| hat_color and nose in part_mapping (api/app.py:22,25) are accepted as /api/avatar query parameters but omitted from part_groups; accessory (api/app.py:31) is inactive in the editor unless api/app.py:16 is uncommented; and docker_shirt.svg installed in initialize (api/app.py:42) is unused as default clothing unless api/app.py:68-69 are uncommented | note |
| api/app.py::initialize (@app.before_first_request) and React useEffect hooks (web/src/App.jsx:30,49) are invoked by their frameworks rather than direct calls | framework_callback |
| web uses ReactDOM.render (web/src/main.jsx:6) and @vitejs/plugin-react-refresh (web/vite.config.js:2) despite declaring react ^18.2.0 and vite ^4.2.1 | note |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| api | api has no unit or integration tests | api/ contains only __init__.py, app.py, requirements.txt, and two SVG shirt assets | no_tests |
| web | web has no unit tests | web/package.json declares no test script or test runner and web/src/ contains no test files | no_tests |
| web | Web app interface has no browser or UI tests | .circleci/config.yml:11 runs only tilt ci to verify container builds and Kubernetes readiness | no_ui_tests |
| web | web's /api proxy cannot reach api outside Kubernetes or container DNS without editing web/vite.config.js | web/vite.config.js:18 hardcodes target: 'http://api' with no environment variable override | no_start_outside_containers |
| web | listening port of vite preview (yarn serve) | web/package.json:8 and web/vite.config.js do not declare a preview port (Vite default is 4173) | port_not_declared |
|  | Tilt Avatars has no authentication or login mechanism | neither the React frontend nor the Flask API requires credentials or manages sessions | no_login |
|  | compose-dev.yaml healthcheck (kubectl get nodes at compose-dev.yaml:22), cli profile helpers (cluster-down: ctlptl delete cluster kind-tilt-avatars --cascade=true at compose-dev.yaml:33, ctlptl at compose-dev.yaml:66, tilt exec at compose-dev.yaml:75), and tilt down (Tiltfile:82) | cluster healthcheck, teardown, and inspection utilities rather than tests, starts, builds, prepares, or debug commands | other_kind |
| web | explicit Vite container port declaration discrepancy | deploy/web.yaml:24 declares containerPort 3000 while Tiltfile:71 forwards 5735:5173 relying on Vite 4's default port 5173 without setting server.port in web/vite.config.js | not_established |
