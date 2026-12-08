# PetClinic (`spring-petclinic`)

Written by `python tests/references/case_pages.py` from the references in `examples/spring-petclinic/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/spring-projects/spring-petclinic |
| commit | 500158f732419217507c7656904b8e6aa1bcc0d6 |
| licence | Apache-2.0 |
| why | Spring Boot sample declared twice, by Maven and by Gradle in the same root, with three databases chosen by profile |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 37 |
| flows | 21 |
| flow steps | 94 |
| modules | 1 |
| entry points | 95 |
| routes joined to callers | 106 |
| external calls | 9 |
| stores | 11 |
| declared commands | 26 |
| proposed commands | 7 |
| environment variables | 28 |
| of which secret | 6 |
| logins | 0 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PetClinic | altro |  |  |  | Spring's sample application for a veterinary clinic: owners, their pets, the visits of each pet and the list of veterinarians, served as web pages by one Spring Boot process. | . | `[{"at": "README.md:1", "has": "Spring PetClinic Sample Application"}, {"at": "pom.xml:15", "has": "<name>petclinic</name>"}]` |  |  |  |  |  |  |
| Web application | applicazione |  | PetClinic |  | The Spring Boot application: Spring MVC controllers that render Thymeleaf pages, declared twice, by pom.xml for Maven and by build.gradle for Gradle, over the same sources. | src/main, src/test, pom.xml, build.gradle, settings.gradle | `[{"at": "src/main/java/org/springframework/samples/petclinic/PetClinicApplication.java:28", "has": "@SpringBootApplication"}, {"at": "pom.xml:64", "has": "spring-boot-starter-webmvc"}, {"at": "build.gradle:37", "has": "spring-boot-starter-webmvc"}]` |  |  |  |  |  |  |
| Database | database |  | PetClinic | H2, Mysql, Postgres | The clinic's relational database, seven tables written once per dialect; the property `database` picks the scripts and the Spring profile picks the server: H2 in memory by default, MySQL with the profile mysql, PostgreSQL with the profile postgres. | src/main/resources/db, src/main/resources/application.properties, src/main/resources/application-mysql.properties, src/main/resources/application-postgres.properties | `[{"at": "src/main/resources/application.properties:2", "has": "database=h2"}, {"at": "src/main/resources/application.properties:3", "has": "classpath*:db/${database}/schema.sql"}, {"at": "src/main/resources/application-mysql.properties:2", "has": "database=mysql"}, {"at": "src/main/resources/application-postgres.properties:2", "has": "database=postgres"}]` |  |  |  |  |  |  |
| Owner | entità |  | Database | Database | A pet owner: first and last name, address, city, a ten-digit telephone, and the pets that belong to them. | src/main/java/org/springframework/samples/petclinic/owner/Owner.java, src/main/java/org/springframework/samples/petclinic/owner/OwnerRepository.java, store:petclinic/owners | `[{"at": "src/main/java/org/springframework/samples/petclinic/owner/Owner.java:49", "has": "@Table(name = \"owners\")"}, {"at": "src/main/resources/db/h2/schema.sql:36", "has": "CREATE TABLE owners"}]` |  |  |  |  |  |  |
| Pet | entità |  | Database | Database | A pet of an owner: name (unique for that owner), birth date, type and its visits. | src/main/java/org/springframework/samples/petclinic/owner/Pet.java, store:petclinic/pets | `[{"at": "src/main/java/org/springframework/samples/petclinic/owner/Pet.java:45", "has": "@Table(name = \"pets\")"}, {"at": "src/main/resources/db/h2/schema.sql:46", "has": "CREATE TABLE pets"}]` |  |  |  |  |  |  |
| Pet type | entità |  | Database | Database | A kind of pet (cat, dog, ...): reference data that only the seed scripts write. | src/main/java/org/springframework/samples/petclinic/owner/PetType.java, src/main/java/org/springframework/samples/petclinic/owner/PetTypeRepository.java, store:petclinic/types | `[{"at": "src/main/java/org/springframework/samples/petclinic/owner/PetType.java:27", "has": "@Table(name = \"types\")"}, {"at": "src/main/resources/db/h2/schema.sql:30", "has": "CREATE TABLE types"}]` |  |  |  |  |  |  |
| Visit | entità |  | Database | Database | A visit of a pet: date and description. | src/main/java/org/springframework/samples/petclinic/owner/Visit.java, store:petclinic/visits | `[{"at": "src/main/java/org/springframework/samples/petclinic/owner/Visit.java:36", "has": "@Table(name = \"visits\")"}, {"at": "src/main/resources/db/h2/schema.sql:58", "has": "CREATE TABLE visits"}]` |  |  |  |  |  |  |
| Vet | entità |  | Database | Database | A veterinarian with their specialties (join table vet_specialties): reference data that only the seed scripts write. | src/main/java/org/springframework/samples/petclinic/vet/Vet.java, src/main/java/org/springframework/samples/petclinic/vet/VetRepository.java, store:petclinic/vets, store:petclinic/vet_specialties | `[{"at": "src/main/java/org/springframework/samples/petclinic/vet/Vet.java:44", "has": "@Table(name = \"vets\")"}, {"at": "src/main/java/org/springframework/samples/petclinic/vet/Vet.java:48", "has": "@JoinTable(name = \"vet_specialties\""}, {"at": "src/main/resources/db/h2/schema.sql:10", "has": "CREATE TABLE vets"}]` |  |  |  |  |  |  |
| Specialty | entità |  | Database | Database | A veterinary specialty (radiology, surgery, dentistry): reference data that only the seed scripts write. | src/main/java/org/springframework/samples/petclinic/vet/Specialty.java, store:petclinic/specialties | `[{"at": "src/main/java/org/springframework/samples/petclinic/vet/Specialty.java:29", "has": "@Table(name = \"specialties\")"}, {"at": "src/main/resources/db/h2/schema.sql:17", "has": "CREATE TABLE specialties"}]` |  |  |  |  |  |  |
| Welcome | schermata |  | Web application | Browser | The home page: the word Welcome and a picture of pets, under the menu every page has. | src/main/resources/templates/welcome.html | `[{"at": "src/main/resources/templates/welcome.html:7", "has": "#{welcome}"}, {"at": "src/main/java/org/springframework/samples/petclinic/system/WelcomeController.java:27", "has": "return \"welcome\""}]` |  |  |  |  |  |  |
| Find Owners | schermata |  | Web application | Browser | The search form by last name, with the link Add Owner. | src/main/resources/templates/owners/findOwners.html | `[{"at": "src/main/resources/templates/owners/findOwners.html:7", "has": "#{findOwners}"}, {"at": "src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:91", "has": "return \"owners/findOwners\""}]` |  |  |  |  |  |  |
| Owners | schermata |  | Web application | Browser | The paged list of the owners a search found, five per page, each with address, city, telephone and pets. | src/main/resources/templates/owners/ownersList.html | `[{"at": "src/main/resources/templates/owners/ownersList.html:7", "has": "#{owners}"}, {"at": "src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:138", "has": "return \"owners/ownersList\""}]` |  |  |  |  |  |  |
| Owner Information | schermata |  | Web application | Browser | One owner with their pets and the visits of each pet, and the links Edit Owner, Add New Pet, Edit Pet and Add Visit; above them the message of the action just done, which a script hides after three seconds. | src/main/resources/templates/owners/ownerDetails.html | `[{"at": "src/main/resources/templates/owners/ownerDetails.html:7", "has": "#{ownerInformation}"}, {"at": "src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:180", "has": "new ModelAndView(\"owners/ownerDetails\")"}]` |  |  |  |  |  |  |
| Owner form | schermata |  | Web application | Browser | The form titled Owner, the same for a new owner (button Add Owner) and for an existing one (button Update Owner). | src/main/resources/templates/owners/createOrUpdateOwnerForm.html | `[{"at": "src/main/resources/templates/owners/createOrUpdateOwnerForm.html:8", "has": "id=\"add-owner-form\""}, {"at": "src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:51", "has": "\"owners/createOrUpdateOwnerForm\""}]` |  |  |  |  |  |  |
| Pet form | schermata |  | Web application | Browser | The form titled New Pet or Pet: name, birth date and type of a pet of the owner shown, with the button Add Pet or Update Pet. | src/main/resources/templates/pets/createOrUpdatePetForm.html | `[{"at": "src/main/resources/templates/pets/createOrUpdatePetForm.html:9", "has": "#{pet}"}, {"at": "src/main/java/org/springframework/samples/petclinic/owner/PetController.java:51", "has": "\"pets/createOrUpdatePetForm\""}]` |  |  |  |  |  |  |
| New Visit | schermata |  | Web application | Browser | The form that books a visit for a pet (date from tomorrow on, description), above the table of its previous visits. | src/main/resources/templates/pets/createOrUpdateVisitForm.html | `[{"at": "src/main/resources/templates/pets/createOrUpdateVisitForm.html:8", "has": "#{new}"}, {"at": "src/main/java/org/springframework/samples/petclinic/owner/VisitController.java:92", "has": "return \"pets/createOrUpdateVisitForm\""}]` |  |  |  |  |  |  |
| Veterinarians | schermata |  | Web application | Browser | The paged list of the veterinarians with their specialties, five per page. | src/main/resources/templates/vets/vetList.html | `[{"at": "src/main/resources/templates/vets/vetList.html:7", "has": "#{vets}"}, {"at": "src/main/java/org/springframework/samples/petclinic/vet/VetController.java:62", "has": "return \"vets/vetList\""}]` |  |  |  |  |  |  |
| Something happened... | schermata |  | Web application | Browser | The error page: a line for the status (404, 500, any other) and the model's `message` (no configuration file of the project turns the exception's text on, only a test does). | src/main/resources/templates/error.html | `[{"at": "src/main/resources/templates/error.html:8", "has": "#{somethingHappened}"}, {"at": "src/main/resources/messages/messages.properties:30", "has": "somethingHappened=Something happened..."}]` |  |  |  |  |  |  |
| Owner routes | servizio o API |  | Web application |  | The routes that search, show, create and update an owner. | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java | `[{"at": "src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:94", "has": "@GetMapping(\"/owners\")"}, {"at": "src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:153", "has": "@PostMapping(\"/owners/{ownerId}/edit\")"}]` | GET /owners/new, POST /owners/new, GET /owners/find, GET /owners, GET /owners/{ownerId}/edit, POST /owners/{ownerId}/edit, GET /owners/{ownerId} |  |  |  |  |  |
| Pet routes | servizio o API |  | Web application |  | The routes that add a pet to an owner and update it, with the validator of the pet and the formatter that turns the chosen type's name into a pet type. | src/main/java/org/springframework/samples/petclinic/owner/PetController.java, src/main/java/org/springframework/samples/petclinic/owner/PetValidator.java, src/main/java/org/springframework/samples/petclinic/owner/PetTypeFormatter.java | `[{"at": "src/main/java/org/springframework/samples/petclinic/owner/PetController.java:48", "has": "@RequestMapping(\"/owners/{ownerId}\")"}, {"at": "src/main/java/org/springframework/samples/petclinic/owner/PetController.java:107", "has": "@PostMapping(\"/pets/new\")"}]` | GET /owners/{ownerId}/pets/new, POST /owners/{ownerId}/pets/new, GET /owners/{ownerId}/pets/{petId}/edit, POST /owners/{ownerId}/pets/{petId}/edit |  |  |  |  |  |
| Visit routes | servizio o API |  | Web application |  | The two routes that show the visit form of a pet and book the visit. | src/main/java/org/springframework/samples/petclinic/owner/VisitController.java | `[{"at": "src/main/java/org/springframework/samples/petclinic/owner/VisitController.java:97", "has": "@PostMapping(\"/owners/{ownerId}/pets/{petId}/visits/new\")"}]` | GET /owners/{ownerId}/pets/{petId}/visits/new, POST /owners/{ownerId}/pets/{petId}/visits/new |  |  |  |  |  |
| Vet routes | servizio o API |  | Web application |  | The veterinarians as a page (/vets.html) and as data (/vets, the Vets wrapper as the response body). | src/main/java/org/springframework/samples/petclinic/vet/VetController.java, src/main/java/org/springframework/samples/petclinic/vet/Vets.java | `[{"at": "src/main/java/org/springframework/samples/petclinic/vet/VetController.java:45", "has": "@GetMapping(\"/vets.html\")"}, {"at": "src/main/java/org/springframework/samples/petclinic/vet/VetController.java:72", "has": "@GetMapping({ \"/vets\" })"}]` | GET /vets.html, GET /vets |  |  |  |  |  |
| Welcome route | servizio o API |  | Web application |  | The route of the home page. | src/main/java/org/springframework/samples/petclinic/system/WelcomeController.java | `[{"at": "src/main/java/org/springframework/samples/petclinic/system/WelcomeController.java:25", "has": "@GetMapping(\"/\")"}]` | GET / |  |  |  |  |  |
| Crash route | servizio o API |  | Web application |  | A route that always throws, to show how a failure is presented. | src/main/java/org/springframework/samples/petclinic/system/CrashController.java | `[{"at": "src/main/java/org/springframework/samples/petclinic/system/CrashController.java:31", "has": "@GetMapping(\"/oups\")"}]` | GET /oups |  |  |  |  |  |
| Actuator endpoints | servizio o API |  | Web application |  | Spring Boot Actuator's monitoring endpoints, all exposed over HTTP by one property; no handler of the project serves them. The probes /livez and /readyz exist only where SPRING_APPLICATION_JSON adds the additional health paths, as the Kubernetes manifest does. | src/main/resources/application.properties | `[{"at": "src/main/resources/application.properties:21", "has": "management.endpoints.web.exposure.include=*"}, {"at": "pom.xml:44", "has": "spring-boot-starter-actuator"}, {"at": "k8s/petclinic.yml:42", "has": "management.endpoint.health.probes.add-additional-paths"}]` | GET /livez, GET /readyz |  |  |  |  |  |
| Language selection | funzionalità |  | Web application |  | The language of the pages: English by default, changed by the request parameter lang and kept in the HTTP session; the texts are message bundles in ten languages. | src/main/java/org/springframework/samples/petclinic/system/WebConfiguration.java, src/main/resources/messages | `[{"at": "src/main/java/org/springframework/samples/petclinic/system/WebConfiguration.java:47", "has": "setParamName(\"lang\")"}, {"at": "src/main/java/org/springframework/samples/petclinic/system/WebConfiguration.java:34", "has": "new SessionLocaleResolver()"}, {"at": "src/main/resources/application.properties:16", "has": "spring.messages.basename=messages/messages"}]` |  |  |  |  |  |  |
| Vets cache | altro |  | Web application |  | The in-memory cache named vets (JCache API, Caffeine at run time) that keeps the results of the two queries of the veterinarians; the project sets no expiry. | src/main/java/org/springframework/samples/petclinic/system/CacheConfiguration.java | `[{"at": "src/main/java/org/springframework/samples/petclinic/system/CacheConfiguration.java:37", "has": "cm.createCache(\"vets\""}, {"at": "src/main/java/org/springframework/samples/petclinic/vet/VetRepository.java:45", "has": "@Cacheable(\"vets\")"}]` |  |  |  |  |  |  |
| Stylesheet | altro |  | Web application |  | The SCSS sources and the one stylesheet compiled from them and from Bootstrap's SCSS; the compiled file is committed and every page links it. | src/main/scss, src/main/resources/static/resources/css/petclinic.css | `[{"at": "pom.xml:356", "has": "<inputPath>${basedir}/src/main/scss/</inputPath>"}, {"at": "src/main/resources/templates/fragments/layout.html:14", "has": "/resources/css/petclinic.css"}]` |  |  |  |  |  |  |
| Clinic employee | attore | external |  |  | Whoever at the clinic looks up owners, records owners and pets and books visits; the application has no login and tells no role apart. |  | `[{"at": "src/main/resources/templates/fragments/layout.html:46", "has": "find owners"}]` |  | src/main/resources/templates/fragments/layout.html:46, src/main/resources/templates/owners/findOwners.html:25 |  |  |  |  |
| Developer | attore | external |  |  | Who works on the code: recompiles the stylesheet and runs the load test by hand. |  | `[{"at": "README.md:103", "has": "./mvnw package -P css"}]` |  | README.md:103, src/test/jmeter/petclinic_test_plan.jmx |  |  |  |  |
| Browser | dispositivo | external |  |  | The web browser that shows the HTML pages the server renders. |  | `[{"at": "src/main/resources/application.properties:7", "has": "spring.thymeleaf.mode=HTML"}]` |  | src/main/resources/application.properties:7, src/main/resources/templates/fragments/layout.html:10 |  |  |  |  |
| H2 | database | external |  |  | The in-memory database of the default configuration, created and filled at every start. |  | `[{"at": "src/main/resources/application.properties:2", "has": "database=h2"}, {"at": "pom.xml:78", "has": "<artifactId>h2</artifactId>"}]` |  | src/main/resources/application.properties:2, pom.xml:78, build.gradle:46 | h2 | provider | default database, in memory | embedded in the application's process, through JDBC |
| Mysql | database | external |  |  | The MySQL server the application connects to with the profile mysql. |  | `[{"at": "src/main/resources/application-mysql.properties:3", "has": "jdbc:mysql://localhost/petclinic"}, {"at": "docker-compose.yml:3", "has": "image: mysql:9.7"}]` |  | src/main/resources/application-mysql.properties:3, docker-compose.yml:3, pom.xml:88 | mysql | provider | database of the profile mysql | JDBC connection to a server, started locally by Docker Compose |
| Postgres | database | external |  |  | The PostgreSQL server the application connects to with the profile postgres. |  | `[{"at": "src/main/resources/application-postgres.properties:3", "has": "jdbc:postgresql://localhost/petclinic"}, {"at": "docker-compose.yml:15", "has": "image: postgres:18.4"}]` |  | src/main/resources/application-postgres.properties:3, docker-compose.yml:15, k8s/db.yml:44 | postgresql | provider | database of the profile postgres | JDBC connection to a server, started locally by Docker Compose and in the cluster by a Deployment |
| Kubernetes | servizio o API | external |  |  | The cluster the manifests of k8s/ are written for: a Deployment and a NodePort Service of the application, a Deployment, a Service and a Secret of the database. |  | `[{"at": "k8s/petclinic.yml:16", "has": "kind: Deployment"}, {"at": "k8s/petclinic.yml:36", "has": "value: postgres"}]` |  | k8s/petclinic.yml:16, k8s/db.yml:29 | kubernetes | provider | cluster that runs the application's image and its PostgreSQL | manifests applied with kubectl, HTTP probes on the application |
| Github Actions | servizio o API | external |  |  | Runs the three workflows: the build with Maven, the build with Gradle, and the deployment of k8s/ on a kind cluster. |  | `[{"at": ".github/workflows/maven-build.yml:29", "has": "./mvnw -B verify"}, {"at": ".github/workflows/gradle-build.yml:31", "has": "./gradlew build"}]` |  | .github/workflows/maven-build.yml:29, .github/workflows/gradle-build.yml:31, .github/workflows/deploy-and-test-cluster.yml:25 | github.actions | provider | continuous integration | workflows started by pushes and pull requests to main |
| Gitpod | altro | external |  |  | The online workspace the README offers: it builds its image from .devcontainer/Dockerfile and builds the project when the workspace is created. |  | `[{"at": ".gitpod.yml:5", "has": "init: ./mvnw install"}]` |  | .gitpod.yml:2, .gitpod.yml:5 | gitpod | provider | cloud development environment | workspace image and init task of .gitpod.yml |

## 4. Flows

### Home page display

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Clinic employee, Welcome route, Welcome |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Clinic employee | menu item Home |

**Effects**

| node | what |
| --- | --- |
| Welcome | the home page shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Clinic employee | Welcome route | click on Home in the menu of any page: GET / | attiva | src/main/resources/templates/fragments/layout.html:41 | menuItem ('/','home' |
| 2 | Welcome route | Welcome | the view welcome | trasferisce | src/main/java/org/springframework/samples/petclinic/system/WelcomeController.java:27 | return "welcome" |

### Owner search

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Clinic employee, Find Owners, Owner routes, Owner, Owners, Owner Information |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Clinic employee | menu item Find Owners, then button Find Owner of the form |

**Effects**

| node | what |
| --- | --- |
| Owners | the owners found, shown five per page |
| Owner Information | the owner shown, when the search finds exactly one |
| Find Owners | the form again with has not been found |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Clinic employee | Owner routes | click on Find Owners in the menu of any page: GET /owners/find | attiva | src/main/resources/templates/fragments/layout.html:46 | '/owners/find' |
| 2 | Owner routes | Find Owners | empty search form | trasferisce | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:91 | return "owners/findOwners" |
| 3 | Clinic employee | Find Owners | last name, or nothing for every owner, and a click on Find Owner | attiva | src/main/resources/templates/owners/findOwners.html:25 | type="submit" |
| 4 | Find Owners | Owner routes | GET /owners with lastName | chiama | src/main/resources/templates/owners/findOwners.html:9 | th:action="@{/owners}" |
| 5 | Owner | Owner routes | owners whose last name starts with the text, five per page | legge | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:145 | owners.findByLastNameStartingWith(lastname, pageable) |
| 6 | Owner routes | Owners | page of the owners found, when more than one | trasferisce | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:138 | return "owners/ownersList" |
| 7 | Owners | Owner routes | GET /owners with another page number | chiama | src/main/resources/templates/owners/ownersList.html:35 | '/owners?page=' |
| 8 | Owner routes | Owner Information | redirect to the only owner found | trasferisce | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:125 | return "redirect:/owners/" + owner.getId() |
| 9 | Owner routes | Find Owners | the error not found on the last name, when none matches | trasferisce | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:119 | return "owners/findOwners" |

### Owner registration

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Clinic employee, Find Owners, Owner routes, Owner form, Owner, Owner Information |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Clinic employee | link Add Owner of Find Owners, then button Add Owner of the form |

**Effects**

| node | what |
| --- | --- |
| Owner | a new row of owners |
| Owner Information | the new owner shown with New Owner Created |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Clinic employee | Find Owners | click on Add Owner | attiva | src/main/resources/templates/owners/findOwners.html:29 | th:href="@{/owners/new}" |
| 2 | Find Owners | Owner routes | GET /owners/new | chiama | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:72 | @GetMapping("/owners/new") |
| 3 | Owner routes | Owner form | empty owner form | trasferisce | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:74 | return VIEWS_OWNER_CREATE_OR_UPDATE_FORM |
| 4 | Clinic employee | Owner form | first name, last name, address, city, telephone and a click on Add Owner | attiva | src/main/resources/templates/owners/createOrUpdateOwnerForm.html:18 | #{addOwner} |
| 5 | Owner form | Owner routes | POST /owners/new with the owner's fields | chiama | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:77 | @PostMapping("/owners/new") |
| 6 | Owner routes | Owner | the new owner | scrive | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:84 | this.owners.save(owner) |
| 7 | Owner routes | Owner Information | redirect to the new owner with the message New Owner Created | trasferisce | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:86 | return "redirect:/owners/" + owner.getId() |

### Owner update

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Clinic employee, Owner Information, Owner routes, Owner, Owner form |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Clinic employee | link Edit Owner of Owner Information, then button Update Owner of the form |

**Effects**

| node | what |
| --- | --- |
| Owner | the row of the owner changed |
| Owner Information | the owner shown with Owner Values Updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Clinic employee | Owner Information | click on Edit Owner | attiva | src/main/resources/templates/owners/ownerDetails.html:36 | __/edit} |
| 2 | Owner Information | Owner routes | GET /owners/{ownerId}/edit | chiama | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:148 | @GetMapping("/owners/{ownerId}/edit") |
| 3 | Owner | Owner routes | the owner by id | legge | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:67 | this.owners.findById(ownerId) |
| 4 | Owner routes | Owner form | form filled with the owner | trasferisce | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:150 | return VIEWS_OWNER_CREATE_OR_UPDATE_FORM |
| 5 | Clinic employee | Owner form | changed fields and a click on Update Owner | attiva | src/main/resources/templates/owners/createOrUpdateOwnerForm.html:18 | #{updateOwner} |
| 6 | Owner form | Owner routes | POST /owners/{ownerId}/edit with the owner's fields | chiama | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:153 | @PostMapping("/owners/{ownerId}/edit") |
| 7 | Owner routes | Owner | the owner's new values | scrive | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:168 | this.owners.save(owner) |
| 8 | Owner routes | Owner Information | redirect to the owner with the message Owner Values Updated | trasferisce | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:170 | return "redirect:/owners/{ownerId}" |

### Owner information display

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Clinic employee, Owners, Owner routes, Owner, Pet, Pet type, Visit, Owner Information |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Clinic employee | the name of an owner in Owners |

**Effects**

| node | what |
| --- | --- |
| Owner Information | the owner, their pets and the visits of each pet shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Clinic employee | Owners | click on the name of an owner | attiva | src/main/resources/templates/owners/ownersList.html:22 | th:href="@{/owners/__${owner.id}__}" |
| 2 | Owners | Owner routes | GET /owners/{ownerId} | chiama | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:178 | @GetMapping("/owners/{ownerId}") |
| 3 | Owner | Owner routes | the owner by id | legge | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:181 | this.owners.findById(ownerId) |
| 4 | Pet | Owner | the owner's pets, loaded with the owner | legge | src/main/java/org/springframework/samples/petclinic/owner/Owner.java:67 | fetch = FetchType.EAGER |
| 5 | Pet type | Pet | the type of each pet | legge | src/main/java/org/springframework/samples/petclinic/owner/Pet.java:53 | @JoinColumn(name = "type_id") |
| 6 | Visit | Pet | the visits of each pet, by date | legge | src/main/java/org/springframework/samples/petclinic/owner/Pet.java:56 | fetch = FetchType.EAGER |
| 7 | Owner routes | Owner Information | the owner with pets and visits | trasferisce | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:180 | new ModelAndView("owners/ownerDetails") |

### Pet registration

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Clinic employee, Owner Information, Pet routes, Pet type, Owner, Pet form, Pet |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Clinic employee | link Add New Pet of Owner Information, then button Add Pet of the form |

**Effects**

| node | what |
| --- | --- |
| Pet | a new row of pets for the owner |
| Owner Information | the owner shown with New Pet has been Added |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Clinic employee | Owner Information | click on Add New Pet | attiva | src/main/resources/templates/owners/ownerDetails.html:38 | __/pets/new} |
| 2 | Owner Information | Pet routes | GET /owners/{ownerId}/pets/new | chiama | src/main/java/org/springframework/samples/petclinic/owner/PetController.java:100 | @GetMapping("/pets/new") |
| 3 | Owner | Pet routes | the owner by id | legge | src/main/java/org/springframework/samples/petclinic/owner/PetController.java:69 | this.owners.findById(ownerId) |
| 4 | Pet type | Pet routes | the pet types, by name, for the select | legge | src/main/java/org/springframework/samples/petclinic/owner/PetController.java:64 | this.types.findPetTypes() |
| 5 | Pet routes | Pet form | empty pet form with the owner and the types | trasferisce | src/main/java/org/springframework/samples/petclinic/owner/PetController.java:104 | return VIEWS_PETS_CREATE_OR_UPDATE_FORM |
| 6 | Clinic employee | Pet form | name, birth date, type and a click on Add Pet | attiva | src/main/resources/templates/pets/createOrUpdatePetForm.html:26 | 'Add Pet' |
| 7 | Pet form | Pet routes | POST /owners/{ownerId}/pets/new with the pet's fields | chiama | src/main/java/org/springframework/samples/petclinic/owner/PetController.java:107 | @PostMapping("/pets/new") |
| 8 | Pet routes | Pet | the new pet, saved through its owner | scrive | src/main/java/org/springframework/samples/petclinic/owner/PetController.java:126 | this.owners.saveAndFlush(owner) |
| 9 | Pet routes | Owner Information | redirect to the owner with the message New Pet has been Added | trasferisce | src/main/java/org/springframework/samples/petclinic/owner/PetController.java:136 | return "redirect:/owners/{ownerId}" |

### Pet update

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Clinic employee, Owner Information, Pet routes, Owner, Pet type, Pet form, Pet |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Clinic employee | link Edit Pet of Owner Information, then button Update Pet of the form |

**Effects**

| node | what |
| --- | --- |
| Pet | the row of the pet changed |
| Owner Information | the owner shown with Pet details has been edited |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Clinic employee | Owner Information | click on Edit Pet | attiva | src/main/resources/templates/owners/ownerDetails.html:72 | #{editPet} |
| 2 | Owner Information | Pet routes | GET /owners/{ownerId}/pets/{petId}/edit | chiama | src/main/java/org/springframework/samples/petclinic/owner/PetController.java:139 | @GetMapping("/pets/{petId}/edit") |
| 3 | Owner | Pet routes | the owner and, among their pets, the one to edit | legge | src/main/java/org/springframework/samples/petclinic/owner/PetController.java:83 | this.owners.findById(ownerId) |
| 4 | Pet type | Pet routes | the pet types, by name, for the select | legge | src/main/java/org/springframework/samples/petclinic/owner/PetController.java:64 | this.types.findPetTypes() |
| 5 | Pet routes | Pet form | form filled with the pet | trasferisce | src/main/java/org/springframework/samples/petclinic/owner/PetController.java:141 | return VIEWS_PETS_CREATE_OR_UPDATE_FORM |
| 6 | Clinic employee | Pet form | changed fields and a click on Update Pet | attiva | src/main/resources/templates/pets/createOrUpdatePetForm.html:26 | 'Update Pet' |
| 7 | Pet form | Pet routes | POST /owners/{ownerId}/pets/{petId}/edit with the pet's fields | chiama | src/main/java/org/springframework/samples/petclinic/owner/PetController.java:144 | @PostMapping("/pets/{petId}/edit") |
| 8 | Pet routes | Pet | the pet's new name, birth date and type, saved through its owner | scrive | src/main/java/org/springframework/samples/petclinic/owner/PetController.java:199 | this.owners.saveAndFlush(owner) |
| 9 | Pet routes | Owner Information | redirect to the owner with the message Pet details has been edited | trasferisce | src/main/java/org/springframework/samples/petclinic/owner/PetController.java:178 | return "redirect:/owners/{ownerId}" |

### Visit booking

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Clinic employee, Owner Information, Visit routes, Owner, New Visit, Visit |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Clinic employee | link Add Visit of Owner Information, then button Add Visit of the form |

**Effects**

| node | what |
| --- | --- |
| Visit | a new row of visits for the pet |
| Owner Information | the owner shown with Your visit has been booked |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Clinic employee | Owner Information | click on Add Visit beside a pet | attiva | src/main/resources/templates/owners/ownerDetails.html:73 | __/visits/new} |
| 2 | Owner Information | Visit routes | GET /owners/{ownerId}/pets/{petId}/visits/new | chiama | src/main/java/org/springframework/samples/petclinic/owner/VisitController.java:90 | @GetMapping("/owners/{ownerId}/pets/{petId}/visits/new") |
| 3 | Owner | Visit routes | the owner, the pet among their pets and its previous visits | legge | src/main/java/org/springframework/samples/petclinic/owner/VisitController.java:66 | owners.findById(ownerId) |
| 4 | Visit routes | New Visit | the pet, its owner and the first date allowed, tomorrow | trasferisce | src/main/java/org/springframework/samples/petclinic/owner/VisitController.java:92 | return "pets/createOrUpdateVisitForm" |
| 5 | Clinic employee | New Visit | date, description and a click on Add Visit | attiva | src/main/resources/templates/pets/createOrUpdateVisitForm.html:39 | #{addVisit} |
| 6 | New Visit | Visit routes | POST /owners/{ownerId}/pets/{petId}/visits/new with date and description | chiama | src/main/java/org/springframework/samples/petclinic/owner/VisitController.java:97 | @PostMapping("/owners/{ownerId}/pets/{petId}/visits/new") |
| 7 | Visit routes | Visit | the visit, saved through the owner of the pet | scrive | src/main/java/org/springframework/samples/petclinic/owner/VisitController.java:109 | this.owners.save(owner) |
| 8 | Visit routes | Owner Information | redirect to the owner with the message Your visit has been booked | trasferisce | src/main/java/org/springframework/samples/petclinic/owner/VisitController.java:111 | return "redirect:/owners/{ownerId}" |

### Veterinarian list

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Clinic employee, Vet routes, Vet, Specialty, Veterinarians |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Clinic employee | menu item Veterinarians |

**Effects**

| node | what |
| --- | --- |
| Veterinarians | the veterinarians and their specialties shown, five per page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Clinic employee | Vet routes | click on Veterinarians in the menu of any page: GET /vets.html | attiva | src/main/resources/templates/fragments/layout.html:51 | '/vets.html' |
| 2 | Vet | Vet routes | one page of five veterinarians | legge | src/main/java/org/springframework/samples/petclinic/vet/VetController.java:69 | vetRepository.findAll(pageable) |
| 3 | Specialty | Vet | the specialties of each veterinarian, loaded with it | legge | src/main/java/org/springframework/samples/petclinic/vet/Vet.java:47 | @ManyToMany(fetch = FetchType.EAGER) |
| 4 | Vet routes | Veterinarians | the page of veterinarians and the page count | trasferisce | src/main/java/org/springframework/samples/petclinic/vet/VetController.java:62 | return "vets/vetList" |
| 5 | Veterinarians | Vet routes | GET /vets.html with another page number | chiama | src/main/resources/templates/vets/vetList.html:30 | '/vets.html?page=__${i}__' |

### Veterinarian list as data

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Vet routes, Vet, Specialty |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Vet routes | GET /vets |

**Effects**

| node | what |
| --- | --- |
| Vet routes | the Vets object returned as the body of the response |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Vet | Vet routes | every veterinarian | legge | src/main/java/org/springframework/samples/petclinic/vet/VetController.java:77 | this.vetRepository.findAll() |
| 2 | Specialty | Vet | the specialties of each veterinarian, loaded with it | legge | src/main/java/org/springframework/samples/petclinic/vet/Vet.java:47 | @ManyToMany(fetch = FetchType.EAGER) |

### Language change

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Clinic employee, Language selection |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Clinic employee | any route with ?lang=; no template has a control for it |

**Effects**

| node | what |
| --- | --- |
| Language selection | the locale kept in the session, and the pages rendered with the messages of that language |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Clinic employee | Language selection | the parameter lang on the address of any page | attiva | src/main/java/org/springframework/samples/petclinic/system/WebConfiguration.java:47 | interceptor.setParamName("lang") |

### Error page display

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Clinic employee, Crash route, Something happened... |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Clinic employee | menu item Error |

**Effects**

| node | what |
| --- | --- |
| Something happened... | the error page with the line of the status 500 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Clinic employee | Crash route | click on Error in the menu of any page: GET /oups | attiva | src/main/resources/templates/fragments/layout.html:57 | '/oups' |
| 2 | Crash route | Something happened... | the exception thrown on purpose, shown by Spring Boot's error view | trasferisce | src/main/java/org/springframework/samples/petclinic/system/CrashController.java:33 | throw new RuntimeException( |

### Veterinarian list caching

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico, dati |
| nodes | Vet routes, Vets cache, Vet |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Vet routes | GET /vets.html and GET /vets |

**Effects**

| node | what |
| --- | --- |
| Vets cache | the result kept for the following requests |
| Vet | read only when the cache has no entry |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Vet | Vet routes | the list or the page of veterinarians read from the table vets on a cache miss | legge | src/main/java/org/springframework/samples/petclinic/vet/VetRepository.java:46 | Collection<Vet> findAll() |
| 2 | Vet routes | Vets cache | the list or the page of veterinarians stored on a cache miss | scrive | src/main/java/org/springframework/samples/petclinic/vet/VetRepository.java:55 | @Cacheable("vets") |
| 3 | Vets cache | Vet routes | the list or the page of veterinarians, answered from memory after the first query | legge | src/main/java/org/springframework/samples/petclinic/vet/VetRepository.java:45 | @Cacheable("vets") |
| 4 | Vets cache | Vet | the veterinarians kept in the cache and in the table vets | stessa informazione | src/main/java/org/springframework/samples/petclinic/vet/VetRepository.java:46 | Collection<Vet> findAll() |

### Schema and sample data load

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico, dati |
| nodes | Web application, Database, H2, Mysql, Postgres |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Web application | start of the application |

**Effects**

| node | what |
| --- | --- |
| H2 | a new in-memory database with the tables and the sample rows |
| Mysql | the tables created if missing and the sample rows inserted if missing |
| Postgres | the tables created if missing and the sample rows inserted if missing |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Web application | Database | the tables, from db/<database>/schema.sql | scrive | src/main/resources/application.properties:3 | spring.sql.init.schema-locations |
| 2 | Web application | Database | the sample vets, specialties, types, owners, pets and visits, from db/<database>/data.sql | scrive | src/main/resources/application.properties:4 | spring.sql.init.data-locations |
| 3 | Database | H2 | the scripts of db/h2, with no profile | scrive | src/main/resources/application.properties:2 | database=h2 |
| 4 | Database | Mysql | the scripts of db/mysql, with the profile mysql, at every start | scrive | src/main/resources/application-mysql.properties:7 | spring.sql.init.mode=always |
| 5 | Database | Postgres | the scripts of db/postgres, with the profile postgres, at every start | scrive | src/main/resources/application-postgres.properties:7 | spring.sql.init.mode=always |

### Health probes

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Kubernetes, Actuator endpoints |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Kubernetes | GET /livez and GET /readyz, called by the kubelet |

**Effects**

| node | what |
| --- | --- |
| Actuator endpoints | the liveness and readiness state returned to the cluster |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Kubernetes | Actuator endpoints | GET /livez, the liveness probe | chiama | k8s/petclinic.yml:49 | path: /livez |
| 2 | Kubernetes | Actuator endpoints | GET /readyz, the readiness probe | chiama | k8s/petclinic.yml:53 | path: /readyz |

### Maven build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Web application |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push or pull request to main |

**Effects**

| node | what |
| --- | --- |
| Web application | the jar built and the tests run; the result is the state of the workflow |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Web application | the checkout compiled, checked, tested and packaged by ./mvnw -B verify on Java 17 | usa | .github/workflows/maven-build.yml:29 | run: ./mvnw -B verify |

### Gradle build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Web application |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push or pull request to main |

**Effects**

| node | what |
| --- | --- |
| Web application | the jar built and the tests run; the result is the state of the workflow |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Web application | the checkout compiled, checked, tested and packaged by ./gradlew build on Java 17 | usa | .github/workflows/gradle-build.yml:31 | run: ./gradlew build |

### Cluster deployment test

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Kubernetes, Postgres, Web application |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push or pull request to main that touches k8s/** |

**Effects**

| node | what |
| --- | --- |
| Postgres | the pod demo-db ready within 180 seconds |
| Web application | the pod petclinic ready within 180 seconds |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Kubernetes | the manifests of k8s/, applied to a kind cluster made for the run | chiama | .github/workflows/deploy-and-test-cluster.yml:25 | kubectl apply -f k8s/ |
| 2 | Kubernetes | Postgres | a container of postgres:18.4 with user, password and database from the secret demo-db | attiva | k8s/db.yml:44 | image: postgres:18.4 |
| 3 | Kubernetes | Web application | a container of the image dsyer/petclinic with the profile postgres and the database binding mounted at /bindings/secret | attiva | k8s/petclinic.yml:33 | image: dsyer/petclinic |

### Stylesheet compilation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Stylesheet |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | ./mvnw package -P css, after a change to the SCSS or to Bootstrap's version |

**Effects**

| node | what |
| --- | --- |
| Stylesheet | src/main/resources/static/resources/css/petclinic.css rewritten |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Stylesheet | the Maven profile css: Bootstrap's SCSS unpacked, then src/main/scss compiled into petclinic.css | attiva | pom.xml:324 | <id>css</id> |

### Gitpod workspace preparation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Gitpod, Web application |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Gitpod | creation of a workspace |

**Effects**

| node | what |
| --- | --- |
| Web application | the project built in the workspace |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Gitpod | Web application | the project built and installed in the local Maven repository by ./mvnw install | usa | .gitpod.yml:5 | init: ./mvnw install |

### Load test

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Welcome route, Vet routes, Owner routes, Pet routes, Visit routes, Pet, Stylesheet |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Developer | the JMeter test plan, opened and run by hand against localhost:8080; the repository has no command for it |

**Effects**

| node | what |
| --- | --- |
| Pet | a pet created for the owner the first time the plan sends its name; the same name again is refused as a duplicate |
| Owner routes | the owner pages served under load; the plan's owner update is refused (its telephone has nine digits) |
| Visit routes | the visit form served under load; the plan's visit is refused (its date is in the past) |
| Welcome route | the home page served under load |
| Vet routes | the veterinarians page served under load |
| Stylesheet | the stylesheet served under load |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Welcome route | GET / from 500 JMeter threads, ten loops each | chiama | src/test/jmeter/petclinic_test_plan.jmx:113 | ${CONTEXT_WEB}/</stringProp> |
| 2 | Developer | Vet routes | GET /vets.html | chiama | src/test/jmeter/petclinic_test_plan.jmx:182 | ${CONTEXT_WEB}/vets.html |
| 3 | Developer | Owner routes | GET /owners/find, GET /owners?lastName=, GET /owners/{n}, GET and POST /owners/{n}/edit | chiama | src/test/jmeter/petclinic_test_plan.jmx:333 | ${CONTEXT_WEB}/owners/${count}/edit |
| 4 | Developer | Pet routes | GET and POST /owners/{n}/pets/new | chiama | src/test/jmeter/petclinic_test_plan.jmx:401 | ${CONTEXT_WEB}/owners/${count}/pets/new |
| 5 | Developer | Visit routes | GET and POST /owners/{n}/pets/{m}/visits/new | chiama | src/test/jmeter/petclinic_test_plan.jmx:459 | ${CONTEXT_WEB}/owners/${count}/pets/${petCount}/visits/new |
| 6 | Developer | Stylesheet | GET /resources/css/petclinic.css | chiama | src/test/jmeter/petclinic_test_plan.jmx:136 | /resources/css/petclinic.css |
| 7 | Pet routes | Pet | the new pet, saved through its owner | scrive | src/main/java/org/springframework/samples/petclinic/owner/PetController.java:126 | this.owners.saveAndFlush(owner) |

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
| maven-module | . | pom.xml |
| gradle-project | . | build.gradle |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | parent | build_tools | languages | toolchains | technologies | start | test | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| spring-petclinic | module | app | web | yes | . | maven | pom.xml |  | org.springframework.boot:spring-boot-starter-parent:4.1.0 | `[{"tool": "maven", "manifest": "pom.xml", "coordinates": "org.springframework.samples:spring-petclinic", "wrapper": "mvnw"}, {"tool": "gradle", "manifest": "build.gradle", "coordinates": ":", "wrapper": "gradlew", "declared_in": ["settings.gradle:1"]}]` | java, markup, scss, css, sql | `[{"tool": "java", "version": "17", "declared_in": "pom.xml:19"}, {"tool": "java", "version": "17", "declared_in": "build.gradle:19"}, {"tool": "java", "version": "17", "declared_in": ".github/workflows/maven-build.yml:18"}, {"tool": "java", "version": "17", "declared_in": ".github/workflows/gradle-build.yml:18"}, {"tool": "java", "version": "17.0.7-ms", "declared_in": ".devcontainer/Dockerfile:9"}, {"tool": "java", "version": "21-oracle", "declared_in": ".devcontainer/devcontainer.json:6"}, {"tool": "maven", "version": "3.9.16", "declared_in": ".mvn/wrapper/maven-wrapper.properties:3"}, {"tool": "gradle", "version": "9.5.1", "declared_in": "gradle/wrapper/gradle-wrapper.properties:3"}]` | java, spring-boot, spring-mvc, spring-data-jpa, hibernate, thymeleaf, spring-boot-actuator, spring-cache, jcache, caffeine, jakarta-validation, jaxb, spring-boot-devtools, h2, mysql, postgresql, webjars, bootstrap, fontawesome, sass, graalvm-native, maven, gradle, junit-jupiter, assertj, hamcrest, mockito, testcontainers, docker, docker-compose, kubernetes, checkstyle, spring-javaformat, jacoco, cyclonedx, jmeter, github.actions, gitpod, devcontainer | `{"command": "./mvnw spring-boot:run", "declared_in": "README.md:28", "port": 8080, "also": "./gradlew bootRun"}` | `{"command": "./mvnw -B verify", "declared_in": ".github/workflows/maven-build.yml:29", "also": "./gradlew build"}` | Spring Boot reference web app with Thymeleaf pages to manage a pet clinic's owners, pets, visits and vets over H2, MySQL or PostgreSQL. |

## 7. Edges between modules

None.

## 8. External services and projects

| type | declared_in | registry | used_by | when |
| --- | --- | --- | --- | --- |
| database | src/main/resources/application.properties:2, pom.xml:78, build.gradle:46 | h2 | src/main/java/org/springframework/samples/petclinic/owner/OwnerRepository.java::OwnerRepository, src/main/java/org/springframework/samples/petclinic/owner/PetTypeRepository.java::PetTypeRepository, src/main/java/org/springframework/samples/petclinic/vet/VetRepository.java::VetRepository | no profile; embedded in the process, in memory |
| database | src/main/resources/application-mysql.properties:3, docker-compose.yml:3, pom.xml:88, build.gradle:47 | mysql | src/main/java/org/springframework/samples/petclinic/owner/OwnerRepository.java::OwnerRepository, src/main/java/org/springframework/samples/petclinic/owner/PetTypeRepository.java::PetTypeRepository, src/main/java/org/springframework/samples/petclinic/vet/VetRepository.java::VetRepository | profile mysql |
| database | src/main/resources/application-postgres.properties:3, docker-compose.yml:15, k8s/db.yml:44, pom.xml:93, build.gradle:48 | postgresql | src/main/java/org/springframework/samples/petclinic/owner/OwnerRepository.java::OwnerRepository, src/main/java/org/springframework/samples/petclinic/owner/PetTypeRepository.java::PetTypeRepository, src/main/java/org/springframework/samples/petclinic/vet/VetRepository.java::VetRepository | profile postgres |
| servizio o API | k8s/petclinic.yml, k8s/db.yml | kubernetes | .github/workflows/deploy-and-test-cluster.yml:25 |  |
| servizio o API | .github/workflows/maven-build.yml, .github/workflows/gradle-build.yml, .github/workflows/deploy-and-test-cluster.yml | github.actions |  |  |
| altro | .gitpod.yml | gitpod |  |  |

## 9. Entry points

### route

| kind | module | method | path | handler | at | literal | prefix_at |
| --- | --- | --- | --- | --- | --- | --- | --- |
|  | spring-petclinic | GET | / | src/main/java/org/springframework/samples/petclinic/system/WelcomeController.java::WelcomeController.welcome | src/main/java/org/springframework/samples/petclinic/system/WelcomeController.java:25 |  |  |
|  | spring-petclinic | GET | /oups | src/main/java/org/springframework/samples/petclinic/system/CrashController.java::CrashController.triggerException | src/main/java/org/springframework/samples/petclinic/system/CrashController.java:31 |  |  |
|  | spring-petclinic | GET | /vets.html | src/main/java/org/springframework/samples/petclinic/vet/VetController.java::VetController.showVetList | src/main/java/org/springframework/samples/petclinic/vet/VetController.java:45 |  |  |
| data (@ResponseBody) | spring-petclinic | GET | /vets | src/main/java/org/springframework/samples/petclinic/vet/VetController.java::VetController.showResourcesVetList | src/main/java/org/springframework/samples/petclinic/vet/VetController.java:72 |  |  |
|  | spring-petclinic | GET | /owners/new | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.initCreationForm | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:72 |  |  |
|  | spring-petclinic | POST | /owners/new | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.processCreationForm | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:77 |  |  |
|  | spring-petclinic | GET | /owners/find | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.initFindForm | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:89 |  |  |
|  | spring-petclinic | GET | /owners | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.processFindForm | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:94 |  |  |
|  | spring-petclinic | GET | /owners/{ownerId}/edit | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.initUpdateOwnerForm | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:148 |  |  |
|  | spring-petclinic | POST | /owners/{ownerId}/edit | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.processUpdateOwnerForm | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:153 |  |  |
|  | spring-petclinic | GET | /owners/{ownerId} | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.showOwner | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:178 |  |  |
|  | spring-petclinic | GET | /owners/{ownerId}/pets/new | src/main/java/org/springframework/samples/petclinic/owner/PetController.java::PetController.initCreationForm | src/main/java/org/springframework/samples/petclinic/owner/PetController.java:100 | /pets/new | src/main/java/org/springframework/samples/petclinic/owner/PetController.java:48 |
|  | spring-petclinic | POST | /owners/{ownerId}/pets/new | src/main/java/org/springframework/samples/petclinic/owner/PetController.java::PetController.processCreationForm | src/main/java/org/springframework/samples/petclinic/owner/PetController.java:107 | /pets/new | src/main/java/org/springframework/samples/petclinic/owner/PetController.java:48 |
|  | spring-petclinic | GET | /owners/{ownerId}/pets/{petId}/edit | src/main/java/org/springframework/samples/petclinic/owner/PetController.java::PetController.initUpdateForm | src/main/java/org/springframework/samples/petclinic/owner/PetController.java:139 | /pets/{petId}/edit | src/main/java/org/springframework/samples/petclinic/owner/PetController.java:48 |
|  | spring-petclinic | POST | /owners/{ownerId}/pets/{petId}/edit | src/main/java/org/springframework/samples/petclinic/owner/PetController.java::PetController.processUpdateForm | src/main/java/org/springframework/samples/petclinic/owner/PetController.java:144 | /pets/{petId}/edit | src/main/java/org/springframework/samples/petclinic/owner/PetController.java:48 |
|  | spring-petclinic | GET | /owners/{ownerId}/pets/{petId}/visits/new | src/main/java/org/springframework/samples/petclinic/owner/VisitController.java::VisitController.initNewVisitForm | src/main/java/org/springframework/samples/petclinic/owner/VisitController.java:90 |  |  |
|  | spring-petclinic | POST | /owners/{ownerId}/pets/{petId}/visits/new | src/main/java/org/springframework/samples/petclinic/owner/VisitController.java::VisitController.processNewVisitForm | src/main/java/org/springframework/samples/petclinic/owner/VisitController.java:97 |  |  |

### page

| module | template | title | rendered_by | at | route | includes | also |
| --- | --- | --- | --- | --- | --- | --- | --- |
| spring-petclinic | src/main/resources/templates/welcome.html | Welcome | src/main/java/org/springframework/samples/petclinic/system/WelcomeController.java::WelcomeController.welcome | src/main/java/org/springframework/samples/petclinic/system/WelcomeController.java:27 | / | src/main/resources/templates/fragments/layout.html |  |
| spring-petclinic | src/main/resources/templates/owners/findOwners.html | Find Owners | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.initFindForm | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:91 | /owners/find | src/main/resources/templates/fragments/layout.html | /owners when no owner matches |
| spring-petclinic | src/main/resources/templates/owners/ownersList.html | Owners | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.addPaginationModel | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:138 | /owners | src/main/resources/templates/fragments/layout.html |  |
| spring-petclinic | src/main/resources/templates/owners/ownerDetails.html | Owner Information | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.showOwner | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:180 | /owners/{ownerId} | src/main/resources/templates/fragments/layout.html |  |
| spring-petclinic | src/main/resources/templates/owners/createOrUpdateOwnerForm.html | Owner | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.initCreationForm | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:74 | /owners/new | src/main/resources/templates/fragments/layout.html, src/main/resources/templates/fragments/inputField.html | /owners/{ownerId}/edit, and both POST routes when a field is wrong |
| spring-petclinic | src/main/resources/templates/pets/createOrUpdatePetForm.html | New Pet, or Pet | src/main/java/org/springframework/samples/petclinic/owner/PetController.java::PetController.initCreationForm | src/main/java/org/springframework/samples/petclinic/owner/PetController.java:104 | /owners/{ownerId}/pets/new | src/main/resources/templates/fragments/layout.html, src/main/resources/templates/fragments/inputField.html, src/main/resources/templates/fragments/selectField.html | /owners/{ownerId}/pets/{petId}/edit, and both POST routes when a field is wrong |
| spring-petclinic | src/main/resources/templates/pets/createOrUpdateVisitForm.html | New Visit | src/main/java/org/springframework/samples/petclinic/owner/VisitController.java::VisitController.initNewVisitForm | src/main/java/org/springframework/samples/petclinic/owner/VisitController.java:92 | /owners/{ownerId}/pets/{petId}/visits/new | src/main/resources/templates/fragments/layout.html, src/main/resources/templates/fragments/inputField.html | the POST of the same path when a field is wrong |
| spring-petclinic | src/main/resources/templates/vets/vetList.html | Veterinarians | src/main/java/org/springframework/samples/petclinic/vet/VetController.java::VetController.addPaginationModel | src/main/java/org/springframework/samples/petclinic/vet/VetController.java:62 | /vets.html | src/main/resources/templates/fragments/layout.html |  |
| spring-petclinic | src/main/resources/templates/error.html | Something happened... |  |  | /error, Spring Boot's own error route, for every route that fails | src/main/resources/templates/fragments/layout.html |  |

### action

| label | in | at | does | form |
| --- | --- | --- | --- | --- |
| logo (navbar brand) | src/main/resources/templates/fragments/layout.html | src/main/resources/templates/fragments/layout.html:22 | GET / |  |
| menu button (narrow screens) | src/main/resources/templates/fragments/layout.html | src/main/resources/templates/fragments/layout.html:23 | opens the menu, in the browser (Bootstrap) |  |
| Home | src/main/resources/templates/fragments/layout.html | src/main/resources/templates/fragments/layout.html:41 | GET / |  |
| Find Owners | src/main/resources/templates/fragments/layout.html | src/main/resources/templates/fragments/layout.html:46 | GET /owners/find |  |
| Veterinarians | src/main/resources/templates/fragments/layout.html | src/main/resources/templates/fragments/layout.html:51 | GET /vets.html |  |
| Error | src/main/resources/templates/fragments/layout.html | src/main/resources/templates/fragments/layout.html:57 | GET /oups |  |
| Find Owner | src/main/resources/templates/owners/findOwners.html | src/main/resources/templates/owners/findOwners.html:25 | GET /owners with lastName | src/main/resources/templates/owners/findOwners.html:9 |
| Add Owner (link) | src/main/resources/templates/owners/findOwners.html | src/main/resources/templates/owners/findOwners.html:29 | GET /owners/new |  |
| {owner's name} | src/main/resources/templates/owners/ownersList.html | src/main/resources/templates/owners/ownersList.html:22 | GET /owners/{ownerId} |  |
| {page number} (owners) | src/main/resources/templates/owners/ownersList.html | src/main/resources/templates/owners/ownersList.html:35 | GET /owners?page={i} |  |
| First (owners) | src/main/resources/templates/owners/ownersList.html | src/main/resources/templates/owners/ownersList.html:40 | GET /owners?page=1 |  |
| Previous (owners) | src/main/resources/templates/owners/ownersList.html | src/main/resources/templates/owners/ownersList.html:44 | GET /owners?page={currentPage - 1} |  |
| Next (owners) | src/main/resources/templates/owners/ownersList.html | src/main/resources/templates/owners/ownersList.html:49 | GET /owners?page={currentPage + 1} |  |
| Last (owners) | src/main/resources/templates/owners/ownersList.html | src/main/resources/templates/owners/ownersList.html:54 | GET /owners?page={totalPages} |  |
| Edit Owner | src/main/resources/templates/owners/ownerDetails.html | src/main/resources/templates/owners/ownerDetails.html:36 | GET /owners/{ownerId}/edit |  |
| Add New Pet | src/main/resources/templates/owners/ownerDetails.html | src/main/resources/templates/owners/ownerDetails.html:38 | GET /owners/{ownerId}/pets/new |  |
| Edit Pet | src/main/resources/templates/owners/ownerDetails.html | src/main/resources/templates/owners/ownerDetails.html:72 | GET /owners/{ownerId}/pets/{petId}/edit |  |
| Add Visit (link) | src/main/resources/templates/owners/ownerDetails.html | src/main/resources/templates/owners/ownerDetails.html:73 | GET /owners/{ownerId}/pets/{petId}/visits/new |  |
| Add Owner, or Update Owner (button) | src/main/resources/templates/owners/createOrUpdateOwnerForm.html | src/main/resources/templates/owners/createOrUpdateOwnerForm.html:18 | POST to the address of the page: /owners/new or /owners/{ownerId}/edit | src/main/resources/templates/owners/createOrUpdateOwnerForm.html:8 |
| Add Pet, or Update Pet (button) | src/main/resources/templates/pets/createOrUpdatePetForm.html | src/main/resources/templates/pets/createOrUpdatePetForm.html:26 | POST to the address of the page: /owners/{ownerId}/pets/new or /owners/{ownerId}/pets/{petId}/edit | src/main/resources/templates/pets/createOrUpdatePetForm.html:11 |
| Add Visit (button) | src/main/resources/templates/pets/createOrUpdateVisitForm.html | src/main/resources/templates/pets/createOrUpdateVisitForm.html:39 | POST to the address of the page: /owners/{ownerId}/pets/{petId}/visits/new | src/main/resources/templates/pets/createOrUpdateVisitForm.html:30 |
| {page number} (veterinarians) | src/main/resources/templates/vets/vetList.html | src/main/resources/templates/vets/vetList.html:30 | GET /vets.html?page={i} |  |
| First (veterinarians) | src/main/resources/templates/vets/vetList.html | src/main/resources/templates/vets/vetList.html:35 | GET /vets.html?page=1 |  |
| Previous (veterinarians) | src/main/resources/templates/vets/vetList.html | src/main/resources/templates/vets/vetList.html:40 | GET /vets.html?page={currentPage - 1} |  |
| Next (veterinarians) | src/main/resources/templates/vets/vetList.html | src/main/resources/templates/vets/vetList.html:45 | GET /vets.html?page={currentPage + 1} |  |
| Last (veterinarians) | src/main/resources/templates/vets/vetList.html | src/main/resources/templates/vets/vetList.html:50 | GET /vets.html?page={totalPages} |  |

### hook

| module | symbol | at | runs |
| --- | --- | --- | --- |
| spring-petclinic | src/main/java/org/springframework/samples/petclinic/system/WebConfiguration.java::WebConfiguration.addInterceptors | src/main/java/org/springframework/samples/petclinic/system/WebConfiguration.java:57 | registers the interceptor that changes the language when a request carries lang |
| spring-petclinic | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.findOwner | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:64 | before every handler of OwnerController: the owner of the path, or a new one |
| spring-petclinic | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.setAllowedFields | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:59 | at every data binding of OwnerController: id fields refused |
| spring-petclinic | src/main/java/org/springframework/samples/petclinic/owner/PetController.java::PetController.populatePetTypes | src/main/java/org/springframework/samples/petclinic/owner/PetController.java:62 | before every handler of PetController: the pet types of the select |
| spring-petclinic | src/main/java/org/springframework/samples/petclinic/owner/PetController.java::PetController.findOwner | src/main/java/org/springframework/samples/petclinic/owner/PetController.java:67 | before every handler of PetController: the owner of the path |
| spring-petclinic | src/main/java/org/springframework/samples/petclinic/owner/PetController.java::PetController.findPet | src/main/java/org/springframework/samples/petclinic/owner/PetController.java:75 | before every handler of PetController: the pet of the path, or a new one |
| spring-petclinic | src/main/java/org/springframework/samples/petclinic/owner/PetController.java::PetController.initOwnerBinder | src/main/java/org/springframework/samples/petclinic/owner/PetController.java:89 | at the binding of owner: id fields refused |
| spring-petclinic | src/main/java/org/springframework/samples/petclinic/owner/PetController.java::PetController.initPetBinder | src/main/java/org/springframework/samples/petclinic/owner/PetController.java:94 | at the binding of pet: PetValidator set, id fields refused |
| spring-petclinic | src/main/java/org/springframework/samples/petclinic/owner/PetValidator.java::PetValidator.validate | src/main/java/org/springframework/samples/petclinic/owner/PetValidator.java:39 | at the validation of a pet form, both POST routes of PetController |
| spring-petclinic | src/main/java/org/springframework/samples/petclinic/owner/PetTypeFormatter.java::PetTypeFormatter.parse | src/main/java/org/springframework/samples/petclinic/owner/PetTypeFormatter.java:52 | when the type of a submitted pet form is bound |
| spring-petclinic | src/main/java/org/springframework/samples/petclinic/owner/PetTypeFormatter.java::PetTypeFormatter.print | src/main/java/org/springframework/samples/petclinic/owner/PetTypeFormatter.java:46 | when a pet type is printed in a form field |
| spring-petclinic | src/main/java/org/springframework/samples/petclinic/owner/VisitController.java::VisitController.loadPetWithVisit | src/main/java/org/springframework/samples/petclinic/owner/VisitController.java:63 | before every handler of VisitController: the pet, its owner and a new visit |
| spring-petclinic | src/main/java/org/springframework/samples/petclinic/owner/VisitController.java::VisitController.minVisitDate | src/main/java/org/springframework/samples/petclinic/owner/VisitController.java:83 | before every handler of VisitController: the first date allowed |
| spring-petclinic | src/main/java/org/springframework/samples/petclinic/owner/VisitController.java::VisitController.setAllowedFields | src/main/java/org/springframework/samples/petclinic/owner/VisitController.java:51 | at every data binding of VisitController: id fields refused |
| spring-petclinic | src/main/java/org/springframework/samples/petclinic/system/CacheConfiguration.java::CacheConfiguration.petclinicCacheConfigurationCustomizer | src/main/java/org/springframework/samples/petclinic/system/CacheConfiguration.java:36 | at start: creates the cache vets |
| spring-petclinic | src/main/java/org/springframework/samples/petclinic/PetClinicRuntimeHints.java::PetClinicRuntimeHints.registerHints | src/main/java/org/springframework/samples/petclinic/PetClinicRuntimeHints.java:28 | at the ahead-of-time processing of a native image |

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| spring-petclinic | src/main/java/org/springframework/samples/petclinic/PetClinicApplication.java::PetClinicApplication.main | src/main/java/org/springframework/samples/petclinic/PetClinicApplication.java:32 | ./mvnw spring-boot:run, ./gradlew bootRun or the container image; H2 with no profile |
| spring-petclinic | src/test/java/org/springframework/samples/petclinic/PetClinicIntegrationTests.java::PetClinicIntegrationTests.main | src/test/java/org/springframework/samples/petclinic/PetClinicIntegrationTests.java:66 | run from an IDE: the application with H2 on the test classpath, Docker Compose lifecycle management off |
| spring-petclinic | src/test/java/org/springframework/samples/petclinic/MysqlTestApplication.java::MysqlTestApplication.main | src/test/java/org/springframework/samples/petclinic/MysqlTestApplication.java:42 | run from an IDE: the application with the profile mysql and MySQL in Testcontainers |
| spring-petclinic | src/test/java/org/springframework/samples/petclinic/PostgresIntegrationTests.java::PostgresIntegrationTests.main | src/test/java/org/springframework/samples/petclinic/PostgresIntegrationTests.java:71 | run from an IDE: the application with the profile postgres, whose database Docker Compose starts |

### scheduled

None.

### event

| what | at | runs_in |
| --- | --- | --- |
| Java CI with Maven, on a push or a pull request to main | .github/workflows/maven-build.yml:6 | Github Actions |
| Java CI with Gradle, on a push or a pull request to main | .github/workflows/gradle-build.yml:6 | Github Actions |
| Deploy and Test Cluster, on a push or a pull request to main that touches k8s/** | .github/workflows/deploy-and-test-cluster.yml:3 | Github Actions |
| init task, when a workspace is created | .gitpod.yml:5 | Gitpod |

### test

| module | what | at | runner | tests |
| --- | --- | --- | --- | --- |
| spring-petclinic | whole application on MySQL in Testcontainers, skipped without Docker | src/test/java/org/springframework/samples/petclinic/MySqlIntegrationTests.java:46 | junit-jupiter | 2 |
| spring-petclinic | whole application on H2: two simultaneous pets of the same name | src/test/java/org/springframework/samples/petclinic/PetClinicConcurrencyTests.java:29 | junit-jupiter | 1 |
| spring-petclinic | whole application on H2 | src/test/java/org/springframework/samples/petclinic/PetClinicIntegrationTests.java:35 | junit-jupiter | 3 |
| spring-petclinic | whole application on PostgreSQL started by Docker Compose, skipped without Docker | src/test/java/org/springframework/samples/petclinic/PostgresIntegrationTests.java:55 | junit-jupiter | 2 |
| spring-petclinic | unit | src/test/java/org/springframework/samples/petclinic/model/ValidatorTests.java:35 | junit-jupiter | 2 |
| spring-petclinic | web slice (@WebMvcTest), repository mocked | src/test/java/org/springframework/samples/petclinic/owner/OwnerControllerTests.java:63 | junit-jupiter | 18 |
| spring-petclinic | unit | src/test/java/org/springframework/samples/petclinic/owner/OwnerTests.java:23 | junit-jupiter | 2 |
| spring-petclinic | web slice (@WebMvcTest), repositories mocked | src/test/java/org/springframework/samples/petclinic/owner/PetControllerTests.java:55 | junit-jupiter | 14 |
| spring-petclinic | unit | src/test/java/org/springframework/samples/petclinic/owner/PetTypeFormatterTests.java:43 | junit-jupiter | 3 |
| spring-petclinic | unit | src/test/java/org/springframework/samples/petclinic/owner/PetValidatorTests.java:41 | junit-jupiter | 7 |
| spring-petclinic | web slice (@WebMvcTest), repository mocked | src/test/java/org/springframework/samples/petclinic/owner/VisitControllerTests.java:47 | junit-jupiter | 5 |
| spring-petclinic | persistence slice (@DataJpaTest) on the configured database | src/test/java/org/springframework/samples/petclinic/service/ClinicServiceTests.java:76 | junit-jupiter | 12 |
| spring-petclinic | web server without a database | src/test/java/org/springframework/samples/petclinic/system/CrashControllerIntegrationTests.java:53 | junit-jupiter | 2 |
| spring-petclinic | unit | src/test/java/org/springframework/samples/petclinic/system/CrashControllerTests.java:31 | junit-jupiter | 1 |
| spring-petclinic | reads the sources and the message bundles from the working directory | src/test/java/org/springframework/samples/petclinic/system/I18nPropertiesSyncTest.java:25 | junit-jupiter | 2 |
| spring-petclinic | web slice (@WebMvcTest) | src/test/java/org/springframework/samples/petclinic/system/WelcomeControllerTests.java:33 | junit-jupiter | 1 |
| spring-petclinic | web slice (@WebMvcTest), repository mocked | src/test/java/org/springframework/samples/petclinic/vet/VetControllerTests.java:48 | junit-jupiter | 3 |
| spring-petclinic | unit | src/test/java/org/springframework/samples/petclinic/vet/VetTests.java:26 | junit-jupiter | 1 |
| spring-petclinic | load test of a running application: 500 threads, ten loops, 13 requests; no command runs it | src/test/jmeter/petclinic_test_plan.jmx:32 | jmeter |  |

## 10. Routes and their callers

| module | method | path | caller | handler | by | address |
| --- | --- | --- | --- | --- | --- | --- |
| spring-petclinic | GET | / | src/main/resources/templates/fragments/layout.html:22 | src/main/java/org/springframework/samples/petclinic/system/WelcomeController.java::WelcomeController.welcome | link |  |
| spring-petclinic | GET | / | src/main/resources/templates/fragments/layout.html:41 | src/main/java/org/springframework/samples/petclinic/system/WelcomeController.java::WelcomeController.welcome | link |  |
| spring-petclinic | GET | /owners/find | src/main/resources/templates/fragments/layout.html:46 | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.initFindForm | link |  |
| spring-petclinic | GET | /vets.html | src/main/resources/templates/fragments/layout.html:51 | src/main/java/org/springframework/samples/petclinic/vet/VetController.java::VetController.showVetList | link |  |
| spring-petclinic | GET | /oups | src/main/resources/templates/fragments/layout.html:57 | src/main/java/org/springframework/samples/petclinic/system/CrashController.java::CrashController.triggerException | link |  |
| spring-petclinic | GET | /resources/** | src/main/resources/templates/fragments/layout.html:11 |  | asset |  |
| spring-petclinic | GET | /webjars/** | src/main/resources/templates/fragments/layout.html:13 |  | asset |  |
| spring-petclinic | GET | /resources/** | src/main/resources/templates/fragments/layout.html:14 |  | asset |  |
| spring-petclinic | GET | /resources/** | src/main/resources/templates/fragments/layout.html:76 |  | asset |  |
| spring-petclinic | GET | /webjars/** | src/main/resources/templates/fragments/layout.html:84 |  | asset |  |
| spring-petclinic | GET | /resources/** | src/main/resources/templates/welcome.html:10 |  | asset |  |
| spring-petclinic | GET | /resources/** | src/main/resources/templates/error.html:6 |  | asset |  |
| spring-petclinic | GET | /owners | src/main/resources/templates/owners/findOwners.html:9 | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.processFindForm | form |  |
| spring-petclinic | GET | /owners/new | src/main/resources/templates/owners/findOwners.html:29 | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.initCreationForm | link |  |
| spring-petclinic | GET | /owners/{ownerId} | src/main/resources/templates/owners/ownersList.html:22 | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.showOwner | link |  |
| spring-petclinic | GET | /owners | src/main/resources/templates/owners/ownersList.html:35 | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.processFindForm | link |  |
| spring-petclinic | GET | /owners | src/main/resources/templates/owners/ownersList.html:40 | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.processFindForm | link |  |
| spring-petclinic | GET | /owners | src/main/resources/templates/owners/ownersList.html:44 | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.processFindForm | link |  |
| spring-petclinic | GET | /owners | src/main/resources/templates/owners/ownersList.html:49 | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.processFindForm | link |  |
| spring-petclinic | GET | /owners | src/main/resources/templates/owners/ownersList.html:54 | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.processFindForm | link |  |
| spring-petclinic | GET | /owners/{ownerId}/edit | src/main/resources/templates/owners/ownerDetails.html:36 | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.initUpdateOwnerForm | link | relative to /owners/{ownerId} |
| spring-petclinic | GET | /owners/{ownerId}/pets/new | src/main/resources/templates/owners/ownerDetails.html:38 | src/main/java/org/springframework/samples/petclinic/owner/PetController.java::PetController.initCreationForm | link | relative to /owners/{ownerId} |
| spring-petclinic | GET | /owners/{ownerId}/pets/{petId}/edit | src/main/resources/templates/owners/ownerDetails.html:72 | src/main/java/org/springframework/samples/petclinic/owner/PetController.java::PetController.initUpdateForm | link | relative to /owners/{ownerId} |
| spring-petclinic | GET | /owners/{ownerId}/pets/{petId}/visits/new | src/main/resources/templates/owners/ownerDetails.html:73 | src/main/java/org/springframework/samples/petclinic/owner/VisitController.java::VisitController.initNewVisitForm | link | relative to /owners/{ownerId} |
| spring-petclinic | POST | /owners/new | src/main/resources/templates/owners/createOrUpdateOwnerForm.html:8 | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.processCreationForm | form | no action: the address of the page |
| spring-petclinic | POST | /owners/{ownerId}/edit | src/main/resources/templates/owners/createOrUpdateOwnerForm.html:8 | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.processUpdateOwnerForm | form | no action: the address of the page |
| spring-petclinic | POST | /owners/{ownerId}/pets/new | src/main/resources/templates/pets/createOrUpdatePetForm.html:11 | src/main/java/org/springframework/samples/petclinic/owner/PetController.java::PetController.processCreationForm | form | no action: the address of the page |
| spring-petclinic | POST | /owners/{ownerId}/pets/{petId}/edit | src/main/resources/templates/pets/createOrUpdatePetForm.html:11 | src/main/java/org/springframework/samples/petclinic/owner/PetController.java::PetController.processUpdateForm | form | no action: the address of the page |
| spring-petclinic | POST | /owners/{ownerId}/pets/{petId}/visits/new | src/main/resources/templates/pets/createOrUpdateVisitForm.html:30 | src/main/java/org/springframework/samples/petclinic/owner/VisitController.java::VisitController.processNewVisitForm | form | no action: the address of the page |
| spring-petclinic | GET | /vets.html | src/main/resources/templates/vets/vetList.html:30 | src/main/java/org/springframework/samples/petclinic/vet/VetController.java::VetController.showVetList | link |  |
| spring-petclinic | GET | /vets.html | src/main/resources/templates/vets/vetList.html:35 | src/main/java/org/springframework/samples/petclinic/vet/VetController.java::VetController.showVetList | link |  |
| spring-petclinic | GET | /vets.html | src/main/resources/templates/vets/vetList.html:40 | src/main/java/org/springframework/samples/petclinic/vet/VetController.java::VetController.showVetList | link |  |
| spring-petclinic | GET | /vets.html | src/main/resources/templates/vets/vetList.html:45 | src/main/java/org/springframework/samples/petclinic/vet/VetController.java::VetController.showVetList | link |  |
| spring-petclinic | GET | /vets.html | src/main/resources/templates/vets/vetList.html:50 | src/main/java/org/springframework/samples/petclinic/vet/VetController.java::VetController.showVetList | link |  |
| spring-petclinic | GET | /owners/{ownerId} | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:86 | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.showOwner | redirect |  |
| spring-petclinic | GET | /owners | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:113 | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.processFindForm | redirect |  |
| spring-petclinic | GET | /owners/{ownerId} | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:125 | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.showOwner | redirect |  |
| spring-petclinic | GET | /owners/{ownerId}/edit | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:164 | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.initUpdateOwnerForm | redirect |  |
| spring-petclinic | GET | /owners/{ownerId} | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:170 | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.showOwner | redirect |  |
| spring-petclinic | GET | /owners/{ownerId} | src/main/java/org/springframework/samples/petclinic/owner/PetController.java:136 | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.showOwner | redirect |  |
| spring-petclinic | GET | /owners/{ownerId} | src/main/java/org/springframework/samples/petclinic/owner/PetController.java:178 | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.showOwner | redirect |  |
| spring-petclinic | GET | /owners/{ownerId} | src/main/java/org/springframework/samples/petclinic/owner/VisitController.java:111 | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.showOwner | redirect |  |
| spring-petclinic | GET | /vets.html | src/main/java/org/springframework/samples/petclinic/vet/VetController.java:51 | src/main/java/org/springframework/samples/petclinic/vet/VetController.java::VetController.showVetList | redirect |  |
| spring-petclinic | GET | /livez | k8s/petclinic.yml:49 |  | probe |  |
| spring-petclinic | GET | /readyz | k8s/petclinic.yml:53 |  | probe |  |
| spring-petclinic | GET | / | src/test/jmeter/petclinic_test_plan.jmx:113 | src/main/java/org/springframework/samples/petclinic/system/WelcomeController.java::WelcomeController.welcome | load test |  |
| spring-petclinic | GET | /resources/** | src/test/jmeter/petclinic_test_plan.jmx:136 |  | load test |  |
| spring-petclinic | GET | /webjars/** | src/test/jmeter/petclinic_test_plan.jmx:159 |  | load test |  |
| spring-petclinic | GET | /vets.html | src/test/jmeter/petclinic_test_plan.jmx:182 | src/main/java/org/springframework/samples/petclinic/vet/VetController.java::VetController.showVetList | load test |  |
| spring-petclinic | GET | /owners/find | src/test/jmeter/petclinic_test_plan.jmx:205 | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.initFindForm | load test |  |
| spring-petclinic | GET | /owners | src/test/jmeter/petclinic_test_plan.jmx:228 | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.processFindForm | load test |  |
| spring-petclinic | GET | /owners/{ownerId} | src/test/jmeter/petclinic_test_plan.jmx:251 | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.showOwner | load test |  |
| spring-petclinic | GET | /owners/{ownerId}/edit | src/test/jmeter/petclinic_test_plan.jmx:274 | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.initUpdateOwnerForm | load test |  |
| spring-petclinic | POST | /owners/{ownerId}/edit | src/test/jmeter/petclinic_test_plan.jmx:333 | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.processUpdateOwnerForm | load test |  |
| spring-petclinic | GET | /owners/{ownerId}/pets/new | src/test/jmeter/petclinic_test_plan.jmx:356 | src/main/java/org/springframework/samples/petclinic/owner/PetController.java::PetController.initCreationForm | load test |  |
| spring-petclinic | POST | /owners/{ownerId}/pets/new | src/test/jmeter/petclinic_test_plan.jmx:401 | src/main/java/org/springframework/samples/petclinic/owner/PetController.java::PetController.processCreationForm | load test |  |
| spring-petclinic | GET | /owners/{ownerId}/pets/{petId}/visits/new | src/test/jmeter/petclinic_test_plan.jmx:422 | src/main/java/org/springframework/samples/petclinic/owner/VisitController.java::VisitController.initNewVisitForm | load test |  |
| spring-petclinic | POST | /owners/{ownerId}/pets/{petId}/visits/new | src/test/jmeter/petclinic_test_plan.jmx:459 | src/main/java/org/springframework/samples/petclinic/owner/VisitController.java::VisitController.processNewVisitForm | load test |  |
| spring-petclinic | GET | /owners/{ownerId} | src/test/java/org/springframework/samples/petclinic/MySqlIntegrationTests.java:70 | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.showOwner | test |  |
| spring-petclinic | GET | /owners/{ownerId} | src/test/java/org/springframework/samples/petclinic/PostgresIntegrationTests.java:90 | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.showOwner | test |  |
| spring-petclinic | GET | /owners/{ownerId} | src/test/java/org/springframework/samples/petclinic/PetClinicIntegrationTests.java:55 | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.showOwner | test |  |
| spring-petclinic | GET | /owners | src/test/java/org/springframework/samples/petclinic/PetClinicIntegrationTests.java:62 | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.processFindForm | test |  |
| spring-petclinic | POST | /owners/{ownerId}/pets/new | src/test/java/org/springframework/samples/petclinic/PetClinicConcurrencyTests.java:80 | src/main/java/org/springframework/samples/petclinic/owner/PetController.java::PetController.processCreationForm | test |  |
| spring-petclinic | GET | /oups | src/test/java/org/springframework/samples/petclinic/system/CrashControllerIntegrationTests.java:64 | src/main/java/org/springframework/samples/petclinic/system/CrashController.java::CrashController.triggerException | test |  |
| spring-petclinic | GET | /oups | src/test/java/org/springframework/samples/petclinic/system/CrashControllerIntegrationTests.java:81 | src/main/java/org/springframework/samples/petclinic/system/CrashController.java::CrashController.triggerException | test |  |
| spring-petclinic | GET | / | src/test/java/org/springframework/samples/petclinic/system/WelcomeControllerTests.java:40 | src/main/java/org/springframework/samples/petclinic/system/WelcomeController.java::WelcomeController.welcome | test |  |
| spring-petclinic | GET | /vets.html | src/test/java/org/springframework/samples/petclinic/vet/VetControllerTests.java:87 | src/main/java/org/springframework/samples/petclinic/vet/VetController.java::VetController.showVetList | test |  |
| spring-petclinic | GET | /vets.html | src/test/java/org/springframework/samples/petclinic/vet/VetControllerTests.java:97 | src/main/java/org/springframework/samples/petclinic/vet/VetController.java::VetController.showVetList | test |  |
| spring-petclinic | GET | /vets | src/test/java/org/springframework/samples/petclinic/vet/VetControllerTests.java:105 | src/main/java/org/springframework/samples/petclinic/vet/VetController.java::VetController.showResourcesVetList | test |  |
| spring-petclinic | GET | /owners/new | src/test/java/org/springframework/samples/petclinic/owner/OwnerControllerTests.java:108 | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.initCreationForm | test |  |
| spring-petclinic | POST | /owners/new | src/test/java/org/springframework/samples/petclinic/owner/OwnerControllerTests.java:117 | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.processCreationForm | test |  |
| spring-petclinic | POST | /owners/new | src/test/java/org/springframework/samples/petclinic/owner/OwnerControllerTests.java:128 | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.processCreationForm | test |  |
| spring-petclinic | POST | /owners/new | src/test/java/org/springframework/samples/petclinic/owner/OwnerControllerTests.java:139 | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.processCreationForm | test |  |
| spring-petclinic | POST | /owners/new | src/test/java/org/springframework/samples/petclinic/owner/OwnerControllerTests.java:154 | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.processCreationForm | test |  |
| spring-petclinic | GET | /owners/find | src/test/java/org/springframework/samples/petclinic/owner/OwnerControllerTests.java:168 | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.initFindForm | test |  |
| spring-petclinic | GET | /owners | src/test/java/org/springframework/samples/petclinic/owner/OwnerControllerTests.java:178 | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.processFindForm | test |  |
| spring-petclinic | GET | /owners | src/test/java/org/springframework/samples/petclinic/owner/OwnerControllerTests.java:184 | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.processFindForm | test |  |
| spring-petclinic | GET | /owners | src/test/java/org/springframework/samples/petclinic/owner/OwnerControllerTests.java:194 | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.processFindForm | test |  |
| spring-petclinic | GET | /owners | src/test/java/org/springframework/samples/petclinic/owner/OwnerControllerTests.java:205 | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.processFindForm | test |  |
| spring-petclinic | GET | /owners | src/test/java/org/springframework/samples/petclinic/owner/OwnerControllerTests.java:218 | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.processFindForm | test |  |
| spring-petclinic | GET | /owners | src/test/java/org/springframework/samples/petclinic/owner/OwnerControllerTests.java:229 | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.processFindForm | test |  |
| spring-petclinic | GET | /owners/{ownerId}/edit | src/test/java/org/springframework/samples/petclinic/owner/OwnerControllerTests.java:239 | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.initUpdateOwnerForm | test |  |
| spring-petclinic | POST | /owners/{ownerId}/edit | src/test/java/org/springframework/samples/petclinic/owner/OwnerControllerTests.java:253 | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.processUpdateOwnerForm | test |  |
| spring-petclinic | POST | /owners/{ownerId}/edit | src/test/java/org/springframework/samples/petclinic/owner/OwnerControllerTests.java:264 | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.processUpdateOwnerForm | test |  |
| spring-petclinic | POST | /owners/{ownerId}/edit | src/test/java/org/springframework/samples/petclinic/owner/OwnerControllerTests.java:272 | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.processUpdateOwnerForm | test |  |
| spring-petclinic | GET | /owners/{ownerId} | src/test/java/org/springframework/samples/petclinic/owner/OwnerControllerTests.java:285 | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.showOwner | test |  |
| spring-petclinic | POST | /owners/{ownerId}/edit | src/test/java/org/springframework/samples/petclinic/owner/OwnerControllerTests.java:312 | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.processUpdateOwnerForm | test |  |
| spring-petclinic | GET | /owners/{ownerId}/pets/new | src/test/java/org/springframework/samples/petclinic/owner/PetControllerTests.java:91 | src/main/java/org/springframework/samples/petclinic/owner/PetController.java::PetController.initCreationForm | test |  |
| spring-petclinic | POST | /owners/{ownerId}/pets/new | src/test/java/org/springframework/samples/petclinic/owner/PetControllerTests.java:100 | src/main/java/org/springframework/samples/petclinic/owner/PetController.java::PetController.processCreationForm | test |  |
| spring-petclinic | POST | /owners/{ownerId}/pets/new | src/test/java/org/springframework/samples/petclinic/owner/PetControllerTests.java:113 | src/main/java/org/springframework/samples/petclinic/owner/PetController.java::PetController.processCreationForm | test |  |
| spring-petclinic | POST | /owners/{ownerId}/pets/new | src/test/java/org/springframework/samples/petclinic/owner/PetControllerTests.java:126 | src/main/java/org/springframework/samples/petclinic/owner/PetController.java::PetController.processCreationForm | test |  |
| spring-petclinic | POST | /owners/{ownerId}/pets/new | src/test/java/org/springframework/samples/petclinic/owner/PetControllerTests.java:139 | src/main/java/org/springframework/samples/petclinic/owner/PetController.java::PetController.processCreationForm | test |  |
| spring-petclinic | POST | /owners/{ownerId}/pets/new | src/test/java/org/springframework/samples/petclinic/owner/PetControllerTests.java:155 | src/main/java/org/springframework/samples/petclinic/owner/PetController.java::PetController.processCreationForm | test |  |
| spring-petclinic | POST | /owners/{ownerId}/pets/new | src/test/java/org/springframework/samples/petclinic/owner/PetControllerTests.java:170 | src/main/java/org/springframework/samples/petclinic/owner/PetController.java::PetController.processCreationForm | test |  |
| spring-petclinic | GET | /owners/{ownerId}/pets/{petId}/edit | src/test/java/org/springframework/samples/petclinic/owner/PetControllerTests.java:183 | src/main/java/org/springframework/samples/petclinic/owner/PetController.java::PetController.initUpdateForm | test |  |
| spring-petclinic | POST | /owners/{ownerId}/pets/{petId}/edit | src/test/java/org/springframework/samples/petclinic/owner/PetControllerTests.java:194 | src/main/java/org/springframework/samples/petclinic/owner/PetController.java::PetController.processUpdateForm | test |  |
| spring-petclinic | POST | /owners/{ownerId}/pets/{petId}/edit | src/test/java/org/springframework/samples/petclinic/owner/PetControllerTests.java:203 | src/main/java/org/springframework/samples/petclinic/owner/PetController.java::PetController.processUpdateForm | test |  |
| spring-petclinic | POST | /owners/{ownerId}/pets/{petId}/edit | src/test/java/org/springframework/samples/petclinic/owner/PetControllerTests.java:220 | src/main/java/org/springframework/samples/petclinic/owner/PetController.java::PetController.processUpdateForm | test |  |
| spring-petclinic | POST | /owners/{ownerId}/pets/{petId}/edit | src/test/java/org/springframework/samples/petclinic/owner/PetControllerTests.java:235 | src/main/java/org/springframework/samples/petclinic/owner/PetController.java::PetController.processUpdateForm | test |  |
| spring-petclinic | POST | /owners/{ownerId}/pets/{petId}/edit | src/test/java/org/springframework/samples/petclinic/owner/PetControllerTests.java:247 | src/main/java/org/springframework/samples/petclinic/owner/PetController.java::PetController.processUpdateForm | test |  |
| spring-petclinic | POST | /owners/{ownerId}/pets/{petId}/edit | src/test/java/org/springframework/samples/petclinic/owner/PetControllerTests.java:261 | src/main/java/org/springframework/samples/petclinic/owner/PetController.java::PetController.processUpdateForm | test |  |
| spring-petclinic | GET | /owners/{ownerId}/pets/{petId}/visits/new | src/test/java/org/springframework/samples/petclinic/owner/VisitControllerTests.java:70 | src/main/java/org/springframework/samples/petclinic/owner/VisitController.java::VisitController.initNewVisitForm | test |  |
| spring-petclinic | POST | /owners/{ownerId}/pets/{petId}/visits/new | src/test/java/org/springframework/samples/petclinic/owner/VisitControllerTests.java:78 | src/main/java/org/springframework/samples/petclinic/owner/VisitController.java::VisitController.processNewVisitForm | test |  |
| spring-petclinic | POST | /owners/{ownerId}/pets/{petId}/visits/new | src/test/java/org/springframework/samples/petclinic/owner/VisitControllerTests.java:89 | src/main/java/org/springframework/samples/petclinic/owner/VisitController.java::VisitController.processNewVisitForm | test |  |
| spring-petclinic | POST | /owners/{ownerId}/pets/{petId}/visits/new | src/test/java/org/springframework/samples/petclinic/owner/VisitControllerTests.java:99 | src/main/java/org/springframework/samples/petclinic/owner/VisitController.java::VisitController.processNewVisitForm | test |  |
| spring-petclinic | POST | /owners/{ownerId}/pets/{petId}/visits/new | src/test/java/org/springframework/samples/petclinic/owner/VisitControllerTests.java:112 | src/main/java/org/springframework/samples/petclinic/owner/VisitController.java::VisitController.processNewVisitForm | test |  |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| mysql | JDBC connection to MYSQL_URL, with the profile mysql; opened by Spring Boot, no line of code | src/main/resources/application-mysql.properties:3 |
| postgresql | JDBC connection to POSTGRES_URL, with the profile postgres; opened by Spring Boot, no line of code | src/main/resources/application-postgres.properties:3 |
| kubernetes | kubectl applies the manifests of k8s/ to the kind cluster of the run | .github/workflows/deploy-and-test-cluster.yml:25 |
| kubernetes | kubectl waits for the pod demo-db | .github/workflows/deploy-and-test-cluster.yml:29 |
| kubernetes | kubectl waits for the pod petclinic | .github/workflows/deploy-and-test-cluster.yml:30 |
| mysql | a mysql:9.7 container started by Testcontainers for the tests | src/test/java/org/springframework/samples/petclinic/MySqlIntegrationTests.java:50 |
| mysql | a mysql:9.7 container started by Testcontainers for the test application | src/test/java/org/springframework/samples/petclinic/MysqlTestApplication.java:39 |
| postgresql | the service postgres of docker-compose.yml, started by Spring Boot's Docker Compose support for the tests | src/test/java/org/springframework/samples/petclinic/PostgresIntegrationTests.java:52 |
| postgresql | the service postgres of docker-compose.yml, started by Spring Boot's Docker Compose support for the test application | src/test/java/org/springframework/samples/petclinic/PostgresIntegrationTests.java:75 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads | through |
| --- | --- | --- | --- | --- | --- | --- |
| petclinic/owners | relational table (H2, MySQL or PostgreSQL) | src/main/java/org/springframework/samples/petclinic/owner/Owner.java:49, src/main/resources/db/h2/schema.sql:36, src/main/resources/db/mysql/schema.sql:28, src/main/resources/db/postgres/schema.sql:26 | entità | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.processCreationForm, src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.processUpdateOwnerForm, src/main/resources/db/h2/data.sql, src/main/resources/db/mysql/data.sql, src/main/resources/db/postgres/data.sql | src/main/java/org/springframework/samples/petclinic/owner/OwnerRepository.java::OwnerRepository.findByLastNameStartingWith, src/main/java/org/springframework/samples/petclinic/owner/OwnerRepository.java::OwnerRepository.findById | `{"reads": ["src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.findOwner", "src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.findPaginatedForOwnersLastName", "src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java::OwnerController.showOwner", "src/main/java/org/springframework/samples/petclinic/owner/PetController.java::PetController.findOwner", "src/main/java/org/springframework/samples/petclinic/owner/PetController.java::PetController.findPet", "src/main/java/org/springframework/samples/petclinic/owner/VisitController.java::VisitController.loadPetWithVisit"]}` |
| petclinic/pets | relational table (H2, MySQL or PostgreSQL), name unique for an owner | src/main/java/org/springframework/samples/petclinic/owner/Pet.java:45, src/main/resources/db/h2/schema.sql:46, src/main/resources/db/mysql/schema.sql:38, src/main/resources/db/postgres/schema.sql:36 | entità | src/main/java/org/springframework/samples/petclinic/owner/PetController.java::PetController.processCreationForm, src/main/java/org/springframework/samples/petclinic/owner/PetController.java::PetController.updatePetDetails, src/main/resources/db/h2/data.sql, src/main/resources/db/mysql/data.sql, src/main/resources/db/postgres/data.sql | src/main/java/org/springframework/samples/petclinic/owner/Owner.java:67 | `{"reads": ["src/main/java/org/springframework/samples/petclinic/owner/OwnerRepository.java::OwnerRepository.findByLastNameStartingWith", "src/main/java/org/springframework/samples/petclinic/owner/OwnerRepository.java::OwnerRepository.findById"]}` |
| petclinic/visits | relational table (H2, MySQL or PostgreSQL) | src/main/java/org/springframework/samples/petclinic/owner/Visit.java:36, src/main/resources/db/h2/schema.sql:58, src/main/resources/db/mysql/schema.sql:50, src/main/resources/db/postgres/schema.sql:47 | entità | src/main/java/org/springframework/samples/petclinic/owner/VisitController.java::VisitController.processNewVisitForm, src/main/resources/db/h2/data.sql, src/main/resources/db/mysql/data.sql, src/main/resources/db/postgres/data.sql | src/main/java/org/springframework/samples/petclinic/owner/Pet.java:56 | `{"reads": ["src/main/java/org/springframework/samples/petclinic/owner/OwnerRepository.java::OwnerRepository.findByLastNameStartingWith", "src/main/java/org/springframework/samples/petclinic/owner/OwnerRepository.java::OwnerRepository.findById"]}` |
| petclinic/types | relational table (H2, MySQL or PostgreSQL), written only by the sample data | src/main/java/org/springframework/samples/petclinic/owner/PetType.java:27, src/main/resources/db/h2/schema.sql:30, src/main/resources/db/mysql/schema.sql:22, src/main/resources/db/postgres/schema.sql:20 | entità | src/main/resources/db/h2/data.sql, src/main/resources/db/mysql/data.sql, src/main/resources/db/postgres/data.sql | src/main/java/org/springframework/samples/petclinic/owner/PetTypeRepository.java::PetTypeRepository.findPetTypes, src/main/java/org/springframework/samples/petclinic/owner/Pet.java:52 | `{"reads": ["src/main/java/org/springframework/samples/petclinic/owner/PetController.java::PetController.populatePetTypes", "src/main/java/org/springframework/samples/petclinic/owner/PetTypeFormatter.java::PetTypeFormatter.parse"]}` |
| petclinic/vets | relational table (H2, MySQL or PostgreSQL), written only by the sample data | src/main/java/org/springframework/samples/petclinic/vet/Vet.java:44, src/main/resources/db/h2/schema.sql:10, src/main/resources/db/mysql/schema.sql:1, src/main/resources/db/postgres/schema.sql:1 | entità | src/main/resources/db/h2/data.sql, src/main/resources/db/mysql/data.sql, src/main/resources/db/postgres/data.sql | src/main/java/org/springframework/samples/petclinic/vet/VetRepository.java:46, src/main/java/org/springframework/samples/petclinic/vet/VetRepository.java:56 | `{"reads": ["src/main/java/org/springframework/samples/petclinic/vet/VetController.java::VetController.findPaginated", "src/main/java/org/springframework/samples/petclinic/vet/VetController.java::VetController.showResourcesVetList"]}` |
| petclinic/specialties | relational table (H2, MySQL or PostgreSQL), written only by the sample data | src/main/java/org/springframework/samples/petclinic/vet/Specialty.java:29, src/main/resources/db/h2/schema.sql:17, src/main/resources/db/mysql/schema.sql:8, src/main/resources/db/postgres/schema.sql:8 | entità | src/main/resources/db/h2/data.sql, src/main/resources/db/mysql/data.sql, src/main/resources/db/postgres/data.sql | src/main/java/org/springframework/samples/petclinic/vet/Vet.java:47 | `{"reads": ["src/main/java/org/springframework/samples/petclinic/vet/VetController.java::VetController.findPaginated", "src/main/java/org/springframework/samples/petclinic/vet/VetController.java::VetController.showResourcesVetList"]}` |
| petclinic/vet_specialties | relational join table (H2, MySQL or PostgreSQL), written only by the sample data | src/main/java/org/springframework/samples/petclinic/vet/Vet.java:48, src/main/resources/db/h2/schema.sql:23, src/main/resources/db/mysql/schema.sql:14, src/main/resources/db/postgres/schema.sql:14 | entità | src/main/resources/db/h2/data.sql, src/main/resources/db/mysql/data.sql, src/main/resources/db/postgres/data.sql | src/main/java/org/springframework/samples/petclinic/vet/Vet.java:47 | `{"reads": ["src/main/java/org/springframework/samples/petclinic/vet/VetController.java::VetController.findPaginated", "src/main/java/org/springframework/samples/petclinic/vet/VetController.java::VetController.showResourcesVetList"]}` |
| cache/vets | in-memory cache (JCache API, Caffeine at run time), no expiry set by the project | src/main/java/org/springframework/samples/petclinic/system/CacheConfiguration.java:37 | entità | src/main/java/org/springframework/samples/petclinic/vet/VetRepository.java:45, src/main/java/org/springframework/samples/petclinic/vet/VetRepository.java:55 | src/main/java/org/springframework/samples/petclinic/vet/VetRepository.java:45, src/main/java/org/springframework/samples/petclinic/vet/VetRepository.java:55 | `{"reads": ["src/main/java/org/springframework/samples/petclinic/vet/VetController.java::VetController.findPaginated", "src/main/java/org/springframework/samples/petclinic/vet/VetController.java::VetController.showResourcesVetList"]}` |
| session/locale | HTTP session attribute kept by Spring's SessionLocaleResolver, English by default | src/main/java/org/springframework/samples/petclinic/system/WebConfiguration.java:34 | entità | src/main/java/org/springframework/samples/petclinic/system/WebConfiguration.java::WebConfiguration.localeChangeInterceptor | src/main/java/org/springframework/samples/petclinic/system/WebConfiguration.java::WebConfiguration.localeResolver |  |
| flash/message | flash attribute, kept for the request after a redirect | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:85 | entità | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:85, src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:169, src/main/java/org/springframework/samples/petclinic/owner/PetController.java:135, src/main/java/org/springframework/samples/petclinic/owner/PetController.java:177, src/main/java/org/springframework/samples/petclinic/owner/VisitController.java:110 | src/main/resources/templates/owners/ownerDetails.html:9, src/main/resources/templates/owners/ownerDetails.html:10 |  |
| flash/error | flash attribute; of its three writers two return a view without a redirect and the third redirects to the edit form, whose template does not print it | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:80 | entità | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:80, src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:157, src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:163 | src/main/resources/templates/owners/ownerDetails.html:13, src/main/resources/templates/owners/ownerDetails.html:14 |  |

## 13. Configuration

| kind | declared_in | key | reads | value |
| --- | --- | --- | --- | --- |
| Spring property | src/main/resources/application.properties:2, src/main/resources/application-mysql.properties:2, src/main/resources/application-postgres.properties:2 | database | src/main/resources/application.properties:3, src/main/resources/application.properties:4 |  |
| Spring property | src/main/resources/application.properties:3 | spring.sql.init.schema-locations |  |  |
| Spring property | src/main/resources/application.properties:4 | spring.sql.init.data-locations |  |  |
| Spring property | src/main/resources/application-mysql.properties:7, src/main/resources/application-postgres.properties:7 | spring.sql.init.mode |  |  |
| Spring property | src/main/resources/application-mysql.properties:3, src/main/resources/application-postgres.properties:3 | spring.datasource.url |  |  |
| Spring property | src/main/resources/application-mysql.properties:4, src/main/resources/application-postgres.properties:4 | spring.datasource.username |  |  |
| Spring property | src/main/resources/application-mysql.properties:5, src/main/resources/application-postgres.properties:5 | spring.datasource.password |  |  |
|  | src/main/resources/application-mysql.properties:3 | MYSQL_URL | src/main/resources/application-mysql.properties:3 |  |
|  | src/main/resources/application-mysql.properties:4, docker-compose.yml:9 | MYSQL_USER | src/main/resources/application-mysql.properties:4 |  |
|  | src/main/resources/application-mysql.properties:5 | MYSQL_PASS | src/main/resources/application-mysql.properties:5 |  |
|  | src/main/resources/application-postgres.properties:3 | POSTGRES_URL | src/main/resources/application-postgres.properties:3 |  |
|  | src/main/resources/application-postgres.properties:4, docker-compose.yml:20, k8s/db.yml:47 | POSTGRES_USER | src/main/resources/application-postgres.properties:4 |  |
|  | src/main/resources/application-postgres.properties:5 | POSTGRES_PASS | src/main/resources/application-postgres.properties:5 |  |
| variable of the MySQL container | docker-compose.yml:7 | MYSQL_ROOT_PASSWORD |  |  |
| variable of the MySQL container | docker-compose.yml:8 | MYSQL_ALLOW_EMPTY_PASSWORD |  |  |
| variable of the MySQL container | docker-compose.yml:10 | MYSQL_PASSWORD |  |  |
| variable of the MySQL container | docker-compose.yml:11 | MYSQL_DATABASE |  |  |
| variable of the PostgreSQL container | docker-compose.yml:19, k8s/db.yml:52 | POSTGRES_PASSWORD |  |  |
| variable of the PostgreSQL container | docker-compose.yml:21, k8s/db.yml:57 | POSTGRES_DB |  |  |
|  | k8s/petclinic.yml:35 | SPRING_PROFILES_ACTIVE |  |  |
|  | k8s/petclinic.yml:37 | SERVICE_BINDING_ROOT |  |  |
|  | k8s/petclinic.yml:39 | SPRING_APPLICATION_JSON |  |  |
| Spring property | src/main/resources/application.properties:7 | spring.thymeleaf.mode |  |  |
| Spring property | src/main/resources/application.properties:10 | spring.jpa.hibernate.ddl-auto |  |  |
| Spring property | src/main/resources/application.properties:11 | spring.jpa.open-in-view |  |  |
| Spring property | src/main/resources/application.properties:12 | spring.jpa.hibernate.naming.physical-strategy |  |  |
| Spring property | src/main/resources/application.properties:13 | spring.jpa.properties.hibernate.default_batch_fetch_size |  |  |
| Spring property | src/main/resources/application.properties:16 | spring.messages.basename |  |  |
| Spring property | src/main/resources/application.properties:21 | management.endpoints.web.exposure.include |  |  |
| Spring property | src/main/resources/application.properties:24 | logging.level.org.springframework |  |  |
| Spring property | src/main/resources/application.properties:29 | spring.web.resources.cache.cachecontrol.max-age |  |  |
| literal constant, five rows a page | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:142, src/main/java/org/springframework/samples/petclinic/vet/VetController.java:66 | pageSize | src/main/java/org/springframework/samples/petclinic/owner/OwnerController.java:144, src/main/java/org/springframework/samples/petclinic/vet/VetController.java:68 | 5 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | runner | scope | before | needs | note | in_daodan | surface | port | port_in | from_docs | configured_in | whole_system | ports | also_in | shell |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | spring-petclinic |  | . | ./mvnw, -B, verify | ci | dichiarato | .github/workflows/maven-build.yml:29 | ./mvnw -B verify | Runs every JUnit test with Maven, after compiling and before packaging. | junit-jupiter | integration |  | `{"tools": [{"name": "java 17", "at": ".github/workflows/maven-build.yml:23"}]}` | The same line also builds the jar (the builds entry). It runs unit, web slice and integration tests together: no configuration of the project separates them. MySqlIntegrationTests and PostgresIntegrationTests start a database with Docker (Testcontainers, Docker Compose) and are skipped where Docker is missing (MySqlIntegrationTests.java:43, PostgresIntegrationTests.java:68). The validate phase runs the format and nohttp checks first. | not measured |  |  |  |  |  |  |  |  |  |
| tests | spring-petclinic |  | . | ./gradlew, build | ci | dichiarato | .github/workflows/gradle-build.yml:31 | ./gradlew build | Runs every JUnit test with Gradle, after compiling. | junit-jupiter | integration |  | `{"tools": [{"name": "java 17", "at": ".github/workflows/gradle-build.yml:23"}, {"name": "gradle", "at": ".github/workflows/gradle-build.yml:29"}]}` | The same line also builds the jar (the builds entry) and runs the checkstyle and format checks. The same 18 test classes as Maven, with the same two that need Docker and are skipped without it. | not measured |  |  |  |  |  |  |  |  |  |
| starts | spring-petclinic | Web application | . | ./mvnw, spring-boot:run | project | dichiarato | README.md:28 | ./mvnw spring-boot:run | Starts the application with Maven on the in-memory H2 database, created and filled at the start. |  |  |  | `{"tools": [{"name": "java 17", "at": "pom.xml:19"}]}` | No server.port in the project: 8080 is Spring Boot's default, named by the manifest, the JMeter plan and README.md:36. | not measured | web | 8080 | k8s/petclinic.yml:46 | yes | pom.xml:257 |  |  |  |  |
| starts | spring-petclinic | Web application | . | ./gradlew, bootRun | project | dichiarato | README.md:33 | ./gradlew bootRun | Starts the application with Gradle on the in-memory H2 database, created and filled at the start. |  |  |  | `{"tools": [{"name": "java 17", "at": "build.gradle:19"}]}` |  | not measured | web | 8080 | k8s/petclinic.yml:46 | yes | build.gradle:4 |  |  |  |  |
| starts | spring-petclinic | Web application | . | mvn, spring-boot:run, -Dspring-boot.run.profiles=mysql | project | dichiarato | src/main/resources/db/mysql/petclinic_db_setup_mysql.txt:29 | mvn spring-boot:run -Dspring-boot.run.profiles=mysql | Starts the application with Maven and the profile mysql, on a MySQL server. |  |  | `[{"root": ".", "argv": ["docker", "compose", "up", "mysql"], "declared_in": "README.md:88"}]` | `{"services": [{"name": "mysql", "at": "docker-compose.yml:2"}], "tools": [{"name": "java 17", "at": "pom.xml:19"}, {"name": "maven", "at": "src/main/resources/db/mysql/petclinic_db_setup_mysql.txt:29"}]}` | The source writes mvn, not the wrapper. Address, user and password of the database have defaults for localhost, the ones docker-compose.yml gives its MySQL container. | not measured | web | 8080 | k8s/petclinic.yml:46 | yes | src/main/resources/application-mysql.properties:2 |  |  |  |  |
| starts | spring-petclinic | Web application | . | mvn, spring-boot:run, -Dspring-boot.run.profiles=postgres | project | dichiarato | src/main/resources/db/postgres/petclinic_db_setup_postgres.txt:17 | mvn spring-boot:run -Dspring-boot.run.profiles=postgres | Starts the application with Maven and the profile postgres, on a PostgreSQL server. |  |  | `[{"root": ".", "argv": ["docker", "compose", "up", "postgres"], "declared_in": "README.md:94"}]` | `{"services": [{"name": "postgres", "at": "docker-compose.yml:14"}], "tools": [{"name": "java 17", "at": "pom.xml:19"}, {"name": "maven", "at": "src/main/resources/db/postgres/petclinic_db_setup_postgres.txt:17"}]}` | The source writes mvn, not the wrapper. Address, user and password of the database have defaults for localhost, the ones docker-compose.yml gives its PostgreSQL container. | not measured | web | 8080 | k8s/petclinic.yml:46 | yes | src/main/resources/application-postgres.properties:2 |  |  |  |  |
| starts | spring-petclinic | Web application | . | docker, run, -p, 8080:8080, docker.io/library/spring-petclinic:latest | project | dichiarato | README.md:55 | docker run -p 8080:8080 docker.io/library/spring-petclinic:latest | Starts the container image of the application, on H2. |  |  | `[{"root": ".", "argv": ["./mvnw", "spring-boot:build-image"], "declared_in": "README.md:48"}]` | `{"tools": [{"name": "docker", "at": "README.md:45"}]}` |  | not measured | web | 8080 | README.md:55 | yes |  |  |  |  |  |
| starts |  |  | . | kubectl, apply, -f, k8s/ | ci | dichiarato | .github/workflows/deploy-and-test-cluster.yml:25 | kubectl apply -f k8s/ | Starts the application (profile postgres) and its PostgreSQL in a Kubernetes cluster. |  |  |  | `{"tools": [{"name": "kind", "at": ".github/workflows/deploy-and-test-cluster.yml:21"}, {"name": "kubectl", "at": ".github/workflows/deploy-and-test-cluster.yml:25"}]}` | It runs the published image dsyer/petclinic, not the checkout. The Service petclinic is a NodePort: the port on the node is the cluster's choice; the container listens on 8080. | not measured |  |  |  |  |  | yes | `[{"service": "petclinic", "port": 80, "port_in": "k8s/petclinic.yml:9"}, {"service": "demo-db", "port": 5432, "port_in": "k8s/db.yml:23"}]` |  |  |
| builds | spring-petclinic |  | . | ./mvnw, -B, verify | ci | dichiarato | .github/workflows/maven-build.yml:29 | ./mvnw -B verify | Compiles, checks, tests and packages the jar with Maven. |  |  |  | `{"tools": [{"name": "java 17", "at": ".github/workflows/maven-build.yml:23"}]}` | The same line is the tests entry. | not measured |  |  |  |  |  |  |  |  |  |
| builds | spring-petclinic |  | . | ./gradlew, build | ci | dichiarato | .github/workflows/gradle-build.yml:31 | ./gradlew build | Compiles, checks, tests and packages the jar with Gradle. |  |  |  | `{"tools": [{"name": "java 17", "at": ".github/workflows/gradle-build.yml:23"}, {"name": "gradle", "at": ".github/workflows/gradle-build.yml:29"}]}` | The same line is the tests entry. | not measured |  |  |  |  |  |  |  |  |  |
| builds | spring-petclinic |  | . | ./mvnw, install | project | dichiarato | .gitpod.yml:5 | init: ./mvnw install | Builds and tests the project and installs its jar in the local Maven repository, when a Gitpod workspace is created. |  |  |  | `{"tools": [{"name": "java 17", "at": ".devcontainer/Dockerfile:11"}]}` |  | not measured |  |  |  |  |  |  |  |  |  |
| builds | spring-petclinic |  | . | ./mvnw, package, -P, css | project | dichiarato | README.md:103 | ./mvnw package -P css | Compiles the SCSS and Bootstrap into petclinic.css, then packages the jar. |  |  |  | `{"tools": [{"name": "java 17", "at": "pom.xml:19"}]}` | It rewrites the committed src/main/resources/static/resources/css/petclinic.css and, being package, runs the tests too. Gradle has no equivalent. | not measured |  |  |  | yes | pom.xml:324 |  |  |  |  |
| builds | spring-petclinic |  | . | ./mvnw, spring-boot:build-image | project | dichiarato | README.md:48 | ./mvnw spring-boot:build-image | Builds the container image of the application with Spring Boot's plugin; the project has no Dockerfile of its own. |  |  |  | `{"tools": [{"name": "docker", "at": "README.md:45"}, {"name": "java 17", "at": "pom.xml:19"}]}` |  | not measured |  |  |  | yes | pom.xml:257 |  |  |  |  |
| prepares | spring-petclinic |  | . | docker, compose, up, mysql | project | dichiarato | README.md:88 | docker compose up mysql | Starts the MySQL server of the profile mysql, on port 3306. |  |  |  | `{"tools": [{"name": "docker", "at": "README.md:85"}], "env": [{"name": "MYSQL_ALLOW_EMPTY_PASSWORD", "at": "docker-compose.yml:8"}, {"name": "MYSQL_USER", "at": "docker-compose.yml:9"}, {"name": "MYSQL_PASSWORD", "at": "docker-compose.yml:10"}, {"name": "MYSQL_DATABASE", "at": "docker-compose.yml:11"}]}` | It stays in the foreground. docker-compose.yml writes the variables; line 13 mounts ./conf.d, a folder the repository does not have. | not measured |  |  |  | yes | docker-compose.yml:2 |  |  |  |  |
| prepares | spring-petclinic |  | . | docker, compose, up, postgres | project | dichiarato | README.md:94 | docker compose up postgres | Starts the PostgreSQL server of the profile postgres, on port 5432. |  |  |  | `{"tools": [{"name": "docker", "at": "README.md:85"}], "env": [{"name": "POSTGRES_USER", "at": "docker-compose.yml:20"}, {"name": "POSTGRES_PASSWORD", "at": "docker-compose.yml:19"}, {"name": "POSTGRES_DB", "at": "docker-compose.yml:21"}]}` | It stays in the foreground. docker-compose.yml writes the variables. | not measured |  |  |  | yes | docker-compose.yml:14 |  |  |  |  |
| prepares | spring-petclinic |  | . | docker, run, -e, MYSQL_USER=petclinic, -e, MYSQL_PASSWORD=$MYSQL_PASSWORD, -e, MYSQL_ROOT_PASSWORD=$MYSQL_ROOT_PASSWORD, -e, MYSQL_DATABASE=petclinic, -p, 3306:3306, mysql:9.7 | project | dichiarato | README.md:73 | mysql:9.7 | Starts a MySQL container for the profile mysql on port 3306 without Docker Compose. |  |  |  | `{"tools": [{"name": "docker", "at": "README.md:70"}], "env": [{"name": "MYSQL_USER", "at": "README.md:73"}, {"name": "MYSQL_PASSWORD", "at": "README.md:73"}, {"name": "MYSQL_ROOT_PASSWORD", "at": "README.md:73"}, {"name": "MYSQL_DATABASE", "at": "README.md:73"}]}` | The source line writes literal passwords, replaced here by $MYSQL_PASSWORD and $MYSQL_ROOT_PASSWORD (gap secret_in_source). | not measured |  |  |  | yes |  |  |  |  |  |
| prepares | spring-petclinic |  | . | docker, run, -e, POSTGRES_USER=petclinic, -e, POSTGRES_PASSWORD=$POSTGRES_PASSWORD, -e, POSTGRES_DB=petclinic, -p, 5432:5432, postgres:18.4 | project | dichiarato | README.md:79 | postgres:18.4 | Starts a PostgreSQL container for the profile postgres on port 5432 without Docker Compose. |  |  |  | `{"tools": [{"name": "docker", "at": "README.md:70"}], "env": [{"name": "POSTGRES_USER", "at": "README.md:79"}, {"name": "POSTGRES_PASSWORD", "at": "README.md:79"}, {"name": "POSTGRES_DB", "at": "README.md:79"}]}` | The source line writes a literal password, replaced here by $POSTGRES_PASSWORD (gap secret_in_source). | not measured |  |  |  | yes |  |  |  |  |  |
| prepares | spring-petclinic |  | . | docker-compose, up | project | dichiarato | src/main/resources/db/mysql/petclinic_db_setup_mysql.txt:16 | docker-compose up | Starts both database servers of docker-compose.yml. |  |  |  | `{"tools": [{"name": "docker-compose", "at": "src/main/resources/db/mysql/petclinic_db_setup_mysql.txt:16"}], "env": [{"name": "MYSQL_ALLOW_EMPTY_PASSWORD", "at": "docker-compose.yml:8"}, {"name": "MYSQL_USER", "at": "docker-compose.yml:9"}, {"name": "MYSQL_PASSWORD", "at": "docker-compose.yml:10"}, {"name": "MYSQL_DATABASE", "at": "docker-compose.yml:11"}, {"name": "POSTGRES_PASSWORD", "at": "docker-compose.yml:19"}, {"name": "POSTGRES_USER", "at": "docker-compose.yml:20"}, {"name": "POSTGRES_DB", "at": "docker-compose.yml:21"}]}` |  | not measured |  |  |  | yes | docker-compose.yml:1 |  |  | src/main/resources/db/postgres/petclinic_db_setup_postgres.txt:9 |  |
| prepares | spring-petclinic |  | . | ./mvnw, generate-resources | project | dichiarato | README.md:132 | ./mvnw generate-resources | Runs Maven up to generate-resources, which the documentation gives to generate the CSS before a start from an IDE. |  |  |  |  | As written it generates no CSS: the SCSS plugin is only in the profile css (pom.xml:324), which this command does not activate. The committed petclinic.css makes the step unnecessary. | not measured |  |  |  | yes | pom.xml:366 |  |  | README.md:138 |  |
| prepares | spring-petclinic |  | . | sudo, usermod, -a, -G, sdkman, gitpod | project | dichiarato | .gitpod.yml:4 | before: sudo usermod -a -G sdkman gitpod | Adds the user of a Gitpod workspace to the sdkman group of the installed Java version manager. |  |  |  |  | Only for Gitpod. | not measured |  |  |  |  |  |  |  |  |  |
| prepares | spring-petclinic |  | . | if, [, "${NODE_VERSION}", !=, "none", ];, then, su, vscode, -c, "umask 0002 && . /usr/local/share/nvm/nvm.sh && nvm install ${NODE_VERSION} 2>&1";, fi | project | dichiarato | .devcontainer/Dockerfile:5 | nvm install ${NODE_VERSION} | Installs Node in the workspace image of Gitpod, when NODE_VERSION is not none, its default. |  |  |  | `{"env": [{"name": "NODE_VERSION", "at": ".devcontainer/Dockerfile:4"}]}` | A RUN of the image, which only Gitpod builds (.gitpod.yml:2); the application uses no Node. | not measured |  |  |  |  |  |  |  |  | yes |
| prepares | spring-petclinic |  | . | sudo, mkdir, /home/$USER/.m2, /home/$USER/.gradle | project | dichiarato | .devcontainer/Dockerfile:10 | sudo mkdir /home/$USER/.m2 | Creates the Maven and Gradle cache folders in the workspace image of Gitpod. |  |  |  | `{"env": [{"name": "USER", "at": ".devcontainer/Dockerfile:6"}]}` | A RUN of the image, which only Gitpod builds. | not measured |  |  |  |  |  |  |  |  |  |
| prepares | spring-petclinic |  | . | bash, -lc, . /usr/local/sdkman/bin/sdkman-init.sh && sdk install java $JAVA_VERSION && sdk use java $JAVA_VERSION | project | dichiarato | .devcontainer/Dockerfile:11 | sdk install java $JAVA_VERSION | Installs the JDK in the workspace image of Gitpod. |  |  |  | `{"env": [{"name": "JAVA_VERSION", "at": ".devcontainer/Dockerfile:9"}]}` | A RUN of the image, which only Gitpod builds. | not measured |  |  |  |  |  |  |  |  | yes |
| prepares | spring-petclinic |  | . | sudo, usermod, -a, -G, nvm, gitpod | project | dichiarato | .gitpod.yml:4 | sudo usermod -a -G nvm gitpod | Adds the user of a Gitpod workspace to the nvm group of the installed Node version manager. |  |  |  |  | Only for Gitpod. | not measured |  |  |  |  |  |  |  |  |  |
| prepares | spring-petclinic |  | . | sudo, chown, -R, gitpod, /usr/local/sdkman, /usr/local/share/nvm | project | dichiarato | .gitpod.yml:4 | sudo chown -R gitpod /usr/local/sdkman /usr/local/share/nvm | Gives the user of a Gitpod workspace the folders of the Java and Node version managers. |  |  |  |  | Only for Gitpod. | not measured |  |  |  |  |  |  |  |  |  |
| prepares | spring-petclinic |  | . | sudo, chown, $USER:$USER, /home/$USER/.m2, /home/$USER/.gradle | project | dichiarato | .devcontainer/Dockerfile:10 | sudo chown $USER:$USER /home/$USER/.m2 /home/$USER/.gradle | Gives the user of the Gitpod workspace image its Maven and Gradle cache folders. |  |  |  | `{"env": [{"name": "USER", "at": ".devcontainer/Dockerfile:6"}]}` | A RUN of the image, which only Gitpod builds. | not measured |  |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | runner | scope | port | port_in | rests_on | before | needs | note | in_daodan | surface |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | spring-petclinic | Web application | . | jmeter, -n, -t, src/test/jmeter/petclinic_test_plan.jmx | proposal | proposto | Runs the load test against a started application: 500 threads, ten loops, 13 requests each. | The repository has a JMeter plan against localhost:8080 and no command that runs it; -n -t is JMeter's own way to run a plan without its window. | jmeter | integration | 8080 | src/test/jmeter/petclinic_test_plan.jmx:19 | src/test/jmeter/petclinic_test_plan.jmx:32, src/test/jmeter/petclinic_test_plan.jmx:14, src/test/jmeter/petclinic_test_plan.jmx:19 | `[{"root": ".", "argv": ["./mvnw", "spring-boot:run"], "declared_in": "README.md:28"}]` | `{"tools": [{"name": "jmeter", "at": "src/test/jmeter/petclinic_test_plan.jmx:32"}], "commands": [{"name": "./mvnw spring-boot:run", "at": "README.md:28"}]}` | It drives HTTP, not a browser. The plan asserts nothing on the answers; its owner update (nine-digit telephone) and its visit (past date) are refused by the validation. | not measured |  |
| starts | spring-petclinic | Web application | . | ./gradlew, bootRun, --args=--spring.profiles.active=mysql | proposal | proposto | Starts the application with Gradle and the profile mysql, on a MySQL server. | The documentation gives bootRun and the property spring.profiles.active=mysql but no Gradle command with it; --args is the Spring Boot Gradle plugin's own way to pass it. |  |  | 8080 | k8s/petclinic.yml:46 | README.md:33, README.md:68, src/main/resources/application-mysql.properties:2, build.gradle:4, docker-compose.yml:2 | `[{"root": ".", "argv": ["docker", "compose", "up", "mysql"], "declared_in": "README.md:88"}]` | `{"services": [{"name": "mysql", "at": "docker-compose.yml:2"}], "tools": [{"name": "java 17", "at": "build.gradle:19"}]}` |  | not measured | web |
| starts | spring-petclinic | Web application | . | ./gradlew, bootRun, --args=--spring.profiles.active=postgres | proposal | proposto | Starts the application with Gradle and the profile postgres, on a PostgreSQL server. | The documentation gives bootRun and the property spring.profiles.active=postgres but no Gradle command with it; --args is the Spring Boot Gradle plugin's own way to pass it. |  |  | 8080 | k8s/petclinic.yml:46 | README.md:33, README.md:68, src/main/resources/application-postgres.properties:2, build.gradle:4, docker-compose.yml:14 | `[{"root": ".", "argv": ["docker", "compose", "up", "postgres"], "declared_in": "README.md:94"}]` | `{"services": [{"name": "postgres", "at": "docker-compose.yml:14"}], "tools": [{"name": "java 17", "at": "build.gradle:19"}]}` |  | not measured | web |
| starts | spring-petclinic | Web application | . | ./mvnw, spring-boot:test-run, -Dspring-boot.run.main-class=org.springframework.samples.petclinic.MysqlTestApplication | proposal | proposto | Starts the application on a MySQL container that Testcontainers creates. | README.md:99 recommends this main method from an IDE and gives no command; spring-boot:test-run is the plugin's goal that starts a main class with the test classpath. |  |  | 8080 | k8s/petclinic.yml:46 | src/test/java/org/springframework/samples/petclinic/MysqlTestApplication.java:42, pom.xml:257, pom.xml:178 |  | `{"tools": [{"name": "java 17", "at": "pom.xml:19"}, {"name": "docker", "at": "src/test/java/org/springframework/samples/petclinic/MysqlTestApplication.java:39"}]}` |  | not measured | web |
| starts | spring-petclinic | Web application | . | ./mvnw, spring-boot:test-run, -Dspring-boot.run.main-class=org.springframework.samples.petclinic.PostgresIntegrationTests | proposal | proposto | Starts the application on the PostgreSQL that Spring Boot starts from docker-compose.yml. | README.md:99 recommends this main method from an IDE and gives no command; spring-boot:test-run is the plugin's goal that starts a main class with the test classpath. |  |  | 8080 | k8s/petclinic.yml:46 | src/test/java/org/springframework/samples/petclinic/PostgresIntegrationTests.java:71, pom.xml:257, pom.xml:163, docker-compose.yml:14 |  | `{"tools": [{"name": "java 17", "at": "pom.xml:19"}, {"name": "docker", "at": "src/test/java/org/springframework/samples/petclinic/PostgresIntegrationTests.java:75"}]}` |  | not measured | web |
| debug | spring-petclinic | Web application | . | ./mvnw, spring-boot:run, -Dspring-boot.run.jvmArguments=-agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=5005 | proposal | proposto | Starts the application with Maven and lets a debugger attach on port 5005. | The project declares no debug command; JDWP is the JVM's convention and spring-boot.run.jvmArguments is the plugin's way to pass it to the Maven start. |  |  | 8080 | k8s/petclinic.yml:46 | README.md:28, pom.xml:257, src/main/java/org/springframework/samples/petclinic/PetClinicApplication.java:32 |  | `{"tools": [{"name": "java 17", "at": "pom.xml:19"}]}` |  | not measured | web |
| debug | spring-petclinic | Web application | . | ./gradlew, bootRun, --debug-jvm | proposal | proposto | Starts the application with Gradle, waiting for a debugger on Gradle's default debug port. | The project declares no debug command; --debug-jvm is Gradle's own option of a task that runs Java, which waits for a debugger over JDWP. |  |  | 8080 | k8s/petclinic.yml:46 | README.md:33, build.gradle:4, src/main/java/org/springframework/samples/petclinic/PetClinicApplication.java:32 |  | `{"tools": [{"name": "java 17", "at": "build.gradle:19"}]}` |  | not measured | web |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MYSQL_URL | JDBC address of the MySQL database, with the profile mysql. | no | spring-petclinic | starts | src/main/resources/application-mysql.properties:3 | no | src/main/resources/application-mysql.properties:3 |  |  |
| MYSQL_USER | User of the MySQL database: the application signs in with it, and the MySQL container creates it from the variable of the same name. | no | spring-petclinic | starts, prepares | src/main/resources/application-mysql.properties:4, docker-compose.yml:9 | no | src/main/resources/application-mysql.properties:4 | `[{"where": "compose", "at": "docker-compose.yml:9", "how": "literal"}, {"where": "docs", "at": "README.md:73", "how": "literal"}]` |  |
| MYSQL_PASS | Password the application uses for the MySQL database. | yes | spring-petclinic | starts | src/main/resources/application-mysql.properties:5 | no | src/main/resources/application-mysql.properties:5 |  |  |
| POSTGRES_URL | JDBC address of the PostgreSQL database, with the profile postgres. | no | spring-petclinic | starts | src/main/resources/application-postgres.properties:3 | no | src/main/resources/application-postgres.properties:3 |  |  |
| POSTGRES_USER | User of the PostgreSQL database: the application signs in with it, and the PostgreSQL container creates it from the variable of the same name. | no | spring-petclinic | starts, prepares, release | src/main/resources/application-postgres.properties:4, docker-compose.yml:20, k8s/db.yml:47 | no | src/main/resources/application-postgres.properties:4 | `[{"where": "compose", "at": "docker-compose.yml:20", "how": "literal"}, {"where": "deployment", "at": "k8s/db.yml:47", "how": "secret"}, {"where": "docs", "at": "README.md:79", "how": "literal"}]` |  |
| POSTGRES_PASS | Password the application uses for the PostgreSQL database. | yes | spring-petclinic | starts | src/main/resources/application-postgres.properties:5 | no | src/main/resources/application-postgres.properties:5 |  |  |
| MYSQL_ROOT_PASSWORD | Root password of the MySQL container, left empty by the compose file. | yes |  | prepares | docker-compose.yml:7 | no |  | `[{"where": "compose", "at": "docker-compose.yml:7", "how": "empty"}, {"where": "docs", "at": "README.md:73", "how": "literal"}]` |  |
| MYSQL_ALLOW_EMPTY_PASSWORD | Lets the MySQL container start with an empty root password. | no |  | prepares | docker-compose.yml:8 | yes |  | `[{"where": "compose", "at": "docker-compose.yml:8", "how": "literal"}]` |  |
| MYSQL_PASSWORD | Password of the user the MySQL container creates; the application's MYSQL_PASS must be the same. | yes |  | prepares | docker-compose.yml:10 | yes |  | `[{"where": "compose", "at": "docker-compose.yml:10", "how": "literal"}, {"where": "docs", "at": "README.md:73", "how": "literal"}]` |  |
| MYSQL_DATABASE | Database the MySQL container creates. | no |  | prepares | docker-compose.yml:11 | yes |  | `[{"where": "compose", "at": "docker-compose.yml:11", "how": "literal"}, {"where": "docs", "at": "README.md:73", "how": "literal"}]` |  |
| POSTGRES_PASSWORD | Password of the user the PostgreSQL container creates; the application's POSTGRES_PASS must be the same. | yes |  | prepares, release | docker-compose.yml:19, k8s/db.yml:52 | yes |  | `[{"where": "compose", "at": "docker-compose.yml:19", "how": "literal"}, {"where": "deployment", "at": "k8s/db.yml:52", "how": "secret"}, {"where": "docs", "at": "README.md:79", "how": "literal"}]` |  |
| POSTGRES_DB | Database the PostgreSQL container creates. | no |  | prepares, release | docker-compose.yml:21, k8s/db.yml:57 | yes |  | `[{"where": "compose", "at": "docker-compose.yml:21", "how": "literal"}, {"where": "deployment", "at": "k8s/db.yml:57", "how": "secret"}, {"where": "docs", "at": "README.md:79", "how": "literal"}]` |  |
| SPRING_PROFILES_ACTIVE | Spring profile of the application, read by Spring Boot: mysql, postgres or none. | no | spring-petclinic | starts, release | k8s/petclinic.yml:35 | no |  | `[{"where": "deployment", "at": "k8s/petclinic.yml:35", "how": "literal"}]` | MySQL or PostgreSQL instead of H2 |
| SPRING_APPLICATION_JSON | Spring properties as JSON, read by Spring Boot; the manifest adds the health probe paths with it. | no | spring-petclinic | release | k8s/petclinic.yml:39 | no |  | `[{"where": "deployment", "at": "k8s/petclinic.yml:39", "how": "literal"}]` | the probes /livez and /readyz |
| SERVICE_BINDING_ROOT | Folder of the mounted database binding, set by the manifest and read by nothing in the checkout. | no |  | release | k8s/petclinic.yml:37 | no |  | `[{"where": "deployment", "at": "k8s/petclinic.yml:37", "how": "literal"}]` |  |
| JAVA_HOME | JDK that the Maven and Gradle wrappers use; without it they use the one on the PATH. | no | spring-petclinic | tests, starts, builds, prepares, debug | mvnw:47, gradlew:120 | no |  |  |  |
| MAVEN_USER_HOME | Folder where the Maven wrapper keeps the Maven it downloads. | no | spring-petclinic | tests, starts, builds, prepares, debug | mvnw:145 | no | mvnw:145 |  |  |
| GRADLE_USER_HOME | Folder where the Gradle wrapper keeps the Gradle distribution it downloads. | no | spring-petclinic | tests, starts, builds, debug | gradle/wrapper/gradle-wrapper.properties:1, gradle/wrapper/gradle-wrapper.properties:8 | no |  |  |  |
| MVNW_REPOURL | Repository from which the Maven wrapper downloads Maven. | no | spring-petclinic | tests, starts, builds, prepares, debug | mvnw:141 | no |  |  | download of Maven from another repository |
| MVNW_USERNAME | User with which the Maven wrapper downloads Maven. | no | spring-petclinic | tests, starts, builds, prepares, debug | mvnw:194 | no |  |  | download of Maven from a repository with an account |
| MVNW_PASSWORD | Password with which the Maven wrapper downloads Maven. | yes | spring-petclinic | tests, starts, builds, prepares, debug | mvnw:189 | no |  |  | download of Maven from a repository with an account |
| MVNW_VERBOSE | Log level of the Maven wrapper. | no | spring-petclinic | tests, starts, builds, prepares, debug | mvnw:33 | no |  |  | verbose output of the Maven wrapper |
| JAVA_OPTS | JVM options of the Gradle wrapper. | no | spring-petclinic | tests, starts, builds, debug | gradlew:242 | no |  |  |  |
| GRADLE_OPTS | JVM options of the Gradle wrapper, for Gradle alone. | no | spring-petclinic | tests, starts, builds, debug | gradlew:242 | no |  |  |  |
| VARIANT | Tag of the base image of the Gitpod workspace, a build argument. | no |  | prepares | .devcontainer/Dockerfile:3 | no | .devcontainer/Dockerfile:2 |  |  |
| NODE_VERSION | Node version of the Gitpod workspace image, a build argument; none installs nothing. | no |  | prepares | .devcontainer/Dockerfile:5 | no | .devcontainer/Dockerfile:4 |  |  |
| USER | User of the Gitpod workspace image, a build argument. | no |  | prepares | .devcontainer/Dockerfile:10 | no | .devcontainer/Dockerfile:6 |  |  |
| JAVA_VERSION | JDK version of the Gitpod workspace image, a build argument. | no |  | prepares | .devcontainer/Dockerfile:11 | no | .devcontainer/Dockerfile:9 |  |  |

## 17. Logins

None.

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| pom.xml and build.gradle declare the same application over the same sources: the map has one Web application, not one per build tool | the two manifests share every source file; what differs is only the commands, which are in commands.json |
| .github (three CI workflows) is owned by no internal node | tooling: the workflows are the evidence of the external node Github Actions and are cited by the three devops flows it starts |
| k8s (two manifests) is owned by no internal node | deployment configuration: it is the evidence of the external nodes Kubernetes and Postgres |
| .devcontainer, .mvn, gradle, mvnw, mvnw.cmd, gradlew, gradlew.bat and src/checkstyle are owned by no node below the whole system | tooling: the development container, the two build wrappers and the checkstyle configuration |
| src/test (20 Java files, 18 of them JUnit test classes, and a JMeter plan) is a member of Web application and has no node of its own | tests of the one application; the JMeter plan is cited by the flow Load test |
| the image dsyer/petclinic that k8s/petclinic.yml:33 deploys is built by no file of the repository; the arrow from Kubernetes to Web application assumes it is this application | the repository has no Dockerfile of the application and no workflow that builds or pushes an image; README.md:48 only documents ./mvnw spring-boot:build-image, which names the image spring-petclinic |
| the link from an exception to the page Something happened... is not written in the project: the arrow of Error page display cites the throw | Spring Boot resolves the view named error (templates/error.html) by convention, and no line of the project maps /error |
| the H2 console at /h2-console (README.md:65) is not in the map | no file of the project enables it; it can only come from the defaults of spring-boot-devtools, which could not be confirmed without running the application |
| the Actuator endpoints are not enumerated: only /livez and /readyz, which k8s/petclinic.yml names, are listed | the framework serves them (management.endpoints.web.exposure.include=*) and no line of the project writes their paths; which ones exist depends on the classpath at run time |
| the static files (/resources/** from src/main/resources/static, /webjars/** from the Bootstrap and Font Awesome webjars) have no node apart from Stylesheet | Spring Boot serves them by its defaults; the templates link them and no handler of the project is involved |
| Clinic employee is the only actor of the product and its name is inferred | the application has no login, no user and no role, and no document of the project names who uses it |
| who calls GET /vets (the veterinarians as data) is not established | no template or script of the repository requests it, only a test does (src/test/java/org/springframework/samples/petclinic/vet/VetControllerTests.java:105); the flow starts at the route |
| whether the error page shows the exception's message in a development start is not established | templates/error.html:18 prints ${message}; no configuration of the application sets spring.web.error.include-message (only CrashControllerIntegrationTests.java:51 does), and the defaults spring-boot-devtools may add cannot be read in the project |
| the test applications of README.md:99 (main methods of PetClinicIntegrationTests, MysqlTestApplication and PostgresIntegrationTests, which start the application with H2, with MySQL in Testcontainers and with PostgreSQL through Docker Compose) are not flows of the map | development-time ways to start the same application from an IDE; they are entry points of graph.json |
| whether Web application runs on Kubernetes in production is not established: it has no `on` | the manifests of k8s/ are applied only by the workflow that tests them on a kind cluster, and they run an image built elsewhere |

### Of the graph

| what | class |
| --- | --- |
| pom.xml and build.gradle declare the same application in the same root over the same sources: one module, with both tools in build_tools; its name is Maven's artifactId and Gradle's rootProject.name, which are the same word | two_build_tools_one_module |
| the four routes of PetController are a class prefix (line 48) joined to a method path | route_prefix |
| three forms have method post and no action (owner, pet, visit): they post to the address of their page, so the owner and the pet form each join two routes, by the two routes that render them | form_without_action |
| four links of ownerDetails.html are relative (@{__${owner.id}__/edit} and the like): they resolve against /owners/{ownerId} | relative_link |
| the menu links are arguments of the fragment menuItem, whose only href is th:href="@{__${link}__}" at layout.html:31: the caller is the line of the argument | link_through_fragment |
| a controller returns the name of a view or 'redirect:' and a path, as strings: template and redirected route are joined by Spring's conventions (templates/<name>.html) | view_by_name |
| templates/error.html is rendered by Spring Boot's own error controller: no line of the project maps /error or names the view | framework_route |
| the Actuator endpoints (application.properties:21 exposes them all), /livez and /readyz, the static files under /resources/** and the webjars under /webjars/** are served by Spring Boot: they have no handler in the project and are not in entry_points | framework_route |
| the H2 console at /h2-console that README.md:65 describes is enabled by no file of the project: not in entry_points | not_established |
| save and saveAndFlush are inherited from JpaRepository and findAll of VetRepository is written twice, so the writers of owners, pets and visits are the controller methods that call them, and the pets and visits are written by the cascade of Owner.pets and Pet.visits | inherited_repository_method |
| no line of the project reads a Spring property or an environment variable: Spring Boot binds them by name, so the reads of those keys are empty or are the placeholder that names them | config_read_by_framework |
| SERVICE_BINDING_ROOT is read by nothing in the checkout: the code that reads the bindings would be in the image dsyer/petclinic, which no file of the repository builds | outside_repository |
| docker-compose.yml:13 mounts ./conf.d into the MySQL container; the folder is not in the repository | missing_path |
| the generated SQL of the two derived queries (findByLastNameStartingWith, the pages of findAll) is made by Spring Data at run time | derived_query |
| PetClinicRuntimeHints names the resource mysql-default-conf, which is not in the project | missing_path |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| spring-petclinic | the application has no login | no security dependency in pom.xml or build.gradle, no login route and no user entity; every route is open | no_login |
| spring-petclinic | Web application and its nine screens have no test that drives a browser | the tests call the routes with MockMvc, RestTemplate and TestRestTemplate, and no browser test runner is declared | no_ui_tests |
| spring-petclinic | kubectl wait --for=condition=ready pod -l app=demo-db --timeout=180s and the same for app=petclinic (deploy-and-test-cluster.yml:29 and :30, readiness checks); ./mvnw versions:set -DnewVersion=... (a comment at pom.xml:22, release); docker images \| grep petclinic (README.md:54, a listing); mysql -u root -h localhost --protocol tcp (petclinic_db_setup_mysql.txt:23, a database client) | none of them tests, starts, builds, prepares or debugs the module | other_kind |
| spring-petclinic | the checks and reports of the build have no command of their own: checkstyle, nohttp, spring-javaformat, JaCoCo and the CycloneDX bill of materials run inside the Maven and Gradle builds | pom.xml binds them to phases and build.gradle to tasks; no file writes a command that runs one alone | not_established |
| spring-petclinic | the native image build | pom.xml:253 and build.gradle:6 declare the GraalVM plugins, and no file writes the command that uses them | not_established |
| spring-petclinic | the step that creates the MySQL database and its user with db/mysql/user.sql | petclinic_db_setup_mysql.txt:21 says to execute the script once and gives no command; with docker-compose.yml it is not needed | not_established |
| spring-petclinic | the main method of PetClinicIntegrationTests as a start with a command | README.md:99 recommends it from an IDE; it sets the Docker Compose lifecycle to NONE, and whether it starts where Docker is missing cannot be said without running it, so no command is proposed | not_established |
| spring-petclinic | a Gradle command for the test applications | bootTestRun takes its main class from the build file, which names none, and there are three main methods in src/test | not_established |
| spring-petclinic | what the development container runs (.devcontainer/devcontainer.json) | it declares an image, features (Java 21, Docker, Azure CLI, GitHub CLI) and extensions, and no command | not_established |
| spring-petclinic | the image dsyer/petclinic that k8s/petclinic.yml:33 runs, and the code that reads SERVICE_BINDING_ROOT and the mounted binding | no file of the repository builds or publishes that image, and no dependency of pom.xml or build.gradle reads service bindings | outside_repository |
| spring-petclinic | default password of the MySQL account at src/main/resources/application-mysql.properties:5 | written as the default of MYSQL_PASS | secret_in_source |
| spring-petclinic | default password of the PostgreSQL account at src/main/resources/application-postgres.properties:5 | written as the default of POSTGRES_PASS | secret_in_source |
|  | passwords of the database containers at docker-compose.yml:10 and docker-compose.yml:19 | written in the compose file | secret_in_source |
|  | password of the PostgreSQL account at k8s/db.yml:14 | written in the manifest of the Secret demo-db | secret_in_source |
| spring-petclinic | password of the MySQL account at src/main/resources/db/mysql/user.sql:7 | written in the script that creates the user | secret_in_source |
|  | passwords of the database containers at README.md:73 and README.md:79 | written in the documented docker run commands | secret_in_source |
