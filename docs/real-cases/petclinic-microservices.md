# Spring PetClinic Microservices (`svc-petclinic-microservices`)

Written by `python benchmarks/system-map/case_pages.py` from the references in `benchmarks/project-model/fixtures/real-svc-petclinic-microservices/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/spring-petclinic/spring-petclinic-microservices |
| commit | e8b747ab522721076cacb5cf688eb8a54ba8c5c9 |
| licence | Apache-2.0 |
| why | Maven multi-module Spring Cloud system: eight services joined only by Eureka service ids, gateway routes and a config server whose data lives in another repository, with a Vue front end inside a Java module |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 68 |
| flows | 27 |
| flow steps | 163 |
| modules | 9 |
| entry points | 87 |
| routes joined to callers | 47 |
| external calls | 18 |
| stores | 14 |
| declared commands | 45 |
| proposed commands | 8 |
| environment variables | 8 |
| of which secret | 2 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | where | evidence | routes | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Spring PetClinic Microservices | altro |  |  |  | The sample veterinary clinic split into Spring Cloud microservices: a Vue front end served by the gateway, three domain services, an assistant built with Spring AI and the supporting services. | . | `[{"at": "README.md:1", "has": "Spring PetClinic Sample Application"}, {"at": "pom.xml:13", "has": "spring-petclinic-microservices"}]` |  |  |  |  |  |  |  |
| Front end | applicazione |  | Spring PetClinic Microservices | Browser | The Vue 3 application the staff opens in the browser: ES modules with no build step, inside the static resources of the gateway. | spring-petclinic-api-gateway/src/main/resources/static | `[{"at": "spring-petclinic-api-gateway/src/main/resources/static/index.html:31", "has": "/scripts/main.js"}, {"at": "spring-petclinic-api-gateway/src/main/resources/static/scripts/main.js:10", "has": "createApp(RootApp)"}]` |  |  |  |  |  |  |  |
| API Gateway | gateway |  | Spring PetClinic Microservices |  | Spring Cloud Gateway: the single entry point on port 8080, it serves the front end, forwards /api/** to the services and composes the owner details. | spring-petclinic-api-gateway/pom.xml, spring-petclinic-api-gateway/src/main/java, spring-petclinic-api-gateway/src/main/resources/application.yml, spring-petclinic-api-gateway/src/main/resources/logback-spring.xml, spring-petclinic-api-gateway/src/test/java, spring-petclinic-api-gateway/src/test/resources | `[{"at": "spring-petclinic-api-gateway/src/main/resources/application.yml:3", "has": "name: api-gateway"}, {"at": "spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/ApiGatewayApplication.java:46", "has": "class ApiGatewayApplication"}]` |  |  |  |  |  |  |  |
| Customers Service | servizio o API |  | Spring PetClinic Microservices |  | The customers service: owners, pets and pet types. | spring-petclinic-customers-service | `[{"at": "spring-petclinic-customers-service/src/main/resources/application.yml:3", "has": "name: customers-service"}]` |  |  |  |  |  |  |  |
| Vets Service | servizio o API |  | Spring PetClinic Microservices |  | The service of the veterinarians and their specialties. | spring-petclinic-vets-service | `[{"at": "spring-petclinic-vets-service/src/main/resources/application.yml:3", "has": "name: vets-service"}]` |  |  |  |  |  |  |  |
| Visits Service | servizio o API |  | Spring PetClinic Microservices |  | The service of the pets' visits. | spring-petclinic-visits-service | `[{"at": "spring-petclinic-visits-service/src/main/resources/application.yml:3", "has": "name: visits-service"}]` |  |  |  |  |  |  |  |
| GenAI Service | servizio o API |  | Spring PetClinic Microservices |  | The assistant's service: a Spring AI chatbot that answers and acts on the clinic's data. | spring-petclinic-genai-service | `[{"at": "spring-petclinic-genai-service/src/main/resources/application.yml:5", "has": "name: genai-service"}]` |  |  |  |  |  |  |  |
| Config Server | servizio o API |  | Spring PetClinic Microservices |  | Spring Cloud Config Server on port 8888: it gives every service its configuration, read from an external Git repository. | spring-petclinic-config-server | `[{"at": "spring-petclinic-config-server/src/main/java/org/springframework/samples/petclinic/config/ConfigServerApplication.java:25", "has": "@EnableConfigServer"}, {"at": "spring-petclinic-config-server/src/main/resources/application.yml:1", "has": "server.port: 8888"}]` |  |  |  |  |  |  |  |
| Discovery Server | servizio o API |  | Spring PetClinic Microservices |  | The Eureka registry where the services register and find each other by name. | spring-petclinic-discovery-server | `[{"at": "spring-petclinic-discovery-server/src/main/java/org/springframework/samples/petclinic/discovery/DiscoveryServerApplication.java:26", "has": "@EnableEurekaServer"}]` |  |  |  |  |  |  |  |
| Admin Server | applicazione |  | Spring PetClinic Microservices | Browser | Spring Boot Admin: the panel where an operator watches the state of the registered services; its screens come from the library. | spring-petclinic-admin-server | `[{"at": "spring-petclinic-admin-server/src/main/java/org/springframework/samples/petclinic/admin/SpringBootAdminApplication.java:24", "has": "@EnableAdminServer"}]` |  |  |  |  |  |  |  |
| Customers database | database |  | Spring PetClinic Microservices | Customers Service, MySQL | The tables owners, pets and types: HSQLDB in memory inside the service's process, or the schema petclinic of MySQL with the profile mysql. | spring-petclinic-customers-service/src/main/resources/db | `[{"at": "spring-petclinic-customers-service/src/main/resources/db/hsqldb/schema.sql:11", "has": "CREATE TABLE owners"}]` |  |  |  |  |  |  |  |
| Vets database | database |  | Spring PetClinic Microservices | Vets Service, MySQL | The tables vets, specialties and vet_specialties: HSQLDB in memory or the schema petclinic of MySQL. | spring-petclinic-vets-service/src/main/resources/db | `[{"at": "spring-petclinic-vets-service/src/main/resources/db/hsqldb/schema.sql:5", "has": "CREATE TABLE vets"}]` |  |  |  |  |  |  |  |
| Visits database | database |  | Spring PetClinic Microservices | Visits Service, MySQL | The table visits: HSQLDB in memory or the schema petclinic of MySQL, where pet_id has a foreign key to pets. | spring-petclinic-visits-service/src/main/resources/db | `[{"at": "spring-petclinic-visits-service/src/main/resources/db/hsqldb/schema.sql:3", "has": "CREATE TABLE visits"}]` |  |  |  |  |  |  |  |
| Monitoring | altro |  | Spring PetClinic Microservices |  | The configuration of Prometheus and Grafana that the project builds into two images: what to read from the services and the metrics dashboard. | docker/prometheus, docker/grafana | `[{"at": "docker/prometheus/prometheus.yml:15", "has": "/actuator/prometheus"}, {"at": "docker-compose.yml:144", "has": "build: ./docker/grafana"}]` |  |  |  |  |  |  |  |
| Build and release | altro |  | Spring PetClinic Microservices |  | What builds, starts, tests and publishes the system: the root pom, the shared Dockerfile, Docker Compose, the scripts, the GitHub Actions workflows and the load plan. | pom.xml, docker/Dockerfile, docker-compose.yml, scripts, .github/workflows, spring-petclinic-api-gateway/src/test/jmeter | `[{"at": "pom.xml:18", "has": "<modules>"}]` |  |  |  |  |  |  |  |
| Configuration repository | altro | unseen | Spring PetClinic Microservices | GitHub | The configuration files of the services (ports, database, Eureka and Zipkin addresses, cache), which the Config Server reads from another repository. |  | `[{"at": "spring-petclinic-config-server/src/main/resources/application.yml:7", "has": "spring-petclinic-microservices-config"}]` | https://github.com/spring-petclinic/spring-petclinic-microservices-config (with the profile native, the local folder named by GIT_REPO) | spring-petclinic-config-server/src/main/resources/application.yml:7 |  |  |  |  |  |
| Navigation bar | schermata |  | Front end | Browser | The menu at the top of every page: Home, Find owners, Register owner, Veterinarians. | spring-petclinic-api-gateway/src/main/resources/static/scripts/components/AppNavigation.js | `[{"at": "spring-petclinic-api-gateway/src/main/resources/static/scripts/components/AppNavigation.js:12", "has": "Find owners"}]` |  |  |  |  |  |  |  |
| Welcome to Petclinic | schermata |  | Front end | Browser | The home page. | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/WelcomePage.js | `[{"at": "spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/WelcomePage.js:4", "has": "Welcome to Petclinic"}, {"at": "spring-petclinic-api-gateway/src/main/resources/static/scripts/router.js:16", "has": "component: WelcomePage"}]` |  |  |  |  |  |  |  |
| Owners | schermata |  | Front end | Browser | The list of the owners, with the field that filters it. | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnersPage.js | `[{"at": "spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnersPage.js:35", "has": "<h2>Owners</h2>"}, {"at": "spring-petclinic-api-gateway/src/main/resources/static/scripts/router.js:25", "has": "component: OwnersPage"}]` |  |  |  |  |  |  |  |
| Owner Information | schermata |  | Front end | Browser | The record of one owner with their pets and the visits of each. | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerDetailsPage.js | `[{"at": "spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerDetailsPage.js:29", "has": "Owner Information"}, {"at": "spring-petclinic-api-gateway/src/main/resources/static/scripts/router.js:31", "has": "component: OwnerDetailsPage"}]` |  |  |  |  |  |  |  |
| Owner form | schermata |  | Front end | Browser | The form, titled Owner, that registers an owner or changes their data. | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerFormPage.js | `[{"at": "spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerFormPage.js:76", "has": "<h2>Owner</h2>"}, {"at": "spring-petclinic-api-gateway/src/main/resources/static/scripts/router.js:28", "has": "component: OwnerFormPage"}]` |  |  |  |  |  |  |  |
| Pet form | schermata |  | Front end | Browser | The form, titled Pet, that adds a pet to an owner or changes it. | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/PetFormPage.js | `[{"at": "spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/PetFormPage.js:85", "has": "<h2>Pet</h2>"}, {"at": "spring-petclinic-api-gateway/src/main/resources/static/scripts/router.js:37", "has": "component: PetFormPage"}]` |  |  |  |  |  |  |  |
| Visits | schermata |  | Front end | Browser | The form that registers a visit of a pet, with the list of the previous visits. | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/VisitsPage.js | `[{"at": "spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/VisitsPage.js:67", "has": "<h2>Visits</h2>"}, {"at": "spring-petclinic-api-gateway/src/main/resources/static/scripts/router.js:43", "has": "component: VisitsPage"}]` |  |  |  |  |  |  |  |
| Veterinarians | schermata |  | Front end | Browser | The list of the veterinarians with their specialties. | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/VetsPage.js | `[{"at": "spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/VetsPage.js:25", "has": "<h2>Veterinarians</h2>"}, {"at": "spring-petclinic-api-gateway/src/main/resources/static/scripts/router.js:22", "has": "component: VetsPage"}]` |  |  |  |  |  |  |  |
| Chat with Us! | schermata |  | Front end | Browser | The chat box of the assistant, present on every page. | spring-petclinic-api-gateway/src/main/resources/static/scripts/components/ChatBox.js | `[{"at": "spring-petclinic-api-gateway/src/main/resources/static/scripts/components/ChatBox.js:92", "has": "Chat with Us!"}, {"at": "spring-petclinic-api-gateway/src/main/resources/static/scripts/RootApp.js:23", "has": "<chat-box>"}]` |  |  |  |  |  |  |  |
| Chat conversation | entità |  | Front end | Browser | The messages exchanged with the assistant, kept in the browser's localStorage. | store:localStorage/petclinic.chat.messages | `[{"at": "spring-petclinic-api-gateway/src/main/resources/static/scripts/components/ChatBox.js:14", "has": "petclinic.chat.messages"}]` |  |  |  |  |  |  |  |
| Service routes | gateway |  | API Gateway |  | The four routes that forward /api/vet, /api/visit, /api/customer and /api/genai to the service registered in Eureka, dropping the first two segments, with a circuit breaker and one retry. | spring-petclinic-api-gateway/src/main/resources/application.yml | `[{"at": "spring-petclinic-api-gateway/src/main/resources/application.yml:24", "has": "Path=/api/vet/**"}, {"at": "spring-petclinic-api-gateway/src/main/resources/application.yml:26", "has": "StripPrefix=2"}]` |  |  | ANY /api/vet/**, ANY /api/visit/**, ANY /api/customer/**, ANY /api/genai/** |  |  |  |  |
| Owner details API | servizio o API |  | API Gateway |  | The gateway's own route that joins the owner from the Customers Service with the visits from the Visits Service. | spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/boundary/web/ApiGatewayController.java, spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/application, spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/dto | `[{"at": "spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/boundary/web/ApiGatewayController.java:37", "has": "/api/gateway"}, {"at": "spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/boundary/web/ApiGatewayController.java:54", "has": "owners/{ownerId}"}]` |  |  | GET /api/gateway/owners/{ownerId} |  |  |  |  |
| Fallback route | servizio o API |  | API Gateway |  | The route /fallback that answers 503 when the circuit breaker of a route opens. | spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/boundary/web/FallbackController.java | `[{"at": "spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/boundary/web/FallbackController.java:12", "has": "/fallback"}]` |  |  | GET /fallback, POST /fallback |  |  |  |  |
| Front end delivery | servizio o API |  | API Gateway |  | The router function that answers index.html to every HTML navigation outside /api, /actuator, /webjars and /fallback. | spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/ApiGatewayApplication.java::routerFunction | `[{"at": "spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/ApiGatewayApplication.java:66", "has": "static/index.html"}]` |  |  | GET /** |  |  |  |  |
| Owners API | servizio o API |  | Customers Service |  | The routes that create, read, list and update the owners. | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java, spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerRequest.java, spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/mapper | `[{"at": "spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java:39", "has": "/owners"}, {"at": "spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java:42", "has": "class OwnerResource"}]` |  |  | POST /owners, GET /owners/{ownerId}, GET /owners, PUT /owners/{ownerId} |  |  |  |  |
| Pets API | servizio o API |  | Customers Service |  | The routes that list the pet types and create, read and update the pets of an owner. | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java, spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetRequest.java, spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetDetails.java | `[{"at": "spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java:38", "has": "class PetResource"}, {"at": "spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java:55", "has": "/owners/{ownerId}/pets"}]` |  |  | GET /petTypes, POST /owners/{ownerId}/pets, PUT /owners/*/pets/{petId}, GET /owners/*/pets/{petId} |  |  |  |  |
| Vets API | servizio o API |  | Vets Service |  | The route that lists the veterinarians. | spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/web/VetResource.java | `[{"at": "spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/web/VetResource.java:34", "has": "/vets"}]` |  |  | GET /vets |  |  |  |  |
| Vets cache | altro |  | Vets Service |  | The cache vets that keeps the list of the veterinarians, enabled with the profile production; its time to live and size come from the external configuration. | spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/system | `[{"at": "spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/system/CacheConfig.java:27", "has": "@EnableCaching"}, {"at": "spring-petclinic-vets-service/src/main/resources/application.yml:7", "has": "cache-names: vets"}]` |  |  |  |  |  |  |  |
| Visits API | servizio o API |  | Visits Service |  | The routes that register a visit, list those of one pet and those of several pets together. | spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/web/VisitResource.java | `[{"at": "spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/web/VisitResource.java:56", "has": "owners/*/pets/{petId}/visits"}, {"at": "spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/web/VisitResource.java:72", "has": "pets/visits"}]` |  |  | POST /owners/*/pets/{petId}/visits, GET /owners/*/pets/{petId}/visits, GET /pets/visits |  |  |  |  |
| Chat API | servizio o API |  | GenAI Service |  | The route that passes every message to the language model, with the system instructions, the conversation memory and the tools. | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicChatClient.java | `[{"at": "spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicChatClient.java:57", "has": "/chatclient"}]` |  |  | POST /chatclient |  |  |  |  |
| Assistant tools | funzionalità |  | GenAI Service |  | The four functions the model can call: list the owners, add an owner, search the veterinarians, add a pet. | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicTools.java, spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/AIDataProvider.java, spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/dto | `[{"at": "spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicTools.java:38", "has": "List the owners that the pet clinic has"}, {"at": "spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicTools.java:28", "has": "class PetclinicTools"}]` |  |  |  |  |  |  |  |
| Vets vector store | database |  | GenAI Service |  | The in-memory store of the veterinarians as vectors, loaded at start from the precomputed file vectorstore.json. | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/VectorStoreController.java, spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/AIBeanConfiguration.java::vectorStore, spring-petclinic-genai-service/src/main/resources/vectorstore.json | `[{"at": "spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/VectorStoreController.java:51", "has": "vectorstore.json"}, {"at": "spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/AIBeanConfiguration.java:21", "has": "SimpleVectorStore.builder"}]` |  |  |  |  |  |  |  |
| Spring Cloud Config Server | schermata |  | Config Server | Browser | The help page the Config Server serves at its root, with the links to the common configuration. | spring-petclinic-config-server/src/main/resources/static/index.html | `[{"at": "spring-petclinic-config-server/src/main/resources/static/index.html:4", "has": "Spring Cloud Config Server"}]` |  |  |  |  |  |  |  |
| Owner | entità |  | Customers database | Customers database | An owner of pets: first name, last name, address, city, telephone. | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/model/Owner.java, spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/model/OwnerRepository.java, store:customers-db/owners | `[{"at": "spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/model/Owner.java:38", "has": "owners"}]` |  |  |  |  |  |  |  |
| Pet | entità |  | Customers database | Customers database | A pet of an owner: name, birth date, type. | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/model/Pet.java, spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/model/PetRepository.java, store:customers-db/pets | `[{"at": "spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/model/Pet.java:35", "has": "pets"}]` |  |  |  |  |  |  |  |
| Pet type | entità |  | Customers database | Customers database | A type of pet (cat, dog, lizard, snake, bird, hamster), loaded with the seed data. | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/model/PetType.java, store:customers-db/types | `[{"at": "spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/model/PetType.java:26", "has": "types"}]` |  |  |  |  |  |  |  |
| Vet | entità |  | Vets database | Vets database | A veterinarian, with the specialties they have. | spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/model/Vet.java, spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/model/VetRepository.java, store:vets-db/vets, store:vets-db/vet_specialties | `[{"at": "spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/model/Vet.java:37", "has": "vets"}]` |  |  |  |  |  |  |  |
| Specialty | entità |  | Vets database | Vets database | A veterinary specialty (radiology, surgery, dentistry). | spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/model/Specialty.java, store:vets-db/specialties | `[{"at": "spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/model/Specialty.java:28", "has": "specialties"}]` |  |  |  |  |  |  |  |
| Visit | entità |  | Visits database | Visits database | A visit of a pet: date, description and the pet's identifier. | spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/model/Visit.java, spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/model/VisitRepository.java, store:visits-db/visits | `[{"at": "spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/model/Visit.java:32", "has": "visits"}]` |  |  |  |  |  |  |  |
| Metrics scrape | lavoro a orario |  | Monitoring | Prometheus | The read, every 15 seconds, of /actuator/prometheus on the gateway and on the customers, visits and vets services. | docker/prometheus/prometheus.yml | `[{"at": "docker/prometheus/prometheus.yml:3", "has": "scrape_interval"}]` |  |  |  |  |  |  |  |
| Spring Petclinic Metrics | schermata |  | Monitoring | Grafana, Browser | The Grafana dashboard with the clinic's metrics: owners, pets and visits created or updated. | docker/grafana/dashboards/grafana-petclinic-dashboard.json, docker/grafana/provisioning | `[{"at": "docker/grafana/dashboards/grafana-petclinic-dashboard.json:769", "has": "Spring Petclinic Metrics"}]` |  |  |  |  |  |  |  |
| Maven build | altro |  | Build and release |  | The root pom that aggregates the eight modules and, with the profile buildDocker, builds one image per module. | pom.xml | `[{"at": "pom.xml:165", "has": "buildDocker"}]` |  |  |  |  |  |  |  |
| Service Docker image | altro |  | Build and release |  | The one Dockerfile every service's image comes from, layered from the Spring Boot jar. | docker/Dockerfile | `[{"at": "docker/Dockerfile:28", "has": "JarLauncher"}]` |  |  |  |  |  |  |  |
| Docker Compose file | altro |  | Build and release |  | The Compose file that starts the eight services from the published images, plus Zipkin, Grafana and Prometheus. | docker-compose.yml | `[{"at": "docker-compose.yml:1", "has": "services:"}]` |  |  |  |  |  |  |  |
| Local start and stop scripts | altro |  | Build and release |  | The scripts that start the services' jars in the right order with the infrastructure in Docker, and that stop them. | scripts/run_all.sh, scripts/stop_all.sh | `[{"at": "scripts/run_all.sh:28", "has": "APP_MODULES"}]` |  |  |  |  |  |  |  |
| Image publishing scripts | altro |  | Build and release |  | The scripts that tag the images of the eight services with a version and push them. | scripts/tagImages.sh, scripts/pushImages.sh | `[{"at": "scripts/pushImages.sh:2", "has": "docker push"}]` |  |  |  |  |  |  |  |
| Chaos scripts | altro |  | Build and release |  | The script that turns on Chaos Monkey assaults and watchers in the customers, visits and vets services. | scripts/chaos | `[{"at": "scripts/chaos/call_chaos.sh:39", "has": "actuator/chaosmonkey/assaults"}]` |  |  |  |  |  |  |  |
| Java CI with Maven | altro |  | Build and release |  | The GitHub Actions workflow that compiles and tests every module on each push or pull request to main. | .github/workflows/maven-build.yml | `[{"at": ".github/workflows/maven-build.yml:4", "has": "Java CI with Maven"}]` |  |  |  |  |  |  |  |
| Triage pull requests | lavoro a orario |  | Build and release |  | The GitHub Actions workflow that closes practice pull requests, asks for the template to be filled in and, every day, closes those left incomplete for seven days. | .github/workflows/check-pr-template.yml | `[{"at": ".github/workflows/check-pr-template.yml:7", "has": "cron:"}]` |  |  |  |  |  |  |  |
| JMeter load plan | altro |  | Build and release |  | The JMeter plan that calls the gateway's routes to produce load and metrics. | spring-petclinic-api-gateway/src/test/jmeter/petclinic_test_plan.jmx | `[{"at": "spring-petclinic-api-gateway/src/test/jmeter/petclinic_test_plan.jmx:96", "has": "/api/customer/owners"}]` |  |  |  |  |  |  |  |
| Browser | dispositivo | external |  |  | The browser where the front end and the pages of the supporting services run. |  | `[{"at": "spring-petclinic-api-gateway/src/main/resources/static/scripts/router.js:13", "has": "createWebHistory()"}]` |  | spring-petclinic-api-gateway/src/main/resources/static/index.html:9, spring-petclinic-api-gateway/src/main/resources/static/scripts/router.js:13 |  |  |  |  |  |
| Clinic staff | attore | external |  |  | Who uses the front end to find and register owners, pets and visits, look up the veterinarians and talk to the assistant. |  | `[{"at": "spring-petclinic-api-gateway/src/main/resources/static/scripts/components/AppNavigation.js:13", "has": "Register owner"}]` |  | spring-petclinic-api-gateway/src/main/resources/static/scripts/components/AppNavigation.js:12, spring-petclinic-api-gateway/src/main/resources/static/scripts/components/ChatBox.js:99 |  |  |  |  |  |
| Operator | attore | external |  |  | Who keeps the system running: watches Spring Boot Admin and the dashboard, turns on the test faults. |  | `[{"at": "scripts/chaos/call_chaos.sh:11", "has": "usage:"}]` |  | scripts/chaos/call_chaos.sh:11, docker-compose.yml:139, docker-compose.yml:151 |  |  |  |  |  |
| Developer | attore | external |  |  | Who builds the system, starts it locally and publishes it. |  | `[{"at": "README.md:36", "has": "./mvnw clean install -P buildDocker"}]` |  | README.md:36, scripts/run_all.sh:9 |  |  |  |  |  |
| OpenAI | servizio o API | external |  |  | The OpenAI service that answers the chat messages and turns texts into vectors. |  | `[{"at": "spring-petclinic-genai-service/pom.xml:27", "has": "spring-ai-starter-model-openai"}]` |  | spring-petclinic-genai-service/pom.xml:27, spring-petclinic-genai-service/src/main/resources/application.yml:24, docker-compose.yml:85 |  | openai | provider | language and embedding model of the assistant | API calls with a key, through Spring AI |
| MySQL | database | external |  |  | The MySQL server that hosts the schema petclinic of the three domain services when the profile mysql is chosen. |  | `[{"at": "spring-petclinic-customers-service/src/main/resources/db/mysql/schema.sql:1", "has": "CREATE DATABASE IF NOT EXISTS petclinic"}]` |  | spring-petclinic-customers-service/pom.xml:66, spring-petclinic-customers-service/src/main/resources/db/mysql/schema.sql:1, spring-petclinic-vets-service/src/main/resources/db/mysql/schema.sql:1, spring-petclinic-visits-service/src/main/resources/db/mysql/schema.sql:1 |  | mysql | provider | persistent database in place of the in-memory HSQLDB | JDBC connection, with the profile mysql |
| Zipkin | servizio o API | external |  |  | The Zipkin server that Docker Compose starts as tracing-server on port 9411. |  | `[{"at": "docker-compose.yml:117", "has": "openzipkin/zipkin"}]` |  | docker-compose.yml:117, spring-petclinic-customers-service/pom.xml:49, spring-petclinic-api-gateway/pom.xml:62 |  | zipkin | provider | collector of the distributed traces | traces sent by Spring Boot's Zipkin starter |
| Prometheus | servizio o API | external |  |  | The Prometheus server the project builds with its configuration and starts as prometheus-server. |  | `[{"at": "docker/prometheus/Dockerfile:1", "has": "prom/prometheus"}]` |  | docker/prometheus/Dockerfile:1, docker-compose.yml:153 |  | prometheus | provider | store of the metrics | periodic read of the services' /actuator/prometheus |
| Grafana | servizio o API | external |  |  | The Grafana server the project builds with the dashboard and the data source and starts as grafana-server on port 3030. |  | `[{"at": "docker/grafana/Dockerfile:1", "has": "grafana/grafana"}]` |  | docker/grafana/Dockerfile:1, docker-compose.yml:143 |  | grafana | provider | metrics dashboards | queries to Prometheus as its data source |
| GitHub | servizio o API | external |  |  | GitHub: the Config Server clones the configuration repository from it, and the triage workflow labels and closes pull requests on it. |  | `[{"at": "spring-petclinic-config-server/src/main/resources/application.yml:7", "has": "https://github.com/spring-petclinic"}]` |  | spring-petclinic-config-server/src/main/resources/application.yml:7, .github/workflows/check-pr-template.yml:138 |  | github | provider | host of the configuration repository and of the project's pull requests | Git clone over HTTPS and API calls from the workflows |
| GitHub Actions | servizio o API | external |  |  | The service that runs the two workflows of .github/workflows. |  | `[{"at": ".github/workflows/maven-build.yml:15", "has": "runs-on: ubuntu-latest"}]` |  | .github/workflows/maven-build.yml:15, .github/workflows/check-pr-template.yml:21 |  | github.actions | provider | runner of the continuous integration and of the triage | workflows started by repository events and by a schedule |
| Docker Hub | servizio o API | external |  |  | The registry Docker Compose takes the images springcommunity/* from and the scripts push them to. |  | `[{"at": "docker-compose.yml:3", "has": "springcommunity/spring-petclinic-config-server"}]` |  | docker-compose.yml:3, scripts/pushImages.sh:2, pom.xml:37 |  | docker-hub | provider | registry of the services' images | pull and push of images |

## 4. Flows

### Owner search

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Clinic staff, Navigation bar, Owners, Service routes, Owners API, Owner, Pet |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Navigation bar | menu entry Find owners |
| controllo dell'interfaccia | Owners | field Last name, which filters the list in the browser |

**Effects**

| node | what |
| --- | --- |
| Owners | table of the owners with address, telephone and the names of their pets |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Clinic staff | Navigation bar | choice of the entry Find owners | usa | spring-petclinic-api-gateway/src/main/resources/static/scripts/components/AppNavigation.js:12 | Find owners |
| 2 | Navigation bar | Owners | client route /owners | attiva | spring-petclinic-api-gateway/src/main/resources/static/scripts/components/AppNavigation.js:12 | to="/owners" |
| 3 | Owners | Service routes | request for the list of owners | chiama | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnersPage.js:12 | request('/api/customer/owners' |
| 4 | Service routes | Owners API | request forwarded without the prefix /api/customer | chiama | spring-petclinic-api-gateway/src/main/resources/application.yml:34 | lb://customers-service |
| 5 | Owner | Owners API | all the owners | legge | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java:77 | ownerRepository.findAll() |
| 6 | Pet | Owners API | pets of each owner, loaded with the owner | legge | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/model/Owner.java:66 | FetchType.EAGER |

### Owner registration

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Clinic staff, Navigation bar, Owner form, Service routes, Owners API, Owner, Owners |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Navigation bar | menu entry Register owner |
| controllo dell'interfaccia | Owner form | button Submit of the form |

**Effects**

| node | what |
| --- | --- |
| Owner | new row in the table owners |
| Owners | list reopened with the new owner |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Clinic staff | Navigation bar | choice of the entry Register owner | usa | spring-petclinic-api-gateway/src/main/resources/static/scripts/components/AppNavigation.js:13 | Register owner |
| 2 | Navigation bar | Owner form | client route /owners/new | attiva | spring-petclinic-api-gateway/src/main/resources/static/scripts/components/AppNavigation.js:13 | to="/owners/new" |
| 3 | Owner form | Service routes | first name, last name, address, city and telephone of the new owner | chiama | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerFormPage.js:49 | jsonRequest('POST', payload) |
| 4 | Service routes | Owners API | request forwarded without the prefix /api/customer | chiama | spring-petclinic-api-gateway/src/main/resources/application.yml:34 | lb://customers-service |
| 5 | Owners API | Owner | new owner | scrive | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java:61 | ownerRepository.save(owner) |
| 6 | Owner form | Owners | return to the list after the save | attiva | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerFormPage.js:50 | router.push('/owners') |

### Owner update

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Owner Information, Owner form, Service routes, Owners API, Owner |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Owner Information | button Edit Owner |
| controllo dell'interfaccia | Owner form | button Update Owner of the form |

**Effects**

| node | what |
| --- | --- |
| Owner | updated row in the table owners |
| Owner Information | record reopened with the new data |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Owner Information | Owner form | identifier of the owner | attiva | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerDetailsPage.js:41 | + '/edit' |
| 2 | Owner form | Service routes | request for the owner's current data | chiama | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerFormPage.js:23 | request(`/api/customer/owners/${ownerId}` |
| 3 | Owner form | Service routes | changed data of the owner | chiama | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerFormPage.js:46 | jsonRequest('PUT', payload) |
| 4 | Service routes | Owners API | requests forwarded without the prefix /api/customer | chiama | spring-petclinic-api-gateway/src/main/resources/application.yml:36 | Path=/api/customer/** |
| 5 | Owner | Owners API | owner looked up by identifier | legge | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java:86 | ownerRepository.findById(ownerId) |
| 6 | Owners API | Owner | updated fields | scrive | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java:90 | ownerRepository.save(ownerModel) |
| 7 | Owner form | Owner Information | return to the record after the save | attiva | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerFormPage.js:47 | router.push(`/owners/details/${ownerId}`) |

### Owner details with pets and visits

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Owners, Owner Information, Owner details API, Owners API, Owner, Pet, Pet type, Visits API, Visit |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Owners | name of the owner in the table |
| rotta | Owner details API | GET /api/gateway/owners/{ownerId} |

**Effects**

| node | what |
| --- | --- |
| Owner Information | data of the owner, their pets and the visits of each; without visits when the Visits Service does not answer |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Owners | Owner Information | identifier of the chosen owner | attiva | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnersPage.js:55 | '/owners/details/' + owner.id |
| 2 | Owner Information | Owner details API | request for the owner's record | chiama | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerDetailsPage.js:13 | /api/gateway/owners/${route.params.ownerId} |
| 3 | Owner details API | Owners API | identifier of the owner | chiama | spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/application/CustomersServiceClient.java:37 | http://customers-service/owners/{ownerId} |
| 4 | Owner | Owners API | owner looked up by identifier | legge | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java:69 | ownerRepository.findById(ownerId) |
| 5 | Pet | Owners API | pets of the owner, loaded with the owner | legge | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/model/Owner.java:66 | FetchType.EAGER |
| 6 | Pet type | Owners API | type of each pet, loaded with the pet | legge | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/model/Pet.java:48 | @ManyToOne |
| 7 | Owner details API | Visits API | identifiers of the owner's pets | chiama | spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/application/VisitsServiceClient.java:45 | pets/visits?petId={petId} |
| 8 | Visit | Visits API | visits of the given pets | legge | spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/web/VisitResource.java:74 | visitRepository.findByPetIdIn(petIds) |

### Pet addition

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Owner Information, Pet form, Service routes, Pets API, Owners API, Pet type, Owner, Pet |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Owner Information | button Add New Pet |
| controllo dell'interfaccia | Pet form | button Submit of the form |

**Effects**

| node | what |
| --- | --- |
| Pet | new row in the table pets |
| Owner Information | record reopened with the new pet |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Owner Information | Pet form | identifier of the owner | attiva | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerDetailsPage.js:46 | + '/new-pet' |
| 2 | Pet form | Service routes | request for the pet types | chiama | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/PetFormPage.js:24 | request('/api/customer/petTypes' |
| 3 | Pet form | Service routes | request for the owner's name | chiama | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/PetFormPage.js:35 | request(`/api/customer/owners/${ownerId}` |
| 4 | Pet form | Service routes | name, birth date and type of the new pet | chiama | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/PetFormPage.js:58 | jsonRequest(petId ? 'PUT' : 'POST', payload) |
| 5 | Service routes | Pets API | requests forwarded without the prefix /api/customer | chiama | spring-petclinic-api-gateway/src/main/resources/application.yml:34 | lb://customers-service |
| 6 | Service routes | Owners API | forwarded request for the owner | chiama | spring-petclinic-api-gateway/src/main/resources/application.yml:36 | Path=/api/customer/** |
| 7 | Pet type | Pets API | list of the types in order of name | legge | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java:52 | petRepository.findPetTypes() |
| 8 | Owner | Owners API | owner looked up by identifier | legge | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java:69 | ownerRepository.findById(ownerId) |
| 9 | Owner | Pets API | owner the pet is attached to | legge | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java:61 | ownerRepository.findById(ownerId) |
| 10 | Pets API | Pet | new pet with its type | scrive | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java:86 | petRepository.save(pet) |
| 11 | Pet form | Owner Information | return to the record after the save | attiva | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/PetFormPage.js:59 | router.push(`/owners/details/${ownerId}`) |

### Pet update

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Owner Information, Pet form, Service routes, Pets API, Pet type, Owner, Pet |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Owner Information | name of the pet or link Edit Pet |
| controllo dell'interfaccia | Pet form | button Update Pet of the form |

**Effects**

| node | what |
| --- | --- |
| Pet | updated row in the table pets |
| Owner Information | record reopened with the updated pet |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Owner Information | Pet form | identifiers of the owner and of the pet | attiva | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerDetailsPage.js:83 | + '/pets/' + pet.id |
| 2 | Pet form | Service routes | request for the pet types | chiama | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/PetFormPage.js:24 | request('/api/customer/petTypes' |
| 3 | Pet form | Service routes | request for the pet's current data | chiama | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/PetFormPage.js:27 | /pets/${petId}` |
| 4 | Pet form | Service routes | changed data of the pet | chiama | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/PetFormPage.js:58 | jsonRequest(petId ? 'PUT' : 'POST', payload) |
| 5 | Service routes | Pets API | requests forwarded without the prefix /api/customer | chiama | spring-petclinic-api-gateway/src/main/resources/application.yml:34 | lb://customers-service |
| 6 | Pet type | Pets API | list of the types and the chosen type | legge | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java:82 | petRepository.findPetTypeById(petRequest.typeId()) |
| 7 | Pet | Pets API | pet looked up by identifier | legge | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java:97 | petRepository.findById(petId) |
| 8 | Owner | Pets API | owner name loaded with the pet details | legge | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetDetails.java:42 | pet.getOwner().getFirstName() |
| 9 | Pets API | Pet | updated name, birth date and type | scrive | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java:86 | petRepository.save(pet) |
| 10 | Pet form | Owner Information | return to the record after the save | attiva | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/PetFormPage.js:59 | router.push(`/owners/details/${ownerId}`) |

### Visit registration

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Owner Information, Visits, Service routes, Visits API, Visit |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Owner Information | link Add Visit |
| controllo dell'interfaccia | Visits | button Add New Visit of the form |

**Effects**

| node | what |
| --- | --- |
| Visit | new row in the table visits |
| Visits | list Previous Visits |
| Owner Information | record reopened with the new visit |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Owner Information | Visits | identifiers of the owner and of the pet | attiva | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerDetailsPage.js:88 | + '/visits' |
| 2 | Visits | Service routes | request for the pet's previous visits | chiama | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/VisitsPage.js:23 | request(url, { signal }) |
| 3 | Visits | Service routes | date and description of the new visit | chiama | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/VisitsPage.js:36 | jsonRequest('POST', { |
| 4 | Service routes | Visits API | requests forwarded without the prefix /api/visit | chiama | spring-petclinic-api-gateway/src/main/resources/application.yml:28 | lb://visits-service |
| 5 | Visit | Visits API | visits of the pet | legge | spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/web/VisitResource.java:69 | visitRepository.findByPetId(petId) |
| 6 | Visits API | Visit | new visit tied to the pet | scrive | spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/web/VisitResource.java:64 | visitRepository.save(visit) |
| 7 | Visits | Owner Information | return to the record after the save | attiva | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/VisitsPage.js:42 | router.push(`/owners/details/${ownerId}`) |

### Vets listing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Clinic staff, Navigation bar, Veterinarians, Service routes, Vets API, Vets cache, Vet, Specialty |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Navigation bar | menu entry Veterinarians |

**Effects**

| node | what |
| --- | --- |
| Veterinarians | table with the name and the specialties of each veterinarian |
| Vets cache | list kept for the following requests |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Clinic staff | Navigation bar | choice of the entry Veterinarians | usa | spring-petclinic-api-gateway/src/main/resources/static/scripts/components/AppNavigation.js:14 | Veterinarians |
| 2 | Navigation bar | Veterinarians | client route /vets | attiva | spring-petclinic-api-gateway/src/main/resources/static/scripts/components/AppNavigation.js:14 | to="/vets" |
| 3 | Veterinarians | Service routes | request for the list of veterinarians | chiama | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/VetsPage.js:10 | request('/api/vet/vets' |
| 4 | Service routes | Vets API | request forwarded without the prefix /api/vet | chiama | spring-petclinic-api-gateway/src/main/resources/application.yml:22 | lb://vets-service |
| 5 | Vets API | Vets cache | list of veterinarians already read | usa | spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/web/VetResource.java:45 | @Cacheable("vets") |
| 6 | Vet | Vets API | all the veterinarians | legge | spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/web/VetResource.java:47 | vetRepository.findAll() |
| 7 | Specialty | Vets API | specialties of each veterinarian, loaded with the veterinarian | legge | spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/model/Vet.java:52 | FetchType.EAGER |

### Conversation with the assistant

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Clinic staff, Chat with Us!, Chat conversation, Service routes, Chat API, OpenAI, Assistant tools, Vets vector store, Discovery Server, Owners API, Pets API, Owner, Pet, Pet type |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Chat with Us! | submit of the chat form, button Send |
| rotta | Chat API | POST /chatclient |

**Effects**

| node | what |
| --- | --- |
| Chat with Us! | answer of the assistant, shown as sanitized Markdown |
| Owner | owner created when the model calls the tool |
| Pet | pet added when the model calls the tool |
| Chat conversation | conversation kept in the browser |
| OpenAI | text of the conversation sent to the model |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Clinic staff | Chat with Us! | message typed in the chat | usa | spring-petclinic-api-gateway/src/main/resources/static/scripts/components/ChatBox.js:99 | Type a message... |
| 2 | Chat conversation | Chat with Us! | saved messages of the conversation | legge | spring-petclinic-api-gateway/src/main/resources/static/scripts/components/ChatBox.js:64 | localStorage.getItem(storageKey) |
| 3 | Chat with Us! | Service routes | text of the message | chiama | spring-petclinic-api-gateway/src/main/resources/static/scripts/components/ChatBox.js:47 | request('/api/genai/chatclient' |
| 4 | Service routes | Chat API | request forwarded without the prefix /api/genai | chiama | spring-petclinic-api-gateway/src/main/resources/application.yml:40 | lb://genai-service |
| 5 | Chat API | OpenAI | message, system instructions, conversation memory and available tools | chiama | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicChatClient.java:65 | .call() |
| 6 | Chat API | Assistant tools | call of the tool the model chose | attiva | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicChatClient.java:53 | defaultTools(petclinicTools) |
| 7 | Vets vector store | Assistant tools | search of the veterinarians closest to the request | legge | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/AIDataProvider.java:66 | vectorStore.similaritySearch(sr) |
| 8 | Discovery Server | Assistant tools | address of an instance of customers-service | legge | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/AIDataProvider.java:90 | discoveryClient.getInstances("customers-service") |
| 9 | Assistant tools | Owners API | request for the list of owners | chiama | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/AIDataProvider.java:45 | getCustomerServiceUri() + "/owners" |
| 10 | Assistant tools | Owners API | data of the owner to add | chiama | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/AIDataProvider.java:82 | getCustomerServiceUri() + "/owners" |
| 11 | Assistant tools | Pets API | data of the pet to add to an owner | chiama | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/AIDataProvider.java:73 | "/owners/" + ownerId + "/pets" |
| 12 | Owner | Owners API | all the owners, for the tool that lists them | legge | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java:77 | ownerRepository.findAll() |
| 13 | Pet | Owners API | pets of each owner, loaded eagerly with the owner | legge | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/model/Owner.java:66 | FetchType.EAGER |
| 14 | Owners API | Owner | new owner, for the tool that adds one | scrive | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java:61 | ownerRepository.save(owner) |
| 15 | Owner | Pets API | owner the new pet is attached to | legge | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java:61 | ownerRepository.findById(ownerId) |
| 16 | Pet type | Pets API | pet type looked up by identifier | legge | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java:82 | petRepository.findPetTypeById(petRequest.typeId()) |
| 17 | Pets API | Pet | new pet | scrive | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java:86 | petRepository.save(pet) |
| 18 | Chat with Us! | Chat conversation | messages of the conversation, on every change | scrive | spring-petclinic-api-gateway/src/main/resources/static/scripts/components/ChatBox.js:21 | localStorage.setItem(storageKey |

### Vets load into the vector store

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo, dati |
| nodes | Vets vector store, Vet, Specialty, Vets API, OpenAI |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Vets vector store | ApplicationStartedEvent of the GenAI Service |

**Effects**

| node | what |
| --- | --- |
| Vets vector store | documents of the veterinarians in memory; at this commit the file is there and the load ends with it |
| Vet | copy of the veterinarians that does not follow the changes to the table vets |
| OpenAI | computed vectors, only in the branch without the file |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Vets vector store | Vet | veterinarians with their specialties, already turned into vectors in the file vectorstore.json | stessa informazione | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/VectorStoreController.java:58 | load(resource) |
| 2 | Vets vector store | Vets API | request for the list of veterinarians, only when vectorstore.json is missing | chiama | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/VectorStoreController.java:69 | vetsHostname + "vets" |
| 3 | Vet | Vets API | all the veterinarians | legge | spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/web/VetResource.java:47 | vetRepository.findAll() |
| 4 | Specialty | Vets API | specialties of each veterinarian, loaded with the veterinarian | legge | spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/model/Vet.java:52 | FetchType.EAGER |
| 5 | Vets vector store | OpenAI | texts of the veterinarians to turn into vectors, only when vectorstore.json is missing | chiama | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/VectorStoreController.java:80 | this.vectorStore.add(documents) |

### Configuration distribution

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | API Gateway, Customers Service, Vets Service, Visits Service, GenAI Service, Discovery Server, Admin Server, Config Server, Configuration repository, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | API Gateway | start of the gateway |
| avvio di un processo | Customers Service | start of the service |
| avvio di un processo | Vets Service | start of the service |
| avvio di un processo | Visits Service | start of the service |
| avvio di un processo | GenAI Service | start of the service |
| avvio di un processo | Discovery Server | start of the registry |
| avvio di un processo | Admin Server | start of the panel |

**Effects**

| node | what |
| --- | --- |
| Configuration repository | files read: ports, database, Eureka and Zipkin addresses |
| GitHub | repository cloned by the Config Server |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Config Server | API Gateway | configuration of api-gateway | legge | spring-petclinic-api-gateway/src/main/resources/application.yml:5 | optional:configserver: |
| 2 | Config Server | Customers Service | configuration of customers-service | legge | spring-petclinic-customers-service/src/main/resources/application.yml:5 | optional:configserver: |
| 3 | Config Server | Vets Service | configuration of vets-service | legge | spring-petclinic-vets-service/src/main/resources/application.yml:5 | optional:configserver: |
| 4 | Config Server | Visits Service | configuration of visits-service | legge | spring-petclinic-visits-service/src/main/resources/application.yml:5 | optional:configserver: |
| 5 | Config Server | GenAI Service | configuration of genai-service | legge | spring-petclinic-genai-service/src/main/resources/application.yml:9 | optional:configserver: |
| 6 | Config Server | Discovery Server | configuration of discovery-server | legge | spring-petclinic-discovery-server/src/main/resources/application.yml:5 | optional:configserver: |
| 7 | Config Server | Admin Server | configuration of admin-server | legge | spring-petclinic-admin-server/src/main/resources/application.yml:5 | optional:configserver: |
| 8 | Config Server | GitHub | clone of the configuration repository, branch main | chiama | spring-petclinic-config-server/src/main/resources/application.yml:7 | uri: https://github.com/ |
| 9 | Configuration repository | Config Server | common configuration files and those of each service | legge | spring-petclinic-config-server/src/main/resources/application.yml:7 | spring-petclinic-microservices-config |

### Service registration and discovery

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | API Gateway, Customers Service, Vets Service, Visits Service, GenAI Service, Admin Server, Service routes, Owner details API, Assistant tools, Discovery Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | API Gateway | start of the gateway |
| avvio di un processo | Customers Service | start of the service |
| avvio di un processo | Vets Service | start of the service |
| avvio di un processo | Visits Service | start of the service |
| avvio di un processo | GenAI Service | start of the service |
| avvio di un processo | Admin Server | start of the panel |
| rotta | Service routes | every request /api/** to forward |
| rotta | Owner details API | GET /api/gateway/owners/{ownerId} |
| comando | Assistant tools | tool called by the model |

**Effects**

| node | what |
| --- | --- |
| Discovery Server | registry of the instances, from which every call between services takes its address |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API Gateway | Discovery Server | name api-gateway and address of the instance | scrive | spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/ApiGatewayApplication.java:44 | @EnableDiscoveryClient |
| 2 | Customers Service | Discovery Server | name customers-service and address of the instance | scrive | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/CustomersServiceApplication.java:25 | @EnableDiscoveryClient |
| 3 | Vets Service | Discovery Server | name vets-service and address of the instance | scrive | spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/VetsServiceApplication.java:27 | @EnableDiscoveryClient |
| 4 | Visits Service | Discovery Server | name visits-service and address of the instance | scrive | spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/VisitsServiceApplication.java:25 | @EnableDiscoveryClient |
| 5 | GenAI Service | Discovery Server | name genai-service and address of the instance | scrive | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/GenAIServiceApplication.java:25 | @EnableDiscoveryClient |
| 6 | Admin Server | Discovery Server | name admin-server and address of the instance | scrive | spring-petclinic-admin-server/src/main/java/org/springframework/samples/petclinic/admin/SpringBootAdminApplication.java:25 | @EnableDiscoveryClient |
| 7 | Discovery Server | Service routes | address of an instance of the target service | legge | spring-petclinic-api-gateway/src/main/resources/application.yml:22 | uri: lb://vets-service |
| 8 | Discovery Server | Owner details API | address of an instance of customers-service and of visits-service | legge | spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/application/VisitsServiceClient.java:34 | http://visits-service/ |
| 9 | Discovery Server | Assistant tools | address of an instance of customers-service | legge | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/AIDataProvider.java:90 | discoveryClient.getInstances("customers-service") |

### Periodic metrics scrape

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, dati |
| nodes | Metrics scrape, Prometheus, API Gateway, Customers Service, Visits Service, Vets Service, Owners API, Pets API, Visits API, Spring Petclinic Metrics, Operator |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Metrics scrape | every 15 seconds |
| controllo dell'interfaccia | Spring Petclinic Metrics | opening of the dashboard on port 3030 |

**Effects**

| node | what |
| --- | --- |
| Prometheus | time series of the four services |
| Spring Petclinic Metrics | charts of the owners, pets and visits created or updated |
| API Gateway | metrics read |
| Customers Service | metrics read |
| Visits Service | metrics read |
| Vets Service | metrics read |
| Owners API | metric name declared with @Timed |
| Pets API | metric name declared with @Timed |
| Visits API | metric name declared with @Timed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API Gateway | Metrics scrape | metrics of /actuator/prometheus | legge | docker/prometheus/prometheus.yml:17 | api-gateway:8080 |
| 2 | Customers Service | Metrics scrape | metrics of /actuator/prometheus | legge | docker/prometheus/prometheus.yml:22 | customers-service:8081 |
| 3 | Visits Service | Metrics scrape | metrics of /actuator/prometheus | legge | docker/prometheus/prometheus.yml:27 | visits-service:8082 |
| 4 | Vets Service | Metrics scrape | metrics of /actuator/prometheus | legge | docker/prometheus/prometheus.yml:32 | vets-service:8083 |
| 5 | Metrics scrape | Prometheus | collected time series | scrive | docker/prometheus/prometheus.yml:9 | scrape_configs: |
| 6 | Operator | Spring Petclinic Metrics | opening of the dashboard | usa | docker-compose.yml:151 | 3030:3000 |
| 7 | Prometheus | Spring Petclinic Metrics | metric time series for the dashboard charts | legge | docker/grafana/provisioning/datasources/all.yml:10 | url: http://prometheus-server:9090 |
| 8 | Spring Petclinic Metrics | Owners API | counter petclinic.owner, by method | stessa informazione | docker/grafana/dashboards/grafana-petclinic-dashboard.json:367 | petclinic_owner_seconds_count |
| 9 | Spring Petclinic Metrics | Pets API | counter petclinic.pet, by method | stessa informazione | docker/grafana/dashboards/grafana-petclinic-dashboard.json:449 | petclinic_pet_seconds_count |
| 10 | Spring Petclinic Metrics | Visits API | counter petclinic.visit, by method | stessa informazione | docker/grafana/dashboards/grafana-petclinic-dashboard.json:608 | petclinic_visit_seconds_count |

### Service monitoring in the admin panel

| field | value |
| --- | --- |
| area | amministrazione |
| types | tecnico |
| nodes | Operator, Admin Server, Discovery Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin Server | opening of Spring Boot Admin on port 9090 |

**Effects**

| node | what |
| --- | --- |
| Discovery Server | list of the instances given to the panel |
| Admin Server | state of the registered services |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Admin Server | opening of the panel | usa | docker-compose.yml:139 | 9090:9090 |
| 2 | Discovery Server | Admin Server | list of the registered services to watch | legge | spring-petclinic-admin-server/src/main/java/org/springframework/samples/petclinic/admin/SpringBootAdminApplication.java:25 | @EnableDiscoveryClient |

### Fallback answer for an unavailable service

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Service routes, Fallback route |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Service routes | request /api/** to a service that fails or takes more than 10 seconds |

**Effects**

| node | what |
| --- | --- |
| Fallback route | answer 503 with a message that the service is unavailable |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Service routes | Fallback route | request the target service did not serve | chiama | spring-petclinic-api-gateway/src/main/resources/application.yml:14 | fallbackUri: forward:/fallback |

### Application delivery to the browser

| field | value |
| --- | --- |
| area | funzioni principali |
| types | tecnico |
| nodes | Front end delivery, Front end |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Front end delivery | GET /** with Accept text/html, except /api, /actuator, /webjars and /fallback |

**Effects**

| node | what |
| --- | --- |
| Front end | Vue application mounted on #app, which opens the page of the requested path |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Front end | Front end delivery | page index.html, for every path of the application | legge | spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/ApiGatewayApplication.java:66 | new ClassPathResource("static/index.html") |
| 2 | Front end delivery | Front end | HTML host page index.html, which loads and mounts the Vue application | attiva | spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/ApiGatewayApplication.java:78 | bodyValue(indexHtml) |

### Fault injection with Chaos Monkey

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Operator, Chaos scripts, Customers Service, Visits Service, Vets Service |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Chaos scripts | ./scripts/chaos/call_chaos.sh with the service and the assaults or watchers |

**Effects**

| node | what |
| --- | --- |
| Customers Service | Chaos Monkey configured: exceptions, latency, memory or kill |
| Visits Service | Chaos Monkey configured |
| Vets Service | Chaos Monkey configured |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Chaos scripts | chosen service, assaults and watchers | usa | scripts/chaos/call_chaos.sh:11 | <customers\|visits\|vets> |
| 2 | Chaos scripts | Customers Service | configuration of assaults and watchers, on port 8081 | chiama | scripts/chaos/call_chaos.sh:30 | PORT=8081 |
| 3 | Chaos scripts | Visits Service | configuration of assaults and watchers, on port 8082 | chiama | scripts/chaos/call_chaos.sh:33 | PORT=8082 |
| 4 | Chaos scripts | Vets Service | configuration of assaults and watchers, on port 8083 | chiama | scripts/chaos/call_chaos.sh:36 | PORT=8083 |

### Pet identifier in the visits

| field | value |
| --- | --- |
| area | funzioni principali |
| types | dati |
| nodes | Visits API, Visit, Pet |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Visits API | POST /owners/*/pets/{petId}/visits |

**Effects**

| node | what |
| --- | --- |
| Pet | with MySQL the foreign key ties visits.pet_id to pets.id of another service; with HSQLDB nothing checks that the pet exists |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visits API | Visit | identifier of the pet taken from the path | scrive | spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/web/VisitResource.java:62 | visit.setPetId(petId) |
| 2 | Visit | Pet | identifier of the pet | stessa informazione | spring-petclinic-visits-service/src/main/resources/db/mysql/schema.sql:10 | FOREIGN KEY (pet_id) REFERENCES pets(id) |

### Pet types repeated for the assistant

| field | value |
| --- | --- |
| area | funzioni principali |
| types | dati |
| nodes | Assistant tools, Pet type |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Assistant tools | tool addPetToOwner called by the model |

**Effects**

| node | what |
| --- | --- |
| Pet type | the list written in the tool's description does not follow the table types |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Assistant tools | Pet type | identifiers and names of the six pet types | stessa informazione | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicTools.java:66 | 1 = cat, 2 = dog, 3 = lizard, 4 = snake, 5 = bird |

### Continuous integration

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | GitHub Actions, Java CI with Maven, Maven build |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Java CI with Maven | push or pull request on the branch main |

**Effects**

| node | what |
| --- | --- |
| Maven build | jars of the eight modules and outcome of the tests |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub Actions | Java CI with Maven | push or pull request on the branch main | attiva | .github/workflows/maven-build.yml:7 | push: |
| 2 | Java CI with Maven | Maven build | compilation, tests and packages of every module | chiama | .github/workflows/maven-build.yml:29 | mvn -B package --file pom.xml |

### Pull request triage

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | GitHub Actions, Triage pull requests, GitHub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Triage pull requests | pull request opened, reopened or edited |
| orario | Triage pull requests | every day at 08:00 UTC |

**Effects**

| node | what |
| --- | --- |
| GitHub | pull request labelled, commented or closed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | GitHub Actions | Triage pull requests | pull request opened, reopened or edited | attiva | .github/workflows/check-pr-template.yml:4 | pull_request_target: |
| 2 | GitHub Actions | Triage pull requests | daily schedule | attiva | .github/workflows/check-pr-template.yml:7 | cron: '0 8 * * *' |
| 3 | Triage pull requests | GitHub | question whether the author is a member of the organization | chiama | .github/workflows/check-pr-template.yml:74 | GET /orgs/{org}/members/{username} |
| 4 | Triage pull requests | GitHub | label and comment on the pull request | chiama | .github/workflows/check-pr-template.yml:172 | github.rest.issues.addLabels |
| 5 | Triage pull requests | GitHub | closing of the pull request | chiama | .github/workflows/check-pr-template.yml:276 | github.rest.pulls.update |

### Docker image build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Maven build, Service Docker image |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Maven build | ./mvnw clean install -P buildDocker |

**Effects**

| node | what |
| --- | --- |
| Service Docker image | one image springcommunity/<module> for each of the eight services |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Maven build | command with the profile buildDocker | usa | README.md:36 | ./mvnw clean install -P buildDocker |
| 2 | Maven build | Service Docker image | jar name, exposed port and platform of each module | chiama | pom.xml:186 | <argument>Dockerfile</argument> |

### Docker image publishing

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Image publishing scripts, Docker Hub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Image publishing scripts | scripts/tagImages.sh and scripts/pushImages.sh, with REPOSITORY_PREFIX and VERSION |

**Effects**

| node | what |
| --- | --- |
| Docker Hub | images published in the chosen registry |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Image publishing scripts | registry prefix and version | usa | README.md:260 | scripts/pushImages.sh |
| 2 | Image publishing scripts | Docker Hub | images of the eight services with the version | trasferisce | scripts/pushImages.sh:2 | docker push ${REPOSITORY_PREFIX}/spring-petclinic-config-server:${VERSION} |

### System start with Docker Compose

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Docker Compose file, Docker Hub, Config Server, Discovery Server, Customers Service, Visits Service, Vets Service, GenAI Service, API Gateway, Admin Server, Zipkin, Monitoring |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Docker Compose file | docker compose up |

**Effects**

| node | what |
| --- | --- |
| API Gateway | front end reachable on port 8080 |
| Config Server | container started |
| Discovery Server | container started |
| Customers Service | container started |
| Visits Service | container started |
| Vets Service | container started |
| GenAI Service | container started |
| Admin Server | container started |
| Zipkin | container started |
| Monitoring | Grafana on port 3030 and Prometheus on 9091 |
| Docker Hub | images pulled |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Docker Compose file | start command | usa | README.md:52 | docker compose up |
| 2 | Docker Hub | Docker Compose file | springcommunity images of the services | legge | docker-compose.yml:3 | image: springcommunity/spring-petclinic-config-server |
| 3 | Docker Compose file | Config Server | start as the first, with a health check | attiva | docker-compose.yml:2 | config-server: |
| 4 | Docker Compose file | Discovery Server | start after the Config Server, with a health check | attiva | docker-compose.yml:17 | discovery-server: |
| 5 | Docker Compose file | Customers Service | start after Config Server and Discovery Server | attiva | docker-compose.yml:35 | customers-service: |
| 6 | Docker Compose file | Visits Service | start after Config Server and Discovery Server | attiva | docker-compose.yml:50 | visits-service: |
| 7 | Docker Compose file | Vets Service | start after Config Server and Discovery Server | attiva | docker-compose.yml:65 | vets-service: |
| 8 | Docker Compose file | GenAI Service | start with the model's keys taken from the environment | attiva | docker-compose.yml:81 | genai-service: |
| 9 | Docker Compose file | API Gateway | start on port 8080 | attiva | docker-compose.yml:101 | api-gateway: |
| 10 | Docker Compose file | Admin Server | start on port 9090 | attiva | docker-compose.yml:126 | admin-server: |
| 11 | Docker Compose file | Zipkin | start of the tracing server | attiva | docker-compose.yml:117 | image: openzipkin/zipkin |
| 12 | Docker Compose file | Monitoring | build and start of the Grafana and Prometheus images | attiva | docker-compose.yml:154 | build: ./docker/prometheus |

### Local start of the services with the script

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Local start and stop scripts, Docker Compose file, Config Server, Discovery Server, Customers Service, Visits Service, Vets Service, GenAI Service, API Gateway, Admin Server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Local start and stop scripts | ./scripts/run_all.sh [--chaos-monkey] |

**Effects**

| node | what |
| --- | --- |
| API Gateway | front end reachable on port 8080 |
| Config Server | Java process with its log and pid in target/ |
| Discovery Server | Java process with its log and pid in target/ |
| Customers Service | Java process with its log and pid in target/ |
| Visits Service | Java process with its log and pid in target/ |
| Vets Service | Java process with its log and pid in target/ |
| GenAI Service | Java process with its log and pid in target/ |
| Admin Server | Java process with its log and pid in target/ |
| Docker Compose file | containers of Grafana, Prometheus and Zipkin started |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Local start and stop scripts | start command, with or without Chaos Monkey | usa | README.md:67 | ./scripts/run_all.sh |
| 2 | Local start and stop scripts | Docker Compose file | start of Grafana, Prometheus and Zipkin only | chiama | scripts/run_all.sh:87 | docker compose up -d |
| 3 | Local start and stop scripts | Config Server | start of the jar on port 8888 and wait for its health | attiva | scripts/run_all.sh:91 | start_app spring-petclinic-config-server 8888 |
| 4 | Local start and stop scripts | Discovery Server | start of the jar on port 8761 and wait for its health | attiva | scripts/run_all.sh:93 | start_app spring-petclinic-discovery-server 8761 |
| 5 | Local start and stop scripts | Customers Service | start of the jar on port 8081 | attiva | scripts/run_all.sh:95 | start_app spring-petclinic-customers-service 8081 |
| 6 | Local start and stop scripts | Visits Service | start of the jar on port 8082 | attiva | scripts/run_all.sh:96 | start_app spring-petclinic-visits-service 8082 |
| 7 | Local start and stop scripts | Vets Service | start of the jar on port 8083 | attiva | scripts/run_all.sh:97 | start_app spring-petclinic-vets-service 8083 |
| 8 | Local start and stop scripts | GenAI Service | start of the jar on port 8084 | attiva | scripts/run_all.sh:98 | start_app spring-petclinic-genai-service 8084 |
| 9 | Local start and stop scripts | API Gateway | start of the jar on port 8080 | attiva | scripts/run_all.sh:99 | start_app spring-petclinic-api-gateway 8080 |
| 10 | Local start and stop scripts | Admin Server | start of the jar on port 9090 | attiva | scripts/run_all.sh:100 | start_app spring-petclinic-admin-server 9090 |

### CSS compilation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, API Gateway, Front end |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | API Gateway | mvn generate-resources -P css, in the gateway's folder |

**Effects**

| node | what |
| --- | --- |
| Front end | files of static/css regenerated, to be committed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | API Gateway | command with the profile css in the gateway's module | usa | README.md:271 | mvn generate-resources -P css |
| 2 | API Gateway | Front end | CSS files generated from the SCSS sources and from Bootstrap | scrive | spring-petclinic-api-gateway/pom.xml:222 | /src/main/resources/static/css/ |

### Load test with JMeter

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, JMeter load plan, Service routes, Owner details API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | JMeter load plan | plan opened in JMeter against localhost:8080; the project writes no command for it |

**Effects**

| node | what |
| --- | --- |
| Service routes | load on the forwarded routes, visible in the metrics |
| Owner details API | load on the gateway's own route |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | JMeter load plan | run of the plan against the gateway | usa | README.md:184 | petclinic_test_plan.jmx |
| 2 | JMeter load plan | Service routes | requests on owners, pets, visits and veterinarians | chiama | spring-petclinic-api-gateway/src/test/jmeter/petclinic_test_plan.jmx:96 | /api/customer/owners |
| 3 | JMeter load plan | Owner details API | requests for the record of an owner | chiama | spring-petclinic-api-gateway/src/test/jmeter/petclinic_test_plan.jmx:175 | /api/gateway/owners/${OWNER_ID} |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | no |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | no |
| integrazioni esterne | yes |
| comunicazioni | no |
| amministrazione | yes |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| maven-module | . | pom.xml |
| maven-module | spring-petclinic-admin-server | spring-petclinic-admin-server/pom.xml |
| maven-module | spring-petclinic-api-gateway | spring-petclinic-api-gateway/pom.xml |
| maven-module | spring-petclinic-config-server | spring-petclinic-config-server/pom.xml |
| maven-module | spring-petclinic-customers-service | spring-petclinic-customers-service/pom.xml |
| maven-module | spring-petclinic-discovery-server | spring-petclinic-discovery-server/pom.xml |
| maven-module | spring-petclinic-genai-service | spring-petclinic-genai-service/pom.xml |
| maven-module | spring-petclinic-vets-service | spring-petclinic-vets-service/pom.xml |
| maven-module | spring-petclinic-visits-service | spring-petclinic-visits-service/pom.xml |

## 6. Modules

| name | kind | root | tool | manifest | lockfile | languages | toolchains | technologies | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| org.springframework.samples:spring-petclinic-microservices | aggregator and parent pom, packaging pom, no source | . | maven | pom.xml |  | shell, yaml, dockerfile | `[{"tool": "java", "version": "17", "declared_in": "pom.xml:30"}, {"tool": "maven", "version": "3.9.8", "declared_in": ".mvn/wrapper/maven-wrapper.properties:17"}, {"tool": "java", "version": "17", "declared_in": "docker/Dockerfile:1"}, {"tool": "java", "version": "17", "declared_in": ".github/workflows/maven-build.yml:18"}, {"tool": "java", "version": "17", "declared_in": ".devcontainer/devcontainer.json:4"}]` | maven, spring-boot, spring-cloud, docker, docker-compose, github.actions, prometheus, grafana, zipkin |  |
| org.springframework.samples.petclinic.admin:spring-petclinic-admin-server |  | spring-petclinic-admin-server | maven | spring-petclinic-admin-server/pom.xml |  | java, yaml | `[{"tool": "java", "version": "17", "declared_in": "pom.xml:30"}]` | spring-boot, spring-boot-admin, spring-cloud-config, spring-cloud-netflix, netflix-eureka, caffeine, jolokia |  |
| org.springframework.samples.petclinic.api:spring-petclinic-api-gateway |  | spring-petclinic-api-gateway | maven | spring-petclinic-api-gateway/pom.xml |  | java, javascript, markup, scss, css, yaml | `[{"tool": "java", "version": "17", "declared_in": "pom.xml:30"}]` | spring-boot, spring-cloud-gateway, spring-webflux, spring-cloud-config, spring-cloud-netflix, netflix-eureka, resilience4j, caffeine, jolokia, micrometer, prometheus, zipkin, vue, vue-router, bootstrap, fontawesome, dompurify, marked, sass, okhttp, junit, mockito, jmeter |  |
| org.springframework.samples.petclinic.config:spring-petclinic-config-server |  | spring-petclinic-config-server | maven | spring-petclinic-config-server/pom.xml |  | java, markup, yaml | `[{"tool": "java", "version": "17", "declared_in": "pom.xml:30"}]` | spring-boot, spring-cloud-config, jolokia, junit |  |
| org.springframework.samples.petclinic.client:spring-petclinic-customers-service |  | spring-petclinic-customers-service | maven | spring-petclinic-customers-service/pom.xml |  | java, sql, yaml | `[{"tool": "java", "version": "17", "declared_in": "pom.xml:30"}]` | spring-boot, spring-mvc, spring-data-jpa, hibernate, hsqldb, mysql, spring-cloud-config, spring-cloud-netflix, netflix-eureka, jolokia, micrometer, prometheus, zipkin, chaos-monkey-spring-boot, junit, mockito, assertj |  |
| org.springframework.samples.petclinic.discovery:spring-petclinic-discovery-server |  | spring-petclinic-discovery-server | maven | spring-petclinic-discovery-server/pom.xml |  | java, yaml | `[{"tool": "java", "version": "17", "declared_in": "pom.xml:30"}]` | spring-boot, spring-cloud-netflix, netflix-eureka, spring-cloud-config, jaxb, junit |  |
| org.springframework.samples.petclinic.genai:spring-petclinic-genai-service |  | spring-petclinic-genai-service | maven | spring-petclinic-genai-service/pom.xml |  | java, yaml | `[{"tool": "java", "version": "17", "declared_in": "pom.xml:30"}]` | spring-boot, spring-ai, openai, spring-webflux, spring-mvc, spring-cloud-gateway, spring-data-jpa, hibernate, hsqldb, mysql, resilience4j, caffeine, jcache, jaxb, jolokia, spring-cloud-config, spring-cloud-netflix, netflix-eureka, micrometer, prometheus, zipkin, chaos-monkey-spring-boot, junit | spring-mvc, spring-cloud-gateway, spring-data-jpa, hibernate, hsqldb, mysql, resilience4j, caffeine, jcache, jaxb and junit are declared in the pom and used by no code of the module: no entity, no gateway route, no cache, no circuit breaker, no test |
| org.springframework.samples.petclinic.vets:spring-petclinic-vets-service |  | spring-petclinic-vets-service | maven | spring-petclinic-vets-service/pom.xml |  | java, sql, yaml | `[{"tool": "java", "version": "17", "declared_in": "pom.xml:30"}]` | spring-boot, spring-mvc, spring-data-jpa, hibernate, hsqldb, mysql, caffeine, jcache, jaxb, jolokia, spring-cloud-config, spring-cloud-netflix, netflix-eureka, micrometer, prometheus, zipkin, chaos-monkey-spring-boot, junit, mockito |  |
| org.springframework.samples.petclinic.visits:spring-petclinic-visits-service |  | spring-petclinic-visits-service | maven | spring-petclinic-visits-service/pom.xml |  | java, sql, yaml | `[{"tool": "java", "version": "17", "declared_in": "pom.xml:30"}]` | spring-boot, spring-mvc, spring-data-jpa, hibernate, hsqldb, mysql, jolokia, spring-cloud-config, spring-cloud-netflix, netflix-eureka, micrometer, prometheus, zipkin, chaos-monkey-spring-boot, junit, mockito |  |

## 7. Edges between modules

| kind | from | to | declared_in | at | via | when |
| --- | --- | --- | --- | --- | --- | --- |
| http, gateway route | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | org.springframework.samples.petclinic.vets:spring-petclinic-vets-service | spring-petclinic-api-gateway/src/main/resources/application.yml:24, spring-petclinic-vets-service/src/main/resources/application.yml:3 | spring-petclinic-api-gateway/src/main/resources/application.yml:22 | Path=/api/vet/** to lb://vets-service, StripPrefix=2 |  |
| http, gateway route | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | org.springframework.samples.petclinic.visits:spring-petclinic-visits-service | spring-petclinic-api-gateway/src/main/resources/application.yml:30, spring-petclinic-visits-service/src/main/resources/application.yml:3 | spring-petclinic-api-gateway/src/main/resources/application.yml:28 | Path=/api/visit/** to lb://visits-service, StripPrefix=2 |  |
| http, gateway route | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | org.springframework.samples.petclinic.client:spring-petclinic-customers-service | spring-petclinic-api-gateway/src/main/resources/application.yml:36, spring-petclinic-customers-service/src/main/resources/application.yml:3 | spring-petclinic-api-gateway/src/main/resources/application.yml:34 | Path=/api/customer/** to lb://customers-service, StripPrefix=2 |  |
| http, gateway route | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | org.springframework.samples.petclinic.genai:spring-petclinic-genai-service | spring-petclinic-api-gateway/src/main/resources/application.yml:42, spring-petclinic-genai-service/src/main/resources/application.yml:5 | spring-petclinic-api-gateway/src/main/resources/application.yml:40 | Path=/api/genai/** to lb://genai-service, StripPrefix=2, CircuitBreaker genaiCircuitBreaker |  |
| http | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | org.springframework.samples.petclinic.client:spring-petclinic-customers-service | spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/ApiGatewayApplication.java:59, spring-petclinic-customers-service/src/main/resources/application.yml:3 | spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/application/CustomersServiceClient.java:37 | http://customers-service/ through the load-balanced WebClient.Builder |  |
| http | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | org.springframework.samples.petclinic.visits:spring-petclinic-visits-service | spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/application/VisitsServiceClient.java:34, spring-petclinic-visits-service/src/main/resources/application.yml:3 | spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/application/VisitsServiceClient.java:45 | http://visits-service/ through the load-balanced WebClient.Builder |  |
| http | org.springframework.samples.petclinic.genai:spring-petclinic-genai-service | org.springframework.samples.petclinic.client:spring-petclinic-customers-service | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/AIDataProvider.java:90, spring-petclinic-customers-service/src/main/resources/application.yml:3 | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/AIDataProvider.java:45 | the URI of the first instance DiscoveryClient returns for customers-service, with a plain RestClient |  |
| http | org.springframework.samples.petclinic.genai:spring-petclinic-genai-service | org.springframework.samples.petclinic.vets:spring-petclinic-vets-service | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/VectorStoreController.java:66, spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/AIBeanConfiguration.java:25 | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/VectorStoreController.java:69 | http://vets-service/ through the load-balanced WebClient.Builder | only when vectorstore.json is missing from the classpath; at this commit the file is tracked and the method returns at line 60 |
| config | org.springframework.samples.petclinic.admin:spring-petclinic-admin-server | org.springframework.samples.petclinic.config:spring-petclinic-config-server | spring-petclinic-admin-server/src/main/resources/application.yml:13 | spring-petclinic-admin-server/src/main/resources/application.yml:5 | spring.config.import configserver: CONFIG_SERVER_URL or http://localhost:8888/; http://config-server:8888 with the docker profile |  |
| config | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | org.springframework.samples.petclinic.config:spring-petclinic-config-server | spring-petclinic-api-gateway/src/main/resources/application.yml:53 | spring-petclinic-api-gateway/src/main/resources/application.yml:5 | spring.config.import configserver: CONFIG_SERVER_URL or http://localhost:8888/; http://config-server:8888 with the docker profile |  |
| config | org.springframework.samples.petclinic.client:spring-petclinic-customers-service | org.springframework.samples.petclinic.config:spring-petclinic-config-server | spring-petclinic-customers-service/src/main/resources/application.yml:13 | spring-petclinic-customers-service/src/main/resources/application.yml:5 | spring.config.import configserver: CONFIG_SERVER_URL or http://localhost:8888/; http://config-server:8888 with the docker profile |  |
| config | org.springframework.samples.petclinic.discovery:spring-petclinic-discovery-server | org.springframework.samples.petclinic.config:spring-petclinic-config-server | spring-petclinic-discovery-server/src/main/resources/application.yml:20 | spring-petclinic-discovery-server/src/main/resources/application.yml:5 | spring.config.import configserver: CONFIG_SERVER_URL or http://localhost:8888/; http://config-server:8888 with the docker profile |  |
| config | org.springframework.samples.petclinic.genai:spring-petclinic-genai-service | org.springframework.samples.petclinic.config:spring-petclinic-config-server | spring-petclinic-genai-service/src/main/resources/application.yml:45 | spring-petclinic-genai-service/src/main/resources/application.yml:9 | spring.config.import configserver: CONFIG_SERVER_URL or http://localhost:8888/, then the optional classpath file creds.yaml; http://config-server:8888 with the docker profile |  |
| config | org.springframework.samples.petclinic.vets:spring-petclinic-vets-service | org.springframework.samples.petclinic.config:spring-petclinic-config-server | spring-petclinic-vets-service/src/main/resources/application.yml:16 | spring-petclinic-vets-service/src/main/resources/application.yml:5 | spring.config.import configserver: CONFIG_SERVER_URL or http://localhost:8888/; http://config-server:8888 with the docker profile |  |
| config | org.springframework.samples.petclinic.visits:spring-petclinic-visits-service | org.springframework.samples.petclinic.config:spring-petclinic-config-server | spring-petclinic-visits-service/src/main/resources/application.yml:13 | spring-petclinic-visits-service/src/main/resources/application.yml:5 | spring.config.import configserver: CONFIG_SERVER_URL or http://localhost:8888/; http://config-server:8888 with the docker profile |  |
| discovery | org.springframework.samples.petclinic.admin:spring-petclinic-admin-server | org.springframework.samples.petclinic.discovery:spring-petclinic-discovery-server | spring-petclinic-admin-server/pom.xml:36 | spring-petclinic-admin-server/src/main/java/org/springframework/samples/petclinic/admin/SpringBootAdminApplication.java:25 | Eureka client; the server address is in the configuration repository |  |
| discovery | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | org.springframework.samples.petclinic.discovery:spring-petclinic-discovery-server | spring-petclinic-api-gateway/pom.xml:76 | spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/ApiGatewayApplication.java:44 | Eureka client; the server address is in the configuration repository |  |
| discovery | org.springframework.samples.petclinic.client:spring-petclinic-customers-service | org.springframework.samples.petclinic.discovery:spring-petclinic-discovery-server | spring-petclinic-customers-service/pom.xml:60 | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/CustomersServiceApplication.java:25 | Eureka client; the server address is in the configuration repository |  |
| discovery | org.springframework.samples.petclinic.genai:spring-petclinic-genai-service | org.springframework.samples.petclinic.discovery:spring-petclinic-discovery-server | spring-petclinic-genai-service/pom.xml:76 | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/GenAIServiceApplication.java:25 | Eureka client; the server address is in the configuration repository |  |
| discovery | org.springframework.samples.petclinic.vets:spring-petclinic-vets-service | org.springframework.samples.petclinic.discovery:spring-petclinic-discovery-server | spring-petclinic-vets-service/pom.xml:67 | spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/VetsServiceApplication.java:27 | Eureka client; the server address is in the configuration repository |  |
| discovery | org.springframework.samples.petclinic.visits:spring-petclinic-visits-service | org.springframework.samples.petclinic.discovery:spring-petclinic-discovery-server | spring-petclinic-visits-service/pom.xml:58 | spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/VisitsServiceApplication.java:25 | Eureka client; the server address is in the configuration repository |  |
| table | org.springframework.samples.petclinic.visits:spring-petclinic-visits-service | org.springframework.samples.petclinic.client:spring-petclinic-customers-service | spring-petclinic-customers-service/src/main/resources/db/mysql/schema.sql:21 | spring-petclinic-visits-service/src/main/resources/db/mysql/schema.sql:10 | visits.pet_id FOREIGN KEY REFERENCES pets(id), in the MySQL scripts only |  |
| maven parent | org.springframework.samples.petclinic.admin:spring-petclinic-admin-server | org.springframework.samples:spring-petclinic-microservices | pom.xml:19 | spring-petclinic-admin-server/pom.xml:14 |  |  |
| maven parent | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | org.springframework.samples:spring-petclinic-microservices | pom.xml:26 | spring-petclinic-api-gateway/pom.xml:13 |  |  |
| maven parent | org.springframework.samples.petclinic.config:spring-petclinic-config-server | org.springframework.samples:spring-petclinic-microservices | pom.xml:24 | spring-petclinic-config-server/pom.xml:13 |  |  |
| maven parent | org.springframework.samples.petclinic.client:spring-petclinic-customers-service | org.springframework.samples:spring-petclinic-microservices | pom.xml:20 | spring-petclinic-customers-service/pom.xml:13 |  |  |
| maven parent | org.springframework.samples.petclinic.discovery:spring-petclinic-discovery-server | org.springframework.samples:spring-petclinic-microservices | pom.xml:25 | spring-petclinic-discovery-server/pom.xml:13 |  |  |
| maven parent | org.springframework.samples.petclinic.genai:spring-petclinic-genai-service | org.springframework.samples:spring-petclinic-microservices | pom.xml:23 | spring-petclinic-genai-service/pom.xml:13 |  |  |
| maven parent | org.springframework.samples.petclinic.vets:spring-petclinic-vets-service | org.springframework.samples:spring-petclinic-microservices | pom.xml:21 | spring-petclinic-vets-service/pom.xml:13 |  |  |
| maven parent | org.springframework.samples.petclinic.visits:spring-petclinic-visits-service | org.springframework.samples:spring-petclinic-microservices | pom.xml:22 | spring-petclinic-visits-service/pom.xml:13 |  |  |

## 8. External services and projects

| name | type | position | declared_in | registry | note | used_by | url |
| --- | --- | --- | --- | --- | --- | --- | --- |
|  | database |  | spring-petclinic-customers-service/pom.xml:71, spring-petclinic-vets-service/pom.xml:89, spring-petclinic-visits-service/pom.xml:64, spring-petclinic-genai-service/pom.xml:102, spring-petclinic-customers-service/src/main/resources/db/hsqldb/schema.sql, spring-petclinic-vets-service/src/main/resources/db/hsqldb/schema.sql, spring-petclinic-visits-service/src/main/resources/db/hsqldb/schema.sql | hsqldb | embedded, in memory: the default database of the three domain services and of their tests | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/model/OwnerRepository.java::OwnerRepository, spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/model/PetRepository.java::PetRepository, spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/model/VetRepository.java::VetRepository, spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/model/VisitRepository.java::VisitRepository |  |
|  | database |  | spring-petclinic-customers-service/pom.xml:66, spring-petclinic-vets-service/pom.xml:94, spring-petclinic-visits-service/pom.xml:73, spring-petclinic-genai-service/pom.xml:107, spring-petclinic-customers-service/src/main/resources/db/mysql/schema.sql, spring-petclinic-vets-service/src/main/resources/db/mysql/schema.sql, spring-petclinic-visits-service/src/main/resources/db/mysql/schema.sql | mysql | with the Spring profile mysql; the connection is in the configuration repository | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/model/OwnerRepository.java::OwnerRepository, spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/model/PetRepository.java::PetRepository, spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/model/VetRepository.java::VetRepository, spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/model/VisitRepository.java::VisitRepository |  |
|  | servizio o API |  | spring-petclinic-genai-service/pom.xml:27, spring-petclinic-genai-service/src/main/resources/application.yml:24, docker-compose.yml:85 | openai |  | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicChatClient.java::PetclinicChatClient.exchange, spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/AIBeanConfiguration.java::AIBeanConfiguration.vectorStore, spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/AIDataProvider.java::AIDataProvider.getVets, spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/VectorStoreController.java::VectorStoreController.loadVetDataToVectorStoreOnStartup |  |
|  | servizio o API |  | spring-petclinic-genai-service/src/main/resources/application.yml:15, spring-petclinic-genai-service/pom.xml:28, docker-compose.yml:86 | azure.openai | configured and not connected: the starter spring-ai-starter-model-azure-openai is a comment in the pom |  |  |
|  | servizio o API |  | docker-compose.yml:117, spring-petclinic-api-gateway/pom.xml:62, spring-petclinic-customers-service/pom.xml:49, spring-petclinic-vets-service/pom.xml:57, spring-petclinic-visits-service/pom.xml:48, spring-petclinic-genai-service/pom.xml:62 | zipkin | the endpoint the services send to is in the configuration repository |  |  |
|  | servizio o API |  | docker/prometheus/Dockerfile:1, docker/prometheus/prometheus.yml, docker-compose.yml:153, spring-petclinic-api-gateway/pom.xml:90, spring-petclinic-customers-service/pom.xml:80, spring-petclinic-vets-service/pom.xml:99, spring-petclinic-visits-service/pom.xml:78, spring-petclinic-genai-service/pom.xml:112 | prometheus |  | docker/grafana/provisioning/datasources/all.yml:10 |  |
|  | servizio o API |  | docker/grafana/Dockerfile:1, docker/grafana/grafana.ini, docker/grafana/provisioning/dashboards/all.yml, docker/grafana/dashboards/grafana-petclinic-dashboard.json, docker-compose.yml:143 | grafana |  |  |  |
|  | servizio o API |  | spring-petclinic-config-server/src/main/resources/application.yml:7, spring-petclinic-config-server/src/test/resources/application.yml:6, .github/workflows/check-pr-template.yml:24 | github |  | spring-petclinic-config-server/src/main/java/org/springframework/samples/petclinic/config/ConfigServerApplication.java::ConfigServerApplication, .github/workflows/check-pr-template.yml:74 |  |
|  | servizio o API |  | .github/workflows/maven-build.yml, .github/workflows/check-pr-template.yml | github.actions |  |  |  |
|  | servizio o API |  | docker-compose.yml:3, pom.xml:37, README.md:232 | docker-hub |  | scripts/pushImages.sh:2, docker-compose.yml:3 |  |
| spring-petclinic-microservices-config | altro | unseen | spring-petclinic-config-server/src/main/resources/application.yml:7, spring-petclinic-config-server/src/main/resources/application.yml:11 |  | the configuration of every service; with the profile native, the local folder GIT_REPO | spring-petclinic-config-server/src/main/java/org/springframework/samples/petclinic/config/ConfigServerApplication.java::ConfigServerApplication | https://github.com/spring-petclinic/spring-petclinic-microservices-config |
| Spring Milestones repository | servizio o API |  | spring-petclinic-genai-service/pom.xml:156 |  | Maven repository of the Spring AI milestone |  | https://repo.spring.io/milestone |
| Maven Central | servizio o API |  | .mvn/wrapper/maven-wrapper.properties:17 |  | the wrapper downloads Maven 3.9.8 from it |  | https://repo.maven.apache.org/maven2 |

## 9. Entry points

### route

| kind | module | method | path | forwards_to | strip_prefix | at | handler | literal | prefix_at | query |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| gateway route | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | ANY | /api/vet/** | lb://vets-service | 2 | spring-petclinic-api-gateway/src/main/resources/application.yml:24 |  |  |  |  |
| gateway route | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | ANY | /api/visit/** | lb://visits-service | 2 | spring-petclinic-api-gateway/src/main/resources/application.yml:30 |  |  |  |  |
| gateway route | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | ANY | /api/customer/** | lb://customers-service | 2 | spring-petclinic-api-gateway/src/main/resources/application.yml:36 |  |  |  |  |
| gateway route | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | ANY | /api/genai/** | lb://genai-service | 2 | spring-petclinic-api-gateway/src/main/resources/application.yml:42 |  |  |  |  |
|  | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | GET | /api/gateway/owners/{ownerId} |  |  | spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/boundary/web/ApiGatewayController.java:54 | spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/boundary/web/ApiGatewayController.java::ApiGatewayController.getOwnerDetails | owners/{ownerId} | spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/boundary/web/ApiGatewayController.java:37 |  |
|  | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | GET | /fallback |  |  | spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/boundary/web/FallbackController.java:12 | spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/boundary/web/FallbackController.java::FallbackController.fallback |  |  |  |
|  | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | POST | /fallback |  |  | spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/boundary/web/FallbackController.java:12 | spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/boundary/web/FallbackController.java::FallbackController.fallback |  |  |  |
| router function: an HTML navigation outside /api, /actuator, /webjars and /fallback gets static/index.html | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | GET | /** |  |  | spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/ApiGatewayApplication.java:67 | spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/ApiGatewayApplication.java::ApiGatewayApplication.routerFunction |  |  |  |
|  | org.springframework.samples.petclinic.client:spring-petclinic-customers-service | POST | /owners |  |  | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java:57 | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java::OwnerResource.createOwner | @PostMapping | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java:39 |  |
|  | org.springframework.samples.petclinic.client:spring-petclinic-customers-service | GET | /owners/{ownerId} |  |  | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java:67 | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java::OwnerResource.findOwner | /{ownerId} | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java:39 |  |
|  | org.springframework.samples.petclinic.client:spring-petclinic-customers-service | GET | /owners |  |  | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java:75 | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java::OwnerResource.findAll | @GetMapping | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java:39 |  |
|  | org.springframework.samples.petclinic.client:spring-petclinic-customers-service | PUT | /owners/{ownerId} |  |  | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java:83 | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java::OwnerResource.updateOwner | /{ownerId} | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java:39 |  |
|  | org.springframework.samples.petclinic.client:spring-petclinic-customers-service | GET | /petTypes |  |  | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java:50 | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java::PetResource.getPetTypes |  |  |  |
|  | org.springframework.samples.petclinic.client:spring-petclinic-customers-service | POST | /owners/{ownerId}/pets |  |  | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java:55 | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java::PetResource.processCreationForm |  |  |  |
|  | org.springframework.samples.petclinic.client:spring-petclinic-customers-service | PUT | /owners/*/pets/{petId} |  |  | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java:69 | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java::PetResource.processUpdateForm |  |  |  |
|  | org.springframework.samples.petclinic.client:spring-petclinic-customers-service | GET | /owners/*/pets/{petId} |  |  | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java:89 | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java::PetResource.findPet | owners/*/pets/{petId} |  |  |
|  | org.springframework.samples.petclinic.vets:spring-petclinic-vets-service | GET | /vets |  |  | spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/web/VetResource.java:44 | spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/web/VetResource.java::VetResource.showResourcesVetList | @GetMapping | spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/web/VetResource.java:34 |  |
|  | org.springframework.samples.petclinic.visits:spring-petclinic-visits-service | POST | /owners/*/pets/{petId}/visits |  |  | spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/web/VisitResource.java:56 | spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/web/VisitResource.java::VisitResource.create | owners/*/pets/{petId}/visits |  |  |
|  | org.springframework.samples.petclinic.visits:spring-petclinic-visits-service | GET | /owners/*/pets/{petId}/visits |  |  | spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/web/VisitResource.java:67 | spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/web/VisitResource.java::VisitResource.read | owners/*/pets/{petId}/visits |  |  |
|  | org.springframework.samples.petclinic.visits:spring-petclinic-visits-service | GET | /pets/visits |  |  | spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/web/VisitResource.java:72 | spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/web/VisitResource.java::VisitResource.read | pets/visits |  | petId, a list |
|  | org.springframework.samples.petclinic.genai:spring-petclinic-genai-service | POST | /chatclient |  |  | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicChatClient.java:57 | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicChatClient.java::PetclinicChatClient.exchange |  | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicChatClient.java:20 |  |

### page

| kind | module | template | title | rendered_by | route | scripts | shell | at | also |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| host page of the Vue application | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | spring-petclinic-api-gateway/src/main/resources/static/index.html | PetClinic :: a Spring Framework demonstration | spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/ApiGatewayApplication.java::ApiGatewayApplication.routerFunction | /** | spring-petclinic-api-gateway/src/main/resources/static/scripts/main.js | spring-petclinic-api-gateway/src/main/resources/static/scripts/RootApp.js, spring-petclinic-api-gateway/src/main/resources/static/scripts/components/AppNavigation.js, spring-petclinic-api-gateway/src/main/resources/static/scripts/components/ChatBox.js, spring-petclinic-api-gateway/src/main/resources/static/scripts/components/AppFooter.js |  |  |
|  | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/WelcomePage.js | Welcome to Petclinic | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/WelcomePage.js::WelcomePage | / |  |  | spring-petclinic-api-gateway/src/main/resources/static/scripts/router.js:15 | /welcome and every unknown path redirect here (router.js:18, router.js:45) |
|  | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/VetsPage.js | Veterinarians | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/VetsPage.js::VetsPage | /vets |  |  | spring-petclinic-api-gateway/src/main/resources/static/scripts/router.js:21 |  |
|  | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnersPage.js | Owners | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnersPage.js::OwnersPage | /owners |  |  | spring-petclinic-api-gateway/src/main/resources/static/scripts/router.js:24 |  |
|  | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerFormPage.js | Owner | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerFormPage.js::OwnerFormPage | /owners/new |  |  | spring-petclinic-api-gateway/src/main/resources/static/scripts/router.js:27 |  |
|  | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerDetailsPage.js | Owner Information | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerDetailsPage.js::OwnerDetailsPage | /owners/details/:ownerId |  |  | spring-petclinic-api-gateway/src/main/resources/static/scripts/router.js:30 |  |
|  | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerFormPage.js | Owner | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerFormPage.js::OwnerFormPage | /owners/:ownerId/edit |  |  | spring-petclinic-api-gateway/src/main/resources/static/scripts/router.js:33 |  |
|  | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/PetFormPage.js | Pet | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/PetFormPage.js::PetFormPage | /owners/:ownerId/new-pet |  |  | spring-petclinic-api-gateway/src/main/resources/static/scripts/router.js:36 |  |
|  | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/PetFormPage.js | Pet | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/PetFormPage.js::PetFormPage | /owners/:ownerId/pets/:petId |  |  | spring-petclinic-api-gateway/src/main/resources/static/scripts/router.js:39 |  |
|  | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/VisitsPage.js | Visits | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/VisitsPage.js::VisitsPage | /owners/:ownerId/pets/:petId/visits |  |  | spring-petclinic-api-gateway/src/main/resources/static/scripts/router.js:42 |  |
| static help page served by Spring Boot from classpath:/static | org.springframework.samples.petclinic.config:spring-petclinic-config-server | spring-petclinic-config-server/src/main/resources/static/index.html | Spring Cloud Config Server |  | / |  |  |  |  |
| Grafana dashboard, provisioned into the grafana-server image | org.springframework.samples:spring-petclinic-microservices | docker/grafana/dashboards/grafana-petclinic-dashboard.json | Spring Petclinic Metrics |  | /d/69JXeR0iw/spring-petclinic-metrics |  |  | docker/grafana/dashboards/grafana-petclinic-dashboard.json:769 |  |

### action

| label | in | at | does | handler | form |
| --- | --- | --- | --- | --- | --- |
| brand logo | spring-petclinic-api-gateway/src/main/resources/static/scripts/components/AppNavigation.js | spring-petclinic-api-gateway/src/main/resources/static/scripts/components/AppNavigation.js:5 | client route / |  |  |
| Toggle navigation | spring-petclinic-api-gateway/src/main/resources/static/scripts/components/AppNavigation.js | spring-petclinic-api-gateway/src/main/resources/static/scripts/components/AppNavigation.js:6 | Bootstrap collapse of #main-navbar, no code of the project |  |  |
| Home | spring-petclinic-api-gateway/src/main/resources/static/scripts/components/AppNavigation.js | spring-petclinic-api-gateway/src/main/resources/static/scripts/components/AppNavigation.js:11 | client route / |  |  |
| Find owners | spring-petclinic-api-gateway/src/main/resources/static/scripts/components/AppNavigation.js | spring-petclinic-api-gateway/src/main/resources/static/scripts/components/AppNavigation.js:12 | client route /owners |  |  |
| Register owner | spring-petclinic-api-gateway/src/main/resources/static/scripts/components/AppNavigation.js | spring-petclinic-api-gateway/src/main/resources/static/scripts/components/AppNavigation.js:13 | client route /owners/new |  |  |
| Veterinarians | spring-petclinic-api-gateway/src/main/resources/static/scripts/components/AppNavigation.js | spring-petclinic-api-gateway/src/main/resources/static/scripts/components/AppNavigation.js:14 | client route /vets |  |  |
| Close (error banner) | spring-petclinic-api-gateway/src/main/resources/static/scripts/RootApp.js | spring-petclinic-api-gateway/src/main/resources/static/scripts/RootApp.js:16 | clears the shared error state | spring-petclinic-api-gateway/src/main/resources/static/scripts/state/errors.js::clearError |  |
| Chat with Us! | spring-petclinic-api-gateway/src/main/resources/static/scripts/components/ChatBox.js | spring-petclinic-api-gateway/src/main/resources/static/scripts/components/ChatBox.js:92 | minimizes or opens the chat box |  |  |
| Send | spring-petclinic-api-gateway/src/main/resources/static/scripts/components/ChatBox.js | spring-petclinic-api-gateway/src/main/resources/static/scripts/components/ChatBox.js:100 | POST /api/genai/chatclient with the message as a JSON string | spring-petclinic-api-gateway/src/main/resources/static/scripts/components/ChatBox.js:32 | spring-petclinic-api-gateway/src/main/resources/static/scripts/components/ChatBox.js:97 |
| Type a message... | spring-petclinic-api-gateway/src/main/resources/static/scripts/components/ChatBox.js | spring-petclinic-api-gateway/src/main/resources/static/scripts/components/ChatBox.js:99 | binds the message and clears the shared error state on input | spring-petclinic-api-gateway/src/main/resources/static/scripts/state/errors.js::clearError |  |
| Last name | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnersPage.js | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnersPage.js:39 | filters the loaded owners in the browser, on every field of each owner | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnersPage.js:14 |  |
| owner name | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnersPage.js | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnersPage.js:55 | client route /owners/details/:ownerId |  |  |
| Edit Owner | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerDetailsPage.js | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerDetailsPage.js:41 | client route /owners/:ownerId/edit |  |  |
| Add New Pet | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerDetailsPage.js | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerDetailsPage.js:46 | client route /owners/:ownerId/new-pet |  |  |
| pet name | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerDetailsPage.js | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerDetailsPage.js:61 | client route /owners/:ownerId/pets/:petId |  |  |
| Edit Pet | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerDetailsPage.js | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerDetailsPage.js:83 | client route /owners/:ownerId/pets/:petId |  |  |
| Add Visit | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerDetailsPage.js | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerDetailsPage.js:88 | client route /owners/:ownerId/pets/:petId/visits |  |  |
| Submit / Update Owner | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerFormPage.js | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerFormPage.js:99 | POST /api/customer/owners then client route /owners; with an owner id PUT /api/customer/owners/{ownerId} then client route /owners/details/:ownerId | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerFormPage.js:29 | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerFormPage.js:77 |
| Submit / Update Pet | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/PetFormPage.js | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/PetFormPage.js:116 | POST /api/customer/owners/{ownerId}/pets, or with a pet id PUT /api/customer/owners/{ownerId}/pets/{petId}; then client route /owners/details/:ownerId | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/PetFormPage.js:42 | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/PetFormPage.js:86 |
| Add New Visit | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/VisitsPage.js | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/VisitsPage.js:78 | POST /api/visit/owners/{ownerId}/pets/{petId}/visits then client route /owners/details/:ownerId | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/VisitsPage.js:27 | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/VisitsPage.js:68 |
| Common microservices configuration | spring-petclinic-config-server/src/main/resources/static/index.html | spring-petclinic-config-server/src/main/resources/static/index.html:8 | GET /application-default.yml, a route of Spring Cloud Config Server |  |  |
| Configuration of the vets service deployed on a Docker container | spring-petclinic-config-server/src/main/resources/static/index.html | spring-petclinic-config-server/src/main/resources/static/index.html:9 | GET http://localhost:8888/vets-service-docker.yml, a route of Spring Cloud Config Server |  |  |

### main

| module | symbol | how |
| --- | --- | --- |
| org.springframework.samples.petclinic.admin:spring-petclinic-admin-server | spring-petclinic-admin-server/src/main/java/org/springframework/samples/petclinic/admin/SpringBootAdminApplication.java::SpringBootAdminApplication.main | SpringApplication.run, @EnableAdminServer |
| org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/ApiGatewayApplication.java::ApiGatewayApplication.main | SpringApplication.run |
| org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | spring-petclinic-api-gateway/src/main/resources/static/scripts/main.js | ES module loaded by index.html line 31: createApp(RootApp), global components, router, mount on #app |
| org.springframework.samples.petclinic.config:spring-petclinic-config-server | spring-petclinic-config-server/src/main/java/org/springframework/samples/petclinic/config/ConfigServerApplication.java::ConfigServerApplication.main | SpringApplication.run, @EnableConfigServer |
| org.springframework.samples.petclinic.client:spring-petclinic-customers-service | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/CustomersServiceApplication.java::CustomersServiceApplication.main | SpringApplication.run |
| org.springframework.samples.petclinic.discovery:spring-petclinic-discovery-server | spring-petclinic-discovery-server/src/main/java/org/springframework/samples/petclinic/discovery/DiscoveryServerApplication.java::DiscoveryServerApplication.main | SpringApplication.run, @EnableEurekaServer |
| org.springframework.samples.petclinic.genai:spring-petclinic-genai-service | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/GenAIServiceApplication.java::GenAIServiceApplication.main | SpringApplication.run |
| org.springframework.samples.petclinic.vets:spring-petclinic-vets-service | spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/VetsServiceApplication.java::VetsServiceApplication.main | SpringApplication.run |
| org.springframework.samples.petclinic.visits:spring-petclinic-visits-service | spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/VisitsServiceApplication.java::VisitsServiceApplication.main | SpringApplication.run |

### scheduled

| module | what | at | every | runs_in |
| --- | --- | --- | --- | --- |
| org.springframework.samples:spring-petclinic-microservices | Prometheus scrape of /actuator/prometheus on api-gateway, customers-service, visits-service and vets-service | docker/prometheus/prometheus.yml:3 | 15 seconds | Prometheus |
| org.springframework.samples:spring-petclinic-microservices | Triage pull requests, job close-stale-incomplete: closes the pull requests labelled needs-information and idle for seven days | .github/workflows/check-pr-template.yml:7 | daily at 08:00 UTC | GitHub Actions |

### event

| module | what | symbol | at | runs_in |
| --- | --- | --- | --- | --- |
| org.springframework.samples.petclinic.genai:spring-petclinic-genai-service | ApplicationStartedEvent: load the vets into the vector store | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/VectorStoreController.java::VectorStoreController.loadVetDataToVectorStoreOnStartup | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/VectorStoreController.java:49 |  |
|  | Java CI with Maven, on a push or a pull request to main |  | .github/workflows/maven-build.yml:7 | GitHub Actions |
|  | Triage pull requests, job triage-pr, on a pull request opened, reopened or edited (pull_request_target) |  | .github/workflows/check-pr-template.yml:4 | GitHub Actions |

### hook

| module | symbol | at | runs |
| --- | --- | --- | --- |
| org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | spring-petclinic-api-gateway/src/main/resources/static/scripts/state/errors.js::clearError | spring-petclinic-api-gateway/src/main/resources/static/scripts/router.js:50 | router.afterEach: after every client navigation |
| org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | spring-petclinic-api-gateway/src/main/resources/static/scripts/utils/useRequest.js::useRequest | spring-petclinic-api-gateway/src/main/resources/static/scripts/utils/useRequest.js:35 | onMounted of each page that loads data; aborts the request on unmount |
| org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | spring-petclinic-api-gateway/src/main/resources/static/scripts/components/ChatBox.js::ChatBox | spring-petclinic-api-gateway/src/main/resources/static/scripts/components/ChatBox.js:62 | onMounted: reads the saved conversation; watch at line 76 saves it on every change |

### tool

| name | module | symbol | at | does |
| --- | --- | --- | --- | --- |
| listOwners | org.springframework.samples.petclinic.genai:spring-petclinic-genai-service | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicTools.java::PetclinicTools.listOwners | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicTools.java:38 | GET /owners of customers-service |
| addOwnerToPetclinic | org.springframework.samples.petclinic.genai:spring-petclinic-genai-service | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicTools.java::PetclinicTools.addOwnerToPetclinic | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicTools.java:44 | POST /owners of customers-service |
| listVets | org.springframework.samples.petclinic.genai:spring-petclinic-genai-service | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicTools.java::PetclinicTools.listVets | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicTools.java:53 | similarity search in the vector store, no call to vets-service |
| addPetToOwner | org.springframework.samples.petclinic.genai:spring-petclinic-genai-service | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicTools.java::PetclinicTools.addPetToOwner | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicTools.java:64 | POST /owners/{ownerId}/pets of customers-service |

### test

| kind | module | at | runner | tests |
| --- | --- | --- | --- | --- |
|  | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | spring-petclinic-api-gateway/src/test/java/org/springframework/samples/petclinic/api/ApiGatewayApplicationRouterTest.java:7 | junit | 4 |
| @SpringBootTest, profile test | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | spring-petclinic-api-gateway/src/test/java/org/springframework/samples/petclinic/api/ApiGatewayApplicationTests.java:9 | junit | 1 |
| MockWebServer | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | spring-petclinic-api-gateway/src/test/java/org/springframework/samples/petclinic/api/application/VisitsServiceClientIntegrationTest.java:18 | junit | 1 |
| @WebFluxTest | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | spring-petclinic-api-gateway/src/test/java/org/springframework/samples/petclinic/api/boundary/web/ApiGatewayControllerTest.java:26 | junit | 2 |
|  | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | spring-petclinic-api-gateway/src/test/java/org/springframework/samples/petclinic/api/boundary/web/FallbackControllerTest.java:7 | junit | 1 |
| load test plan against the gateway, not run by the Maven build | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | spring-petclinic-api-gateway/src/test/jmeter/petclinic_test_plan.jmx:4 | jmeter |  |
| @SpringBootTest | org.springframework.samples.petclinic.config:spring-petclinic-config-server | spring-petclinic-config-server/src/test/java/org/springframework/samples/petclinic/config/PetclinicConfigServerApplicationTests.java:22 | junit | 1 |
| @WebMvcTest, profile test | org.springframework.samples.petclinic.client:spring-petclinic-customers-service | spring-petclinic-customers-service/src/test/java/org/springframework/samples/petclinic/customers/web/PetResourceTest.java:36 | junit | 7 |
| @SpringBootTest | org.springframework.samples.petclinic.discovery:spring-petclinic-discovery-server | spring-petclinic-discovery-server/src/test/java/org/springframework/samples/petclinic/discovery/DiscoveryServerApplicationTests.java:22 | junit | 1 |
| @WebMvcTest, profile test | org.springframework.samples.petclinic.vets:spring-petclinic-vets-service | spring-petclinic-vets-service/src/test/java/org/springframework/samples/petclinic/vets/web/VetResourceTest.java:40 | junit | 1 |
| @WebMvcTest, profile test | org.springframework.samples.petclinic.visits:spring-petclinic-visits-service | spring-petclinic-visits-service/src/test/java/org/springframework/samples/petclinic/visits/web/VisitResourceTest.java:21 | junit | 1 |

## 10. Routes and their callers

| kind | module | method | path | from | caller | handler | address | gateway | resolves_to | sent_at | built_at | when | handler_at | note | called_from | also_at | provided_by |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | org.springframework.samples.petclinic.client:spring-petclinic-customers-service | GET | /owners | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnersPage.js:12 | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java::OwnerResource.findAll | /api/customer/owners | `{"path": "/api/customer/**", "at": "spring-petclinic-api-gateway/src/main/resources/application.yml:36", "strip_prefix": 2}` | lb://customers-service | spring-petclinic-api-gateway/src/main/resources/static/scripts/api/client.js:69 |  |  |  |  |  |  |  |
|  | org.springframework.samples.petclinic.client:spring-petclinic-customers-service | GET | /owners/{ownerId} | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerFormPage.js:23 | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java::OwnerResource.findOwner | /api/customer/owners/${ownerId} | `{"path": "/api/customer/**", "at": "spring-petclinic-api-gateway/src/main/resources/application.yml:36", "strip_prefix": 2}` | lb://customers-service | spring-petclinic-api-gateway/src/main/resources/static/scripts/api/client.js:69 |  |  |  |  |  |  |  |
|  | org.springframework.samples.petclinic.client:spring-petclinic-customers-service | PUT | /owners/{ownerId} | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerFormPage.js:46 | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java::OwnerResource.updateOwner | /api/customer/owners/${ownerId} | `{"path": "/api/customer/**", "at": "spring-petclinic-api-gateway/src/main/resources/application.yml:36", "strip_prefix": 2}` | lb://customers-service | spring-petclinic-api-gateway/src/main/resources/static/scripts/api/client.js:69 |  |  |  |  |  |  |  |
|  | org.springframework.samples.petclinic.client:spring-petclinic-customers-service | POST | /owners | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerFormPage.js:49 | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java::OwnerResource.createOwner | /api/customer/owners | `{"path": "/api/customer/**", "at": "spring-petclinic-api-gateway/src/main/resources/application.yml:36", "strip_prefix": 2}` | lb://customers-service | spring-petclinic-api-gateway/src/main/resources/static/scripts/api/client.js:69 |  |  |  |  |  |  |  |
|  | org.springframework.samples.petclinic.client:spring-petclinic-customers-service | GET | /petTypes | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/PetFormPage.js:24 | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java::PetResource.getPetTypes | /api/customer/petTypes | `{"path": "/api/customer/**", "at": "spring-petclinic-api-gateway/src/main/resources/application.yml:36", "strip_prefix": 2}` | lb://customers-service | spring-petclinic-api-gateway/src/main/resources/static/scripts/api/client.js:69 |  |  |  |  |  |  |  |
|  | org.springframework.samples.petclinic.client:spring-petclinic-customers-service | GET | /owners/*/pets/{petId} | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/PetFormPage.js:27 | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java::PetResource.findPet | /api/customer/owners/${ownerId}/pets/${petId} | `{"path": "/api/customer/**", "at": "spring-petclinic-api-gateway/src/main/resources/application.yml:36", "strip_prefix": 2}` | lb://customers-service | spring-petclinic-api-gateway/src/main/resources/static/scripts/api/client.js:69 |  |  |  |  |  |  |  |
|  | org.springframework.samples.petclinic.client:spring-petclinic-customers-service | GET | /owners/{ownerId} | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/PetFormPage.js:35 | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java::OwnerResource.findOwner | /api/customer/owners/${ownerId} | `{"path": "/api/customer/**", "at": "spring-petclinic-api-gateway/src/main/resources/application.yml:36", "strip_prefix": 2}` | lb://customers-service | spring-petclinic-api-gateway/src/main/resources/static/scripts/api/client.js:69 |  |  |  |  |  |  |  |
|  | org.springframework.samples.petclinic.client:spring-petclinic-customers-service | POST | /owners/{ownerId}/pets | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/PetFormPage.js:58 | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java::PetResource.processCreationForm | /api/customer/owners/${ownerId}/pets | `{"path": "/api/customer/**", "at": "spring-petclinic-api-gateway/src/main/resources/application.yml:36", "strip_prefix": 2}` | lb://customers-service | spring-petclinic-api-gateway/src/main/resources/static/scripts/api/client.js:69 | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/PetFormPage.js:53 | no pet id in the client route |  |  |  |  |  |
|  | org.springframework.samples.petclinic.client:spring-petclinic-customers-service | PUT | /owners/*/pets/{petId} | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/PetFormPage.js:58 | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java::PetResource.processUpdateForm | /api/customer/owners/${ownerId}/pets/${petId} | `{"path": "/api/customer/**", "at": "spring-petclinic-api-gateway/src/main/resources/application.yml:36", "strip_prefix": 2}` | lb://customers-service | spring-petclinic-api-gateway/src/main/resources/static/scripts/api/client.js:69 | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/PetFormPage.js:53 | a pet id in the client route |  |  |  |  |  |
|  | org.springframework.samples.petclinic.vets:spring-petclinic-vets-service | GET | /vets | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/VetsPage.js:10 | spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/web/VetResource.java::VetResource.showResourcesVetList | /api/vet/vets | `{"path": "/api/vet/**", "at": "spring-petclinic-api-gateway/src/main/resources/application.yml:24", "strip_prefix": 2}` | lb://vets-service | spring-petclinic-api-gateway/src/main/resources/static/scripts/api/client.js:69 |  |  |  |  |  |  |  |
|  | org.springframework.samples.petclinic.visits:spring-petclinic-visits-service | GET | /owners/*/pets/{petId}/visits | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/VisitsPage.js:23 | spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/web/VisitResource.java::VisitResource.read | /api/visit/owners/${ownerId}/pets/${petId}/visits | `{"path": "/api/visit/**", "at": "spring-petclinic-api-gateway/src/main/resources/application.yml:30", "strip_prefix": 2}` | lb://visits-service | spring-petclinic-api-gateway/src/main/resources/static/scripts/api/client.js:69 | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/VisitsPage.js:21 |  | spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/web/VisitResource.java:68 |  |  |  |  |
|  | org.springframework.samples.petclinic.visits:spring-petclinic-visits-service | POST | /owners/*/pets/{petId}/visits | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/VisitsPage.js:35 | spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/web/VisitResource.java::VisitResource.create | /api/visit/owners/${ownerId}/pets/${petId}/visits | `{"path": "/api/visit/**", "at": "spring-petclinic-api-gateway/src/main/resources/application.yml:30", "strip_prefix": 2}` | lb://visits-service | spring-petclinic-api-gateway/src/main/resources/static/scripts/api/client.js:69 | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/VisitsPage.js:21 |  |  |  |  |  |  |
|  | org.springframework.samples.petclinic.genai:spring-petclinic-genai-service | POST | /chatclient | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | spring-petclinic-api-gateway/src/main/resources/static/scripts/components/ChatBox.js:47 | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicChatClient.java::PetclinicChatClient.exchange | /api/genai/chatclient | `{"path": "/api/genai/**", "at": "spring-petclinic-api-gateway/src/main/resources/application.yml:42", "strip_prefix": 2}` | lb://genai-service | spring-petclinic-api-gateway/src/main/resources/static/scripts/api/client.js:69 |  |  |  |  |  |  |  |
|  | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | GET | /api/gateway/owners/{ownerId} | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerDetailsPage.js:13 | spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/boundary/web/ApiGatewayController.java::ApiGatewayController.getOwnerDetails | /api/gateway/owners/${route.params.ownerId} |  |  | spring-petclinic-api-gateway/src/main/resources/static/scripts/api/client.js:69 |  |  |  | the gateway's own controller, no gateway route and no prefix stripped |  |  |  |
|  | org.springframework.samples.petclinic.client:spring-petclinic-customers-service | GET | /owners/{ownerId} | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/application/CustomersServiceClient.java:37 | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java::OwnerResource.findOwner | http://customers-service/owners/{ownerId} |  | customers-service through the load-balanced WebClient |  |  |  |  |  | spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/boundary/web/ApiGatewayController.java:56 |  |  |
|  | org.springframework.samples.petclinic.visits:spring-petclinic-visits-service | GET | /pets/visits | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/application/VisitsServiceClient.java:45 | spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/web/VisitResource.java::VisitResource.read | http://visits-service/pets/visits?petId={petId} |  | visits-service through the load-balanced WebClient |  | spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/application/VisitsServiceClient.java:34 |  | spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/web/VisitResource.java:73 |  | spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/boundary/web/ApiGatewayController.java:58 |  |  |
|  | org.springframework.samples.petclinic.client:spring-petclinic-customers-service | GET | /owners | org.springframework.samples.petclinic.genai:spring-petclinic-genai-service | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/AIDataProvider.java:45 | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java::OwnerResource.findAll | getCustomerServiceUri() + /owners |  | the first instance of customers-service from DiscoveryClient |  | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/AIDataProvider.java:90 |  |  |  |  |  |  |
|  | org.springframework.samples.petclinic.client:spring-petclinic-customers-service | POST | /owners/{ownerId}/pets | org.springframework.samples.petclinic.genai:spring-petclinic-genai-service | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/AIDataProvider.java:73 | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java::PetResource.processCreationForm | getCustomerServiceUri() + /owners/ + ownerId + /pets |  | the first instance of customers-service from DiscoveryClient |  | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/AIDataProvider.java:90 |  |  |  |  |  |  |
|  | org.springframework.samples.petclinic.client:spring-petclinic-customers-service | POST | /owners | org.springframework.samples.petclinic.genai:spring-petclinic-genai-service | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/AIDataProvider.java:82 | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java::OwnerResource.createOwner | getCustomerServiceUri() + /owners |  | the first instance of customers-service from DiscoveryClient |  | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/AIDataProvider.java:90 |  |  |  |  |  |  |
|  | org.springframework.samples.petclinic.vets:spring-petclinic-vets-service | GET | /vets | org.springframework.samples.petclinic.genai:spring-petclinic-genai-service | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/VectorStoreController.java:69 | spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/web/VetResource.java::VetResource.showResourcesVetList | http://vets-service/vets |  | vets-service through the load-balanced WebClient |  | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/VectorStoreController.java:66 | only when vectorstore.json is missing from the classpath: not reached at this commit |  |  |  |  |  |
|  | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | GET | /fallback | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | spring-petclinic-api-gateway/src/main/resources/application.yml:14 | spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/boundary/web/FallbackController.java::FallbackController.fallback | forward:/fallback |  |  |  |  |  |  | default CircuitBreaker filter of every gateway route; the forward keeps the method of the request, GET or POST |  |  |  |
|  | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | POST | /fallback | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | spring-petclinic-api-gateway/src/main/resources/application.yml:45 | spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/boundary/web/FallbackController.java::FallbackController.fallback | fallbackUri=/fallback |  |  |  |  |  |  | CircuitBreaker genaiCircuitBreaker of the genai route |  |  |  |
| load test plan | org.springframework.samples.petclinic.client:spring-petclinic-customers-service | GET | /owners |  | spring-petclinic-api-gateway/src/test/jmeter/petclinic_test_plan.jmx:96 | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java::OwnerResource.findAll | /api/customer/owners | `{"path": "/api/customer/**", "at": "spring-petclinic-api-gateway/src/main/resources/application.yml:36", "strip_prefix": 2}` |  |  |  |  |  |  |  |  |  |
| load test plan | org.springframework.samples.petclinic.client:spring-petclinic-customers-service | POST | /owners |  | spring-petclinic-api-gateway/src/test/jmeter/petclinic_test_plan.jmx:139 | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java::OwnerResource.createOwner | /api/customer/owners | `{"path": "/api/customer/**", "at": "spring-petclinic-api-gateway/src/main/resources/application.yml:36", "strip_prefix": 2}` |  |  |  |  |  |  |  |  |  |
| load test plan | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | GET | /api/gateway/owners/{ownerId} |  | spring-petclinic-api-gateway/src/test/jmeter/petclinic_test_plan.jmx:175 | spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/boundary/web/ApiGatewayController.java::ApiGatewayController.getOwnerDetails | /api/gateway/owners/${OWNER_ID} |  |  |  |  |  |  |  |  |  |  |
| load test plan | org.springframework.samples.petclinic.client:spring-petclinic-customers-service | PUT | /owners/{ownerId} |  | spring-petclinic-api-gateway/src/test/jmeter/petclinic_test_plan.jmx:219 | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java::OwnerResource.updateOwner | /api/customer/owners/${OWNER_ID} | `{"path": "/api/customer/**", "at": "spring-petclinic-api-gateway/src/main/resources/application.yml:36", "strip_prefix": 2}` |  |  |  |  |  |  |  |  |  |
| load test plan | org.springframework.samples.petclinic.client:spring-petclinic-customers-service | POST | /owners/{ownerId}/pets |  | spring-petclinic-api-gateway/src/test/jmeter/petclinic_test_plan.jmx:260 | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java::PetResource.processCreationForm | /api/customer/owners/${OWNER_ID}/pets | `{"path": "/api/customer/**", "at": "spring-petclinic-api-gateway/src/main/resources/application.yml:36", "strip_prefix": 2}` |  |  |  |  |  |  |  | spring-petclinic-api-gateway/src/test/jmeter/petclinic_test_plan.jmx:311 |  |
| load test plan | org.springframework.samples.petclinic.client:spring-petclinic-customers-service | PUT | /owners/*/pets/{petId} |  | spring-petclinic-api-gateway/src/test/jmeter/petclinic_test_plan.jmx:354 | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java::PetResource.processUpdateForm | /api/customer/owners/${OWNER_ID}/pets/${PET_ID} | `{"path": "/api/customer/**", "at": "spring-petclinic-api-gateway/src/main/resources/application.yml:36", "strip_prefix": 2}` |  |  |  |  |  |  |  |  |  |
| load test plan | org.springframework.samples.petclinic.visits:spring-petclinic-visits-service | POST | /owners/*/pets/{petId}/visits |  | spring-petclinic-api-gateway/src/test/jmeter/petclinic_test_plan.jmx:394 | spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/web/VisitResource.java::VisitResource.create | /api/visit/owners/${OWNER_ID}/pets/${PET_ID}/visits | `{"path": "/api/visit/**", "at": "spring-petclinic-api-gateway/src/main/resources/application.yml:30", "strip_prefix": 2}` |  |  |  |  |  |  |  | spring-petclinic-api-gateway/src/test/jmeter/petclinic_test_plan.jmx:438 |  |
| load test plan | org.springframework.samples.petclinic.vets:spring-petclinic-vets-service | GET | /vets |  | spring-petclinic-api-gateway/src/test/jmeter/petclinic_test_plan.jmx:469 | spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/web/VetResource.java::VetResource.showResourcesVetList | /api/vet/vets | `{"path": "/api/vet/**", "at": "spring-petclinic-api-gateway/src/main/resources/application.yml:24", "strip_prefix": 2}` |  |  |  |  |  |  |  |  |  |
| test, MockMvc | org.springframework.samples.petclinic.client:spring-petclinic-customers-service | GET | /owners/*/pets/{petId} |  | spring-petclinic-customers-service/src/test/java/org/springframework/samples/petclinic/customers/web/PetResourceTest.java:55 | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java::PetResource.findPet | /owners/2/pets/2 |  |  |  |  |  |  |  |  | spring-petclinic-customers-service/src/test/java/org/springframework/samples/petclinic/customers/web/PetResourceTest.java:67 |  |
| test, MockMvc | org.springframework.samples.petclinic.client:spring-petclinic-customers-service | PUT | /owners/*/pets/{petId} |  | spring-petclinic-customers-service/src/test/java/org/springframework/samples/petclinic/customers/web/PetResourceTest.java:78 | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java::PetResource.processUpdateForm | /owners/2/pets/2 |  |  |  |  |  |  |  |  | spring-petclinic-customers-service/src/test/java/org/springframework/samples/petclinic/customers/web/PetResourceTest.java:103, spring-petclinic-customers-service/src/test/java/org/springframework/samples/petclinic/customers/web/PetResourceTest.java:120 |  |
| test, MockMvc | org.springframework.samples.petclinic.client:spring-petclinic-customers-service | POST | /owners/{ownerId}/pets |  | spring-petclinic-customers-service/src/test/java/org/springframework/samples/petclinic/customers/web/PetResourceTest.java:91 | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java::PetResource.processCreationForm | /owners/2/pets |  |  |  |  |  |  |  |  | spring-petclinic-customers-service/src/test/java/org/springframework/samples/petclinic/customers/web/PetResourceTest.java:138 |  |
| test, MockMvc | org.springframework.samples.petclinic.vets:spring-petclinic-vets-service | GET | /vets |  | spring-petclinic-vets-service/src/test/java/org/springframework/samples/petclinic/vets/web/VetResourceTest.java:56 | spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/web/VetResource.java::VetResource.showResourcesVetList | /vets |  |  |  |  |  |  |  |  |  |  |
| test, MockMvc | org.springframework.samples.petclinic.visits:spring-petclinic-visits-service | GET | /pets/visits |  | spring-petclinic-visits-service/src/test/java/org/springframework/samples/petclinic/visits/web/VisitResourceTest.java:49 | spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/web/VisitResource.java::VisitResource.read | /pets/visits?petId=111,222 |  |  |  |  |  | spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/web/VisitResource.java:73 |  |  |  |  |
| test, WebTestClient | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | GET | /api/gateway/owners/{ownerId} |  | spring-petclinic-api-gateway/src/test/java/org/springframework/samples/petclinic/api/boundary/web/ApiGatewayControllerTest.java:59 | spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/boundary/web/ApiGatewayController.java::ApiGatewayController.getOwnerDetails | /api/gateway/owners/1 |  |  |  |  |  |  |  |  | spring-petclinic-api-gateway/src/test/java/org/springframework/samples/petclinic/api/boundary/web/ApiGatewayControllerTest.java:89 |  |
| test, WebTestClient | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | GET | /fallback |  | spring-petclinic-api-gateway/src/test/java/org/springframework/samples/petclinic/api/boundary/web/FallbackControllerTest.java:14 | spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/boundary/web/FallbackController.java::FallbackController.fallback | /fallback |  |  |  |  |  |  |  |  |  |  |
| test, WebTestClient | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | GET | /** |  | spring-petclinic-api-gateway/src/test/java/org/springframework/samples/petclinic/api/ApiGatewayApplicationRouterTest.java:15 | spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/ApiGatewayApplication.java::ApiGatewayApplication.routerFunction | /owners/details/3 with Accept text/html |  |  |  |  |  |  |  |  |  |  |
| Prometheus scrape | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | GET | /actuator/prometheus |  | docker/prometheus/prometheus.yml:17 |  | api-gateway:8080/actuator/prometheus |  |  |  |  |  |  |  |  |  | Spring Boot Actuator with micrometer-registry-prometheus, a dependency: no handler in the project |
| Prometheus scrape | org.springframework.samples.petclinic.client:spring-petclinic-customers-service | GET | /actuator/prometheus |  | docker/prometheus/prometheus.yml:22 |  | customers-service:8081/actuator/prometheus |  |  |  |  |  |  |  |  |  | Spring Boot Actuator with micrometer-registry-prometheus, a dependency: no handler in the project |
| Prometheus scrape | org.springframework.samples.petclinic.visits:spring-petclinic-visits-service | GET | /actuator/prometheus |  | docker/prometheus/prometheus.yml:27 |  | visits-service:8082/actuator/prometheus |  |  |  |  |  |  |  |  |  | Spring Boot Actuator with micrometer-registry-prometheus, a dependency: no handler in the project |
| Prometheus scrape | org.springframework.samples.petclinic.vets:spring-petclinic-vets-service | GET | /actuator/prometheus |  | docker/prometheus/prometheus.yml:32 |  | vets-service:8083/actuator/prometheus |  |  |  |  |  |  |  |  |  | Spring Boot Actuator with micrometer-registry-prometheus, a dependency: no handler in the project |
| start script, health poll |  | GET | /actuator/health |  | scripts/run_all.sh:48 |  | http://localhost:${port}/actuator/health |  |  |  |  |  |  |  |  |  | Spring Boot Actuator, a dependency; called on the port of each of the eight applications |
| operations script |  | POST | /actuator/chaosmonkey/assaults |  | scripts/chaos/call_chaos.sh:39 |  | http://localhost:${PORT}/actuator/chaosmonkey/assaults |  |  |  |  |  |  |  |  |  | chaos-monkey-spring-boot, a dependency of customers-service, visits-service, vets-service and genai-service; the script reaches ports 8081, 8082 and 8083 |
| operations script |  | POST | /actuator/chaosmonkey/watchers |  | scripts/chaos/call_chaos.sh:42 |  | http://localhost:${PORT}/actuator/chaosmonkey/watchers |  |  |  |  |  |  |  |  |  | chaos-monkey-spring-boot, a dependency of customers-service, visits-service, vets-service and genai-service; the script reaches ports 8081, 8082 and 8083 |
| Compose healthcheck | org.springframework.samples.petclinic.config:spring-petclinic-config-server | HEAD | / |  | docker-compose.yml:10 |  | http://config-server:8888 |  |  |  |  |  |  |  |  |  | static index.html served by Spring Boot from classpath:/static |
| Compose healthcheck | org.springframework.samples.petclinic.discovery:spring-petclinic-discovery-server | GET | / |  | docker-compose.yml:25 |  | http://discovery-server:8761 |  |  |  |  |  |  |  |  |  | Eureka dashboard from spring-cloud-starter-netflix-eureka-server |

## 11. Calls to external services

| method | path | to | what | caller | started_at | inferred | bound_at | when |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  |  | openai | chat completion through the Spring AI ChatClient: system prompt, chat memory, the user's message and the four tool definitions; model and temperature from application.yml lines 28 and 29 | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicChatClient.java:65 | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicChatClient.java:62 |  |  |  |
|  |  | openai | embedding of the search query, made by SimpleVectorStore inside similaritySearch with the EmbeddingModel it was built with | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/AIDataProvider.java:66 |  | yes | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/AIBeanConfiguration.java:21 |  |
|  |  | openai | embeddings of one document per vet, made by SimpleVectorStore inside add | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/VectorStoreController.java:80 |  | yes |  | only when vectorstore.json is missing from the classpath: not reached at this commit |
|  |  | github | git clone and fetch of spring-petclinic-microservices-config, label main, by Spring Cloud Config Server; not with the profile native | spring-petclinic-config-server/src/main/resources/application.yml:7 |  |  |  |  |
|  |  | github | the same repository in the test context | spring-petclinic-config-server/src/test/resources/application.yml:6 |  |  |  |  |
| POST |  | github | issues.createLabel: the labels invalid and needs-information | .github/workflows/check-pr-template.yml:33 |  |  |  |  |
| GET |  | github | pulls.get: the pull request of the event | .github/workflows/check-pr-template.yml:48 |  |  |  |  |
| GET | /orgs/{org}/members/{username} | github | whether the author is a member of the organization | .github/workflows/check-pr-template.yml:74 |  |  |  |  |
| POST |  | github | issues.addLabels invalid, then issues.createComment (line 119) and pulls.update state closed (line 138), on a practice submission | .github/workflows/check-pr-template.yml:112 |  |  |  |  |
| POST |  | github | issues.addLabels needs-information and issues.createComment (line 179), on an incomplete template | .github/workflows/check-pr-template.yml:172 |  |  |  |  |
| DELETE |  | github | issues.removeLabel needs-information and issues.createComment (line 215), once the template is complete | .github/workflows/check-pr-template.yml:209 |  |  |  |  |
| GET |  | github | pulls.list of the open pull requests, in the daily job; then issues.createComment (line 257) and pulls.update state closed (line 276) | .github/workflows/check-pr-template.yml:238 |  |  |  |  |
|  |  | docker-hub | docker push of the eight images ${REPOSITORY_PREFIX}/spring-petclinic-*:${VERSION}, lines 2 to 9; another registry when the prefix names one | scripts/pushImages.sh:2 |  |  |  |  |
|  |  | docker-hub | pull of the images springcommunity/spring-petclinic-* (lines 3, 18, 36, 51, 66, 82, 102, 127) and openzipkin/zipkin (line 117), without a tag | docker-compose.yml:3 |  |  |  |  |
|  |  | docker-hub | base image eclipse-temurin:17; prom/prometheus and grafana/grafana in the two other Dockerfiles | docker/Dockerfile:1 |  |  |  |  |
|  |  | prometheus | Grafana's datasource: queries to http://prometheus-server:9090 | docker/grafana/provisioning/datasources/all.yml:10 |  |  |  |  |
|  |  | Maven Central | download of Apache Maven 3.9.8 by the wrapper | .mvn/wrapper/maven-wrapper.properties:17 |  |  |  |  |
|  |  | Spring Milestones repository | resolution of spring-ai-bom 2.0.0-M1 and its artifacts at build time | spring-petclinic-genai-service/pom.xml:156 |  |  |  |  |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads | through | note |
| --- | --- | --- | --- | --- | --- | --- | --- |
| customers-db/owners | table: HSQLDB in memory, or MySQL schema petclinic with the profile mysql | spring-petclinic-customers-service/src/main/resources/db/hsqldb/schema.sql:11, spring-petclinic-customers-service/src/main/resources/db/mysql/schema.sql:11, spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/model/Owner.java:38 | entità | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java::OwnerResource.createOwner, spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java::OwnerResource.updateOwner, spring-petclinic-customers-service/src/main/resources/db/hsqldb/data.sql, spring-petclinic-customers-service/src/main/resources/db/mysql/data.sql | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java::OwnerResource.findOwner, spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java::OwnerResource.findAll, spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java::OwnerResource.updateOwner, spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java::PetResource.processCreationForm, spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java::PetResource.processUpdateForm, spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java::PetResource.findPet | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/model/OwnerRepository.java, a JpaRepository with no method of its own |  |
| customers-db/pets | table: HSQLDB in memory, or MySQL schema petclinic with the profile mysql | spring-petclinic-customers-service/src/main/resources/db/hsqldb/schema.sql:21, spring-petclinic-customers-service/src/main/resources/db/mysql/schema.sql:21, spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/model/Pet.java:35 | entità | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java::PetResource.processCreationForm, spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java::PetResource.processUpdateForm, spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java::PetResource.save, spring-petclinic-customers-service/src/main/resources/db/hsqldb/data.sql, spring-petclinic-customers-service/src/main/resources/db/mysql/data.sql | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java::PetResource.findPet, spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java::PetResource.processUpdateForm, spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java::PetResource.findPetById, spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java::OwnerResource.findOwner, spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java::OwnerResource.findAll, spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java::OwnerResource.updateOwner |  | the owner routes read the pets with the owner: Owner.pets is fetched eagerly (Owner.java line 66) |
| customers-db/types | table: HSQLDB in memory, or MySQL schema petclinic with the profile mysql; only the seed data writes it | spring-petclinic-customers-service/src/main/resources/db/hsqldb/schema.sql:5, spring-petclinic-customers-service/src/main/resources/db/mysql/schema.sql:5, spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/model/PetType.java:26 | entità | spring-petclinic-customers-service/src/main/resources/db/hsqldb/data.sql, spring-petclinic-customers-service/src/main/resources/db/mysql/data.sql | spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java::PetResource.getPetTypes, spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java::PetResource.save, spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/PetResource.java::PetResource.findPet, spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java::OwnerResource.findOwner, spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/web/OwnerResource.java::OwnerResource.findAll, spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/model/PetRepository.java::PetRepository.findPetTypes, spring-petclinic-customers-service/src/main/java/org/springframework/samples/petclinic/customers/model/PetRepository.java::PetRepository.findPetTypeById |  |  |
| vets-db/vets | table: HSQLDB in memory, or MySQL schema petclinic with the profile mysql; only the seed data writes it | spring-petclinic-vets-service/src/main/resources/db/hsqldb/schema.sql:5, spring-petclinic-vets-service/src/main/resources/db/mysql/schema.sql:5, spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/model/Vet.java:37 | entità | spring-petclinic-vets-service/src/main/resources/db/hsqldb/data.sql, spring-petclinic-vets-service/src/main/resources/db/mysql/data.sql | spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/web/VetResource.java::VetResource.showResourcesVetList |  |  |
| vets-db/specialties | table: HSQLDB in memory, or MySQL schema petclinic with the profile mysql; only the seed data writes it | spring-petclinic-vets-service/src/main/resources/db/hsqldb/schema.sql:12, spring-petclinic-vets-service/src/main/resources/db/mysql/schema.sql:12, spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/model/Specialty.java:28 | entità | spring-petclinic-vets-service/src/main/resources/db/hsqldb/data.sql, spring-petclinic-vets-service/src/main/resources/db/mysql/data.sql | spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/web/VetResource.java::VetResource.showResourcesVetList |  |  |
| vets-db/vet_specialties | join table of Vet.specialties, fetched eagerly; only the seed data writes it | spring-petclinic-vets-service/src/main/resources/db/hsqldb/schema.sql:18, spring-petclinic-vets-service/src/main/resources/db/mysql/schema.sql:18, spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/model/Vet.java:53 | entità | spring-petclinic-vets-service/src/main/resources/db/hsqldb/data.sql, spring-petclinic-vets-service/src/main/resources/db/mysql/data.sql | spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/web/VetResource.java::VetResource.showResourcesVetList |  |  |
| visits-db/visits | table: HSQLDB in memory, or MySQL schema petclinic with the profile mysql, where pet_id references pets of customers-service | spring-petclinic-visits-service/src/main/resources/db/hsqldb/schema.sql:3, spring-petclinic-visits-service/src/main/resources/db/mysql/schema.sql:5, spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/model/Visit.java:32 | entità | spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/web/VisitResource.java::VisitResource.create, spring-petclinic-visits-service/src/main/resources/db/hsqldb/data.sql, spring-petclinic-visits-service/src/main/resources/db/mysql/data.sql | spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/web/VisitResource.java::VisitResource.read, spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/model/VisitRepository.java::VisitRepository.findByPetId, spring-petclinic-visits-service/src/main/java/org/springframework/samples/petclinic/visits/model/VisitRepository.java::VisitRepository.findByPetIdIn |  |  |
| vets cache/vets | Spring cache named vets, enabled only with the profile production; provider, time to live and size come from the classpath (cache-api, caffeine) and from vets.cache.* in the configuration repository | spring-petclinic-vets-service/src/main/resources/application.yml:7, spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/system/CacheConfig.java:27, spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/system/VetsProperties.java:25 | altro | spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/web/VetResource.java::VetResource.showResourcesVetList | spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/web/VetResource.java::VetResource.showResourcesVetList |  |  |
| genai vector store/vet documents | in-memory SimpleVectorStore of Spring AI, loaded at start from the classpath file vectorstore.json (one document and one embedding per vet) | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/AIBeanConfiguration.java:20, spring-petclinic-genai-service/src/main/resources/vectorstore.json | database | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/VectorStoreController.java::VectorStoreController.loadVetDataToVectorStoreOnStartup | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/AIDataProvider.java::AIDataProvider.getVets |  |  |
| genai chat memory/conversation | the ChatMemory bean of Spring AI's auto-configuration, injected into the constructor; the project sets no conversation id, and the type and size of the memory are not written in it (a comment at line 47 says up to 10 previous messages) | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicChatClient.java:48 | altro | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicChatClient.java::PetclinicChatClient.exchange | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/PetclinicChatClient.java::PetclinicChatClient.exchange |  |  |
| genai temp file/vectorstore*.json | temporary file with the computed vector store, written only when vectorstore.json is missing from the classpath: not reached at this commit | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/VectorStoreController.java:85 | filesystem | spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/VectorStoreController.java::VectorStoreController.loadVetDataToVectorStoreOnStartup |  |  |  |
| browser localStorage/petclinic.chat.messages | localStorage key: the chat messages as a JSON list of author and content | spring-petclinic-api-gateway/src/main/resources/static/scripts/components/ChatBox.js:14 | entità | spring-petclinic-api-gateway/src/main/resources/static/scripts/components/ChatBox.js:21, spring-petclinic-api-gateway/src/main/resources/static/scripts/components/ChatBox.js:71 | spring-petclinic-api-gateway/src/main/resources/static/scripts/components/ChatBox.js:64 |  |  |
| front end state/errorState | module-level Vue reactive object: the message and details of the last failed request, shown by the root component | spring-petclinic-api-gateway/src/main/resources/static/scripts/state/errors.js:5 | entità | spring-petclinic-api-gateway/src/main/resources/static/scripts/state/errors.js::clearError, spring-petclinic-api-gateway/src/main/resources/static/scripts/state/errors.js::reportError | spring-petclinic-api-gateway/src/main/resources/static/scripts/RootApp.js:15 | `{"writes": ["spring-petclinic-api-gateway/src/main/resources/static/scripts/router.js:50", "spring-petclinic-api-gateway/src/main/resources/static/scripts/components/ChatBox.js:53", "spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/OwnerFormPage.js:55", "spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/PetFormPage.js:63", "spring-petclinic-api-gateway/src/main/resources/static/scripts/pages/VisitsPage.js:46"]}` |  |
| local run files/target | target/<name>.log and target/<name>.pid of each application the start script launches | scripts/run_all.sh:39, scripts/run_all.sh:40 | filesystem | scripts/run_all.sh:39, scripts/run_all.sh:40 | scripts/run_all.sh:49, scripts/run_all.sh:51 |  |  |

## 13. Configuration

| kind | declared_in | key | reads | value |
| --- | --- | --- | --- | --- |
| environment or system property; nothing in the project sets it, the default is http://localhost:8888/ |  | CONFIG_SERVER_URL | spring-petclinic-admin-server/src/main/resources/application.yml:5, spring-petclinic-api-gateway/src/main/resources/application.yml:5, spring-petclinic-customers-service/src/main/resources/application.yml:5, spring-petclinic-discovery-server/src/main/resources/application.yml:5, spring-petclinic-genai-service/src/main/resources/application.yml:9, spring-petclinic-vets-service/src/main/resources/application.yml:5, spring-petclinic-visits-service/src/main/resources/application.yml:5 |  |
| environment of every image | docker/Dockerfile:14 | SPRING_PROFILES_ACTIVE | spring-petclinic-admin-server/src/main/resources/application.yml:12, spring-petclinic-api-gateway/src/main/resources/application.yml:52, spring-petclinic-customers-service/src/main/resources/application.yml:12, spring-petclinic-discovery-server/src/main/resources/application.yml:19, spring-petclinic-genai-service/src/main/resources/application.yml:44, spring-petclinic-vets-service/src/main/resources/application.yml:15, spring-petclinic-visits-service/src/main/resources/application.yml:12 | docker |
| default profile of vets-service and genai-service; the start script can replace it with chaos-monkey | spring-petclinic-vets-service/src/main/resources/application.yml:9, spring-petclinic-genai-service/src/main/resources/application.yml:7, scripts/run_all.sh:81 | spring.profiles.active | spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/system/CacheConfig.java:28 | production |
| local folder of the configuration, with the profile native of the config server; nothing in the project sets it |  | GIT_REPO | spring-petclinic-config-server/src/main/resources/application.yml:11 |  |
|  | spring-petclinic-config-server/src/main/resources/application.yml:7, spring-petclinic-config-server/src/test/resources/application.yml:6 | spring.cloud.config.server.git.uri |  | https://github.com/spring-petclinic/spring-petclinic-microservices-config |
| of the config server only; the other ports are in the configuration repository or given by --server.port | spring-petclinic-config-server/src/main/resources/application.yml:1 | server.port |  | 8888 |
| argument of each java -jar of the start script: 8888, 8761, 8081, 8082, 8083, 8084, 8080, 9090 | scripts/run_all.sh:91, scripts/run_all.sh:93, scripts/run_all.sh:95, scripts/run_all.sh:96, scripts/run_all.sh:97, scripts/run_all.sh:98, scripts/run_all.sh:99, scripts/run_all.sh:100 | --server.port | scripts/run_all.sh:39 |  |
| the Eureka service id of each application: the key every call between services is joined on | spring-petclinic-admin-server/src/main/resources/application.yml:3, spring-petclinic-api-gateway/src/main/resources/application.yml:3, spring-petclinic-customers-service/src/main/resources/application.yml:3, spring-petclinic-discovery-server/src/main/resources/application.yml:3, spring-petclinic-genai-service/src/main/resources/application.yml:5, spring-petclinic-vets-service/src/main/resources/application.yml:3, spring-petclinic-visits-service/src/main/resources/application.yml:3 | spring.application.name | spring-petclinic-api-gateway/src/main/resources/application.yml:22, spring-petclinic-api-gateway/src/main/resources/application.yml:28, spring-petclinic-api-gateway/src/main/resources/application.yml:34, spring-petclinic-api-gateway/src/main/resources/application.yml:40, spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/application/CustomersServiceClient.java:37, spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/application/VisitsServiceClient.java:34, spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/AIDataProvider.java:90, spring-petclinic-genai-service/src/main/java/org/springframework/samples/petclinic/genai/VectorStoreController.java:66 |  |
| secret, from the environment; the value is not copied here | docker-compose.yml:85 | OPENAI_API_KEY | spring-petclinic-genai-service/src/main/resources/application.yml:25 |  |
| secret, from the environment; read only by the Azure starter, which is not enabled | docker-compose.yml:86 | AZURE_OPENAI_KEY | spring-petclinic-genai-service/src/main/resources/application.yml:17 |  |
| from the environment; read only by the Azure starter, which is not enabled | docker-compose.yml:87 | AZURE_OPENAI_ENDPOINT | spring-petclinic-genai-service/src/main/resources/application.yml:18 |  |
|  | spring-petclinic-genai-service/src/main/resources/application.yml:29 | spring.ai.openai.chat.options.model |  | gpt-4o-mini |
| genai-service declares both the servlet and the reactive web starters | spring-petclinic-genai-service/src/main/resources/application.yml:3 | spring.main.web-application-type |  | reactive |
|  | spring-petclinic-vets-service/src/main/resources/application.yml:7 | spring.cache.cache-names | spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/web/VetResource.java:45 | vets |
| bound by VetsProperties; the project sets them only for the tests, the run-time values are in the configuration repository | spring-petclinic-vets-service/src/test/resources/application-test.yml:19, spring-petclinic-vets-service/src/test/resources/application-test.yml:20 | vets.cache.ttl, vets.cache.heap-size | spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/system/VetsProperties.java:25 |  |
| CircuitBreaker defaultCircuitBreaker with fallback forward:/fallback, and one Retry of a POST on SERVICE_UNAVAILABLE; the time limit of 10 seconds is set in code | spring-petclinic-api-gateway/src/main/resources/application.yml:10, spring-petclinic-api-gateway/src/main/java/org/springframework/samples/petclinic/api/ApiGatewayApplication.java:88 | spring.cloud.gateway.server.webflux.default-filters |  |  |
| the test profile turns the config client and Eureka off | spring-petclinic-api-gateway/src/test/resources/application-test.yml:1, spring-petclinic-api-gateway/src/test/resources/application-test.yml:2, spring-petclinic-customers-service/src/test/resources/application-test.yml:4, spring-petclinic-customers-service/src/test/resources/application-test.yml:15, spring-petclinic-vets-service/src/test/resources/application-test.yml:4, spring-petclinic-vets-service/src/test/resources/application-test.yml:15, spring-petclinic-visits-service/src/test/resources/application-test.yml:4, spring-petclinic-visits-service/src/test/resources/application-test.yml:15 | spring.cloud.config.enabled, eureka.client.enabled |  | no |
| literal constant of the front end, not an environment key | spring-petclinic-api-gateway/src/main/resources/static/scripts/api/client.js:1 | REQUEST_TIMEOUT_MS | spring-petclinic-api-gateway/src/main/resources/static/scripts/api/client.js:56 | 15000 |
| Maven property, the EXPOSED_PORT of each image: 9090 by default, 8888 config, 8761 discovery, 8081 gateway, customers, vets and genai; visits-service writes docker.exposed.port and so keeps 9090 | pom.xml:38, spring-petclinic-admin-server/pom.xml:20, spring-petclinic-api-gateway/pom.xml:26, spring-petclinic-config-server/pom.xml:18, spring-petclinic-customers-service/pom.xml:18, spring-petclinic-discovery-server/pom.xml:18, spring-petclinic-genai-service/pom.xml:18, spring-petclinic-vets-service/pom.xml:18, spring-petclinic-visits-service/pom.xml:18 | docker.image.exposed.port | pom.xml:190, docker/Dockerfile:11 |  |
|  | pom.xml:37 | docker.image.prefix | pom.xml:195 | springcommunity |
|  | pom.xml:41 | container.executable | pom.xml:181 | docker |
|  | pom.xml:44 | container.platform | pom.xml:192 | linux/amd64 |
|  | pom.xml:47 | container.build.extraarg | pom.xml:193 | --load |
| environment of the release scripts; nothing in the project sets it |  | REPOSITORY_PREFIX | scripts/pushImages.sh:2, scripts/tagImages.sh:2 |  |
| environment of the release scripts; nothing in the project sets it |  | VERSION | scripts/pushImages.sh:2, scripts/tagImages.sh:2 |  |
| set by the chaos script from the chosen service: 8081, 8082, 8083 | scripts/chaos/call_chaos.sh:23, scripts/chaos/call_chaos.sh:30, scripts/chaos/call_chaos.sh:33, scripts/chaos/call_chaos.sh:36 | PORT | scripts/chaos/call_chaos.sh:39, scripts/chaos/call_chaos.sh:42 |  |
| name of a repository secret of the triage workflow; the value is not in the project | .github/workflows/check-pr-template.yml:45 | ORG_READ_PAT | .github/workflows/check-pr-template.yml:71 |  |
|  | docker/prometheus/prometheus.yml:3 | scrape_interval |  | 15s |
|  | pom.xml:30 | java.version | pom.xml:101, pom.xml:152 | 17 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | whole_system | from_docs | configured_in | ports | needs | note | in_daodan | also_in | runner | scope | shell | surface | port | port_in | env | evidence |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts |  |  |  | . | docker, compose, up | project | dichiarato | README.md:52 | docker compose up | Starts the eight services, Zipkin, Grafana and Prometheus in containers, in the order the health checks give. | yes | yes | docker-compose.yml:1 | `[{"service": "config-server", "port": 8888, "port_in": "docker-compose.yml:15"}, {"service": "discovery-server", "port": 8761, "port_in": "docker-compose.yml:33"}, {"service": "customers-service", "port": 8081, "port_in": "docker-compose.yml:48"}, {"service": "visits-service", "port": 8082, "port_in": "docker-compose.yml:63"}, {"service": "vets-service", "port": 8083, "port_in": "docker-compose.yml:78"}, {"service": "genai-service", "port": 8084, "port_in": "docker-compose.yml:98"}, {"service": "api-gateway", "port": 8080, "port_in": "docker-compose.yml:114"}, {"service": "tracing-server", "port": 9411, "port_in": "docker-compose.yml:124"}, {"service": "admin-server", "port": 9090, "port_in": "docker-compose.yml:139"}, {"service": "grafana-server", "port": 3030, "port_in": "docker-compose.yml:151"}, {"service": "prometheus-server", "port": 9091, "port_in": "docker-compose.yml:161"}]` | `{"tools": [{"name": "docker", "at": "README.md:38"}], "commands": [{"name": "./mvnw clean install -P buildDocker", "at": "README.md:36"}], "env": [{"name": "OPENAI_API_KEY", "at": "docker-compose.yml:85"}, {"name": "AZURE_OPENAI_KEY", "at": "docker-compose.yml:86"}, {"name": "AZURE_OPENAI_ENDPOINT", "at": "docker-compose.yml:87"}]}` | The file names the images springcommunity/* without a tag and builds only Grafana and Prometheus: without the local image build Docker pulls them from the registry. Only the documentation writes the command. | not measured |  |  |  |  |  |  |  |  |  |
| starts |  |  |  | . | podman-compose, up | project | dichiarato | README.md:52 | podman-compose up | Starts the eight services, Zipkin, Grafana and Prometheus with Podman Compose in place of Docker Compose. | yes | yes | docker-compose.yml:1 | `[{"service": "config-server", "port": 8888, "port_in": "docker-compose.yml:15"}, {"service": "discovery-server", "port": 8761, "port_in": "docker-compose.yml:33"}, {"service": "customers-service", "port": 8081, "port_in": "docker-compose.yml:48"}, {"service": "visits-service", "port": 8082, "port_in": "docker-compose.yml:63"}, {"service": "vets-service", "port": 8083, "port_in": "docker-compose.yml:78"}, {"service": "genai-service", "port": 8084, "port_in": "docker-compose.yml:98"}, {"service": "api-gateway", "port": 8080, "port_in": "docker-compose.yml:114"}, {"service": "tracing-server", "port": 9411, "port_in": "docker-compose.yml:124"}, {"service": "admin-server", "port": 9090, "port_in": "docker-compose.yml:139"}, {"service": "grafana-server", "port": 3030, "port_in": "docker-compose.yml:151"}, {"service": "prometheus-server", "port": 9091, "port_in": "docker-compose.yml:161"}]` | `{"tools": [{"name": "podman", "at": "README.md:40"}], "commands": [{"name": "./mvnw clean install -PbuildDocker -Dcontainer.executable=podman", "at": "README.md:42"}], "env": [{"name": "OPENAI_API_KEY", "at": "docker-compose.yml:85"}, {"name": "AZURE_OPENAI_KEY", "at": "docker-compose.yml:86"}, {"name": "AZURE_OPENAI_ENDPOINT", "at": "docker-compose.yml:87"}]}` | Only the documentation writes the command; it uses the same docker-compose.yml. | not measured |  |  |  |  |  |  |  |  |  |
| starts |  |  |  | . | ./scripts/run_all.sh | project | dichiarato | scripts/run_all.sh:9 | Usage: $0 [--chaos-monkey] | Starts Grafana, Prometheus and Zipkin in containers and then the jars of the eight services, waiting for the health of the Config Server and of the Discovery Server before the others. | yes |  |  | `[{"service": "config-server", "port": 8888, "port_in": "scripts/run_all.sh:91"}, {"service": "discovery-server", "port": 8761, "port_in": "scripts/run_all.sh:93"}, {"service": "customers-service", "port": 8081, "port_in": "scripts/run_all.sh:95"}, {"service": "visits-service", "port": 8082, "port_in": "scripts/run_all.sh:96"}, {"service": "vets-service", "port": 8083, "port_in": "scripts/run_all.sh:97"}, {"service": "genai-service", "port": 8084, "port_in": "scripts/run_all.sh:98"}, {"service": "api-gateway", "port": 8080, "port_in": "scripts/run_all.sh:99"}, {"service": "admin-server", "port": 9090, "port_in": "scripts/run_all.sh:100"}, {"service": "grafana-server", "port": 3030, "port_in": "docker-compose.yml:151"}, {"service": "prometheus-server", "port": 9091, "port_in": "docker-compose.yml:161"}, {"service": "tracing-server", "port": 9411, "port_in": "docker-compose.yml:124"}]` | `{"commands": [{"name": "./mvnw clean install -DskipTests", "at": "scripts/run_all.sh:66"}], "tools": [{"name": "java", "at": "scripts/run_all.sh:39"}, {"name": "docker", "at": "scripts/run_all.sh:87"}, {"name": "curl", "at": "scripts/run_all.sh:48"}], "env": [{"name": "OPENAI_API_KEY", "at": "spring-petclinic-genai-service/src/main/resources/application.yml:25"}]}` | The README (line 67) writes the invocation ./scripts/run_all.sh. It first kills the running spring-petclinic processes and containers; logs and pids go to target/. | not measured |  |  |  |  |  |  |  |  |  |
| starts |  |  |  | . | ./scripts/run_all.sh, --chaos-monkey | project | dichiarato | scripts/run_all.sh:16 | --chaos-monkey) CHAOS_MONKEY= | Starts everything as the script does without options, with every application in the profile chaos-monkey. | yes |  |  | `[{"service": "config-server", "port": 8888, "port_in": "scripts/run_all.sh:91"}, {"service": "discovery-server", "port": 8761, "port_in": "scripts/run_all.sh:93"}, {"service": "customers-service", "port": 8081, "port_in": "scripts/run_all.sh:95"}, {"service": "visits-service", "port": 8082, "port_in": "scripts/run_all.sh:96"}, {"service": "vets-service", "port": 8083, "port_in": "scripts/run_all.sh:97"}, {"service": "genai-service", "port": 8084, "port_in": "scripts/run_all.sh:98"}, {"service": "api-gateway", "port": 8080, "port_in": "scripts/run_all.sh:99"}, {"service": "admin-server", "port": 9090, "port_in": "scripts/run_all.sh:100"}, {"service": "grafana-server", "port": 3030, "port_in": "docker-compose.yml:151"}, {"service": "prometheus-server", "port": 9091, "port_in": "docker-compose.yml:161"}, {"service": "tracing-server", "port": 9411, "port_in": "docker-compose.yml:124"}]` | `{"commands": [{"name": "./mvnw clean install -DskipTests", "at": "scripts/run_all.sh:66"}], "tools": [{"name": "java", "at": "scripts/run_all.sh:39"}, {"name": "docker", "at": "scripts/run_all.sh:87"}, {"name": "curl", "at": "scripts/run_all.sh:48"}], "env": [{"name": "OPENAI_API_KEY", "at": "spring-petclinic-genai-service/src/main/resources/application.yml:25"}]}` | The option adds --spring.profiles.active=chaos-monkey to every java -jar (line 81); the README writes the command at line 73. It is the start that scripts/chaos/call_chaos.sh is used after. | not measured | README.md:73 |  |  |  |  |  |  |  |  |
| builds | org.springframework.samples:spring-petclinic-microservices |  |  | . | mvn, -B, package, --file, pom.xml | ci | dichiarato | .github/workflows/maven-build.yml:29 | mvn -B package --file pom.xml | Compiles and packages the eight modules from the root pom. |  |  |  |  | `{"tools": [{"name": "java 17, distribution adopt, with the Maven cache", "at": ".github/workflows/maven-build.yml:23"}]}` | The steps before it are two uses: actions/checkout@v4 and actions/setup-java@v4. | not measured |  |  |  |  |  |  |  |  |  |
| tests | org.springframework.samples:spring-petclinic-microservices |  |  | . | mvn, -B, package, --file, pom.xml | ci | dichiarato | .github/workflows/maven-build.yml:29 | mvn -B package --file pom.xml | Runs the JUnit tests of every module inside the package phase. |  |  |  |  | `{"tools": [{"name": "java 17, distribution adopt, with the Maven cache", "at": ".github/workflows/maven-build.yml:23"}]}` | It is the same command as the build: Maven runs the tests before packaging. The test configuration of the Config Server names the Git configuration repository on GitHub: whether loading the context reaches it is not established. | not measured |  | junit | unit |  |  |  |  |  |  |
| tests | org.springframework.samples:spring-petclinic-microservices |  |  | . | ./mvnw, test | project | dichiarato | CONTRIBUTING.md:33 | ./mvnw test | Runs the JUnit tests of every module with the Maven Wrapper. |  | yes | pom.xml:18 |  |  |  | not measured |  | junit | unit |  |  |  |  |  |  |
| builds | org.springframework.samples:spring-petclinic-microservices |  |  | . | ./mvnw, clean, install, -P, buildDocker | project | dichiarato | README.md:36 | ./mvnw clean install -P buildDocker | Builds the jars and, with the profile buildDocker, a Docker image for each of the eight modules. |  | yes | pom.xml:165 |  | `{"tools": [{"name": "docker", "at": "README.md:38"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | org.springframework.samples:spring-petclinic-microservices |  |  | . | ./mvnw, clean, install, -PbuildDocker, -Dcontainer.executable=podman | project | dichiarato | README.md:42 | ./mvnw clean install -PbuildDocker -Dcontainer.executable=podman | Builds the jars and the images of the eight modules with Podman in place of Docker. |  | yes | pom.xml:41 |  | `{"tools": [{"name": "podman", "at": "README.md:40"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | org.springframework.samples:spring-petclinic-microservices |  |  | . | ./mvnw, clean, install, -P, buildDocker, -Dcontainer.platform="linux/arm64" | project | dichiarato | README.md:48 | ./mvnw clean install -P buildDocker -Dcontainer.platform= | Builds the jars and the images of the eight modules for the platform linux/arm64. |  | yes | pom.xml:44 |  | `{"tools": [{"name": "docker", "at": "README.md:38"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | org.springframework.samples:spring-petclinic-microservices |  |  | . | ./mvnw, clean, install, -DskipTests | project | dichiarato | scripts/run_all.sh:66 | ./mvnw clean install -DskipTests | Builds the jars of every module without running the tests. |  |  |  |  |  | The start script writes it in the error message it prints when a jar is missing: it is the build the script asks for before it starts anything. | not measured |  |  |  |  |  |  |  |  |  |
| builds | org.springframework.samples:spring-petclinic-microservices |  |  | docker | ${container.executable}, build, -f, Dockerfile, --build-arg, ARTIFACT_NAME=${project.build.finalName}, --build-arg, EXPOSED_PORT=${docker.image.exposed.port}, --platform, ${container.platform}, ${container.build.extraarg}, -t, ${docker.image.prefix}/${project.artifactId}, ${project.build.directory} | project | dichiarato | pom.xml:181 | <executable>${container.executable}</executable> | Builds the Docker image of one module from the shared Dockerfile. |  |  | docker/Dockerfile:1 |  |  | exec-maven-plugin runs it in the install phase of every module, only with the profile buildDocker; the working directory is docker.image.dockerfile.dir, that is ../docker for every module. | not measured |  |  |  |  |  |  |  |  |  |
| builds | org.springframework.samples:spring-petclinic-microservices |  | docker/Dockerfile | docker | java, -Djarmode=layertools, -jar, application.jar, extract | project | dichiarato | docker/Dockerfile:5 | java -Djarmode=layertools -jar application.jar extract | Inside the image build, splits the module's jar into the layers the final stage copies. |  |  |  |  |  | RUN of the first stage of the shared Dockerfile: the image build runs it, not a person. | not measured |  |  |  |  |  |  |  |  |  |
| starts | org.springframework.samples:spring-petclinic-microservices | Spring Petclinic Metrics | scripts/run_all.sh | . | docker, compose, up, -d, "${INFRA_SERVICES[@]}" | project | dichiarato | scripts/run_all.sh:87 | docker compose up -d | Starts Grafana with the dashboard, Prometheus and Zipkin in containers. |  |  | docker-compose.yml:143 | `[{"service": "grafana-server", "port": 3030, "port_in": "docker-compose.yml:151"}, {"service": "prometheus-server", "port": 9091, "port_in": "docker-compose.yml:161"}, {"service": "tracing-server", "port": 9411, "port_in": "docker-compose.yml:124"}]` | `{"tools": [{"name": "docker", "at": "scripts/run_all.sh:87"}]}` | INFRA_SERVICES is grafana-server, prometheus-server and tracing-server (line 26). The dashboard shows data only while the services run. | not measured |  |  |  | yes | web | 3030 | docker-compose.yml:151 |  |  |
| starts | org.springframework.samples.petclinic.config:spring-petclinic-config-server | Spring Cloud Config Server |  | spring-petclinic-config-server | ../mvnw, spring-boot:run | project | dichiarato | README.md:16 | ../mvnw spring-boot:run | Starts the Config Server from source. |  | yes | spring-petclinic-config-server/pom.xml:7 |  |  | It reads the configuration from GitHub; with -Dspring.profiles.active=native -DGIT_REPO=<folder> from a local folder (README, line 31). | not measured |  |  |  |  | web | 8888 | spring-petclinic-config-server/src/main/resources/application.yml:1 |  |  |
| starts | org.springframework.samples.petclinic.config:spring-petclinic-config-server | Spring Cloud Config Server | scripts/run_all.sh | . | nohup, java, -jar, "${jar}", --server.port="${port}", ${PROFILE_ARG}, >, "target/${name}.log", 2>&1, & | project | dichiarato | scripts/run_all.sh:39 | nohup java -jar | Starts the jar of the Config Server on port 8888. |  |  |  |  | `{"commands": [{"name": "./mvnw clean install -DskipTests", "at": "scripts/run_all.sh:66"}]}` | start_app spring-petclinic-config-server 8888 config-server (line 91): ${jar} is the jar in spring-petclinic-config-server/target. | not measured |  |  |  | yes | web | 8888 | scripts/run_all.sh:91 |  |  |
| starts | org.springframework.samples.petclinic.config:spring-petclinic-config-server | Spring Cloud Config Server |  | docker | java, org.springframework.boot.loader.launch.JarLauncher | project | dichiarato | docker/Dockerfile:28 | JarLauncher | Starts the Config Server in the container of its image. |  |  |  |  |  | ENTRYPOINT of the Dockerfile shared by every module; it runs in the folder application of the image. The env is the ENV line 14 of the Dockerfile. | not measured |  |  |  |  | web | 8888 | docker-compose.yml:15 | `{"SPRING_PROFILES_ACTIVE": "docker"}` |  |
| tests | org.springframework.samples.petclinic.config:spring-petclinic-config-server |  |  | spring-petclinic-config-server | mvn, test | convention | dichiarato | spring-petclinic-config-server/pom.xml:7 | <artifactId>spring-petclinic-config-server</artifactId> | Runs the test of the Config Server: the Spring context loads. |  |  |  |  |  | src/test/resources/application.yml names the Git configuration repository on GitHub: whether loading the context reaches it, and so needs the network, is not established. | not measured |  | junit | integration |  |  |  |  |  | spring-petclinic-config-server/src/test/java/org/springframework/samples/petclinic/config/PetclinicConfigServerApplicationTests.java |
| starts | org.springframework.samples.petclinic.discovery:spring-petclinic-discovery-server |  |  | spring-petclinic-discovery-server | ../mvnw, spring-boot:run | project | dichiarato | README.md:16 | ../mvnw spring-boot:run | Starts the Discovery Server from source. |  | yes | spring-petclinic-discovery-server/pom.xml:7 |  | `{"services": [{"name": "config-server", "at": "README.md:17"}]}` | The port 8761 comes from the external configuration; in the project only the README says it. | not measured |  |  |  |  |  | 8761 | README.md:20 |  |  |
| starts | org.springframework.samples.petclinic.discovery:spring-petclinic-discovery-server |  | scripts/run_all.sh | . | nohup, java, -jar, "${jar}", --server.port="${port}", ${PROFILE_ARG}, >, "target/${name}.log", 2>&1, & | project | dichiarato | scripts/run_all.sh:39 | nohup java -jar | Starts the jar of the Discovery Server on port 8761. |  |  |  |  | `{"commands": [{"name": "./mvnw clean install -DskipTests", "at": "scripts/run_all.sh:66"}], "services": [{"name": "config-server", "at": "scripts/run_all.sh:92"}]}` | start_app spring-petclinic-discovery-server 8761 discovery-server (line 93). | not measured |  |  |  | yes |  | 8761 | scripts/run_all.sh:93 |  |  |
| starts | org.springframework.samples.petclinic.discovery:spring-petclinic-discovery-server |  |  | docker | java, org.springframework.boot.loader.launch.JarLauncher | project | dichiarato | docker/Dockerfile:28 | JarLauncher | Starts the Discovery Server in the container of its image. |  |  |  |  | `{"services": [{"name": "config-server", "at": "docker-compose.yml:30"}]}` | ENTRYPOINT of the Dockerfile shared by every module. The env is the ENV line 14 of the Dockerfile. | not measured |  |  |  |  |  | 8761 | docker-compose.yml:33 | `{"SPRING_PROFILES_ACTIVE": "docker"}` |  |
| tests | org.springframework.samples.petclinic.discovery:spring-petclinic-discovery-server |  |  | spring-petclinic-discovery-server | mvn, test | convention | dichiarato | spring-petclinic-discovery-server/pom.xml:7 | <artifactId>spring-petclinic-discovery-server</artifactId> | Runs the test of the Discovery Server: the Spring context loads. |  |  |  |  |  | The import of the Config Server is marked optional in application.yml line 5; the module has no test configuration of its own. | not measured |  | junit | integration |  |  |  |  |  | spring-petclinic-discovery-server/src/test/java/org/springframework/samples/petclinic/discovery/DiscoveryServerApplicationTests.java |
| starts | org.springframework.samples.petclinic.client:spring-petclinic-customers-service |  |  | spring-petclinic-customers-service | ../mvnw, spring-boot:run | project | dichiarato | README.md:16 | ../mvnw spring-boot:run | Starts the Customers Service from source. |  | yes | spring-petclinic-customers-service/pom.xml:7 |  | `{"services": [{"name": "config-server", "at": "README.md:17"}, {"name": "discovery-server", "at": "README.md:17"}]}` | Random port, to be read in the Eureka dashboard (README, line 23). With --spring.profiles.active=mysql it uses MySQL (README, line 166). | not measured |  |  |  |  |  |  |  |  |  |
| starts | org.springframework.samples.petclinic.client:spring-petclinic-customers-service |  | scripts/run_all.sh | . | nohup, java, -jar, "${jar}", --server.port="${port}", ${PROFILE_ARG}, >, "target/${name}.log", 2>&1, & | project | dichiarato | scripts/run_all.sh:39 | nohup java -jar | Starts the jar of the Customers Service on port 8081. |  |  |  |  | `{"commands": [{"name": "./mvnw clean install -DskipTests", "at": "scripts/run_all.sh:66"}], "services": [{"name": "config-server", "at": "scripts/run_all.sh:92"}, {"name": "discovery-server", "at": "scripts/run_all.sh:94"}]}` | start_app spring-petclinic-customers-service 8081 customers-service (line 95). | not measured |  |  |  | yes |  | 8081 | scripts/run_all.sh:95 |  |  |
| starts | org.springframework.samples.petclinic.client:spring-petclinic-customers-service |  |  | docker | java, org.springframework.boot.loader.launch.JarLauncher | project | dichiarato | docker/Dockerfile:28 | JarLauncher | Starts the Customers Service in the container of its image. |  |  |  |  | `{"services": [{"name": "config-server", "at": "docker-compose.yml:43"}, {"name": "discovery-server", "at": "docker-compose.yml:45"}]}` | ENTRYPOINT of the Dockerfile shared by every module. The env is the ENV line 14 of the Dockerfile. | not measured |  |  |  |  |  | 8081 | docker-compose.yml:48 | `{"SPRING_PROFILES_ACTIVE": "docker"}` |  |
| tests | org.springframework.samples.petclinic.client:spring-petclinic-customers-service |  |  | spring-petclinic-customers-service | mvn, test | convention | dichiarato | spring-petclinic-customers-service/pom.xml:7 | <artifactId>spring-petclinic-customers-service</artifactId> | Runs the seven tests of the pet routes, with MockMvc and mocked repositories. |  |  |  |  |  |  | not measured |  | junit | unit |  |  |  |  |  | spring-petclinic-customers-service/src/test/java/org/springframework/samples/petclinic/customers/web/PetResourceTest.java |
| starts | org.springframework.samples.petclinic.visits:spring-petclinic-visits-service |  |  | spring-petclinic-visits-service | ../mvnw, spring-boot:run | project | dichiarato | README.md:16 | ../mvnw spring-boot:run | Starts the Visits Service from source. |  | yes | spring-petclinic-visits-service/pom.xml:7 |  | `{"services": [{"name": "config-server", "at": "README.md:17"}, {"name": "discovery-server", "at": "README.md:17"}]}` | Random port, to be read in the Eureka dashboard (README, line 23). With --spring.profiles.active=mysql it uses MySQL (README, line 166). | not measured |  |  |  |  |  |  |  |  |  |
| starts | org.springframework.samples.petclinic.visits:spring-petclinic-visits-service |  | scripts/run_all.sh | . | nohup, java, -jar, "${jar}", --server.port="${port}", ${PROFILE_ARG}, >, "target/${name}.log", 2>&1, & | project | dichiarato | scripts/run_all.sh:39 | nohup java -jar | Starts the jar of the Visits Service on port 8082. |  |  |  |  | `{"commands": [{"name": "./mvnw clean install -DskipTests", "at": "scripts/run_all.sh:66"}], "services": [{"name": "config-server", "at": "scripts/run_all.sh:92"}, {"name": "discovery-server", "at": "scripts/run_all.sh:94"}]}` | start_app spring-petclinic-visits-service 8082 visits-service (line 96). | not measured |  |  |  | yes |  | 8082 | scripts/run_all.sh:96 |  |  |
| starts | org.springframework.samples.petclinic.visits:spring-petclinic-visits-service |  |  | docker | java, org.springframework.boot.loader.launch.JarLauncher | project | dichiarato | docker/Dockerfile:28 | JarLauncher | Starts the Visits Service in the container of its image. |  |  |  |  | `{"services": [{"name": "config-server", "at": "docker-compose.yml:58"}, {"name": "discovery-server", "at": "docker-compose.yml:60"}]}` | ENTRYPOINT of the Dockerfile shared by every module. The env is the ENV line 14 of the Dockerfile. | not measured |  |  |  |  |  | 8082 | docker-compose.yml:63 | `{"SPRING_PROFILES_ACTIVE": "docker"}` |  |
| tests | org.springframework.samples.petclinic.visits:spring-petclinic-visits-service |  |  | spring-petclinic-visits-service | mvn, test | convention | dichiarato | spring-petclinic-visits-service/pom.xml:7 | <artifactId>spring-petclinic-visits-service</artifactId> | Runs the test of the route of the visits of several pets, with MockMvc and a mocked repository. |  |  |  |  |  |  | not measured |  | junit | unit |  |  |  |  |  | spring-petclinic-visits-service/src/test/java/org/springframework/samples/petclinic/visits/web/VisitResourceTest.java |
| starts | org.springframework.samples.petclinic.vets:spring-petclinic-vets-service |  |  | spring-petclinic-vets-service | ../mvnw, spring-boot:run | project | dichiarato | README.md:16 | ../mvnw spring-boot:run | Starts the Vets Service from source. |  | yes | spring-petclinic-vets-service/pom.xml:7 |  | `{"services": [{"name": "config-server", "at": "README.md:17"}, {"name": "discovery-server", "at": "README.md:17"}]}` | Random port, to be read in the Eureka dashboard (README, line 23). With --spring.profiles.active=mysql it uses MySQL (README, line 166). | not measured |  |  |  |  |  |  |  |  |  |
| starts | org.springframework.samples.petclinic.vets:spring-petclinic-vets-service |  | scripts/run_all.sh | . | nohup, java, -jar, "${jar}", --server.port="${port}", ${PROFILE_ARG}, >, "target/${name}.log", 2>&1, & | project | dichiarato | scripts/run_all.sh:39 | nohup java -jar | Starts the jar of the Vets Service on port 8083. |  |  |  |  | `{"commands": [{"name": "./mvnw clean install -DskipTests", "at": "scripts/run_all.sh:66"}], "services": [{"name": "config-server", "at": "scripts/run_all.sh:92"}, {"name": "discovery-server", "at": "scripts/run_all.sh:94"}]}` | start_app spring-petclinic-vets-service 8083 vets-service (line 97). | not measured |  |  |  | yes |  | 8083 | scripts/run_all.sh:97 |  |  |
| starts | org.springframework.samples.petclinic.vets:spring-petclinic-vets-service |  |  | docker | java, org.springframework.boot.loader.launch.JarLauncher | project | dichiarato | docker/Dockerfile:28 | JarLauncher | Starts the Vets Service in the container of its image. |  |  |  |  | `{"services": [{"name": "config-server", "at": "docker-compose.yml:73"}, {"name": "discovery-server", "at": "docker-compose.yml:75"}]}` | ENTRYPOINT of the Dockerfile shared by every module. The env is the ENV line 14 of the Dockerfile. | not measured |  |  |  |  |  | 8083 | docker-compose.yml:78 | `{"SPRING_PROFILES_ACTIVE": "docker"}` |  |
| tests | org.springframework.samples.petclinic.vets:spring-petclinic-vets-service |  |  | spring-petclinic-vets-service | mvn, test | convention | dichiarato | spring-petclinic-vets-service/pom.xml:7 | <artifactId>spring-petclinic-vets-service</artifactId> | Runs the test of the vets route, with MockMvc and a mocked repository. |  |  |  |  |  |  | not measured |  | junit | unit |  |  |  |  |  | spring-petclinic-vets-service/src/test/java/org/springframework/samples/petclinic/vets/web/VetResourceTest.java |
| starts | org.springframework.samples.petclinic.genai:spring-petclinic-genai-service |  |  | spring-petclinic-genai-service | ../mvnw, spring-boot:run | project | dichiarato | README.md:16 | ../mvnw spring-boot:run | Starts the GenAI Service from source. |  | yes | spring-petclinic-genai-service/pom.xml:7 |  | `{"services": [{"name": "config-server", "at": "README.md:17"}, {"name": "discovery-server", "at": "README.md:17"}], "env": [{"name": "OPENAI_API_KEY", "at": "spring-petclinic-genai-service/src/main/resources/application.yml:25"}]}` | Random port, to be read in the Eureka dashboard (README, line 23). The OpenAI key is exported first (README, line 136); application.yml has a fallback value. | not measured |  |  |  |  |  |  |  |  |  |
| starts | org.springframework.samples.petclinic.genai:spring-petclinic-genai-service |  | scripts/run_all.sh | . | nohup, java, -jar, "${jar}", --server.port="${port}", ${PROFILE_ARG}, >, "target/${name}.log", 2>&1, & | project | dichiarato | scripts/run_all.sh:39 | nohup java -jar | Starts the jar of the GenAI Service on port 8084. |  |  |  |  | `{"commands": [{"name": "./mvnw clean install -DskipTests", "at": "scripts/run_all.sh:66"}], "services": [{"name": "config-server", "at": "scripts/run_all.sh:92"}, {"name": "discovery-server", "at": "scripts/run_all.sh:94"}], "env": [{"name": "OPENAI_API_KEY", "at": "spring-petclinic-genai-service/src/main/resources/application.yml:25"}]}` | start_app spring-petclinic-genai-service 8084 genai-service (line 98). | not measured |  |  |  | yes |  | 8084 | scripts/run_all.sh:98 |  |  |
| starts | org.springframework.samples.petclinic.genai:spring-petclinic-genai-service |  |  | docker | java, org.springframework.boot.loader.launch.JarLauncher | project | dichiarato | docker/Dockerfile:28 | JarLauncher | Starts the GenAI Service in the container of its image. |  |  |  |  | `{"services": [{"name": "config-server", "at": "docker-compose.yml:93"}, {"name": "discovery-server", "at": "docker-compose.yml:95"}], "env": [{"name": "OPENAI_API_KEY", "at": "docker-compose.yml:85"}, {"name": "AZURE_OPENAI_KEY", "at": "docker-compose.yml:86"}, {"name": "AZURE_OPENAI_ENDPOINT", "at": "docker-compose.yml:87"}]}` | ENTRYPOINT of the Dockerfile shared by every module. The env is the ENV line 14 of the Dockerfile. | not measured |  |  |  |  |  | 8084 | docker-compose.yml:98 | `{"SPRING_PROFILES_ACTIVE": "docker"}` |  |
| starts | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | Front end |  | spring-petclinic-api-gateway | ../mvnw, spring-boot:run | project | dichiarato | README.md:16 | ../mvnw spring-boot:run | Starts the API Gateway from source; it also serves the Vue front end. |  | yes | spring-petclinic-api-gateway/pom.xml:7 |  | `{"services": [{"name": "config-server", "at": "README.md:17"}, {"name": "discovery-server", "at": "README.md:17"}]}` | The port 8080 comes from the external configuration; in the project only the README says it. The front end has no build and no development server of its own. | not measured |  |  |  |  | web | 8080 | README.md:22 |  |  |
| starts | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | Front end | scripts/run_all.sh | . | nohup, java, -jar, "${jar}", --server.port="${port}", ${PROFILE_ARG}, >, "target/${name}.log", 2>&1, & | project | dichiarato | scripts/run_all.sh:39 | nohup java -jar | Starts the jar of the API Gateway, with the front end, on port 8080. |  |  |  |  | `{"commands": [{"name": "./mvnw clean install -DskipTests", "at": "scripts/run_all.sh:66"}], "services": [{"name": "config-server", "at": "scripts/run_all.sh:92"}, {"name": "discovery-server", "at": "scripts/run_all.sh:94"}]}` | start_app spring-petclinic-api-gateway 8080 api-gateway (line 99). | not measured |  |  |  | yes | web | 8080 | scripts/run_all.sh:99 |  |  |
| starts | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | Front end |  | docker | java, org.springframework.boot.loader.launch.JarLauncher | project | dichiarato | docker/Dockerfile:28 | JarLauncher | Starts the API Gateway, with the front end, in the container of its image. |  |  |  |  | `{"services": [{"name": "config-server", "at": "docker-compose.yml:109"}, {"name": "discovery-server", "at": "docker-compose.yml:111"}]}` | ENTRYPOINT of the Dockerfile shared by every module. The env is the ENV line 14 of the Dockerfile. | not measured |  |  |  |  | web | 8080 | docker-compose.yml:114 | `{"SPRING_PROFILES_ACTIVE": "docker"}` |  |
| tests | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway |  |  | spring-petclinic-api-gateway | mvn, test | convention | dichiarato | spring-petclinic-api-gateway/pom.xml:7 | <artifactId>spring-petclinic-api-gateway</artifactId> | Runs the nine tests of the gateway: router function, composed route, fallback route, visits client and context load. |  |  |  |  |  | Five classes: three with no context or with a WebFlux slice, one with MockWebServer and one @SpringBootTest with the profile test. | not measured |  | junit | unit |  |  |  |  |  | spring-petclinic-api-gateway/src/test/java/org/springframework/samples/petclinic/api/boundary/web/ApiGatewayControllerTest.java |
| builds | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway |  |  | spring-petclinic-api-gateway | mvn, generate-resources, -P, css | project | dichiarato | README.md:271 | mvn generate-resources -P css | Regenerates the CSS files of the front end from the SCSS sources and from Bootstrap. |  | yes | spring-petclinic-api-gateway/pom.xml:179 |  |  | It writes into src/main/resources/static/css, whose files are in the repository: it is needed only after a change to the SCSS or a new version of Bootstrap. | not measured |  |  |  |  |  |  |  |  |  |
| starts | org.springframework.samples.petclinic.admin:spring-petclinic-admin-server | Admin Server |  | spring-petclinic-admin-server | ../mvnw, spring-boot:run | project | dichiarato | README.md:16 | ../mvnw spring-boot:run | Starts the Admin Server from source. |  | yes | spring-petclinic-admin-server/pom.xml:8 |  | `{"services": [{"name": "config-server", "at": "README.md:17"}, {"name": "discovery-server", "at": "README.md:17"}]}` | The port 9090 comes from the external configuration; in the project only the README says it. Starting it is optional (README, line 18). | not measured |  |  |  |  | web | 9090 | README.md:25 |  |  |
| starts | org.springframework.samples.petclinic.admin:spring-petclinic-admin-server | Admin Server | scripts/run_all.sh | . | nohup, java, -jar, "${jar}", --server.port="${port}", ${PROFILE_ARG}, >, "target/${name}.log", 2>&1, & | project | dichiarato | scripts/run_all.sh:39 | nohup java -jar | Starts the jar of the Admin Server on port 9090. |  |  |  |  | `{"commands": [{"name": "./mvnw clean install -DskipTests", "at": "scripts/run_all.sh:66"}], "services": [{"name": "config-server", "at": "scripts/run_all.sh:92"}, {"name": "discovery-server", "at": "scripts/run_all.sh:94"}]}` | start_app spring-petclinic-admin-server 9090 admin-server (line 100). | not measured |  |  |  | yes | web | 9090 | scripts/run_all.sh:100 |  |  |
| starts | org.springframework.samples.petclinic.admin:spring-petclinic-admin-server | Admin Server |  | docker | java, org.springframework.boot.loader.launch.JarLauncher | project | dichiarato | docker/Dockerfile:28 | JarLauncher | Starts the Admin Server in the container of its image. |  |  |  |  | `{"services": [{"name": "config-server", "at": "docker-compose.yml:134"}, {"name": "discovery-server", "at": "docker-compose.yml:136"}]}` | ENTRYPOINT of the Dockerfile shared by every module. The env is the ENV line 14 of the Dockerfile. | not measured |  |  |  |  | web | 9090 | docker-compose.yml:139 | `{"SPRING_PROFILES_ACTIVE": "docker"}` |  |

## 15. Commands proposed where the project declares none

| kind | unit | root | argv | source | grade | what | why | shell | rests_on | in_daodan | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | org.springframework.samples.petclinic.config:spring-petclinic-config-server | . | java, -agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=*:5005, -jar, "${jar}", --server.port="${port}" | proposal | proposto | Starts the jar of the Config Server listening for a debugger on port 5005. | The project declares no debug configuration; JDWP is the documented way to attach a debugger to a JVM, added to the java -jar the script starts the module with. | yes | scripts/run_all.sh:39, scripts/run_all.sh:91, pom.xml:30 | not measured |  |
| debug | org.springframework.samples.petclinic.discovery:spring-petclinic-discovery-server | . | java, -agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=*:5005, -jar, "${jar}", --server.port="${port}" | proposal | proposto | Starts the jar of the Discovery Server listening for a debugger on port 5005. | The project declares no debug configuration; JDWP is the documented way to attach a debugger to a JVM, added to the java -jar the script starts the module with. | yes | scripts/run_all.sh:39, scripts/run_all.sh:93, pom.xml:30 | not measured |  |
| debug | org.springframework.samples.petclinic.client:spring-petclinic-customers-service | . | java, -agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=*:5005, -jar, "${jar}", --server.port="${port}" | proposal | proposto | Starts the jar of the Customers Service listening for a debugger on port 5005. | The project declares no debug configuration; JDWP is the documented way to attach a debugger to a JVM, added to the java -jar the script starts the module with. | yes | scripts/run_all.sh:39, scripts/run_all.sh:95, pom.xml:30 | not measured |  |
| debug | org.springframework.samples.petclinic.visits:spring-petclinic-visits-service | . | java, -agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=*:5005, -jar, "${jar}", --server.port="${port}" | proposal | proposto | Starts the jar of the Visits Service listening for a debugger on port 5005. | The project declares no debug configuration; JDWP is the documented way to attach a debugger to a JVM, added to the java -jar the script starts the module with. | yes | scripts/run_all.sh:39, scripts/run_all.sh:96, pom.xml:30 | not measured |  |
| debug | org.springframework.samples.petclinic.vets:spring-petclinic-vets-service | . | java, -agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=*:5005, -jar, "${jar}", --server.port="${port}" | proposal | proposto | Starts the jar of the Vets Service listening for a debugger on port 5005. | The project declares no debug configuration; JDWP is the documented way to attach a debugger to a JVM, added to the java -jar the script starts the module with. | yes | scripts/run_all.sh:39, scripts/run_all.sh:97, pom.xml:30 | not measured |  |
| debug | org.springframework.samples.petclinic.genai:spring-petclinic-genai-service | . | java, -agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=*:5005, -jar, "${jar}", --server.port="${port}" | proposal | proposto | Starts the jar of the GenAI Service listening for a debugger on port 5005. | The project declares no debug configuration; JDWP is the documented way to attach a debugger to a JVM, added to the java -jar the script starts the module with. | yes | scripts/run_all.sh:39, scripts/run_all.sh:98, pom.xml:30 | not measured |  |
| debug | org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | . | java, -agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=*:5005, -jar, "${jar}", --server.port="${port}" | proposal | proposto | Starts the jar of the API Gateway listening for a debugger on port 5005. | The project declares no debug configuration; JDWP is the documented way to attach a debugger to a JVM, added to the java -jar the script starts the module with. | yes | scripts/run_all.sh:39, scripts/run_all.sh:99, pom.xml:30 | not measured | It is for the gateway's Java code, not for the front end in the browser. |
| debug | org.springframework.samples.petclinic.admin:spring-petclinic-admin-server | . | java, -agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=*:5005, -jar, "${jar}", --server.port="${port}" | proposal | proposto | Starts the jar of the Admin Server listening for a debugger on port 5005. | The project declares no debug configuration; JDWP is the documented way to attach a debugger to a JVM, added to the java -jar the script starts the module with. | yes | scripts/run_all.sh:39, scripts/run_all.sh:100, pom.xml:30 | not measured |  |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CONFIG_SERVER_URL | The address of the Config Server every service imports its configuration from; without it, http://localhost:8888/. | no | org.springframework.samples.petclinic.admin:spring-petclinic-admin-server, org.springframework.samples.petclinic.api:spring-petclinic-api-gateway, org.springframework.samples.petclinic.client:spring-petclinic-customers-service, org.springframework.samples.petclinic.discovery:spring-petclinic-discovery-server, org.springframework.samples.petclinic.genai:spring-petclinic-genai-service, org.springframework.samples.petclinic.vets:spring-petclinic-vets-service, org.springframework.samples.petclinic.visits:spring-petclinic-visits-service | starts | spring-petclinic-admin-server/src/main/resources/application.yml:5, spring-petclinic-api-gateway/src/main/resources/application.yml:5, spring-petclinic-customers-service/src/main/resources/application.yml:5, spring-petclinic-discovery-server/src/main/resources/application.yml:5, spring-petclinic-genai-service/src/main/resources/application.yml:9, spring-petclinic-vets-service/src/main/resources/application.yml:5, spring-petclinic-visits-service/src/main/resources/application.yml:5 | no | spring-petclinic-customers-service/src/main/resources/application.yml:5 |  |  |
| SPRING_PROFILES_ACTIVE | The active Spring profiles: docker in the images makes seven services import from http://config-server:8888, native switches Config Server to the local folder, mysql selects MySQL, and chaos-monkey enables Chaos Monkey. | no | org.springframework.samples.petclinic.admin:spring-petclinic-admin-server, org.springframework.samples.petclinic.api:spring-petclinic-api-gateway, org.springframework.samples.petclinic.config:spring-petclinic-config-server, org.springframework.samples.petclinic.client:spring-petclinic-customers-service, org.springframework.samples.petclinic.discovery:spring-petclinic-discovery-server, org.springframework.samples.petclinic.genai:spring-petclinic-genai-service, org.springframework.samples.petclinic.vets:spring-petclinic-vets-service, org.springframework.samples.petclinic.visits:spring-petclinic-visits-service | starts | spring-petclinic-admin-server/src/main/resources/application.yml:12, spring-petclinic-api-gateway/src/main/resources/application.yml:52, spring-petclinic-config-server/src/main/resources/application.yml:10, spring-petclinic-customers-service/src/main/resources/application.yml:12, spring-petclinic-discovery-server/src/main/resources/application.yml:19, spring-petclinic-genai-service/src/main/resources/application.yml:44, spring-petclinic-vets-service/src/main/resources/application.yml:15, spring-petclinic-vets-service/src/main/java/org/springframework/samples/petclinic/vets/system/CacheConfig.java:28, spring-petclinic-visits-service/src/main/resources/application.yml:12 | no |  | `[{"where": "dockerfile", "at": "docker/Dockerfile:14", "how": "literal"}, {"where": "docs", "at": "README.md:174", "how": "literal"}]` |  |
| GIT_REPO | The local folder with a copy of the configuration repository, used by the Config Server only with the profile native. | no | org.springframework.samples.petclinic.config:spring-petclinic-config-server | starts | spring-petclinic-config-server/src/main/resources/application.yml:11 | no |  | `[{"where": "docs", "at": "README.md:31", "how": "literal"}]` | configuration read from a local folder, with the profile native |
| OPENAI_API_KEY | The OpenAI key the GenAI Service calls the model with. | yes | org.springframework.samples.petclinic.genai:spring-petclinic-genai-service | starts | spring-petclinic-genai-service/src/main/resources/application.yml:25, docker-compose.yml:85 | no | spring-petclinic-genai-service/src/main/resources/application.yml:25 | `[{"where": "compose", "at": "docker-compose.yml:85", "how": "reference"}, {"where": "docs", "at": "README.md:136", "how": "literal"}]` | assistant with an OpenAI account of one's own |
| AZURE_OPENAI_KEY | The Azure OpenAI key, read only by the Azure starter, which is a comment in the pom. | yes | org.springframework.samples.petclinic.genai:spring-petclinic-genai-service | starts | spring-petclinic-genai-service/src/main/resources/application.yml:17, docker-compose.yml:86 | no |  | `[{"where": "compose", "at": "docker-compose.yml:86", "how": "reference"}, {"where": "docs", "at": "README.md:141", "how": "literal"}]` | Azure OpenAI model, not connected at this commit |
| AZURE_OPENAI_ENDPOINT | The address of the Azure OpenAI resource, read only by the Azure starter, which is a comment in the pom. | no | org.springframework.samples.petclinic.genai:spring-petclinic-genai-service | starts | spring-petclinic-genai-service/src/main/resources/application.yml:18, docker-compose.yml:87 | no |  | `[{"where": "compose", "at": "docker-compose.yml:87", "how": "reference"}, {"where": "docs", "at": "README.md:140", "how": "literal"}]` | Azure OpenAI model, not connected at this commit |
| REPOSITORY_PREFIX | The Docker registry or user the images are tagged and pushed under. | no | org.springframework.samples:spring-petclinic-microservices | release | scripts/tagImages.sh:2, scripts/pushImages.sh:2, README.md:257 | yes |  | `[{"where": "docs", "at": "README.md:247", "how": "literal"}]` |  |
| VERSION | The version the images are tagged and pushed with. | no | org.springframework.samples:spring-petclinic-microservices | release | scripts/tagImages.sh:2, scripts/pushImages.sh:2 | yes |  |  |  |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| The content of the configuration repository: the services' ports, the data source, the Eureka address, the Zipkin address, the time to live of the vets cache, the exposed actuator endpoints. | It is in spring-petclinic-microservices-config, outside ROOT: every application.yml of the project only imports the Config Server. |
| The traces the services send to Zipkin. | No line of ROOT writes it: there is the dependency spring-boot-starter-zipkin in the poms and the container tracing-server in docker-compose.yml; the address is in the external configuration. Zipkin stays an external node with no arrow from the services. |
| The Admin Server's reads of the services' actuator endpoints and its change of the log levels. | The library Spring Boot Admin makes them on the instances found in Eureka; ROOT has only @EnableAdminServer and a comment in the logback-spring.xml files. |
| Which database is active, and the connection to MySQL. | HSQLDB and the MySQL connector are both runtime dependencies; the choice belongs to the profile mysql and to the external configuration. The three internal databases declare `on` both their service (HSQLDB in memory) and MySQL. |
| Azure OpenAI as the alternative provider of the model. | The application.yml of the GenAI Service and docker-compose.yml carry its variables, but the dependency spring-ai-starter-model-azure-openai is a comment in the pom: at this commit it is not connected. |
| Where the assistant's conversation memory (ChatMemory) lives and how many messages it keeps. | The bean comes from Spring AI's auto-configuration: PetclinicChatClient receives it in its constructor and ROOT does not declare its type. |
| The call to OpenAI that turns the vets search request into a vector. | SimpleVectorStore makes it inside similaritySearch with the EmbeddingModel it received in AIBeanConfiguration: no line of ROOT writes it, so it is not an arrow. The arrow to OpenAI of the start-up load (vectorStore.add, VectorStoreController.java line 80) is drawn, because the project's own comment at lines 63 and 64 says that load spends credits of the AI provider; there too the library makes the call. |
| The screens of the Eureka dashboard and of Spring Boot Admin. | They come from the libraries, not from files of ROOT: Discovery Server and Admin Server are leaves. |
| The actuator routes (health, prometheus, chaosmonkey) of the services. | Spring Boot Actuator and Chaos Monkey offer them; which are exposed is in the external configuration. The arrows of the metrics and of the faults reach the service, not a group of routes. |
| The folder spring-petclinic-api-gateway/src/main/resources/messages. | Three message files that no code of ROOT reads: a leftover of the earlier front end, owned by no node. |
| docs/ | Documentation: four images the README uses. |
| .mvn/, mvnw, mvnw.cmd | Maven Wrapper, code of others copied into the repository. |
| .devcontainer/ | Tooling: the development environment in a container (Java 17, Maven, Docker), with no command of its own. |
| docker/ as a folder | It has no single node: docker/Dockerfile belongs to the service Docker image, docker/prometheus and docker/grafana to Monitoring. |
| README.md, CONTRIBUTING.md, LICENSE, .editorconfig, .gitattributes, .gitignore, .github/PULL_REQUEST_TEMPLATE.md | Documentation and repository settings. |
| A command that runs the JMeter plan. | The README only says the plan exists; no file starts it and the Maven build does not run it. |
| The machine or the service the containers run on. | ROOT has only Docker Compose for local use: no deployment file for a cloud or for Kubernetes. |

### Of the graph

| what | class |
| --- | --- |
| every call between services names an Eureka service id, not a host: lb://vets-service in the gateway routes, http://customers-service/ and http://visits-service/ through a load-balanced WebClient, DiscoveryClient.getInstances in genai-service. A call joins a route only by that id (the spring.application.name of the target), the method and the path; host and port exist only at run time | address_from_service_discovery |
| the front end calls /api/customer/owners and the route is /owners of customers-service: the join passes through a gateway route written in YAML (Path=/api/customer/**, StripPrefix=2), so the path of the caller and the path of the handler differ by two segments | gateway_prefix_strip |
| the run-time configuration (server ports, datasource and database profile, Eureka address, Zipkin endpoint, exposed actuator endpoints, cache settings) is in the repository spring-petclinic-microservices-config, outside the checkout: each application.yml only imports the config server | config_outside_repository |
| the path of a mapping is split between the class (@RequestMapping("/owners")) and the method (@GetMapping with no value, or "/{ownerId}"); five mappings have no leading slash (PetResource.java line 89, VisitResource.java lines 56, 67 and 72, ApiGatewayController.java line 54) and four use the wildcard * for the owner segment (PetResource.java lines 69 and 89, VisitResource.java lines 56 and 67), which the callers fill with an owner id | path_pattern |
| every request of the front end goes through request() in api/client.js, whose one fetch takes the URL and the options as parameters; the method comes from jsonRequest(method, body) spread into the options, and is GET when absent | wrapper_call |
| PetFormPage.js line 58 is one call site for two routes: the URL is a template built at line 53 with an optional /{petId} and the method is chosen by a ternary (PUT with a pet id, POST without) | computed_method_and_path |
| VisitResource has two handlers named read (lines 68 and 73): the symbol VisitResource.read is ambiguous, the route entries tell them apart by line | overloaded_handler |
| the four @Tool methods of PetclinicTools are called by the language model at run time, through Spring AI: no line of the project calls them, only defaultTools(petclinicTools) registers them, so exchange() reaches customers-service only by that registration | llm_tool_call |
| genai-service calls vets-service and writes a temporary file only when vectorstore.json is missing from the classpath; the file is tracked, so at this commit loadVetDataToVectorStoreOnStartup returns at line 60 and that code is not reached | conditional_call |
| the embedding calls to OpenAI are made inside SimpleVectorStore (similaritySearch, add) with the EmbeddingModel given at AIBeanConfiguration.java line 21: no line of the project writes them | call_inside_dependency |
| /actuator/health, /actuator/prometheus and /actuator/chaosmonkey/* have callers in the project (Prometheus configuration, start script, chaos script) and no handler: Spring Boot Actuator and Chaos Monkey provide them, and which are exposed is in the configuration repository | route_from_dependency |
| the routes of the config server (/{application}/{profile}, /application-default.yml), of the Eureka server and of Spring Boot Admin come from their libraries; the three modules have only a main class | route_from_dependency |
| the calls of Spring Boot Admin to the actuator endpoints of the registered services, and the traces sent to Zipkin, have no line in the project: a dependency and the external configuration make them | call_inside_dependency |
| the static files of the front end (/scripts/**, /css/**, /images/**, /fonts/**) are served by Spring Boot from classpath:/static without a declared route, and vue, vue-router, dompurify, marked, bootstrap and font-awesome from /webjars/** inside jars declared as Maven dependencies; the import map of index.html maps the bare module names to those URLs | implicit_static_route |
| the front end has no manifest and no unit of its own: it is plain ES modules inside the resources of the Java module of the gateway, so its files, pages and actions belong to the Maven module spring-petclinic-api-gateway | front_end_inside_back_end_module |
| the Vue components are objects with a template in a JavaScript template string: the router-links, @submit and @click of an action are inside a string, and the components are bound to tags by name in main.js (navigation-bar, chat-box, loading-spinner, load-failure, app-footer) | template_in_string |
| the client routes of vue-router (history mode) share the URL space with the server: /owners is a page of the front end and a route of customers-service, told apart only by the module and by the gateway, whose GET /** answers index.html to an HTML navigation | client_and_server_routes |
| the data shapes that cross the services are copied by hand: OwnerDetails, PetDetails, PetType and VisitDetails exist in the dto packages of the gateway and of genai-service (and PetDetails in customers-service), PetRequest in customers-service and genai-service, Vet and Specialty in vets-service and genai-service, and OwnerRequest in customers-service and again at PetclinicTools.java line 76; no shared module or schema joins them | duplicated_contract |
| with MySQL the three services create the one database petclinic and visits.pet_id has a foreign key to pets, a table of customers-service; with HSQLDB each service has its own in-memory database and no such link | shared_database |
| genai-service declares spring-boot-starter-data-jpa, hsqldb, mysql-connector-j, the gateway starter, resilience4j, caffeine, cache-api and jakarta.xml.bind-api and has no entity, repository, gateway route, cache, circuit breaker or JAXB usage: declared and unused | unused_dependency |
| CacheConfig enables caching only with the profile production, and the chaos-monkey profile of the start script replaces it: whether GET /vets is cached depends on the active profile | profile_dependent |
| the JMeter plan calls ten gateway routes and is run by nothing in the project; its callers are listed with the kind load test plan | test_plan_not_run |
| spring-petclinic-api-gateway/src/main/resources/messages holds three message files that no code of the project reads | unused_resource |
| visits-service sets docker.exposed.port where every other module sets docker.image.exposed.port, and docker-compose.yml maps 8081 to 8084 while four images expose 8081: the ports really served come from the configuration repository or from --server.port | inconsistent_declaration |
| the chat memory is one bean for the whole service: PetclinicChatClient sets no conversation id, so which messages a caller's request sees cannot be read from the project | store_inside_dependency |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| org.springframework.samples:spring-petclinic-microservices | The root module is not started. | It is the aggregator and parent pom, with packaging pom and no source; only the containers of Grafana, Prometheus and Zipkin start from here. | not_started |
| org.springframework.samples.petclinic.admin:spring-petclinic-admin-server | The Admin Server has no tests. | The module has no folder src/test. | no_tests |
| org.springframework.samples.petclinic.genai:spring-petclinic-genai-service | The GenAI Service has no tests. | The module has no folder src/test, though its pom declares the test dependencies. | no_tests |
| org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | The front end has no interface tests and no JavaScript tests. | No runner for the browser or for the Vue modules: the gateway's tests are Java and prove only that index.html is served. | no_ui_tests |
| org.springframework.samples.petclinic.admin:spring-petclinic-admin-server | The interface of the Admin Server has no tests. | Its screens come from the library Spring Boot Admin and the module has no tests. | no_ui_tests |
| org.springframework.samples.petclinic.config:spring-petclinic-config-server | The help page of the Config Server has no interface tests. | The module's only test loads the context. | no_ui_tests |
| org.springframework.samples:spring-petclinic-microservices | The dashboard Spring Petclinic Metrics has no tests. | It is a JSON file loaded into Grafana. | no_ui_tests |
| org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | No debug configuration for the front end. | The ES modules run in the browser with no build: there is no command, only the browser's own tools. For the Java modules there is no .vscode/launch.json and no script with JDWP: the debug entries are proposals. | no_debug |
| org.springframework.samples.petclinic.client:spring-petclinic-customers-service | The port of the Customers Service started with spring-boot:run. | The external configuration gives it; the README says a random port, to be read in Eureka (line 23). | port_not_declared |
| org.springframework.samples.petclinic.vets:spring-petclinic-vets-service | The port of the Vets Service started with spring-boot:run. | The external configuration gives it; the README says a random port, to be read in Eureka (line 23). | port_not_declared |
| org.springframework.samples.petclinic.visits:spring-petclinic-visits-service | The port of the Visits Service started with spring-boot:run. | The external configuration gives it; the README says a random port, to be read in Eureka (line 23). | port_not_declared |
| org.springframework.samples.petclinic.genai:spring-petclinic-genai-service | The port of the GenAI Service started with spring-boot:run. | The external configuration gives it; the README says a random port, to be read in Eureka (line 23). | port_not_declared |
|  | The ports the services start on from spring-boot:run (8761 Discovery Server, 8080 API Gateway, 9090 Admin Server, random for the other four), the data source, the Eureka address and the Zipkin address. | They are in the repository spring-petclinic-microservices-config, which the Config Server reads from GitHub: in the project only the README, the start script and Docker Compose write the ports. | outside_repository |
| org.springframework.samples.petclinic.config:spring-petclinic-config-server | The Config Server reads the configuration from a repository on GitHub, and the configuration of its test names the same repository. | Without the network it needs the profile native with GIT_REPO on a local copy of the configuration repository, which is not in the checkout. | outside_repository |
| org.springframework.samples:spring-petclinic-microservices | ./scripts/stop_all.sh (stops the Java processes and the containers); scripts/tagImages.sh and scripts/pushImages.sh, and mvn clean install -Dmaven.test.skip -P buildDocker with --push on two platforms at README line 257 (release of the images); ./scripts/chaos/call_chaos.sh (turns Chaos Monkey on in a started service); docker run of a MySQL at README line 159 and docker pull of an image at line 235. | Declared commands that neither test, start, build, prepare nor debug a module. The README line that starts MySQL carries a sample password, which is not copied here. | other_kind |
| org.springframework.samples.petclinic.api:spring-petclinic-api-gateway | The command that runs the JMeter plan spring-petclinic-api-gateway/src/test/jmeter/petclinic_test_plan.jmx. | The README only says the plan exists (line 184): no file writes a command that runs it and the Maven build does not start it. | not_established |
| org.springframework.samples.petclinic.genai:spring-petclinic-genai-service | spring-petclinic-genai-service/src/main/resources/application.yml line 25 writes a fallback value for the OpenAI key. | It is the value used when OPENAI_API_KEY is missing; the README presents it as a public and limited demonstration key. The value is not copied. | secret_in_source |
| org.springframework.samples.petclinic.genai:spring-petclinic-genai-service | Whether the assistant answers without an OpenAI key of one's own. | It depends on the fallback demonstration key and on its quota, which only a run with the network can tell; the service starts anyway. | not_established |
|  | The system has no login at all. | Neither the front end nor the services' routes ask for an identity; Eureka, Spring Boot Admin and the Config Server are open and Grafana has anonymous access as administrator (docker/grafana/grafana.ini). | no_login |
