# Vaadin CRM (`vaadin-crm`)

Written by `python tests/references/case_pages.py` from the references in `examples/vaadin-crm/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/vaadin/flow-crm-tutorial |
| commit | 801f66514e12a946219b0b9de158166a0f74b307 |
| licence | Unlicense |
| why | Single-module Java Maven + Vaadin Flow full-stack CRM tutorial (Spring Boot 4.1.3, Spring Security, Spring Data JPA on embedded H2, server-driven Vaadin web UI with Charts and PWA offline fallback, Browserless UI unit tests, and TestBench Selenium E2E tests). |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 26 |
| flows | 12 |
| flow steps | 58 |
| modules | 1 |
| entry points | 24 |
| routes joined to callers | 8 |
| external calls | 4 |
| stores | 4 |
| declared commands | 9 |
| proposed commands | 0 |
| environment variables | 5 |
| of which secret | 1 |
| logins | 2 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Vaadin CRM | altro |  |  |  | Full-stack Spring Boot and Vaadin Flow CRM tutorial application with authentication, contact management, company analytics dashboard, PWA offline fallback, embedded H2 persistence, and automated unit/UI/E2E tests. | src, pom.xml, Dockerfile, .github | `[{"at": "src/main/java/com/example/application/Application.java:19", "has": "name = \"Vaadin CRM\""}, {"at": "pom.xml:7", "has": "<artifactId>flowcrmtutorial</artifactId>"}]` |  |  |  |  |  |  |
| Web application | applicazione |  | Vaadin CRM | Browser | Spring Boot and Vaadin Flow full-stack web application serving server-driven views, Spring Security form authentication, CRM business logic, and PWA offline assets. | src/main/java/com/example/application/Application.java, src/main/java/com/example/application/views, src/main/java/com/example/application/security, src/main/java/com/example/application/services, src/main/frontend/index.html, src/main/resources/application.properties, src/main/resources/banner.txt, src/main/resources/META-INF/resources | `[{"at": "src/main/java/com/example/application/Application.java:16", "has": "@SpringBootApplication"}, {"at": "src/main/java/com/example/application/views/MainLayout.java:17", "has": "public class MainLayout extends AppLayout"}]` |  |  |  |  |  |  |
| Application bootstrap | funzionalità |  | Web application |  | Spring Boot entry point and runtime configuration controlling server port binding, Vaadin package scanning, browser auto-launch, PWA shell metadata, and deferred JPA data initialization. | src/main/java/com/example/application/Application.java, src/main/resources/application.properties, src/main/resources/banner.txt | `[{"at": "src/main/java/com/example/application/Application.java:27", "has": "SpringApplication.run(Application.class, args);"}, {"at": "src/main/resources/application.properties:1", "has": "server.port=${PORT:8080}"}]` |  |  |  |  |  |  |
| Application shell | schermata |  | Web application | Browser | Authenticated Vaadin AppLayout shell providing the Vaadin CRM navbar, logout button showing the signed-in username, and navigation drawer links to Contacts and Dashboard. | src/main/java/com/example/application/views/MainLayout.java, src/main/frontend/index.html, src/main/resources/META-INF/resources/styles.css | `[{"at": "src/main/java/com/example/application/views/MainLayout.java:27", "has": "H1 logo = new H1(\"Vaadin CRM\");"}, {"at": "src/main/java/com/example/application/views/MainLayout.java:49", "has": "addToDrawer(new VerticalLayout("}]` |  |  |  |  |  |  |
| Login | schermata |  | Web application | Browser | Anonymous Vaadin Flow login screen hosting a LoginForm posting credentials to /login and showing authentication error feedback on failed attempts. | src/main/java/com/example/application/views/LoginView.java | `[{"at": "src/main/java/com/example/application/views/LoginView.java:13", "has": "@Route(\"login\")"}, {"at": "src/main/java/com/example/application/views/LoginView.java:26", "has": "login.setAction(\"login\");"}]` | GET /login, POST /login |  |  |  |  |  |
| Contacts | schermata |  | Web application | Browser | Primary CRM contacts screen displaying a filterable Vaadin Grid of contacts, a name search toolbar, an Add contact button, and an inline contact editor side panel. | src/main/java/com/example/application/views/list/ListView.java, src/main/java/com/example/application/views/list/ContactForm.java | `[{"at": "src/main/java/com/example/application/views/list/ListView.java:22", "has": "@Route(value = \"\", layout = MainLayout.class)"}, {"at": "src/main/java/com/example/application/views/list/ListView.java:74", "has": "grid.setColumns(\"firstName\", \"lastName\", \"email\");"}]` | GET / |  |  |  |  |  |
| Contact editor | schermata |  | Contacts | Browser | Vaadin FormLayout panel bound with BeanValidationBinder for creating, editing, validating, deleting, or cancelling a Contact record with Company and Status selectors. | src/main/java/com/example/application/views/list/ContactForm.java | `[{"at": "src/main/java/com/example/application/views/list/ContactForm.java:23", "has": "public class ContactForm extends FormLayout"}, {"at": "src/main/java/com/example/application/views/list/ContactForm.java:34", "has": "BeanValidationBinder<>(Contact.class)"}]` |  |  |  |  |  |  |
| Dashboard | schermata |  | Web application | Browser | Analytics screen displaying the total contact count and a Vaadin Charts pie chart showing employee distribution across companies. | src/main/java/com/example/application/views/DashboardView.java | `[{"at": "src/main/java/com/example/application/views/DashboardView.java:17", "has": "@Route(value = \"dashboard\", layout = MainLayout.class)"}, {"at": "src/main/java/com/example/application/views/DashboardView.java:39", "has": "Chart chart = new Chart(ChartType.PIE);"}]` | GET /dashboard |  |  |  |  |  |
| Offline fallback page | schermata |  | Web application | Browser | Static PWA offline page served when the browser loses network connectivity, displaying an offline notice and automatically reloading when the browser comes back online. | src/main/resources/META-INF/resources/offline.html, src/main/resources/META-INF/resources/images/offline.png, src/main/resources/META-INF/resources/icons/icon.png | `[{"at": "src/main/java/com/example/application/Application.java:21", "has": "offlinePath=\"offline.html\""}, {"at": "src/main/resources/META-INF/resources/offline.html:35", "has": "window.addEventListener('online', () => window.location.reload());"}]` | GET /offline.html |  |  |  |  |  |
| Web authentication | autenticazione |  | Web application |  | Spring Security and Vaadin Security filter chain enforcing authenticated access on CRM views, allowing public static assets, authenticating form logins, and providing session logout. | src/main/java/com/example/application/security/SecurityConfig.java, src/main/java/com/example/application/security/SecurityService.java | `[{"at": "src/main/java/com/example/application/security/SecurityConfig.java:28", "has": "http.with(vaadin(), vaadin -> vaadin.loginView(LoginView.class));"}, {"at": "src/main/java/com/example/application/security/SecurityService.java:21", "has": "authenticationContext.logout();"}]` | GET /styles.css, GET /images/*.png, POST /login |  |  |  |  |  |
| In-memory user accounts | entità |  | Web authentication | Web authentication | Seeded Spring Security InMemoryUserDetailsManager holding the demo user (USER) and admin (USER, ADMIN) principals. | src/main/java/com/example/application/security/SecurityConfig.java, store:memory/users | `[{"at": "src/main/java/com/example/application/security/SecurityConfig.java:35", "has": ".username(\"user\")"}, {"at": "src/main/java/com/example/application/security/SecurityConfig.java:45", "has": "return new InMemoryUserDetailsManager(user, admin);"}]` |  |  |  |  |  |  |
| CRM service | funzionalità |  | Web application |  | Spring service and Spring Data JPA repositories handling contact listing, case-insensitive name search, contact counting, contact persistence/deletion, and company/status lookups. | src/main/java/com/example/application/services/CrmService.java, src/main/java/com/example/application/data/ContactRepository.java, src/main/java/com/example/application/data/CompanyRepository.java, src/main/java/com/example/application/data/StatusRepository.java | `[{"at": "src/main/java/com/example/application/services/CrmService.java:14", "has": "public class CrmService"}, {"at": "src/main/java/com/example/application/data/ContactRepository.java:10", "has": "public interface ContactRepository extends JpaRepository<Contact, Long>"}]` |  |  |  |  |  |  |
| CRM database | database |  | Vaadin CRM | H2 | Embedded H2 relational schema generated by Hibernate from JPA entities and populated at startup with 5 statuses, 5 companies, and 50 demo contacts from data.sql. | src/main/java/com/example/application/data/AbstractEntity.java, src/main/java/com/example/application/data/Contact.java, src/main/java/com/example/application/data/Company.java, src/main/java/com/example/application/data/Status.java, src/main/resources/data.sql, src/main/resources/application.properties | `[{"at": "src/main/resources/application.properties:10", "has": "spring.jpa.defer-datasource-initialization = true"}, {"at": "src/main/resources/data.sql:1", "has": "INSERT INTO \"STATUS\" (ID, VERSION, NAME) VALUES"}]` |  |  |  |  |  |  |
| Contact | entità |  | CRM database | CRM database | CRM contact record storing first name, last name, email address, and mandatory references to Company and Status. | src/main/java/com/example/application/data/Contact.java, src/main/java/com/example/application/data/AbstractEntity.java, store:h2/CONTACT | `[{"at": "src/main/java/com/example/application/data/Contact.java:12", "has": "public class Contact extends AbstractEntity"}, {"at": "src/main/resources/data.sql:13", "has": "INSERT INTO \"CONTACT\" (ID, VERSION, EMAIL, FIRST_NAME, LAST_NAME, COMPANY_ID, STATUS_ID) VALUES"}]` |  |  |  |  |  |  |
| Company | entità |  | CRM database | CRM database | Organization record storing company name, its linked contacts, and a Hibernate @Formula employee count used by the Dashboard pie chart. | src/main/java/com/example/application/data/Company.java, src/main/java/com/example/application/data/AbstractEntity.java, store:h2/COMPANY | `[{"at": "src/main/java/com/example/application/data/Company.java:13", "has": "public class Company extends AbstractEntity"}, {"at": "src/main/java/com/example/application/data/Company.java:21", "has": "@Formula(\"(select count(c.id) from Contact c where c.company_id = id)\")"}]` |  |  |  |  |  |  |
| Status | entità |  | CRM database | CRM database | Pipeline status classification assigned to contacts (Imported lead, Not contacted, Contacted, Customer, Closed (lost)). | src/main/java/com/example/application/data/Status.java, src/main/java/com/example/application/data/AbstractEntity.java, store:h2/STATUS | `[{"at": "src/main/java/com/example/application/data/Status.java:6", "has": "public class Status extends AbstractEntity"}, {"at": "src/main/resources/data.sql:1", "has": "INSERT INTO \"STATUS\" (ID, VERSION, NAME) VALUES"}]` |  |  |  |  |  |  |
| Automated test suite | funzionalità |  | Vaadin CRM |  | JUnit Jupiter unit tests, Spring Boot + Vaadin Browserless UI unit tests, and Vaadin TestBench Selenium E2E login tests. | src/test/java/com/example/application/views/list/ContactFormTest.java, src/test/java/com/example/application/views/list/ListViewTest.java, src/test/java/com/example/application/views/list/CrmUIUnitTest.java, src/test/java/com/example/application/it/LoginE2ETest.java, src/test/java/com/example/application/it/elements/LoginViewElement.java, src/test/resources/application.properties | `[{"at": "src/test/java/com/example/application/views/list/CrmUIUnitTest.java:27", "has": "public class CrmUIUnitTest extends SpringBrowserlessTest"}, {"at": "src/test/java/com/example/application/it/LoginE2ETest.java:18", "has": "public class LoginE2ETest extends BrowserTestBase"}]` |  |  |  |  |  |  |
| CI validation workflow | altro |  | Vaadin CRM |  | GitHub Actions pull request workflow setting up Java 21, Maven 3.8.7, Node 24, and the Vaadin Pro license file, then running Maven verify with the it profile and uploading test reports. | .github/workflows/validation.yml | `[{"at": ".github/workflows/validation.yml:1", "has": "name: Validation"}, {"at": ".github/workflows/validation.yml:41", "has": "mvn -B -ntp verify -Pit"}]` |  |  |  |  |  |  |
| Container image definition | altro |  | Vaadin CRM |  | Docker image specification copying the built Spring Boot JAR onto eclipse-temurin:17-jre, exposing port 8080, and starting java -jar /app.jar. | Dockerfile | `[{"at": "Dockerfile:1", "has": "FROM eclipse-temurin:17-jre"}, {"at": "Dockerfile:4", "has": "ENTRYPOINT [\"java\", \"-jar\", \"/app.jar\"]"}]` |  |  |  |  |  |  |
| CRM user | attore | external |  |  | Signed-in CRM user (USER or ADMIN role) who authenticates, manages contacts, inspects the dashboard, and logs out. |  | `[{"at": "src/main/java/com/example/application/security/SecurityConfig.java:38", "has": ".roles(\"USER\")"}, {"at": "src/main/java/com/example/application/views/MainLayout.java:33", "has": "Button logout = new Button(\"Log out \" + u"}]` |  | src/main/java/com/example/application/security/SecurityConfig.java:35, src/main/java/com/example/application/views/LoginView.java:29 |  |  |  |  |
| Developer | attore | external |  |  | Developer opening pull requests, running local Maven builds/starts, or packaging the Docker image. |  | `[{"at": ".github/workflows/validation.yml:4", "has": "pull_request:"}, {"at": "README.md:8", "has": "using `mvn` or by running the `Application` class"}]` |  | .github/workflows/validation.yml:4, README.md:8 |  |  |  |  |
| Browser | dispositivo | external |  |  | Desktop or mobile web browser rendering the Vaadin Flow UI and supporting installable PWA offline mode. |  | `[{"at": "src/main/java/com/example/application/Application.java:18", "has": "@PWA("}, {"at": "src/main/resources/application.properties:6", "has": "vaadin.launch-browser=true"}]` |  | src/main/java/com/example/application/Application.java:18, src/main/frontend/index.html:1, src/main/resources/application.properties:6 |  |  |  |  |
| H2 | database | external |  |  | Embedded H2 relational database engine hosting the CONTACT, COMPANY, and STATUS tables in JVM memory. |  | `[{"at": "pom.xml:102", "has": "<artifactId>h2</artifactId>"}, {"at": "src/test/resources/application.properties:1", "has": "spring.jpa.hibernate.ddl-auto=create-drop"}]` |  | pom.xml:102, src/main/resources/application.properties:10, src/main/resources/data.sql:1 | h2 | provider | embedded relational SQL database | in-process JDBC via Spring Data JPA and Hibernate |
| Github Actions | servizio o API | external |  |  | GitHub Actions hosted runner executing the Validation workflow, publishing Failsafe JUnit XML results, and uploading failure screenshots. |  | `[{"at": ".github/workflows/validation.yml:19", "has": "runs-on: ubuntu-latest"}, {"at": ".github/workflows/validation.yml:44", "has": "uses: EnricoMi/publish-unit-test-result-action@v2"}]` |  | .github/workflows/validation.yml:1, .github/workflows/validation.yml:19 | github.actions | provider | continuous integration runner for pull request validation | GitHub Actions workflow triggered on pull_request events |
| Selenium | servizio o API | external |  |  | Selenium WebDriver engine controlled by Vaadin TestBench to open the running CRM app and submit the login form in a headless browser. |  | `[{"at": "src/test/java/com/example/application/it/elements/LoginViewElement.java:7", "has": "import org.openqa.selenium.By;"}, {"at": "src/test/java/com/example/application/it/LoginE2ETest.java:30", "has": "getDriver().get(\"http://\""}]` |  | src/test/java/com/example/application/it/elements/LoginViewElement.java:7, src/test/java/com/example/application/it/LoginE2ETest.java:30 | selenium | provider | headless browser automation driver for Vaadin TestBench E2E tests | WebDriver API called from TestBench BrowserTestBase and LoginViewElement |
| Vaadin Pro license file | filesystem | external |  |  | Local user-home license file (~/.vaadin/proKey) written in CI from the TB_LICENSE secret and read by Vaadin TestBench during E2E runs. |  | `[{"at": ".github/workflows/validation.yml:38", "has": "mkdir -p ~/.vaadin/"}, {"at": ".github/workflows/validation.yml:39", "has": "> ~/.vaadin/proKey"}]` |  | .github/workflows/validation.yml:39 |  |  |  |  |

## 4. Flows

### Credential sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | CRM user, Login, Web authentication, In-memory user accounts, Application shell |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Login | Vaadin LoginForm submission to POST /login |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Application shell | Authenticated CRM workspace rendered with username in logout button |
| shown value | Login | Error message shown on LoginForm when ?error is present |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CRM user | Login | username and password submitted in LoginForm | attiva | src/main/java/com/example/application/views/LoginView.java:26 | login.setAction("login"); |
| 2 | Login | Web authentication | POST /login form credentials | chiama | src/main/java/com/example/application/security/SecurityConfig.java:28 | vaadin.loginView(LoginView.class) |
| 3 | In-memory user accounts | Web authentication | matching UserDetails principal and bcrypt hash | legge | src/main/java/com/example/application/security/SecurityConfig.java:45 | new InMemoryUserDetailsManager(user, admin) |
| 4 | Web authentication | Application shell | authenticated session redirecting to protected MainLayout | attiva | src/main/java/com/example/application/views/MainLayout.java:16 | @PermitAll |
| 5 | Web authentication | Login | error query parameter triggering LoginForm error state on failure | chiama | src/main/java/com/example/application/views/LoginView.java:41 | login.setError(true); |

### Unauthenticated route redirection

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | CRM user, Contacts, Web authentication, Login |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Contacts | GET / (or GET /dashboard) without an active session |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Login | Browser redirected to /login screen |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CRM user | Contacts | anonymous request to protected route / | attiva | src/main/java/com/example/application/views/list/ListView.java:21 | @PermitAll |
| 2 | Contacts | Web authentication | route security check via VaadinSecurityConfigurer | chiama | src/main/java/com/example/application/security/SecurityConfig.java:28 | http.with(vaadin(), vaadin -> vaadin.loginView(LoginView.class)); |
| 3 | Web authentication | Login | redirect to /login for unauthenticated visitor | attiva | src/main/java/com/example/application/views/LoginView.java:15 | @AnonymousAllowed |

### User sign-out

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | CRM user, Application shell, Web authentication, Login |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Application shell | Log out button in MainLayout header |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Login | Session terminated and browser returned to /login |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CRM user | Application shell | click on Log out button in navbar | attiva | src/main/java/com/example/application/views/MainLayout.java:33 | e -> securityService.logout() |
| 2 | Application shell | Web authentication | logout invocation via SecurityService and AuthenticationContext | chiama | src/main/java/com/example/application/security/SecurityService.java:21 | authenticationContext.logout(); |
| 3 | Web authentication | Login | session cleared and redirected to login view | attiva | src/main/java/com/example/application/security/SecurityConfig.java:28 | vaadin.loginView(LoginView.class) |

### Contact listing and name filtering

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | CRM user, Contacts, CRM service, Contact, Company, Status |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Contacts | GET / loading ListView |
| controllo dell'interfaccia | Contacts | Filter by name text field value change |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Contacts | Contact grid populated with matching contacts, statuses, and companies |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CRM user | Contacts | page load or lazy text filter input | attiva | src/main/java/com/example/application/views/list/ListView.java:87 | filterText.addValueChangeListener(e -> updateList()); |
| 2 | Contacts | CRM service | contact filter query plus company and status option requests | chiama | src/main/java/com/example/application/views/list/ListView.java:120 | service.findAllContacts(filterText.getValue()) |
| 3 | Contact | CRM service | matching Contact entities from findAll or JPQL search | legge | src/main/java/com/example/application/data/ContactRepository.java:15 | List<Contact> search(@Param("searchTerm") String searchTerm); |
| 4 | Company | CRM service | all Company entities for grid display and form combo box | legge | src/main/java/com/example/application/services/CrmService.java:53 | return companyRepository.findAll(); |
| 5 | Status | CRM service | all Status entities for grid display and form combo box | legge | src/main/java/com/example/application/services/CrmService.java:57 | return statusRepository.findAll(); |
| 6 | CRM service | Contacts | filtered list of Contact records for Grid rendering | trasferisce | src/main/java/com/example/application/views/list/ListView.java:120 | grid.setItems(service.findAllContacts(filterText.getValue())); |

### Contact creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | CRM user, Contacts, Contact editor, CRM service, Contact |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Contacts | Add contact button in ListView toolbar |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Contact | New Contact row persisted in H2 |
| shown value | Contacts | Grid refreshed with new contact and editor hidden |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CRM user | Contacts | click on Add contact button | attiva | src/main/java/com/example/application/views/list/ListView.java:90 | addContactButton.addClickListener(click -> addContact()); |
| 2 | Contacts | Contact editor | new empty Contact instance bound to editor form | chiama | src/main/java/com/example/application/views/list/ListView.java:115 | editContact(new Contact()); |
| 3 | CRM user | Contact editor | contact fields and click on Save button | attiva | src/main/java/com/example/application/views/list/ContactForm.java:61 | save.addClickListener(event -> validateAndSave()); |
| 4 | Contact editor | Contacts | validated SaveEvent carrying the new Contact bean | chiama | src/main/java/com/example/application/views/list/ContactForm.java:71 | fireEvent(new SaveEvent(this, binder.getBean())); |
| 5 | Contacts | CRM service | new Contact entity to persist | chiama | src/main/java/com/example/application/views/list/ListView.java:60 | service.saveContact(event.getContact()); |
| 6 | CRM service | Contact | INSERT into CONTACT table via ContactRepository.save | scrive | src/main/java/com/example/application/services/CrmService.java:49 | contactRepository.save(contact); |
| 7 | Contact | CRM service | updated contact list read after insert | legge | src/main/java/com/example/application/services/CrmService.java:30 | return contactRepository.findAll(); |
| 8 | CRM service | Contacts | refreshed contacts rendered and editor closed | trasferisce | src/main/java/com/example/application/views/list/ListView.java:61 | updateList(); |

### Contact editing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | CRM user, Contacts, Contact editor, CRM service, Contact |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Contacts | Row selection in ListView grid |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Contact | Existing Contact row updated in H2 |
| shown value | Contacts | Grid refreshed with edited values and editor hidden |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CRM user | Contacts | single-row selection in contact grid | attiva | src/main/java/com/example/application/views/list/ListView.java:79 | grid.asSingleSelect().addValueChangeListener |
| 2 | Contacts | Contact editor | selected Contact entity populated in form fields | chiama | src/main/java/com/example/application/views/list/ListView.java:101 | form.setContact(contact); |
| 3 | CRM user | Contact editor | edited field values and Save click | attiva | src/main/java/com/example/application/views/list/ContactForm.java:61 | save.addClickListener(event -> validateAndSave()); |
| 4 | Contact editor | Contacts | validated SaveEvent dispatched to ListView | chiama | src/main/java/com/example/application/views/list/ListView.java:54 | form.addSaveListener(this::saveContact); |
| 5 | Contacts | CRM service | updated Contact entity | chiama | src/main/java/com/example/application/views/list/ListView.java:60 | service.saveContact(event.getContact()); |
| 6 | CRM service | Contact | UPDATE on CONTACT table via ContactRepository.save | scrive | src/main/java/com/example/application/services/CrmService.java:49 | contactRepository.save(contact); |

### Contact deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | CRM user, Contact editor, Contacts, CRM service, Contact |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Contact editor | Delete button in ContactForm |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Contact | Contact row deleted from H2 |
| shown value | Contacts | Grid refreshed and editor closed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CRM user | Contact editor | click on Delete button for the open contact | attiva | src/main/java/com/example/application/views/list/ContactForm.java:62 | delete.addClickListener(event -> fireEvent(new DeleteEvent(this, binder.getBean()))); |
| 2 | Contact editor | Contacts | DeleteEvent carrying the bound Contact | chiama | src/main/java/com/example/application/views/list/ListView.java:55 | form.addDeleteListener(this::deleteContact); |
| 3 | Contacts | CRM service | Contact entity to delete | chiama | src/main/java/com/example/application/views/list/ListView.java:66 | service.deleteContact(event.getContact()); |
| 4 | CRM service | Contact | DELETE from CONTACT table via ContactRepository.delete | scrive | src/main/java/com/example/application/services/CrmService.java:41 | contactRepository.delete(contact); |
| 5 | Contact | CRM service | remaining Contact rows queried after deletion | legge | src/main/java/com/example/application/services/CrmService.java:30 | return contactRepository.findAll(); |
| 6 | CRM service | Contacts | updated contact list without the deleted row | trasferisce | src/main/java/com/example/application/views/list/ListView.java:67 | updateList(); |

### Dashboard analytics display

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | CRM user, Application shell, Dashboard, CRM service, Contact, Company |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Application shell | Dashboard RouterLink in MainLayout drawer |
| rotta | Dashboard | GET /dashboard |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Dashboard | Contact total span and company employee pie chart displayed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | CRM user | Application shell | click on Dashboard link in navigation drawer | attiva | src/main/java/com/example/application/views/MainLayout.java:51 | new RouterLink("Dashboard", DashboardView.class) |
| 2 | Application shell | Dashboard | navigation to /dashboard inside MainLayout | attiva | src/main/java/com/example/application/views/DashboardView.java:17 | @Route(value = "dashboard", layout = MainLayout.class) |
| 3 | Dashboard | CRM service | requests for total contact count and company list | chiama | src/main/java/com/example/application/views/DashboardView.java:31 | service.countContacts() |
| 4 | Contact | CRM service | total Contact row count | legge | src/main/java/com/example/application/services/CrmService.java:37 | return contactRepository.count(); |
| 5 | Company | CRM service | companies with Hibernate @Formula employeeCount subquery | legge | src/main/java/com/example/application/data/Company.java:21 | @Formula("(select count(c.id) from Contact c where c.company_id = id)") |
| 6 | CRM service | Dashboard | contact total and company DataSeriesItem values for pie chart | trasferisce | src/main/java/com/example/application/views/DashboardView.java:43 | new DataSeriesItem(company.getName(), company.getEmployeeCount()) |

### Startup and demo data seeding

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Application bootstrap, Web application, CRM database, H2, In-memory user accounts |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Application bootstrap | Application.main starting Spring Boot |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | H2 | Embedded H2 populated with 5 statuses, 5 companies, and 50 contacts |
| state change | In-memory user accounts | Demo user and admin accounts available for form login |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Application bootstrap | Web application | Spring Boot context and Vaadin Flow servlet initialization on ${PORT:8080} | attiva | src/main/java/com/example/application/Application.java:27 | SpringApplication.run(Application.class, args); |
| 2 | Application bootstrap | CRM database | deferred datasource initialization after Hibernate DDL creation | scrive | src/main/resources/application.properties:10 | spring.jpa.defer-datasource-initialization = true |
| 3 | CRM database | H2 | SQL seed inserts for STATUS, COMPANY, and CONTACT tables | scrive | src/main/resources/data.sql:1 | INSERT INTO "STATUS" (ID, VERSION, NAME) VALUES |
| 4 | Application bootstrap | In-memory user accounts | registration of seeded user and admin principals | scrive | src/main/java/com/example/application/security/SecurityConfig.java:45 | return new InMemoryUserDetailsManager(user, admin); |

### PWA offline fallback and online reload

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Browser, Offline fallback page |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento hardware | Browser | Network connectivity lost and later restored in PWA browser |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Offline fallback page | Offline page and image displayed while disconnected, then app reloaded once online |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | Offline fallback page | offline navigation intercepted by Vaadin @PWA service worker | attiva | src/main/java/com/example/application/Application.java:21 | offlinePath="offline.html" |
| 2 | Offline fallback page | Browser | window.location.reload() triggered when browser fires online event | chiama | src/main/resources/META-INF/resources/offline.html:35 | window.addEventListener('online', () => window.location.reload()); |

### Pull request CI verification and E2E testing

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, CI validation workflow, Vaadin Pro license file, Automated test suite, Selenium, Login |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | pull_request event on the repository |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external message | Github Actions | Failsafe test results published and failure screenshots uploaded as workflow artifacts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | pull_request opened, synchronize, or reopened event | attiva | .github/workflows/validation.yml:4 | pull_request: |
| 2 | Github Actions | CI validation workflow | Validation job on ubuntu-latest with Java 21, Maven 3.8.7, and Node 24 | attiva | .github/workflows/validation.yml:19 | runs-on: ubuntu-latest |
| 3 | CI validation workflow | Vaadin Pro license file | JSON username and proKey written to ~/.vaadin/proKey from TB_LICENSE secret | scrive | .github/workflows/validation.yml:39 | > ~/.vaadin/proKey |
| 4 | CI validation workflow | Automated test suite | mvn -B -ntp verify -Pit with headless TestBench flags | chiama | .github/workflows/validation.yml:41 | mvn -B -ntp verify -Pit |
| 5 | Vaadin Pro license file | Automated test suite | Vaadin Pro license validation for TestBench execution | legge | .github/workflows/validation.yml:39 | ~/.vaadin/proKey |
| 6 | Automated test suite | Selenium | headless WebDriver navigation to local Spring Boot server | chiama | src/test/java/com/example/application/it/LoginE2ETest.java:30 | getDriver().get("http://" |
| 7 | Selenium | Login | automated form login submission via LoginViewElement | attiva | src/test/java/com/example/application/it/elements/LoginViewElement.java:20 | form.getSubmitButton().click(); |

### Container image packaging and launch

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Container image definition, Application bootstrap |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Container image definition | Docker build and container run of /app.jar |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Application bootstrap | Spring Boot Vaadin CRM server listening on container port 8080 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Container image definition | packaged target/*.jar copied into eclipse-temurin:17-jre image | attiva | Dockerfile:2 | COPY target/*.jar app.jar |
| 2 | Container image definition | Application bootstrap | ENTRYPOINT java -jar /app.jar launching Spring Boot on exposed port 8080 | attiva | Dockerfile:4 | ENTRYPOINT ["java", "-jar", "/app.jar"] |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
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

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| com.example.application:flowcrmtutorial | module | app | web | yes | . | maven | pom.xml |  | java, html, css, sql, xml, yaml, properties, dockerfile, shell, batchfile, markdown | `[{"tool": "java", "version": "21", "declared_in": "pom.xml:13"}, {"tool": "java", "version": "21", "declared_in": ".github/workflows/validation.yml:12"}, {"tool": "java", "version": "17", "declared_in": "Dockerfile:1"}, {"tool": "maven", "version": "3.8.1", "declared_in": ".mvn/wrapper/maven-wrapper.properties:1"}, {"tool": "maven", "version": "3.8.7", "declared_in": ".github/workflows/validation.yml:14"}, {"tool": "node", "version": "24", "declared_in": ".github/workflows/validation.yml:13"}]` | java, maven, spring-boot, spring-security, spring-data-jpa, hibernate, jakarta-persistence, jakarta-validation, h2, vaadin-flow, vaadin-charts, vaadin-lumo, vaadin-aura, vaadin-pwa, line-awesome, junit-jupiter, vaadin-testbench, vaadin-browserless-test, selenium, spring-security-test, docker, github.actions | `{"command": "mvn spring-boot:run", "declared_in": "pom.xml:152", "port": 8080}` | `{"command": "mvn -B -ntp verify -Pit -Dcom.vaadin.testbench.Parameters.maxAttempts=2 -Dcom.vaadin.testbench.Parameters.headless=true -Dheadless=true", "declared_in": ".github/workflows/validation.yml:41", "runner": "maven-failsafe", "source": "ci"}` | Spring Boot and Vaadin Flow CRM web app of the Vaadin tutorial, listing and editing contacts behind a login, with a dashboard of charts. |

## 7. Edges between modules

None.

## 8. External services and projects

| type | declared_in | registry | used_by |
| --- | --- | --- | --- |
| database | pom.xml:102, src/main/resources/application.properties:10, src/main/resources/data.sql:1 | h2 | src/main/java/com/example/application/data/ContactRepository.java::ContactRepository, src/main/java/com/example/application/data/CompanyRepository.java::CompanyRepository, src/main/java/com/example/application/data/StatusRepository.java::StatusRepository, src/main/java/com/example/application/services/CrmService.java::CrmService |
| servizio o API | pom.xml:131, src/test/java/com/example/application/it/elements/LoginViewElement.java:7 | selenium | src/test/java/com/example/application/it/LoginE2ETest.java::LoginE2ETest, src/test/java/com/example/application/it/elements/LoginViewElement.java::LoginViewElement |
| servizio o API | .github/workflows/validation.yml:1 | github.actions | .github/workflows/validation.yml |

## 9. Entry points

### route

| module | method | path | literal | handler | at | auth | static |
| --- | --- | --- | --- | --- | --- | --- | --- |
| com.example.application:flowcrmtutorial | GET | / | @Route(value = "" | src/main/java/com/example/application/views/list/ListView.java::ListView | src/main/java/com/example/application/views/list/ListView.java:22 | @PermitAll |  |
| com.example.application:flowcrmtutorial | GET | /dashboard | dashboard | src/main/java/com/example/application/views/DashboardView.java::DashboardView | src/main/java/com/example/application/views/DashboardView.java:17 | @PermitAll |  |
| com.example.application:flowcrmtutorial | GET | /login | login | src/main/java/com/example/application/views/LoginView.java::LoginView | src/main/java/com/example/application/views/LoginView.java:13 | @AnonymousAllowed |  |
| com.example.application:flowcrmtutorial | POST | /login | login | src/main/java/com/example/application/security/SecurityConfig.java::SecurityConfig.vaadinSecurityFilterChain | src/main/java/com/example/application/views/LoginView.java:26 | @AnonymousAllowed |  |
| com.example.application:flowcrmtutorial | GET | /offline.html | offline.html |  | src/main/java/com/example/application/Application.java:21 | public | src/main/resources/META-INF/resources/offline.html |
| com.example.application:flowcrmtutorial | GET | /styles.css |  |  | src/main/java/com/example/application/security/SecurityConfig.java:25 | permitAll | src/main/resources/META-INF/resources/styles.css |
| com.example.application:flowcrmtutorial | GET | /images/*.png |  |  | src/main/java/com/example/application/security/SecurityConfig.java:26 | permitAll | src/main/resources/META-INF/resources/images/offline.png |

### page

| module | rendered_by | title | route | at | template |
| --- | --- | --- | --- | --- | --- |
| com.example.application:flowcrmtutorial | src/main/java/com/example/application/views/list/ListView.java::ListView | Contacts \| Vaadin CRM | / | src/main/java/com/example/application/views/list/ListView.java:23 |  |
| com.example.application:flowcrmtutorial | src/main/java/com/example/application/views/DashboardView.java::DashboardView | Dashboard \| Vaadin CRM | /dashboard | src/main/java/com/example/application/views/DashboardView.java:18 |  |
| com.example.application:flowcrmtutorial | src/main/java/com/example/application/views/LoginView.java::LoginView | Login \| Vaadin CRM | /login | src/main/java/com/example/application/views/LoginView.java:14 |  |
| com.example.application:flowcrmtutorial |  | Offline \| Vaadin CRM | /offline.html | src/main/resources/META-INF/resources/offline.html:7 | src/main/resources/META-INF/resources/offline.html |
| com.example.application:flowcrmtutorial |  |  | / | src/main/frontend/index.html:21 | src/main/frontend/index.html |

### main

| module | symbol | at |
| --- | --- | --- |
| com.example.application:flowcrmtutorial | src/main/java/com/example/application/Application.java::Application.main | src/main/java/com/example/application/Application.java:26 |

### event

| name | module | handler | at |
| --- | --- | --- | --- |
| ContactForm.SaveEvent | com.example.application:flowcrmtutorial | src/main/java/com/example/application/views/list/ListView.java::ListView.saveContact | src/main/java/com/example/application/views/list/ContactForm.java:71 |
| ContactForm.DeleteEvent | com.example.application:flowcrmtutorial | src/main/java/com/example/application/views/list/ListView.java::ListView.deleteContact | src/main/java/com/example/application/views/list/ContactForm.java:62 |
| ContactForm.CloseEvent | com.example.application:flowcrmtutorial | src/main/java/com/example/application/views/list/ListView.java::ListView.closeEditor | src/main/java/com/example/application/views/list/ContactForm.java:63 |
| ListView.filterText ValueChangeEvent | com.example.application:flowcrmtutorial | src/main/java/com/example/application/views/list/ListView.java::ListView.updateList | src/main/java/com/example/application/views/list/ListView.java:87 |
| ListView.addContactButton ClickEvent | com.example.application:flowcrmtutorial | src/main/java/com/example/application/views/list/ListView.java::ListView.addContact | src/main/java/com/example/application/views/list/ListView.java:90 |
| MainLayout.logout ClickEvent | com.example.application:flowcrmtutorial | src/main/java/com/example/application/security/SecurityService.java::SecurityService.logout | src/main/java/com/example/application/views/MainLayout.java:33 |
| window online | com.example.application:flowcrmtutorial |  | src/main/resources/META-INF/resources/offline.html:35 |

### test

| module | symbol | runner | at |
| --- | --- | --- | --- |
| com.example.application:flowcrmtutorial | src/test/java/com/example/application/views/list/ContactFormTest.java::ContactFormTest | junit-jupiter | src/test/java/com/example/application/views/list/ContactFormTest.java:14 |
| com.example.application:flowcrmtutorial | src/test/java/com/example/application/views/list/ListViewTest.java::ListViewTest | junit-jupiter | src/test/java/com/example/application/views/list/ListViewTest.java:15 |
| com.example.application:flowcrmtutorial | src/test/java/com/example/application/views/list/CrmUIUnitTest.java::CrmUIUnitTest | junit-jupiter | src/test/java/com/example/application/views/list/CrmUIUnitTest.java:27 |
| com.example.application:flowcrmtutorial | src/test/java/com/example/application/it/LoginE2ETest.java::LoginE2ETest | maven-failsafe | src/test/java/com/example/application/it/LoginE2ETest.java:18 |

## 10. Routes and their callers

| module | method | path | caller | handler | static |
| --- | --- | --- | --- | --- | --- |
| com.example.application:flowcrmtutorial | GET | / | src/main/java/com/example/application/views/MainLayout.java:50 | src/main/java/com/example/application/views/list/ListView.java::ListView |  |
| com.example.application:flowcrmtutorial | GET | /dashboard | src/main/java/com/example/application/views/MainLayout.java:51 | src/main/java/com/example/application/views/DashboardView.java::DashboardView |  |
| com.example.application:flowcrmtutorial | POST | /login | src/main/java/com/example/application/views/LoginView.java:26 | src/main/java/com/example/application/security/SecurityConfig.java::SecurityConfig.vaadinSecurityFilterChain |  |
| com.example.application:flowcrmtutorial | GET | /login | src/main/java/com/example/application/security/SecurityConfig.java:28 | src/main/java/com/example/application/views/LoginView.java::LoginView |  |
| com.example.application:flowcrmtutorial | GET | /styles.css | src/main/java/com/example/application/Application.java:17 |  | src/main/resources/META-INF/resources/styles.css |
| com.example.application:flowcrmtutorial | GET | /offline.html | src/main/java/com/example/application/Application.java:21 |  | src/main/resources/META-INF/resources/offline.html |
| com.example.application:flowcrmtutorial | GET | /images/*.png | src/main/resources/META-INF/resources/offline.html:30 |  | src/main/resources/META-INF/resources/images/offline.png |
| com.example.application:flowcrmtutorial | GET | / | src/test/java/com/example/application/it/LoginE2ETest.java:30 | src/main/java/com/example/application/views/list/ListView.java::ListView |  |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| h2 | Spring Data JPA queries and mutations on CONTACT, COMPANY, and STATUS tables in embedded H2 | src/main/java/com/example/application/services/CrmService.java:30 |
| h2 | Deferred SQL startup seeding of demo STATUS, COMPANY, and CONTACT rows | src/main/resources/data.sql:1 |
| selenium | TestBench WebDriver navigation and login form assertions in headless browser | src/test/java/com/example/application/it/LoginE2ETest.java:30 |
| github.actions | Pull request CI verification running Surefire and Failsafe TestBench suites | .github/workflows/validation.yml:41 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| h2/CONTACT | H2 SQL table (JPA @Entity) | src/main/java/com/example/application/data/Contact.java:12, src/main/resources/data.sql:13 | entità | src/main/java/com/example/application/services/CrmService.java::CrmService.saveContact, src/main/java/com/example/application/services/CrmService.java::CrmService.deleteContact, src/main/resources/data.sql | src/main/java/com/example/application/services/CrmService.java::CrmService.findAllContacts, src/main/java/com/example/application/services/CrmService.java::CrmService.countContacts, src/main/java/com/example/application/data/ContactRepository.java::ContactRepository.search, src/main/java/com/example/application/data/Company.java:21 |
| h2/COMPANY | H2 SQL table (JPA @Entity) | src/main/java/com/example/application/data/Company.java:13, src/main/resources/data.sql:7 | entità | src/main/resources/data.sql | src/main/java/com/example/application/services/CrmService.java::CrmService.findAllCompanies |
| h2/STATUS | H2 SQL table (JPA @Entity) | src/main/java/com/example/application/data/Status.java:6, src/main/resources/data.sql:1 | entità | src/main/resources/data.sql | src/main/java/com/example/application/services/CrmService.java::CrmService.findAllStatuses |
| memory/users | Spring Security InMemoryUserDetailsManager | src/main/java/com/example/application/security/SecurityConfig.java:33 | entità | src/main/java/com/example/application/security/SecurityConfig.java::SecurityConfig.users | src/main/java/com/example/application/security/SecurityConfig.java::SecurityConfig.vaadinSecurityFilterChain, src/main/java/com/example/application/security/SecurityService.java::SecurityService.getAuthenticatedUser |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| src/main/resources/application.properties:1 | PORT | src/main/resources/application.properties:1 |
| .github/workflows/validation.yml:37 | TB_LICENSE | .github/workflows/validation.yml:39 |
| .github/workflows/validation.yml:12 | JAVA_VERSION | .github/workflows/validation.yml:26 |
| .github/workflows/validation.yml:13 | NODE_VERSION | .github/workflows/validation.yml:34 |
| .github/workflows/validation.yml:14 | MAVEN_VERSION | .github/workflows/validation.yml:31 |
| src/main/resources/application.properties:6, src/test/java/com/example/application/it/LoginE2ETest.java:25, src/test/java/com/example/application/views/list/ListViewTest.java:19 | vaadin.launch-browser | src/main/resources/application.properties:6 |
| src/main/resources/application.properties:9 | vaadin.whitelisted-packages | src/main/resources/application.properties:9 |
| src/main/resources/application.properties:10, src/test/resources/application.properties:2 | spring.jpa.defer-datasource-initialization | src/main/resources/application.properties:10, src/test/resources/application.properties:2 |
| src/test/resources/application.properties:1 | spring.jpa.hibernate.ddl-auto | src/test/resources/application.properties:1 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | shell | needs | in_daodan | surface | runner | scope | configured_in | port | port_in | before | note | evidence | also_in | whole_system |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| prepares | com.example.application:flowcrmtutorial |  | . | sh, -c, TB_LICENSE=${{secrets.TB_LICENSE}} && mkdir -p ~/.vaadin/ && echo '{"username":"'`echo $TB_LICENSE \| cut -d / -f1`'","proKey":"'`echo $TB_LICENSE \| cut -d / -f2`'"}' > ~/.vaadin/proKey | ci | dichiarato | .github/workflows/validation.yml:38 | mkdir -p ~/.vaadin/ | Creates ~/.vaadin/proKey from the TB_LICENSE CI secret so Vaadin TestBench can run headless E2E tests. | yes | `{"env": [{"name": "TB_LICENSE", "at": ".github/workflows/validation.yml:37"}]}` | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | com.example.application:flowcrmtutorial | Web application | . | mvn, -B, -ntp, verify, -Pit, -Dcom.vaadin.testbench.Parameters.maxAttempts=2, -Dcom.vaadin.testbench.Parameters.headless=true, -Dheadless=true | ci | dichiarato | .github/workflows/validation.yml:41 | mvn -B -ntp verify -Pit | Runs the full CI Maven verification: Surefire unit and Browserless UI tests, Spring Boot server startup, and headless TestBench E2E browser tests. |  | `{"env": [{"name": "TB_LICENSE", "at": ".github/workflows/validation.yml:37"}, {"name": "JAVA_VERSION", "at": ".github/workflows/validation.yml:26"}, {"name": "MAVEN_VERSION", "at": ".github/workflows/validation.yml:31"}, {"name": "NODE_VERSION", "at": ".github/workflows/validation.yml:34"}], "tools": [{"name": "java", "at": ".github/workflows/validation.yml:24"}, {"name": "maven", "at": ".github/workflows/validation.yml:29"}, {"name": "node", "at": ".github/workflows/validation.yml:32"}]}` | not measured | web | maven-failsafe | ui | pom.xml:193 | 8080 | src/main/resources/application.properties:1 | `[{"root": ".", "argv": ["sh", "-c", "TB_LICENSE=${{secrets.TB_LICENSE}} && mkdir -p ~/.vaadin/ && echo '{\"username\":\"'`echo $TB_LICENSE \| cut -d / -f1`'\",\"proKey\":\"'`echo $TB_LICENSE \| cut -d / -f2`'\"}' > ~/.vaadin/proKey"], "declared_in": ".github/workflows/validation.yml:38"}]` | The it profile starts Spring Boot on ${PORT:8080} via spring-boot-maven-plugin before Failsafe; LoginE2ETest also binds SpringBootTest.WebEnvironment.RANDOM_PORT. |  |  |  |
| tests | com.example.application:flowcrmtutorial | Web application | . | mvn, verify, -Pit | project | dichiarato | pom.xml:193 | <id>it</id> | Runs Maven verification with the it profile, executing Surefire tests plus Failsafe TestBench E2E browser tests under src/test/java/com/example/application/it/. |  | `{"tools": [{"name": "java", "at": "pom.xml:13"}, {"name": "maven", "at": "pom.xml:193"}]}` | not measured | web | maven-failsafe | ui | pom.xml:220 | 8080 | src/main/resources/application.properties:1 |  | Requires a Vaadin TestBench Pro license (~/.vaadin/proKey) and a local browser/WebDriver; pass -Dheadless=true -Dcom.vaadin.testbench.Parameters.headless=true for headless runs. |  |  |  |
| tests | com.example.application:flowcrmtutorial |  | . | ./mvnw, test | convention | dichiarato | pom.xml:156 | <artifactId>maven-surefire-plugin</artifactId> | Runs JUnit Jupiter unit and Spring Boot Browserless UI unit tests (ContactFormTest, ListViewTest, CrmUIUnitTest), excluding **/it/**. |  | `{"tools": [{"name": "java", "at": "pom.xml:13"}, {"name": "maven", "at": "pom.xml:156"}]}` | not measured |  | junit-jupiter | unit |  |  |  |  |  | src/test/java/com/example/application/views/list/ContactFormTest.java:50 |  |  |
| starts | com.example.application:flowcrmtutorial | Web application | . | mvn, spring-boot:run | project | dichiarato | pom.xml:152 | <defaultGoal>spring-boot:run</defaultGoal> | Starts the Spring Boot and Vaadin Flow web application in development mode on port 8080 (or $PORT) with embedded H2 seeded from data.sql. |  | `{"tools": [{"name": "java", "at": "pom.xml:13"}, {"name": "maven", "at": "pom.xml:152"}]}` | not measured | web |  |  |  | 8080 | src/main/resources/application.properties:1 |  | pom.xml sets defaultGoal to spring-boot:run so plain `mvn` invokes the same goal; application.properties sets vaadin.launch-browser=true and spring-boot-maven-plugin opens JDWP on port 5895. |  | README.md:8 |  |
| starts |  | Web application | . | java, -jar, /app.jar | project | dichiarato | Dockerfile:4 | ENTRYPOINT ["java", "-jar", "/app.jar"] | Starts the packaged Vaadin CRM fat JAR with its embedded H2 database as the whole-system container entrypoint on port 8080. |  | `{"tools": [{"name": "java", "at": "Dockerfile:1"}]}` | not measured | web |  |  |  | 8080 | Dockerfile:3 | `[{"root": ".", "argv": ["mvn", "package"], "declared_in": "pom.xml:181"}]` | Declared in Dockerfile (folder '.'); no WORKDIR set (image defaults to /), copies target/*.jar to /app.jar in eclipse-temurin:17-jre (note version mismatch with pom.xml Java 21). |  |  | yes |
| builds | com.example.application:flowcrmtutorial |  | . | ./mvnw, package | convention | dichiarato | pom.xml:10 | <packaging>jar</packaging> | Compiles Java sources, runs Surefire unit tests, invokes vaadin-maven-plugin build-frontend, and packages target/*.jar. |  | `{"tools": [{"name": "java", "at": "pom.xml:13"}, {"name": "maven", "at": "pom.xml:177"}]}` | not measured |  |  |  | pom.xml:177 |  |  |  |  |  |  |  |
| builds | com.example.application:flowcrmtutorial |  | . | mvn, vaadin:build-frontend | project | dichiarato | pom.xml:183 | <goal>build-frontend</goal> | Generates and bundles the Vaadin Flow production frontend assets via vaadin-maven-plugin. |  | `{"tools": [{"name": "java", "at": "pom.xml:13"}, {"name": "maven", "at": "pom.xml:177"}]}` | not measured |  |  |  | pom.xml:177 |  |  |  |  |  |  |  |
| debug | com.example.application:flowcrmtutorial | Web application | . | mvn, spring-boot:run | project | dichiarato | pom.xml:169 | transport=dt_socket,server=y,suspend=n,address=5895 | Runs the Vaadin CRM application with a JDWP socket debugger listening on port 5895 (suspend=n) configured in spring-boot-maven-plugin. |  | `{"tools": [{"name": "java", "at": "pom.xml:13"}, {"name": "maven", "at": "pom.xml:165"}]}` | not measured | web |  |  |  | 8080 | src/main/resources/application.properties:1 |  | Attach a JVM debugger to localhost:5895 while the Vaadin Web UI is served on port 8080. |  |  |  |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PORT | HTTP port that Spring Boot binds for the Vaadin CRM web server (defaults to 8080). | no | com.example.application:flowcrmtutorial | starts, debug, tests | src/main/resources/application.properties:1 | no | src/main/resources/application.properties:1 |  |  |
| TB_LICENSE | Vaadin Pro license pair (username/proKey) written to ~/.vaadin/proKey by CI before running TestBench E2E tests. | yes | com.example.application:flowcrmtutorial | prepares, tests | .github/workflows/validation.yml:37, .github/workflows/validation.yml:39 | yes |  | `[{"where": "ci", "at": ".github/workflows/validation.yml:37", "how": "secret"}]` | Vaadin TestBench Pro E2E browser tests |
| JAVA_VERSION | JDK major version installed by actions/setup-java in the CI validation workflow (21). | no | com.example.application:flowcrmtutorial | tests, builds | .github/workflows/validation.yml:26 | no | .github/workflows/validation.yml:12 | `[{"where": "ci", "at": ".github/workflows/validation.yml:12", "how": "literal"}]` |  |
| NODE_VERSION | Node.js major version installed by actions/setup-node in CI for Vaadin frontend bundling (24). | no | com.example.application:flowcrmtutorial | tests, builds | .github/workflows/validation.yml:34 | no | .github/workflows/validation.yml:13 | `[{"where": "ci", "at": ".github/workflows/validation.yml:13", "how": "literal"}]` |  |
| MAVEN_VERSION | Apache Maven version installed by stCarolas/setup-maven in the CI validation workflow (3.8.7). | no | com.example.application:flowcrmtutorial | tests, builds | .github/workflows/validation.yml:31 | no | .github/workflows/validation.yml:14 | `[{"where": "ci", "at": ".github/workflows/validation.yml:14", "how": "literal"}]` |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| com.example.application:flowcrmtutorial | Web application | form | login.setAction("login"); | Form login at /login for the seeded in-memory USER account 'user' (used by LoginE2ETest and documented on LoginView). | src/main/java/com/example/application/views/LoginView.java:26 | src/main/java/com/example/application/security/SecurityConfig.java:28 | `{"from": "seed", "env": [], "at": "src/main/java/com/example/application/security/SecurityConfig.java:35", "user": "user", "documented_in": "src/main/java/com/example/application/views/LoginView.java:29"}` | Credential sign-in, User sign-out, Contact listing and name filtering, Contact creation, Contact editing, Contact deletion, Dashboard analytics display, tests of com.example.application:flowcrmtutorial |
| com.example.application:flowcrmtutorial | Web application | form | login.setAction("login"); | Form login at /login for the seeded in-memory USER/ADMIN account 'admin' (documented on LoginView). | src/main/java/com/example/application/views/LoginView.java:26 | src/main/java/com/example/application/security/SecurityConfig.java:28 | `{"from": "seed", "env": [], "at": "src/main/java/com/example/application/security/SecurityConfig.java:41", "user": "admin", "documented_in": "src/main/java/com/example/application/views/LoginView.java:30"}` | Credential sign-in, User sign-out, Contact listing and name filtering, Contact creation, Contact editing, Contact deletion, Dashboard analytics display |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Top-level documentation, license, git ignore, and vendored Maven wrapper files (README.md, LICENSE.md, .gitignore, mvnw, mvnw.cmd, .mvn/, src/main/frontend/views/README) are not runtime node members | Documentation, public-domain legal notice, VCS ignore rules, placeholder README, and vendored Apache Maven Wrapper scripts/JAR rather than application code. |
| ADMIN role defined in SecurityConfig.java:43 has no admin-only screen or flow | Every protected view (MainLayout, ListView, DashboardView) uses @PermitAll, so the admin account has the exact same UI capabilities as the standard user account; amministrazione area is therefore false. |
| Vaadin Flow client-server UIDL transport and generated frontend bundle (vite.generated.ts, src/main/frontend/generated/) are not present in git | Generated at build or development startup by vaadin-maven-plugin and excluded by .gitignore. |

### Of the graph

| what | class |
| --- | --- |
| Vaadin Flow internal UIDL RPC transport (/?v-r=uidl) and generated Vite frontend bundle (vite.generated.ts, src/main/frontend/generated/) are synthesized at dev/build time by vaadin-maven-plugin | framework_generated_transport |
| Spring Security logout endpoint invoked by AuthenticationContext.logout() and Vaadin @PWA endpoints (/manifest.webmanifest, /sw.js) are framework-provided without explicit route literals in source | framework_routing |
| Embedded H2 JDBC connection string is auto-configured by Spring Boot (no spring.datasource.url property in application.properties) | auto_configured_datasource |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| com.example.application:flowcrmtutorial | Hardcoded bcrypt hashes and plaintext password comment in SecurityConfig.java:36, :37, and :42 | Seeded demo accounts 'user' and 'admin' embed bcrypt password hashes directly in Java source instead of reading credentials from environment variables. | secret_in_source |
| com.example.application:flowcrmtutorial | Literal demo passwords displayed in LoginView.java:29 and :30 | Tutorial login screen prints the demo usernames and literal passwords directly inside UI Span components. | secret_in_source |
| com.example.application:flowcrmtutorial | Literal demo password passed to LoginViewElement.login in LoginE2ETest.java:37 | Browser E2E login test hardcodes the demo password literal in Java source instead of reading an environment variable. | secret_in_source |
| com.example.application:flowcrmtutorial | Vaadin Pro license required for TestBench E2E tests (mvn verify -Pit) and Vaadin Charts | CI provisions ~/.vaadin/proKey from secrets.TB_LICENSE (.github/workflows/validation.yml:37-39); unit and Browserless tests via mvn test do not require this secret. | external_account_required |
| com.example.application:flowcrmtutorial | Dockerfile runtime image (eclipse-temurin:17-jre at Dockerfile:1) conflicts with Java 21 compilation target (pom.xml:13) | A JAR compiled for Java 21 will not run on a Java 17 JRE without updating the Dockerfile base image or downgrading java.version. | not_established |
