# Quarkus Super Heroes (`quarkus-super-heroes`)

Written by `python tests/references/case_pages.py` from the references in `examples/quarkus-super-heroes/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/quarkusio/quarkus-super-heroes |
| commit | f2404b0510d03d26238f476fe755e297040ba1c2 |
| licence | Apache-2.0 |
| why | nine Maven modules without a parent, each a Quarkus application with its own extensions, plus a React front end built by Quinoa |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 92 |
| flows | 47 |
| flow steps | 260 |
| modules | 11 |
| entry points | 166 |
| routes joined to callers | 36 |
| external calls | 34 |
| stores | 9 |
| declared commands | 122 |
| proposed commands | 1 |
| environment variables | 85 |
| of which secret | 17 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | registry | family | role | mode | routes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Quarkus Super Heroes | altro |  |  |  | A sample system of seven Quarkus services in which a hero and a villain fight, with its documentation, load tests and deployment files. | . | `[{"at": "pom.xml:9", "has": "Quarkus Sample :: Super-Heroes"}]` |  |  |  |  |  |  |
| Player | attore | external |  |  | The person who picks fighters and a location and starts fights in the browser. |  | `[{"at": "ui-super-heroes/src/main/webui/src/app/fight/Fight.js:154", "has": "onClick={fight}"}]` | ui-super-heroes/src/main/webui/src/app/fight/Fight.js:154 |  |  |  |  |  |
| Operator | attore | external |  |  | The person who starts the system, watches its services and reads the dashboards. |  | `[{"at": "scripts/watch-services.sh:19", "has": "watches the services started by Docker Compose"}]` | scripts/watch-services.sh:19, monitoring/docker-compose/monitoring.yml:7 |  |  |  |  |  |
| Developer | attore | external |  |  | The person who builds, tests and changes the services. |  | `[{"at": "README.md:35", "has": "./mvnw quarkus:dev"}]` | README.md:35, scripts/jmeter/README.md:8 |  |  |  |  |  |
| Browser | dispositivo | external |  |  | The browser that shows the pages of the system. |  | `[{"at": "ui-super-heroes/src/main/webui/package.json:31", "has": "browserslist"}]` | ui-super-heroes/src/main/webui/package.json:31 |  |  |  |  |  |
| MongoDB | database | external |  |  | The MongoDB server that holds the fights. |  | `[{"at": "rest-fights/src/main/docker-compose/infra.yml:3", "has": "mongo:8"}]` | rest-fights/src/main/docker-compose/infra.yml:3, rest-fights/pom.xml:125 | mongodb | provider | database of the fights | reactive Panache client |  |
| Postgres | database | external |  |  | The PostgreSQL servers, one for the heroes and one for the villains. |  | `[{"at": "rest-heroes/src/main/docker-compose/infra.yml:3", "has": "postgres:18"}, {"at": "rest-villains/src/main/docker-compose/infra.yml:3", "has": "postgres:18"}]` | rest-heroes/src/main/docker-compose/infra.yml:3, rest-villains/src/main/docker-compose/infra.yml:3 | postgresql | provider | database of the heroes and of the villains | reactive client and JDBC |  |
| MariaDB | database | external |  |  | The MariaDB server that holds the locations. |  | `[{"at": "grpc-locations/src/main/docker-compose/infra.yml:3", "has": "mariadb:11.5"}]` | grpc-locations/src/main/docker-compose/infra.yml:3, grpc-locations/pom.xml:50 | mariadb | provider | database of the locations | JDBC |  |
| Apache Kafka | coda | external |  |  | The Kafka broker between the fight service and the statistics. |  | `[{"at": "rest-fights/src/main/resources/application.properties:82", "has": "smallrye-kafka"}]` | rest-fights/src/main/docker-compose/infra.yml:24, rest-fights/src/main/resources/application.properties:82, event-statistics/src/main/resources/application.properties:11 | apache_kafka | provider | broker of the fight events | messages on a topic |  |
| Apicurio Registry | servizio o API | external |  |  | The schema registry that the Kafka serializers of the two services use. |  | `[{"at": "rest-fights/src/main/resources/application.properties:84", "has": "apicurio.registry.auto-register=true"}]` | rest-fights/src/main/resources/application.properties:84, rest-fights/src/main/docker-compose/infra.yml:15 | apicurio-registry | provider | registry of the Avro schema of the fight event | schema registration and lookup by the Kafka serializers |  |
| OpenAI | servizio o API | external |  |  | The model service that writes the narration and draws its image when the integration is on. |  | `[{"at": "rest-narration/src/main/resources/application.properties:30", "has": "https://api.openai.com/v1/"}]` | rest-narration/src/main/resources/application.properties:5, rest-narration/src/main/resources/application.properties:30 | openai | provider | writer of the narrations and of their images | API calls through LangChain4j, only with the openai profile |  |
| Grafana LGTM | servizio o API | external |  |  | The container with Grafana and the stores of metrics, logs and traces. |  | `[{"at": "monitoring/docker-compose/monitoring.yml:4", "has": "grafana/otel-lgtm"}]` | monitoring/docker-compose/monitoring.yml:4, monitoring/k8s/base.yml:57 | grafana.lgtm | provider | collector and viewer of metrics, logs and traces | OTLP over HTTP |  |
| Kubernetes | servizio o API | external |  |  | The cluster on which the generated descriptors run the system. |  | `[{"at": "rest-fights/src/main/kubernetes/kubernetes.yml:13", "has": "service-discovery.type: kubernetes"}]` | rest-fights/src/main/kubernetes/kubernetes.yml:13, deploy/k8s | kubernetes | provider | cluster that runs the services, also as OpenShift, Minikube or Knative | generated manifests, Helm charts and service discovery |  |
| Quay | servizio o API | external |  |  | The container registry that holds the images of the services. |  | `[{"at": ".github/workflows/build-push-container-images.yml:4", "has": "quay.io/quarkus-super-heroes"}]` | .github/workflows/build-push-container-images.yml:4, deploy/docker-compose/java25.yml:50 | quay | provider | registry of the container images | image push from the workflow and pull at start |  |
| GitHub | servizio o API | external |  |  | The host of the repository; its raw file addresses serve the pictures of heroes, villains and locations. |  | `[{"at": "rest-fights/src/main/resources/db/changeLog.xml:14", "has": "raw.githubusercontent.com/quarkusio/quarkus-super-heroes"}]` | rest-fights/src/main/resources/db/changeLog.xml:14, .github/workflows/create-deploy-resources.yml:95 | github | provider | host of the repository, of its pull requests and of the pictures of the characters | repository events, gh command and raw file addresses |  |
| Github Actions | servizio o API | external |  |  | The service that runs the workflows of the repository. |  | `[{"at": ".github/workflows/simple-build-test.yml:69", "has": "runs-on: ubuntu-latest"}]` | .github/workflows/simple-build-test.yml:69 | github.actions | provider | runner of the workflows | workflow files |  |
| Github Pages | servizio o API | external |  |  | The host of the generated documentation. |  | `[{"at": ".github/workflows/deploy-docs-site.yml:67", "has": "actions/deploy-pages"}]` | .github/workflows/deploy-docs-site.yml:67 | github.pages | provider | host of the documentation site | artifact deployed by the workflow |  |
| SonarCloud | servizio o API | external |  |  | The service that receives the analysis and the coverage of each service. |  | `[{"at": ".github/workflows/sonar-scan.yml:6", "has": "https://sonarcloud.io"}]` | .github/workflows/sonar-scan.yml:6 | sonarcloud | provider | code quality analysis | Sonar Maven plugin from the workflow |  |
| Azure Static Web Apps | servizio o API | external |  |  | The hosting named by a workflow whose jobs never run on its only trigger. |  | `[{"at": ".github/workflows/azure-static-web-apps-orange-rock-0d20a680f.yml:17", "has": "Azure/static-web-apps-deploy"}]` | .github/workflows/azure-static-web-apps-orange-rock-0d20a680f.yml:17 | azure.staticwebapps | provider | static hosting of the front end | deployment action of the workflow |  |
| Microcks | servizio o API | external |  |  | The mock server that stands in for the other services in dev mode, and for the fight service in the front end's tests. |  | `[{"at": "rest-fights/src/main/resources/application.properties:62", "has": "microcks-uber"}]` | rest-fights/src/main/resources/application.properties:62, ui-super-heroes/src/main/resources/application.properties:18 | microcks | provider | mock of the downstream services during development | dev service container fed with the API contracts |  |
| cdnjs | servizio o API | external |  |  | The content network from which two pages load styles and scripts. |  | `[{"at": "ui-super-heroes/src/main/webui/public/index.html:10", "has": "cdnjs.cloudflare.com"}]` | ui-super-heroes/src/main/webui/public/index.html:10, event-statistics/src/main/resources/META-INF/resources/index.html:7 |  | provider | content network of the PatternFly styles and of the page libraries | links and scripts in the page |  |
| Font Awesome | servizio o API | external |  |  | The kit script that the battle page loads for its icons. |  | `[{"at": "ui-super-heroes/src/main/webui/public/index.html:14", "has": "kit.fontawesome.com"}]` | ui-super-heroes/src/main/webui/public/index.html:14 | fontawesome | provider | icons of the battle page | kit script in the page |  |
| Battle UI | applicazione |  | Quarkus Super Heroes | Browser, Kubernetes | The React front end, built by Quinoa and served by a Quarkus server. | ui-super-heroes | `[{"at": "ui-super-heroes/pom.xml:42", "has": "quarkus-quinoa"}]` |  |  |  |  |  |  |
| Welcome to Super Heroes Fight! | schermata |  | Battle UI | Browser | The one page of the front end: the two fighters, the location, the fight, its narration and its image. | ui-super-heroes/src/main/webui/src/app/App.js, ui-super-heroes/src/main/webui/src/app/fight, ui-super-heroes/src/main/webui/src/app/shared/card-flip.js, ui-super-heroes/src/main/webui/src/index.js, ui-super-heroes/src/main/webui/public/index.html | `[{"at": "ui-super-heroes/src/main/webui/src/app/App.js:34", "has": "Welcome to Super Heroes Fight!"}]` |  |  |  |  |  |  |
| Recent fights | schermata |  | Welcome to Super Heroes Fight! | Browser | The table of the past fights, newest first, with Previous and Next. | ui-super-heroes/src/main/webui/src/app/fight-list | `[{"at": "ui-super-heroes/src/main/webui/src/app/App.js:38", "has": "Recent fights"}]` |  |  |  |  |  |  |
| Fight API client | funzionalità |  | Battle UI |  | The calls of the front end to the fight service, at the address the page was configured with. | ui-super-heroes/src/main/webui/src/app/shared/api | `[{"at": "ui-super-heroes/src/main/webui/src/app/shared/api/fight-service.js:11", "has": "API_BASE_URL"}]` |  |  |  |  |  |  |
| Front-end configuration | servizio o API |  | Battle UI |  | The script that tells the page where the fight service is. | ui-super-heroes/src/main/java/io/quarkus/sample/superheroes/ui | `[{"at": "ui-super-heroes/src/main/java/io/quarkus/sample/superheroes/ui/EnvResource.java:19", "has": "/env.js"}]` |  |  |  |  |  | GET /env.js |
| Fight service | servizio o API |  | Quarkus Super Heroes | Kubernetes | The reactive REST service that gathers the fighters and the location, decides and records the fight and asks for its narration. | rest-fights | `[{"at": "rest-fights/src/main/resources/application.properties:1", "has": "rest-fights"}]` |  |  |  |  |  |  |
| Fights API | servizio o API |  | Fight service |  | The list of the fights, one fight and the performing of a new one. | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/FightResource.java, rest-fights/src/main/resources/openapi/openapi.yml, rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/mapping/FightApiMapper.java | `[{"at": "rest-fights/src/main/resources/openapi/openapi.yml:14", "has": "/api/fights"}, {"at": "rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/FightResource.java:80", "has": "performFight"}]` |  |  |  |  |  | GET /api/fights, POST /api/fights, GET /api/fights/{id} |
| Random selection API | servizio o API |  | Fight service |  | The random hero and villain, and the random location, of the next fight. | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/FightResource.java::getRandomFighters, rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/FightResource.java::getRandomLocation | `[{"at": "rest-fights/src/main/resources/openapi/openapi.yml:295", "has": "/api/fights/randomfighters"}, {"at": "rest-fights/src/main/resources/openapi/openapi.yml:321", "has": "/api/fights/randomlocation"}]` |  |  |  |  |  | GET /api/fights/randomfighters, GET /api/fights/randomlocation |
| Fight narration API | servizio o API |  | Fight service |  | The narration of a fight and the image of a narration, passed on to the narration service. | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/FightResource.java::narrateFight, rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/FightResource.java::generateImageFromNarration | `[{"at": "rest-fights/src/main/resources/openapi/openapi.yml:220", "has": "/api/fights/narrate"}]` |  |  |  |  |  | POST /api/fights/narrate, POST /api/fights/narrate/image |
| Fight hello checks | servizio o API |  | Fight service |  | The hello of the service and of each downstream service, and the liveness check that uses it. | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/HelloFightResource.java, rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/health | `[{"at": "rest-fights/src/main/resources/openapi/openapi.yml:140", "has": "/api/fights/hello"}]` |  |  |  |  |  | GET /api/fights/hello, GET /api/fights/hello/heroes, GET /api/fights/hello/villains, GET /api/fights/hello/narration, GET /api/fights/hello/locations |
| Fight logic | funzionalità |  | Fight service |  | The choice of the winner, the saving and publishing of the fight, and the fallbacks when a downstream service fails. | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/service, rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/config, rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/mapping | `[{"at": "rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/service/FightService.java:309", "has": "determineWinner"}]` |  |  |  |  |  |  |
| Downstream clients | funzionalità |  | Fight service |  | The REST clients of heroes, villains and narration and the gRPC client of locations, with retries and circuit breakers. | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/client, rest-fights/src/main/proto | `[{"at": "rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/client/HeroRestClient.java:22", "has": "hero-client"}, {"at": "rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/client/LocationClient.java:34", "has": "@GrpcClient(\"locations\")"}]` |  |  |  |  |  |  |
| Hero service | servizio o API |  | Quarkus Super Heroes | Kubernetes | The reactive REST service of the heroes, with its own page. | rest-heroes | `[{"at": "rest-heroes/src/main/resources/application.yml:3", "has": "rest-heroes"}]` |  |  |  |  |  |  |
| Heroes API | servizio o API |  | Hero service |  | The random hero, the list, one hero and the changes to the heroes. | rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/rest/HeroResource.java, rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/service, rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/repository, rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/mapping, rest-heroes/src/main/resources/openapi/openapi.yml | `[{"at": "rest-heroes/src/main/resources/openapi/openapi.yml:14", "has": "/api/heroes"}]` |  |  |  |  |  | GET /api/heroes, PUT /api/heroes, POST /api/heroes, DELETE /api/heroes, GET /api/heroes/random, GET /api/heroes/{id}, PUT /api/heroes/{id}, PATCH /api/heroes/{id}, DELETE /api/heroes/{id} |
| Hero hello check | servizio o API |  | Hero service |  | The hello of the service and the liveness check that uses it. | rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/rest/HelloHeroResource.java, rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/health | `[{"at": "rest-heroes/src/main/resources/openapi/openapi.yml:115", "has": "/api/heroes/hello"}]` |  |  |  |  |  | GET /api/heroes/hello |
| Heroes List | schermata |  | Hero service | Browser | The server-rendered table of the heroes with a filter by name. | rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/rest/UIResource.java, rest-heroes/src/main/resources/templates, rest-heroes/src/main/resources/META-INF/resources | `[{"at": "rest-heroes/src/main/resources/templates/UIResource/index.html:5", "has": "Heroes List"}]` |  |  |  |  |  | GET / |
| Villain service | servizio o API |  | Quarkus Super Heroes | Kubernetes | The blocking REST service of the villains, with its own page. | rest-villains | `[{"at": "rest-villains/src/main/resources/application.properties:1", "has": "rest-villains"}]` |  |  |  |  |  |  |
| Villains API | servizio o API |  | Villain service |  | The random villain, the list, one villain and the changes to the villains. | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/rest/VillainResource.java, rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/service, rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/config, rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/mapping, rest-villains/src/main/resources/openapi/openapi.yml | `[{"at": "rest-villains/src/main/resources/openapi/openapi.yml:14", "has": "/api/villains"}]` |  |  |  |  |  | GET /api/villains, PUT /api/villains, POST /api/villains, DELETE /api/villains, GET /api/villains/random, GET /api/villains/{id}, PUT /api/villains/{id}, PATCH /api/villains/{id}, DELETE /api/villains/{id} |
| Villain hello check | servizio o API |  | Villain service |  | The hello of the service and the liveness check that uses it. | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/rest/HelloVillainResource.java, rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/health | `[{"at": "rest-villains/src/main/resources/openapi/openapi.yml:115", "has": "/api/villains/hello"}]` |  |  |  |  |  | GET /api/villains/hello |
| Villains List | schermata |  | Villain service | Browser | The server-rendered table of the villains with a filter by name. | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/rest/UIResource.java, rest-villains/src/main/resources/templates, rest-villains/src/main/resources/META-INF/resources | `[{"at": "rest-villains/src/main/resources/templates/UIResource/index.html:5", "has": "Villains List"}]` |  |  |  |  |  | GET / |
| Narration service | servizio o API |  | Quarkus Super Heroes | Kubernetes | The REST service that has a fight narrated and a narration drawn, with fixed answers where the model is off. | rest-narration | `[{"at": "rest-narration/src/main/resources/application.properties:1", "has": "rest-narration"}]` |  |  |  |  |  |  |
| Narration API | servizio o API |  | Narration service |  | The narration of a fight and the image of a narration. | rest-narration/src/main/java/io/quarkus/sample/superheroes/narration/rest/NarrationResource.java, rest-narration/src/main/java/io/quarkus/sample/superheroes/narration/mapping, rest-narration/src/main/resources/openapi/openapi.yml | `[{"at": "rest-narration/src/main/resources/openapi/openapi.yml:14", "has": "/api/narration"}]` |  |  |  |  |  | POST /api/narration, POST /api/narration/image |
| Narration hello check | servizio o API |  | Narration service |  | The hello of the service. | rest-narration/src/main/java/io/quarkus/sample/superheroes/narration/rest/HelloNarrationResource.java | `[{"at": "rest-narration/src/main/resources/openapi/openapi.yml:60", "has": "/api/narration/hello"}]` |  |  |  |  |  | GET /api/narration/hello |
| Narration writer | funzionalità |  | Narration service |  | The AI service with the prompt of the narration and its fallback text. | rest-narration/src/main/java/io/quarkus/sample/superheroes/narration/service/NarrationService.java | `[{"at": "rest-narration/src/main/java/io/quarkus/sample/superheroes/narration/service/NarrationService.java:16", "has": "@RegisterAiService"}]` |  |  |  |  |  |  |
| Narration illustrator | funzionalità |  | Narration service |  | The AI service with the prompt of the image. | rest-narration/src/main/java/io/quarkus/sample/superheroes/narration/service/ImageGenerationService.java | `[{"at": "rest-narration/src/main/java/io/quarkus/sample/superheroes/narration/service/ImageGenerationService.java:20", "has": "@RegisterAiService"}]` |  |  |  |  |  |  |
| Location service | servizio o API |  | Quarkus Super Heroes | Kubernetes | The Kotlin gRPC service of the locations. | grpc-locations | `[{"at": "grpc-locations/src/main/resources/application.yml:3", "has": "grpc-locations"}]` |  |  |  |  |  |  |
| Locations gRPC API | servizio o API |  | Location service |  | The random location, the list, one location by name, the replacement and the removal of all, and the hello. | grpc-locations/src/main/kotlin/io/quarkus/sample/superheroes/location/grpc, grpc-locations/src/main/kotlin/io/quarkus/sample/superheroes/location/service, grpc-locations/src/main/kotlin/io/quarkus/sample/superheroes/location/repository, grpc-locations/src/main/kotlin/io/quarkus/sample/superheroes/location/mapping, grpc-locations/src/main/proto | `[{"at": "grpc-locations/src/main/proto/locationservice-v1.proto:47", "has": "service Locations"}, {"at": "grpc-locations/src/main/kotlin/io/quarkus/sample/superheroes/location/grpc/LocationGrpcService.kt:12", "has": "@GrpcService"}]` |  |  |  |  |  | GRPC /Locations/GetRandomLocation, GRPC /Locations/GetAllLocations, GRPC /Locations/DeleteAllLocations, GRPC /Locations/GetLocationByName, GRPC /Locations/ReplaceAllLocations, GRPC /Locations/Hello |
| Event Statistics | applicazione |  | Quarkus Super Heroes | Browser, Kubernetes | The consumer of the fight events with the live page of their statistics; the counts live in memory. | event-statistics | `[{"at": "event-statistics/src/main/resources/application.properties:1", "has": "event-statistics"}]` |  |  |  |  |  |  |
| Fight events consumer | coda |  | Event Statistics |  | The consumer that turns each fight event into the team counts and the ranking of the winners. | event-statistics/src/main/java/io/quarkus/sample/superheroes/statistics/listener/SuperStats.java | `[{"at": "event-statistics/src/main/java/io/quarkus/sample/superheroes/statistics/listener/SuperStats.java:59", "has": "@Incoming"}]` |  |  |  |  |  |  |
| Team score | entità |  | Event Statistics |  | How many fights the heroes and the villains have won since the service started. | event-statistics/src/main/java/io/quarkus/sample/superheroes/statistics/listener/TeamStats.java, event-statistics/src/main/java/io/quarkus/sample/superheroes/statistics/domain/TeamScore.java | `[{"at": "event-statistics/src/main/java/io/quarkus/sample/superheroes/statistics/domain/TeamScore.java:16", "has": "record TeamScore"}]` |  |  |  |  |  |  |
| Winner score | entità |  | Event Statistics |  | How many fights one character has won, in the ranking of the ten best. | event-statistics/src/main/java/io/quarkus/sample/superheroes/statistics/listener/Ranking.java, event-statistics/src/main/java/io/quarkus/sample/superheroes/statistics/domain/Score.java | `[{"at": "event-statistics/src/main/java/io/quarkus/sample/superheroes/statistics/domain/Score.java:12", "has": "record Score"}]` |  |  |  |  |  |  |
| Statistics WebSockets | servizio o API |  | Event Statistics |  | The two WebSockets that send the statistics to whoever is connected. | event-statistics/src/main/java/io/quarkus/sample/superheroes/statistics/endpoint | `[{"at": "event-statistics/src/main/java/io/quarkus/sample/superheroes/statistics/endpoint/TeamStatsWebSocket.java:18", "has": "/stats/team"}, {"at": "event-statistics/src/main/java/io/quarkus/sample/superheroes/statistics/endpoint/TopWinnerWebSocket.java:16", "has": "/stats/winners"}]` |  |  |  |  |  | WS /stats/team, WS /stats/winners |
| Super Battle Stats | schermata |  | Event Statistics | Browser | The page with the top winners and the balance between heroes and villains. | event-statistics/src/main/resources/META-INF/resources/index.html | `[{"at": "event-statistics/src/main/resources/META-INF/resources/index.html:5", "has": "Super Battle Stats"}]` |  |  |  |  |  |  |
| Fights database | database |  | Quarkus Super Heroes | MongoDB | The MongoDB database of the fights. | rest-fights/src/main/resources/db, rest-fights/deploy/db-init | `[{"at": "rest-fights/src/main/resources/application.properties:17", "has": "quarkus.mongodb.database=fights"}]` |  |  |  |  |  |  |
| Fight | entità |  | Fights database | Fights database | A fight that took place: the winner, the loser, their teams, the date and the location. | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/Fight.java, store:fights/Fights | `[{"at": "rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/Fight.java:17", "has": "collection = \"Fights\""}]` |  |  |  |  |  |  |
| Heroes database | database |  | Quarkus Super Heroes | Postgres | The PostgreSQL database of the heroes. | rest-heroes/src/main/resources/import.sql, rest-heroes/deploy/db-init | `[{"at": "deploy/docker-compose/java25.yml:105", "has": "heroes_database"}]` |  |  |  |  |  |  |
| Hero | entità |  | Heroes database | Heroes database | A hero: name, other name, level, picture and powers. | rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/Hero.java, store:heroes_database/Hero | `[{"at": "rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/Hero.java:17", "has": "class Hero"}]` |  |  |  |  |  |  |
| Villains database | database |  | Quarkus Super Heroes | Postgres | The PostgreSQL database of the villains. | rest-villains/src/main/resources/import.sql, rest-villains/deploy/db-init | `[{"at": "deploy/docker-compose/java25.yml:93", "has": "villains_database"}]` |  |  |  |  |  |  |
| Villain | entità |  | Villains database | Villains database | A villain: name, other name, level, picture and powers. | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/Villain.java, store:villains_database/Villain | `[{"at": "rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/Villain.java:20", "has": "class Villain"}]` |  |  |  |  |  |  |
| Locations database | database |  | Quarkus Super Heroes | MariaDB | The MariaDB database of the locations. | grpc-locations/src/main/resources/import.sql, grpc-locations/deploy/db-init | `[{"at": "deploy/docker-compose/java25.yml:117", "has": "locations_database"}]` |  |  |  |  |  |  |
| Location | entità |  | Locations database | Locations database | A place where a fight can happen: name, description, picture and type. | grpc-locations/src/main/kotlin/io/quarkus/sample/superheroes/location/Location.kt, grpc-locations/src/main/kotlin/io/quarkus/sample/superheroes/location/LocationType.kt, store:locations_database/locations | `[{"at": "grpc-locations/src/main/kotlin/io/quarkus/sample/superheroes/location/Location.kt:15", "has": "name = \"locations\""}]` |  |  |  |  |  |  |
| Fights topic | coda |  | Quarkus Super Heroes | Apache Kafka | The Kafka topic of the fight events. | rest-fights/src/main/avro, event-statistics/src/main/avro | `[{"at": "rest-fights/src/main/resources/application.properties:83", "has": "topic=fights"}, {"at": "event-statistics/src/main/resources/application.properties:12", "has": "topic=fights"}]` |  |  |  |  |  |  |
| Fight event | entità |  | Fights topic | Fights topic | The Avro message of a fight: winner, loser, levels, pictures, teams and date, without location and powers. | rest-fights/src/main/avro/fight.avsc, store:kafka/fights | `[{"at": "rest-fights/src/main/avro/fight.avsc:5", "has": "\"Fight\""}]` |  |  |  |  |  |  |
| Documentation site | applicazione |  | Quarkus Super Heroes | Browser, Github Pages | The static site of the documentation, generated with Roq. | docs | `[{"at": "docs/pom.xml:36", "has": "quarkus-roq"}]` |  |  |  |  |  |  |
| Home | schermata |  | Documentation site | Browser | The first page of the documentation. | docs/src/main/resources/content/index.md | `[{"at": "docs/src/main/resources/data/menu.yml:2", "has": "Home"}]` |  |  |  |  |  |  |
| Service pages | schermata |  | Documentation site | Browser | One page for each service of the system. | docs/src/main/resources/content/rest-heroes.md, docs/src/main/resources/content/rest-villains.md, docs/src/main/resources/content/rest-fights.md, docs/src/main/resources/content/rest-narration.md, docs/src/main/resources/content/grpc-locations.md, docs/src/main/resources/content/event-statistics.md, docs/src/main/resources/content/ui-super-heroes.md | `[{"at": "docs/src/main/resources/data/menu.yml:5", "has": "Hero REST API"}]` |  |  |  |  |  |  |
| Running and deploying pages | schermata |  | Documentation site | Browser | The pages on running locally, deploying to Kubernetes and the automation. | docs/src/main/resources/content/running-locally.md, docs/src/main/resources/content/deploying.md, docs/src/main/resources/content/automation.md | `[{"at": "docs/src/main/resources/data/menu.yml:26", "has": "Running Locally"}]` |  |  |  |  |  |  |
| Monitoring | altro |  | Quarkus Super Heroes | Grafana LGTM | The configuration of the monitoring stack for Docker Compose and Kubernetes. | monitoring | `[{"at": "monitoring/docker-compose/monitoring.yml:3", "has": "otel-lgtm"}]` |  |  |  |  |  |  |
| Quarkus Micrometer OpenTelemetry | schermata |  | Monitoring | Browser | The Grafana dashboard of the services. | monitoring/dashboards | `[{"at": "monitoring/dashboards/grafana-dashboard-quarkus-micrometer-opentelemetry.json:4012", "has": "Quarkus Micrometer OpenTelemetry"}]` |  |  |  |  |  |  |
| Load tests | altro |  | Quarkus Super Heroes |  | The JMeter and Hyperfoil load tests of the REST services. | scripts/jmeter, rest-fights/hyperfoil, rest-heroes/hyperfoil, rest-villains/hyperfoil | `[{"at": "scripts/jmeter/pom.xml:16", "has": "jmeter-maven-plugin"}]` |  |  |  |  |  |  |
| JMeter fight test | funzionalità |  | Load tests |  | The JMeter plan that asks for random fighters and performs a fight. | scripts/jmeter | `[{"at": "scripts/jmeter/src/test/jmeter/fight.jmx:354", "has": "/api/fights"}]` |  |  |  |  |  |  |
| Hyperfoil fight benchmarks | funzionalità |  | Load tests |  | The five benchmarks of the fight service. | rest-fights/hyperfoil | `[{"at": "rest-fights/hyperfoil/perform-fight.hf.yml:18", "has": "perform-fight"}]` |  |  |  |  |  |  |
| Hyperfoil hero and villain benchmarks | funzionalità |  | Load tests |  | The benchmarks of the list and of the random item of heroes and villains. | rest-heroes/hyperfoil, rest-villains/hyperfoil | `[{"at": "rest-heroes/hyperfoil/get-all-heroes.hf.yml:12", "has": "get-all-heroes"}]` |  |  |  |  |  |  |
| Deployment | altro |  | Quarkus Super Heroes |  | The generated ways to run the whole system and the scripts that generate them. | deploy, scripts | `[{"at": "deploy/docker-compose/java25.yml:2", "has": "AUTOMATICALLY GENERATED"}]` |  |  |  |  |  |  |
| Docker Compose files | altro |  | Deployment |  | The files that start the whole system, with JVM or native images, and the monitoring. | deploy/docker-compose, deploy/db-init | `[{"at": "deploy/docker-compose/java25.yml:6", "has": "services:"}]` |  |  |  |  |  |  |
| Kubernetes descriptors | altro |  | Deployment |  | The descriptors of the whole system for Kubernetes, Minikube, OpenShift and Knative. | deploy/k8s | `[{"at": "scripts/generate-k8s-helm-resources.sh:9", "has": "DEPLOYMENT_TYPES"}]` |  |  |  |  |  |  |
| Helm charts | altro |  | Deployment |  | The umbrella charts of the whole system and the monitoring charts. | deploy/helm | `[{"at": "scripts/generate-k8s-helm-resources.sh:299", "has": "create_umbrella_charts"}]` |  |  |  |  |  |  |
| Resource generators | funzionalità |  | Deployment |  | The scripts that build each service and write the Compose, Kubernetes and Helm files. | scripts/generate-docker-compose-resources.sh, scripts/generate-k8s-helm-resources.sh | `[{"at": "scripts/generate-docker-compose-resources.sh:3", "has": "Create the deploy/docker-compose files"}]` |  |  |  |  |  |  |
| Start watcher | funzionalità |  | Deployment |  | The script that waits until every service answers its readiness check. | scripts/watch-services.sh | `[{"at": "scripts/watch-services.sh:19", "has": "reports when all services are up"}]` |  |  |  |  |  |  |
| Quarkus main build | funzionalità |  | Deployment |  | The script that builds the seven services against the snapshot of Quarkus. | scripts/build-against-quarkus-main.sh | `[{"at": "scripts/build-against-quarkus-main.sh:14", "has": "999-SNAPSHOT"}]` |  |  |  |  |  |  |
| Workflows | altro |  | Quarkus Super Heroes | Github Actions | The automation of the repository. | .github | `[{"at": ".github/workflows/simple-build-test.yml:1", "has": "Basic build and test"}]` |  |  |  |  |  |  |
| Basic build and test | altro |  | Workflows |  | The workflow that builds and tests every service, on the JVM and native, also as containers. | .github/workflows/simple-build-test.yml | `[{"at": ".github/workflows/simple-build-test.yml:1", "has": "Basic build and test"}]` |  |  |  |  |  |  |
| Build and Push Container images | lavoro a orario |  | Workflows |  | The daily workflow that builds and publishes the images of the changed services. | .github/workflows/build-push-container-images.yml, .github/calculateModules.java, .github/actions, .github/workflows/scripts | `[{"at": ".github/workflows/build-push-container-images.yml:12", "has": "cron"}]` |  |  |  |  |  |  |
| Create deploy resources | altro |  | Workflows |  | The workflow that regenerates the deployment files and opens the pull request with them. | .github/workflows/create-deploy-resources.yml | `[{"at": ".github/workflows/create-deploy-resources.yml:1", "has": "Create deploy resources"}]` |  |  |  |  |  |  |
| Deploy documentation site | altro |  | Workflows |  | The workflow that generates and publishes the documentation. | .github/workflows/deploy-docs-site.yml | `[{"at": ".github/workflows/deploy-docs-site.yml:1", "has": "Deploy documentation site"}]` |  |  |  |  |  |  |
| Sonar scan | altro |  | Workflows |  | The workflow that sends the analysis and the coverage of each service. | .github/workflows/sonar-scan.yml | `[{"at": ".github/workflows/sonar-scan.yml:1", "has": "Sonar scan"}]` |  |  |  |  |  |  |
| Azure Static Web Apps CI/CD | altro |  | Workflows |  | The workflow of the static hosting on Azure, started only by hand. | .github/workflows/azure-static-web-apps-orange-rock-0d20a680f.yml | `[{"at": ".github/workflows/azure-static-web-apps-orange-rock-0d20a680f.yml:1", "has": "Azure Static Web Apps CI/CD"}]` |  |  |  |  |  |  |
| Quarkus ecosystem CI | altro |  | Workflows |  | The workflow that builds the services against a snapshot of Quarkus. | .github/workflows/quarkus-snapshot.yaml, .github/quarkus-ecosystem-test | `[{"at": ".github/workflows/quarkus-snapshot.yaml:1", "has": "Quarkus ecosystem CI"}]` |  |  |  |  |  |  |
| Dependabot auto-merge | altro |  | Workflows |  | The workflow on the pull requests of Dependabot. | .github/workflows/dependabot-automerge.yml, .github/dependabot.yml | `[{"at": ".github/workflows/dependabot-automerge.yml:1", "has": "Dependabot auto-merge"}]` |  |  |  |  |  |  |
| Artifacts cleanup | altro |  | Workflows |  | The workflow that deletes the artifacts of another run. | .github/workflows/delete-artifacts.yml | `[{"at": ".github/workflows/delete-artifacts.yml:1", "has": "Delete Calling job's artifacts"}]` |  |  |  |  |  |  |

## 4. Flows

### Front-end configuration loading

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Welcome to Super Heroes Fight!, Front-end configuration, Fight API client, cdnjs, Font Awesome |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Welcome to Super Heroes Fight! | the page is opened |

**Effects**

| node | what |
| --- | --- |
| Fight API client | every call goes to the configured fight service |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Welcome to Super Heroes Fight! | Front-end configuration | request for the configuration script | chiama | ui-super-heroes/src/main/webui/public/index.html:20 | env.js |
| 2 | Front-end configuration | Fight API client | base address of the fight service | trasferisce | ui-super-heroes/src/main/webui/src/app/shared/api/fight-service.js:11 | APP_CONFIG?.API_BASE_URL |
| 3 | Welcome to Super Heroes Fight! | cdnjs | request for the PatternFly styles | chiama | ui-super-heroes/src/main/webui/public/index.html:10 | patternfly |
| 4 | Welcome to Super Heroes Fight! | Font Awesome | request for the icon kit | chiama | ui-super-heroes/src/main/webui/public/index.html:14 | kit.fontawesome.com |

### Random fighters selection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Player, Welcome to Super Heroes Fight!, Fight API client, Random selection API, Fight logic, Downstream clients, Heroes API, Hero, Villains API, Villain, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Welcome to Super Heroes Fight! | NEW FIGHTERS |
| avvio di un processo | Welcome to Super Heroes Fight! | the page is opened |

**Effects**

| node | what |
| --- | --- |
| Welcome to Super Heroes Fight! | the two fighters are shown and the previous fight is cleared |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Player | Welcome to Super Heroes Fight! | request for new fighters | attiva | ui-super-heroes/src/main/webui/src/app/fight/Fight.js:116 | onClick={newFighters} |
| 2 | Welcome to Super Heroes Fight! | Fight API client | request for random fighters | chiama | ui-super-heroes/src/main/webui/src/app/fight/Fight.js:17 | getRandomFighters() |
| 3 | Fight API client | Random selection API | request for random fighters | chiama | ui-super-heroes/src/main/webui/src/app/shared/api/fight-service.js:90 | /api/fights/randomfighters |
| 4 | Random selection API | Fight logic | request for random fighters | chiama | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/FightResource.java:54 | findRandomFighters() |
| 5 | Fight logic | Downstream clients | request for a random hero | chiama | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/service/FightService.java:143 | heroClient.findRandomHero() |
| 6 | Fight logic | Downstream clients | request for a random villain | chiama | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/service/FightService.java:151 | villainClient.findRandomVillain() |
| 7 | Downstream clients | Heroes API | request for a random hero | chiama | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/client/HeroRestClient.java:31 | /random |
| 8 | Hero | Heroes API | a random hero | legge | rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/repository/HeroRepository.java:25 | findAll().page(randomHero, 1) |
| 9 | Downstream clients | Villains API | request for a random villain | chiama | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/client/VillainClient.java:53 | path("random") |
| 10 | Villain | Villains API | a random villain | legge | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/service/VillainService.java:71 | Villain.findRandom() |
| 11 | Heroes API | Downstream clients | the random hero | trasferisce | rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/rest/HeroResource.java:39 | Response.ok(this.heroMapper.toApiModel(h)) |
| 12 | Villains API | Downstream clients | the random villain | trasferisce | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/rest/VillainResource.java:37 | Response.ok(this.villainMapper.toApiModel(v)) |
| 13 | Downstream clients | Fight logic | the random hero | trasferisce | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/client/HeroClient.java:41 | heroClient.findRandomHero() |
| 14 | Downstream clients | Fight logic | the random villain | trasferisce | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/client/VillainClient.java:59 | .get(Villain.class) |
| 15 | Fight logic | Random selection API | the hero and the villain | trasferisce | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/service/FightService.java:126 | Fighters::new |
| 16 | Random selection API | Fight API client | the hero and the villain | trasferisce | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/FightResource.java:56 | this.mapper::toApiModel |
| 17 | Fight API client | Welcome to Super Heroes Fight! | the hero and the villain | trasferisce | ui-super-heroes/src/main/webui/src/app/fight/Fight.js:18 | setFighters(answer) |
| 18 | Welcome to Super Heroes Fight! | GitHub | request for the pictures of the fighters | chiama | ui-super-heroes/src/main/webui/src/app/fight/Fight.js:88 | fighters?.hero?.picture |

### Random location selection

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Player, Welcome to Super Heroes Fight!, Fight API client, Random selection API, Fight logic, Downstream clients, Locations gRPC API, Location, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Welcome to Super Heroes Fight! | NEW LOCATION |
| avvio di un processo | Welcome to Super Heroes Fight! | the page is opened |

**Effects**

| node | what |
| --- | --- |
| Welcome to Super Heroes Fight! | the location is shown and the previous fight is cleared |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Player | Welcome to Super Heroes Fight! | request for a new location | attiva | ui-super-heroes/src/main/webui/src/app/fight/Fight.js:119 | onClick={newLocation} |
| 2 | Welcome to Super Heroes Fight! | Fight API client | request for a random location | chiama | ui-super-heroes/src/main/webui/src/app/fight/Fight.js:40 | getRandomLocation() |
| 3 | Fight API client | Random selection API | request for a random location | chiama | ui-super-heroes/src/main/webui/src/app/shared/api/fight-service.js:71 | /api/fights/randomlocation |
| 4 | Random selection API | Fight logic | request for a random location | chiama | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/FightResource.java:61 | findRandomLocation() |
| 5 | Fight logic | Downstream clients | request for a random location | chiama | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/service/FightService.java:134 | locationClient.findRandomLocation() |
| 6 | Downstream clients | Locations gRPC API | request for a random location | chiama | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/client/LocationClient.java:46 | getRandomLocation( |
| 7 | Location | Locations gRPC API | a random location | legge | grpc-locations/src/main/kotlin/io/quarkus/sample/superheroes/location/repository/LocationRepository.kt:15 | findAll().page(randomLocation, 1) |
| 8 | Locations gRPC API | Downstream clients | the location | trasferisce | grpc-locations/src/main/kotlin/io/quarkus/sample/superheroes/location/grpc/LocationGrpcService.kt:73 | toGrpcLocation(location) |
| 9 | Downstream clients | Fight logic | the location | trasferisce | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/client/LocationClient.java:47 | locationMapper::fromGrpc |
| 10 | Fight logic | Random selection API | the location | trasferisce | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/service/FightService.java:134 | locationClient.findRandomLocation() |
| 11 | Random selection API | Fight API client | the location | trasferisce | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/FightResource.java:63 | this.mapper::toApiModel |
| 12 | Fight API client | Welcome to Super Heroes Fight! | the location | trasferisce | ui-super-heroes/src/main/webui/src/app/fight/Fight.js:41 | setLocation(answer) |
| 13 | Welcome to Super Heroes Fight! | GitHub | request for the picture of the location | chiama | ui-super-heroes/src/main/webui/src/app/fight/Fight.js:127 | location.picture |

### Fight between hero and villain

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Player, Welcome to Super Heroes Fight!, Recent fights, Fight API client, Fights API, Fight logic, Fight, Fight event, Apicurio Registry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Welcome to Super Heroes Fight! | FIGHT ! |
| rotta | Fights API | POST /api/fights |

**Effects**

| node | what |
| --- | --- |
| Fight | the fight is saved |
| Fight event | the fight event is published |
| Welcome to Super Heroes Fight! | the winner is shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Player | Welcome to Super Heroes Fight! | order to fight | attiva | ui-super-heroes/src/main/webui/src/app/fight/Fight.js:154 | onClick={fight} |
| 2 | Welcome to Super Heroes Fight! | Fight API client | the fighters and the location shown | chiama | ui-super-heroes/src/main/webui/src/app/fight/Fight.js:58 | startFight(fightToPerform) |
| 3 | Fight API client | Fights API | the fighters and the location | chiama | ui-super-heroes/src/main/webui/src/app/shared/api/fight-service.js:58 | /api/fights |
| 4 | Fights API | Fight logic | the fight request | chiama | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/FightResource.java:81 | performFight( |
| 5 | Fight logic | Fight | the fight with its winner and its date | scrive | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/service/FightService.java:302 | Fight.persist(fight) |
| 6 | Fight logic | Fight event | the fight as an Avro message | scrive | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/service/FightService.java:305 | sendAndForget |
| 7 | Fight logic | Apicurio Registry | the schema of the fight event | scrive | rest-fights/src/main/resources/application.properties:84 | auto-register=true |
| 8 | Fight logic | Fights API | the persisted fight with its winner | trasferisce | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/service/FightService.java:306 | replaceWith(fight) |
| 9 | Fights API | Fight API client | the fight with its winner | trasferisce | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/FightResource.java:82 | this.mapper::toApiModel |
| 10 | Fight API client | Welcome to Super Heroes Fight! | the fight with its winner | trasferisce | ui-super-heroes/src/main/webui/src/app/fight/Fight.js:59 | setFightResult(response) |
| 11 | Welcome to Super Heroes Fight! | Recent fights | order to reload the list | attiva | ui-super-heroes/src/main/webui/src/app/fight/Fight.js:60 | onFight() |

### Recent fights browsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Player, Recent fights, Fight API client, Fights API, Fight logic, Fight |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Recent fights | Previous and Next |
| avvio di un processo | Recent fights | the page is opened |
| rotta | Fights API | GET /api/fights |

**Effects**

| node | what |
| --- | --- |
| Recent fights | the table shows the fights of the page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Player | Recent fights | request for another page | attiva | ui-super-heroes/src/main/webui/src/app/App.js:59 | setPage((p) => p + 1) |
| 2 | Recent fights | Fight API client | page number and size | chiama | ui-super-heroes/src/main/webui/src/app/App.js:13 | getFights({page: nextPage, size: PAGE_SIZE}) |
| 3 | Fight API client | Fights API | page number and size | chiama | ui-super-heroes/src/main/webui/src/app/shared/api/fight-service.js:41 | /api/fights |
| 4 | Fights API | Fight logic | page number and size | chiama | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/FightResource.java:47 | findFights(safePage, safeSize) |
| 5 | Fight | Fight logic | one page of the fights, newest first | legge | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/service/FightService.java:99 | Sort.by("fightDate").descending() |
| 6 | Fight logic | Fights API | the page of fights | trasferisce | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/service/FightService.java:101 | .list() |
| 7 | Fights API | Fight API client | the fights of the page | trasferisce | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/FightResource.java:49 | this.mapper::toApiModels |
| 8 | Fight API client | Recent fights | the fights of the page | trasferisce | ui-super-heroes/src/main/webui/src/app/App.js:14 | setFights( |

### Fight lookup

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Fights API, Fight logic, Fight |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Fights API | GET /api/fights/{id} |

**Effects**

| node | what |
| --- | --- |
| Fights API | the fight, or not found |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Fights API | Fight logic | the id of the fight | chiama | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/FightResource.java:68 | findFightById(id) |
| 2 | Fight | Fight logic | the fight with that id | legge | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/service/FightService.java:107 | Fight.findById |
| 3 | Fight logic | Fights API | the fight, or empty when not found | trasferisce | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/FightResource.java:71 | Response.ok(this.mapper.toApiModel(f)) |

### Fight narration

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Player, Welcome to Super Heroes Fight!, Fight API client, Fight narration API, Fight logic, Downstream clients, Narration API, Narration writer, OpenAI |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Welcome to Super Heroes Fight! | NARRATE THE FIGHT |
| rotta | Fight narration API | POST /api/fights/narrate |

**Effects**

| node | what |
| --- | --- |
| Welcome to Super Heroes Fight! | the narration is shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Player | Welcome to Super Heroes Fight! | request for the narration | attiva | ui-super-heroes/src/main/webui/src/app/fight/Fight.js:162 | onClick={narrate} |
| 2 | Welcome to Super Heroes Fight! | Fight API client | the result of the fight | chiama | ui-super-heroes/src/main/webui/src/app/fight/Fight.js:26 | narrateFight(fightResult) |
| 3 | Fight API client | Fight narration API | the result of the fight | chiama | ui-super-heroes/src/main/webui/src/app/shared/api/fight-service.js:114 | /api/fights/narrate |
| 4 | Fight narration API | Fight logic | the fight to narrate | chiama | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/FightResource.java:87 | narrateFight( |
| 5 | Fight logic | Downstream clients | the fight to narrate | chiama | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/service/FightService.java:285 | narrationClient.narrate(fight) |
| 6 | Downstream clients | Narration API | the fight to narrate | chiama | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/client/NarrationClient.java:24 | /api/narration |
| 7 | Narration API | Narration writer | the fight to narrate | chiama | rest-narration/src/main/java/io/quarkus/sample/superheroes/narration/rest/NarrationResource.java:26 | narrationService.narrate(domainFight) |
| 8 | Narration writer | OpenAI | the prompt with the fight, where the integration is on | chiama | rest-narration/src/main/java/io/quarkus/sample/superheroes/narration/service/NarrationService.java:28 | @UserMessage |
| 9 | OpenAI | Narration writer | the generated narration text | trasferisce | rest-narration/src/main/java/io/quarkus/sample/superheroes/narration/service/NarrationService.java:68 | String narrate( |
| 10 | Narration writer | Narration API | the narration | trasferisce | rest-narration/src/main/java/io/quarkus/sample/superheroes/narration/rest/NarrationResource.java:26 | narrationService.narrate(domainFight) |
| 11 | Narration API | Downstream clients | the narration | trasferisce | rest-narration/src/main/java/io/quarkus/sample/superheroes/narration/rest/NarrationResource.java:29 | return narration |
| 12 | Downstream clients | Fight logic | the narration | trasferisce | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/service/FightService.java:285 | narrationClient.narrate(fight) |
| 13 | Fight logic | Fight narration API | the narration | trasferisce | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/FightResource.java:87 | service.narrateFight( |
| 14 | Fight narration API | Fight API client | the narration | trasferisce | ui-super-heroes/src/main/webui/src/app/shared/api/fight-service.js:123 | return response.data |
| 15 | Fight API client | Welcome to Super Heroes Fight! | the narration | trasferisce | ui-super-heroes/src/main/webui/src/app/fight/Fight.js:26 | setNarration(answer) |

### Narration image creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Player, Welcome to Super Heroes Fight!, Fight API client, Fight narration API, Fight logic, Downstream clients, Narration API, Narration illustrator, OpenAI |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Welcome to Super Heroes Fight! | GENERATE NARRATION IMAGE |
| rotta | Fight narration API | POST /api/fights/narrate/image |

**Effects**

| node | what |
| --- | --- |
| Welcome to Super Heroes Fight! | the image is shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Player | Welcome to Super Heroes Fight! | request for the image | attiva | ui-super-heroes/src/main/webui/src/app/fight/Fight.js:167 | onClick={createImage} |
| 2 | Welcome to Super Heroes Fight! | Fight API client | the narration and the pictures of winner and loser | chiama | ui-super-heroes/src/main/webui/src/app/fight/Fight.js:32 | generateImage(narration |
| 3 | Fight API client | Fight narration API | the narration and the pictures of winner and loser | chiama | ui-super-heroes/src/main/webui/src/app/shared/api/fight-service.js:141 | /api/fights/narrate/image |
| 4 | Fight narration API | Fight logic | the image request | chiama | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/FightResource.java:92 | generateImageFromNarration( |
| 5 | Fight logic | Downstream clients | the image request | chiama | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/service/FightService.java:296 | narrationClient.generateImageFromNarration( |
| 6 | Downstream clients | Narration API | the image request | chiama | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/client/NarrationClient.java:40 | /image |
| 7 | Narration API | Narration illustrator | the image request | chiama | rest-narration/src/main/java/io/quarkus/sample/superheroes/narration/rest/NarrationResource.java:35 | generateImageForNarration(domainRequest) |
| 8 | Narration illustrator | OpenAI | the prompt with the narration and the two picture addresses, where the integration is on | chiama | rest-narration/src/main/java/io/quarkus/sample/superheroes/narration/service/ImageGenerationService.java:45 | generateImage(request) |
| 9 | OpenAI | Narration illustrator | the generated image address or data | trasferisce | rest-narration/src/main/java/io/quarkus/sample/superheroes/narration/service/ImageGenerationService.java:45 | generateImage(request) |
| 10 | Narration illustrator | Narration API | the fight image | trasferisce | rest-narration/src/main/java/io/quarkus/sample/superheroes/narration/service/ImageGenerationService.java:50 | new FightImage(imageUrl) |
| 11 | Narration API | Downstream clients | the address or the data of the image | trasferisce | rest-narration/src/main/java/io/quarkus/sample/superheroes/narration/rest/NarrationResource.java:38 | toApiFightImage(image) |
| 12 | Downstream clients | Fight logic | the fight image | trasferisce | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/service/FightService.java:296 | narrationClient.generateImageFromNarration( |
| 13 | Fight logic | Fight narration API | the fight image | trasferisce | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/FightResource.java:94 | this.mapper::toApiModel |
| 14 | Fight narration API | Fight API client | the image | trasferisce | ui-super-heroes/src/main/webui/src/app/shared/api/fight-service.js:150 | return response.data |
| 15 | Fight API client | Welcome to Super Heroes Fight! | the image | trasferisce | ui-super-heroes/src/main/webui/src/app/fight/Fight.js:33 | setGeneratedImage(answer) |

### Live team score

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Fight event, Fight events consumer, Team score, Statistics WebSockets, Super Battle Stats, Apicurio Registry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Fight events consumer | a message on the topic fights |

**Effects**

| node | what |
| --- | --- |
| Super Battle Stats | the balance of the two teams is updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Fight event | Fight events consumer | each fight event from the beginning of the topic | legge | event-statistics/src/main/java/io/quarkus/sample/superheroes/statistics/listener/SuperStats.java:59 | @Incoming(FIGHTS_CHANNEL_NAME) |
| 2 | Apicurio Registry | Fight events consumer | the schema of the fight event | legge | deploy/docker-compose/java25.yml:238 | APICURIO_REGISTRY_URL |
| 3 | Fight events consumer | Team score | the team that won | scrive | event-statistics/src/main/java/io/quarkus/sample/superheroes/statistics/listener/SuperStats.java:84 | this.stats.add(fight) |
| 4 | Fight events consumer | Statistics WebSockets | the team score | trasferisce | event-statistics/src/main/java/io/quarkus/sample/superheroes/statistics/listener/SuperStats.java:86 | teamStatsEmitter::send |
| 5 | Super Battle Stats | Statistics WebSockets | connection to the team scores | chiama | event-statistics/src/main/resources/META-INF/resources/index.html:89 | /stats/team |
| 6 | Statistics WebSockets | Super Battle Stats | the team score | trasferisce | event-statistics/src/main/java/io/quarkus/sample/superheroes/statistics/endpoint/EventStatsWebSocket.java:32 | ofMulti(getStream()) |

### Live top winners ranking

| field | value |
| --- | --- |
| area | funzioni principali |
| types | operativo |
| nodes | Fight event, Fight events consumer, Winner score, Statistics WebSockets, Super Battle Stats |

**Entries**

| kind | node | what |
| --- | --- | --- |
| messaggio | Fight events consumer | a message on the topic fights |

**Effects**

| node | what |
| --- | --- |
| Super Battle Stats | the list of the top winners is updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Fight event | Fight events consumer | each fight event | legge | event-statistics/src/main/java/io/quarkus/sample/superheroes/statistics/listener/SuperStats.java:59 | @Incoming(FIGHTS_CHANNEL_NAME) |
| 2 | Fight events consumer | Winner score | the new count of the winner | scrive | event-statistics/src/main/java/io/quarkus/sample/superheroes/statistics/listener/SuperStats.java:110 | topWinners::onNewScore |
| 3 | Fight events consumer | Statistics WebSockets | the ranking of the winners | trasferisce | event-statistics/src/main/java/io/quarkus/sample/superheroes/statistics/listener/SuperStats.java:60 | @Outgoing(TOP_WINNERS_CHANNEL_NAME) |
| 4 | Super Battle Stats | Statistics WebSockets | connection to the ranking | chiama | event-statistics/src/main/resources/META-INF/resources/index.html:84 | /stats/winners |
| 5 | Statistics WebSockets | Super Battle Stats | the ranking of the winners | trasferisce | event-statistics/src/main/java/io/quarkus/sample/superheroes/statistics/endpoint/TopWinnerWebSocket.java:26 | getWinners() |

### Hero search

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Browser, Heroes List, Heroes API, Hero, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Heroes List | Filter Heroes |
| rotta | Heroes List | GET / |

**Effects**

| node | what |
| --- | --- |
| Heroes List | the table shows the heroes found |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Heroes List | the name to filter by | chiama | rest-heroes/src/main/resources/templates/UIResource/index.html:34 | /?name_filter= |
| 2 | Heroes List | Heroes API | the name to filter by | chiama | rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/rest/UIResource.java:37 | heroService::findAllHeroesHavingName |
| 3 | Hero | Heroes API | the heroes whose name holds the text | legge | rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/repository/HeroRepository.java:30 | LOWER(name) LIKE |
| 4 | Heroes API | Heroes List | the rendered list of heroes | trasferisce | rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/rest/UIResource.java:39 | Templates::index |
| 5 | Heroes List | GitHub | request for the pictures of the heroes | chiama | rest-heroes/src/main/resources/templates/UIResource/index.html:119 | {hero.picture} |

### Hero lookup

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Heroes API, Hero |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Heroes API | GET /api/heroes |
| rotta | Heroes API | GET /api/heroes/{id} |

**Effects**

| node | what |
| --- | --- |
| Heroes API | the heroes asked for |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Hero | Heroes API | every hero | legge | rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/service/HeroService.java:44 | heroRepository.listAll() |
| 2 | Hero | Heroes API | the hero with that id | legge | rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/service/HeroService.java:56 | heroRepository.findById(id) |

### Hero creation

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Heroes API, Hero |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Heroes API | POST /api/heroes |

**Effects**

| node | what |
| --- | --- |
| Hero | the hero is saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Heroes API | Hero | the new hero | scrive | rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/service/HeroService.java:69 | heroRepository.persist(hero) |

### Hero update

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Heroes API, Hero |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Heroes API | PUT /api/heroes/{id} |
| rotta | Heroes API | PATCH /api/heroes/{id} |

**Effects**

| node | what |
| --- | --- |
| Hero | the hero is changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Heroes API | Hero | every field of the hero | scrive | rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/service/HeroService.java:78 | mapFullUpdate(hero, h) |
| 2 | Heroes API | Hero | the given fields of the hero | scrive | rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/service/HeroService.java:89 | mapPartialUpdate(hero, h) |

### Hero list replacement

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Heroes API, Hero |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Heroes API | PUT /api/heroes |

**Effects**

| node | what |
| --- | --- |
| Hero | the given heroes replace the old ones |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Heroes API | Hero | removal of every hero | scrive | rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/service/HeroService.java:99 | deleteAllHeroes() |
| 2 | Heroes API | Hero | the new heroes | scrive | rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/service/HeroService.java:100 | heroRepository.persist(heroes) |

### Hero removal

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Heroes API, Hero |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Heroes API | DELETE /api/heroes/{id} |
| rotta | Heroes API | DELETE /api/heroes |

**Effects**

| node | what |
| --- | --- |
| Hero | the hero, or every hero, is removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Heroes API | Hero | removal of the hero with that id | scrive | rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/service/HeroService.java:135 | heroRepository.deleteById(id) |

### Villain search

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Browser, Villains List, Villains API, Villain, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Villains List | Filter Villains |
| rotta | Villains List | GET / |

**Effects**

| node | what |
| --- | --- |
| Villains List | the table shows the villains found |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Villains List | the name to filter by | chiama | rest-villains/src/main/resources/templates/UIResource/index.html:34 | /?name_filter= |
| 2 | Villains List | Villains API | the name to filter by | chiama | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/rest/UIResource.java:36 | service::findAllVillainsHavingName |
| 3 | Villain | Villains API | the villains whose name holds the text | legge | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/service/VillainService.java:56 | listAllWhereNameLike(name) |
| 4 | Villains API | Villains List | the rendered list of villains | trasferisce | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/rest/UIResource.java:39 | Templates.index(villains) |
| 5 | Villains List | GitHub | request for the pictures of the villains | chiama | rest-villains/src/main/resources/templates/UIResource/index.html:119 | {villain.picture} |

### Villain lookup

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Villains API, Villain |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Villains API | GET /api/villains |
| rotta | Villains API | GET /api/villains/{id} |

**Effects**

| node | what |
| --- | --- |
| Villains API | the villains asked for |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Villain | Villains API | every villain | legge | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/service/VillainService.java:48 | listAll() |
| 2 | Villain | Villains API | the villain with that id | legge | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/service/VillainService.java:64 | Villain.findByIdOptional(id) |

### Villain creation

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Villains API, Villain |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Villains API | POST /api/villains |

**Effects**

| node | what |
| --- | --- |
| Villain | the villain is saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Villains API | Villain | the new villain, with its level multiplied by the configured factor | scrive | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/service/VillainService.java:78 | Villain.persist(villain) |

### Villain update

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Villains API, Villain |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Villains API | PUT /api/villains/{id} |
| rotta | Villains API | PATCH /api/villains/{id} |

**Effects**

| node | what |
| --- | --- |
| Villain | the villain is changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Villains API | Villain | every field of the villain | scrive | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/service/VillainService.java:89 | mapFullUpdate(villain, v) |
| 2 | Villains API | Villain | the given fields of the villain | scrive | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/service/VillainService.java:100 | mapPartialUpdate(villain, v) |

### Villain list replacement

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Villains API, Villain |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Villains API | PUT /api/villains |

**Effects**

| node | what |
| --- | --- |
| Villain | the given villains replace the old ones |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Villains API | Villain | removal of every villain | scrive | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/service/VillainService.java:109 | deleteAllVillains() |
| 2 | Villains API | Villain | the new villains | scrive | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/service/VillainService.java:110 | Villain.persist(villains) |

### Villain removal

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Villains API, Villain |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Villains API | DELETE /api/villains/{id} |
| rotta | Villains API | DELETE /api/villains |

**Effects**

| node | what |
| --- | --- |
| Villain | the villain, or every villain, is removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Villains API | Villain | removal of the villain with that id | scrive | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/service/VillainService.java:141 | Villain.deleteById(id) |

### Location lookup

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Locations gRPC API, Location |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Locations gRPC API | GetAllLocations |
| rotta | Locations gRPC API | GetLocationByName |

**Effects**

| node | what |
| --- | --- |
| Locations gRPC API | the locations asked for |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Location | Locations gRPC API | every location | legge | grpc-locations/src/main/kotlin/io/quarkus/sample/superheroes/location/service/LocationService.kt:16 | locationRepository.listAll() |
| 2 | Location | Locations gRPC API | the location with that name | legge | grpc-locations/src/main/kotlin/io/quarkus/sample/superheroes/location/service/LocationService.kt:21 | locationRepository.findByName(name) |

### Location list replacement

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Locations gRPC API, Location |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Locations gRPC API | ReplaceAllLocations |

**Effects**

| node | what |
| --- | --- |
| Location | the given locations replace the old ones |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Locations gRPC API | Location | removal of every location | scrive | grpc-locations/src/main/kotlin/io/quarkus/sample/superheroes/location/service/LocationService.kt:33 | locationRepository.deleteAll() |
| 2 | Locations gRPC API | Location | the new locations | scrive | grpc-locations/src/main/kotlin/io/quarkus/sample/superheroes/location/service/LocationService.kt:36 | locationRepository.persist(locations) |

### Location removal

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Locations gRPC API, Location |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Locations gRPC API | DeleteAllLocations |

**Effects**

| node | what |
| --- | --- |
| Location | no location is left |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Locations gRPC API | Location | removal of every location | scrive | grpc-locations/src/main/kotlin/io/quarkus/sample/superheroes/location/service/LocationService.kt:27 | locationRepository.deleteAll() |

### Downstream services hello

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Fight hello checks, Fight logic, Downstream clients, Hero hello check, Villain hello check, Narration hello check, Locations gRPC API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Fight hello checks | GET /api/fights/hello/heroes, /villains, /narration and /locations |

**Effects**

| node | what |
| --- | --- |
| Fight hello checks | the hello of the service asked for, or the text that it could not be invoked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Fight hello checks | Fight logic | request for the hello of the heroes | chiama | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/HelloFightResource.java:25 | helloHeroes() |
| 2 | Fight hello checks | Fight logic | request for the hello of the villains | chiama | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/HelloFightResource.java:30 | helloVillains() |
| 3 | Fight hello checks | Fight logic | request for the hello of the narration | chiama | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/HelloFightResource.java:35 | helloNarration() |
| 4 | Fight hello checks | Fight logic | request for the hello of the locations | chiama | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/HelloFightResource.java:40 | helloLocations() |
| 5 | Fight logic | Downstream clients | request for a hello | chiama | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/service/FightService.java:160 | heroClient.helloHeroes() |
| 6 | Downstream clients | Hero hello check | request for a hello | chiama | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/client/HeroRestClient.java:39 | /hello |
| 7 | Downstream clients | Villain hello check | request for a hello | chiama | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/client/VillainClient.java:70 | path("hello") |
| 8 | Downstream clients | Narration hello check | request for a hello | chiama | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/client/NarrationClient.java:51 | /hello |
| 9 | Downstream clients | Locations gRPC API | request for a hello | chiama | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/client/LocationClient.java:56 | locationClient.hello( |
| 10 | Hero hello check | Downstream clients | the hello text of the heroes service | trasferisce | rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/rest/HelloHeroResource.java:13 | Hello Hero Resource |
| 11 | Villain hello check | Downstream clients | the hello text of the villains service | trasferisce | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/rest/HelloVillainResource.java:14 | Hello Villain Resource |
| 12 | Narration hello check | Downstream clients | the hello text of the narration service | trasferisce | rest-narration/src/main/java/io/quarkus/sample/superheroes/narration/rest/HelloNarrationResource.java:14 | Hello Narration Resource |
| 13 | Locations gRPC API | Downstream clients | the hello text of the locations service | trasferisce | grpc-locations/src/main/kotlin/io/quarkus/sample/superheroes/location/grpc/LocationGrpcService.kt:66 | Hello Location Service |
| 14 | Downstream clients | Fight logic | the hello text of the downstream service | trasferisce | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/service/FightService.java:161 | from the Heroes microservice |
| 15 | Fight logic | Fight hello checks | the hello text or fallback message | trasferisce | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/HelloFightResource.java:25 | helloHeroes() |

### Downstream failure fallback

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Random selection API, Fight narration API, Fight logic |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Random selection API | a request whose downstream service does not answer in time |
| rotta | Fight narration API | a request whose downstream service does not answer in time |

**Effects**

| node | what |
| --- | --- |
| Random selection API | the caller receives the configured fallback |
| Fight narration API | the caller receives the configured fallback |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Random selection API | Fight logic | request whose downstream call fails or is late | chiama | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/service/FightService.java:111 | fallbackRandomFighters |
| 2 | Fight logic | Random selection API | the configured fallback hero and villain | trasferisce | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/service/FightService.java:193 | createFallbackHero() |
| 3 | Fight logic | Random selection API | the configured fallback location | trasferisce | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/service/FightService.java:236 | createFallbackLocation |
| 4 | Fight narration API | Fight logic | request whose downstream call fails or is late | chiama | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/service/FightService.java:281 | fallbackNarrateFight |
| 5 | Fight logic | Fight narration API | the configured fallback narration | trasferisce | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/service/FightService.java:249 | fallbackNarration() |
| 6 | Fight logic | Fight narration API | the configured fallback image | trasferisce | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/service/FightService.java:257 | new FightImage( |

### Service liveness check

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Fight hello checks, Hero hello check, Villain hello check, Fight service, Hero service, Villain service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Fight service | the liveness route of the health extension |
| rotta | Hero service | the liveness route of the health extension |
| rotta | Villain service | the liveness route of the health extension |

**Effects**

| node | what |
| --- | --- |
| Fight service | the service is reported alive |
| Hero service | the service is reported alive |
| Villain service | the service is reported alive |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Fight service | Fight hello checks | request for the hello | chiama | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/health/PingFightResourceHealthCheck.java:21 | helloFightResource.hello() |
| 2 | Hero service | Hero hello check | request for the hello | chiama | rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/health/PingHeroResourceHealthCheck.java:22 | helloHeroResource.hello() |
| 3 | Villain service | Villain hello check | request for the hello | chiama | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/health/PingVillainResourceHealthCheck.java:21 | hello() |
| 4 | Fight hello checks | Fight service | the hello response for the liveness check | trasferisce | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/health/PingFightResourceHealthCheck.java:23 | Ping Fight REST Endpoint |
| 5 | Hero hello check | Hero service | the hello response for the liveness check | trasferisce | rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/health/PingHeroResourceHealthCheck.java:24 | Ping Hero REST Endpoint |
| 6 | Villain hello check | Villain service | the hello response for the liveness check | trasferisce | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/health/PingVillainResourceHealthCheck.java:23 | Ping Villain REST Endpoint |

### Telemetry collection

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Fight service, Hero service, Villain service, Narration service, Location service, Event Statistics, Grafana LGTM, Quarkus Micrometer OpenTelemetry, Operator |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Fight service | Fight service exports its telemetry while it runs |
| avvio di un processo | Villain service | Villain service exports its telemetry while it runs |
| avvio di un processo | Hero service | Hero service exports its telemetry while it runs |
| avvio di un processo | Narration service | Narration service exports its telemetry while it runs |
| avvio di un processo | Location service | Location service exports its telemetry while it runs |
| avvio di un processo | Event Statistics | Event Statistics exports its telemetry while it runs |

**Effects**

| node | what |
| --- | --- |
| Quarkus Micrometer OpenTelemetry | the dashboard shows the services |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Fight service | Grafana LGTM | metrics, logs and traces | trasferisce | deploy/docker-compose/java25.yml:70 | http://otel-lgtm:4318 |
| 2 | Villain service | Grafana LGTM | metrics, logs and traces | trasferisce | deploy/docker-compose/java25.yml:136 | http://otel-lgtm:4318 |
| 3 | Hero service | Grafana LGTM | metrics, logs and traces | trasferisce | deploy/docker-compose/java25.yml:164 | http://otel-lgtm:4318 |
| 4 | Narration service | Grafana LGTM | metrics, logs and traces | trasferisce | deploy/docker-compose/java25.yml:185 | http://otel-lgtm:4318 |
| 5 | Location service | Grafana LGTM | metrics, logs and traces | trasferisce | deploy/docker-compose/java25.yml:213 | http://otel-lgtm:4318 |
| 6 | Event Statistics | Grafana LGTM | metrics, logs and traces | trasferisce | deploy/docker-compose/java25.yml:239 | http://otel-lgtm:4318 |
| 7 | Quarkus Micrometer OpenTelemetry | Grafana LGTM | the dashboard file | legge | monitoring/docker-compose/monitoring.yml:13 | grafana-dashboard-quarkus-micrometer-opentelemetry.json |
| 8 | Grafana LGTM | Quarkus Micrometer OpenTelemetry | metrics, logs and traces shown in the dashboard | trasferisce | monitoring/docker-compose/monitoring.yml:7 | Grafana UI |
| 9 | Operator | Quarkus Micrometer OpenTelemetry | request for the dashboard | usa | monitoring/docker-compose/monitoring.yml:7 | Grafana UI |

### Start watch of the services

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Operator, Start watcher, Event Statistics, Villain service, Hero service, Fight service, Battle UI, Apicurio Registry, Narration service, Location service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Start watcher | scripts/watch-services.sh |

**Effects**

| node | what |
| --- | --- |
| Operator | is told that every service is up, or which is not |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Start watcher | interval and number of tries | attiva | scripts/watch-services.sh:104 | getopts |
| 2 | Start watcher | Event Statistics | readiness request | chiama | scripts/watch-services.sh:60 | 8085 |
| 3 | Start watcher | Villain service | readiness request | chiama | scripts/watch-services.sh:64 | 8084 |
| 4 | Start watcher | Hero service | readiness request | chiama | scripts/watch-services.sh:68 | 8083 |
| 5 | Start watcher | Fight service | readiness request | chiama | scripts/watch-services.sh:72 | 8082 |
| 6 | Start watcher | Battle UI | readiness request | chiama | scripts/watch-services.sh:76 | 8080 |
| 7 | Start watcher | Apicurio Registry | readiness request | chiama | scripts/watch-services.sh:80 | 8086 |
| 8 | Start watcher | Narration service | readiness request | chiama | scripts/watch-services.sh:84 | 8087 |
| 9 | Start watcher | Location service | readiness request | chiama | scripts/watch-services.sh:88 | 8089 |
| 10 | Start watcher | Operator | status of the services and their addresses | trasferisce | scripts/watch-services.sh:145 | All services are now up |

### Sample data loading

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Fight service, Fight, Hero service, Hero, Villain service, Villain, Location service, Location |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Fight service | start with quarkus.liquibase-mongodb.migrate-at-start |
| avvio di un processo | Hero service | start with the schema dropped and created |
| avvio di un processo | Villain service | start with the schema dropped and created |
| avvio di un processo | Location service | start with the schema dropped and created |

**Effects**

| node | what |
| --- | --- |
| Fight | the fights database holds three sample fights |
| Hero | the heroes database holds a hundred sample heroes |
| Villain | the villains database holds a hundred sample villains |
| Location | the locations database holds the sample locations |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Fight service | Fight | three sample fights | scrive | rest-fights/src/main/resources/db/changeLog.xml:11 | insertMany |
| 2 | Hero service | Hero | a hundred sample heroes | scrive | rest-heroes/src/main/resources/application.yml:108 | import.sql |
| 3 | Villain service | Villain | a hundred sample villains | scrive | rest-villains/src/main/resources/application.properties:36 | import.sql |
| 4 | Location service | Location | the sample locations | scrive | grpc-locations/src/main/resources/application.yml:100 | import.sql |

### Fighter copies in a fight

| field | value |
| --- | --- |
| area | funzioni principali |
| types | dati |
| nodes | Hero, Villain, Location, Fight, Fight event |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Fight | a fight is recorded with its fighters and location |

**Effects**

| node | what |
| --- | --- |
| Fight event | fighters and location live on inside the fight, and part of it in the event |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Hero | Fight | name, level, picture and powers of the hero | stessa informazione | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/service/FightService.java:354 | fightRequest.hero().name() |
| 2 | Villain | Fight | name, level, picture and powers of the villain | stessa informazione | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/service/FightService.java:358 | fightRequest.villain().name() |
| 3 | Location | Fight | name, description and picture of the location | stessa informazione | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/service/FightService.java:364 | fightRequest.location() |
| 4 | Fight | Fight event | date, winner, loser, levels, pictures and teams | stessa informazione | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/service/FightService.java:304 | fightMapper::toSchema |

### Fight event schema copies

| field | value |
| --- | --- |
| area | esercizio |
| types | dati |
| nodes | Fight logic, Fight events consumer, Fight event |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Fight event | the schema is changed in one of the two files |

**Effects**

| node | what |
| --- | --- |
| Fight logic | the producer generates its class from rest-fights/src/main/avro/fight.avsc |
| Fight events consumer | the consumer generates its class from event-statistics/src/main/avro/fight.avsc |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Fight event | Fight logic | the Avro schema of the fight event | stessa informazione | rest-fights/src/main/avro/fight.avsc:5 | "Fight" |
| 2 | Fight event | Fight events consumer | the Avro schema of the fight event | stessa informazione | event-statistics/src/main/avro/fight.avsc:5 | "Fight" |

### Service contract verification

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Downstream clients, Fight API client, Heroes API, Villains API, Narration API, Locations gRPC API, Fights API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Heroes API | the contract verification tests of rest-heroes |
| comando | Villains API | the contract verification tests of rest-villains |
| comando | Narration API | the contract verification tests of rest-narration |
| comando | Locations gRPC API | the contract verification tests of grpc-locations |
| comando | Fights API | the contract verification tests of rest-fights |

**Effects**

| node | what |
| --- | --- |
| Heroes API | verified against the pact files kept in rest-heroes tests |
| Villains API | verified against the pact files kept in rest-villains tests |
| Narration API | verified against the pact files kept in rest-narration tests |
| Locations gRPC API | verified against the pact files kept in grpc-locations tests |
| Fights API | verified against the pact files kept in rest-fights tests |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Downstream clients | Heroes API | the expected answers of the heroes | trasferisce | rest-heroes/src/test/java/io/quarkus/sample/superheroes/hero/ContractVerificationTests.java:31 | @PactFolder("pacts") |
| 2 | Downstream clients | Villains API | the expected answers of the villains | trasferisce | rest-villains/src/test/java/io/quarkus/sample/superheroes/villain/ContractVerificationTests.java:28 | @PactFolder("pacts") |
| 3 | Downstream clients | Narration API | the expected answers of the narration | trasferisce | rest-narration/src/test/java/io/quarkus/sample/superheroes/narration/ContractVerificationTests.java:21 | @PactFolder("pacts") |
| 4 | Downstream clients | Locations gRPC API | the expected answers of the locations | trasferisce | grpc-locations/src/test/kotlin/io/quarkus/sample/superheroes/location/ContractVerificationTests.kt:22 | @PactFolder("pacts") |
| 5 | Fight API client | Fights API | the expected answers of the fights | trasferisce | rest-fights/src/test/java/io/quarkus/sample/superheroes/fight/ContractVerificationTests.java:34 | @PactFolder("pacts") |

### Development with mocked services

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Fight service, Battle UI, Microcks, Downstream clients, Fight API client |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Fight service | ./mvnw quarkus:dev |
| comando | Battle UI | quarkus dev |

**Effects**

| node | what |
| --- | --- |
| Downstream clients | the calls of rest-fights under development receive mock answers |
| Fight API client | the calls of Battle UI under development receive mock answers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Fight service | start in dev mode | attiva | rest-fights/README.md:21 | ./mvnw quarkus:dev |
| 2 | Fight service | Microcks | the contracts of the four downstream services | trasferisce | rest-fights/src/main/resources/application.properties:63 | artifacts.primaries |
| 3 | Downstream clients | Microcks | the requests to the downstream services | chiama | rest-fights/src/main/resources/application.properties:51 | quarkus.microcks.default.http.host |
| 4 | Microcks | Downstream clients | the mock answers of the downstream services | trasferisce | rest-fights/src/main/resources/application.properties:63 | artifacts.primaries |
| 5 | Battle UI | Microcks | the contract of the fight service | trasferisce | ui-super-heroes/src/main/resources/application.properties:19 | artifacts.primaries |
| 6 | Fight API client | Microcks | the requests to the fight service | chiama | ui-super-heroes/src/main/resources/application.properties:13 | quarkus.microcks.default.http.host |
| 7 | Microcks | Fight API client | the mock answers of the fight service | trasferisce | ui-super-heroes/src/main/resources/application.properties:19 | artifacts.primaries |

### Whole system start with Docker Compose

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Operator, Docker Compose files, Quay, Battle UI, Fight service, Hero service, Villain service, Narration service, Location service, Event Statistics, Fights database, Heroes database, Villains database, Locations database, Apache Kafka, Apicurio Registry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Docker Compose files | docker compose -f deploy/docker-compose/java25.yml up --remove-orphans |

**Effects**

| node | what |
| --- | --- |
| Battle UI | Battle UI answers on port 8080 |
| Fight service | Fight service answers on port 8082 |
| Hero service | Hero service answers on port 8083 |
| Villain service | Villain service answers on port 8084 |
| Event Statistics | Event Statistics answers on port 8085 |
| Narration service | Narration service answers on port 8087 |
| Location service | Location service answers on port 8089 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Docker Compose files | start of the whole system | attiva | docs/src/main/resources/content/running-locally.md:16 | docker compose -f deploy/docker-compose/java25.yml |
| 2 | Docker Compose files | Quay | request for the images of the services | chiama | deploy/docker-compose/java25.yml:50 | quay.io/quarkus-super-heroes/rest-fights |
| 3 | Docker Compose files | Fights database | start and first user of the database | attiva | deploy/docker-compose/java25.yml:18 | initialize-database.js |
| 4 | Docker Compose files | Villains database | start, tables and sample villains | attiva | deploy/docker-compose/java25.yml:95 | initialize-tables.sql |
| 5 | Docker Compose files | Heroes database | start, tables and sample heroes | attiva | deploy/docker-compose/java25.yml:107 | initialize-tables.sql |
| 6 | Docker Compose files | Locations database | start, table and sample locations | attiva | deploy/docker-compose/java25.yml:121 | initialize-tables.sql |
| 7 | Docker Compose files | Apicurio Registry | start | attiva | deploy/docker-compose/java25.yml:21 | apicurio-registry |
| 8 | Docker Compose files | Apache Kafka | start | attiva | deploy/docker-compose/java25.yml:30 | kafka-native |
| 9 | Docker Compose files | Fight service | start and addresses of what it calls | attiva | deploy/docker-compose/java25.yml:64 | rest-heroes:8083 |
| 10 | Docker Compose files | Villain service | start and address of its database | attiva | deploy/docker-compose/java25.yml:131 | villains-db:5432 |
| 11 | Docker Compose files | Hero service | start and address of its database | attiva | deploy/docker-compose/java25.yml:159 | heroes-db:5432 |
| 12 | Docker Compose files | Narration service | start | attiva | deploy/docker-compose/java25.yml:180 | rest-narration |
| 13 | Docker Compose files | Location service | start and address of its database | attiva | deploy/docker-compose/java25.yml:208 | locations-db:3306 |
| 14 | Docker Compose files | Event Statistics | start and addresses of Kafka and of the registry | attiva | deploy/docker-compose/java25.yml:237 | fights-kafka:9092 |
| 15 | Docker Compose files | Battle UI | start and address of the fight service | attiva | deploy/docker-compose/java25.yml:261 | API_BASE_URL |

### Whole system deployment on Kubernetes

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Operator, Kubernetes descriptors, Helm charts, Kubernetes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Kubernetes descriptors | kubectl apply |
| comando | Helm charts | helm install |

**Effects**

| node | what |
| --- | --- |
| Kubernetes | the system runs in the cluster |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Kubernetes descriptors | choice of the descriptor | usa | docs/src/main/resources/content/deploying.md:26 | kubectl apply -f deploy/k8s/java25-minikube.yml |
| 2 | Kubernetes descriptors | Kubernetes | every resource of the system | trasferisce | docs/src/main/resources/content/deploying.md:26 | kubectl apply |
| 3 | Operator | Helm charts | choice of the chart and of its values | usa | docs/src/main/resources/content/deploying.md:61 | helm install super-heroes |
| 4 | Helm charts | Kubernetes | every resource of the system | trasferisce | docs/src/main/resources/content/deploying.md:61 | deploy/helm/kubernetes |

### Service discovery in the cluster

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Downstream clients, Kubernetes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Downstream clients | the refresh period of the discovery, one hour on Kubernetes |

**Effects**

| node | what |
| --- | --- |
| Downstream clients | the addresses of the three REST services |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Downstream clients | Kubernetes | name of the hero service to find | chiama | rest-fights/src/main/kubernetes/kubernetes.yml:14 | rest-heroes |
| 2 | Downstream clients | Kubernetes | name of the villain service to find | chiama | rest-fights/src/main/kubernetes/kubernetes.yml:18 | rest-villains |
| 3 | Downstream clients | Kubernetes | name of the narration service to find | chiama | rest-fights/src/main/kubernetes/kubernetes.yml:22 | rest-narration |
| 4 | Kubernetes | Downstream clients | the addresses of the discovered services | trasferisce | rest-fights/src/main/kubernetes/kubernetes.yml:16 | refresh-period: 1H |

### Build and test of the services

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub, Basic build and test, Battle UI, Fight service, Hero service, Villain service, Narration service, Location service, Event Statistics |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Basic build and test | push to main, pull request, merge group or by hand |

**Effects**

| node | what |
| --- | --- |
| GitHub | the result of the checks |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | Basic build and test | push to main or pull request | attiva | .github/workflows/simple-build-test.yml:4 | push: |
| 2 | Basic build and test | Event Statistics | build and tests | attiva | .github/workflows/simple-build-test.yml:77 | event-statistics |
| 3 | Basic build and test | Fight service | build and tests | attiva | .github/workflows/simple-build-test.yml:78 | rest-fights |
| 4 | Basic build and test | Hero service | build and tests | attiva | .github/workflows/simple-build-test.yml:79 | rest-heroes |
| 5 | Basic build and test | Villain service | build and tests | attiva | .github/workflows/simple-build-test.yml:80 | rest-villains |
| 6 | Basic build and test | Narration service | build and tests | attiva | .github/workflows/simple-build-test.yml:81 | rest-narration |
| 7 | Basic build and test | Location service | build and tests | attiva | .github/workflows/simple-build-test.yml:82 | grpc-locations |
| 8 | Basic build and test | Battle UI | build and tests | attiva | .github/workflows/simple-build-test.yml:83 | ui-super-heroes |
| 9 | Basic build and test | GitHub | native image build reports and check results | trasferisce | .github/workflows/simple-build-test.yml:268 | native-image-pr-reports |

### Container image publication

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Build and Push Container images, Quay, Create deploy resources, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Build and Push Container images | every day at midnight |

**Effects**

| node | what |
| --- | --- |
| Quay | the new images are published |
| Create deploy resources | deployment descriptors and Helm charts are regenerated |
| GitHub | repository dispatch delete_all_artifacts is triggered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Build and Push Container images | Quay | the images of the services for two architectures | trasferisce | .github/workflows/build-push-container-images.yml:286 | docker push -a |
| 2 | Build and Push Container images | Quay | the manifests of the two architectures | trasferisce | .github/workflows/build-push-container-images.yml:326 | docker manifest push |
| 3 | Build and Push Container images | Create deploy resources | the commit and the branch | attiva | .github/workflows/build-push-container-images.yml:337 | create-deploy-resources.yml |
| 4 | Build and Push Container images | GitHub | repository dispatch to delete the build artifacts | chiama | .github/workflows/build-push-container-images.yml:353 | delete_all_artifacts |

### Deployment files regeneration

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Create deploy resources, Resource generators, Docker Compose files, Kubernetes descriptors, Helm charts, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Create deploy resources | called after the images are published, or by hand |

**Effects**

| node | what |
| --- | --- |
| GitHub | a pull request with the new files is opened and merged |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Create deploy resources | Resource generators | start of the Kubernetes and Helm generation | attiva | .github/workflows/create-deploy-resources.yml:54 | generate-k8s-helm-resources.sh |
| 2 | Create deploy resources | Resource generators | start of the Compose generation | attiva | .github/workflows/create-deploy-resources.yml:58 | generate-docker-compose-resources.sh |
| 3 | Resource generators | Kubernetes descriptors | the descriptors of every service | scrive | scripts/generate-k8s-helm-resources.sh:115 | all_apps_output_file |
| 4 | Resource generators | Helm charts | the umbrella charts | scrive | scripts/generate-k8s-helm-resources.sh:324 | Chart.yaml |
| 5 | Resource generators | Docker Compose files | the Compose files of every service | scrive | scripts/generate-docker-compose-resources.sh:88 | all_apps_output_file |
| 6 | Create deploy resources | GitHub | the pull request with the generated files | trasferisce | .github/workflows/create-deploy-resources.yml:95 | gh pr create |

### Dependency update merge

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub, Dependabot auto-merge |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Dependabot auto-merge | a pull request of Dependabot on main |

**Effects**

| node | what |
| --- | --- |
| GitHub | the update is approved and merged when its checks pass |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | Dependabot auto-merge | pull request of Dependabot | attiva | .github/workflows/dependabot-automerge.yml:4 | pull_request_target |
| 2 | Dependabot auto-merge | GitHub | approval and automatic merge of a patch or minor update | trasferisce | .github/workflows/dependabot-automerge.yml:26 | gh pr merge --auto --squash |

### Build artifacts deletion

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub, Artifacts cleanup |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Artifacts cleanup | repository dispatch delete_all_artifacts |

**Effects**

| node | what |
| --- | --- |
| GitHub | the artifacts of the run are gone |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub | Artifacts cleanup | dispatch with the run to clean | attiva | .github/workflows/delete-artifacts.yml:3 | repository_dispatch |
| 2 | Artifacts cleanup | GitHub | deletion of each artifact of that run | chiama | .github/workflows/delete-artifacts.yml:20 | gh api -X DELETE |

### Documentation publication

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Basic build and test, Deploy documentation site, Documentation site, Github Pages |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Deploy documentation site | a successful run of the build on main, or by hand |

**Effects**

| node | what |
| --- | --- |
| Github Pages | the documentation is online |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Basic build and test | Deploy documentation site | end of a successful run on main | attiva | .github/workflows/deploy-docs-site.yml:5 | Basic build and test |
| 2 | Deploy documentation site | Documentation site | generation of the site | attiva | .github/workflows/deploy-docs-site.yml:44 | quarkus:run |
| 3 | Deploy documentation site | Github Pages | the generated site | trasferisce | .github/workflows/deploy-docs-site.yml:67 | deploy-pages |

### Code quality analysis

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Basic build and test, Sonar scan, SonarCloud |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Sonar scan | a successful run of the build on main, or by hand |

**Effects**

| node | what |
| --- | --- |
| SonarCloud | the analysis of each service is updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Basic build and test | Sonar scan | end of a successful run on main | attiva | .github/workflows/sonar-scan.yml:11 | Basic build and test |
| 2 | Sonar scan | SonarCloud | the analysis, the coverage and the test reports of a service | trasferisce | .github/workflows/sonar-scan.yml:57 | sonar-maven-plugin:sonar |

### Fight load test

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, JMeter fight test, Hyperfoil fight benchmarks, Random selection API, Fights API, Fight narration API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | JMeter fight test | ./mvnw clean verify in scripts/jmeter |
| comando | Hyperfoil fight benchmarks | a Hyperfoil run of one of the files |

**Effects**

| node | what |
| --- | --- |
| Developer | the results of the load test |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | JMeter fight test | start of the test | attiva | scripts/jmeter/README.md:9 | ./mvnw clean verify |
| 2 | JMeter fight test | Random selection API | requests for random fighters | chiama | scripts/jmeter/src/test/jmeter/fight.jmx:39 | /api/fights/randomfighters |
| 3 | JMeter fight test | Fights API | the fighters of the fight | chiama | scripts/jmeter/src/test/jmeter/fight.jmx:354 | /api/fights |
| 4 | Hyperfoil fight benchmarks | Random selection API | requests for random fighters | chiama | rest-fights/hyperfoil/get-random-fighters.hf.yml:30 | /api/fights/randomfighters |
| 5 | Hyperfoil fight benchmarks | Random selection API | requests for a random location | chiama | rest-fights/hyperfoil/get-random-location.hf.yml:30 | /api/fights/randomlocation |
| 6 | Hyperfoil fight benchmarks | Fights API | the fighters and the location of the fight | chiama | rest-fights/hyperfoil/perform-fight.hf.yml:77 | /api/fights |
| 7 | Hyperfoil fight benchmarks | Fights API | requests for the list of the fights | chiama | rest-fights/hyperfoil/get-fights.hf.yml:30 | /api/fights |
| 8 | Hyperfoil fight benchmarks | Fight narration API | the fight to narrate | chiama | rest-fights/hyperfoil/narrate-fight.hf.yml:99 | /api/fights/narrate |

### Hero and villain load test

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Hyperfoil hero and villain benchmarks, Heroes API, Villains API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Hyperfoil hero and villain benchmarks | a Hyperfoil run of one of the files |

**Effects**

| node | what |
| --- | --- |
| Hyperfoil hero and villain benchmarks | the results of the benchmark |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Hyperfoil hero and villain benchmarks | Heroes API | requests for every hero | chiama | rest-heroes/hyperfoil/get-all-heroes.hf.yml:30 | /api/heroes |
| 2 | Hyperfoil hero and villain benchmarks | Heroes API | requests for a random hero | chiama | rest-heroes/hyperfoil/get-random-hero.hf.yml:30 | /api/heroes/random |
| 3 | Hyperfoil hero and villain benchmarks | Villains API | requests for every villain | chiama | rest-villains/hyperfoil/get-all-villains.hf.yml:30 | /api/villains |
| 4 | Hyperfoil hero and villain benchmarks | Villains API | requests for a random villain | chiama | rest-villains/hyperfoil/get-random-villain.hf.yml:30 | /api/villains/random |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | no |
| integrazioni esterne | no |
| comunicazioni | no |
| amministrazione | yes |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| maven-module | . | pom.xml |
| maven-module | event-statistics | event-statistics/pom.xml |
| maven-module | grpc-locations | grpc-locations/pom.xml |
| maven-module | rest-fights | rest-fights/pom.xml |
| maven-module | rest-heroes | rest-heroes/pom.xml |
| maven-module | rest-narration | rest-narration/pom.xml |
| maven-module | rest-villains | rest-villains/pom.xml |
| maven-module | ui-super-heroes | ui-super-heroes/pom.xml |
| npm-package | ui-super-heroes/src/main/webui | ui-super-heroes/src/main/webui/package.json |
| maven-module | scripts/jmeter | scripts/jmeter/pom.xml |
| maven-module | docs | docs/pom.xml |

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | toolchains | technologies | runnable | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| io.quarkus.sample:super-heroes | workspace | . | maven | pom.xml |  | java, bash | `[{"tool": "java", "version": "25.0.3-tem", "declared_in": ".sdkmanrc"}, {"tool": "maven", "version": "3.10.1", "declared_in": ".mvn/wrapper/maven-wrapper.properties"}]` | maven, github.actions, docker, docker-compose, kubernetes, minikube, red-hat-openshift, knative, helm, jbang, sonarcloud | no | Maven parent of the Quarkus Super Heroes sample, with the Compose, Kubernetes and Helm deployments of the whole system. |
| io.quarkus.sample.super-heroes:event-statistics | web | event-statistics | maven | event-statistics/pom.xml |  | java, markup, javascript | `[{"tool": "java", "version": "25", "declared_in": "event-statistics/pom.xml"}, {"tool": "maven", "version": "3.10.1", "declared_in": "event-statistics/.mvn/wrapper/maven-wrapper.properties"}, {"tool": "java", "version": "25", "declared_in": "event-statistics/src/main/docker/Dockerfile.jvm"}]` | quarkus, quarkus-rest, jackson, quarkus-websockets-next, smallrye-reactive-messaging, apache_kafka, apicurio-registry, strimzi, avro, jquery, bootstrap, patternfly, c3, d3, opentelemetry, micrometer, smallrye-health, junit-jupiter, mockito, assertj, awaitility, jacoco, docker, docker-compose, kubernetes, minikube, red-hat-openshift, knative, helm | yes | Quarkus service that consumes fight events from Kafka and shows live statistics on a web page over WebSockets. |
| io.quarkus.sample.super-heroes:grpc-locations | service | grpc-locations | maven | grpc-locations/pom.xml |  | kotlin, protobuf, sql | `[{"tool": "java", "version": "25", "declared_in": "grpc-locations/pom.xml"}, {"tool": "kotlin", "version": "2.4.21", "declared_in": "grpc-locations/pom.xml"}, {"tool": "maven", "version": "3.10.1", "declared_in": "grpc-locations/.mvn/wrapper/maven-wrapper.properties"}, {"tool": "java", "version": "25", "declared_in": "grpc-locations/src/main/docker/Dockerfile.jvm"}]` | quarkus, grpc, protobuf, kotlin, mariadb, hibernate, panache, hibernate-validator, opentelemetry, micrometer, smallrye-health, junit-jupiter, mockk, assertj, pact, jacoco, docker, docker-compose, kubernetes, minikube, red-hat-openshift, knative, helm | yes | Kotlin Quarkus gRPC service that serves the fight locations stored in MariaDB. |
| io.quarkus.sample.super-heroes:rest-fights | service | rest-fights | maven | rest-fights/pom.xml |  | java, protobuf, bash, javascript | `[{"tool": "java", "version": "25", "declared_in": "rest-fights/pom.xml"}, {"tool": "maven", "version": "3.10.1", "declared_in": "rest-fights/.mvn/wrapper/maven-wrapper.properties"}, {"tool": "java", "version": "25", "declared_in": "rest-fights/src/main/docker/Dockerfile.jvm"}]` | quarkus, quarkus-rest, quarkus-rest-client, jackson, openapi, mongodb, smallrye-reactive-messaging, apache_kafka, apicurio-registry, strimzi, avro, panache, liquibase, mapstruct, grpc, protobuf, stork, hibernate-validator, smallrye-fault-tolerance, microcks, hyperfoil, opentelemetry, micrometer, smallrye-health, junit-jupiter, rest-assured, assertj, wiremock-java, pact, jacoco, docker, docker-compose, kubernetes, minikube, red-hat-openshift, knative, helm | yes | Quarkus REST service that picks heroes, villains and locations, runs fights, stores them in MongoDB and publishes them to Kafka. |
| io.quarkus.sample.super-heroes:rest-heroes | web | rest-heroes | maven | rest-heroes/pom.xml |  | java, markup, css, javascript, sql | `[{"tool": "java", "version": "25", "declared_in": "rest-heroes/pom.xml"}, {"tool": "maven", "version": "3.10.1", "declared_in": "rest-heroes/.mvn/wrapper/maven-wrapper.properties"}, {"tool": "java", "version": "25", "declared_in": "rest-heroes/src/main/docker/Dockerfile.jvm"}]` | quarkus, quarkus-rest, jackson, openapi, postgresql, hibernate-reactive, panache, hibernate-validator, qute, jquery, patternfly, mapstruct, hyperfoil, opentelemetry, micrometer, smallrye-health, junit-jupiter, mockito, rest-assured, assertj, pact, playwright, jacoco, docker, docker-compose, kubernetes, minikube, red-hat-openshift, knative, helm | yes | Reactive Quarkus REST service for heroes in PostgreSQL, with a Qute administration page. |
| io.quarkus.sample.super-heroes:rest-narration | service | rest-narration | maven | rest-narration/pom.xml |  | java, bash | `[{"tool": "java", "version": "25", "declared_in": "rest-narration/pom.xml"}, {"tool": "maven", "version": "3.10.1", "declared_in": "rest-narration/.mvn/wrapper/maven-wrapper.properties"}, {"tool": "java", "version": "25", "declared_in": "rest-narration/src/main/docker/Dockerfile.jvm"}]` | quarkus, quarkus-rest, jackson, openapi, langchain4j, openai, mapstruct, hibernate-validator, smallrye-fault-tolerance, opentelemetry, micrometer, smallrye-health, junit-jupiter, mockito, rest-assured, assertj, wiremock-java, pact, jacoco, docker, docker-compose, kubernetes, minikube, red-hat-openshift, knative, helm | yes | Quarkus REST service that narrates a fight with an LLM through LangChain4j. |
| io.quarkus.sample.super-heroes:rest-villains | web | rest-villains | maven | rest-villains/pom.xml |  | java, markup, css, javascript, sql | `[{"tool": "java", "version": "25", "declared_in": "rest-villains/pom.xml"}, {"tool": "maven", "version": "3.10.1", "declared_in": "rest-villains/.mvn/wrapper/maven-wrapper.properties"}, {"tool": "java", "version": "25", "declared_in": "rest-villains/src/main/docker/Dockerfile.jvm"}]` | quarkus, quarkus-rest, jackson, openapi, postgresql, hibernate, panache, hibernate-validator, qute, jquery, patternfly, mapstruct, hyperfoil, opentelemetry, micrometer, smallrye-health, junit-jupiter, mockito, rest-assured, assertj, pact, playwright, jacoco, docker, docker-compose, kubernetes, minikube, red-hat-openshift, knative, helm | yes | Quarkus REST service for villains in PostgreSQL, with a Qute administration page. |
| io.quarkus.sample.super-heroes:ui-super-heroes | web | ui-super-heroes | maven | ui-super-heroes/pom.xml |  | java | `[{"tool": "java", "version": "25", "declared_in": "ui-super-heroes/pom.xml"}, {"tool": "maven", "version": "3.10.1", "declared_in": "ui-super-heroes/.mvn/wrapper/maven-wrapper.properties"}, {"tool": "node", "version": "24.14.0", "declared_in": "ui-super-heroes/src/main/resources/application.properties"}, {"tool": "npm", "version": "11.9.0", "declared_in": "ui-super-heroes/src/main/resources/application.properties"}, {"tool": "java", "version": "25", "declared_in": "ui-super-heroes/src/main/docker/Dockerfile.jvm"}]` | quarkus, quarkus-rest, jackson, quinoa, microcks, opentelemetry, micrometer, smallrye-health, junit-jupiter, rest-assured, assertj, playwright, jacoco, docker, docker-compose, kubernetes, minikube, red-hat-openshift, knative, helm | yes | Quarkus application that serves the React user interface of the fights through Quinoa. |
| Quarkus Sample :: Super-Heroes :: User Interface :: React Frontend | web | ui-super-heroes/src/main/webui | npm | ui-super-heroes/src/main/webui/package.json | ui-super-heroes/src/main/webui/package-lock.json | javascript, markup, css | `[{"tool": "node", "version": "24.14.0", "declared_in": "ui-super-heroes/src/main/resources/application.properties"}, {"tool": "npm", "version": "11.9.0", "declared_in": "ui-super-heroes/src/main/resources/application.properties"}]` | npm, react, create-react-app, axios, react-promise-tracker, patternfly, fontawesome, babel, eslint, jest, testing-library | yes | React single-page frontend where users start fights between a random hero and villain and see recent fights. |
| io.quarkus.sample.super-heroes:jmeter-scripts | benchmark | scripts/jmeter | maven | scripts/jmeter/pom.xml |  | xml | `[{"tool": "maven", "version": "3.10.1", "declared_in": "scripts/jmeter/.mvn/wrapper/maven-wrapper.properties"}]` | jmeter | no | JMeter load test plans run against the fight service. |
| io.quarkus.sample.super-heroes:docs | docs | docs | maven | docs/pom.xml |  | markdown, css | `[{"tool": "java", "version": "25", "declared_in": "docs/pom.xml"}, {"tool": "maven", "version": "3.10.1", "declared_in": "docs/.mvn/wrapper/maven-wrapper.properties"}]` | maven, quarkus, roq | no | Roq (Quarkus) static site of the project's documentation. |

## 7. Edges between modules

| kind | from | to | declared_in | at | via |
| --- | --- | --- | --- | --- | --- |
| maven module | io.quarkus.sample:super-heroes | io.quarkus.sample.super-heroes:event-statistics |  | pom.xml:11 |  |
| maven module | io.quarkus.sample:super-heroes | io.quarkus.sample.super-heroes:grpc-locations |  | pom.xml:12 |  |
| maven module | io.quarkus.sample:super-heroes | io.quarkus.sample.super-heroes:rest-fights |  | pom.xml:13 |  |
| maven module | io.quarkus.sample:super-heroes | io.quarkus.sample.super-heroes:rest-heroes |  | pom.xml:14 |  |
| maven module | io.quarkus.sample:super-heroes | io.quarkus.sample.super-heroes:rest-narration |  | pom.xml:15 |  |
| maven module | io.quarkus.sample:super-heroes | io.quarkus.sample.super-heroes:rest-villains |  | pom.xml:16 |  |
| maven module | io.quarkus.sample:super-heroes | io.quarkus.sample.super-heroes:ui-super-heroes |  | pom.xml:17 |  |
| maven module | io.quarkus.sample:super-heroes | io.quarkus.sample.super-heroes:jmeter-scripts |  | pom.xml:18 |  |
| maven module | io.quarkus.sample:super-heroes | io.quarkus.sample.super-heroes:docs |  | pom.xml:19 |  |
| builds and serves | io.quarkus.sample.super-heroes:ui-super-heroes | Quarkus Sample :: Super-Heroes :: User Interface :: React Frontend |  | ui-super-heroes/pom.xml:42 | quarkus-quinoa, which takes src/main/webui |
| http | Quarkus Sample :: Super-Heroes :: User Interface :: React Frontend | io.quarkus.sample.super-heroes:ui-super-heroes |  | ui-super-heroes/src/main/webui/public/index.html:20 | env.js on the same origin |
| http | Quarkus Sample :: Super-Heroes :: User Interface :: React Frontend | io.quarkus.sample.super-heroes:rest-fights | ui-super-heroes/src/main/resources/application.properties:12, deploy/docker-compose/java25.yml:261 | ui-super-heroes/src/main/webui/src/app/shared/api/fight-service.js:11 | window.APP_CONFIG.API_BASE_URL |
| http | io.quarkus.sample.super-heroes:rest-fights | io.quarkus.sample.super-heroes:rest-heroes | rest-fights/src/main/resources/application.properties:29, rest-fights/src/main/resources/application.properties:50, deploy/docker-compose/java25.yml:64 | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/client/HeroRestClient.java:22 | stork://hero-service |
| http | io.quarkus.sample.super-heroes:rest-fights | io.quarkus.sample.super-heroes:rest-villains | rest-fights/src/main/resources/application.properties:32, rest-fights/src/main/resources/application.properties:53, deploy/docker-compose/java25.yml:65 | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/client/VillainClient.java:38 | stork://villain-service |
| http | io.quarkus.sample.super-heroes:rest-fights | io.quarkus.sample.super-heroes:rest-narration | rest-fights/src/main/resources/application.properties:30, rest-fights/src/main/resources/application.properties:56, deploy/docker-compose/java25.yml:66 | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/client/NarrationClient.java:27 | stork://narration-service |
| grpc | io.quarkus.sample.super-heroes:rest-fights | io.quarkus.sample.super-heroes:grpc-locations | rest-fights/src/main/resources/application.properties:41, rest-fights/src/main/resources/application.properties:42, deploy/docker-compose/java25.yml:67 | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/client/LocationClient.java:34 | quarkus.grpc.clients.locations |
| message | io.quarkus.sample.super-heroes:rest-fights | io.quarkus.sample.super-heroes:event-statistics | rest-fights/src/main/resources/application.properties:83, event-statistics/src/main/resources/application.properties:12 | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/service/FightService.java:305 | Kafka topic fights |
| file, dev mode only | io.quarkus.sample.super-heroes:rest-fights | io.quarkus.sample.super-heroes:rest-narration |  | rest-fights/src/main/resources/application.properties:63 | the contract loaded into Microcks |
| file, dev mode only | io.quarkus.sample.super-heroes:rest-fights | io.quarkus.sample.super-heroes:rest-heroes |  | rest-fights/src/main/resources/application.properties:63 | the contract loaded into Microcks |
| file, dev mode only | io.quarkus.sample.super-heroes:rest-fights | io.quarkus.sample.super-heroes:rest-villains |  | rest-fights/src/main/resources/application.properties:63 | the contract loaded into Microcks |
| file, dev mode only | io.quarkus.sample.super-heroes:rest-fights | io.quarkus.sample.super-heroes:grpc-locations |  | rest-fights/src/main/resources/application.properties:64 | the Postman collection loaded into Microcks |
| file, dev mode and tests | io.quarkus.sample.super-heroes:ui-super-heroes | io.quarkus.sample.super-heroes:rest-fights |  | ui-super-heroes/src/main/resources/application.properties:19 | the contract loaded into Microcks |
| http | io.quarkus.sample.super-heroes:jmeter-scripts | io.quarkus.sample.super-heroes:rest-fights | scripts/jmeter/src/test/jmeter/user.properties:7, scripts/jmeter/src/test/jmeter/user.properties:8 | scripts/jmeter/src/test/jmeter/fight.jmx:354 | FIGHT_HOST and FIGHT_PORT |

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
|  | database | rest-fights/src/main/docker-compose/infra.yml:3, deploy/docker-compose/java25.yml:9, rest-fights/pom.xml:125 | mongodb | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/Fight.java::Fight |
|  | database | rest-heroes/src/main/docker-compose/infra.yml:3, rest-villains/src/main/docker-compose/infra.yml:3, deploy/docker-compose/java25.yml:86, deploy/docker-compose/java25.yml:98, rest-heroes/pom.xml:60, rest-villains/pom.xml:59 | postgresql | rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/repository/HeroRepository.java::HeroRepository, rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/Villain.java::Villain |
|  | database | grpc-locations/src/main/docker-compose/infra.yml:3, deploy/docker-compose/java25.yml:110, grpc-locations/pom.xml:50, grpc-locations/src/main/resources/application.yml:27 | mariadb | grpc-locations/src/main/kotlin/io/quarkus/sample/superheroes/location/repository/LocationRepository.kt::LocationRepository |
|  | coda | rest-fights/src/main/docker-compose/infra.yml:24, event-statistics/src/main/docker-compose/infra.yml:12, deploy/docker-compose/java25.yml:30, rest-fights/pom.xml:59, event-statistics/pom.xml:41 | apache_kafka | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/service/FightService.java::FightService.persistFight, event-statistics/src/main/java/io/quarkus/sample/superheroes/statistics/listener/SuperStats.java::SuperStats.processFight |
|  | servizio o API | rest-fights/src/main/docker-compose/infra.yml:15, event-statistics/src/main/docker-compose/infra.yml:3, deploy/docker-compose/java25.yml:21, rest-fights/pom.xml:113, event-statistics/pom.xml:86, rest-fights/src/main/resources/application.properties:84 | apicurio-registry |  |
|  | servizio o API | rest-narration/pom.xml:51, rest-narration/src/main/resources/application.properties:5, rest-narration/src/main/resources/application.properties:30 | openai | rest-narration/src/main/java/io/quarkus/sample/superheroes/narration/service/NarrationService.java::NarrationService, rest-narration/src/main/java/io/quarkus/sample/superheroes/narration/service/ImageGenerationService.java::ImageGenerationService |
|  | servizio o API | monitoring/docker-compose/monitoring.yml:4, monitoring/k8s/base.yml:57, deploy/docker-compose/monitoring.yml:4, event-statistics/pom.xml:102, grpc-locations/pom.xml:107, rest-fights/pom.xml:181, rest-heroes/pom.xml:118, rest-narration/pom.xml:118, rest-villains/pom.xml:114, ui-super-heroes/pom.xml:92 | grafana.lgtm |  |
|  | servizio o API | rest-fights/src/main/kubernetes/kubernetes.yml, ui-super-heroes/src/main/kubernetes/kubernetes.yml, deploy/k8s, deploy/helm, rest-fights/pom.xml:141 | kubernetes |  |
|  | altro | rest-fights/src/main/kubernetes/openshift.yml:38, rest-fights/src/main/resources/application.properties:132, event-statistics/src/main/resources/application.properties:48 | red-hat-openshift |  |
|  | altro | rest-fights/src/main/kubernetes/knative.yml:13, rest-fights/src/main/resources/application.properties:149 | knative |  |
|  | servizio o API | .github/workflows/build-push-container-images.yml:4, deploy/docker-compose/java25.yml:50, rest-fights/src/main/resources/application.properties:113 | quay |  |
|  | servizio o API | rest-fights/src/main/resources/db/changeLog.xml:14, monitoring/k8s/base.yml:14, .github/workflows/create-deploy-resources.yml:95 | github |  |
|  | servizio o API | .github/workflows/simple-build-test.yml, .github/workflows/build-push-container-images.yml, .github/workflows/create-deploy-resources.yml, .github/workflows/deploy-docs-site.yml, .github/workflows/sonar-scan.yml, .github/workflows/quarkus-snapshot.yaml, .github/workflows/dependabot-automerge.yml, .github/workflows/delete-artifacts.yml, .github/workflows/azure-static-web-apps-orange-rock-0d20a680f.yml | github.actions |  |
|  | servizio o API | .github/workflows/deploy-docs-site.yml:67 | github.pages |  |
|  | servizio o API | .github/workflows/sonar-scan.yml:6 | sonarcloud |  |
|  | servizio o API | .github/workflows/azure-static-web-apps-orange-rock-0d20a680f.yml:17 | azure.staticwebapps |  |
|  | servizio o API | rest-fights/src/main/resources/application.properties:62, ui-super-heroes/src/main/resources/application.properties:18, rest-fights/pom.xml:198, ui-super-heroes/pom.xml:101 | microcks |  |
|  | servizio o API | ui-super-heroes/src/main/webui/public/index.html:14 | fontawesome |  |
| cdnjs | servizio o API | ui-super-heroes/src/main/webui/public/index.html:10, event-statistics/src/main/resources/META-INF/resources/index.html:7 |  |  |
| jQuery CDN | servizio o API | rest-heroes/src/main/resources/templates/UIResource/index.html:6, rest-villains/src/main/resources/templates/UIResource/index.html:6 |  |  |
| dummyimage.com | servizio o API | rest-fights/src/main/resources/application.properties:68, rest-fights/src/main/resources/application.properties:72, rest-fights/src/main/resources/application.properties:76, rest-fights/src/main/resources/application.properties:79 |  |  |

## 9. Entry points

### route

| module | method | path | declared_in | handler | at | literal |
| --- | --- | --- | --- | --- | --- | --- |
| io.quarkus.sample.super-heroes:rest-fights | GET | /api/fights | rest-fights/src/main/resources/openapi/openapi.yml:19 | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/FightResource.java::FightResource.getAllFights | rest-fights/src/main/resources/openapi/openapi.yml:14 |  |
| io.quarkus.sample.super-heroes:rest-fights | POST | /api/fights | rest-fights/src/main/resources/openapi/openapi.yml:88 | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/FightResource.java::FightResource.performFight | rest-fights/src/main/resources/openapi/openapi.yml:14 |  |
| io.quarkus.sample.super-heroes:rest-fights | GET | /api/fights/hello | rest-fights/src/main/resources/openapi/openapi.yml:145 | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/HelloFightResource.java::HelloFightResource.hello | rest-fights/src/main/resources/openapi/openapi.yml:140 |  |
| io.quarkus.sample.super-heroes:rest-fights | GET | /api/fights/hello/heroes | rest-fights/src/main/resources/openapi/openapi.yml:161 | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/HelloFightResource.java::HelloFightResource.helloHeroes | rest-fights/src/main/resources/openapi/openapi.yml:156 |  |
| io.quarkus.sample.super-heroes:rest-fights | GET | /api/fights/hello/locations | rest-fights/src/main/resources/openapi/openapi.yml:177 | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/HelloFightResource.java::HelloFightResource.helloLocations | rest-fights/src/main/resources/openapi/openapi.yml:172 |  |
| io.quarkus.sample.super-heroes:rest-fights | GET | /api/fights/hello/narration | rest-fights/src/main/resources/openapi/openapi.yml:193 | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/HelloFightResource.java::HelloFightResource.helloNarration | rest-fights/src/main/resources/openapi/openapi.yml:188 |  |
| io.quarkus.sample.super-heroes:rest-fights | GET | /api/fights/hello/villains | rest-fights/src/main/resources/openapi/openapi.yml:209 | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/HelloFightResource.java::HelloFightResource.helloVillains | rest-fights/src/main/resources/openapi/openapi.yml:204 |  |
| io.quarkus.sample.super-heroes:rest-fights | POST | /api/fights/narrate | rest-fights/src/main/resources/openapi/openapi.yml:225 | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/FightResource.java::FightResource.narrateFight | rest-fights/src/main/resources/openapi/openapi.yml:220 |  |
| io.quarkus.sample.super-heroes:rest-fights | POST | /api/fights/narrate/image | rest-fights/src/main/resources/openapi/openapi.yml:268 | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/FightResource.java::FightResource.generateImageFromNarration | rest-fights/src/main/resources/openapi/openapi.yml:263 |  |
| io.quarkus.sample.super-heroes:rest-fights | GET | /api/fights/randomfighters | rest-fights/src/main/resources/openapi/openapi.yml:300 | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/FightResource.java::FightResource.getRandomFighters | rest-fights/src/main/resources/openapi/openapi.yml:295 |  |
| io.quarkus.sample.super-heroes:rest-fights | GET | /api/fights/randomlocation | rest-fights/src/main/resources/openapi/openapi.yml:326 | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/FightResource.java::FightResource.getRandomLocation | rest-fights/src/main/resources/openapi/openapi.yml:321 |  |
| io.quarkus.sample.super-heroes:rest-fights | GET | /api/fights/{id} | rest-fights/src/main/resources/openapi/openapi.yml:345 | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/FightResource.java::FightResource.getFight | rest-fights/src/main/resources/openapi/openapi.yml:340 |  |
| io.quarkus.sample.super-heroes:rest-heroes | GET | / |  | rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/rest/UIResource.java::UIResource.get | rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/rest/UIResource.java:20 |  |
| io.quarkus.sample.super-heroes:rest-heroes | GET | /api/heroes | rest-heroes/src/main/resources/openapi/openapi.yml:19 | rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/rest/HeroResource.java::HeroResource.getAllHeroes | rest-heroes/src/main/resources/openapi/openapi.yml:14 |  |
| io.quarkus.sample.super-heroes:rest-heroes | PUT | /api/heroes | rest-heroes/src/main/resources/openapi/openapi.yml:48 | rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/rest/HeroResource.java::HeroResource.replaceAllHeroes | rest-heroes/src/main/resources/openapi/openapi.yml:14 |  |
| io.quarkus.sample.super-heroes:rest-heroes | POST | /api/heroes | rest-heroes/src/main/resources/openapi/openapi.yml:81 | rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/rest/HeroResource.java::HeroResource.createHero | rest-heroes/src/main/resources/openapi/openapi.yml:14 |  |
| io.quarkus.sample.super-heroes:rest-heroes | DELETE | /api/heroes | rest-heroes/src/main/resources/openapi/openapi.yml:111 | rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/rest/HeroResource.java::HeroResource.deleteAllHeroes | rest-heroes/src/main/resources/openapi/openapi.yml:14 |  |
| io.quarkus.sample.super-heroes:rest-heroes | GET | /api/heroes/hello | rest-heroes/src/main/resources/openapi/openapi.yml:120 | rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/rest/HelloHeroResource.java::HelloHeroResource.hello | rest-heroes/src/main/resources/openapi/openapi.yml:115 |  |
| io.quarkus.sample.super-heroes:rest-heroes | GET | /api/heroes/random | rest-heroes/src/main/resources/openapi/openapi.yml:136 | rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/rest/HeroResource.java::HeroResource.getRandomHero | rest-heroes/src/main/resources/openapi/openapi.yml:131 |  |
| io.quarkus.sample.super-heroes:rest-heroes | GET | /api/heroes/{id} | rest-heroes/src/main/resources/openapi/openapi.yml:160 | rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/rest/HeroResource.java::HeroResource.getHero | rest-heroes/src/main/resources/openapi/openapi.yml:155 |  |
| io.quarkus.sample.super-heroes:rest-heroes | PUT | /api/heroes/{id} | rest-heroes/src/main/resources/openapi/openapi.yml:191 | rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/rest/HeroResource.java::HeroResource.fullyUpdateHero | rest-heroes/src/main/resources/openapi/openapi.yml:155 |  |
| io.quarkus.sample.super-heroes:rest-heroes | DELETE | /api/heroes/{id} | rest-heroes/src/main/resources/openapi/openapi.yml:225 | rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/rest/HeroResource.java::HeroResource.deleteHero | rest-heroes/src/main/resources/openapi/openapi.yml:155 |  |
| io.quarkus.sample.super-heroes:rest-heroes | PATCH | /api/heroes/{id} | rest-heroes/src/main/resources/openapi/openapi.yml:240 | rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/rest/HeroResource.java::HeroResource.partiallyUpdateHero | rest-heroes/src/main/resources/openapi/openapi.yml:155 |  |
| io.quarkus.sample.super-heroes:rest-villains | GET | / |  | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/rest/UIResource.java::UIResource.get | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/rest/UIResource.java:21 |  |
| io.quarkus.sample.super-heroes:rest-villains | GET | /api/villains | rest-villains/src/main/resources/openapi/openapi.yml:19 | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/rest/VillainResource.java::VillainResource.getAllVillains | rest-villains/src/main/resources/openapi/openapi.yml:14 |  |
| io.quarkus.sample.super-heroes:rest-villains | PUT | /api/villains | rest-villains/src/main/resources/openapi/openapi.yml:48 | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/rest/VillainResource.java::VillainResource.replaceAllVillains | rest-villains/src/main/resources/openapi/openapi.yml:14 |  |
| io.quarkus.sample.super-heroes:rest-villains | POST | /api/villains | rest-villains/src/main/resources/openapi/openapi.yml:81 | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/rest/VillainResource.java::VillainResource.createVillain | rest-villains/src/main/resources/openapi/openapi.yml:14 |  |
| io.quarkus.sample.super-heroes:rest-villains | DELETE | /api/villains | rest-villains/src/main/resources/openapi/openapi.yml:111 | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/rest/VillainResource.java::VillainResource.deleteAllVillains | rest-villains/src/main/resources/openapi/openapi.yml:14 |  |
| io.quarkus.sample.super-heroes:rest-villains | GET | /api/villains/hello | rest-villains/src/main/resources/openapi/openapi.yml:120 | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/rest/HelloVillainResource.java::HelloVillainResource.hello | rest-villains/src/main/resources/openapi/openapi.yml:115 |  |
| io.quarkus.sample.super-heroes:rest-villains | GET | /api/villains/random | rest-villains/src/main/resources/openapi/openapi.yml:136 | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/rest/VillainResource.java::VillainResource.getRandomVillain | rest-villains/src/main/resources/openapi/openapi.yml:131 |  |
| io.quarkus.sample.super-heroes:rest-villains | GET | /api/villains/{id} | rest-villains/src/main/resources/openapi/openapi.yml:160 | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/rest/VillainResource.java::VillainResource.getVillain | rest-villains/src/main/resources/openapi/openapi.yml:155 |  |
| io.quarkus.sample.super-heroes:rest-villains | PUT | /api/villains/{id} | rest-villains/src/main/resources/openapi/openapi.yml:191 | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/rest/VillainResource.java::VillainResource.fullyUpdateVillain | rest-villains/src/main/resources/openapi/openapi.yml:155 |  |
| io.quarkus.sample.super-heroes:rest-villains | DELETE | /api/villains/{id} | rest-villains/src/main/resources/openapi/openapi.yml:225 | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/rest/VillainResource.java::VillainResource.deleteVillain | rest-villains/src/main/resources/openapi/openapi.yml:155 |  |
| io.quarkus.sample.super-heroes:rest-villains | PATCH | /api/villains/{id} | rest-villains/src/main/resources/openapi/openapi.yml:240 | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/rest/VillainResource.java::VillainResource.partiallyUpdateVillain | rest-villains/src/main/resources/openapi/openapi.yml:155 |  |
| io.quarkus.sample.super-heroes:rest-narration | POST | /api/narration | rest-narration/src/main/resources/openapi/openapi.yml:19 | rest-narration/src/main/java/io/quarkus/sample/superheroes/narration/rest/NarrationResource.java::NarrationResource.narrate | rest-narration/src/main/resources/openapi/openapi.yml:14 |  |
| io.quarkus.sample.super-heroes:rest-narration | GET | /api/narration/hello | rest-narration/src/main/resources/openapi/openapi.yml:65 | rest-narration/src/main/java/io/quarkus/sample/superheroes/narration/rest/HelloNarrationResource.java::HelloNarrationResource.hello | rest-narration/src/main/resources/openapi/openapi.yml:60 |  |
| io.quarkus.sample.super-heroes:rest-narration | POST | /api/narration/image | rest-narration/src/main/resources/openapi/openapi.yml:81 | rest-narration/src/main/java/io/quarkus/sample/superheroes/narration/rest/NarrationResource.java::NarrationResource.generateImageFromNarration | rest-narration/src/main/resources/openapi/openapi.yml:76 |  |
| io.quarkus.sample.super-heroes:ui-super-heroes | GET | /env.js |  | ui-super-heroes/src/main/java/io/quarkus/sample/superheroes/ui/EnvResource.java::EnvResource.getConfig | ui-super-heroes/src/main/java/io/quarkus/sample/superheroes/ui/EnvResource.java:19 |  |
| io.quarkus.sample.super-heroes:event-statistics | WS | /stats/team | event-statistics/src/main/java/io/quarkus/sample/superheroes/statistics/endpoint/TeamStatsWebSocket.java::TeamStatsWebSocket | event-statistics/src/main/java/io/quarkus/sample/superheroes/statistics/endpoint/EventStatsWebSocket.java::EventStatsWebSocket.onOpen | event-statistics/src/main/java/io/quarkus/sample/superheroes/statistics/endpoint/TeamStatsWebSocket.java:18 |  |
| io.quarkus.sample.super-heroes:event-statistics | WS | /stats/winners | event-statistics/src/main/java/io/quarkus/sample/superheroes/statistics/endpoint/TopWinnerWebSocket.java::TopWinnerWebSocket | event-statistics/src/main/java/io/quarkus/sample/superheroes/statistics/endpoint/EventStatsWebSocket.java::EventStatsWebSocket.onOpen | event-statistics/src/main/java/io/quarkus/sample/superheroes/statistics/endpoint/TopWinnerWebSocket.java:16 |  |
| io.quarkus.sample.super-heroes:grpc-locations | GRPC | /Locations/GetRandomLocation |  | grpc-locations/src/main/kotlin/io/quarkus/sample/superheroes/location/grpc/LocationGrpcService.kt::LocationGrpcService.getRandomLocation | grpc-locations/src/main/proto/locationservice-v1.proto:48 | GetRandomLocation |
| io.quarkus.sample.super-heroes:grpc-locations | GRPC | /Locations/GetAllLocations |  | grpc-locations/src/main/kotlin/io/quarkus/sample/superheroes/location/grpc/LocationGrpcService.kt::LocationGrpcService.getAllLocations | grpc-locations/src/main/proto/locationservice-v1.proto:49 | GetAllLocations |
| io.quarkus.sample.super-heroes:grpc-locations | GRPC | /Locations/DeleteAllLocations |  | grpc-locations/src/main/kotlin/io/quarkus/sample/superheroes/location/grpc/LocationGrpcService.kt::LocationGrpcService.deleteAllLocations | grpc-locations/src/main/proto/locationservice-v1.proto:50 | DeleteAllLocations |
| io.quarkus.sample.super-heroes:grpc-locations | GRPC | /Locations/GetLocationByName |  | grpc-locations/src/main/kotlin/io/quarkus/sample/superheroes/location/grpc/LocationGrpcService.kt::LocationGrpcService.getLocationByName | grpc-locations/src/main/proto/locationservice-v1.proto:51 | GetLocationByName |
| io.quarkus.sample.super-heroes:grpc-locations | GRPC | /Locations/ReplaceAllLocations |  | grpc-locations/src/main/kotlin/io/quarkus/sample/superheroes/location/grpc/LocationGrpcService.kt::LocationGrpcService.replaceAllLocations | grpc-locations/src/main/proto/locationservice-v1.proto:52 | ReplaceAllLocations |
| io.quarkus.sample.super-heroes:grpc-locations | GRPC | /Locations/Hello |  | grpc-locations/src/main/kotlin/io/quarkus/sample/superheroes/location/grpc/LocationGrpcService.kt::LocationGrpcService.hello | grpc-locations/src/main/proto/locationservice-v1.proto:53 | Hello |

### page

| module | template | title | rendered_by | at | route | includes | static |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Quarkus Sample :: Super-Heroes :: User Interface :: React Frontend | ui-super-heroes/src/main/webui/public/index.html | SuperHeroes | ui-super-heroes/src/main/webui/src/app/App.js::App | ui-super-heroes/src/main/webui/src/index.js:24 | / | ui-super-heroes/src/main/webui/src/app/fight/Fight.js, ui-super-heroes/src/main/webui/src/app/fight-list/FightList.js |  |
| io.quarkus.sample.super-heroes:rest-heroes | rest-heroes/src/main/resources/templates/UIResource/index.html | Heroes List | rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/rest/UIResource.java::UIResource.get | rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/rest/UIResource.java:30 | / |  |  |
| io.quarkus.sample.super-heroes:rest-villains | rest-villains/src/main/resources/templates/UIResource/index.html | Villains List | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/rest/UIResource.java::UIResource.get | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/rest/UIResource.java:28 | / |  |  |
| io.quarkus.sample.super-heroes:event-statistics | event-statistics/src/main/resources/META-INF/resources/index.html | Super Battle Stats |  | event-statistics/src/main/resources/META-INF/resources/index.html:5 | / |  | yes |
| io.quarkus.sample.super-heroes:docs | docs/src/main/resources/content/index.md | Home |  | docs/src/main/resources/data/menu.yml:3 | / |  |  |
| io.quarkus.sample.super-heroes:docs | docs/src/main/resources/content/rest-heroes.md | Hero REST API |  | docs/src/main/resources/data/menu.yml:6 | /rest-heroes |  |  |
| io.quarkus.sample.super-heroes:docs | docs/src/main/resources/content/rest-villains.md | Villain REST API |  | docs/src/main/resources/data/menu.yml:9 | /rest-villains |  |  |
| io.quarkus.sample.super-heroes:docs | docs/src/main/resources/content/rest-fights.md | Fight REST API |  | docs/src/main/resources/data/menu.yml:12 | /rest-fights |  |  |
| io.quarkus.sample.super-heroes:docs | docs/src/main/resources/content/rest-narration.md | Narration REST API |  | docs/src/main/resources/data/menu.yml:15 | /rest-narration |  |  |
| io.quarkus.sample.super-heroes:docs | docs/src/main/resources/content/grpc-locations.md | Location gRPC API |  | docs/src/main/resources/data/menu.yml:18 | /grpc-locations |  |  |
| io.quarkus.sample.super-heroes:docs | docs/src/main/resources/content/event-statistics.md | Event Statistics |  | docs/src/main/resources/data/menu.yml:21 | /event-statistics |  |  |
| io.quarkus.sample.super-heroes:docs | docs/src/main/resources/content/ui-super-heroes.md | Battle UI |  | docs/src/main/resources/data/menu.yml:24 | /ui-super-heroes |  |  |
| io.quarkus.sample.super-heroes:docs | docs/src/main/resources/content/running-locally.md | Running Locally |  | docs/src/main/resources/data/menu.yml:27 | /running-locally |  |  |
| io.quarkus.sample.super-heroes:docs | docs/src/main/resources/content/deploying.md | Deploying to Kubernetes |  | docs/src/main/resources/data/menu.yml:30 | /deploying |  |  |
| io.quarkus.sample.super-heroes:docs | docs/src/main/resources/content/automation.md | CI/CD Automation |  | docs/src/main/resources/data/menu.yml:33 | /automation |  |  |

### action

| label | in | at | does | handler |
| --- | --- | --- | --- | --- |
| NEW FIGHTERS | ui-super-heroes/src/main/webui/src/app/fight/Fight.js | ui-super-heroes/src/main/webui/src/app/fight/Fight.js:116 | GET /api/fights/randomfighters | ui-super-heroes/src/main/webui/src/app/fight/Fight.js::newFighters |
| NEW LOCATION | ui-super-heroes/src/main/webui/src/app/fight/Fight.js | ui-super-heroes/src/main/webui/src/app/fight/Fight.js:119 | GET /api/fights/randomlocation | ui-super-heroes/src/main/webui/src/app/fight/Fight.js::newLocation |
| FIGHT ! | ui-super-heroes/src/main/webui/src/app/fight/Fight.js | ui-super-heroes/src/main/webui/src/app/fight/Fight.js:154 | POST /api/fights, then the list is reloaded | ui-super-heroes/src/main/webui/src/app/fight/Fight.js::fight |
| NARRATE THE FIGHT | ui-super-heroes/src/main/webui/src/app/fight/Fight.js | ui-super-heroes/src/main/webui/src/app/fight/Fight.js:162 | POST /api/fights/narrate | ui-super-heroes/src/main/webui/src/app/fight/Fight.js::narrate |
| GENERATE NARRATION IMAGE | ui-super-heroes/src/main/webui/src/app/fight/Fight.js | ui-super-heroes/src/main/webui/src/app/fight/Fight.js:167 | POST /api/fights/narrate/image | ui-super-heroes/src/main/webui/src/app/fight/Fight.js::createImage |
| Hero card (Click for more info) | ui-super-heroes/src/main/webui/src/app/fight/Fight.js | ui-super-heroes/src/main/webui/src/app/fight/Fight.js:80 | flips the card | ui-super-heroes/src/main/webui/src/app/shared/card-flip.js::flipCard |
| Location card | ui-super-heroes/src/main/webui/src/app/fight/Fight.js | ui-super-heroes/src/main/webui/src/app/fight/Fight.js:123 | flips the card | ui-super-heroes/src/main/webui/src/app/shared/card-flip.js::flipCard |
| Narration card | ui-super-heroes/src/main/webui/src/app/fight/Fight.js | ui-super-heroes/src/main/webui/src/app/fight/Fight.js:170 | flips the card | ui-super-heroes/src/main/webui/src/app/shared/card-flip.js::flipCard |
| Villain card (Click for more info) | ui-super-heroes/src/main/webui/src/app/fight/Fight.js | ui-super-heroes/src/main/webui/src/app/fight/Fight.js:184 | flips the card | ui-super-heroes/src/main/webui/src/app/shared/card-flip.js::flipCard |
| Previous | ui-super-heroes/src/main/webui/src/app/App.js | ui-super-heroes/src/main/webui/src/app/App.js:47 | GET /api/fights with the previous page |  |
| Next | ui-super-heroes/src/main/webui/src/app/App.js | ui-super-heroes/src/main/webui/src/app/App.js:59 | GET /api/fights with the next page |  |
| {location name} | ui-super-heroes/src/main/webui/src/app/fight-list/FightList.js | ui-super-heroes/src/main/webui/src/app/fight-list/FightList.js:21 | opens the picture of the location |  |
| Filter Heroes | rest-heroes/src/main/resources/templates/UIResource/index.html | rest-heroes/src/main/resources/templates/UIResource/index.html:89 | GET /?name_filter={text} | rest-heroes/src/main/resources/templates/UIResource/index.html::performSearch |
| Filter by name (Enter) | rest-heroes/src/main/resources/templates/UIResource/index.html | rest-heroes/src/main/resources/templates/UIResource/index.html:22 | clicks Filter Heroes |  |
| Show less, Show more | rest-heroes/src/main/resources/templates/UIResource/index.html | rest-heroes/src/main/resources/templates/UIResource/index.html:131 | hides or shows the powers | rest-heroes/src/main/resources/templates/UIResource/index.html::togglePowersExpandCollapse |
| {hero picture} | rest-heroes/src/main/resources/templates/UIResource/index.html | rest-heroes/src/main/resources/templates/UIResource/index.html:119 | opens the picture in a new tab |  |
| Filter Villains | rest-villains/src/main/resources/templates/UIResource/index.html | rest-villains/src/main/resources/templates/UIResource/index.html:89 | GET /?name_filter={text} | rest-villains/src/main/resources/templates/UIResource/index.html::performSearch |
| Filter by name (Enter) | rest-villains/src/main/resources/templates/UIResource/index.html | rest-villains/src/main/resources/templates/UIResource/index.html:22 | clicks Filter Villains |  |
| Show less, Show more | rest-villains/src/main/resources/templates/UIResource/index.html | rest-villains/src/main/resources/templates/UIResource/index.html:131 | hides or shows the powers | rest-villains/src/main/resources/templates/UIResource/index.html::togglePowersExpandCollapse |
| {villain picture} | rest-villains/src/main/resources/templates/UIResource/index.html | rest-villains/src/main/resources/templates/UIResource/index.html:119 | opens the picture in a new tab |  |

### main

| module | symbol | how | at |
| --- | --- | --- | --- |
| Quarkus Sample :: Super-Heroes :: User Interface :: React Frontend | ui-super-heroes/src/main/webui/src/index.js | entry of react-scripts; renders App into #root |  |
| io.quarkus.sample:super-heroes | .github/calculateModules.java::calculateModules.main | run with jbang by the image workflow, on a schedule | .github/workflows/build-push-container-images.yml:101 |

### hook

| module | symbol | at | runs |
| --- | --- | --- | --- |
| io.quarkus.sample.super-heroes:rest-villains | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/VillainApplicationLifeCycle.java::VillainApplicationLifeCycle.onStart | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/VillainApplicationLifeCycle.java:16 | at the start of the application; it only logs |
| io.quarkus.sample.super-heroes:rest-villains | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/VillainApplicationLifeCycle.java::VillainApplicationLifeCycle.onStop | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/VillainApplicationLifeCycle.java:25 | at the stop of the application; it only logs |
| io.quarkus.sample.super-heroes:rest-fights | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/health/PingFightResourceHealthCheck.java::PingFightResourceHealthCheck.call | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/health/PingFightResourceHealthCheck.java:14 | at every liveness request of the health extension |
| io.quarkus.sample.super-heroes:rest-heroes | rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/health/PingHeroResourceHealthCheck.java::PingHeroResourceHealthCheck.call | rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/health/PingHeroResourceHealthCheck.java:12 | at every liveness request of the health extension |
| io.quarkus.sample.super-heroes:rest-villains | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/health/PingVillainResourceHealthCheck.java::PingVillainResourceHealthCheck.call | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/health/PingVillainResourceHealthCheck.java:14 | at every liveness request of the health extension |
| io.quarkus.sample.super-heroes:rest-fights | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/NotFoundExceptionMapper.java::NotFoundExceptionMapper | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/NotFoundExceptionMapper.java::NotFoundExceptionMapper | when a route throws NotFoundException |

### scheduled

| module | what | symbol | at | every |
| --- | --- | --- | --- | --- |
| io.quarkus.sample:super-heroes | Build and Push Container images | .github/workflows/build-push-container-images.yml | .github/workflows/build-push-container-images.yml:12 | day at 00:00 UTC |

### event

| module | what | at | handler | runs_in |
| --- | --- | --- | --- | --- |
| io.quarkus.sample.super-heroes:event-statistics | a fight on the Kafka topic fights | event-statistics/src/main/java/io/quarkus/sample/superheroes/statistics/listener/SuperStats.java:59 | event-statistics/src/main/java/io/quarkus/sample/superheroes/statistics/listener/SuperStats.java::SuperStats.processFight |  |
|  | Basic build and test, on a push to main, a pull request, a merge group or by hand | .github/workflows/simple-build-test.yml:3 |  | Github Actions |
|  | Build and Push Container images, by hand | .github/workflows/build-push-container-images.yml:10 |  | Github Actions |
|  | Create deploy resources, called by the image workflow or by hand | .github/workflows/create-deploy-resources.yml:7 |  | Github Actions |
|  | Deploy documentation site, after a run of Basic build and test on main, or by hand | .github/workflows/deploy-docs-site.yml:4 |  | Github Actions |
|  | Sonar scan, after a run of Basic build and test on main, or by hand | .github/workflows/sonar-scan.yml:9 |  | Github Actions |
|  | Quarkus ecosystem CI, by hand or when the repository is starred | .github/workflows/quarkus-snapshot.yaml:2 |  | Github Actions |
|  | Dependabot auto-merge, on a pull request to main | .github/workflows/dependabot-automerge.yml:4 |  | Github Actions |
|  | Delete Calling job's artifacts, on a repository dispatch | .github/workflows/delete-artifacts.yml:3 |  | Github Actions |
|  | Azure Static Web Apps CI/CD, by hand; the conditions of its jobs never hold | .github/workflows/azure-static-web-apps-orange-rock-0d20a680f.yml:4 |  | Github Actions |

### test

| module | at | runner | needs | drives |
| --- | --- | --- | --- | --- |
| io.quarkus.sample.super-heroes:event-statistics | event-statistics/src/test/java/io/quarkus/sample/superheroes/statistics/endpoint/WebSocketsIT.java:70 | maven-failsafe | the packaged application, Kafka and Apicurio from Dev Services |  |
| io.quarkus.sample.super-heroes:event-statistics | event-statistics/src/test/java/io/quarkus/sample/superheroes/statistics/endpoint/WebSocketsTests.java:45 | maven-surefire |  |  |
| io.quarkus.sample.super-heroes:event-statistics | event-statistics/src/test/java/io/quarkus/sample/superheroes/statistics/listener/RankingTests.java:12 | maven-surefire |  |  |
| io.quarkus.sample.super-heroes:event-statistics | event-statistics/src/test/java/io/quarkus/sample/superheroes/statistics/listener/SuperStatsTests.java:35 | maven-surefire |  |  |
| io.quarkus.sample.super-heroes:event-statistics | event-statistics/src/test/java/io/quarkus/sample/superheroes/statistics/listener/TeamStatsTests.java:15 | maven-surefire |  |  |
| io.quarkus.sample.super-heroes:grpc-locations | grpc-locations/src/test/kotlin/io/quarkus/sample/superheroes/location/ContractVerificationTests.kt:27 | maven-surefire |  |  |
| io.quarkus.sample.super-heroes:grpc-locations | grpc-locations/src/test/kotlin/io/quarkus/sample/superheroes/location/LocationTypeTests.kt:8 | maven-surefire |  |  |
| io.quarkus.sample.super-heroes:grpc-locations | grpc-locations/src/test/kotlin/io/quarkus/sample/superheroes/location/grpc/LocationGrpcServiceIT.kt:24 | maven-failsafe |  |  |
| io.quarkus.sample.super-heroes:grpc-locations | grpc-locations/src/test/kotlin/io/quarkus/sample/superheroes/location/grpc/LocationGrpcServiceTests.kt:22 | maven-surefire |  |  |
| io.quarkus.sample.super-heroes:grpc-locations | grpc-locations/src/test/kotlin/io/quarkus/sample/superheroes/location/mapping/LocationMapperTests.kt:9 | maven-surefire |  |  |
| io.quarkus.sample.super-heroes:grpc-locations | grpc-locations/src/test/kotlin/io/quarkus/sample/superheroes/location/repository/LocationRepositoryTests.kt:13 | maven-surefire |  |  |
| io.quarkus.sample.super-heroes:grpc-locations | grpc-locations/src/test/kotlin/io/quarkus/sample/superheroes/location/service/LocationServiceTests.kt:16 | maven-surefire |  |  |
| io.quarkus.sample.super-heroes:rest-fights | rest-fights/src/test/java/io/quarkus/sample/superheroes/fight/ContractVerificationTests.java:39 | maven-surefire |  |  |
| io.quarkus.sample.super-heroes:rest-fights | rest-fights/src/test/java/io/quarkus/sample/superheroes/fight/client/HeaderPropagationTests.java:38 | maven-surefire |  |  |
| io.quarkus.sample.super-heroes:rest-fights | rest-fights/src/test/java/io/quarkus/sample/superheroes/fight/client/HeroClientTests.java:38 | maven-surefire |  |  |
| io.quarkus.sample.super-heroes:rest-fights | rest-fights/src/test/java/io/quarkus/sample/superheroes/fight/client/LocationClientTests.java:36 | maven-surefire |  |  |
| io.quarkus.sample.super-heroes:rest-fights | rest-fights/src/test/java/io/quarkus/sample/superheroes/fight/client/VillainClientTests.java:38 | maven-surefire |  |  |
| io.quarkus.sample.super-heroes:rest-fights | rest-fights/src/test/java/io/quarkus/sample/superheroes/fight/mapping/FightMapperTests.java:14 | maven-surefire |  |  |
| io.quarkus.sample.super-heroes:rest-fights | rest-fights/src/test/java/io/quarkus/sample/superheroes/fight/mapping/ImageGenerationRequestMapperTests.java:11 | maven-surefire |  |  |
| io.quarkus.sample.super-heroes:rest-fights | rest-fights/src/test/java/io/quarkus/sample/superheroes/fight/mapping/LocationMapperTests.java:11 | maven-surefire |  |  |
| io.quarkus.sample.super-heroes:rest-fights | rest-fights/src/test/java/io/quarkus/sample/superheroes/fight/rest/FightResourceIT.java:102 | maven-failsafe |  |  |
| io.quarkus.sample.super-heroes:rest-fights | rest-fights/src/test/java/io/quarkus/sample/superheroes/fight/rest/FightResourceTests.java:42 | maven-surefire |  |  |
| io.quarkus.sample.super-heroes:rest-fights | rest-fights/src/test/java/io/quarkus/sample/superheroes/fight/service/FightServiceConsumerContractTests.java:83 | maven-surefire |  |  |
| io.quarkus.sample.super-heroes:rest-fights | rest-fights/src/test/java/io/quarkus/sample/superheroes/fight/service/FightServiceTests.java:60 | maven-surefire |  |  |
| io.quarkus.sample.super-heroes:rest-heroes | rest-heroes/src/test/java/io/quarkus/sample/superheroes/hero/ContractVerificationTests.java:36 | maven-surefire |  |  |
| io.quarkus.sample.super-heroes:rest-heroes | rest-heroes/src/test/java/io/quarkus/sample/superheroes/hero/mapping/HeroMapperTests.java:16 | maven-surefire |  |  |
| io.quarkus.sample.super-heroes:rest-heroes | rest-heroes/src/test/java/io/quarkus/sample/superheroes/hero/repository/HeroRepositoryTests.java:20 | maven-surefire |  |  |
| io.quarkus.sample.super-heroes:rest-heroes | rest-heroes/src/test/java/io/quarkus/sample/superheroes/hero/rest/HeroResourceIT.java:29 | maven-failsafe |  |  |
| io.quarkus.sample.super-heroes:rest-heroes | rest-heroes/src/test/java/io/quarkus/sample/superheroes/hero/rest/HeroResourceTests.java:34 | maven-surefire |  |  |
| io.quarkus.sample.super-heroes:rest-heroes | rest-heroes/src/test/java/io/quarkus/sample/superheroes/hero/rest/UIResourceIT.java:6 | maven-failsafe |  | Playwright |
| io.quarkus.sample.super-heroes:rest-heroes | rest-heroes/src/test/java/io/quarkus/sample/superheroes/hero/rest/UIResourceTests.java:30 | maven-surefire |  | Playwright |
| io.quarkus.sample.super-heroes:rest-heroes | rest-heroes/src/test/java/io/quarkus/sample/superheroes/hero/service/HeroServiceTests.java:34 | maven-surefire |  |  |
| io.quarkus.sample.super-heroes:rest-narration | rest-narration/src/test/java/io/quarkus/sample/superheroes/narration/ContractVerificationTests.java:26 | maven-surefire |  |  |
| io.quarkus.sample.super-heroes:rest-narration | rest-narration/src/test/java/io/quarkus/sample/superheroes/narration/mapping/NarrationMapperTests.java:15 | maven-surefire |  |  |
| io.quarkus.sample.super-heroes:rest-narration | rest-narration/src/test/java/io/quarkus/sample/superheroes/narration/rest/NarrationResourceIT.java:39 | maven-failsafe |  |  |
| io.quarkus.sample.super-heroes:rest-narration | rest-narration/src/test/java/io/quarkus/sample/superheroes/narration/rest/NarrationResourceTest.java:28 | maven-surefire |  |  |
| io.quarkus.sample.super-heroes:rest-narration | rest-narration/src/test/java/io/quarkus/sample/superheroes/narration/service/ImageGenerationServiceTests.java:21 | maven-surefire |  |  |
| io.quarkus.sample.super-heroes:rest-narration | rest-narration/src/test/java/io/quarkus/sample/superheroes/narration/service/NarrationServiceDisabledTests.java:21 | maven-surefire |  |  |
| io.quarkus.sample.super-heroes:rest-narration | rest-narration/src/test/java/io/quarkus/sample/superheroes/narration/service/NarrationServiceTests.java:29 | maven-surefire |  |  |
| io.quarkus.sample.super-heroes:rest-villains | rest-villains/src/test/java/io/quarkus/sample/superheroes/villain/ContractVerificationTests.java:33 | maven-surefire |  |  |
| io.quarkus.sample.super-heroes:rest-villains | rest-villains/src/test/java/io/quarkus/sample/superheroes/villain/VillainTests.java:17 | maven-surefire |  |  |
| io.quarkus.sample.super-heroes:rest-villains | rest-villains/src/test/java/io/quarkus/sample/superheroes/villain/mapping/VillainMapperTests.java:16 | maven-surefire |  |  |
| io.quarkus.sample.super-heroes:rest-villains | rest-villains/src/test/java/io/quarkus/sample/superheroes/villain/rest/UIResourceIT.java:6 | maven-failsafe |  | Playwright |
| io.quarkus.sample.super-heroes:rest-villains | rest-villains/src/test/java/io/quarkus/sample/superheroes/villain/rest/UIResourceTests.java:34 | maven-surefire |  | Playwright |
| io.quarkus.sample.super-heroes:rest-villains | rest-villains/src/test/java/io/quarkus/sample/superheroes/villain/rest/VillainResourceIT.java:30 | maven-failsafe |  |  |
| io.quarkus.sample.super-heroes:rest-villains | rest-villains/src/test/java/io/quarkus/sample/superheroes/villain/rest/VillainResourceTests.java:37 | maven-surefire |  |  |
| io.quarkus.sample.super-heroes:rest-villains | rest-villains/src/test/java/io/quarkus/sample/superheroes/villain/service/VillainServiceTests.java:36 | maven-surefire |  |  |
| io.quarkus.sample.super-heroes:ui-super-heroes | ui-super-heroes/src/test/java/io/quarkus/sample/superheroes/ui/AllWebUITest.java:12 | maven-surefire |  | the test script of the front end, through Quinoa |
| io.quarkus.sample.super-heroes:ui-super-heroes | ui-super-heroes/src/test/java/io/quarkus/sample/superheroes/ui/EnvResourceIT.java:11 | maven-failsafe |  |  |
| io.quarkus.sample.super-heroes:ui-super-heroes | ui-super-heroes/src/test/java/io/quarkus/sample/superheroes/ui/EnvResourceTests.java:19 | maven-surefire |  |  |
| io.quarkus.sample.super-heroes:ui-super-heroes | ui-super-heroes/src/test/java/io/quarkus/sample/superheroes/ui/WebUIIT.java:11 | maven-failsafe |  | Playwright |
| io.quarkus.sample.super-heroes:ui-super-heroes | ui-super-heroes/src/test/java/io/quarkus/sample/superheroes/ui/WebUITests.java:44 | maven-surefire |  | Playwright |
| Quarkus Sample :: Super-Heroes :: User Interface :: React Frontend | ui-super-heroes/src/main/webui/src/app/App.test.js:47 | jest |  |  |
| Quarkus Sample :: Super-Heroes :: User Interface :: React Frontend | ui-super-heroes/src/main/webui/src/app/fight/Fight.test.js:53 | jest |  |  |
| Quarkus Sample :: Super-Heroes :: User Interface :: React Frontend | ui-super-heroes/src/main/webui/src/app/fight-list/FightList.test.js:28 | jest |  |  |
| Quarkus Sample :: Super-Heroes :: User Interface :: React Frontend | ui-super-heroes/src/main/webui/src/app/shared/api/fight-service.test.js:100 | jest |  |  |
| io.quarkus.sample.super-heroes:jmeter-scripts | scripts/jmeter/src/test/jmeter/fight.jmx:4 | jmeter |  |  |

### load_test

| module | at | runner |
| --- | --- | --- |
| io.quarkus.sample.super-heroes:rest-fights | rest-fights/hyperfoil/get-fights.hf.yml:12 | hyperfoil |
| io.quarkus.sample.super-heroes:rest-fights | rest-fights/hyperfoil/get-random-fighters.hf.yml:12 | hyperfoil |
| io.quarkus.sample.super-heroes:rest-fights | rest-fights/hyperfoil/get-random-location.hf.yml:12 | hyperfoil |
| io.quarkus.sample.super-heroes:rest-fights | rest-fights/hyperfoil/narrate-fight.hf.yml:20 | hyperfoil |
| io.quarkus.sample.super-heroes:rest-fights | rest-fights/hyperfoil/perform-fight.hf.yml:18 | hyperfoil |
| io.quarkus.sample.super-heroes:rest-heroes | rest-heroes/hyperfoil/get-all-heroes.hf.yml:12 | hyperfoil |
| io.quarkus.sample.super-heroes:rest-heroes | rest-heroes/hyperfoil/get-random-hero.hf.yml:12 | hyperfoil |
| io.quarkus.sample.super-heroes:rest-villains | rest-villains/hyperfoil/get-all-villains.hf.yml:12 | hyperfoil |
| io.quarkus.sample.super-heroes:rest-villains | rest-villains/hyperfoil/get-random-villain.hf.yml:12 | hyperfoil |

## 10. Routes and their callers

| module | method | path | from | caller | handler | address | called_from | resolves_to | built_at | also_at |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| io.quarkus.sample.super-heroes:rest-fights | GET | /api/fights | Quarkus Sample :: Super-Heroes :: User Interface :: React Frontend | ui-super-heroes/src/main/webui/src/app/shared/api/fight-service.js:41 | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/FightResource.java::FightResource.getAllFights | ${basePath}/api/fights | ui-super-heroes/src/main/webui/src/app/App.js:13 |  |  |  |
| io.quarkus.sample.super-heroes:rest-fights | POST | /api/fights | Quarkus Sample :: Super-Heroes :: User Interface :: React Frontend | ui-super-heroes/src/main/webui/src/app/shared/api/fight-service.js:57 | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/FightResource.java::FightResource.performFight | ${basePath}/api/fights | ui-super-heroes/src/main/webui/src/app/fight/Fight.js:58 |  |  |  |
| io.quarkus.sample.super-heroes:rest-fights | GET | /api/fights/randomlocation | Quarkus Sample :: Super-Heroes :: User Interface :: React Frontend | ui-super-heroes/src/main/webui/src/app/shared/api/fight-service.js:71 | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/FightResource.java::FightResource.getRandomLocation | ${basePath}/api/fights/randomlocation | ui-super-heroes/src/main/webui/src/app/fight/Fight.js:40 |  |  |  |
| io.quarkus.sample.super-heroes:rest-fights | GET | /api/fights/randomfighters | Quarkus Sample :: Super-Heroes :: User Interface :: React Frontend | ui-super-heroes/src/main/webui/src/app/shared/api/fight-service.js:90 | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/FightResource.java::FightResource.getRandomFighters | ${basePath}/api/fights/randomfighters | ui-super-heroes/src/main/webui/src/app/fight/Fight.js:17 |  |  |  |
| io.quarkus.sample.super-heroes:rest-fights | POST | /api/fights/narrate | Quarkus Sample :: Super-Heroes :: User Interface :: React Frontend | ui-super-heroes/src/main/webui/src/app/shared/api/fight-service.js:114 | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/FightResource.java::FightResource.narrateFight | ${basePath}/api/fights/narrate | ui-super-heroes/src/main/webui/src/app/fight/Fight.js:26 |  |  |  |
| io.quarkus.sample.super-heroes:rest-fights | POST | /api/fights/narrate/image | Quarkus Sample :: Super-Heroes :: User Interface :: React Frontend | ui-super-heroes/src/main/webui/src/app/shared/api/fight-service.js:141 | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/FightResource.java::FightResource.generateImageFromNarration | ${basePath}/api/fights/narrate/image | ui-super-heroes/src/main/webui/src/app/fight/Fight.js:32 |  |  |  |
| io.quarkus.sample.super-heroes:ui-super-heroes | GET | /env.js | Quarkus Sample :: Super-Heroes :: User Interface :: React Frontend | ui-super-heroes/src/main/webui/public/index.html:20 | ui-super-heroes/src/main/java/io/quarkus/sample/superheroes/ui/EnvResource.java::EnvResource.getConfig | env.js |  |  |  |  |
| io.quarkus.sample.super-heroes:rest-heroes | GET | /api/heroes/random | io.quarkus.sample.super-heroes:rest-fights | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/client/HeroClient.java:41 | rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/rest/HeroResource.java::HeroResource.getRandomHero | stork://hero-service/api/heroes/random |  | rest-heroes:8083 | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/client/HeroRestClient.java:31 |  |
| io.quarkus.sample.super-heroes:rest-heroes | GET | /api/heroes/hello | io.quarkus.sample.super-heroes:rest-fights | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/client/HeroClient.java:52 | rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/rest/HelloHeroResource.java::HelloHeroResource.hello | stork://hero-service/api/heroes/hello |  | rest-heroes:8083 | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/client/HeroRestClient.java:39 |  |
| io.quarkus.sample.super-heroes:rest-villains | GET | /api/villains/random | io.quarkus.sample.super-heroes:rest-fights | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/client/VillainClient.java:53 | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/rest/VillainResource.java::VillainResource.getRandomVillain | stork://villain-service/api/villains/random |  | rest-villains:8084 | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/client/VillainClient.java:39 |  |
| io.quarkus.sample.super-heroes:rest-villains | GET | /api/villains/hello | io.quarkus.sample.super-heroes:rest-fights | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/client/VillainClient.java:70 | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/rest/HelloVillainResource.java::HelloVillainResource.hello | stork://villain-service/api/villains/hello |  | rest-villains:8084 | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/client/VillainClient.java:39 |  |
| io.quarkus.sample.super-heroes:rest-narration | POST | /api/narration | io.quarkus.sample.super-heroes:rest-fights | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/service/FightService.java:285 | rest-narration/src/main/java/io/quarkus/sample/superheroes/narration/rest/NarrationResource.java::NarrationResource.narrate | stork://narration-service/api/narration |  | rest-narration:8087 | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/client/NarrationClient.java:24 |  |
| io.quarkus.sample.super-heroes:rest-narration | POST | /api/narration/image | io.quarkus.sample.super-heroes:rest-fights | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/service/FightService.java:296 | rest-narration/src/main/java/io/quarkus/sample/superheroes/narration/rest/NarrationResource.java::NarrationResource.generateImageFromNarration | stork://narration-service/api/narration/image |  | rest-narration:8087 | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/client/NarrationClient.java:40 |  |
| io.quarkus.sample.super-heroes:rest-narration | GET | /api/narration/hello | io.quarkus.sample.super-heroes:rest-fights | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/service/FightService.java:169 | rest-narration/src/main/java/io/quarkus/sample/superheroes/narration/rest/HelloNarrationResource.java::HelloNarrationResource.hello | stork://narration-service/api/narration/hello |  | rest-narration:8087 | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/client/NarrationClient.java:51 |  |
| io.quarkus.sample.super-heroes:grpc-locations | GRPC | /Locations/GetRandomLocation | io.quarkus.sample.super-heroes:rest-fights | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/client/LocationClient.java:46 | grpc-locations/src/main/kotlin/io/quarkus/sample/superheroes/location/grpc/LocationGrpcService.kt::LocationGrpcService.getRandomLocation | quarkus.grpc.clients.locations |  | grpc-locations:8089 | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/client/LocationClient.java:34 |  |
| io.quarkus.sample.super-heroes:grpc-locations | GRPC | /Locations/Hello | io.quarkus.sample.super-heroes:rest-fights | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/client/LocationClient.java:56 | grpc-locations/src/main/kotlin/io/quarkus/sample/superheroes/location/grpc/LocationGrpcService.kt::LocationGrpcService.hello | quarkus.grpc.clients.locations |  | grpc-locations:8089 | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/client/LocationClient.java:34 |  |
| io.quarkus.sample.super-heroes:event-statistics | WS | /stats/winners | io.quarkus.sample.super-heroes:event-statistics | event-statistics/src/main/resources/META-INF/resources/index.html:84 | event-statistics/src/main/java/io/quarkus/sample/superheroes/statistics/endpoint/EventStatsWebSocket.java::EventStatsWebSocket.onOpen |  |  |  |  |  |
| io.quarkus.sample.super-heroes:event-statistics | WS | /stats/team | io.quarkus.sample.super-heroes:event-statistics | event-statistics/src/main/resources/META-INF/resources/index.html:89 | event-statistics/src/main/java/io/quarkus/sample/superheroes/statistics/endpoint/EventStatsWebSocket.java::EventStatsWebSocket.onOpen |  |  |  |  |  |
| io.quarkus.sample.super-heroes:rest-heroes | GET | / | io.quarkus.sample.super-heroes:rest-heroes | rest-heroes/src/main/resources/templates/UIResource/index.html:34 | rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/rest/UIResource.java::UIResource.get |  |  |  |  |  |
| io.quarkus.sample.super-heroes:rest-villains | GET | / | io.quarkus.sample.super-heroes:rest-villains | rest-villains/src/main/resources/templates/UIResource/index.html:34 | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/rest/UIResource.java::UIResource.get |  |  |  |  |  |
| io.quarkus.sample.super-heroes:rest-fights | GET | /api/fights/randomfighters | io.quarkus.sample.super-heroes:jmeter-scripts | scripts/jmeter/src/test/jmeter/fight.jmx:39 | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/FightResource.java::FightResource.getRandomFighters |  |  |  |  | scripts/jmeter/src/test/jmeter/fight.jmx:100, scripts/jmeter/src/test/jmeter/fight.jmx:161, scripts/jmeter/src/test/jmeter/fight.jmx:222, scripts/jmeter/src/test/jmeter/fight.jmx:283 |
| io.quarkus.sample.super-heroes:rest-fights | POST | /api/fights | io.quarkus.sample.super-heroes:jmeter-scripts | scripts/jmeter/src/test/jmeter/fight.jmx:354 | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/FightResource.java::FightResource.performFight |  |  |  |  |  |
| io.quarkus.sample.super-heroes:rest-fights | GET | /api/fights | io.quarkus.sample.super-heroes:rest-fights | rest-fights/hyperfoil/get-fights.hf.yml:30 | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/FightResource.java::FightResource.getAllFights |  |  |  |  |  |
| io.quarkus.sample.super-heroes:rest-fights | GET | /api/fights/randomfighters | io.quarkus.sample.super-heroes:rest-fights | rest-fights/hyperfoil/get-random-fighters.hf.yml:30 | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/FightResource.java::FightResource.getRandomFighters |  |  |  |  |  |
| io.quarkus.sample.super-heroes:rest-fights | GET | /api/fights/randomlocation | io.quarkus.sample.super-heroes:rest-fights | rest-fights/hyperfoil/get-random-location.hf.yml:30 | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/FightResource.java::FightResource.getRandomLocation |  |  |  |  |  |
| io.quarkus.sample.super-heroes:rest-fights | GET | /api/fights/randomfighters | io.quarkus.sample.super-heroes:rest-fights | rest-fights/hyperfoil/perform-fight.hf.yml:37 | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/FightResource.java::FightResource.getRandomFighters |  |  |  |  | rest-fights/hyperfoil/perform-fight.hf.yml:92 |
| io.quarkus.sample.super-heroes:rest-fights | GET | /api/fights/randomlocation | io.quarkus.sample.super-heroes:rest-fights | rest-fights/hyperfoil/perform-fight.hf.yml:58 | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/FightResource.java::FightResource.getRandomLocation |  |  |  |  | rest-fights/hyperfoil/perform-fight.hf.yml:97 |
| io.quarkus.sample.super-heroes:rest-fights | POST | /api/fights | io.quarkus.sample.super-heroes:rest-fights | rest-fights/hyperfoil/perform-fight.hf.yml:77 | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/FightResource.java::FightResource.performFight |  |  |  |  |  |
| io.quarkus.sample.super-heroes:rest-fights | GET | /api/fights/randomfighters | io.quarkus.sample.super-heroes:rest-fights | rest-fights/hyperfoil/narrate-fight.hf.yml:39 | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/FightResource.java::FightResource.getRandomFighters |  |  |  |  | rest-fights/hyperfoil/narrate-fight.hf.yml:114 |
| io.quarkus.sample.super-heroes:rest-fights | GET | /api/fights/randomlocation | io.quarkus.sample.super-heroes:rest-fights | rest-fights/hyperfoil/narrate-fight.hf.yml:60 | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/FightResource.java::FightResource.getRandomLocation |  |  |  |  | rest-fights/hyperfoil/narrate-fight.hf.yml:119 |
| io.quarkus.sample.super-heroes:rest-fights | POST | /api/fights | io.quarkus.sample.super-heroes:rest-fights | rest-fights/hyperfoil/narrate-fight.hf.yml:79 | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/FightResource.java::FightResource.performFight |  |  |  |  |  |
| io.quarkus.sample.super-heroes:rest-fights | POST | /api/fights/narrate | io.quarkus.sample.super-heroes:rest-fights | rest-fights/hyperfoil/narrate-fight.hf.yml:99 | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/rest/FightResource.java::FightResource.narrateFight |  |  |  |  |  |
| io.quarkus.sample.super-heroes:rest-heroes | GET | /api/heroes | io.quarkus.sample.super-heroes:rest-heroes | rest-heroes/hyperfoil/get-all-heroes.hf.yml:30 | rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/rest/HeroResource.java::HeroResource.getAllHeroes |  |  |  |  |  |
| io.quarkus.sample.super-heroes:rest-heroes | GET | /api/heroes/random | io.quarkus.sample.super-heroes:rest-heroes | rest-heroes/hyperfoil/get-random-hero.hf.yml:30 | rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/rest/HeroResource.java::HeroResource.getRandomHero |  |  |  |  |  |
| io.quarkus.sample.super-heroes:rest-villains | GET | /api/villains | io.quarkus.sample.super-heroes:rest-villains | rest-villains/hyperfoil/get-all-villains.hf.yml:30 | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/rest/VillainResource.java::VillainResource.getAllVillains |  |  |  |  |  |
| io.quarkus.sample.super-heroes:rest-villains | GET | /api/villains/random | io.quarkus.sample.super-heroes:rest-villains | rest-villains/hyperfoil/get-random-villain.hf.yml:30 | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/rest/VillainResource.java::VillainResource.getRandomVillain |  |  |  |  |  |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| openai | chat completion with the prompt of the fight, where quarkus.langchain4j.openai.enable-integration is on; sent by the LangChain4j extension | rest-narration/src/main/java/io/quarkus/sample/superheroes/narration/service/NarrationService.java:68 |
| openai | image generation with the narration and the two picture addresses, where the integration is on; sent by the LangChain4j extension | rest-narration/src/main/java/io/quarkus/sample/superheroes/narration/service/ImageGenerationService.java:39 |
| apache_kafka | message on the topic fights | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/service/FightService.java:305 |
| apache_kafka | reads the topic fights, from the earliest message | event-statistics/src/main/java/io/quarkus/sample/superheroes/statistics/listener/SuperStats.java:59 |
| apicurio-registry | registration of the schema of the fight event by the Avro serializer | rest-fights/src/main/resources/application.properties:84 |
| apicurio-registry | lookup of the schema of the fight event by the Avro deserializer | event-statistics/src/main/docker-compose/java25.yml:12 |
| grafana.lgtm | metrics, logs and traces over OTLP HTTP; the endpoint comes from QUARKUS_OTEL_EXPORTER_OTLP_ENDPOINT | rest-fights/src/main/resources/application.properties:96 |
| grafana.lgtm | metrics, logs and traces over OTLP HTTP | rest-heroes/src/main/resources/application.yml:19 |
| grafana.lgtm | metrics, logs and traces over OTLP HTTP | rest-villains/src/main/resources/application.properties:26 |
| grafana.lgtm | metrics, logs and traces over OTLP HTTP | rest-narration/src/main/resources/application.properties:52 |
| grafana.lgtm | metrics, logs and traces over OTLP HTTP | grpc-locations/src/main/resources/application.yml:33 |
| grafana.lgtm | metrics, logs and traces over OTLP HTTP | event-statistics/src/main/resources/application.properties:26 |
| grafana.lgtm | metrics, logs and traces over OTLP HTTP; no Compose file gives it an endpoint | ui-super-heroes/src/main/resources/application.properties:27 |
| kubernetes | discovery of rest-heroes by Stork; the villain and narration services the same way at lines 17 and 21 | rest-fights/src/main/kubernetes/kubernetes.yml:13 |
| github | picture of the hero, at the address stored with the hero | ui-super-heroes/src/main/webui/src/app/fight/Fight.js:88 |
| github | picture of the location, at the address stored with the location | ui-super-heroes/src/main/webui/src/app/fight/Fight.js:127 |
| github | picture of the villain, at the address stored with the villain | ui-super-heroes/src/main/webui/src/app/fight/Fight.js:192 |
| github | pictures of the heroes | rest-heroes/src/main/resources/templates/UIResource/index.html:119 |
| github | pictures of the villains | rest-villains/src/main/resources/templates/UIResource/index.html:119 |
| github | the dashboard files, fetched by the init container | monitoring/k8s/base.yml:14 |
| cdnjs | PatternFly styles | ui-super-heroes/src/main/webui/public/index.html:10 |
| fontawesome | icon kit script | ui-super-heroes/src/main/webui/public/index.html:14 |
| cdnjs | jQuery, Bootstrap, PatternFly, C3 and D3 | event-statistics/src/main/resources/META-INF/resources/index.html:73 |
| jQuery CDN | jQuery | rest-heroes/src/main/resources/templates/UIResource/index.html:6 |
| jQuery CDN | jQuery | rest-villains/src/main/resources/templates/UIResource/index.html:6 |
| quay | push of the images | .github/workflows/build-push-container-images.yml:286 |
| quay | push of the multi-architecture manifests | .github/workflows/build-push-container-images.yml:326 |
| sonarcloud | analysis of a service | .github/workflows/sonar-scan.yml:57 |
| sonarcloud | analysis of the front end | .github/workflows/sonar-scan.yml:74 |
| github.pages | deployment of the documentation | .github/workflows/deploy-docs-site.yml:67 |
| github | repository dispatch delete_all_artifacts after publishing images | .github/workflows/build-push-container-images.yml:353 |
| github | pull request with regenerated deployment files | .github/workflows/create-deploy-resources.yml:95 |
| github | automatic approval and squash merge of Dependabot pull requests | .github/workflows/dependabot-automerge.yml:26 |
| github | deletion of build artifacts of the completed workflow run | .github/workflows/delete-artifacts.yml:20 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| fights/Fights | MongoDB collection | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/Fight.java:17, rest-fights/src/main/resources/db/changeLog.xml:9 | entità | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/service/FightService.java::FightService.persistFight, rest-fights/src/main/resources/db/changeLog.xml:11 | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/service/FightService.java::FightService.findAllFights, rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/service/FightService.java::FightService.findFights, rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/service/FightService.java::FightService.findFightById |
| heroes_database/Hero | PostgreSQL table | rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/Hero.java:16, rest-heroes/deploy/db-init/initialize-tables.sql:6 | entità | rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/service/HeroService.java::HeroService.persistHero, rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/service/HeroService.java::HeroService.replaceHero, rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/service/HeroService.java::HeroService.partialUpdateHero, rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/service/HeroService.java::HeroService.replaceAllHeroes, rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/service/HeroService.java::HeroService.deleteAllHeroes, rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/service/HeroService.java::HeroService.deleteHero, rest-heroes/src/main/resources/import.sql, rest-heroes/deploy/db-init/initialize-tables.sql | rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/repository/HeroRepository.java::HeroRepository.findRandom, rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/repository/HeroRepository.java::HeroRepository.listAllWhereNameLike, rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/service/HeroService.java::HeroService.findAllHeroes, rest-heroes/src/main/java/io/quarkus/sample/superheroes/hero/service/HeroService.java::HeroService.findHeroById |
| villains_database/Villain | PostgreSQL table | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/Villain.java:19, rest-villains/deploy/db-init/initialize-tables.sql:6 | entità | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/service/VillainService.java::VillainService.persistVillain, rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/service/VillainService.java::VillainService.replaceVillain, rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/service/VillainService.java::VillainService.partialUpdateVillain, rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/service/VillainService.java::VillainService.replaceAllVillains, rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/service/VillainService.java::VillainService.deleteAllVillains, rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/service/VillainService.java::VillainService.deleteVillain, rest-villains/src/main/resources/import.sql, rest-villains/deploy/db-init/initialize-tables.sql | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/Villain.java::Villain.findRandom, rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/Villain.java::Villain.listAllWhereNameLike, rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/service/VillainService.java::VillainService.findAllVillains, rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/service/VillainService.java::VillainService.findVillainById |
| locations_database/locations | MariaDB table | grpc-locations/src/main/kotlin/io/quarkus/sample/superheroes/location/Location.kt:15, grpc-locations/deploy/db-init/initialize-tables.sql:3 | entità | grpc-locations/src/main/kotlin/io/quarkus/sample/superheroes/location/service/LocationService.kt::LocationService.deleteAllLocations, grpc-locations/src/main/kotlin/io/quarkus/sample/superheroes/location/service/LocationService.kt::LocationService.replaceAllLocations, grpc-locations/src/main/resources/import.sql, grpc-locations/deploy/db-init/initialize-tables.sql | grpc-locations/src/main/kotlin/io/quarkus/sample/superheroes/location/repository/LocationRepository.kt::LocationRepository.findRandom, grpc-locations/src/main/kotlin/io/quarkus/sample/superheroes/location/repository/LocationRepository.kt::LocationRepository.findByName, grpc-locations/src/main/kotlin/io/quarkus/sample/superheroes/location/service/LocationService.kt::LocationService.getAllLocations |
| kafka/fights | Kafka topic, Avro messages | rest-fights/src/main/resources/application.properties:83, event-statistics/src/main/resources/application.properties:12, rest-fights/src/main/avro/fight.avsc:5, event-statistics/src/main/avro/fight.avsc:5 | coda | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/service/FightService.java::FightService.persistFight | event-statistics/src/main/java/io/quarkus/sample/superheroes/statistics/listener/SuperStats.java::SuperStats.processFight |
| event-statistics memory/team-stats | in-memory channel | event-statistics/src/main/java/io/quarkus/sample/superheroes/statistics/listener/SuperStats.java:39 | coda | event-statistics/src/main/java/io/quarkus/sample/superheroes/statistics/listener/SuperStats.java::SuperStats.computeTeamStats | event-statistics/src/main/java/io/quarkus/sample/superheroes/statistics/endpoint/TeamStatsChannelHolder.java::TeamStatsChannelHolder.getTeamStats |
| event-statistics memory/winner-stats | in-memory channel | event-statistics/src/main/java/io/quarkus/sample/superheroes/statistics/listener/SuperStats.java:40 | coda | event-statistics/src/main/java/io/quarkus/sample/superheroes/statistics/listener/SuperStats.java::SuperStats.processFight | event-statistics/src/main/java/io/quarkus/sample/superheroes/statistics/endpoint/TopWinnerStatsChannelHolder.java::TopWinnerStatsChannelHolder.getWinners |
| event-statistics memory/TeamStats | counters in memory, lost at every restart and rebuilt from the topic | event-statistics/src/main/java/io/quarkus/sample/superheroes/statistics/listener/SuperStats.java:43 | entità | event-statistics/src/main/java/io/quarkus/sample/superheroes/statistics/listener/TeamStats.java::TeamStats.add | event-statistics/src/main/java/io/quarkus/sample/superheroes/statistics/listener/TeamStats.java::TeamStats.add |
| event-statistics memory/Ranking | list of the ten best in memory | event-statistics/src/main/java/io/quarkus/sample/superheroes/statistics/listener/SuperStats.java:42 | entità | event-statistics/src/main/java/io/quarkus/sample/superheroes/statistics/listener/Ranking.java::Ranking.onNewScore | event-statistics/src/main/java/io/quarkus/sample/superheroes/statistics/listener/Ranking.java::Ranking.onNewScore |

## 13. Configuration

| kind | declared_in | key | reads |
| --- | --- | --- | --- |
|  | ui-super-heroes/src/main/resources/application.properties:12, deploy/docker-compose/java25.yml:261 | api.base.url | ui-super-heroes/src/main/java/io/quarkus/sample/superheroes/ui/EnvResource.java:22 |
|  | ui-super-heroes/src/main/resources/application.properties:67, ui-super-heroes/src/main/resources/application.properties:77 | calculate.api.base.url | ui-super-heroes/src/main/java/io/quarkus/sample/superheroes/ui/EnvResource.java:25 |
|  | ui-super-heroes/src/main/java/io/quarkus/sample/superheroes/ui/EnvResource.java:39 | window.APP_CONFIG.API_BASE_URL | ui-super-heroes/src/main/webui/src/app/shared/api/fight-service.js:11 |
|  | ui-super-heroes/src/main/java/io/quarkus/sample/superheroes/ui/EnvResource.java:39 | window.APP_CONFIG.CALCULATE_API_BASE_URL | ui-super-heroes/src/main/webui/src/app/shared/api/fight-service.js:12 |
| ConfigMapping | rest-fights/src/main/resources/application.properties:67, rest-fights/src/main/resources/application.properties:32 | fight.* | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/config/FightConfig.java:9 |
|  | rest-villains/src/main/resources/application.properties:14 | villain.level.multiplier | rest-villains/src/main/java/io/quarkus/sample/superheroes/villain/config/VillainConfig.java:9 |
| one per service: 8082, 8083, 8084, 8085, 8087, 8089; the front end keeps the default | rest-fights/src/main/resources/application.properties:10, rest-heroes/src/main/resources/application.yml:31, rest-villains/src/main/resources/application.properties:5, event-statistics/src/main/resources/application.properties:4, rest-narration/src/main/resources/application.properties:38, grpc-locations/src/main/resources/application.yml:15 | quarkus.http.port |  |
|  | rest-fights/src/main/resources/application.properties:49, rest-fights/src/main/kubernetes/kubernetes.yml:13, rest-fights/src/main/kubernetes/knative.yml:13, rest-fights/src/main/kubernetes/openshift.yml:13, deploy/docker-compose/java25.yml:64 | quarkus.stork.hero-service.service-discovery |  |
|  | rest-fights/src/main/resources/application.properties:52, rest-fights/src/main/kubernetes/kubernetes.yml:17, deploy/docker-compose/java25.yml:65 | quarkus.stork.villain-service.service-discovery |  |
|  | rest-fights/src/main/resources/application.properties:55, rest-fights/src/main/kubernetes/kubernetes.yml:21, deploy/docker-compose/java25.yml:66 | quarkus.stork.narration-service.service-discovery |  |
|  | rest-fights/src/main/resources/application.properties:41, rest-fights/src/main/resources/application.properties:42, rest-fights/src/main/kubernetes/kubernetes.yml:25, deploy/docker-compose/java25.yml:67 | quarkus.grpc.clients.locations | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/client/LocationClient.java:34 |
|  | rest-fights/src/main/resources/application.properties:82 | mp.messaging.outgoing.fights | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/service/FightService.java:64 |
|  | event-statistics/src/main/resources/application.properties:11 | mp.messaging.incoming.fights | event-statistics/src/main/java/io/quarkus/sample/superheroes/statistics/listener/SuperStats.java:59 |
| the key is taken from OPENAI_API_KEY, with a default in the same line | rest-narration/src/main/resources/application.properties:8, rest-narration/src/main/resources/application.properties:26, rest-narration/src/main/resources/application.properties:30 | quarkus.langchain4j.openai |  |
|  | rest-fights/src/main/resources/application.properties:104, rest-heroes/src/main/resources/application.yml:44, rest-villains/src/main/resources/application.properties:42, rest-narration/src/main/resources/application.properties:64 | quarkus.openapi.generator.server.spec |  |
|  | rest-fights/src/main/resources/application.properties:60, rest-fights/src/main/resources/application.properties:61, ui-super-heroes/src/main/resources/application.properties:16, ui-super-heroes/src/main/resources/application.properties:17 | quarkus.microcks.devservices |  |
|  | rest-heroes/src/main/resources/application.yml:26, rest-villains/src/main/resources/application.properties:11, grpc-locations/src/main/resources/application.yml:40, deploy/docker-compose/java25.yml:132, deploy/docker-compose/java25.yml:160, deploy/docker-compose/java25.yml:209 | quarkus.hibernate-orm.schema-management.strategy |  |
|  | rest-fights/src/main/resources/application.properties:22, deploy/docker-compose/java25.yml:61, rest-fights/src/main/kubernetes/kubernetes.yml:11 | quarkus.liquibase-mongodb.migrate-at-start |  |
|  | deploy/docker-compose/java25.yml:70, rest-fights/src/main/kubernetes/kubernetes.yml:27 | quarkus.otel.exporter.otlp.endpoint |  |
| JMeter properties | scripts/jmeter/src/test/jmeter/user.properties:1, scripts/jmeter/src/test/jmeter/user.properties:6 | FIGHT_PROTOCOL, FIGHT_HOST, FIGHT_PORT, LOOPS, THREADS, RAMP | scripts/jmeter/src/test/jmeter/fight.jmx:19, scripts/jmeter/src/test/jmeter/fight.jmx:477 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | shell | runner | scope | needs | in_daodan | surface | configured_in | port | port_in | note | before | env | from_docs | whole_system | interactive | also_in | ports |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | io.quarkus.sample.super-heroes:event-statistics |  |  | event-statistics | ./mvnw, -B, clean, verify, -Dquarkus.http.host=0.0.0.0, -Dmaven.compiler.release=${{ matrix.java }} | ci | dichiarato | .github/workflows/simple-build-test.yml:98 | ./mvnw -B clean verify | Runs the unit tests with Surefire and the integration tests with Failsafe on the JVM. | yes | maven | integration | `{"tools": [{"name": "java 25", "at": ".github/workflows/simple-build-test.yml:89"}, {"name": "docker", "at": "docs/src/main/resources/content/running-locally.md:62"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | io.quarkus.sample.super-heroes:rest-fights |  |  | rest-fights | ./mvnw, -B, clean, verify, -Dquarkus.http.host=0.0.0.0, -Dmaven.compiler.release=${{ matrix.java }} | ci | dichiarato | .github/workflows/simple-build-test.yml:98 | ./mvnw -B clean verify | Runs the unit, contract and integration tests on the JVM. | yes | maven | integration | `{"tools": [{"name": "java 25", "at": ".github/workflows/simple-build-test.yml:89"}, {"name": "docker", "at": "docs/src/main/resources/content/running-locally.md:62"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | io.quarkus.sample.super-heroes:rest-heroes |  |  | rest-heroes | ./mvnw, -B, clean, verify, -Dquarkus.http.host=0.0.0.0, -Dmaven.compiler.release=${{ matrix.java }} | ci | dichiarato | .github/workflows/simple-build-test.yml:98 | ./mvnw -B clean verify | Runs the unit, contract and integration tests on the JVM; the Playwright tests of the page run in it too. | yes | maven | integration | `{"tools": [{"name": "java 25", "at": ".github/workflows/simple-build-test.yml:89"}, {"name": "docker", "at": "docs/src/main/resources/content/running-locally.md:62"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | io.quarkus.sample.super-heroes:rest-villains |  |  | rest-villains | ./mvnw, -B, clean, verify, -Dquarkus.http.host=0.0.0.0, -Dmaven.compiler.release=${{ matrix.java }} | ci | dichiarato | .github/workflows/simple-build-test.yml:98 | ./mvnw -B clean verify | Runs the unit, contract and integration tests on the JVM; the Playwright tests of the page run in it too. | yes | maven | integration | `{"tools": [{"name": "java 25", "at": ".github/workflows/simple-build-test.yml:89"}, {"name": "docker", "at": "docs/src/main/resources/content/running-locally.md:62"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | io.quarkus.sample.super-heroes:rest-narration |  |  | rest-narration | ./mvnw, -B, clean, verify, -Dquarkus.http.host=0.0.0.0, -Dmaven.compiler.release=${{ matrix.java }} | ci | dichiarato | .github/workflows/simple-build-test.yml:98 | ./mvnw -B clean verify | Runs the unit, contract and integration tests on the JVM, with WireMock in place of OpenAI. | yes | maven | integration | `{"tools": [{"name": "java 25", "at": ".github/workflows/simple-build-test.yml:89"}, {"name": "docker", "at": "docs/src/main/resources/content/running-locally.md:62"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | io.quarkus.sample.super-heroes:grpc-locations |  |  | grpc-locations | ./mvnw, -B, clean, verify, -Dquarkus.http.host=0.0.0.0, -Dmaven.compiler.release=${{ matrix.java }} | ci | dichiarato | .github/workflows/simple-build-test.yml:98 | ./mvnw -B clean verify | Runs the unit, contract and integration tests on the JVM. | yes | maven | integration | `{"tools": [{"name": "java 25", "at": ".github/workflows/simple-build-test.yml:89"}, {"name": "docker", "at": "docs/src/main/resources/content/running-locally.md:62"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | io.quarkus.sample.super-heroes:ui-super-heroes |  |  | ui-super-heroes | ./mvnw, -B, clean, verify, -Dquarkus.http.host=0.0.0.0, -Dmaven.compiler.release=${{ matrix.java }} | ci | dichiarato | .github/workflows/simple-build-test.yml:98 | ./mvnw -B clean verify | Runs the tests of the server and, through Quinoa, the test script of the React front end; the Playwright tests run in it too. | yes | maven | integration | `{"tools": [{"name": "java 25", "at": ".github/workflows/simple-build-test.yml:89"}, {"name": "docker", "at": "docs/src/main/resources/content/running-locally.md:62"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | io.quarkus.sample.super-heroes:rest-heroes | Heroes List |  | rest-heroes | ./mvnw, -B, clean, verify, -Dquarkus.http.host=0.0.0.0, -Dmaven.compiler.release=${{ matrix.java }} | ci | dichiarato | .github/workflows/simple-build-test.yml:98 | ./mvnw -B clean verify | Runs the Playwright tests of the Heroes List page within the Maven tests. | yes | playwright | ui |  | not measured | web | rest-heroes/src/test/java/io/quarkus/sample/superheroes/hero/rest/UIResourceTests.java:29 | 0 | rest-heroes/src/main/resources/application.yml:32 | Port 0 takes a free port at random. |  |  |  |  |  |  |  |
| tests | io.quarkus.sample.super-heroes:rest-villains | Villains List |  | rest-villains | ./mvnw, -B, clean, verify, -Dquarkus.http.host=0.0.0.0, -Dmaven.compiler.release=${{ matrix.java }} | ci | dichiarato | .github/workflows/simple-build-test.yml:98 | ./mvnw -B clean verify | Runs the Playwright tests of the Villains List page within the Maven tests. | yes | playwright | ui |  | not measured | web | rest-villains/src/test/java/io/quarkus/sample/superheroes/villain/rest/UIResourceTests.java:31 | 0 | rest-villains/src/main/resources/application.properties:6 | Port 0 takes a free port at random. |  |  |  |  |  |  |  |
| tests | io.quarkus.sample.super-heroes:ui-super-heroes | Battle UI |  | ui-super-heroes | ./mvnw, -B, clean, verify, -Dquarkus.http.host=0.0.0.0, -Dmaven.compiler.release=${{ matrix.java }} | ci | dichiarato | .github/workflows/simple-build-test.yml:98 | ./mvnw -B clean verify | Runs the Playwright tests of the battle page against Microcks within the Maven tests. | yes | playwright | ui |  | not measured | web | ui-super-heroes/src/test/java/io/quarkus/sample/superheroes/ui/WebUITests.java:43 | 0 | ui-super-heroes/src/main/resources/application.properties:4 | Port 0 takes a free port at random. |  |  |  |  |  |  |  |
| tests | io.quarkus.sample.super-heroes:rest-heroes |  |  | rest-heroes | ./mvnw, -B, clean, verify, -Dquarkus.http.host=0.0.0.0, -Dmaven.compiler.release=${{ matrix.java }}, -Dquarkus.container-image.build=true, -Dquarkus.test.arg-line="--add-host host.docker.internal:host-gateway" | ci | dichiarato | .github/workflows/simple-build-test.yml:131 | ./mvnw -B clean verify | Builds the JVM image and runs the integration tests against it. | yes | maven | integration | `{"tools": [{"name": "java 25", "at": ".github/workflows/simple-build-test.yml:122"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | io.quarkus.sample.super-heroes:rest-villains |  |  | rest-villains | ./mvnw, -B, clean, verify, -Dquarkus.http.host=0.0.0.0, -Dmaven.compiler.release=${{ matrix.java }}, -Dquarkus.container-image.build=true, -Dquarkus.test.arg-line="--add-host host.docker.internal:host-gateway" | ci | dichiarato | .github/workflows/simple-build-test.yml:131 | ./mvnw -B clean verify | Builds the JVM image and runs the integration tests against it. | yes | maven | integration | `{"tools": [{"name": "java 25", "at": ".github/workflows/simple-build-test.yml:122"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | io.quarkus.sample.super-heroes:rest-narration |  |  | rest-narration | ./mvnw, -B, clean, verify, -Dquarkus.http.host=0.0.0.0, -Dmaven.compiler.release=${{ matrix.java }}, -Dquarkus.container-image.build=true, -Dquarkus.test.arg-line="--add-host host.docker.internal:host-gateway" | ci | dichiarato | .github/workflows/simple-build-test.yml:131 | ./mvnw -B clean verify | Builds the JVM image and runs the integration tests against it. | yes | maven | integration | `{"tools": [{"name": "java 25", "at": ".github/workflows/simple-build-test.yml:122"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | io.quarkus.sample.super-heroes:grpc-locations |  |  | grpc-locations | ./mvnw, -B, clean, verify, -Dquarkus.http.host=0.0.0.0, -Dmaven.compiler.release=${{ matrix.java }}, -Dquarkus.container-image.build=true, -Dquarkus.test.arg-line="--add-host host.docker.internal:host-gateway" | ci | dichiarato | .github/workflows/simple-build-test.yml:131 | ./mvnw -B clean verify | Builds the JVM image and runs the integration tests against it. | yes | maven | integration | `{"tools": [{"name": "java 25", "at": ".github/workflows/simple-build-test.yml:122"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | io.quarkus.sample.super-heroes:ui-super-heroes |  |  | ui-super-heroes | ./mvnw, -B, clean, verify, -Dquarkus.http.host=0.0.0.0, -Dmaven.compiler.release=${{ matrix.java }}, -Dquarkus.container-image.build=true, -Dquarkus.test.arg-line="--add-host host.docker.internal:host-gateway" | ci | dichiarato | .github/workflows/simple-build-test.yml:131 | ./mvnw -B clean verify | Builds the JVM image and runs the integration tests against it. | yes | maven | integration | `{"tools": [{"name": "java 25", "at": ".github/workflows/simple-build-test.yml:122"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | io.quarkus.sample.super-heroes:event-statistics |  |  | event-statistics | ./mvnw, -B, clean, package, -DskipTests, -Dquarkus.http.host=0.0.0.0, -Dmaven.compiler.release=${{ matrix.java }}, -Dquarkus.container-image.build=true | ci | dichiarato | .github/workflows/simple-build-test.yml:164 | ./mvnw -B clean package -DskipTests | Builds the JVM image without tests. | yes |  |  | `{"tools": [{"name": "java 25", "at": ".github/workflows/simple-build-test.yml:155"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | io.quarkus.sample.super-heroes:rest-fights |  |  | rest-fights | ./mvnw, -B, clean, package, -DskipTests, -Dquarkus.http.host=0.0.0.0, -Dmaven.compiler.release=${{ matrix.java }}, -Dquarkus.container-image.build=true | ci | dichiarato | .github/workflows/simple-build-test.yml:164 | ./mvnw -B clean package -DskipTests | Builds the JVM image without tests. | yes |  |  | `{"tools": [{"name": "java 25", "at": ".github/workflows/simple-build-test.yml:155"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | io.quarkus.sample.super-heroes:event-statistics |  |  | event-statistics | ./mvnw, -B, clean, verify, -Pnative, -Dquarkus.http.host=0.0.0.0, -Dmaven.compiler.release=${{ matrix.java.jvm }} | ci | dichiarato | .github/workflows/simple-build-test.yml:202 | clean verify -Pnative | Builds the native executable and runs the tests, the integration ones against it. | yes | maven | integration | `{"tools": [{"name": "mandrel 25", "at": ".github/workflows/simple-build-test.yml:191"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | io.quarkus.sample.super-heroes:rest-fights |  |  | rest-fights | ./mvnw, -B, clean, verify, -Pnative, -Dquarkus.http.host=0.0.0.0, -Dmaven.compiler.release=${{ matrix.java.jvm }} | ci | dichiarato | .github/workflows/simple-build-test.yml:202 | clean verify -Pnative | Builds the native executable and runs the tests, the integration ones against it. | yes | maven | integration | `{"tools": [{"name": "mandrel 25", "at": ".github/workflows/simple-build-test.yml:191"}]}` | not measured |  |  |  |  | The consumer contract tests are disabled where quarkus.native.enabled is true. |  |  |  |  |  |  |  |
| tests | io.quarkus.sample.super-heroes:rest-heroes |  |  | rest-heroes | ./mvnw, -B, clean, verify, -Pnative, -Dquarkus.http.host=0.0.0.0, -Dmaven.compiler.release=${{ matrix.java.jvm }} | ci | dichiarato | .github/workflows/simple-build-test.yml:202 | clean verify -Pnative | Builds the native executable and runs the tests, the integration ones against it. | yes | maven | integration | `{"tools": [{"name": "mandrel 25", "at": ".github/workflows/simple-build-test.yml:191"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | io.quarkus.sample.super-heroes:rest-villains |  |  | rest-villains | ./mvnw, -B, clean, verify, -Pnative, -Dquarkus.http.host=0.0.0.0, -Dmaven.compiler.release=${{ matrix.java.jvm }} | ci | dichiarato | .github/workflows/simple-build-test.yml:202 | clean verify -Pnative | Builds the native executable and runs the tests, the integration ones against it. | yes | maven | integration | `{"tools": [{"name": "mandrel 25", "at": ".github/workflows/simple-build-test.yml:191"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | io.quarkus.sample.super-heroes:rest-narration |  |  | rest-narration | ./mvnw, -B, clean, verify, -Pnative, -Dquarkus.http.host=0.0.0.0, -Dmaven.compiler.release=${{ matrix.java.jvm }} | ci | dichiarato | .github/workflows/simple-build-test.yml:202 | clean verify -Pnative | Builds the native executable and runs the tests, the integration ones against it. | yes | maven | integration | `{"tools": [{"name": "mandrel 25", "at": ".github/workflows/simple-build-test.yml:191"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | io.quarkus.sample.super-heroes:grpc-locations |  |  | grpc-locations | ./mvnw, -B, clean, verify, -Pnative, -Dquarkus.http.host=0.0.0.0, -Dmaven.compiler.release=${{ matrix.java.jvm }} | ci | dichiarato | .github/workflows/simple-build-test.yml:202 | clean verify -Pnative | Builds the native executable and runs the tests, the integration ones against it. | yes | maven | integration | `{"tools": [{"name": "mandrel 25", "at": ".github/workflows/simple-build-test.yml:191"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | io.quarkus.sample.super-heroes:ui-super-heroes |  |  | ui-super-heroes | ./mvnw, -B, clean, verify, -Pnative, -Dquarkus.http.host=0.0.0.0, -Dmaven.compiler.release=${{ matrix.java.jvm }} | ci | dichiarato | .github/workflows/simple-build-test.yml:202 | clean verify -Pnative | Builds the native executable and runs the tests, the integration ones against it. | yes | maven | integration | `{"tools": [{"name": "mandrel 25", "at": ".github/workflows/simple-build-test.yml:191"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | io.quarkus.sample.super-heroes:rest-heroes |  |  | rest-heroes | ./mvnw, -B, clean, verify, -Pnative, -Dquarkus.http.host=0.0.0.0, -Dmaven.compiler.release=${{ matrix.java.jvm }}, -Dquarkus.container-image.build=true, -Dquarkus.native.container-build=true, -Dquarkus.test.arg-line="--add-host host.docker.internal:host-gateway" | ci | dichiarato | .github/workflows/simple-build-test.yml:237 | clean verify -Pnative | Builds the native image and runs the integration tests against it. | yes | maven | integration | `{"tools": [{"name": "mandrel 25", "at": ".github/workflows/simple-build-test.yml:226"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | io.quarkus.sample.super-heroes:rest-villains |  |  | rest-villains | ./mvnw, -B, clean, verify, -Pnative, -Dquarkus.http.host=0.0.0.0, -Dmaven.compiler.release=${{ matrix.java.jvm }}, -Dquarkus.container-image.build=true, -Dquarkus.native.container-build=true, -Dquarkus.test.arg-line="--add-host host.docker.internal:host-gateway" | ci | dichiarato | .github/workflows/simple-build-test.yml:237 | clean verify -Pnative | Builds the native image and runs the integration tests against it. | yes | maven | integration | `{"tools": [{"name": "mandrel 25", "at": ".github/workflows/simple-build-test.yml:226"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | io.quarkus.sample.super-heroes:rest-narration |  |  | rest-narration | ./mvnw, -B, clean, verify, -Pnative, -Dquarkus.http.host=0.0.0.0, -Dmaven.compiler.release=${{ matrix.java.jvm }}, -Dquarkus.container-image.build=true, -Dquarkus.native.container-build=true, -Dquarkus.test.arg-line="--add-host host.docker.internal:host-gateway" | ci | dichiarato | .github/workflows/simple-build-test.yml:237 | clean verify -Pnative | Builds the native image and runs the integration tests against it. | yes | maven | integration | `{"tools": [{"name": "mandrel 25", "at": ".github/workflows/simple-build-test.yml:226"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | io.quarkus.sample.super-heroes:grpc-locations |  |  | grpc-locations | ./mvnw, -B, clean, verify, -Pnative, -Dquarkus.http.host=0.0.0.0, -Dmaven.compiler.release=${{ matrix.java.jvm }}, -Dquarkus.container-image.build=true, -Dquarkus.native.container-build=true, -Dquarkus.test.arg-line="--add-host host.docker.internal:host-gateway" | ci | dichiarato | .github/workflows/simple-build-test.yml:237 | clean verify -Pnative | Builds the native image and runs the integration tests against it. | yes | maven | integration | `{"tools": [{"name": "mandrel 25", "at": ".github/workflows/simple-build-test.yml:226"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | io.quarkus.sample.super-heroes:ui-super-heroes |  |  | ui-super-heroes | ./mvnw, -B, clean, verify, -Pnative, -Dquarkus.http.host=0.0.0.0, -Dmaven.compiler.release=${{ matrix.java.jvm }}, -Dquarkus.container-image.build=true, -Dquarkus.native.container-build=true, -Dquarkus.test.arg-line="--add-host host.docker.internal:host-gateway" | ci | dichiarato | .github/workflows/simple-build-test.yml:237 | clean verify -Pnative | Builds the native image and runs the integration tests against it. | yes | maven | integration | `{"tools": [{"name": "mandrel 25", "at": ".github/workflows/simple-build-test.yml:226"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | io.quarkus.sample.super-heroes:event-statistics |  |  | event-statistics | ./mvnw, -B, clean, package, -DskipTests, -Pnative, -Dquarkus.http.host=0.0.0.0, -Dmaven.compiler.release=${{ matrix.java.jvm }}, -Dquarkus.container-image.build=true, -Dquarkus.native.container-build=true | ci | dichiarato | .github/workflows/simple-build-test.yml:273 | clean package -DskipTests -Pnative | Builds the native image without tests. | yes |  |  | `{"tools": [{"name": "mandrel 25", "at": ".github/workflows/simple-build-test.yml:262"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | io.quarkus.sample.super-heroes:rest-fights |  |  | rest-fights | ./mvnw, -B, clean, package, -DskipTests, -Pnative, -Dquarkus.http.host=0.0.0.0, -Dmaven.compiler.release=${{ matrix.java.jvm }}, -Dquarkus.container-image.build=true, -Dquarkus.native.container-build=true | ci | dichiarato | .github/workflows/simple-build-test.yml:273 | clean package -DskipTests -Pnative | Builds the native image without tests. | yes |  |  | `{"tools": [{"name": "mandrel 25", "at": ".github/workflows/simple-build-test.yml:262"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| builds | io.quarkus.sample.super-heroes:event-statistics |  |  | event-statistics | ./mvnw, -B, clean, package, -DskipTests, -Dmaven.compiler.release=${{ matrix.java }}, -Dquarkus.http.host=0.0.0.0, -Dquarkus.container-image.build=true, -Dquarkus.container-image.push=false, -Dquarkus.container-image.tag=${{ env.CONTAINER_TAG }}-${{ matrix.arch }}, -Dquarkus.docker.dockerfile-jvm-path=src/main/docker/${{ env.JVM_DOCKERFILE }}, -Dquarkus.docker.buildx.platform=linux/${{ matrix.arch }} | ci | dichiarato | .github/workflows/build-push-container-images.yml:165 | ./mvnw -B clean package -DskipTests | Builds the JVM image to publish for one architecture. | yes |  |  | `{"env": [{"name": "CONTAINER_TAG", "at": ".github/workflows/build-push-container-images.yml:149"}, {"name": "JVM_DOCKERFILE", "at": ".github/workflows/build-push-container-images.yml:142"}]}` | not measured |  |  |  |  |  | `[{"root": ".github/workflows/scripts", "argv": ["./compute-container-tag.sh"], "declared_in": ".github/workflows/build-push-container-images.yml:149"}]` |  |  |  |  |  |  |
| builds | io.quarkus.sample.super-heroes:grpc-locations |  |  | grpc-locations | ./mvnw, -B, clean, package, -DskipTests, -Dmaven.compiler.release=${{ matrix.java }}, -Dquarkus.http.host=0.0.0.0, -Dquarkus.container-image.build=true, -Dquarkus.container-image.push=false, -Dquarkus.container-image.tag=${{ env.CONTAINER_TAG }}-${{ matrix.arch }}, -Dquarkus.docker.dockerfile-jvm-path=src/main/docker/${{ env.JVM_DOCKERFILE }}, -Dquarkus.docker.buildx.platform=linux/${{ matrix.arch }} | ci | dichiarato | .github/workflows/build-push-container-images.yml:165 | ./mvnw -B clean package -DskipTests | Builds the JVM image to publish for one architecture. | yes |  |  | `{"env": [{"name": "CONTAINER_TAG", "at": ".github/workflows/build-push-container-images.yml:149"}, {"name": "JVM_DOCKERFILE", "at": ".github/workflows/build-push-container-images.yml:142"}]}` | not measured |  |  |  |  |  | `[{"root": ".github/workflows/scripts", "argv": ["./compute-container-tag.sh"], "declared_in": ".github/workflows/build-push-container-images.yml:149"}]` |  |  |  |  |  |  |
| builds | io.quarkus.sample.super-heroes:rest-fights |  |  | rest-fights | ./mvnw, -B, clean, package, -DskipTests, -Dmaven.compiler.release=${{ matrix.java }}, -Dquarkus.http.host=0.0.0.0, -Dquarkus.container-image.build=true, -Dquarkus.container-image.push=false, -Dquarkus.container-image.tag=${{ env.CONTAINER_TAG }}-${{ matrix.arch }}, -Dquarkus.docker.dockerfile-jvm-path=src/main/docker/${{ env.JVM_DOCKERFILE }}, -Dquarkus.docker.buildx.platform=linux/${{ matrix.arch }} | ci | dichiarato | .github/workflows/build-push-container-images.yml:165 | ./mvnw -B clean package -DskipTests | Builds the JVM image to publish for one architecture. | yes |  |  | `{"env": [{"name": "CONTAINER_TAG", "at": ".github/workflows/build-push-container-images.yml:149"}, {"name": "JVM_DOCKERFILE", "at": ".github/workflows/build-push-container-images.yml:142"}]}` | not measured |  |  |  |  |  | `[{"root": ".github/workflows/scripts", "argv": ["./compute-container-tag.sh"], "declared_in": ".github/workflows/build-push-container-images.yml:149"}]` |  |  |  |  |  |  |
| builds | io.quarkus.sample.super-heroes:rest-heroes |  |  | rest-heroes | ./mvnw, -B, clean, package, -DskipTests, -Dmaven.compiler.release=${{ matrix.java }}, -Dquarkus.http.host=0.0.0.0, -Dquarkus.container-image.build=true, -Dquarkus.container-image.push=false, -Dquarkus.container-image.tag=${{ env.CONTAINER_TAG }}-${{ matrix.arch }}, -Dquarkus.docker.dockerfile-jvm-path=src/main/docker/${{ env.JVM_DOCKERFILE }}, -Dquarkus.docker.buildx.platform=linux/${{ matrix.arch }} | ci | dichiarato | .github/workflows/build-push-container-images.yml:165 | ./mvnw -B clean package -DskipTests | Builds the JVM image to publish for one architecture. | yes |  |  | `{"env": [{"name": "CONTAINER_TAG", "at": ".github/workflows/build-push-container-images.yml:149"}, {"name": "JVM_DOCKERFILE", "at": ".github/workflows/build-push-container-images.yml:142"}]}` | not measured |  |  |  |  |  | `[{"root": ".github/workflows/scripts", "argv": ["./compute-container-tag.sh"], "declared_in": ".github/workflows/build-push-container-images.yml:149"}]` |  |  |  |  |  |  |
| builds | io.quarkus.sample.super-heroes:rest-villains |  |  | rest-villains | ./mvnw, -B, clean, package, -DskipTests, -Dmaven.compiler.release=${{ matrix.java }}, -Dquarkus.http.host=0.0.0.0, -Dquarkus.container-image.build=true, -Dquarkus.container-image.push=false, -Dquarkus.container-image.tag=${{ env.CONTAINER_TAG }}-${{ matrix.arch }}, -Dquarkus.docker.dockerfile-jvm-path=src/main/docker/${{ env.JVM_DOCKERFILE }}, -Dquarkus.docker.buildx.platform=linux/${{ matrix.arch }} | ci | dichiarato | .github/workflows/build-push-container-images.yml:165 | ./mvnw -B clean package -DskipTests | Builds the JVM image to publish for one architecture. | yes |  |  | `{"env": [{"name": "CONTAINER_TAG", "at": ".github/workflows/build-push-container-images.yml:149"}, {"name": "JVM_DOCKERFILE", "at": ".github/workflows/build-push-container-images.yml:142"}]}` | not measured |  |  |  |  |  | `[{"root": ".github/workflows/scripts", "argv": ["./compute-container-tag.sh"], "declared_in": ".github/workflows/build-push-container-images.yml:149"}]` |  |  |  |  |  |  |
| builds | io.quarkus.sample.super-heroes:ui-super-heroes |  |  | ui-super-heroes | ./mvnw, -B, clean, package, -DskipTests, -Dmaven.compiler.release=${{ matrix.java }}, -Dquarkus.http.host=0.0.0.0, -Dquarkus.container-image.build=true, -Dquarkus.container-image.push=false, -Dquarkus.container-image.tag=${{ env.CONTAINER_TAG }}-${{ matrix.arch }}, -Dquarkus.docker.dockerfile-jvm-path=src/main/docker/${{ env.JVM_DOCKERFILE }}, -Dquarkus.docker.buildx.platform=linux/${{ matrix.arch }} | ci | dichiarato | .github/workflows/build-push-container-images.yml:165 | ./mvnw -B clean package -DskipTests | Builds the JVM image to publish for one architecture. | yes |  |  | `{"env": [{"name": "CONTAINER_TAG", "at": ".github/workflows/build-push-container-images.yml:149"}, {"name": "JVM_DOCKERFILE", "at": ".github/workflows/build-push-container-images.yml:142"}]}` | not measured |  |  |  |  |  | `[{"root": ".github/workflows/scripts", "argv": ["./compute-container-tag.sh"], "declared_in": ".github/workflows/build-push-container-images.yml:149"}]` |  |  |  |  |  |  |
| builds | io.quarkus.sample.super-heroes:rest-narration |  |  | rest-narration | ./mvnw, -B, clean, package, -DskipTests, -Dmaven.compiler.release=${{ matrix.java }}, -Dquarkus.http.host=0.0.0.0, -Dquarkus.container-image.build=true, -Dquarkus.container-image.push=false, -Dquarkus.container-image.tag=${{ env.CONTAINER_TAG }}-${{ matrix.arch }}, -Dquarkus.docker.dockerfile-jvm-path=src/main/docker/${{ env.JVM_DOCKERFILE }}, -Dquarkus.docker.buildx.platform=linux/${{ matrix.arch }} | ci | dichiarato | .github/workflows/build-push-container-images.yml:165 | ./mvnw -B clean package -DskipTests | Builds the JVM image to publish for one architecture. | yes |  |  | `{"env": [{"name": "CONTAINER_TAG", "at": ".github/workflows/build-push-container-images.yml:149"}, {"name": "JVM_DOCKERFILE", "at": ".github/workflows/build-push-container-images.yml:142"}]}` | not measured |  |  |  |  |  | `[{"root": ".github/workflows/scripts", "argv": ["./compute-container-tag.sh"], "declared_in": ".github/workflows/build-push-container-images.yml:149"}]` |  |  |  |  |  |  |
| builds | io.quarkus.sample.super-heroes:event-statistics |  |  | event-statistics | ./mvnw, -B, clean, package, -DskipTests, -Pnative, -Dmaven.compiler.release=${{ matrix.java.jvm }}, -Dquarkus.http.host=0.0.0.0, -Dquarkus.native.container-build=true, -Dquarkus.native.builder-image=${{ env.MANDREL_IMAGE }}:jdk-${{ matrix.java.mandrel }}, -Dquarkus.native.container-runtime-options=--platform=linux/${{ matrix.arch }}, -Dquarkus.container-image.build=true, -Dquarkus.container-image.push=false, -Dquarkus.container-image.tag=${{ env.CONTAINER_TAG }}-${{ matrix.arch }}, -Dquarkus.docker.buildx.platform=linux/${{ matrix.arch }} | ci | dichiarato | .github/workflows/build-push-container-images.yml:226 | clean package -DskipTests -Pnative | Builds the native image to publish for one architecture. | yes |  |  | `{"env": [{"name": "CONTAINER_TAG", "at": ".github/workflows/build-push-container-images.yml:210"}, {"name": "MANDREL_IMAGE", "at": ".github/workflows/build-push-container-images.yml:5"}]}` | not measured |  |  |  |  |  | `[{"root": ".github/workflows/scripts", "argv": ["./compute-container-tag.sh"], "declared_in": ".github/workflows/build-push-container-images.yml:210"}]` |  |  |  |  |  |  |
| builds | io.quarkus.sample.super-heroes:grpc-locations |  |  | grpc-locations | ./mvnw, -B, clean, package, -DskipTests, -Pnative, -Dmaven.compiler.release=${{ matrix.java.jvm }}, -Dquarkus.http.host=0.0.0.0, -Dquarkus.native.container-build=true, -Dquarkus.native.builder-image=${{ env.MANDREL_IMAGE }}:jdk-${{ matrix.java.mandrel }}, -Dquarkus.native.container-runtime-options=--platform=linux/${{ matrix.arch }}, -Dquarkus.container-image.build=true, -Dquarkus.container-image.push=false, -Dquarkus.container-image.tag=${{ env.CONTAINER_TAG }}-${{ matrix.arch }}, -Dquarkus.docker.buildx.platform=linux/${{ matrix.arch }} | ci | dichiarato | .github/workflows/build-push-container-images.yml:226 | clean package -DskipTests -Pnative | Builds the native image to publish for one architecture. | yes |  |  | `{"env": [{"name": "CONTAINER_TAG", "at": ".github/workflows/build-push-container-images.yml:210"}, {"name": "MANDREL_IMAGE", "at": ".github/workflows/build-push-container-images.yml:5"}]}` | not measured |  |  |  |  |  | `[{"root": ".github/workflows/scripts", "argv": ["./compute-container-tag.sh"], "declared_in": ".github/workflows/build-push-container-images.yml:210"}]` |  |  |  |  |  |  |
| builds | io.quarkus.sample.super-heroes:rest-fights |  |  | rest-fights | ./mvnw, -B, clean, package, -DskipTests, -Pnative, -Dmaven.compiler.release=${{ matrix.java.jvm }}, -Dquarkus.http.host=0.0.0.0, -Dquarkus.native.container-build=true, -Dquarkus.native.builder-image=${{ env.MANDREL_IMAGE }}:jdk-${{ matrix.java.mandrel }}, -Dquarkus.native.container-runtime-options=--platform=linux/${{ matrix.arch }}, -Dquarkus.container-image.build=true, -Dquarkus.container-image.push=false, -Dquarkus.container-image.tag=${{ env.CONTAINER_TAG }}-${{ matrix.arch }}, -Dquarkus.docker.buildx.platform=linux/${{ matrix.arch }} | ci | dichiarato | .github/workflows/build-push-container-images.yml:226 | clean package -DskipTests -Pnative | Builds the native image to publish for one architecture. | yes |  |  | `{"env": [{"name": "CONTAINER_TAG", "at": ".github/workflows/build-push-container-images.yml:210"}, {"name": "MANDREL_IMAGE", "at": ".github/workflows/build-push-container-images.yml:5"}]}` | not measured |  |  |  |  |  | `[{"root": ".github/workflows/scripts", "argv": ["./compute-container-tag.sh"], "declared_in": ".github/workflows/build-push-container-images.yml:210"}]` |  |  |  |  |  |  |
| builds | io.quarkus.sample.super-heroes:rest-heroes |  |  | rest-heroes | ./mvnw, -B, clean, package, -DskipTests, -Pnative, -Dmaven.compiler.release=${{ matrix.java.jvm }}, -Dquarkus.http.host=0.0.0.0, -Dquarkus.native.container-build=true, -Dquarkus.native.builder-image=${{ env.MANDREL_IMAGE }}:jdk-${{ matrix.java.mandrel }}, -Dquarkus.native.container-runtime-options=--platform=linux/${{ matrix.arch }}, -Dquarkus.container-image.build=true, -Dquarkus.container-image.push=false, -Dquarkus.container-image.tag=${{ env.CONTAINER_TAG }}-${{ matrix.arch }}, -Dquarkus.docker.buildx.platform=linux/${{ matrix.arch }} | ci | dichiarato | .github/workflows/build-push-container-images.yml:226 | clean package -DskipTests -Pnative | Builds the native image to publish for one architecture. | yes |  |  | `{"env": [{"name": "CONTAINER_TAG", "at": ".github/workflows/build-push-container-images.yml:210"}, {"name": "MANDREL_IMAGE", "at": ".github/workflows/build-push-container-images.yml:5"}]}` | not measured |  |  |  |  |  | `[{"root": ".github/workflows/scripts", "argv": ["./compute-container-tag.sh"], "declared_in": ".github/workflows/build-push-container-images.yml:210"}]` |  |  |  |  |  |  |
| builds | io.quarkus.sample.super-heroes:rest-villains |  |  | rest-villains | ./mvnw, -B, clean, package, -DskipTests, -Pnative, -Dmaven.compiler.release=${{ matrix.java.jvm }}, -Dquarkus.http.host=0.0.0.0, -Dquarkus.native.container-build=true, -Dquarkus.native.builder-image=${{ env.MANDREL_IMAGE }}:jdk-${{ matrix.java.mandrel }}, -Dquarkus.native.container-runtime-options=--platform=linux/${{ matrix.arch }}, -Dquarkus.container-image.build=true, -Dquarkus.container-image.push=false, -Dquarkus.container-image.tag=${{ env.CONTAINER_TAG }}-${{ matrix.arch }}, -Dquarkus.docker.buildx.platform=linux/${{ matrix.arch }} | ci | dichiarato | .github/workflows/build-push-container-images.yml:226 | clean package -DskipTests -Pnative | Builds the native image to publish for one architecture. | yes |  |  | `{"env": [{"name": "CONTAINER_TAG", "at": ".github/workflows/build-push-container-images.yml:210"}, {"name": "MANDREL_IMAGE", "at": ".github/workflows/build-push-container-images.yml:5"}]}` | not measured |  |  |  |  |  | `[{"root": ".github/workflows/scripts", "argv": ["./compute-container-tag.sh"], "declared_in": ".github/workflows/build-push-container-images.yml:210"}]` |  |  |  |  |  |  |
| builds | io.quarkus.sample.super-heroes:ui-super-heroes |  |  | ui-super-heroes | ./mvnw, -B, clean, package, -DskipTests, -Pnative, -Dmaven.compiler.release=${{ matrix.java.jvm }}, -Dquarkus.http.host=0.0.0.0, -Dquarkus.native.container-build=true, -Dquarkus.native.builder-image=${{ env.MANDREL_IMAGE }}:jdk-${{ matrix.java.mandrel }}, -Dquarkus.native.container-runtime-options=--platform=linux/${{ matrix.arch }}, -Dquarkus.container-image.build=true, -Dquarkus.container-image.push=false, -Dquarkus.container-image.tag=${{ env.CONTAINER_TAG }}-${{ matrix.arch }}, -Dquarkus.docker.buildx.platform=linux/${{ matrix.arch }} | ci | dichiarato | .github/workflows/build-push-container-images.yml:226 | clean package -DskipTests -Pnative | Builds the native image to publish for one architecture. | yes |  |  | `{"env": [{"name": "CONTAINER_TAG", "at": ".github/workflows/build-push-container-images.yml:210"}, {"name": "MANDREL_IMAGE", "at": ".github/workflows/build-push-container-images.yml:5"}]}` | not measured |  |  |  |  |  | `[{"root": ".github/workflows/scripts", "argv": ["./compute-container-tag.sh"], "declared_in": ".github/workflows/build-push-container-images.yml:210"}]` |  |  |  |  |  |  |
| builds | io.quarkus.sample.super-heroes:rest-narration |  |  | rest-narration | ./mvnw, -B, clean, package, -DskipTests, -Pnative, -Dmaven.compiler.release=${{ matrix.java.jvm }}, -Dquarkus.http.host=0.0.0.0, -Dquarkus.native.container-build=true, -Dquarkus.native.builder-image=${{ env.MANDREL_IMAGE }}:jdk-${{ matrix.java.mandrel }}, -Dquarkus.native.container-runtime-options=--platform=linux/${{ matrix.arch }}, -Dquarkus.container-image.build=true, -Dquarkus.container-image.push=false, -Dquarkus.container-image.tag=${{ env.CONTAINER_TAG }}-${{ matrix.arch }}, -Dquarkus.docker.buildx.platform=linux/${{ matrix.arch }} | ci | dichiarato | .github/workflows/build-push-container-images.yml:226 | clean package -DskipTests -Pnative | Builds the native image to publish for one architecture. | yes |  |  | `{"env": [{"name": "CONTAINER_TAG", "at": ".github/workflows/build-push-container-images.yml:210"}, {"name": "MANDREL_IMAGE", "at": ".github/workflows/build-push-container-images.yml:5"}]}` | not measured |  |  |  |  |  | `[{"root": ".github/workflows/scripts", "argv": ["./compute-container-tag.sh"], "declared_in": ".github/workflows/build-push-container-images.yml:210"}]` |  |  |  |  |  |  |
| builds | io.quarkus.sample.super-heroes:docs |  |  | docs | ./mvnw, -B, package, quarkus:run, -DskipTests, -Dquarkus.http.root-path=/quarkus-super-heroes, -Dsite.url=https://quarkus.io | ci | dichiarato | .github/workflows/deploy-docs-site.yml:44 | ./mvnw -B package quarkus:run | Generates the static documentation site. |  |  |  | `{"tools": [{"name": "java 25", "at": ".github/workflows/deploy-docs-site.yml:34"}], "env": [{"name": "QUARKUS_ROQ_GENERATOR_BATCH", "at": ".github/workflows/deploy-docs-site.yml:42"}]}` | not measured |  |  |  |  |  |  | `{"QUARKUS_ROQ_GENERATOR_BATCH": "true"}` |  |  |  |  |  |
| builds | io.quarkus.sample.super-heroes:docs |  |  | docs | mvn, -B, package, quarkus:run, -DskipTests | project | dichiarato | CLAUDE.md:85 | QUARKUS_ROQ_GENERATOR_BATCH=true mvn -B package quarkus:run | Generates the static documentation site. |  |  |  |  | not measured |  | docs/pom.xml:36 |  |  |  |  | `{"QUARKUS_ROQ_GENERATOR_BATCH": "true"}` | yes |  |  |  |  |
| tests |  |  |  | . | ./mvnw, clean, verify | project | dichiarato | CLAUDE.md:13 | ./mvnw clean verify | Builds and tests every module of the root pom. |  | maven | integration |  | not measured |  | pom.xml:10 |  |  | The module scripts/jmeter runs its load test in this build, and needs rest-fights on localhost:8082. |  |  | yes | yes |  |  |  |
| tests | io.quarkus.sample.super-heroes:rest-heroes |  |  | rest-heroes | ./mvnw, clean, verify | project | dichiarato | CLAUDE.md:16 | cd rest-heroes && ./mvnw clean verify | Builds and tests the rest-heroes module on the JVM. |  | maven | integration | `{"tools": [{"name": "java 25", "at": "rest-heroes/pom.xml:15"}, {"name": "docker", "at": "docs/src/main/resources/content/running-locally.md:62"}]}` | not measured |  | rest-heroes/pom.xml:173 |  |  |  |  |  | yes |  |  |  |  |
| tests |  |  |  | . | ./mvnw, clean, verify, -Pnative | project | dichiarato | CLAUDE.md:25 | ./mvnw clean verify -Pnative | Builds and tests every module natively. |  | maven | integration |  | not measured |  | pom.xml:10 |  |  |  |  |  | yes | yes |  |  |  |
| tests |  |  | scripts/build-against-quarkus-main.sh | . | $project/mvnw, -f, $project/pom.xml, clean, verify, -Dquarkus.platform.group-id=io.quarkus, -Dquarkus.platform.version=999-SNAPSHOT, -Dquarkus.http.host=0.0.0.0 | project | dichiarato | scripts/build-against-quarkus-main.sh:11 | $project/mvnw -f $project/pom.xml | Builds and tests the seven services, one after the other, against the snapshot of Quarkus. | yes | maven | integration |  | not measured |  |  |  |  |  |  |  |  | yes |  |  |  |
| tests |  |  | .github/quarkus-ecosystem-test | . | $project/mvnw, -f, $project/pom.xml, --settings, .github/quarkus-ecosystem-maven-settings.xml, -B, clean, verify, -Dquarkus.platform.group-id=io.quarkus, -Dquarkus.platform.version=${QUARKUS_VERSION}, -Dquarkus.http.host=0.0.0.0, -Dmaven.compiler.release=$java_version, -DisNightlyEcosystemTest=true | project | dichiarato | .github/quarkus-ecosystem-test:9 | $project/mvnw -f $project/pom.xml | Builds and tests the seven services against a given version of Quarkus. | yes | maven | integration | `{"env": [{"name": "QUARKUS_VERSION", "at": ".github/quarkus-ecosystem-test:13"}], "files": [{"name": ".github/quarkus-ecosystem-maven-settings.xml", "at": ".github/quarkus-ecosystem-test:10"}]}` | not measured |  |  |  |  | The settings file it names is not in the repository. |  |  |  | yes |  |  |  |
| builds | io.quarkus.sample:super-heroes |  |  | . | ./mvnw, clean, package, -DskipTests | project | dichiarato | CLAUDE.md:19 | ./mvnw clean package -DskipTests | Builds every module without tests. |  |  |  |  | not measured |  | pom.xml:10 |  |  |  |  |  | yes |  |  |  |  |
| builds | io.quarkus.sample:super-heroes |  |  | . | ./mvnw, clean, package, -Dquarkus.container-image.build=true, -DskipTests | project | dichiarato | CLAUDE.md:22 | -Dquarkus.container-image.build=true -DskipTests | Builds every module and its container image without tests. |  |  |  |  | not measured |  | pom.xml:10 |  |  |  |  |  | yes |  |  |  |  |
| builds | io.quarkus.sample.super-heroes:ui-super-heroes |  |  | ui-super-heroes | quarkus, package | project | dichiarato | docs/src/main/resources/content/ui-super-heroes.md:29 | quarkus package | Builds the server with the compiled front end. |  |  |  |  | not measured |  | ui-super-heroes/pom.xml:143 |  |  |  |  |  | yes |  |  |  |  |
| builds | io.quarkus.sample.super-heroes:ui-super-heroes |  |  | ui-super-heroes | ./mvnw, -B, clean, package, -DskipTests, -Pnative | project | dichiarato | docs/src/main/resources/content/ui-super-heroes.md:35 | ./mvnw -B clean package -DskipTests -Pnative | Builds the native executable. |  |  |  |  | not measured |  | ui-super-heroes/pom.xml:235 |  |  |  |  |  | yes |  |  |  |  |
| builds | io.quarkus.sample.super-heroes:rest-narration |  |  | rest-narration | ./mvnw, clean, package, -DskipTests | project | dichiarato | docs/src/main/resources/content/rest-narration.md:77 | ./mvnw clean package -DskipTests | Builds the service without tests. |  |  |  |  | not measured |  | rest-narration/pom.xml:174 |  |  |  |  |  | yes |  |  |  |  |
| starts | Quarkus Sample :: Super-Heroes :: User Interface :: React Frontend | Battle UI |  | ui-super-heroes/src/main/webui | react-scripts, start | project | dichiarato | ui-super-heroes/src/main/webui/package.json:16 | react-scripts start | Starts the hot reloading server of the front end. |  |  |  | `{"tools": [{"name": "node 24.14.0", "at": "ui-super-heroes/src/main/resources/application.properties:8"}, {"name": "npm 11.9.0", "at": "ui-super-heroes/src/main/resources/application.properties:9"}]}` | not measured | web |  | 3000 | docs/src/main/resources/content/ui-super-heroes.md:46 | env.js is served by the Quarkus server, so alone the page falls back to its own address. |  |  |  |  |  |  |  |
| builds | Quarkus Sample :: Super-Heroes :: User Interface :: React Frontend |  |  | ui-super-heroes/src/main/webui | react-scripts, build | project | dichiarato | ui-super-heroes/src/main/webui/package.json:17 | react-scripts build | Builds the front end. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| tests | Quarkus Sample :: Super-Heroes :: User Interface :: React Frontend |  |  | ui-super-heroes/src/main/webui | react-scripts, test | project | dichiarato | ui-super-heroes/src/main/webui/package.json:18 | react-scripts test | Runs the Jest tests of the front end; the Maven tests run it through Quinoa. |  | jest | unit |  | not measured |  |  |  |  | Without CI in the environment it stays in watch mode. |  |  |  |  | yes |  |  |
| tests | Quarkus Sample :: Super-Heroes :: User Interface :: React Frontend |  |  | ui-super-heroes/src/main/webui | react-scripts, test, --coverage | project | dichiarato | ui-super-heroes/src/main/webui/package.json:20 | react-scripts test --coverage | Runs the Jest tests with their coverage. |  | jest | unit |  | not measured |  |  |  |  |  |  |  |  |  |  |  |  |
| prepares | Quarkus Sample :: Super-Heroes :: User Interface :: React Frontend |  |  | ui-super-heroes/src/main/webui | npm, ci | convention | dichiarato | ui-super-heroes/src/main/webui/package-lock.json:4 | lockfileVersion | Installs the dependencies of the front end. |  |  |  | `{"tools": [{"name": "npm 11.9.0", "at": "ui-super-heroes/src/main/resources/application.properties:9"}]}` | not measured |  |  |  |  | In the Maven build Quinoa installs Node, npm and the dependencies by itself. |  |  |  |  |  |  |  |
| starts | io.quarkus.sample.super-heroes:rest-heroes | Heroes List |  | rest-heroes | ./mvnw, quarkus:dev | project | dichiarato | rest-heroes/README.md:19 | ./mvnw quarkus:dev | Starts the service in dev mode, with its database from Dev Services. |  |  |  | `{"tools": [{"name": "java 25", "at": "rest-heroes/pom.xml:15"}, {"name": "docker", "at": "docs/src/main/resources/content/running-locally.md:62"}]}` | not measured | web | rest-heroes/pom.xml:173 | 8083 | rest-heroes/src/main/resources/application.yml:31 |  |  |  | yes |  |  | docs/src/main/resources/content/rest-heroes.md:69, docs/src/main/resources/content/running-locally.md:59 |  |
| starts | io.quarkus.sample.super-heroes:rest-villains | Villains List |  | rest-villains | ./mvnw, quarkus:dev | project | dichiarato | rest-villains/README.md:19 | ./mvnw quarkus:dev | Starts the service in dev mode, with its database from Dev Services. |  |  |  | `{"tools": [{"name": "java 25", "at": "rest-villains/pom.xml:15"}, {"name": "docker", "at": "docs/src/main/resources/content/running-locally.md:62"}]}` | not measured | web | rest-villains/pom.xml:174 | 8084 | rest-villains/src/main/resources/application.properties:5 |  |  |  | yes |  |  | docs/src/main/resources/content/rest-villains.md:69, docs/src/main/resources/content/running-locally.md:59 |  |
| starts | io.quarkus.sample.super-heroes:rest-fights |  |  | rest-fights | ./mvnw, quarkus:dev | project | dichiarato | rest-fights/README.md:21 | ./mvnw quarkus:dev | Starts the service in dev mode, with MongoDB, Kafka and the registry from Dev Services and Microcks in place of the downstream services. |  |  |  | `{"tools": [{"name": "java 25", "at": "rest-fights/pom.xml:16"}, {"name": "docker", "at": "docs/src/main/resources/content/running-locally.md:62"}]}` | not measured |  | rest-fights/pom.xml:267 | 8082 | rest-fights/src/main/resources/application.properties:10 |  |  |  | yes |  |  | docs/src/main/resources/content/rest-fights.md:152, docs/src/main/resources/content/running-locally.md:59 |  |
| starts | io.quarkus.sample.super-heroes:rest-narration |  |  | rest-narration | ./mvnw, quarkus:dev | project | dichiarato | rest-narration/README.md:21 | ./mvnw quarkus:dev | Starts the service in dev mode, with WireMock in place of OpenAI. |  |  |  | `{"tools": [{"name": "java 25", "at": "rest-narration/pom.xml:14"}, {"name": "docker", "at": "docs/src/main/resources/content/running-locally.md:62"}]}` | not measured |  | rest-narration/pom.xml:174 | 8087 | rest-narration/src/main/resources/application.properties:38 |  |  |  | yes |  |  | docs/src/main/resources/content/rest-narration.md:50, docs/src/main/resources/content/running-locally.md:59 |  |
| starts | io.quarkus.sample.super-heroes:grpc-locations |  |  | grpc-locations | ./mvnw, quarkus:dev | project | dichiarato | grpc-locations/README.md:17 | ./mvnw quarkus:dev | Starts the service in dev mode, with MariaDB from Dev Services. |  |  |  | `{"tools": [{"name": "java 25", "at": "grpc-locations/pom.xml:14"}, {"name": "docker", "at": "docs/src/main/resources/content/running-locally.md:62"}]}` | not measured |  | grpc-locations/pom.xml:157 | 8089 | grpc-locations/src/main/resources/application.yml:15 |  |  |  | yes |  |  | docs/src/main/resources/content/grpc-locations.md:42, docs/src/main/resources/content/running-locally.md:59 |  |
| starts | io.quarkus.sample.super-heroes:event-statistics | Event Statistics |  | event-statistics | ./mvnw, quarkus:dev | project | dichiarato | event-statistics/README.md:17 | ./mvnw quarkus:dev | Starts the service in dev mode, with Kafka and the registry from Dev Services. |  |  |  | `{"tools": [{"name": "java 25", "at": "event-statistics/pom.xml:15"}, {"name": "docker", "at": "docs/src/main/resources/content/running-locally.md:62"}]}` | not measured | web | event-statistics/pom.xml:155 | 8085 | event-statistics/src/main/resources/application.properties:4 |  |  |  | yes |  |  | docs/src/main/resources/content/event-statistics.md:72, docs/src/main/resources/content/running-locally.md:59 |  |
| starts | io.quarkus.sample.super-heroes:ui-super-heroes | Battle UI |  | ui-super-heroes | quarkus, dev | project | dichiarato | ui-super-heroes/README.md:15 | quarkus dev | Starts the server and the hot reloading server of the front end, with Microcks in place of the fight service. |  |  |  | `{"tools": [{"name": "quarkus", "at": "ui-super-heroes/README.md:15"}, {"name": "docker", "at": "docs/src/main/resources/content/running-locally.md:62"}]}` | not measured | web | ui-super-heroes/pom.xml:143 | 8080 | ui-super-heroes/src/main/docker/Dockerfile.jvm:100 |  |  |  | yes |  |  | docs/src/main/resources/content/ui-super-heroes.md:43 |  |
| starts | io.quarkus.sample.super-heroes:ui-super-heroes | Battle UI |  | ui-super-heroes | ./mvnw, quarkus:dev | project | dichiarato | docs/src/main/resources/content/running-locally.md:59 | ./mvnw quarkus:dev | Starts the server in dev mode, as any other service. |  |  |  | `{"tools": [{"name": "java 25", "at": "ui-super-heroes/pom.xml:13"}, {"name": "docker", "at": "docs/src/main/resources/content/running-locally.md:62"}]}` | not measured | web | ui-super-heroes/pom.xml:143 | 8080 | ui-super-heroes/src/main/docker/Dockerfile.jvm:100 |  |  |  | yes |  |  |  |  |
| starts | io.quarkus.sample.super-heroes:ui-super-heroes | Battle UI |  | ui-super-heroes | quarkus, dev, -Dquarkus.profile=no-microcks | project | dichiarato | docs/src/main/resources/content/ui-super-heroes.md:73 | quarkus dev -Dquarkus.profile=no-microcks | Starts the server in dev mode against the real fight service. |  |  |  | `{"services": [{"name": "rest-fights", "at": "docs/src/main/resources/content/ui-super-heroes.md:70"}]}` | not measured | web | ui-super-heroes/src/main/resources/application.properties:36 | 8080 | ui-super-heroes/src/main/docker/Dockerfile.jvm:100 |  |  |  | yes |  |  |  |  |
| starts | io.quarkus.sample.super-heroes:ui-super-heroes | Battle UI |  | . | docker, run, -p, 8080:8080, -e, API_BASE_URL=http://localhost:8082, quay.io/quarkus-super-heroes/ui-super-heroes:latest | project | dichiarato | docs/src/main/resources/content/ui-super-heroes.md:79 | docker run -p 8080:8080 | Starts the published image of the front end. |  |  |  | `{"env": [{"name": "API_BASE_URL", "at": "docs/src/main/resources/content/ui-super-heroes.md:79"}]}` | not measured | web |  | 8080 | docs/src/main/resources/content/ui-super-heroes.md:79 | The image tags named elsewhere are java25-latest and native-latest; no workflow publishes the tag latest. |  |  | yes |  |  |  |  |
| starts | io.quarkus.sample.super-heroes:rest-narration |  |  | rest-narration | quarkus, dev, --clean, -Dquarkus.profile=openai, -Dquarkus.langchain4j.openai.api-key=$OPENAI_API_KEY | project | dichiarato | docs/src/main/resources/content/rest-narration.md:71 | quarkus dev --clean -Dquarkus.profile=openai | Starts the service in dev mode with live calls to OpenAI. |  |  |  | `{"env": [{"name": "OPENAI_API_KEY", "at": "rest-narration/src/main/resources/application.properties:9"}]}` | not measured |  | rest-narration/src/main/resources/application.properties:30 | 8087 | rest-narration/src/main/resources/application.properties:38 |  |  |  | yes |  |  |  |  |
| starts | io.quarkus.sample.super-heroes:rest-narration |  |  | rest-narration | java, -Dquarkus.profile=openai, -Dquarkus.langchain4j.openai.api-key=$OPENAI_API_KEY, -jar, target/quarkus-app/quarkus-run.jar | project | dichiarato | docs/src/main/resources/content/rest-narration.md:79 | -jar target/quarkus-app/quarkus-run.jar | Starts the built service with live calls to OpenAI. |  |  |  | `{"env": [{"name": "OPENAI_API_KEY", "at": "rest-narration/src/main/resources/application.properties:9"}]}` | not measured |  | rest-narration/src/main/resources/application.properties:30 | 8087 | rest-narration/src/main/resources/application.properties:38 |  | `[{"root": "rest-narration", "argv": ["./mvnw", "clean", "package", "-DskipTests"], "declared_in": "docs/src/main/resources/content/rest-narration.md:77"}]` |  | yes |  |  |  |  |
| starts | io.quarkus.sample.super-heroes:docs | Documentation site |  | docs | mvn, quarkus:dev | project | dichiarato | CLAUDE.md:85 | cd docs && mvn quarkus:dev | Starts the documentation site in dev mode. |  |  |  |  | not measured | web | docs/pom.xml:49 | 8080 | docs/src/main/resources/application.properties:3 |  |  |  | yes |  |  |  |  |
| starts | io.quarkus.sample.super-heroes:rest-heroes | Heroes List |  | rest-heroes | docker, compose, -f, deploy/docker-compose/java25.yml, up, --remove-orphans | project | dichiarato | docs/src/main/resources/content/rest-heroes.md:93 | docker compose -f deploy/docker-compose/java25.yml up --remove-orphans | Starts the published JVM image of the service with its database. |  |  |  |  | not measured | web | rest-heroes/deploy/docker-compose/java25.yml:21 | 8083 | rest-heroes/deploy/docker-compose/java25.yml:26 |  |  |  | yes |  |  | docs/src/main/resources/content/running-locally.md:44 |  |
| starts | io.quarkus.sample.super-heroes:rest-heroes | Heroes List |  | rest-heroes | docker, compose, -f, deploy/docker-compose/native.yml, up, --remove-orphans | project | dichiarato | docs/src/main/resources/content/rest-heroes.md:94 | docker compose -f deploy/docker-compose/native.yml up --remove-orphans | Starts the published native image of the service with its database. |  |  |  |  | not measured | web | rest-heroes/deploy/docker-compose/native.yml:21 | 8083 | rest-heroes/deploy/docker-compose/native.yml:26 |  |  |  | yes |  |  | docs/src/main/resources/content/running-locally.md:44 |  |
| starts | io.quarkus.sample.super-heroes:rest-villains | Villains List |  | rest-villains | docker, compose, -f, deploy/docker-compose/java25.yml, up, --remove-orphans | project | dichiarato | docs/src/main/resources/content/rest-villains.md:93 | docker compose -f deploy/docker-compose/java25.yml up --remove-orphans | Starts the published JVM image of the service with its database. |  |  |  |  | not measured | web | rest-villains/deploy/docker-compose/java25.yml:21 | 8084 | rest-villains/deploy/docker-compose/java25.yml:26 |  |  |  | yes |  |  | docs/src/main/resources/content/running-locally.md:45 |  |
| starts | io.quarkus.sample.super-heroes:rest-villains | Villains List |  | rest-villains | docker, compose, -f, deploy/docker-compose/native.yml, up, --remove-orphans | project | dichiarato | docs/src/main/resources/content/rest-villains.md:94 | docker compose -f deploy/docker-compose/native.yml up --remove-orphans | Starts the published native image of the service with its database. |  |  |  |  | not measured | web | rest-villains/deploy/docker-compose/native.yml:21 | 8084 | rest-villains/deploy/docker-compose/native.yml:26 |  |  |  | yes |  |  | docs/src/main/resources/content/running-locally.md:45 |  |
| starts | io.quarkus.sample.super-heroes:rest-fights |  |  | rest-fights | docker, compose, -f, deploy/docker-compose/java25.yml, up, --remove-orphans | project | dichiarato | docs/src/main/resources/content/rest-fights.md:185 | docker compose -f deploy/docker-compose/java25.yml up --remove-orphans | Starts the published JVM image of the service with its database, Kafka and the registry. |  |  |  |  | not measured |  | rest-fights/deploy/docker-compose/java25.yml:50 | 8082 | rest-fights/deploy/docker-compose/java25.yml:57 |  |  |  | yes |  |  | docs/src/main/resources/content/running-locally.md:46 | `[{"service": "apicurio", "port": 8086, "port_in": "rest-fights/deploy/docker-compose/java25.yml:24"}, {"service": "fights-kafka", "port": 9092, "port_in": "rest-fights/deploy/docker-compose/java25.yml:35"}, {"service": "rest-fights-java25", "port": 8082, "port_in": "rest-fights/deploy/docker-compose/java25.yml:57"}]` |
| starts | io.quarkus.sample.super-heroes:rest-fights |  |  | rest-fights | docker, compose, -f, deploy/docker-compose/native.yml, up, --remove-orphans | project | dichiarato | docs/src/main/resources/content/rest-fights.md:186 | docker compose -f deploy/docker-compose/native.yml up --remove-orphans | Starts the published native image of the service with its database, Kafka and the registry. |  |  |  |  | not measured |  | rest-fights/deploy/docker-compose/native.yml:50 | 8082 | rest-fights/deploy/docker-compose/native.yml:57 |  |  |  | yes |  |  | docs/src/main/resources/content/running-locally.md:46 |  |
| starts | io.quarkus.sample.super-heroes:rest-fights |  |  | rest-fights | docker, compose, -f, deploy/docker-compose/java25-all-downstream.yml, up, --remove-orphans | project | dichiarato | docs/src/main/resources/content/rest-fights.md:196 | java25-all-downstream.yml up --remove-orphans | Starts the service with its downstream services and their databases, from the published JVM images. |  |  |  |  | not measured |  | rest-fights/deploy/docker-compose/java25-all-downstream.yml:50 | 8082 | rest-fights/deploy/docker-compose/java25-all-downstream.yml:57 |  |  |  | yes |  |  |  | `[{"service": "rest-fights-java25", "port": 8082, "port_in": "rest-fights/deploy/docker-compose/java25-all-downstream.yml:57"}, {"service": "rest-villains-java25", "port": 8084, "port_in": "rest-fights/deploy/docker-compose/java25-all-downstream.yml:129"}, {"service": "rest-heroes-java25", "port": 8083, "port_in": "rest-fights/deploy/docker-compose/java25-all-downstream.yml:157"}, {"service": "rest-narration-java25", "port": 8087, "port_in": "rest-fights/deploy/docker-compose/java25-all-downstream.yml:183"}, {"service": "grpc-locations-java25", "port": 8089, "port_in": "rest-fights/deploy/docker-compose/java25-all-downstream.yml:206"}]` |
| starts | io.quarkus.sample.super-heroes:rest-fights |  |  | rest-fights | docker, compose, -f, deploy/docker-compose/native-all-downstream.yml, up, --remove-orphans | project | dichiarato | docs/src/main/resources/content/rest-fights.md:197 | native-all-downstream.yml up --remove-orphans | Starts the service with its downstream services and their databases, from the published native images. |  |  |  |  | not measured |  | rest-fights/deploy/docker-compose/native-all-downstream.yml:50 | 8082 | rest-fights/deploy/docker-compose/native-all-downstream.yml:57 |  |  |  | yes |  |  |  |  |
| prepares | io.quarkus.sample.super-heroes:rest-fights |  |  | . | docker, compose, -f, rest-heroes/deploy/docker-compose/java25.yml, -f, rest-villains/deploy/docker-compose/java25.yml, -f, rest-narration/deploy/docker-compose/java25.yml, -f, grpc-locations/deploy/docker-compose/java25.yml, up, --remove-orphans | project | dichiarato | docs/src/main/resources/content/rest-fights.md:207 | docker compose -f rest-heroes/deploy/docker-compose/java25.yml | Starts only the downstream services, for a fight service under development. |  |  |  |  | not measured |  | rest-heroes/deploy/docker-compose/java25.yml:21 |  |  |  |  |  | yes |  |  |  |  |
| prepares | io.quarkus.sample.super-heroes:rest-fights |  |  | . | docker, compose, -f, rest-heroes/deploy/docker-compose/native.yml, -f, rest-villains/deploy/docker-compose/native.yml, -f, rest-narration/deploy/docker-compose/native.yml, -f, grpc-locations/deploy/docker-compose/java25.yml, up, --remove-orphans | project | dichiarato | docs/src/main/resources/content/rest-fights.md:208 | docker compose -f rest-heroes/deploy/docker-compose/native.yml | Starts only the downstream services, native but for the locations. |  |  |  |  | not measured |  | rest-heroes/deploy/docker-compose/native.yml:21 |  |  |  |  |  | yes |  |  |  |  |
| starts | io.quarkus.sample.super-heroes:rest-narration |  |  | rest-narration | docker, compose, -f, deploy/docker-compose/java25.yml, up, --remove-orphans | project | dichiarato | docs/src/main/resources/content/rest-narration.md:100 | docker compose -f deploy/docker-compose/java25.yml up --remove-orphans | Starts the published JVM image of the service. |  |  |  |  | not measured |  | rest-narration/deploy/docker-compose/java25.yml:9 | 8087 | rest-narration/deploy/docker-compose/java25.yml:12 |  |  |  | yes |  |  | docs/src/main/resources/content/running-locally.md:47 |  |
| starts | io.quarkus.sample.super-heroes:rest-narration |  |  | rest-narration | docker, compose, -f, deploy/docker-compose/native.yml, up, --remove-orphans | project | dichiarato | docs/src/main/resources/content/rest-narration.md:101 | docker compose -f deploy/docker-compose/native.yml up --remove-orphans | Starts the published native image of the service. |  |  |  |  | not measured |  | rest-narration/deploy/docker-compose/native.yml:9 | 8087 | rest-narration/deploy/docker-compose/native.yml:12 |  |  |  | yes |  |  | docs/src/main/resources/content/running-locally.md:47 |  |
| starts | io.quarkus.sample.super-heroes:grpc-locations |  |  | grpc-locations | docker, compose, -f, deploy/docker-compose/java25.yml, up, --remove-orphans | project | dichiarato | docs/src/main/resources/content/grpc-locations.md:62 | docker compose -f deploy/docker-compose/java25.yml up --remove-orphans | Starts the published JVM image of the service with its database. |  |  |  |  | not measured |  | grpc-locations/deploy/docker-compose/java25.yml:23 | 8089 | grpc-locations/deploy/docker-compose/java25.yml:28 |  |  |  | yes |  |  | docs/src/main/resources/content/running-locally.md:49 |  |
| starts | io.quarkus.sample.super-heroes:grpc-locations |  |  | grpc-locations | docker, compose, -f, deploy/docker-compose/native.yml, up, --remove-orphans | project | dichiarato | docs/src/main/resources/content/grpc-locations.md:63 | docker compose -f deploy/docker-compose/native.yml up --remove-orphans | Starts the published native image of the service with its database. |  |  |  |  | not measured |  | grpc-locations/deploy/docker-compose/native.yml:23 | 8089 | grpc-locations/deploy/docker-compose/native.yml:28 |  |  |  | yes |  |  | docs/src/main/resources/content/running-locally.md:49 |  |
| starts | io.quarkus.sample.super-heroes:event-statistics | Event Statistics |  | event-statistics | docker, compose, -f, deploy/docker-compose/java25.yml, up, --remove-orphans | project | dichiarato | docs/src/main/resources/content/event-statistics.md:93 | docker compose -f deploy/docker-compose/java25.yml up --remove-orphans | Starts the published JVM image of the service with Kafka and the registry. |  |  |  |  | not measured | web | event-statistics/deploy/docker-compose/java25.yml:38 | 8085 | event-statistics/deploy/docker-compose/java25.yml:44 |  |  |  | yes |  |  | docs/src/main/resources/content/running-locally.md:48 | `[{"service": "apicurio", "port": 8086, "port_in": "event-statistics/deploy/docker-compose/java25.yml:12"}, {"service": "fights-kafka", "port": 9092, "port_in": "event-statistics/deploy/docker-compose/java25.yml:23"}, {"service": "event-statistics-java25", "port": 8085, "port_in": "event-statistics/deploy/docker-compose/java25.yml:44"}]` |
| starts | io.quarkus.sample.super-heroes:event-statistics | Event Statistics |  | event-statistics | docker, compose, -f, deploy/docker-compose/native.yml, up, --remove-orphans | project | dichiarato | docs/src/main/resources/content/event-statistics.md:94 | docker compose -f deploy/docker-compose/native.yml up --remove-orphans | Starts the published native image of the service with Kafka and the registry. |  |  |  |  | not measured | web | event-statistics/deploy/docker-compose/native.yml:38 | 8085 | event-statistics/deploy/docker-compose/native.yml:44 |  |  |  | yes |  |  | docs/src/main/resources/content/running-locally.md:48 |  |
| starts | io.quarkus.sample.super-heroes:ui-super-heroes | Battle UI |  | ui-super-heroes | docker, compose, -f, deploy/docker-compose/java25.yml, up | project | dichiarato | docs/src/main/resources/content/ui-super-heroes.md:91 | docker compose -f deploy/docker-compose/java25.yml up | Starts the published JVM image of the front end. |  |  |  |  | not measured | web | ui-super-heroes/deploy/docker-compose/java25.yml:9 | 8080 | ui-super-heroes/deploy/docker-compose/java25.yml:12 |  |  |  | yes |  |  |  |  |
| starts | io.quarkus.sample.super-heroes:ui-super-heroes | Battle UI |  | ui-super-heroes | docker, compose, -f, deploy/docker-compose/native.yml, up | project | dichiarato | docs/src/main/resources/content/ui-super-heroes.md:97 | docker compose -f deploy/docker-compose/native.yml up | Starts the published native image of the front end. |  |  |  |  | not measured | web | ui-super-heroes/deploy/docker-compose/native.yml:9 | 8080 | ui-super-heroes/deploy/docker-compose/native.yml:12 |  |  |  | yes |  |  |  |  |
| starts | io.quarkus.sample.super-heroes:event-statistics | Event Statistics |  | event-statistics | /opt/jboss/container/java/run/run-java.sh | project | dichiarato | event-statistics/src/main/docker/Dockerfile.jvm:105 | run-java.sh | Starts the service in its JVM image. |  |  |  | `{"env": [{"name": "JAVA_APP_JAR", "at": "event-statistics/src/main/docker/Dockerfile.jvm:103"}]}` | not measured | web |  | 8085 | event-statistics/src/main/docker/Dockerfile.jvm:100 |  |  |  |  |  |  |  |  |
| starts | io.quarkus.sample.super-heroes:event-statistics | Event Statistics |  | event-statistics | ./application, -Dquarkus.http.host=0.0.0.0 | project | dichiarato | event-statistics/src/main/docker/Dockerfile.native:30 | ./application | Starts the service in its native image. |  |  |  |  | not measured | web |  | 8085 | event-statistics/src/main/docker/Dockerfile.native:27 |  |  |  |  |  |  | event-statistics/src/main/docker/Dockerfile.native-distroless:23 |  |
| starts | io.quarkus.sample.super-heroes:grpc-locations |  |  | grpc-locations | /opt/jboss/container/java/run/run-java.sh | project | dichiarato | grpc-locations/src/main/docker/Dockerfile.jvm:105 | run-java.sh | Starts the service in its JVM image. |  |  |  | `{"env": [{"name": "JAVA_APP_JAR", "at": "grpc-locations/src/main/docker/Dockerfile.jvm:103"}]}` | not measured |  |  | 8089 | grpc-locations/src/main/docker/Dockerfile.jvm:100 |  |  |  |  |  |  |  |  |
| starts | io.quarkus.sample.super-heroes:grpc-locations |  |  | grpc-locations | ./application, -Dquarkus.http.host=0.0.0.0 | project | dichiarato | grpc-locations/src/main/docker/Dockerfile.native:30 | ./application | Starts the service in its native image. |  |  |  |  | not measured |  |  | 8089 | grpc-locations/src/main/docker/Dockerfile.native:27 |  |  |  |  |  |  | grpc-locations/src/main/docker/Dockerfile.native-distroless:23 |  |
| starts | io.quarkus.sample.super-heroes:rest-fights |  |  | rest-fights | /opt/jboss/container/java/run/run-java.sh | project | dichiarato | rest-fights/src/main/docker/Dockerfile.jvm:105 | run-java.sh | Starts the service in its JVM image. |  |  |  | `{"env": [{"name": "JAVA_APP_JAR", "at": "rest-fights/src/main/docker/Dockerfile.jvm:103"}]}` | not measured |  |  | 8082 | rest-fights/src/main/docker/Dockerfile.jvm:100 |  |  |  |  |  |  |  |  |
| starts | io.quarkus.sample.super-heroes:rest-fights |  |  | rest-fights | ./application, -Dquarkus.http.host=0.0.0.0 | project | dichiarato | rest-fights/src/main/docker/Dockerfile.native:30 | ./application | Starts the service in its native image. |  |  |  |  | not measured |  |  | 8082 | rest-fights/src/main/docker/Dockerfile.native:27 |  |  |  |  |  |  | rest-fights/src/main/docker/Dockerfile.native-distroless:23 |  |
| starts | io.quarkus.sample.super-heroes:rest-heroes | Heroes List |  | rest-heroes | /opt/jboss/container/java/run/run-java.sh | project | dichiarato | rest-heroes/src/main/docker/Dockerfile.jvm:105 | run-java.sh | Starts the service in its JVM image. |  |  |  | `{"env": [{"name": "JAVA_APP_JAR", "at": "rest-heroes/src/main/docker/Dockerfile.jvm:103"}]}` | not measured | web |  | 8083 | rest-heroes/src/main/docker/Dockerfile.jvm:100 |  |  |  |  |  |  |  |  |
| starts | io.quarkus.sample.super-heroes:rest-heroes | Heroes List |  | rest-heroes | ./application, -Dquarkus.http.host=0.0.0.0 | project | dichiarato | rest-heroes/src/main/docker/Dockerfile.native:30 | ./application | Starts the service in its native image. |  |  |  |  | not measured | web |  | 8083 | rest-heroes/src/main/docker/Dockerfile.native:27 |  |  |  |  |  |  | rest-heroes/src/main/docker/Dockerfile.native-distroless:23 |  |
| starts | io.quarkus.sample.super-heroes:rest-narration |  |  | rest-narration | /opt/jboss/container/java/run/run-java.sh | project | dichiarato | rest-narration/src/main/docker/Dockerfile.jvm:105 | run-java.sh | Starts the service in its JVM image. |  |  |  | `{"env": [{"name": "JAVA_APP_JAR", "at": "rest-narration/src/main/docker/Dockerfile.jvm:103"}]}` | not measured |  |  | 8087 | rest-narration/src/main/docker/Dockerfile.jvm:100 |  |  |  |  |  |  |  |  |
| starts | io.quarkus.sample.super-heroes:rest-narration |  |  | rest-narration | ./application, -Dquarkus.http.host=0.0.0.0 | project | dichiarato | rest-narration/src/main/docker/Dockerfile.native:30 | ./application | Starts the service in its native image. |  |  |  |  | not measured |  |  | 8087 | rest-narration/src/main/docker/Dockerfile.native:27 |  |  |  |  |  |  | rest-narration/src/main/docker/Dockerfile.native-distroless:23 |  |
| starts | io.quarkus.sample.super-heroes:rest-villains | Villains List |  | rest-villains | /opt/jboss/container/java/run/run-java.sh | project | dichiarato | rest-villains/src/main/docker/Dockerfile.jvm:105 | run-java.sh | Starts the service in its JVM image. |  |  |  | `{"env": [{"name": "JAVA_APP_JAR", "at": "rest-villains/src/main/docker/Dockerfile.jvm:103"}]}` | not measured | web |  | 8084 | rest-villains/src/main/docker/Dockerfile.jvm:100 |  |  |  |  |  |  |  |  |
| starts | io.quarkus.sample.super-heroes:rest-villains | Villains List |  | rest-villains | ./application, -Dquarkus.http.host=0.0.0.0 | project | dichiarato | rest-villains/src/main/docker/Dockerfile.native:30 | ./application | Starts the service in its native image. |  |  |  |  | not measured | web |  | 8084 | rest-villains/src/main/docker/Dockerfile.native:27 |  |  |  |  |  |  | rest-villains/src/main/docker/Dockerfile.native-distroless:23 |  |
| starts | io.quarkus.sample.super-heroes:ui-super-heroes | Battle UI |  | ui-super-heroes | /opt/jboss/container/java/run/run-java.sh | project | dichiarato | ui-super-heroes/src/main/docker/Dockerfile.jvm:105 | run-java.sh | Starts the front end in its JVM image. |  |  |  | `{"env": [{"name": "JAVA_APP_JAR", "at": "ui-super-heroes/src/main/docker/Dockerfile.jvm:103"}]}` | not measured | web |  | 8080 | ui-super-heroes/src/main/docker/Dockerfile.jvm:100 |  |  |  |  |  |  |  |  |
| starts | io.quarkus.sample.super-heroes:ui-super-heroes | Battle UI |  | ui-super-heroes | ./application, -Dquarkus.http.host=0.0.0.0 | project | dichiarato | ui-super-heroes/src/main/docker/Dockerfile.native:27 | ./application | Starts the front end in its native image. |  |  |  |  | not measured | web |  | 8080 | ui-super-heroes/src/main/docker/Dockerfile.native:24 |  |  |  |  |  |  | ui-super-heroes/src/main/docker/Dockerfile.native-micro:26 |  |
| starts |  |  |  | . | docker, compose, -f, deploy/docker-compose/java25.yml, up, --remove-orphans | project | dichiarato | docs/src/main/resources/content/running-locally.md:16 | docker compose -f deploy/docker-compose/java25.yml up --remove-orphans | Starts the whole system from the published JVM images. |  |  |  | `{"tools": [{"name": "docker", "at": "docs/src/main/resources/content/running-locally.md:27"}]}` | not measured |  | deploy/docker-compose/java25.yml:6 | 8080 | deploy/docker-compose/java25.yml:258 | The databases publish their ports on free ports of the host. |  |  | yes | yes |  |  | `[{"service": "apicurio", "port": 8086, "port_in": "deploy/docker-compose/java25.yml:24"}, {"service": "fights-kafka", "port": 9092, "port_in": "deploy/docker-compose/java25.yml:35"}, {"service": "rest-fights-java25", "port": 8082, "port_in": "deploy/docker-compose/java25.yml:57"}, {"service": "rest-villains-java25", "port": 8084, "port_in": "deploy/docker-compose/java25.yml:129"}, {"service": "rest-heroes-java25", "port": 8083, "port_in": "deploy/docker-compose/java25.yml:157"}, {"service": "rest-narration-java25", "port": 8087, "port_in": "deploy/docker-compose/java25.yml:183"}, {"service": "grpc-locations-java25", "port": 8089, "port_in": "deploy/docker-compose/java25.yml:206"}, {"service": "event-statistics-java25", "port": 8085, "port_in": "deploy/docker-compose/java25.yml:235"}, {"service": "ui-super-heroes-java25", "port": 8080, "port_in": "deploy/docker-compose/java25.yml:258"}]` |
| starts |  |  |  | . | docker, compose, -f, deploy/docker-compose/native.yml, up, --remove-orphans | project | dichiarato | docs/src/main/resources/content/running-locally.md:17 | docker compose -f deploy/docker-compose/native.yml up --remove-orphans | Starts the whole system from the published native images. |  |  |  | `{"tools": [{"name": "docker", "at": "docs/src/main/resources/content/running-locally.md:27"}]}` | not measured |  | deploy/docker-compose/native.yml:50 | 8080 | deploy/docker-compose/native.yml:258 |  |  |  | yes | yes |  |  | `[{"service": "apicurio", "port": 8086, "port_in": "deploy/docker-compose/native.yml:24"}, {"service": "fights-kafka", "port": 9092, "port_in": "deploy/docker-compose/native.yml:35"}, {"service": "rest-fights-native", "port": 8082, "port_in": "deploy/docker-compose/native.yml:57"}, {"service": "rest-villains-native", "port": 8084, "port_in": "deploy/docker-compose/native.yml:129"}, {"service": "rest-heroes-native", "port": 8083, "port_in": "deploy/docker-compose/native.yml:157"}, {"service": "rest-narration-native", "port": 8087, "port_in": "deploy/docker-compose/native.yml:183"}, {"service": "grpc-locations-native", "port": 8089, "port_in": "deploy/docker-compose/native.yml:206"}, {"service": "event-statistics-native", "port": 8085, "port_in": "deploy/docker-compose/native.yml:235"}, {"service": "ui-super-heroes-native", "port": 8080, "port_in": "deploy/docker-compose/native.yml:258"}]` |
| starts |  | Quarkus Micrometer OpenTelemetry |  | . | docker, compose, -f, deploy/docker-compose/java25.yml, -f, deploy/docker-compose/monitoring.yml, up, --remove-orphans | project | dichiarato | docs/src/main/resources/content/running-locally.md:22 | -f deploy/docker-compose/monitoring.yml up --remove-orphans | Starts the whole system with the monitoring stack and its dashboard. |  |  |  | `{"tools": [{"name": "docker", "at": "docs/src/main/resources/content/running-locally.md:27"}]}` | not measured | web | deploy/docker-compose/monitoring.yml:4 | 3000 | deploy/docker-compose/monitoring.yml:7 |  |  |  | yes | yes |  |  | `[{"service": "otel-lgtm", "port": 3000, "port_in": "deploy/docker-compose/monitoring.yml:7"}, {"service": "otel-lgtm", "port": 4317, "port_in": "deploy/docker-compose/monitoring.yml:8"}, {"service": "otel-lgtm", "port": 4318, "port_in": "deploy/docker-compose/monitoring.yml:9"}, {"service": "ui-super-heroes-java25", "port": 8080, "port_in": "deploy/docker-compose/java25.yml:258"}]` |
| starts |  |  |  | . | kubectl, apply, -f, deploy/k8s/java25-minikube.yml | project | dichiarato | docs/src/main/resources/content/deploying.md:26 | kubectl apply -f deploy/k8s/java25-minikube.yml | Deploys the whole system to Minikube from the generated descriptor. |  |  |  |  | not measured |  |  |  |  | The same folder has the descriptors of the JVM and native images for Kubernetes, OpenShift and Knative; they hold Secret manifests and were not opened. |  |  | yes | yes |  |  |  |
| prepares |  |  |  | . | helm, dependency, update, deploy/helm/kubernetes | project | dichiarato | docs/src/main/resources/content/deploying.md:60 | helm dependency update deploy/helm/kubernetes | Fetches the charts of the services into the umbrella chart. |  |  |  |  | not measured |  | deploy/helm/kubernetes/Chart.yaml:1 |  |  |  |  |  | yes | yes |  | docs/src/main/resources/content/deploying.md:67 |  |
| starts |  |  |  | . | helm, install, super-heroes, deploy/helm/kubernetes, -f, deploy/helm/kubernetes/values-java25.yaml | project | dichiarato | docs/src/main/resources/content/deploying.md:61 | helm install super-heroes deploy/helm/kubernetes -f deploy/helm/kubernetes/values-java25.yaml | Deploys the whole system with Helm from the JVM images. |  |  |  |  | not measured |  | deploy/helm/kubernetes/Chart.yaml:1 |  |  |  | `[{"root": ".", "argv": ["helm", "dependency", "update", "deploy/helm/kubernetes"], "declared_in": "docs/src/main/resources/content/deploying.md:60"}]` |  | yes | yes |  |  |  |
| starts |  |  |  | . | helm, install, super-heroes, deploy/helm/kubernetes, -f, deploy/helm/kubernetes/values-native.yaml | project | dichiarato | docs/src/main/resources/content/deploying.md:68 | helm install super-heroes deploy/helm/kubernetes -f deploy/helm/kubernetes/values-native.yaml | Deploys the whole system with Helm from the native images. |  |  |  |  | not measured |  | deploy/helm/kubernetes/Chart.yaml:1 |  |  |  | `[{"root": ".", "argv": ["helm", "dependency", "update", "deploy/helm/kubernetes"], "declared_in": "docs/src/main/resources/content/deploying.md:67"}]` |  | yes | yes |  |  |  |
| tests | io.quarkus.sample.super-heroes:jmeter-scripts |  |  | scripts/jmeter | ./mvnw, clean, verify | project | dichiarato | scripts/jmeter/README.md:9 | ./mvnw clean verify | Runs the load test of the fight service. |  | jmeter | integration | `{"services": [{"name": "rest-fights", "at": "scripts/jmeter/src/test/jmeter/user.properties:8"}]}` | not measured |  | scripts/jmeter/pom.xml:16 |  |  |  |  |  | yes |  |  |  |  |
| tests | io.quarkus.sample.super-heroes:jmeter-scripts |  |  | scripts/jmeter | ./mvnw, jmeter:configure, jmeter:gui, -DguiTestFile=src/test/jmeter/fight.jmx | project | dichiarato | scripts/jmeter/README.md:8 | ./mvnw jmeter:configure jmeter:gui | Opens the load test in the window of JMeter. |  | jmeter | integration |  | not measured |  | scripts/jmeter/pom.xml:16 |  |  |  |  |  | yes |  | yes |  |  |
| debug | io.quarkus.sample.super-heroes:event-statistics |  |  | event-statistics | docker, run, -i, --rm, -p, 8085:8085, -p, 5005:5005, -e, JAVA_ENABLE_DEBUG="true", quarkus/event-statistics-jvm25 | project | dichiarato | event-statistics/src/main/docker/Dockerfile.jvm:21 | -p 5005:5005 -e JAVA_ENABLE_DEBUG | Starts the JVM image with the debug port open. |  |  |  | `{"env": [{"name": "JAVA_ENABLE_DEBUG", "at": "event-statistics/src/main/docker/Dockerfile.jvm:21"}]}` | not measured |  | event-statistics/src/main/docker/Dockerfile.jvm:105 |  |  | The command is in a comment of the Dockerfile. |  |  | yes |  |  |  |  |
| debug | io.quarkus.sample.super-heroes:grpc-locations |  |  | grpc-locations | docker, run, -i, --rm, -p, 8089:8089, -p, 5005:5005, -e, JAVA_ENABLE_DEBUG="true", quarkus/grpc-locations-jvm25 | project | dichiarato | grpc-locations/src/main/docker/Dockerfile.jvm:21 | -p 5005:5005 -e JAVA_ENABLE_DEBUG | Starts the JVM image with the debug port open. |  |  |  | `{"env": [{"name": "JAVA_ENABLE_DEBUG", "at": "grpc-locations/src/main/docker/Dockerfile.jvm:21"}]}` | not measured |  | grpc-locations/src/main/docker/Dockerfile.jvm:105 |  |  | The command is in a comment of the Dockerfile. |  |  | yes |  |  |  |  |
| debug | io.quarkus.sample.super-heroes:rest-fights |  |  | rest-fights | docker, run, -i, --rm, -p, 8082:8082, -p, 5005:5005, -e, JAVA_ENABLE_DEBUG="true", quarkus/rest-fights-jvm25 | project | dichiarato | rest-fights/src/main/docker/Dockerfile.jvm:21 | -p 5005:5005 -e JAVA_ENABLE_DEBUG | Starts the JVM image with the debug port open. |  |  |  | `{"env": [{"name": "JAVA_ENABLE_DEBUG", "at": "rest-fights/src/main/docker/Dockerfile.jvm:21"}]}` | not measured |  | rest-fights/src/main/docker/Dockerfile.jvm:105 |  |  | The command is in a comment of the Dockerfile. |  |  | yes |  |  |  |  |
| debug | io.quarkus.sample.super-heroes:rest-heroes |  |  | rest-heroes | docker, run, -i, --rm, -p, 8083:8083, -p, 5005:5005, -e, JAVA_ENABLE_DEBUG="true", quarkus/rest-heroes-jvm25 | project | dichiarato | rest-heroes/src/main/docker/Dockerfile.jvm:21 | -p 5005:5005 -e JAVA_ENABLE_DEBUG | Starts the JVM image with the debug port open. |  |  |  | `{"env": [{"name": "JAVA_ENABLE_DEBUG", "at": "rest-heroes/src/main/docker/Dockerfile.jvm:21"}]}` | not measured |  | rest-heroes/src/main/docker/Dockerfile.jvm:105 |  |  | The command is in a comment of the Dockerfile. |  |  | yes |  |  |  |  |
| debug | io.quarkus.sample.super-heroes:rest-narration |  |  | rest-narration | docker, run, -i, --rm, -p, 8087:8087, -p, 5005:5005, -e, JAVA_ENABLE_DEBUG="true", quarkus/rest-narration-jvm25 | project | dichiarato | rest-narration/src/main/docker/Dockerfile.jvm:21 | -p 5005:5005 -e JAVA_ENABLE_DEBUG | Starts the JVM image with the debug port open. |  |  |  | `{"env": [{"name": "JAVA_ENABLE_DEBUG", "at": "rest-narration/src/main/docker/Dockerfile.jvm:21"}]}` | not measured |  | rest-narration/src/main/docker/Dockerfile.jvm:105 |  |  | The command is in a comment of the Dockerfile. |  |  | yes |  |  |  |  |
| debug | io.quarkus.sample.super-heroes:rest-villains |  |  | rest-villains | docker, run, -i, --rm, -p, 8084:8084, -p, 5005:5005, -e, JAVA_ENABLE_DEBUG="true", quarkus/rest-villains-jvm25 | project | dichiarato | rest-villains/src/main/docker/Dockerfile.jvm:21 | -p 5005:5005 -e JAVA_ENABLE_DEBUG | Starts the JVM image with the debug port open. |  |  |  | `{"env": [{"name": "JAVA_ENABLE_DEBUG", "at": "rest-villains/src/main/docker/Dockerfile.jvm:21"}]}` | not measured |  | rest-villains/src/main/docker/Dockerfile.jvm:105 |  |  | The command is in a comment of the Dockerfile. |  |  | yes |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | root | argv | source | grade | what | why | rests_on | before | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | io.quarkus.sample.super-heroes:ui-super-heroes | ui-super-heroes | java, -agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=*:5005, -jar, target/quarkus-app/quarkus-run.jar | proposal | proposto | Starts the packaged server with the debug port open. | The packaged server is the jar that the image copies from target/quarkus-app, and JDWP is the way to attach to a JVM; the Dockerfile names 5005 as the debug port. | ui-super-heroes/src/main/docker/Dockerfile.jvm:17, ui-super-heroes/src/main/docker/Dockerfile.jvm:95, ui-super-heroes/src/main/docker/Dockerfile.jvm:103, docs/src/main/resources/content/ui-super-heroes.md:29 | `[{"root": "ui-super-heroes", "argv": ["quarkus", "package"], "declared_in": "docs/src/main/resources/content/ui-super-heroes.md:29"}]` | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| API_BASE_URL | Base address of the fight service that the page calls. | no | io.quarkus.sample.super-heroes:ui-super-heroes | starts | ui-super-heroes/src/main/java/io/quarkus/sample/superheroes/ui/EnvResource.java:22 | no | ui-super-heroes/src/main/resources/application.properties:12 | `[{"where": "compose", "at": "deploy/docker-compose/java25.yml:261", "how": "literal"}, {"where": "docs", "at": "docs/src/main/resources/content/ui-super-heroes.md:79", "how": "literal"}]` |  |
| CALCULATE_API_BASE_URL | Makes the page work out the address of the fight service from its own. | no | io.quarkus.sample.super-heroes:ui-super-heroes | starts | ui-super-heroes/src/main/java/io/quarkus/sample/superheroes/ui/EnvResource.java:25 | no | ui-super-heroes/src/main/java/io/quarkus/sample/superheroes/ui/EnvResource.java:25 | `[{"where": "deployment", "at": "ui-super-heroes/src/main/resources/application.properties:67", "how": "literal"}, {"where": "deployment", "at": "ui-super-heroes/src/main/resources/application.properties:77", "how": "literal"}, {"where": "docs", "at": "docs/src/main/resources/content/ui-super-heroes.md:74", "how": "literal"}]` |  |
| QUARKUS_MONGODB_HOSTS | Address of MongoDB, needed outside dev mode and tests. | no | io.quarkus.sample.super-heroes:rest-fights | starts | deploy/docker-compose/java25.yml:59 | no |  | `[{"where": "compose", "at": "deploy/docker-compose/java25.yml:59", "how": "literal"}, {"where": "deployment", "at": "rest-fights/src/main/kubernetes/kubernetes.yml:12", "how": "literal"}, {"where": "deployment", "at": "rest-fights/src/main/resources/application.properties:185", "how": "literal"}]` |  |
| QUARKUS_MONGODB_CREDENTIALS_USERNAME | User of the fights database, needed outside dev mode and tests. | no | io.quarkus.sample.super-heroes:rest-fights | starts | deploy/docker-compose/java25.yml:62 | no |  | `[{"where": "compose", "at": "deploy/docker-compose/java25.yml:62", "how": "literal"}, {"where": "docs", "at": "docs/src/main/resources/content/rest-fights.md:163", "how": "literal"}]` |  |
| QUARKUS_MONGODB_CREDENTIALS_PASSWORD | Password of the fights database, needed outside dev mode and tests. | yes | io.quarkus.sample.super-heroes:rest-fights | starts | deploy/docker-compose/java25.yml:63 | no |  | `[{"where": "compose", "at": "deploy/docker-compose/java25.yml:63", "how": "literal"}, {"where": "compose", "at": "rest-fights/src/main/docker-compose/java25.yml:16", "how": "literal"}, {"where": "docs", "at": "docs/src/main/resources/content/rest-fights.md:164", "how": "literal"}]` |  |
| QUARKUS_LIQUIBASE_MONGODB_MIGRATE_AT_START | Whether the sample fights are loaded at start. | no | io.quarkus.sample.super-heroes:rest-fights | starts | rest-fights/src/main/resources/application.properties:22 | no | rest-fights/src/main/resources/application.properties:22 | `[{"where": "compose", "at": "deploy/docker-compose/java25.yml:61", "how": "literal"}, {"where": "deployment", "at": "rest-fights/src/main/kubernetes/kubernetes.yml:11", "how": "literal"}, {"where": "deployment", "at": "rest-fights/src/main/resources/application.properties:184", "how": "literal"}]` |  |
| KAFKA_BOOTSTRAP_SERVERS | Address of Kafka, needed outside dev mode and tests. | no | io.quarkus.sample.super-heroes:rest-fights, io.quarkus.sample.super-heroes:event-statistics | starts | deploy/docker-compose/java25.yml:60 | no |  | `[{"where": "compose", "at": "deploy/docker-compose/java25.yml:60", "how": "literal"}, {"where": "compose", "at": "deploy/docker-compose/java25.yml:237", "how": "literal"}, {"where": "deployment", "at": "rest-fights/src/main/kubernetes/kubernetes.yml:28", "how": "literal"}, {"where": "deployment", "at": "rest-fights/src/main/resources/application.properties:182", "how": "literal"}]` |  |
| MP_MESSAGING_CONNECTOR_SMALLRYE_KAFKA_APICURIO_REGISTRY_URL | Address of the schema registry, needed outside dev mode and tests. | no | io.quarkus.sample.super-heroes:rest-fights, io.quarkus.sample.super-heroes:event-statistics | starts | deploy/docker-compose/java25.yml:69 | no |  | `[{"where": "compose", "at": "deploy/docker-compose/java25.yml:69", "how": "literal"}, {"where": "compose", "at": "deploy/docker-compose/java25.yml:238", "how": "literal"}, {"where": "deployment", "at": "rest-fights/src/main/kubernetes/kubernetes.yml:29", "how": "literal"}, {"where": "deployment", "at": "rest-fights/src/main/resources/application.properties:183", "how": "literal"}]` |  |
| QUARKUS_STORK_HERO_SERVICE_SERVICE_DISCOVERY_ADDRESS_LIST | Address of the hero service. | no | io.quarkus.sample.super-heroes:rest-fights | starts | rest-fights/src/main/resources/application.properties:50 | no | rest-fights/src/main/resources/application.properties:50 | `[{"where": "compose", "at": "deploy/docker-compose/java25.yml:64", "how": "literal"}]` |  |
| QUARKUS_STORK_VILLAIN_SERVICE_SERVICE_DISCOVERY_ADDRESS_LIST | Address of the villain service. | no | io.quarkus.sample.super-heroes:rest-fights | starts | rest-fights/src/main/resources/application.properties:53 | no | rest-fights/src/main/resources/application.properties:53 | `[{"where": "compose", "at": "deploy/docker-compose/java25.yml:65", "how": "literal"}]` |  |
| QUARKUS_STORK_NARRATION_SERVICE_SERVICE_DISCOVERY_ADDRESS_LIST | Address of the narration service. | no | io.quarkus.sample.super-heroes:rest-fights | starts | rest-fights/src/main/resources/application.properties:56 | no | rest-fights/src/main/resources/application.properties:56 | `[{"where": "compose", "at": "deploy/docker-compose/java25.yml:66", "how": "literal"}]` |  |
| QUARKUS_GRPC_CLIENTS_LOCATIONS_HOST | Host of the location service. | no | io.quarkus.sample.super-heroes:rest-fights | starts | rest-fights/src/main/resources/application.properties:41 | no | rest-fights/src/main/resources/application.properties:41 | `[{"where": "compose", "at": "deploy/docker-compose/java25.yml:67", "how": "literal"}, {"where": "deployment", "at": "rest-fights/src/main/kubernetes/kubernetes.yml:25", "how": "literal"}]` |  |
| QUARKUS_GRPC_CLIENTS_LOCATIONS_PORT | Port of the location service. | no | io.quarkus.sample.super-heroes:rest-fights | starts | rest-fights/src/main/resources/application.properties:42 | no | rest-fights/src/main/resources/application.properties:42 | `[{"where": "compose", "at": "deploy/docker-compose/java25.yml:68", "how": "literal"}, {"where": "deployment", "at": "rest-fights/src/main/kubernetes/kubernetes.yml:26", "how": "literal"}]` |  |
| QUARKUS_REST_CLIENT_HERO_CLIENT_URL | Address of the hero client. | no | io.quarkus.sample.super-heroes:rest-fights | starts | rest-fights/src/main/resources/application.properties:29 | no | rest-fights/src/main/resources/application.properties:29 | `[{"where": "deployment", "at": "rest-fights/src/main/resources/application.properties:186", "how": "literal"}]` |  |
| QUARKUS_REST_CLIENT_NARRATION_CLIENT_URL | Address of the narration client. | no | io.quarkus.sample.super-heroes:rest-fights | starts | rest-fights/src/main/resources/application.properties:30 | no | rest-fights/src/main/resources/application.properties:30 | `[{"where": "deployment", "at": "rest-fights/src/main/resources/application.properties:187", "how": "literal"}]` |  |
| FIGHT_VILLAIN_CLIENT_BASE_URL | Address of the villain client. | no | io.quarkus.sample.super-heroes:rest-fights | starts | rest-fights/src/main/java/io/quarkus/sample/superheroes/fight/config/FightConfig.java:127 | no | rest-fights/src/main/resources/application.properties:32 | `[{"where": "deployment", "at": "rest-fights/src/main/resources/application.properties:188", "how": "literal"}]` |  |
| QUARKUS_OTEL_EXPORTER_OTLP_ENDPOINT | Address of the telemetry collector. | no | io.quarkus.sample.super-heroes:rest-fights, io.quarkus.sample.super-heroes:rest-villains, io.quarkus.sample.super-heroes:rest-heroes, io.quarkus.sample.super-heroes:rest-narration, io.quarkus.sample.super-heroes:grpc-locations, io.quarkus.sample.super-heroes:event-statistics, io.quarkus.sample.super-heroes:ui-super-heroes | starts | deploy/docker-compose/java25.yml:70, deploy/docker-compose/java25.yml:136, deploy/docker-compose/java25.yml:164, deploy/docker-compose/java25.yml:185, deploy/docker-compose/java25.yml:213, deploy/docker-compose/java25.yml:239 | no |  | `[{"where": "compose", "at": "deploy/docker-compose/java25.yml:70", "how": "literal"}, {"where": "compose", "at": "deploy/docker-compose/java25.yml:136", "how": "literal"}, {"where": "compose", "at": "deploy/docker-compose/java25.yml:164", "how": "literal"}, {"where": "compose", "at": "deploy/docker-compose/java25.yml:185", "how": "literal"}, {"where": "compose", "at": "deploy/docker-compose/java25.yml:213", "how": "literal"}, {"where": "compose", "at": "deploy/docker-compose/java25.yml:239", "how": "literal"}, {"where": "deployment", "at": "rest-fights/src/main/kubernetes/kubernetes.yml:27", "how": "literal"}]` | telemetry |
| QUARKUS_DATASOURCE_JDBC_URL | Address of the database, needed outside dev mode and tests. | no | io.quarkus.sample.super-heroes:rest-villains, io.quarkus.sample.super-heroes:grpc-locations | starts | deploy/docker-compose/java25.yml:131, deploy/docker-compose/java25.yml:208 | no |  | `[{"where": "compose", "at": "deploy/docker-compose/java25.yml:131", "how": "literal"}, {"where": "compose", "at": "deploy/docker-compose/java25.yml:208", "how": "literal"}]` |  |
| QUARKUS_DATASOURCE_REACTIVE_URL | Address of the heroes database, needed outside dev mode and tests. | no | io.quarkus.sample.super-heroes:rest-heroes | starts | deploy/docker-compose/java25.yml:159 | no |  | `[{"where": "compose", "at": "deploy/docker-compose/java25.yml:159", "how": "literal"}]` |  |
| QUARKUS_DATASOURCE_USERNAME | User of the database, needed outside dev mode and tests. | no | io.quarkus.sample.super-heroes:rest-villains, io.quarkus.sample.super-heroes:rest-heroes, io.quarkus.sample.super-heroes:grpc-locations | starts | deploy/docker-compose/java25.yml:133, deploy/docker-compose/java25.yml:161, deploy/docker-compose/java25.yml:210 | no |  | `[{"where": "compose", "at": "deploy/docker-compose/java25.yml:133", "how": "literal"}, {"where": "compose", "at": "deploy/docker-compose/java25.yml:161", "how": "literal"}, {"where": "compose", "at": "deploy/docker-compose/java25.yml:210", "how": "literal"}]` |  |
| QUARKUS_DATASOURCE_PASSWORD | Password of the database, needed outside dev mode and tests. | yes | io.quarkus.sample.super-heroes:rest-villains, io.quarkus.sample.super-heroes:rest-heroes, io.quarkus.sample.super-heroes:grpc-locations | starts | deploy/docker-compose/java25.yml:134, deploy/docker-compose/java25.yml:162, deploy/docker-compose/java25.yml:211 | no |  | `[{"where": "compose", "at": "deploy/docker-compose/java25.yml:134", "how": "literal"}, {"where": "compose", "at": "deploy/docker-compose/java25.yml:162", "how": "literal"}, {"where": "compose", "at": "deploy/docker-compose/java25.yml:211", "how": "literal"}, {"where": "docs", "at": "docs/src/main/resources/content/rest-heroes.md:81", "how": "literal"}, {"where": "docs", "at": "docs/src/main/resources/content/rest-villains.md:81", "how": "literal"}, {"where": "docs", "at": "docs/src/main/resources/content/grpc-locations.md:50", "how": "literal"}]` |  |
| QUARKUS_HIBERNATE_ORM_SCHEMA_MANAGEMENT_STRATEGY | Whether the schema is created or only checked at start. | no | io.quarkus.sample.super-heroes:rest-villains, io.quarkus.sample.super-heroes:rest-heroes, io.quarkus.sample.super-heroes:grpc-locations | starts | rest-villains/src/main/resources/application.properties:11, rest-heroes/src/main/resources/application.yml:26, grpc-locations/src/main/resources/application.yml:40 | no | rest-villains/src/main/resources/application.properties:11 | `[{"where": "compose", "at": "deploy/docker-compose/java25.yml:132", "how": "literal"}, {"where": "compose", "at": "deploy/docker-compose/java25.yml:160", "how": "literal"}, {"where": "compose", "at": "deploy/docker-compose/java25.yml:209", "how": "literal"}]` |  |
| QUARKUS_HIBERNATE_ORM_SQL_LOAD_SCRIPT | The script of sample data run at start. | no | io.quarkus.sample.super-heroes:rest-villains, io.quarkus.sample.super-heroes:rest-heroes, io.quarkus.sample.super-heroes:grpc-locations | starts | rest-villains/src/main/resources/application.properties:36, rest-heroes/src/main/resources/application.yml:108, grpc-locations/src/main/resources/application.yml:100 | no | rest-villains/src/main/resources/application.properties:36 | `[{"where": "compose", "at": "deploy/docker-compose/java25.yml:135", "how": "literal"}, {"where": "compose", "at": "deploy/docker-compose/java25.yml:163", "how": "literal"}, {"where": "compose", "at": "deploy/docker-compose/java25.yml:212", "how": "literal"}]` |  |
| OPENAI_API_KEY | Key of OpenAI, for live calls. | yes | io.quarkus.sample.super-heroes:rest-narration | starts | rest-narration/src/main/resources/application.properties:9, rest-narration/deploy-openai-key.sh:6 | no | rest-narration/src/main/resources/application.properties:9 | `[{"where": "deployment", "at": "deploy/helm/kubernetes/values-java25.yaml:43", "how": "literal"}, {"where": "deployment", "at": "rest-narration/deploy/helm/kubernetes/values-java25.yaml:4", "how": "literal"}]` | narration and images written by OpenAI |
| QUARKUS_LANGCHAIN4J_OPENAI_API_KEY | The same key, as the property of the extension. | yes | io.quarkus.sample.super-heroes:rest-narration | starts | docs/src/main/resources/content/rest-narration.md:90 | no | rest-narration/src/main/resources/application.properties:9 | `[{"where": "docs", "at": "docs/src/main/resources/content/rest-narration.md:90", "how": "empty"}]` | narration and images written by OpenAI |
| QUARKUS_PROFILE | The profile of the deployed narration service. | no | io.quarkus.sample.super-heroes:rest-narration | starts | rest-narration/deploy-openai-key.sh:8 | no |  | `[{"where": "script", "at": "rest-narration/deploy-openai-key.sh:8", "how": "literal"}]` | narration and images written by OpenAI |
| QUARKUS_LANGCHAIN4J_OPENAI_TIMEOUT | Time allowed to the calls to OpenAI. | no | io.quarkus.sample.super-heroes:rest-narration | starts | rest-narration/src/main/resources/application.properties:16 | no | rest-narration/src/main/resources/application.properties:16 | `[{"where": "script", "at": "rest-narration/deploy-openai-key.sh:9", "how": "literal"}]` |  |
| QUARKUS_LIVE_RELOAD_PASSWORD | Password of the remote live reload. | yes | io.quarkus.sample.super-heroes:rest-fights | debug | rest-fights/src/main/resources/application.properties:192 | no | rest-fights/src/main/resources/application.properties:179 | `[{"where": "deployment", "at": "rest-fights/src/main/resources/application.properties:192", "how": "literal"}]` | remote dev mode on OpenShift |
| QUARKUS_LAUNCH_DEVMODE | Starts the deployed service in dev mode. | no | io.quarkus.sample.super-heroes:rest-fights | debug | rest-fights/src/main/resources/application.properties:190 | no |  | `[{"where": "deployment", "at": "rest-fights/src/main/resources/application.properties:190", "how": "literal"}]` | remote dev mode on OpenShift |
| QUARKUS_DEVSERVICES_ENABLED | Turns Dev Services off in the deployed service. | no | io.quarkus.sample.super-heroes:rest-fights | debug | rest-fights/src/main/resources/application.properties:191 | no |  | `[{"where": "deployment", "at": "rest-fights/src/main/resources/application.properties:191", "how": "literal"}]` | remote dev mode on OpenShift |
| JAVA_ENABLE_DEBUG | Opens the debug port of the JVM image. | no | io.quarkus.sample.super-heroes:event-statistics, io.quarkus.sample.super-heroes:grpc-locations, io.quarkus.sample.super-heroes:rest-fights, io.quarkus.sample.super-heroes:rest-heroes, io.quarkus.sample.super-heroes:rest-narration, io.quarkus.sample.super-heroes:rest-villains | debug | event-statistics/src/main/docker/Dockerfile.jvm:21, grpc-locations/src/main/docker/Dockerfile.jvm:21, rest-fights/src/main/docker/Dockerfile.jvm:21, rest-heroes/src/main/docker/Dockerfile.jvm:21, rest-narration/src/main/docker/Dockerfile.jvm:21, rest-villains/src/main/docker/Dockerfile.jvm:21 | yes |  | `[{"where": "docs", "at": "event-statistics/src/main/docker/Dockerfile.jvm:21", "how": "literal"}, {"where": "docs", "at": "grpc-locations/src/main/docker/Dockerfile.jvm:21", "how": "literal"}, {"where": "docs", "at": "rest-fights/src/main/docker/Dockerfile.jvm:21", "how": "literal"}, {"where": "docs", "at": "rest-heroes/src/main/docker/Dockerfile.jvm:21", "how": "literal"}, {"where": "docs", "at": "rest-narration/src/main/docker/Dockerfile.jvm:21", "how": "literal"}, {"where": "docs", "at": "rest-villains/src/main/docker/Dockerfile.jvm:21", "how": "literal"}, {"where": "deployment", "at": "rest-fights/src/main/resources/application.properties:189", "how": "literal"}]` |  |
| JAVA_OPTS_APPEND | Options of the JVM in the image. | no | io.quarkus.sample.super-heroes:event-statistics, io.quarkus.sample.super-heroes:grpc-locations, io.quarkus.sample.super-heroes:rest-fights, io.quarkus.sample.super-heroes:rest-heroes, io.quarkus.sample.super-heroes:rest-narration, io.quarkus.sample.super-heroes:rest-villains, io.quarkus.sample.super-heroes:ui-super-heroes | starts | event-statistics/src/main/docker/Dockerfile.jvm:102, grpc-locations/src/main/docker/Dockerfile.jvm:102, rest-fights/src/main/docker/Dockerfile.jvm:102, rest-heroes/src/main/docker/Dockerfile.jvm:102, rest-narration/src/main/docker/Dockerfile.jvm:102, rest-villains/src/main/docker/Dockerfile.jvm:102, ui-super-heroes/src/main/docker/Dockerfile.jvm:102 | no | rest-heroes/src/main/docker/Dockerfile.jvm:102 | `[{"where": "dockerfile", "at": "event-statistics/src/main/docker/Dockerfile.jvm:102", "how": "literal"}, {"where": "dockerfile", "at": "grpc-locations/src/main/docker/Dockerfile.jvm:102", "how": "literal"}, {"where": "dockerfile", "at": "rest-fights/src/main/docker/Dockerfile.jvm:102", "how": "literal"}, {"where": "dockerfile", "at": "rest-heroes/src/main/docker/Dockerfile.jvm:102", "how": "literal"}, {"where": "dockerfile", "at": "rest-narration/src/main/docker/Dockerfile.jvm:102", "how": "literal"}, {"where": "dockerfile", "at": "rest-villains/src/main/docker/Dockerfile.jvm:102", "how": "literal"}, {"where": "dockerfile", "at": "ui-super-heroes/src/main/docker/Dockerfile.jvm:102", "how": "literal"}]` |  |
| JAVA_APP_JAR | The jar that the image starts. | no | io.quarkus.sample.super-heroes:event-statistics, io.quarkus.sample.super-heroes:grpc-locations, io.quarkus.sample.super-heroes:rest-fights, io.quarkus.sample.super-heroes:rest-heroes, io.quarkus.sample.super-heroes:rest-narration, io.quarkus.sample.super-heroes:rest-villains, io.quarkus.sample.super-heroes:ui-super-heroes | starts | event-statistics/src/main/docker/Dockerfile.jvm:103, grpc-locations/src/main/docker/Dockerfile.jvm:103, rest-fights/src/main/docker/Dockerfile.jvm:103, rest-heroes/src/main/docker/Dockerfile.jvm:103, rest-narration/src/main/docker/Dockerfile.jvm:103, rest-villains/src/main/docker/Dockerfile.jvm:103, ui-super-heroes/src/main/docker/Dockerfile.jvm:103 | yes | rest-heroes/src/main/docker/Dockerfile.jvm:103 | `[{"where": "dockerfile", "at": "event-statistics/src/main/docker/Dockerfile.jvm:103", "how": "literal"}, {"where": "dockerfile", "at": "grpc-locations/src/main/docker/Dockerfile.jvm:103", "how": "literal"}, {"where": "dockerfile", "at": "rest-fights/src/main/docker/Dockerfile.jvm:103", "how": "literal"}, {"where": "dockerfile", "at": "rest-heroes/src/main/docker/Dockerfile.jvm:103", "how": "literal"}, {"where": "dockerfile", "at": "rest-narration/src/main/docker/Dockerfile.jvm:103", "how": "literal"}, {"where": "dockerfile", "at": "rest-villains/src/main/docker/Dockerfile.jvm:103", "how": "literal"}, {"where": "dockerfile", "at": "ui-super-heroes/src/main/docker/Dockerfile.jvm:103", "how": "literal"}]` |  |
| MONGO_INITDB_DATABASE | Database in which the first script of MongoDB runs. | no |  | starts | deploy/docker-compose/java25.yml:14 | no |  | `[{"where": "compose", "at": "deploy/docker-compose/java25.yml:14", "how": "literal"}]` |  |
| MONGO_INITDB_ROOT_USERNAME | Root user of MongoDB. | no |  | starts | deploy/docker-compose/java25.yml:15 | no |  | `[{"where": "compose", "at": "deploy/docker-compose/java25.yml:15", "how": "literal"}]` |  |
| MONGO_INITDB_ROOT_PASSWORD | Root password of MongoDB. | yes |  | starts | deploy/docker-compose/java25.yml:16 | no |  | `[{"where": "compose", "at": "deploy/docker-compose/java25.yml:16", "how": "literal"}, {"where": "compose", "at": "rest-fights/src/main/docker-compose/infra.yml:10", "how": "literal"}]` |  |
| REGISTRY_AUTH_ANONYMOUS_READ_ACCESS_ENABLED | Lets anyone read the schema registry. | no |  | starts | deploy/docker-compose/java25.yml:26 | no |  | `[{"where": "compose", "at": "deploy/docker-compose/java25.yml:26", "how": "literal"}]` |  |
| QUARKUS_HTTP_PORT | Port of the schema registry. | no |  | starts | deploy/docker-compose/java25.yml:27 | no |  | `[{"where": "compose", "at": "deploy/docker-compose/java25.yml:27", "how": "literal"}]` |  |
| LOG_DIR | Log folder of Kafka. | no |  | starts | deploy/docker-compose/java25.yml:37 | no |  | `[{"where": "compose", "at": "deploy/docker-compose/java25.yml:37", "how": "literal"}]` |  |
| KAFKA_ADVERTISED_LISTENERS | Address at which the services reach Kafka. | no |  | starts | deploy/docker-compose/java25.yml:38 | yes |  | `[{"where": "compose", "at": "deploy/docker-compose/java25.yml:38", "how": "literal"}]` |  |
| KAFKA_NODE_ID | Id of the Kafka node. | no |  | starts | deploy/docker-compose/java25.yml:39 | yes |  | `[{"where": "compose", "at": "deploy/docker-compose/java25.yml:39", "how": "literal"}]` |  |
| KAFKA_PROCESS_ROLES | Roles of the Kafka node. | no |  | starts | deploy/docker-compose/java25.yml:40 | yes |  | `[{"where": "compose", "at": "deploy/docker-compose/java25.yml:40", "how": "literal"}]` |  |
| KAFKA_CONTROLLER_QUORUM_VOTERS | Voters of the Kafka controller. | no |  | starts | deploy/docker-compose/java25.yml:41 | yes |  | `[{"where": "compose", "at": "deploy/docker-compose/java25.yml:41", "how": "literal"}]` |  |
| KAFKA_LISTENERS | Listeners of Kafka. | no |  | starts | deploy/docker-compose/java25.yml:42 | yes |  | `[{"where": "compose", "at": "deploy/docker-compose/java25.yml:42", "how": "literal"}]` |  |
| KAFKA_CONTROLLER_LISTENER_NAMES | Listener of the Kafka controller. | no |  | starts | deploy/docker-compose/java25.yml:43 | yes |  | `[{"where": "compose", "at": "deploy/docker-compose/java25.yml:43", "how": "literal"}]` |  |
| KAFKA_LISTENER_SECURITY_PROTOCOL_MAP | Protocol of each Kafka listener. | no |  | starts | deploy/docker-compose/java25.yml:44 | yes |  | `[{"where": "compose", "at": "deploy/docker-compose/java25.yml:44", "how": "literal"}]` |  |
| KAFKA_OFFSETS_TOPIC_REPLICATION_FACTOR | Copies of the topic of the offsets, one on a single broker. | no |  | starts | deploy/docker-compose/java25.yml:45 | yes |  | `[{"where": "compose", "at": "deploy/docker-compose/java25.yml:45", "how": "literal"}]` |  |
| KAFKA_TRANSACTION_STATE_LOG_REPLICATION_FACTOR | Copies of the log of the transactions. | no |  | starts | deploy/docker-compose/java25.yml:46 | no |  | `[{"where": "compose", "at": "deploy/docker-compose/java25.yml:46", "how": "literal"}]` |  |
| KAFKA_TRANSACTION_STATE_LOG_MIN_ISR | Copies in sync required for the log of the transactions. | no |  | starts | deploy/docker-compose/java25.yml:47 | no |  | `[{"where": "compose", "at": "deploy/docker-compose/java25.yml:47", "how": "literal"}]` |  |
| POSTGRES_USER | User of each PostgreSQL database. | no |  | starts | deploy/docker-compose/java25.yml:91 | no |  | `[{"where": "compose", "at": "deploy/docker-compose/java25.yml:91", "how": "literal"}, {"where": "compose", "at": "deploy/docker-compose/java25.yml:103", "how": "literal"}]` |  |
| POSTGRES_PASSWORD | Password of each PostgreSQL database. | yes |  | starts | deploy/docker-compose/java25.yml:92 | yes |  | `[{"where": "compose", "at": "deploy/docker-compose/java25.yml:92", "how": "literal"}, {"where": "compose", "at": "deploy/docker-compose/java25.yml:104", "how": "literal"}]` |  |
| POSTGRES_DB | Name of each PostgreSQL database. | no |  | starts | deploy/docker-compose/java25.yml:93 | no |  | `[{"where": "compose", "at": "deploy/docker-compose/java25.yml:93", "how": "literal"}, {"where": "compose", "at": "deploy/docker-compose/java25.yml:105", "how": "literal"}]` |  |
| MARIADB_USER | User of the locations database. | no |  | starts | deploy/docker-compose/java25.yml:115 | no |  | `[{"where": "compose", "at": "deploy/docker-compose/java25.yml:115", "how": "literal"}]` |  |
| MARIADB_PASSWORD | Password of the locations database. | yes |  | starts | deploy/docker-compose/java25.yml:116 | no |  | `[{"where": "compose", "at": "deploy/docker-compose/java25.yml:116", "how": "literal"}]` |  |
| MARIADB_DATABASE | Name of the locations database. | no |  | starts | deploy/docker-compose/java25.yml:117 | no |  | `[{"where": "compose", "at": "deploy/docker-compose/java25.yml:117", "how": "literal"}]` |  |
| MARIADB_ROOT_PASSWORD | Root password of MariaDB. | yes |  | starts | deploy/docker-compose/java25.yml:118 | yes |  | `[{"where": "compose", "at": "deploy/docker-compose/java25.yml:118", "how": "literal"}]` |  |
| MARIADB_SKIP_TEST_DB | Leaves out the test database of MariaDB. | no |  | starts | deploy/docker-compose/java25.yml:119 | no |  | `[{"where": "compose", "at": "deploy/docker-compose/java25.yml:119", "how": "literal"}]` |  |
| IMAGE_BASE_NAME | Registry and group of the images. | no |  | release | .github/workflows/build-push-container-images.yml:286 | yes |  | `[{"where": "ci", "at": ".github/workflows/build-push-container-images.yml:4", "how": "literal"}, {"where": "ci", "at": ".github/workflows/create-deploy-resources.yml:4", "how": "literal"}]` |  |
| MANDREL_IMAGE | Image that builds the native executables. | no |  | builds | .github/workflows/build-push-container-images.yml:230 | yes |  | `[{"where": "ci", "at": ".github/workflows/build-push-container-images.yml:5", "how": "literal"}]` |  |
| LATEST_IMAGE_TAG | Last part of the tag of the images. | no |  | builds, release | .github/workflows/build-push-container-images.yml:149 | yes |  | `[{"where": "ci", "at": ".github/workflows/build-push-container-images.yml:6", "how": "literal"}]` |  |
| DEFAULT_TIMEFRAME | How far back the workflow looks for commits. | no |  | release | .github/workflows/build-push-container-images.yml:67 | yes |  | `[{"where": "ci", "at": ".github/workflows/build-push-container-images.yml:7", "how": "literal"}]` |  |
| CONTAINER_TAG | Tag of the image. | no |  | builds, release | .github/workflows/build-push-container-images.yml:170 | yes |  | `[{"where": "ci", "at": ".github/workflows/build-push-container-images.yml:149", "how": "reference"}, {"where": "ci", "at": ".github/workflows/build-push-container-images.yml:210", "how": "reference"}]` |  |
| JVM_DOCKERFILE | Dockerfile of the JVM image. | no |  | builds | .github/workflows/build-push-container-images.yml:171 | yes |  | `[{"where": "ci", "at": ".github/workflows/build-push-container-images.yml:142", "how": "literal"}]` |  |
| QUAY_REPO_USERNAME | User of the image registry. | yes |  | release | .github/workflows/build-push-container-images.yml:281, .github/workflows/build-push-container-images.yml:318 | yes |  | `[{"where": "ci", "at": ".github/workflows/build-push-container-images.yml:281", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-push-container-images.yml:318", "how": "secret"}]` |  |
| QUAY_REPO_TOKEN | Token of the image registry. | yes |  | release | .github/workflows/build-push-container-images.yml:282, .github/workflows/build-push-container-images.yml:319 | yes |  | `[{"where": "ci", "at": ".github/workflows/build-push-container-images.yml:282", "how": "secret"}, {"where": "ci", "at": ".github/workflows/build-push-container-images.yml:319", "how": "secret"}]` |  |
| WEBHOOK_SECRET | Secret of the repository dispatch that cleans build artifacts. | yes |  | release | .github/workflows/build-push-container-images.yml:350, .github/workflows/build-push-container-images.yml:353 | yes |  | `[{"where": "ci", "at": ".github/workflows/build-push-container-images.yml:350", "how": "secret"}]` |  |
| DEPENDABOT_AUTOMERGE_TOKEN | Token that opens and merges pull requests. | yes |  | release | .github/workflows/create-deploy-resources.yml:63, .github/workflows/create-deploy-resources.yml:108, .github/workflows/dependabot-automerge.yml:24 | yes |  | `[{"where": "ci", "at": ".github/workflows/create-deploy-resources.yml:63", "how": "secret"}, {"where": "ci", "at": ".github/workflows/create-deploy-resources.yml:108", "how": "secret"}, {"where": "ci", "at": ".github/workflows/dependabot-automerge.yml:24", "how": "secret"}]` |  |
| GH_TOKEN | Token of the gh command. | yes |  | release | .github/workflows/create-deploy-resources.yml:63, .github/workflows/create-deploy-resources.yml:108, .github/workflows/delete-artifacts.yml:12 | yes |  | `[{"where": "ci", "at": ".github/workflows/create-deploy-resources.yml:63", "how": "secret"}, {"where": "ci", "at": ".github/workflows/create-deploy-resources.yml:108", "how": "secret"}, {"where": "ci", "at": ".github/workflows/delete-artifacts.yml:12", "how": "secret"}]` |  |
| PR_URL | Address of the pull request of Dependabot. | no |  | release | .github/workflows/dependabot-automerge.yml:25 | yes |  | `[{"where": "ci", "at": ".github/workflows/dependabot-automerge.yml:22", "how": "variable"}]` |  |
| PARENT_REPO | Repository whose artifacts are deleted. | no |  | release | .github/workflows/delete-artifacts.yml:17 | yes |  | `[{"where": "ci", "at": ".github/workflows/delete-artifacts.yml:14", "how": "variable"}]` |  |
| PARENT_RUNID | Run whose artifacts are deleted. | no |  | release | .github/workflows/delete-artifacts.yml:17 | yes |  | `[{"where": "ci", "at": ".github/workflows/delete-artifacts.yml:15", "how": "variable"}]` |  |
| REF | Commit the files are generated from. | no |  | release | .github/workflows/create-deploy-resources.yml:43 | yes |  | `[{"where": "ci", "at": ".github/workflows/create-deploy-resources.yml:31", "how": "reference"}, {"where": "ci", "at": ".github/workflows/create-deploy-resources.yml:37", "how": "variable"}]` |  |
| BRANCH | Branch written in the generated files. | no |  | release | scripts/generate-k8s-helm-resources.sh:55 | no | scripts/generate-k8s-helm-resources.sh:55 | `[{"where": "ci", "at": ".github/workflows/create-deploy-resources.yml:32", "how": "reference"}, {"where": "ci", "at": ".github/workflows/create-deploy-resources.yml:38", "how": "variable"}]` |  |
| GITHUB_SERVER_URL | Server written in the generated files. | no |  | release | scripts/generate-k8s-helm-resources.sh:53 | no | scripts/generate-k8s-helm-resources.sh:53 |  |  |
| GITHUB_REPOSITORY | Repository written in the generated files and targeted by the artifacts cleanup dispatch. | no |  | release | scripts/generate-k8s-helm-resources.sh:54, .github/workflows/build-push-container-images.yml:353 | no | scripts/generate-k8s-helm-resources.sh:54 |  |  |
| GITHUB_REF_NAME | Branch, where BRANCH is not set. | no |  | release | scripts/generate-k8s-helm-resources.sh:55 | no | scripts/generate-k8s-helm-resources.sh:55 |  |  |
| GITHUB_TOKEN | Token of the workflow run. | yes |  | release | .github/workflows/sonar-scan.yml:53, .github/workflows/sonar-scan.yml:70, .github/workflows/azure-static-web-apps-orange-rock-0d20a680f.yml:20, .github/workflows/dependabot-automerge.yml:17, .github/workflows/delete-artifacts.yml:12 | no |  | `[{"where": "ci", "at": ".github/workflows/sonar-scan.yml:53", "how": "secret"}, {"where": "ci", "at": ".github/workflows/sonar-scan.yml:70", "how": "secret"}, {"where": "ci", "at": ".github/workflows/azure-static-web-apps-orange-rock-0d20a680f.yml:20", "how": "secret"}, {"where": "ci", "at": ".github/workflows/dependabot-automerge.yml:17", "how": "secret"}, {"where": "ci", "at": ".github/workflows/delete-artifacts.yml:12", "how": "secret"}]` |  |
| SONAR_TOKEN | Token of SonarCloud. | yes |  | release | .github/workflows/sonar-scan.yml:54, .github/workflows/sonar-scan.yml:71 | yes |  | `[{"where": "ci", "at": ".github/workflows/sonar-scan.yml:54", "how": "secret"}, {"where": "ci", "at": ".github/workflows/sonar-scan.yml:71", "how": "secret"}]` |  |
| BASE_JAVA_VERSION | Java version of the analysis. | no |  | release | .github/workflows/sonar-scan.yml:59 | yes |  | `[{"where": "ci", "at": ".github/workflows/sonar-scan.yml:4", "how": "literal"}]` |  |
| SONAR_ORG | Organization on SonarCloud. | no |  | release | .github/workflows/sonar-scan.yml:62 | yes |  | `[{"where": "ci", "at": ".github/workflows/sonar-scan.yml:5", "how": "literal"}]` |  |
| SONAR_HOST_URL | Address of SonarCloud. | no |  | release | .github/workflows/sonar-scan.yml:61 | yes |  | `[{"where": "ci", "at": ".github/workflows/sonar-scan.yml:6", "how": "literal"}]` |  |
| AZURE_STATIC_WEB_APPS_API_TOKEN_ORANGE_ROCK_0D20A680F | Token of Azure Static Web Apps. | yes |  | release | .github/workflows/azure-static-web-apps-orange-rock-0d20a680f.yml:19, .github/workflows/azure-static-web-apps-orange-rock-0d20a680f.yml:38 | yes |  | `[{"where": "ci", "at": ".github/workflows/azure-static-web-apps-orange-rock-0d20a680f.yml:19", "how": "secret"}, {"where": "ci", "at": ".github/workflows/azure-static-web-apps-orange-rock-0d20a680f.yml:38", "how": "secret"}]` |  |
| QUARKUS_ROQ_GENERATOR_BATCH | Makes the documentation server generate the site and stop. | no | io.quarkus.sample.super-heroes:docs | builds | .github/workflows/deploy-docs-site.yml:42 | yes |  | `[{"where": "ci", "at": ".github/workflows/deploy-docs-site.yml:42", "how": "literal"}, {"where": "docs", "at": "CLAUDE.md:85", "how": "literal"}]` |  |
| QUARKUS_VERSION | Version of Quarkus the services are tested against. | no |  | tests | .github/quarkus-ecosystem-test:13 | yes |  |  |  |
| JAVA_HOME | Printed by the ecosystem test; the Maven wrapper uses it. | no |  | tests | .github/quarkus-ecosystem-test:21 | no |  |  |  |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| images | the top-level folder holds screenshots and diagrams of the documentation, no code |
| the callers of the write routes of heroes and villains and of four of the six gRPC methods of locations | no screen and no service of the repository calls them: the copy of the proto in rest-fights declares only GetRandomLocation and Hello, and the two list pages only read |
| the resources of the Kubernetes descriptors | deploy/k8s, the deploy/k8s folder of each service and five of the src/main/kubernetes/common.yml hold Secret manifests and were not opened; what is said of them comes from the generator script and from the configuration of the services |
| the image answered by the narration service where the OpenAI integration is off | quarkus.langchain4j.openai.enable-integration is false outside the dev, test and openai profiles; a test shows that the writer then answers its fallback text, the illustrator has no fallback of its own, and what a disabled image model does is in the LangChain4j extension; where the call fails the fight service answers with its own fallback image |
| the host of the fallback pictures (dummyimage.com) | it is only an address written in the configuration of the fight service and shown by the page; it is not drawn as a node |
| the OTLP endpoint of the Battle UI | its telemetry is on, but no Compose file gives it an endpoint, so it would use the default of the library |
| the job of Azure Static Web Apps CI/CD | the workflow is started only by hand, and its two jobs run only on push and pull_request events: neither ever runs, so no flow is drawn |
| the Quarkus ecosystem CI | its job is a reusable workflow of another repository (quarkusio/.github), and .github/quarkus-ecosystem-test names a settings file that is not in the repository |
| AGENTS.md, CLAUDE.md and the README files of the modules, .editorconfig, .sonarlint, .sdkmanrc, the Maven wrappers | documentation and tooling |

### Of the graph

| what | class |
| --- | --- |
| no Java line of rest-fights, rest-heroes, rest-villains and rest-narration holds the path of a REST route: the resource classes implement interfaces (FightsResource, HeroesResource, VillainsResource, NarrationResource, HelloResource) that the OpenAPI generator extension writes at build time from openapi.yml; the routes are cited at the contract, the operation at its operationId, and the join to the handler is by the operationId, which is the name of the method | generated_interface |
| the Avro class of the fight event, the gRPC stubs of the locations and the MapStruct mappers are generated at build time; the call LocationClient.getRandomLocation to LocationGrpcService.getRandomLocation joins by the service and method of the two proto files, of which the one in rest-fights holds two methods of six | generated_client |
| the base address of the front end's calls comes at run time from env.js, or from the address of the page where CALCULATE_API_BASE_URL is true (ui-super-heroes replaced by rest-fights in the host) or nothing is set: the join to rest-fights is by method and path | address_from_environment |
| the host of the calls to heroes, villains and narration is a Stork name (hero-service, villain-service, narration-service) that the configuration resolves with a static list, Kubernetes, or Knative discovery; in dev mode the same names lead to Microcks with another path prefix | service_discovery |
| quarkus-smallrye-health, quarkus-smallrye-openapi with Swagger UI, quarkus-info and the gRPC reflection and health services add routes that no line of the project declares (/q/health and its parts, /q/openapi, /q/swagger-ui, /q/info): scripts/watch-services.sh calls /q/health/ready of the seven services, and those calls are joined to no route here | framework_routes |
| the Quarkus applications have no main of their own: the framework generates it | generated_main |
| sixteen routes of the heroes and villains API, GET /api/fights/{id} and the five hello routes of rest-fights have no caller in the product: the sixteen are GET, POST, PUT and DELETE of the two lists and GET, PUT, PATCH and DELETE by id, of which only the two list reads are called, by the Hyperfoil benchmarks; GET /api/fights/hello is called in process by the liveness check; the gRPC methods GetAllLocations, DeleteAllLocations, GetLocationByName and ReplaceAllLocations have none either | no_caller |
| the calls of the tests (REST Assured, Pact, WireMock, WebSocket and gRPC test clients, Playwright) are not joined to the routes; 57 test classes or files are listed | not_enumerated |
| the tests annotated QuarkusTest and QuarkusIntegrationTest drive an application that Quarkus starts itself with containers (Dev Services): which container images it takes is decided by the extensions, not by a file of the project, but for MariaDB (grpc-locations/src/main/resources/application.yml:27) and Microcks | dev_services |
| deploy/k8s, the deploy/k8s folder of each service, and the src/main/kubernetes/common.yml of event-statistics, grpc-locations, rest-fights, rest-heroes and rest-villains hold Secret manifests and were not opened; they are output of scripts/generate-k8s-helm-resources.sh or its input | not_read |
| the generated files of deploy/docker-compose and of the deploy/docker-compose folder of each service repeat src/main/docker-compose: only the root java25.yml is cited | generated_copy |
| the front end's icons, the PatternFly and the scripts of the pages are loaded from content networks that no manifest declares | external_in_markup |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
|  | No service, page or API of the system asks for a login. | No security extension is in a pom and no route checks an identity; the REST services allow every origin. | no_login |
| io.quarkus.sample.super-heroes:event-statistics | The page Super Battle Stats has no interface tests. | The tests connect to the WebSockets only; there is no Playwright in its pom. | no_ui_tests |
|  | The Grafana dashboard has no tests. | It is a configuration file. | no_ui_tests |
| Quarkus Sample :: Super-Heroes :: User Interface :: React Frontend | No debug command of the front end. | None is declared, and it is debugged in the browser. | no_debug |
| io.quarkus.sample.super-heroes:docs | No debug command of the documentation. | None is declared; dev mode opens a debug port of its own that no file names. | no_debug |
| Quarkus Sample :: Super-Heroes :: User Interface :: React Frontend | The script eject (package.json:19). | It rewrites the configuration of the project. | other_kind |
| io.quarkus.sample:super-heroes | The Sonar analysis (sonar-scan.yml:57 and :74, which also run the tests of each service with the profile it-coverage), docker push and docker manifest (build-push-container-images.yml:286, :323 and :326), docker save and docker load of the two actions, the generators of the deployment files (create-deploy-resources.yml:54 and :58, with the Maven build at scripts/generate-k8s-helm-resources.sh:71), gh and git commands of the workflows, scripts/watch-services.sh, kubectl port-forward (deploying.md:50). | Analysis, release and watching are none of the five kinds. | other_kind |
| io.quarkus.sample.super-heroes:rest-fights | The deployment for the remote dev mode (deploy-for-remote-dev.sh:5) and quarkus:remote-dev in a comment (application.properties:209), helm install of one service and the mvnw deployments to a cluster (rest-fights.md:249 to 277), the five Hyperfoil files. | They deploy to a cluster, or no file writes the command that runs them. | other_kind |
| io.quarkus.sample.super-heroes:rest-narration | rest-narration/deploy-openai-key.sh, helm install of the service and the mvnw deployments to a cluster (rest-narration.md:137 to 158). | They deploy to a cluster. | other_kind |
| io.quarkus.sample.super-heroes:rest-heroes | helm install of the service and the mvnw deployments to a cluster (rest-heroes.md:130 to 151), the two Hyperfoil files. | They deploy to a cluster, or no file writes the command that runs them. | other_kind |
| io.quarkus.sample.super-heroes:rest-villains | helm install of the service and the mvnw deployments to a cluster (rest-villains.md:130 to 151), the two Hyperfoil files. | They deploy to a cluster, or no file writes the command that runs them. | other_kind |
| io.quarkus.sample.super-heroes:grpc-locations | helm install of the service and the mvnw deployments to a cluster (grpc-locations.md:99 to 120). | They deploy to a cluster. | other_kind |
| io.quarkus.sample.super-heroes:event-statistics | helm install of the service and the mvnw deployments to a cluster (event-statistics.md:128 to 149). | They deploy to a cluster. | other_kind |
| io.quarkus.sample.super-heroes:ui-super-heroes | helm install of the service and the mvnw deployments to a cluster (ui-super-heroes.md:130 to 151). | They deploy to a cluster. | other_kind |
|  | The port of the whole system on a cluster. | It depends on the ingress or route of the cluster; the descriptors were not opened. | port_not_declared |
|  | The passwords of the databases are written in the Compose files: deploy/docker-compose/java25.yml:16, :63, :92, :104, :116, :118, :134, :162, :211, the same lines of native.yml, their sources in the src/main/docker-compose folders and the copies in the deploy/docker-compose folder of each service. | They are literals, not variables. | secret_in_source |
| io.quarkus.sample.super-heroes:rest-fights | The password of the remote live reload is written in rest-fights/src/main/resources/application.properties:179 and :192 and in rest-fights/deploy-for-remote-dev.sh:7, the password of the database user in rest-fights/deploy/db-init/initialize-database.js:4 with its copy in deploy/db-init/initialize-database.js:4, and in the documentation at rest-fights.md:164. | They are literals, not variables. | secret_in_source |
|  | The documentation writes the default password of three databases: rest-heroes.md:81, rest-villains.md:81 and grpc-locations.md:50, all in docs/src/main/resources/content. | The table of the defaults names them; the lines were not read. | secret_in_source |
| io.quarkus.sample.super-heroes:rest-narration | Whether the key references at rest-narration.md:71 and :79, the default of OPENAI_API_KEY at application.properties:9 and the Helm values at deploy/helm/kubernetes/values-java25.yaml:43 are placeholders. | The lines were masked and not read; deploy-openai-key.sh:6 and the documented commands read $OPENAI_API_KEY from the environment. | not_established |
| io.quarkus.sample.super-heroes:rest-narration | Live narrations need a key of OpenAI. | The profile openai calls https://api.openai.com/v1/; without it WireMock or the fallback text answers. | external_account_required |
|  | The workflow Quarkus ecosystem CI. | Its job is quarkusio/.github/.github/workflows/quarkus-ecosystem-ci.yml@main. | outside_repository |
|  | .github/quarkus-ecosystem-maven-settings.xml, named by .github/quarkus-ecosystem-test:10. | The file is not in the repository. | outside_repository |
|  | The reusable workflow called by the image workflow is taken from the branch main of the repository. | build-push-container-images.yml:337 names it with @main, so it can differ from the file of this commit. | outside_repository |
|  | The commands CLAUDE.md:28 and :31 (a single test class, HeroResourceTest) and :34 (-DskipUnitTests) are not entries. | No class is named HeroResourceTest (it is HeroResourceTests), and no pom reads skipUnitTests. | not_established |
|  | The images that Dev Services start for the databases, Kafka and the registry in dev mode and tests. | The Quarkus extensions choose them; only MariaDB and Microcks are named in the configuration. | not_established |
|  | The screens inside a listed interface (Welcome to Super Heroes Fight!, Recent fights, Super Battle Stats, the pages of the documentation) have no entries of their own. | They are served by the starts of Battle UI, Event Statistics and Documentation site. | not_established |
|  | The RUN lines of the Dockerfiles (crypto policies in Dockerfile.jvm:87, folder rights in Dockerfile.native:22) are not entries. | They set up the image and build nothing of the project. | not_established |
