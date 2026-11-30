# Bank of Anthos (`bank-of-anthos`)

Written by `python benchmarks/system-map/case_pages.py` from the references in `benchmarks/project-model/fixtures/real-bank-of-anthos/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/GoogleCloudPlatform/bank-of-anthos |
| commit | db35fea9fd090150e2398106aadb475576f80d94 |
| licence | Apache-2.0 |
| why | several services in two languages (Python and Java) that call each other over HTTP with a signed token, two databases, and a load generator |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 55 |
| flows | 26 |
| flow steps | 123 |
| modules | 12 |
| entry points | 86 |
| routes joined to callers | 81 |
| external calls | 34 |
| stores | 13 |
| declared commands | 44 |
| proposed commands | 16 |
| environment variables | 63 |
| of which secret | 8 |
| logins | 7 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Bank of Anthos | altro |  |  |  | Simulated online banking web application built from Python and Java microservices, two PostgreSQL databases, an optional VM monolith, and Kubernetes deployment tooling. | . | `[{"at": "README.md:8", "has": "Bank of Anthos"}, {"at": "skaffold.yaml:17", "has": "name: bank-of-anthos"}]` |  |  |  |  |  |  |
| Web frontend | applicazione |  | Bank of Anthos | Google Kubernetes | Python Flask web application serving the customer interface and orchestrating backend HTTP calls. | src/frontend | `[{"at": "src/frontend/frontend.py:55", "has": "def create_app():"}, {"at": "src/frontend/pyproject.toml:16", "has": "name = \"frontend\""}]` |  |  |  |  |  |  |
| Sign-in screen | schermata |  | Web frontend | Browser | Web screen where customers sign in with username and password or enter an OAuth 2.0 authorization flow. | src/frontend/templates/login.html, src/frontend/static/scripts/login.js, src/frontend/frontend.py::root, src/frontend/frontend.py::login_page, src/frontend/frontend.py::login | `[{"at": "src/frontend/frontend.py:373", "has": "@app.route(\"/login\", methods=['GET'])"}, {"at": "src/frontend/templates/login.html:44", "has": "SIGN IN"}]` | GET /, GET /login, POST /login |  |  |  |  |  |
| Sign-up screen | schermata |  | Web frontend | Browser | Web screen for registering a new bank customer account and signing in automatically on creation. | src/frontend/templates/signup.html, src/frontend/static/scripts/signup.js, src/frontend/frontend.py::signup_page, src/frontend/frontend.py::signup | `[{"at": "src/frontend/frontend.py:556", "has": "@app.route(\"/signup\", methods=['GET'])"}, {"at": "src/frontend/templates/signup.html:30", "has": "Register a new account"}]` | GET /signup, POST /signup |  |  |  |  |  |
| Account overview screen | schermata |  | Web frontend | Browser | Authenticated checking account dashboard showing balance, transaction history, deposit and payment modals, and sign-out. | src/frontend/templates/index.html, src/frontend/static/scripts/index.js, src/frontend/templates/shared/navigation.html, src/frontend/api_call.py, src/frontend/traced_thread_pool_executor.py, src/frontend/frontend.py::home, src/frontend/frontend.py::payment, src/frontend/frontend.py::deposit, src/frontend/frontend.py::logout | `[{"at": "src/frontend/frontend.py:96", "has": "@app.route(\"/home\")"}, {"at": "src/frontend/templates/index.html:55", "has": "Checking Account"}]` | GET /home, POST /payment, POST /deposit, POST /logout |  |  |  |  |  |
| OAuth consent screen | schermata |  | Web frontend | Browser | Web screen asking an authenticated customer to approve or deny a third-party OAuth application's access request. | src/frontend/templates/consent.html, src/frontend/frontend.py::consent_page, src/frontend/frontend.py::consent | `[{"at": "src/frontend/frontend.py:479", "has": "@app.route(\"/consent\", methods=['GET'])"}, {"at": "src/frontend/templates/consent.html:33", "has": "Do you consent?"}]` | GET /consent, POST /consent |  |  |  |  |  |
| Frontend health and metadata routes | servizio o API |  | Web frontend |  | Operational HTTP endpoints exposing the frontend version, readiness status, and cluster pod location. | src/frontend/frontend.py::version, src/frontend/frontend.py::readiness, src/frontend/frontend.py::whereami | `[{"at": "src/frontend/frontend.py:71", "has": "@app.route('/ready', methods=['GET'])"}, {"at": "src/frontend/frontend.py:78", "has": "@app.route('/whereami', methods=['GET'])"}]` | GET /version, GET /ready, GET /whereami |  |  |  |  |  |
| Session cookies | entità |  | Web frontend | Browser | Browser cookies holding the customer's RS256 JWT token and OAuth consent status. | store:cookies/token, store:cookies/consented | `[{"at": "src/frontend/frontend.py:469", "has": "resp.set_cookie(app.config['TOKEN_NAME'], token, max_age=max_age)"}, {"at": "src/frontend/frontend.py:532", "has": "resp.set_cookie(app.config['CONSENT_COOKIE'], 'true')"}]` |  |  |  |  |  |  |
| User service | servizio o API |  | Bank of Anthos | Google Kubernetes | Python Flask microservice managing user account creation, password verification, and RS256 JWT issuance. | src/accounts/userservice | `[{"at": "src/accounts/userservice/userservice.py:42", "has": "def create_app():"}, {"at": "src/accounts/userservice/pyproject.toml:16", "has": "name = \"userservice\""}]` |  |  |  |  |  |  |
| User registration API | servizio o API |  | User service |  | HTTP endpoint that validates new user data, hashes passwords with bcrypt, generates a 10-digit account ID, and inserts the user. | src/accounts/userservice/userservice.py::create_user, src/accounts/userservice/db.py | `[{"at": "src/accounts/userservice/userservice.py:66", "has": "@app.route('/users', methods=['POST'])"}, {"at": "src/accounts/userservice/db.py:55", "has": "def add_user(self, user):"}]` | POST /users |  |  |  |  |  |
| Authentication API | autenticazione |  | User service |  | HTTP endpoint that checks credentials against bcrypt hashes and returns a signed RS256 JWT. | src/accounts/userservice/userservice.py::login | `[{"at": "src/accounts/userservice/userservice.py:162", "has": "@app.route('/login', methods=['GET'])"}, {"at": "src/accounts/userservice/userservice.py:200", "has": "token = jwt.encode(payload, app.config['PRIVATE_KEY'], algorithm='RS256')"}]` | GET /login |  |  |  |  |  |
| User service probes | servizio o API |  | User service |  | Operational version and readiness endpoints for the user service. | src/accounts/userservice/userservice.py::version, src/accounts/userservice/userservice.py::readiness | `[{"at": "src/accounts/userservice/userservice.py:52", "has": "@app.route('/version', methods=['GET'])"}, {"at": "src/accounts/userservice/userservice.py:59", "has": "@app.route('/ready', methods=['GET'])"}]` | GET /version, GET /ready |  |  |  |  |  |
| Contacts service | servizio o API |  | Bank of Anthos | Google Kubernetes | Python Flask microservice storing and returning saved internal recipients and external bank accounts per user. | src/accounts/contacts | `[{"at": "src/accounts/contacts/contacts.py:42", "has": "def create_app():"}, {"at": "src/accounts/contacts/pyproject.toml:16", "has": "name = \"contacts\""}]` |  |  |  |  |  |  |
| Contacts API | servizio o API |  | Contacts service |  | JWT-authenticated endpoints that list and add saved internal and external contacts for a user. | src/accounts/contacts/contacts.py::get_contacts, src/accounts/contacts/contacts.py::add_contact, src/accounts/contacts/db.py | `[{"at": "src/accounts/contacts/contacts.py:64", "has": "@app.route(\"/contacts/<username>\", methods=[\"GET\"])"}, {"at": "src/accounts/contacts/contacts.py:93", "has": "@app.route(\"/contacts/<username>\", methods=[\"POST\"])"}]` | GET /contacts/<username>, POST /contacts/<username> |  |  |  |  |  |
| Contacts service probes | servizio o API |  | Contacts service |  | Operational version and readiness endpoints for the contacts service. | src/accounts/contacts/contacts.py::version, src/accounts/contacts/contacts.py::ready | `[{"at": "src/accounts/contacts/contacts.py:52", "has": "@app.route(\"/version\", methods=[\"GET\"])"}, {"at": "src/accounts/contacts/contacts.py:59", "has": "@app.route(\"/ready\", methods=[\"GET\"])"}]` | GET /version, GET /ready |  |  |  |  |  |
| Accounts database | database |  | Bank of Anthos | Google Kubernetes | PostgreSQL 16 database holding customer user profiles and saved contact accounts. | src/accounts/accounts-db, kubernetes-manifests/accounts-db.yaml | `[{"at": "src/accounts/accounts-db/Dockerfile:15", "has": "FROM postgres:16.15-alpine"}, {"at": "kubernetes-manifests/accounts-db.yaml:62", "has": "name: accounts-db"}]` |  |  |  |  |  |  |
| User | entità |  | Accounts database | Accounts database | Bank customer account record with account ID, username, bcrypt password hash, and personal details. | src/accounts/accounts-db/initdb/0-accounts-schema.sql, src/accounts/userservice/db.py::UserDb, store:accounts-db/users | `[{"at": "src/accounts/accounts-db/initdb/0-accounts-schema.sql:17", "has": "CREATE TABLE IF NOT EXISTS users ("}, {"at": "src/accounts/userservice/db.py:34", "has": "'users',"}]` |  |  |  |  |  |  |
| Contact | entità |  | Accounts database | Accounts database | Saved internal recipient or external bank account linked to a customer username. | src/accounts/accounts-db/initdb/0-accounts-schema.sql, src/accounts/contacts/db.py::ContactsDb, store:accounts-db/contacts | `[{"at": "src/accounts/accounts-db/initdb/0-accounts-schema.sql:36", "has": "CREATE TABLE IF NOT EXISTS contacts ("}, {"at": "src/accounts/contacts/db.py:34", "has": "\"contacts\","}]` |  |  |  |  |  |  |
| Accounts database seeder | funzionalità |  | Accounts database |  | PostgreSQL container init script that inserts demo users and mutual/external contacts when USE_DEMO_DATA is True. | src/accounts/accounts-db/initdb/1-load-testdata.sh, src/accounts/accounts-db/initdb/1-load-testdata.sql | `[{"at": "src/accounts/accounts-db/Dockerfile:18", "has": "COPY initdb/0-accounts-schema.sql initdb/1-load-testdata.sh /docker-entrypoint-initdb.d/"}, {"at": "src/accounts/accounts-db/initdb/1-load-testdata.sh:62", "has": "create_accounts() {"}]` |  |  |  |  |  |  |
| Balance reader | servizio o API |  | Bank of Anthos | Google Kubernetes | Java Spring Boot microservice serving cached account balances computed from the ledger database. | src/ledger/balancereader | `[{"at": "src/ledger/balancereader/pom.xml:22", "has": "<artifactId>balancereader</artifactId>"}, {"at": "src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderApplication.java:39", "has": "public class BalanceReaderApplication"}]` |  |  |  |  |  |  |
| Balance API | servizio o API |  | Balance reader |  | JWT-authenticated balance lookup endpoint plus version, readiness, and liveness probe endpoints. | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderController.java | `[{"at": "src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderController.java:147", "has": "@GetMapping(\"/balances/{accountId}\")"}, {"at": "src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderController.java:127", "has": "@GetMapping(\"/healthy\")"}]` | GET /balances/{accountId}, GET /version, GET /ready, GET /healthy |  |  |  |  |  |
| Balance cache | entità |  | Balance reader | Balance reader | Guava in-memory LoadingCache mapping account IDs to current balances in cents. | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceCache.java, store:memory/balance-cache | `[{"at": "src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceCache.java:53", "has": "public LoadingCache<String, Long> initializeCache("}]` |  |  |  |  |  |  |
| Balance ledger poller | lavoro a orario |  | Balance reader |  | Background thread polling the ledger database every POLL_MS milliseconds and applying new transactions to the balance cache. | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/LedgerReader.java | `[{"at": "src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/LedgerReader.java:85", "has": "this.backgroundThread = new Thread(new Runnable() {"}, {"at": "src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/LedgerReader.java:92", "has": "Thread.sleep(pollMs);"}]` |  |  |  |  |  |  |
| Ledger writer | servizio o API |  | Bank of Anthos | Google Kubernetes | Java Spring Boot microservice validating and persisting incoming payment and deposit transactions. | src/ledger/ledgerwriter | `[{"at": "src/ledger/ledgerwriter/pom.xml:22", "has": "<artifactId>ledgerwriter</artifactId>"}, {"at": "src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterApplication.java:40", "has": "public class LedgerWriterApplication"}]` |  |  |  |  |  |  |
| Transaction write API | servizio o API |  | Ledger writer |  | JWT-authenticated endpoint that validates transactions, checks sender balance for internal transfers, deduplicates by UUID, and writes to the ledger. | src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterController.java, src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/TransactionValidator.java | `[{"at": "src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterController.java:132", "has": "@PostMapping(value = \"/transactions\", consumes = \"application/json\")"}, {"at": "src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/TransactionValidator.java:63", "has": "public void validateTransaction("}]` | POST /transactions, GET /version, GET /ready |  |  |  |  |  |
| Duplicate transaction cache | entità |  | Ledger writer | Ledger writer | One-hour Guava in-memory cache of processed request UUIDs used to reject duplicate transaction submissions. | src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterController.java::cache, store:memory/duplicate-tx-cache | `[{"at": "src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterController.java:96", "has": "this.cache = CacheBuilder.newBuilder()"}]` |  |  |  |  |  |  |
| Transaction history | servizio o API |  | Bank of Anthos | Google Kubernetes | Java Spring Boot microservice serving cached recent transaction histories for each bank account. | src/ledger/transactionhistory | `[{"at": "src/ledger/transactionhistory/pom.xml:22", "has": "<artifactId>transactionhistory</artifactId>"}, {"at": "src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryApplication.java:39", "has": "public class TransactionHistoryApplication"}]` |  |  |  |  |  |  |
| Transaction history API | servizio o API |  | Transaction history |  | JWT-authenticated transaction history endpoint plus version, readiness, and liveness probe endpoints. | src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryController.java | `[{"at": "src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryController.java:166", "has": "@GetMapping(\"/transactions/{accountId}\")"}, {"at": "src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryController.java:147", "has": "@GetMapping(\"/healthy\")"}]` | GET /transactions/{accountId}, GET /version, GET /ready, GET /healthy |  |  |  |  |  |
| Transaction history cache | entità |  | Transaction history | Transaction history | Guava in-memory LoadingCache mapping account IDs to deques of recent transactions up to HISTORY_LIMIT. | src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionCache.java, store:memory/history-cache | `[{"at": "src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionCache.java:58", "has": "public LoadingCache<String, Deque<Transaction>> initializeCache("}]` |  |  |  |  |  |  |
| History ledger poller | lavoro a orario |  | Transaction history |  | Background thread polling the ledger database every POLL_MS milliseconds and prepending new transactions to cached account histories. | src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/LedgerReader.java | `[{"at": "src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/LedgerReader.java:85", "has": "this.backgroundThread = new Thread(new Runnable() {"}, {"at": "src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/LedgerReader.java:92", "has": "Thread.sleep(pollMs);"}]` |  |  |  |  |  |  |
| Ledger database | database |  | Bank of Anthos | Google Kubernetes | Append-only PostgreSQL 16 ledger database storing all bank transactions. | src/ledger/ledger-db, kubernetes-manifests/ledger-db.yaml | `[{"at": "src/ledger/ledger-db/Dockerfile:15", "has": "FROM postgres:16.15-alpine"}, {"at": "kubernetes-manifests/ledger-db.yaml:63", "has": "name: ledger-db"}]` |  |  |  |  |  |  |
| Transaction | entità |  | Ledger database | Ledger database | Immutable ledger entry recording source account, destination account, routing numbers, amount in cents, and timestamp. | src/ledger/ledger-db/initdb/0_init_tables.sql, src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/Transaction.java, src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/Transaction.java, src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/Transaction.java, src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/Transaction.java, store:ledger-db/TRANSACTIONS | `[{"at": "src/ledger/ledger-db/initdb/0_init_tables.sql:15", "has": "CREATE TABLE TRANSACTIONS ("}, {"at": "src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/Transaction.java:39", "has": "@Table(name = \"TRANSACTIONS\")"}]` |  |  |  |  |  |  |
| Ledger database seeder | funzionalità |  | Ledger database |  | PostgreSQL container init script generating biweekly deposits and random payments for demo accounts when USE_DEMO_DATA is True. | src/ledger/ledger-db/initdb/1_create_transactions.sh | `[{"at": "src/ledger/ledger-db/Dockerfile:21", "has": "COPY initdb/0_init_tables.sql initdb/1_create_transactions.sh /docker-entrypoint-initdb.d/"}, {"at": "src/ledger/ledger-db/initdb/1_create_transactions.sh:52", "has": "create_transactions() {"}]` |  |  |  |  |  |  |
| Ledger monolith | servizio o API |  | Bank of Anthos | Google Compute | Alternative monolithic Java Spring Boot deployment combining balance reader, ledger writer, and transaction history on a GCE VM. | src/ledgermonolith | `[{"at": "src/ledgermonolith/pom.xml:22", "has": "<artifactId>ledgermonolith</artifactId>"}, {"at": "src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithApplication.java:33", "has": "public class LedgerMonolithApplication"}]` |  |  |  |  |  |  |
| Monolith ledger API | servizio o API |  | Ledger monolith |  | Combined REST controller serving transaction submission, balance lookup, transaction history, and health endpoints in one JVM. | src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithController.java, src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/TransactionValidator.java | `[{"at": "src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithController.java:230", "has": "@PostMapping(value = \"/transactions\", consumes = \"application/json\")"}, {"at": "src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithController.java:321", "has": "@GetMapping(\"/balances/{accountId}\")"}]` | POST /transactions, GET /balances/{accountId}, GET /transactions/{accountId}, GET /version, GET /ready, GET /healthy |  |  |  |  |  |
| Monolith ledger cache | entità |  | Ledger monolith | Ledger monolith | Shared Guava LoadingCache storing combined AccountInfo (balance and recent transaction deque) plus one-hour duplicate request UUID cache. | src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerReaderCache.java, src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/AccountInfo.java, src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithController.java::ledgerWriterCache, store:memory/monolith-ledger-cache, store:memory/monolith-duplicate-tx-cache | `[{"at": "src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerReaderCache.java:58", "has": "public LoadingCache<String, AccountInfo> initializeCache("}, {"at": "src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithController.java:120", "has": "this.ledgerWriterCache = CacheBuilder.newBuilder()"}]` |  |  |  |  |  |  |
| Monolith ledger poller | lavoro a orario |  | Ledger monolith |  | Background thread polling PostgreSQL every POLL_MS milliseconds and updating the combined monolith ledger cache. | src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerReader.java | `[{"at": "src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerReader.java:85", "has": "this.backgroundThread = new Thread(new Runnable() {"}]` |  |  |  |  |  |  |
| Load generator | altro |  | Bank of Anthos | Google Kubernetes | Headless Locust client continuously sending simulated signup, login, balance, deposit, payment, and logout requests to the web frontend. | src/loadgenerator | `[{"at": "src/loadgenerator/locustfile.py:210", "has": "class WebsiteUser(HttpUser):"}, {"at": "src/loadgenerator/Dockerfile:49", "has": "ENTRYPOINT locust --host=\"http://${FRONTEND_ADDR}\""}]` |  |  |  |  |  |  |
| End-to-end UI tests | altro |  | Bank of Anthos |  | Containerized Cypress browser test suite verifying home page, login, registration, deposit, and payment transfer flows. | .github/workflows/ui-tests | `[{"at": ".github/workflows/ui-tests/Dockerfile:12", "has": "FROM cypress/included:13.17.0"}, {"at": ".github/workflows/ui-tests/run_for_env.sh:36", "has": "cypress run --reporter json-stream --browser chrome --headed"}]` |  |  |  |  |  |  |
| Delivery pipeline | altro |  | Bank of Anthos |  | Build, test, release, Kustomize, Skaffold, Cloud Build, and Terraform automation for deploying Bank of Anthos. | Makefile, pom.xml, skaffold.yaml, skaffold-e2e.yaml, .github/cloudbuild/ci-pr.yaml, .github/workflows/make-release.yaml, .github/workflows/terraform-validate-ci.yaml, docs/releasing/make-release.sh, kubernetes-manifests, src/components, src/accounts/cloudbuild.yaml, src/accounts/skaffold.yaml, src/accounts/components, src/frontend/cloudbuild.yaml, src/ledger/cloudbuild.yaml, src/ledger/skaffold.yaml, src/ledger/components, iac | `[{"at": "skaffold.yaml:17", "has": "name: bank-of-anthos"}, {"at": ".github/cloudbuild/ci-pr.yaml:46", "has": "skaffold build --file-output=/workspace/artifacts.json"}]` |  |  |  |  |  |  |
| JWT key files | filesystem | external |  |  | Mounted RSA-256 public and private key files read at startup from PUB_KEY_PATH and PRIV_KEY_PATH. |  | `[{"at": "src/accounts/userservice/userservice.py:240", "has": "open(os.environ.get('PRIV_KEY_PATH'), 'r').read()"}, {"at": "src/frontend/frontend.py:674", "has": "open(os.environ.get('PUB_KEY_PATH'), 'r').read()"}]` |  | src/accounts/userservice/userservice.py:240, src/frontend/frontend.py:674, src/accounts/contacts/contacts.py:216, src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/JWTVerifierGenerator.java:51 |  |  |  |  |
| Bank customer | attore | external |  |  | End user accessing the Bank of Anthos website to register, sign in, inspect balances and transactions, deposit funds, send payments, and grant OAuth consent. |  | `[{"at": "src/frontend/templates/login.html:44", "has": "SIGN IN"}, {"at": "src/frontend/templates/index.html:108", "has": "Send Payment"}]` |  | src/frontend/templates/login.html:44, src/frontend/templates/index.html:55 |  |  |  |  |
| Maintainer | attore | external |  |  | Developer or operator who triggers manual releases, deploys the monolith, or validates Terraform configurations. |  | `[{"at": ".github/workflows/make-release.yaml:18", "has": "workflow_dispatch:"}, {"at": "Makefile:40", "has": "monolith: check-env"}]` |  | .github/workflows/make-release.yaml:18, Makefile:40 |  |  |  |  |
| Browser | dispositivo | external |  |  | Web browser rendering the HTML screens, executing client-side form validation scripts, and storing session cookies. |  | `[{"at": "src/frontend/templates/index.html:377", "has": "<script src=\"static/scripts/index.js\"></script>"}]` |  | src/frontend/templates/index.html:17, src/frontend/templates/login.html:17 |  |  |  |  |
| Google Kubernetes | altro | external |  |  | Google Kubernetes Engine (or any Kubernetes cluster) orchestrating the Bank of Anthos workloads and health checks. |  | `[{"at": "kubernetes-manifests/frontend.yaml:105", "has": "livenessProbe:"}, {"at": "Makefile:21", "has": "gcloud container clusters create"}]` |  | kubernetes-manifests/frontend.yaml:38, kubernetes-manifests/balance-reader.yaml:93, Makefile:21 | gcp.gke | provider | Kubernetes cluster runtime hosting microservices, databases, probes, and ingress | Kubernetes deployments, StatefulSets, services, and HTTP probes |
| Google Compute | altro | external |  |  | Google Compute Engine hosting the ledger monolith VM and providing the metadata.google.internal server queried for cluster, zone, and project metadata. |  | `[{"at": "src/frontend/frontend.py:684", "has": "metadata_server = os.getenv('METADATA_SERVER', 'metadata.google.internal')"}, {"at": "src/ledgermonolith/scripts/deploy-monolith.sh:60", "has": "gcloud compute instances create ledgermonolith-service"}]` |  | src/frontend/frontend.py:684, src/ledgermonolith/scripts/deploy-monolith.sh:60, src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderApplication.java:101 | gcp.gce | provider | virtual machine host for the ledger monolith and instance metadata server | GCE VM provisioning and HTTP compute metadata queries |
| Google Stackdriver | servizio o API | external |  |  | Google Cloud Trace and Cloud Monitoring (Stackdriver) receiving spans and Micrometer metrics from the Python and Java services. |  | `[{"at": "src/frontend/frontend.py:729", "has": "cloud_trace_exporter = CloudTraceSpanExporter()"}, {"at": "src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderApplication.java:83", "has": "StackdriverMeterRegistry.builder("}]` |  | src/frontend/frontend.py:729, src/accounts/userservice/userservice.py:229, src/accounts/contacts/contacts.py:204, src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderApplication.java:83 | google-stackdriver | provider | distributed tracing and metrics telemetry backend | OpenTelemetry Cloud Trace exporter and Micrometer Stackdriver metrics push |
| External OAuth client | servizio o API | external |  |  | External OAuth 2.0 client or Apigee proxy registered via REGISTERED_OAUTH_CLIENT_ID and ALLOWED_OAUTH_REDIRECT_URI. |  | `[{"at": "src/frontend/frontend.py:541", "has": "callback_response = requests.post(url=redirect_uri,"}, {"at": "extras/apigee/README.md:11", "has": "Apigee can act as the"}]` |  | src/frontend/frontend.py:385, src/frontend/frontend.py:541, extras/apigee/README.md:11 |  | piattaforma di integrazione | third-party application or Apigee authorization server requesting customer account access | OAuth 2.0 authorization code redirects and HTTP POST token callback |
| Cloud Build | servizio o API | external |  |  | Google Cloud Build executing PR verification, per-service builds, unit tests, and Cloud Deploy releases. |  | `[{"at": ".github/cloudbuild/ci-pr.yaml:46", "has": "skaffold build --file-output=/workspace/artifacts.json"}]` |  | .github/cloudbuild/ci-pr.yaml:15, src/frontend/cloudbuild.yaml:15, src/accounts/cloudbuild.yaml:15, src/ledger/cloudbuild.yaml:15 | gcp.cloudbuild | provider | CI/CD build, test, and deployment runner | Cloud Build YAML pipelines invoking Skaffold and Cloud Deploy |
| Cloud Artifact Registry | servizio o API | external |  |  | Google Artifact Registry hosting built container images for all microservices and database images. |  | `[{"at": "docs/releasing/make-release.sh:19", "has": "us-central1-docker.pkg.dev/bank-of-anthos-ci/bank-of-anthos"}]` |  | docs/releasing/make-release.sh:19, kubernetes-manifests/frontend.yaml:104, Makefile:30 | gcp.artifactregistry | provider | container image registry for Bank of Anthos services | Docker and Jib image push during build and pull at deploy |
| Cloud Storage | servizio o API | external |  |  | Google Cloud Storage buckets holding Skaffold caches, monolith JAR and init artifacts, and failed Cypress screenshots. |  | `[{"at": "src/ledgermonolith/scripts/build-artifacts.sh:44", "has": "gcloud storage cp $CWD/../target/ledgermonolith-1.0.jar"}]` |  | .github/cloudbuild/ci-pr.yaml:40, .github/workflows/ui-tests/run_for_env.sh:42, src/ledgermonolith/scripts/build-artifacts.sh:44, src/ledgermonolith/init/install-script.sh:168 | gcp.gcs | provider | object storage for build caches, monolith artifacts, and UI test screenshots | gcloud storage cp commands |
| Github Actions | servizio o API | external |  |  | GitHub Actions workflows automating release creation and Terraform validation. |  | `[{"at": ".github/workflows/make-release.yaml:93", "has": "bash ./docs/releasing/make-release.sh"}, {"at": ".github/workflows/terraform-validate-ci.yaml:48", "has": "terraform validate"}]` |  | .github/workflows/make-release.yaml:15, .github/workflows/terraform-validate-ci.yaml:15 | github.actions | provider | repository automation for releases and Terraform validation | GitHub Actions workflows triggered on dispatch, push, and pull request |
| unpkg | servizio o API | external |  |  | unpkg CDN delivering Bootstrap Material Design CSS/JS and Popper.js to the browser. |  | `[{"at": "src/frontend/templates/shared/html_head.html:10", "has": "https://unpkg.com/bootstrap-material-design@4.1.1"}]` |  | src/frontend/templates/shared/html_head.html:10, src/frontend/templates/shared/scripts.html:3 |  | provider | public CDN serving Bootstrap Material Design and Popper.js assets | browser HTTPS stylesheet and script requests |
| Google Fonts | servizio o API | external |  |  | Google Fonts service delivering Roboto font styles and Material Icons to the browser. |  | `[{"at": "src/frontend/templates/shared/html_head.html:12", "has": "https://fonts.googleapis.com/css2?family=Roboto"}]` |  | src/frontend/templates/shared/html_head.html:11, src/frontend/templates/shared/html_head.html:12, src/frontend/templates/shared/html_head.html:13 |  | provider | public CDN serving Roboto typography and Material Icons | browser HTTPS stylesheet requests |
| jQuery CDN | servizio o API | external |  |  | jQuery CDN delivering jquery-3.2.1.slim.min.js to the browser. |  | `[{"at": "src/frontend/templates/shared/scripts.html:2", "has": "https://code.jquery.com/jquery-3.2.1.slim.min.js"}]` |  | src/frontend/templates/shared/scripts.html:2 |  | provider | public CDN serving the jQuery slim JavaScript library | browser HTTPS script request |

## 4. Flows

### Customer registration

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Bank customer, Sign-up screen, User registration API, User, Authentication API, Session cookies |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Bank customer | submits the sign-up form on /signup |

**Effects**

| kind | node | what |
| --- | --- | --- |
| scrive | User | new customer account stored in accounts-db |
| scrive | Session cookies | signed JWT token cookie set in browser |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Bank customer | Sign-up screen | registration form fields | attiva | src/frontend/templates/signup.html:39 | action="/signup" |
| 2 | Sign-up screen | User registration API | new user form payload | chiama | src/frontend/frontend.py:587 | requests.post(url=app.config["USERSERVICE_URI"] |
| 3 | User | User registration API | username and account ID uniqueness check | legge | src/accounts/userservice/userservice.py:92 | users_db.get_user(req['username']) |
| 4 | User registration API | User | new user row with bcrypt password hash and generated account ID | scrive | src/accounts/userservice/userservice.py:119 | users_db.add_user(user_data) |
| 5 | Sign-up screen | Authentication API | new username and password for automatic sign-in | chiama | src/frontend/frontend.py:593 | return _login_helper(request.form['username'] |
| 6 | User | Authentication API | stored user record and password hash | legge | src/accounts/userservice/userservice.py:181 | user = users_db.get_user(username) |
| 7 | Authentication API | Sign-up screen | signed RS256 JWT token | trasferisce | src/accounts/userservice/userservice.py:202 | return jsonify({'token': token}), 200 |
| 8 | Sign-up screen | Session cookies | JWT token cookie | scrive | src/frontend/frontend.py:469 | resp.set_cookie(app.config['TOKEN_NAME'], token, max_age=max_age) |

### Customer sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Bank customer, Sign-in screen, Authentication API, User, Session cookies |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Bank customer | submits credentials on /login |

**Effects**

| kind | node | what |
| --- | --- | --- |
| scrive | Session cookies | signed JWT token cookie set and customer redirected to /home |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Bank customer | Sign-in screen | username and password | attiva | src/frontend/templates/login.html:56 | action="/login" |
| 2 | Sign-in screen | Authentication API | username and password query parameters | chiama | src/frontend/frontend.py:445 | requests.get(url=app.config["LOGIN_URI"] |
| 3 | User | Authentication API | user profile and bcrypt password hash | legge | src/accounts/userservice/userservice.py:181 | user = users_db.get_user(username) |
| 4 | Authentication API | Sign-in screen | signed RS256 JWT token | trasferisce | src/accounts/userservice/userservice.py:202 | return jsonify({'token': token}), 200 |
| 5 | Sign-in screen | Session cookies | JWT token cookie | scrive | src/frontend/frontend.py:469 | resp.set_cookie(app.config['TOKEN_NAME'], token, max_age=max_age) |

### Customer sign-out

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Bank customer, Account overview screen, Session cookies |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Bank customer | clicks Sign out in the navigation bar |

**Effects**

| kind | node | what |
| --- | --- | --- |
| scrive | Session cookies | token and consented cookies cleared and customer redirected to /login |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Bank customer | Account overview screen | sign-out action | attiva | src/frontend/templates/shared/navigation.html:27 | action="/logout" |
| 2 | Account overview screen | Session cookies | deletion of token and consented cookies | scrive | src/frontend/frontend.py:612 | resp.delete_cookie(app.config['TOKEN_NAME']) |

### OAuth authorization and consent

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | External OAuth client, Bank customer, Sign-in screen, OAuth consent screen, Session cookies |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | External OAuth client | redirects customer to GET /login?response_type=code |
| controllo dell'interfaccia | Bank customer | approves or denies access on /consent |

**Effects**

| kind | node | what |
| --- | --- | --- |
| chiama | External OAuth client | receives state and id_token callback or access_denied redirect |
| scrive | Session cookies | records customer consent cookie |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | External OAuth client | Sign-in screen | OAuth authorization request with response_type=code, client_id, state, and redirect_uri | chiama | src/frontend/frontend.py:385 | REGISTERED_OAUTH_CLIENT_ID |
| 2 | Sign-in screen | OAuth consent screen | authenticated OAuth state and redirect_uri | chiama | src/frontend/frontend.py:401 | url_for('consent' |
| 3 | Bank customer | OAuth consent screen | approval or denial decision | attiva | src/frontend/templates/consent.html:40 | formaction="/consent?consent=true |
| 4 | Session cookies | OAuth consent screen | JWT token and prior consent cookie | legge | src/frontend/frontend.py:489 | token = request.cookies.get(app.config['TOKEN_NAME']) |
| 5 | OAuth consent screen | Session cookies | consented=true cookie | scrive | src/frontend/frontend.py:532 | resp.set_cookie(app.config['CONSENT_COOKIE'], 'true') |
| 6 | OAuth consent screen | External OAuth client | OAuth state and customer id_token posted to redirect_uri | chiama | src/frontend/frontend.py:541 | callback_response = requests.post(url=redirect_uri, |

### JWT key loading at startup

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | JWT key files, Web frontend, User service, Contacts service, Balance reader, Ledger writer, Transaction history, Ledger monolith |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | JWT key files | services read mounted RSA keys during startup initialization |

**Effects**

| kind | node | what |
| --- | --- | --- |
| usa | Web frontend | JWT verifier initialized |
| usa | User service | JWT signer initialized |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | JWT key files | Web frontend | RSA public key | legge | src/frontend/frontend.py:674 | open(os.environ.get('PUB_KEY_PATH'), 'r').read() |
| 2 | JWT key files | User service | RSA private and public keys | legge | src/accounts/userservice/userservice.py:240 | open(os.environ.get('PRIV_KEY_PATH'), 'r').read() |
| 3 | JWT key files | Contacts service | RSA public key | legge | src/accounts/contacts/contacts.py:216 | open(os.environ.get("PUB_KEY_PATH"), "r").read() |
| 4 | JWT key files | Balance reader | RSA public key | legge | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/JWTVerifierGenerator.java:51 | Files.readAllBytes(Paths.get(publicKeyPath)) |
| 5 | JWT key files | Ledger writer | RSA public key | legge | src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/JWTVerifierGenerator.java:51 | Files.readAllBytes(Paths.get(publicKeyPath)) |
| 6 | JWT key files | Transaction history | RSA public key | legge | src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/JWTVerifierGenerator.java:50 | Files.readAllBytes(Paths.get(publicKeyPath)) |
| 7 | JWT key files | Ledger monolith | RSA public key | legge | src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/JWTVerifierGenerator.java:51 | Files.readAllBytes(Paths.get(publicKeyPath)) |

### Account overview display

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Bank customer, Account overview screen, Session cookies, Balance API, Balance cache, Transaction history API, Transaction history cache, Transaction, Contacts API, Contact |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Bank customer | opens the checking account dashboard on / or /home |

**Effects**

| kind | node | what |
| --- | --- | --- |
| usa | Account overview screen | renders balance, labeled transaction history, and contact dropdowns |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Bank customer | Account overview screen | page request for / or /home | attiva | src/frontend/frontend.py:96 | @app.route("/home") |
| 2 | Session cookies | Account overview screen | JWT token cookie | legge | src/frontend/frontend.py:101 | token = request.cookies.get(app.config['TOKEN_NAME']) |
| 3 | Account overview screen | Balance API | authenticated GET /balances/{accountId} | chiama | src/frontend/frontend.py:118 | url=f'{app.config["BALANCES_URI"]}/{account_id}' |
| 4 | Transaction | Balance cache | account balance sum on cache miss | legge | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceCache.java:62 | dbRepo.findBalance(accountId, localRoutingNum) |
| 5 | Balance cache | Balance API | cached account balance | legge | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderController.java:165 | Long balance = cache.get(accountId); |
| 6 | Account overview screen | Transaction history API | authenticated GET /transactions/{accountId} | chiama | src/frontend/frontend.py:124 | url=f'{app.config["HISTORY_URI"]}/{account_id}' |
| 7 | Transaction | Transaction history cache | recent account transactions on cache miss | legge | src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionCache.java:70 | dbRepo.findForAccount(accountId, |
| 8 | Transaction history cache | Transaction history API | cached transaction deque | legge | src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryController.java:185 | Deque<Transaction> historyList = cache.get(accountId); |
| 9 | Account overview screen | Contacts API | authenticated GET /contacts/{username} | chiama | src/frontend/frontend.py:130 | url=f'{app.config["CONTACTS_URI"]}/{username}' |
| 10 | Contact | Contacts API | saved contacts for username | legge | src/accounts/contacts/contacts.py:83 | contacts_list = contacts_db.get_contacts(username) |

### Payment to a contact

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | funzionale |
| nodes | Bank customer, Account overview screen, Session cookies, Contacts API, Contact, Transaction write API, Duplicate transaction cache, Balance API, Balance cache, Transaction |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Bank customer | submits the Send a Payment modal form |

**Effects**

| kind | node | what |
| --- | --- | --- |
| scrive | Transaction | payment recorded in ledger-db TRANSACTIONS table |
| scrive | Contact | new recipient optionally saved in accounts-db contacts table |
| scrive | Duplicate transaction cache | request UUID cached for deduplication |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Bank customer | Account overview screen | recipient account, optional contact label, amount, and request UUID | attiva | src/frontend/templates/index.html:302 | action="/payment" |
| 2 | Session cookies | Account overview screen | JWT token cookie | legge | src/frontend/frontend.py:213 | token = request.cookies.get(app.config['TOKEN_NAME']) |
| 3 | Account overview screen | Contacts API | new internal contact when label is supplied | chiama | src/frontend/frontend.py:364 | resp = requests.post(url=url, |
| 4 | Contact | Contacts API | existing user contacts for duplicate validation | legge | src/accounts/contacts/contacts.py:181 | for contact in contacts_db.get_contacts(username): |
| 5 | Contacts API | Contact | new internal contact row | scrive | src/accounts/contacts/contacts.py:134 | contacts_db.add_contact(contact_data) |
| 6 | Account overview screen | Transaction write API | authenticated POST /transactions JSON payload | chiama | src/frontend/frontend.py:334 | resp = requests.post(url=app.config["TRANSACTIONS_URI"] |
| 7 | Duplicate transaction cache | Transaction write API | duplicate UUID check | legge | src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterController.java:150 | this.cache.asMap().containsKey(transaction.getRequestUuid()) |
| 8 | Transaction write API | Balance API | authenticated GET /balances/{fromAcct} to verify funds | chiama | src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterController.java:215 | restTemplate.exchange( |
| 9 | Balance cache | Balance API | sender available balance | legge | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderController.java:165 | Long balance = cache.get(accountId); |
| 10 | Transaction write API | Transaction | validated internal payment row | scrive | src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterController.java:171 | transactionRepository.save(transaction); |
| 11 | Transaction write API | Duplicate transaction cache | processed request UUID and transaction ID | scrive | src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterController.java:172 | this.cache.put(transaction.getRequestUuid(), |

### External funds deposit

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | funzionale |
| nodes | Bank customer, Account overview screen, Session cookies, Contacts API, Contact, Transaction write API, Duplicate transaction cache, Transaction |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Bank customer | submits the Make a Deposit modal form |

**Effects**

| kind | node | what |
| --- | --- | --- |
| scrive | Transaction | deposit recorded in ledger-db TRANSACTIONS table |
| scrive | Contact | new external account optionally saved in accounts-db contacts table |
| scrive | Duplicate transaction cache | request UUID cached for deduplication |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Bank customer | Account overview screen | external account, routing number, optional label, amount, and request UUID | attiva | src/frontend/templates/index.html:213 | action="/deposit" |
| 2 | Session cookies | Account overview screen | JWT token cookie | legge | src/frontend/frontend.py:275 | token = request.cookies.get(app.config['TOKEN_NAME']) |
| 3 | Account overview screen | Contacts API | new external account when label is supplied | chiama | src/frontend/frontend.py:364 | resp = requests.post(url=url, |
| 4 | Contact | Contacts API | existing contacts for duplicate validation | legge | src/accounts/contacts/contacts.py:181 | for contact in contacts_db.get_contacts(username): |
| 5 | Contacts API | Contact | new external contact row | scrive | src/accounts/contacts/contacts.py:134 | contacts_db.add_contact(contact_data) |
| 6 | Account overview screen | Transaction write API | authenticated POST /transactions deposit payload | chiama | src/frontend/frontend.py:334 | resp = requests.post(url=app.config["TRANSACTIONS_URI"] |
| 7 | Duplicate transaction cache | Transaction write API | duplicate UUID check | legge | src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterController.java:150 | this.cache.asMap().containsKey(transaction.getRequestUuid()) |
| 8 | Transaction write API | Transaction | validated external deposit row | scrive | src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterController.java:171 | transactionRepository.save(transaction); |
| 9 | Transaction write API | Duplicate transaction cache | processed request UUID and transaction ID | scrive | src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterController.java:172 | this.cache.put(transaction.getRequestUuid(), |

### Monolith transaction submission

| field | value |
| --- | --- |
| area | pagamenti e abbonamenti |
| types | funzionale |
| nodes | Account overview screen, Monolith ledger API, Monolith ledger cache, Transaction |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Account overview screen | posts transaction to monolith POST /transactions |

**Effects**

| kind | node | what |
| --- | --- | --- |
| scrive | Transaction | transaction saved to monolith PostgreSQL ledger |
| scrive | Monolith ledger cache | request UUID cached for deduplication |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account overview screen | Monolith ledger API | authenticated POST /transactions routed via ledgermonolith config | chiama | src/ledgermonolith/config.yaml:31 | TRANSACTIONS_API_ADDR: "ledgermonolith-service |
| 2 | Monolith ledger cache | Monolith ledger API | duplicate request UUID check | legge | src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithController.java:248 | this.ledgerWriterCache.asMap().containsKey(transaction.getRequestUuid()) |
| 3 | Monolith ledger cache | Monolith ledger API | local cached balance for sender funds check | legge | src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithController.java:302 | AccountInfo info = ledgerReaderCache.get(accountId); |
| 4 | Monolith ledger API | Transaction | validated transaction row | scrive | src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithController.java:267 | transactionRepository.save(transaction); |
| 5 | Monolith ledger API | Monolith ledger cache | processed request UUID and transaction ID | scrive | src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithController.java:268 | this.ledgerWriterCache.put(transaction.getRequestUuid(), |

### Monolith balance and history lookup

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Account overview screen, Monolith ledger API, Monolith ledger cache, Transaction |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Account overview screen | requests balance and history from monolith endpoints |

**Effects**

| kind | node | what |
| --- | --- | --- |
| usa | Monolith ledger API | returns cached balance and transaction list |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Account overview screen | Monolith ledger API | GET /balances/{accountId} and GET /transactions/{accountId} via ledgermonolith config | chiama | src/ledgermonolith/config.yaml:32 | BALANCES_API_ADDR: "ledgermonolith-service |
| 2 | Transaction | Monolith ledger cache | balance sum and recent account transactions on cache miss | legge | src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerReaderCache.java:70 | Long balance = dbRepo.findBalance(accountId, localRoutingNum); |
| 3 | Monolith ledger cache | Monolith ledger API | cached AccountInfo with balance and transaction deque | legge | src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithController.java:339 | AccountInfo info = ledgerReaderCache.get(accountId); |

### Balance cache polling from ledger

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Transaction, Balance ledger poller, Balance cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Balance ledger poller | background thread wakes every POLL_MS milliseconds |

**Effects**

| kind | node | what |
| --- | --- | --- |
| scrive | Balance cache | cached balances updated for affected local accounts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Transaction | Balance ledger poller | latest transaction ID and new transactions since startingId | legge | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/LedgerReader.java:132 | Iterable<Transaction> transactionList = dbRepo.findLatest(startingId); |
| 2 | Balance ledger poller | Balance cache | incremental credit and debit balance updates via callback | scrive | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderController.java:91 | this.cache.put(fromId, prevBalance - amount); |

### Transaction history cache polling from ledger

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Transaction, History ledger poller, Transaction history cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | History ledger poller | background thread wakes every POLL_MS milliseconds |

**Effects**

| kind | node | what |
| --- | --- | --- |
| scrive | Transaction history cache | cached transaction histories updated and trimmed to HISTORY_LIMIT |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Transaction | History ledger poller | latest transaction ID and new transactions since startingId | legge | src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/LedgerReader.java:132 | Iterable<Transaction> transactionList = dbRepo.findLatest(startingId); |
| 2 | History ledger poller | Transaction history cache | new transaction prepended to cached account deque | scrive | src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryController.java:114 | tList.addFirst(transaction); |

### Monolith cache polling from ledger

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo, tecnico |
| nodes | Transaction, Monolith ledger poller, Monolith ledger cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Monolith ledger poller | background thread wakes every POLL_MS milliseconds |

**Effects**

| kind | node | what |
| --- | --- | --- |
| scrive | Monolith ledger cache | combined AccountInfo cache updated for affected local accounts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Transaction | Monolith ledger poller | latest transaction ID and new transactions since startingId | legge | src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerReader.java:132 | Iterable<Transaction> transactionList = dbRepo.findLatest(startingId); |
| 2 | Monolith ledger poller | Monolith ledger cache | updated AccountInfo with new balance and transaction list | scrive | src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithController.java:178 | this.ledgerReaderCache.put(accountId, info); |

### Accounts database initialization and demo seeding

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Google Kubernetes, Accounts database seeder, User, Contact |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Google Kubernetes | starts accounts-db container with empty data volume |

**Effects**

| kind | node | what |
| --- | --- | --- |
| scrive | User | demo users testuser, alice, bob, and eve seeded |
| scrive | Contact | demo contacts and External Bank account seeded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Google Kubernetes | Accounts database seeder | PostgreSQL container initialization trigger | attiva | src/accounts/accounts-db/Dockerfile:18 | /docker-entrypoint-initdb.d/ |
| 2 | Accounts database seeder | User | users table schema and demo customer rows | scrive | src/accounts/accounts-db/initdb/1-load-testdata.sh:38 | INSERT INTO users VALUES |
| 3 | Accounts database seeder | Contact | contacts table schema and mutual/external demo contacts | scrive | src/accounts/accounts-db/initdb/1-load-testdata.sh:56 | INSERT INTO contacts VALUES |

### Ledger database initialization and demo seeding

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Google Kubernetes, Ledger database seeder, Transaction |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Google Kubernetes | starts ledger-db container with empty data volume |

**Effects**

| kind | node | what |
| --- | --- | --- |
| scrive | Transaction | demo transaction history seeded for demo accounts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Google Kubernetes | Ledger database seeder | PostgreSQL container initialization trigger | attiva | src/ledger/ledger-db/Dockerfile:21 | /docker-entrypoint-initdb.d/ |
| 2 | Ledger database seeder | Transaction | append-only TRANSACTIONS schema and generated demo deposits and payments | scrive | src/ledger/ledger-db/initdb/1_create_transactions.sh:46 | INSERT INTO TRANSACTIONS |

### Service health and readiness probing

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Google Kubernetes, Frontend health and metadata routes, User service probes, Contacts service probes, Balance API, Transaction write API, Transaction history API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Google Kubernetes | kubelet periodically probes each service container |

**Effects**

| kind | node | what |
| --- | --- | --- |
| usa | Google Kubernetes | marks pods ready or restarts unhealthy containers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Google Kubernetes | Frontend health and metadata routes | HTTP liveness and readiness probe GET /ready | chiama | kubernetes-manifests/frontend.yaml:107 | path: /ready |
| 2 | Google Kubernetes | User service probes | HTTP readiness probe GET /ready | chiama | kubernetes-manifests/userservice.yaml:91 | path: /ready |
| 3 | Google Kubernetes | Contacts service probes | HTTP readiness probe GET /ready | chiama | kubernetes-manifests/contacts.yaml:84 | path: /ready |
| 4 | Google Kubernetes | Balance API | HTTP readiness GET /ready and liveness GET /healthy | chiama | kubernetes-manifests/balance-reader.yaml:95 | path: /healthy |
| 5 | Google Kubernetes | Transaction write API | HTTP startup and readiness probe GET /ready | chiama | kubernetes-manifests/ledger-writer.yaml:94 | path: /ready |
| 6 | Google Kubernetes | Transaction history API | HTTP readiness GET /ready and liveness GET /healthy | chiama | kubernetes-manifests/transaction-history.yaml:99 | path: /healthy |

### Distributed trace and metric export

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | Web frontend, User service, Contacts service, Balance reader, Ledger writer, Transaction history, Ledger monolith, Google Stackdriver |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Web frontend | exports traces when ENABLE_TRACING is true |
| avvio di un processo | Balance reader | exports metrics when ENABLE_METRICS is not false |

**Effects**

| kind | node | what |
| --- | --- | --- |
| scrive | Google Stackdriver | stores distributed traces and JVM/cache metrics |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Web frontend | Google Stackdriver | OpenTelemetry Cloud Trace spans | scrive | src/frontend/frontend.py:729 | cloud_trace_exporter = CloudTraceSpanExporter() |
| 2 | User service | Google Stackdriver | OpenTelemetry Cloud Trace spans | scrive | src/accounts/userservice/userservice.py:229 | cloud_trace_exporter = CloudTraceSpanExporter() |
| 3 | Contacts service | Google Stackdriver | OpenTelemetry Cloud Trace spans | scrive | src/accounts/contacts/contacts.py:204 | cloud_trace_exporter = CloudTraceSpanExporter() |
| 4 | Balance reader | Google Stackdriver | Micrometer Stackdriver metrics and Spring Cloud GCP traces | scrive | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderApplication.java:83 | StackdriverMeterRegistry.builder( |
| 5 | Ledger writer | Google Stackdriver | Micrometer Stackdriver metrics and Spring Cloud GCP traces | scrive | src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterApplication.java:90 | StackdriverMeterRegistry.builder( |
| 6 | Transaction history | Google Stackdriver | Micrometer Stackdriver metrics and Spring Cloud GCP traces | scrive | src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryApplication.java:83 | StackdriverMeterRegistry.builder( |
| 7 | Ledger monolith | Google Stackdriver | Spring Cloud GCP traces | scrive | src/ledgermonolith/src/main/resources/application.properties:19 | spring.sleuth.enabled = ${ENABLE_TRACING} |

### Cloud instance metadata discovery

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | Google Compute, Web frontend, Balance reader, Ledger writer, Transaction history, Ledger monolith |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Google Compute | services query instance metadata server on startup |

**Effects**

| kind | node | what |
| --- | --- | --- |
| usa | Web frontend | displays cluster and zone in footer and /whereami |
| usa | Balance reader | labels Stackdriver metrics with cluster and location |
| usa | Ledger monolith | configures GCS artifact bucket and environment config on VM boot |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Google Compute | Web frontend | GKE cluster name and node zone from metadata.google.internal | legge | src/frontend/frontend.py:691 | requests.get(metadata_url + 'instance/attributes/cluster-name' |
| 2 | Google Compute | Balance reader | GCP project ID, zone, and cluster name via MetadataConfig | legge | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderApplication.java:101 | MetadataConfig.getProjectId() |
| 3 | Google Compute | Ledger writer | GCP project ID, zone, and cluster name via MetadataConfig | legge | src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterApplication.java:107 | MetadataConfig.getProjectId() |
| 4 | Google Compute | Transaction history | GCP project ID, zone, and cluster name via MetadataConfig | legge | src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryApplication.java:101 | MetadataConfig.getProjectId() |
| 5 | Google Compute | Ledger monolith | GCS bucket name and env-config custom metadata on VM startup | legge | src/ledgermonolith/init/install-script.sh:154 | http://metadata/computeMetadata/v1/instance/attributes/gcs-bucket |

### Browser frontend asset loading

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | tecnico |
| nodes | Browser, unpkg, Google Fonts, jQuery CDN |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Browser | loads external stylesheets and scripts declared in HTML templates |

**Effects**

| kind | node | what |
| --- | --- | --- |
| usa | Browser | renders styled pages and modal scripts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Browser | unpkg | Bootstrap Material Design CSS/JS and Popper.js | chiama | src/frontend/templates/shared/html_head.html:10 | https://unpkg.com/bootstrap-material-design@4.1.1 |
| 2 | Browser | Google Fonts | Roboto font and Material Icons stylesheets | chiama | src/frontend/templates/shared/html_head.html:12 | https://fonts.googleapis.com/css2?family=Roboto |
| 3 | Browser | jQuery CDN | jQuery 3.2.1 slim script | chiama | src/frontend/templates/shared/scripts.html:2 | https://code.jquery.com/jquery-3.2.1.slim.min.js |

### Synthetic load generation

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Load generator, Sign-in screen, Sign-up screen, Account overview screen |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Load generator | Locust spawns headless virtual users against FRONTEND_ADDR |

**Effects**

| kind | node | what |
| --- | --- | --- |
| chiama | Account overview screen | continuous synthetic banking traffic exercised across all services |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Load generator | Sign-in screen | simulated GET /login and POST /login requests | chiama | src/loadgenerator/locustfile.py:81 | self.client.get("/login" |
| 2 | Load generator | Sign-up screen | simulated GET /signup and POST /signup requests | chiama | src/loadgenerator/locustfile.py:49 | locust.client.post("/signup" |
| 3 | Load generator | Account overview screen | simulated GET /, GET /home, POST /deposit, POST /payment, and POST /logout requests | chiama | src/loadgenerator/locustfile.py:155 | self.client.post("/payment" |

### End-to-end UI verification

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Cloud Build, End-to-end UI tests, Sign-in screen, Sign-up screen, Account overview screen, Cloud Storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Cloud Build | runs skaffold verify against deployed frontend |

**Effects**

| kind | node | what |
| --- | --- | --- |
| scrive | Cloud Storage | stores screenshots on Cypress failure |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cloud Build | End-to-end UI tests | skaffold verify invocation with CYPRESS_baseUrl | attiva | .github/cloudbuild/ci-pr.yaml:80 | skaffold verify --build-artifacts=/workspace/artifacts.json |
| 2 | End-to-end UI tests | Sign-in screen | Cypress login page visits and POST /login requests | chiama | .github/workflows/ui-tests/cypress/support/commands.js:39 | url: '/login' |
| 3 | End-to-end UI tests | Sign-up screen | Cypress /signup registration specs | chiama | .github/workflows/ui-tests/cypress/support/commands.js:54 | cy.visit('/signup') |
| 4 | End-to-end UI tests | Account overview screen | Cypress home, deposit, and transfer specs | chiama | .github/workflows/ui-tests/cypress/integration/home_page_spec.js:19 | cy.visit('/') |
| 5 | End-to-end UI tests | Cloud Storage | failure screenshots uploaded via gcloud storage cp | scrive | .github/workflows/ui-tests/run_for_env.sh:42 | gcloud storage cp -r /e2e/cypress/screenshots |

### Pull request build, test, and ephemeral deployment

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Cloud Build, Delivery pipeline, Cloud Storage, Cloud Artifact Registry, Google Kubernetes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Cloud Build | triggers ci-pr.yaml on pull request |

**Effects**

| kind | node | what |
| --- | --- | --- |
| scrive | Cloud Artifact Registry | PR container images pushed |
| chiama | Google Kubernetes | PR namespace deployed, verified, and deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Cloud Build | Delivery pipeline | PR trigger running license check, Skaffold build, unit tests, and deploy | attiva | .github/cloudbuild/ci-pr.yaml:46 | skaffold build --file-output=/workspace/artifacts.json |
| 2 | Cloud Storage | Delivery pipeline | cached Skaffold build layer archive | legge | .github/cloudbuild/ci-pr.yaml:40 | args: ['storage', 'cp', $_CACHE_URI, '/workspace/cache'] |
| 3 | Delivery pipeline | Cloud Artifact Registry | built microservice and database images | scrive | .github/cloudbuild/ci-pr.yaml:46 | --default-repo=$CONTAINER_REGISTRY |
| 4 | Delivery pipeline | Cloud Storage | updated Skaffold build cache | scrive | .github/cloudbuild/ci-pr.yaml:50 | args: ['storage', 'cp', '/workspace/$_CACHE',  $_CACHE_URI] |
| 5 | Delivery pipeline | Google Kubernetes | ephemeral PR namespace deployment and teardown | chiama | .github/cloudbuild/ci-pr.yaml:69 | skaffold deploy --namespace=$NAMESPACE |

### Manual release build and pull request

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Github Actions, Delivery pipeline, Cloud Artifact Registry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Maintainer | dispatches Manual Release Builder workflow |

**Effects**

| kind | node | what |
| --- | --- | --- |
| scrive | Cloud Artifact Registry | versioned release images pushed and release manifests committed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Github Actions | workflow_dispatch with release version and repo_prefix | attiva | .github/workflows/make-release.yaml:18 | workflow_dispatch: |
| 2 | Github Actions | Delivery pipeline | execution of docs/releasing/make-release.sh | chiama | .github/workflows/make-release.yaml:93 | bash ./docs/releasing/make-release.sh |
| 3 | Delivery pipeline | Cloud Artifact Registry | tagged release container images built by Skaffold | scrive | docs/releasing/make-release.sh:81 | skaffold build --file-output="artifacts.json" |

### Ledger monolith artifact build and VM deployment

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Delivery pipeline, Cloud Storage, Google Compute, Ledger monolith |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Maintainer | runs make monolith |

**Effects**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Ledger monolith | ledgermonolith systemd service running on GCE VM |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Delivery pipeline | make monolith target with PROJECT_ID and ZONE | attiva | Makefile:40 | monolith: check-env |
| 2 | Delivery pipeline | Cloud Storage | packaged ledgermonolith.jar, init scripts, and ledger-db initdb files | scrive | src/ledgermonolith/scripts/build-artifacts.sh:44 | gcloud storage cp $CWD/../target/ledgermonolith-1.0.jar |
| 3 | Delivery pipeline | Google Compute | GCE VM creation with install-script.sh startup script | chiama | src/ledgermonolith/scripts/deploy-monolith.sh:60 | gcloud compute instances create ledgermonolith-service |
| 4 | Cloud Storage | Ledger monolith | monolith JAR, env config, and database init scripts pulled on VM boot | legge | src/ledgermonolith/init/install-script.sh:168 | gcloud storage cp --recursive gs://${GCS_PATH}/* ${MONOLITH_DIR} |

### Terraform configuration validation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Maintainer, Github Actions, Delivery pipeline |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Maintainer | pushes or opens PR on iac/ Terraform files |

**Effects**

| kind | node | what |
| --- | --- | --- |
| usa | Delivery pipeline | validates both Terraform sample configurations |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Maintainer | Github Actions | push or pull request touching iac/ Terraform samples | attiva | .github/workflows/terraform-validate-ci.yaml:21 | 'iac/tf-anthos-gke/**' |
| 2 | Github Actions | Delivery pipeline | terraform init -backend=false and terraform validate | chiama | .github/workflows/terraform-validate-ci.yaml:48 | terraform validate |

### Transaction data consistency across ledger and caches

| field | value |
| --- | --- |
| area | esercizio |
| types | dati |
| nodes | Transaction, Balance cache, Transaction history cache, Monolith ledger cache |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | Transaction | new transaction committed to ledger-db |

**Effects**

| kind | node | what |
| --- | --- | --- |
| scrive | Balance cache | balance cache reflects committed ledger state |
| scrive | Transaction history cache | history cache reflects committed ledger state |
| scrive | Monolith ledger cache | monolith cache reflects committed ledger state |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Transaction | Balance cache | account balance derived from TRANSACTIONS rows | stessa informazione | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceCache.java:62 | dbRepo.findBalance(accountId, localRoutingNum) |
| 2 | Transaction | Transaction history cache | recent account transactions mirrored from TRANSACTIONS rows | stessa informazione | src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionCache.java:70 | dbRepo.findForAccount(accountId, |
| 3 | Transaction | Monolith ledger cache | combined AccountInfo mirrored from TRANSACTIONS rows | stessa informazione | src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerReaderCache.java:70 | Long balance = dbRepo.findBalance(accountId, localRoutingNum); |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | yes |
| dati dell'utente | no |
| integrazioni esterne | yes |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| maven-parent | . | pom.xml |
| python-package | src/frontend | src/frontend/pyproject.toml |
| python-package | src/accounts/userservice | src/accounts/userservice/pyproject.toml |
| python-package | src/accounts/contacts | src/accounts/contacts/pyproject.toml |
| python-package | src/loadgenerator | src/loadgenerator/pyproject.toml |
| maven-artifact | src/ledger/balancereader | src/ledger/balancereader/pom.xml |
| maven-artifact | src/ledger/ledgerwriter | src/ledger/ledgerwriter/pom.xml |
| maven-artifact | src/ledger/transactionhistory | src/ledger/transactionhistory/pom.xml |
| maven-artifact | src/ledgermonolith | src/ledgermonolith/pom.xml |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies |
| --- | --- | --- | --- | --- | --- | --- | --- |
| bank-of-anthos | . | maven | pom.xml |  | java, xml, yaml, shell, hcl | `[{"tool": "maven", "version": "3.9.16", "declared_in": ".mvn/wrapper/maven-wrapper.properties:15"}]` | maven, jib, jacoco, skaffold, kustomize, kubernetes, istio, terraform, cloud-build, cloud-deploy, github-actions, make, bash |
| frontend | src/frontend | uv | src/frontend/pyproject.toml | src/frontend/uv.lock | python, markup, javascript, css | `[{"tool": "python", "version": ">=3.14 (3.14.7-slim in Dockerfile)", "declared_in": "src/frontend/pyproject.toml:18"}]` | python, uv, flask, jinja2, requests, urllib3, pyjwt, cryptography, gunicorn, google-auth, opentelemetry, google-cloud-trace, bootstrap-material-design, jquery, popper.js, pylint, docker, kubernetes, kustomize, skaffold |
| userservice | src/accounts/userservice | uv | src/accounts/userservice/pyproject.toml | src/accounts/userservice/uv.lock | python | `[{"tool": "python", "version": ">=3.14 (3.14.7-slim in Dockerfile)", "declared_in": "src/accounts/userservice/pyproject.toml:18"}]` | python, uv, flask, jinja2, sqlalchemy, psycopg2, bcrypt, bleach, pyjwt, cryptography, pycryptodome, rsa, requests, urllib3, gunicorn, google-auth, grpcio, google-cloud-trace, opentelemetry, postgresql, sqlite, pytest, pytest-cov, unittest, pylint, docker, kubernetes, kustomize, skaffold |
| contacts | src/accounts/contacts | uv | src/accounts/contacts/pyproject.toml | src/accounts/contacts/uv.lock | python | `[{"tool": "python", "version": ">=3.14 (3.14.7-slim in Dockerfile)", "declared_in": "src/accounts/contacts/pyproject.toml:18"}]` | python, uv, flask, jinja2, sqlalchemy, psycopg2, bcrypt, bleach, pyjwt, cryptography, pycryptodome, rsa, requests, urllib3, gunicorn, google-auth, grpcio, google-cloud-trace, opentelemetry, postgresql, sqlite, pytest, pytest-cov, unittest, pylint, docker, kubernetes, kustomize, skaffold |
| accounts-db | src/accounts/accounts-db | docker | src/accounts/accounts-db/Dockerfile |  | sql, shell | `[{"tool": "postgresql", "version": "16.15-alpine", "declared_in": "src/accounts/accounts-db/Dockerfile:15"}]` | postgresql, docker, bash, kubernetes, kustomize, skaffold |
| balancereader | src/ledger/balancereader | maven | src/ledger/balancereader/pom.xml |  | java | `[{"tool": "java", "version": "17", "declared_in": "src/ledger/balancereader/pom.xml:35"}]` | java, maven, spring-boot, spring-web, spring-data-jpa, hibernate, spring-boot-actuator, spring-cloud-gcp, micrometer, stackdriver, log4j2, postgresql, guava, jackson, lettuce, java-jwt, jib, junit5, mockito, checkstyle, jacoco, kubernetes, kustomize, skaffold |
| ledgerwriter | src/ledger/ledgerwriter | maven | src/ledger/ledgerwriter/pom.xml |  | java | `[{"tool": "java", "version": "17", "declared_in": "src/ledger/ledgerwriter/pom.xml:35"}]` | java, maven, spring-boot, spring-web, spring-data-jpa, hibernate, spring-boot-actuator, spring-cloud-gcp, micrometer, stackdriver, log4j2, postgresql, guava, jackson, lettuce, java-jwt, jib, junit5, mockito, checkstyle, jacoco, kubernetes, kustomize, skaffold |
| transactionhistory | src/ledger/transactionhistory | maven | src/ledger/transactionhistory/pom.xml |  | java | `[{"tool": "java", "version": "17", "declared_in": "src/ledger/transactionhistory/pom.xml:35"}]` | java, maven, spring-boot, spring-web, spring-data-jpa, hibernate, spring-boot-actuator, spring-cloud-gcp, micrometer, stackdriver, log4j2, postgresql, guava, jackson, lettuce, java-jwt, jib, junit5, mockito, checkstyle, jacoco, kubernetes, kustomize, skaffold |
| ledger-db | src/ledger/ledger-db | docker | src/ledger/ledger-db/Dockerfile |  | sql, shell | `[{"tool": "postgresql", "version": "16.15-alpine", "declared_in": "src/ledger/ledger-db/Dockerfile:15"}]` | postgresql, docker, bash, kubernetes, kustomize, skaffold |
| ledgermonolith | src/ledgermonolith | maven | src/ledgermonolith/pom.xml |  | java, shell | `[{"tool": "java", "version": "17", "declared_in": "src/ledgermonolith/pom.xml:35"}]` | java, maven, spring-boot, spring-web, spring-data-jpa, hibernate, spring-boot-actuator, spring-cloud-gcp, log4j2, postgresql, guava, jackson, lettuce, java-jwt, jib, junit5, mockito, checkstyle, jacoco, bash, gcloud, gcs, systemd, gce |
| loadgenerator | src/loadgenerator | uv | src/loadgenerator/pyproject.toml | src/loadgenerator/uv.lock | python | `[{"tool": "python", "version": ">=3.14 (3.14.7-slim in Dockerfile)", "declared_in": "src/loadgenerator/pyproject.toml:20"}]` | python, uv, locust, gevent, docker, kubernetes, kustomize, skaffold |
|  | .github/workflows/ui-tests | cypress | .github/workflows/ui-tests/cypress.config.js |  | javascript, shell | `[{"tool": "cypress", "version": "13.17.0", "declared_in": ".github/workflows/ui-tests/Dockerfile:12"}]` | cypress, docker, bash, kubectl, gcloud, skaffold |

## 7. Edges between modules

| kind | from | to | declared_in |
| --- | --- | --- | --- |
| maven-module | bank-of-anthos | ledgerwriter | pom.xml:29 |
| maven-module | bank-of-anthos | transactionhistory | pom.xml:30 |
| maven-module | bank-of-anthos | balancereader | pom.xml:31 |
| maven-module | bank-of-anthos | ledgermonolith | pom.xml:32 |
| skaffold-requires | bank-of-anthos | frontend | skaffold.yaml:27 |
| skaffold-requires | bank-of-anthos | contacts | src/accounts/skaffold.yaml:25 |
| skaffold-requires | bank-of-anthos | userservice | src/accounts/skaffold.yaml:28 |
| skaffold-requires | bank-of-anthos | loadgenerator | skaffold.yaml:30 |
| skaffold-requires | bank-of-anthos | accounts-db | skaffold.yaml:33 |
| skaffold-requires | bank-of-anthos | ledger-db | skaffold.yaml:36 |
| skaffold-verify | bank-of-anthos | .github/workflows/ui-tests | skaffold-e2e.yaml:21 |
| http | frontend | userservice | src/frontend/frontend.py:664 |
| http | frontend | contacts | src/frontend/frontend.py:672 |
| http | frontend | balancereader | src/frontend/frontend.py:666 |
| http | frontend | ledgerwriter | src/frontend/frontend.py:662 |
| http | frontend | transactionhistory | src/frontend/frontend.py:668 |
| http-optional | frontend | ledgermonolith | src/ledgermonolith/config.yaml:31 |
| http | ledgerwriter | balancereader | src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterController.java:86 |
| http | loadgenerator | frontend | src/loadgenerator/Dockerfile:49 |
| http-e2e | .github/workflows/ui-tests | frontend | .github/workflows/ui-tests/run_for_env.sh:36 |
| sql | userservice | accounts-db | src/accounts/userservice/userservice.py:245 |
| sql | contacts | accounts-db | src/accounts/contacts/contacts.py:220 |
| sql | balancereader | ledger-db | kubernetes-manifests/ledger-db.yaml:21 |
| sql | ledgerwriter | ledger-db | kubernetes-manifests/ledger-db.yaml:21 |
| sql | transactionhistory | ledger-db | kubernetes-manifests/ledger-db.yaml:21 |
| sql | ledgermonolith | ledger-db | src/ledgermonolith/scripts/build-artifacts.sh:49 |

## 8. External services and projects

| name | type | declared_in | registry | used_by | url |
| --- | --- | --- | --- | --- | --- |
|  | database | src/accounts/accounts-db/Dockerfile:15, src/ledger/ledger-db/Dockerfile:15, src/accounts/userservice/pyproject.toml:49, src/ledger/balancereader/pom.xml:134 | postgresql | src/accounts/userservice/db.py::UserDb, src/accounts/contacts/db.py::ContactsDb, src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/TransactionRepository.java, src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/TransactionRepository.java, src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionRepository.java, src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/TransactionRepository.java |  |
|  | servizio o API | src/frontend/pyproject.toml:28, src/accounts/userservice/pyproject.toml:43, src/accounts/contacts/pyproject.toml:43, src/ledger/balancereader/pom.xml:93, src/ledger/balancereader/pom.xml:101, src/ledger/ledgerwriter/pom.xml:93, src/ledger/ledgerwriter/pom.xml:101, src/ledger/transactionhistory/pom.xml:93, src/ledger/transactionhistory/pom.xml:101, src/ledgermonolith/pom.xml:82 | google-stackdriver | src/frontend/frontend.py::create_app, src/accounts/userservice/userservice.py::create_app, src/accounts/contacts/contacts.py::create_app, src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderApplication.java::stackdriver, src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterApplication.java::stackdriver, src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryApplication.java::stackdriver, src/ledgermonolith/src/main/resources/application.properties:19 |  |
|  | altro | src/frontend/frontend.py:684, src/ledgermonolith/scripts/deploy-monolith.sh:60, src/ledgermonolith/init/install-script.sh:154 | gcp.gce | src/frontend/frontend.py::create_app, src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderApplication.java::stackdriver, src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterApplication.java::stackdriver, src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryApplication.java::stackdriver, src/ledgermonolith/init/install-script.sh | http://metadata.google.internal/computeMetadata/v1/ |
| External OAuth client | servizio o API | src/frontend/frontend.py:385, extras/apigee/README.md:11 |  | src/frontend/frontend.py::login_page, src/frontend/frontend.py::_auth_callback_helper |  |
|  | altro | Makefile:21, kubernetes-manifests/frontend.yaml:38, iac/tf-anthos-gke/gke.tf | gcp.gke | Makefile, .github/cloudbuild/ci-pr.yaml, .github/workflows/ui-tests/run_for_env.sh |  |
|  | servizio o API | .github/cloudbuild/ci-pr.yaml:40, src/ledgermonolith/scripts/build-artifacts.sh:44, .github/workflows/ui-tests/run_for_env.sh:42 | gcp.gcs | .github/cloudbuild/ci-pr.yaml, src/frontend/cloudbuild.yaml, src/accounts/cloudbuild.yaml, src/ledger/cloudbuild.yaml, src/ledgermonolith/scripts/build-artifacts.sh, src/ledgermonolith/init/install-script.sh, .github/workflows/ui-tests/run_for_env.sh |  |
|  | servizio o API | docs/releasing/make-release.sh:19, kubernetes-manifests/frontend.yaml:104, Makefile:30 | gcp.artifactregistry | Makefile, docs/releasing/make-release.sh, .github/cloudbuild/ci-pr.yaml |  |
|  | servizio o API | .github/cloudbuild/ci-pr.yaml:15, src/frontend/cloudbuild.yaml:15, src/accounts/cloudbuild.yaml:15, src/ledger/cloudbuild.yaml:15 | gcp.cloudbuild | .github/cloudbuild/ci-pr.yaml, src/frontend/cloudbuild.yaml, src/accounts/cloudbuild.yaml, src/ledger/cloudbuild.yaml |  |
|  | database | src/components/cloud-sql/kustomization.yaml, extras/cloudsql/README.md | gcp.sql | src/components/cloud-sql/accounts-db.yaml, src/components/cloud-sql/ledger-db.yaml |  |
|  | servizio o API | .github/workflows/make-release.yaml:15, .github/workflows/terraform-validate-ci.yaml:15 | github.actions | .github/workflows/make-release.yaml, .github/workflows/terraform-validate-ci.yaml |  |
| unpkg | servizio o API | src/frontend/templates/shared/html_head.html:10, src/frontend/templates/shared/scripts.html:3, src/frontend/templates/shared/scripts.html:4 |  | src/frontend/templates/shared/html_head.html, src/frontend/templates/shared/scripts.html | https://unpkg.com |
| Google Fonts | servizio o API | src/frontend/templates/shared/html_head.html:11, src/frontend/templates/shared/html_head.html:12, src/frontend/templates/shared/html_head.html:13 |  | src/frontend/templates/shared/html_head.html | https://fonts.googleapis.com |
| jQuery CDN | servizio o API | src/frontend/templates/shared/scripts.html:2 |  | src/frontend/templates/shared/scripts.html | https://code.jquery.com |
|  | servizio o API | src/frontend/Dockerfile:16, src/accounts/accounts-db/Dockerfile:15, src/ledger/balancereader/pom.xml:184, .github/workflows/ui-tests/Dockerfile:12 | docker-hub | src/frontend/Dockerfile, src/accounts/userservice/Dockerfile, src/accounts/contacts/Dockerfile, src/loadgenerator/Dockerfile, src/accounts/accounts-db/Dockerfile, src/ledger/ledger-db/Dockerfile, .github/workflows/ui-tests/Dockerfile |  |
| GitHub Container Registry | servizio o API | src/frontend/Dockerfile:17, src/accounts/userservice/Dockerfile:17, src/accounts/contacts/Dockerfile:17, src/loadgenerator/Dockerfile:17 |  | src/frontend/Dockerfile, src/accounts/userservice/Dockerfile, src/accounts/contacts/Dockerfile, src/loadgenerator/Dockerfile | https://ghcr.io |
| Maven Central | servizio o API | .mvn/wrapper/maven-wrapper.properties:15 |  | pom.xml, src/ledger/balancereader/pom.xml, src/ledger/ledgerwriter/pom.xml, src/ledger/transactionhistory/pom.xml, src/ledgermonolith/pom.xml | https://repo.maven.apache.org/maven2 |

## 9. Entry points

### route

| kind | module | method | path | handler | at | auth | literal |
| --- | --- | --- | --- | --- | --- | --- | --- |
|  | frontend | GET | /version | src/frontend/frontend.py::version | src/frontend/frontend.py:64 |  |  |
|  | frontend | GET | /ready | src/frontend/frontend.py::readiness | src/frontend/frontend.py:71 |  |  |
|  | frontend | GET | /whereami | src/frontend/frontend.py::whereami | src/frontend/frontend.py:78 |  |  |
|  | frontend | GET | / | src/frontend/frontend.py::root | src/frontend/frontend.py:86 | optional JWT token cookie |  |
|  | frontend | GET | /home | src/frontend/frontend.py::home | src/frontend/frontend.py:96 | JWT token cookie |  |
|  | frontend | POST | /payment | src/frontend/frontend.py::payment | src/frontend/frontend.py:203 | JWT token cookie |  |
|  | frontend | POST | /deposit | src/frontend/frontend.py::deposit | src/frontend/frontend.py:265 | JWT token cookie |  |
|  | frontend | GET | /login | src/frontend/frontend.py::login_page | src/frontend/frontend.py:373 |  |  |
|  | frontend | POST | /login | src/frontend/frontend.py::login | src/frontend/frontend.py:431 |  |  |
|  | frontend | GET | /consent | src/frontend/frontend.py::consent_page | src/frontend/frontend.py:479 | JWT token cookie |  |
|  | frontend | POST | /consent | src/frontend/frontend.py::consent | src/frontend/frontend.py:517 | JWT token cookie |  |
|  | frontend | GET | /signup | src/frontend/frontend.py::signup_page | src/frontend/frontend.py:556 |  |  |
|  | frontend | POST | /signup | src/frontend/frontend.py::signup | src/frontend/frontend.py:577 |  |  |
|  | frontend | POST | /logout | src/frontend/frontend.py::logout | src/frontend/frontend.py:603 |  |  |
| static files served by Flask | frontend | GET | /static/<path:filename> |  | src/frontend/frontend.py:59 |  | Flask(__name__) |
|  | userservice | GET | /version | src/accounts/userservice/userservice.py::version | src/accounts/userservice/userservice.py:52 |  |  |
|  | userservice | GET | /ready | src/accounts/userservice/userservice.py::readiness | src/accounts/userservice/userservice.py:59 |  |  |
|  | userservice | POST | /users | src/accounts/userservice/userservice.py::create_user | src/accounts/userservice/userservice.py:66 |  |  |
|  | userservice | GET | /login | src/accounts/userservice/userservice.py::login | src/accounts/userservice/userservice.py:162 |  |  |
|  | contacts | GET | /version | src/accounts/contacts/contacts.py::version | src/accounts/contacts/contacts.py:52 |  |  |
|  | contacts | GET | /ready | src/accounts/contacts/contacts.py::ready | src/accounts/contacts/contacts.py:59 |  |  |
|  | contacts | GET | /contacts/<username> | src/accounts/contacts/contacts.py::get_contacts | src/accounts/contacts/contacts.py:64 | bearer JWT matching username |  |
|  | contacts | POST | /contacts/<username> | src/accounts/contacts/contacts.py::add_contact | src/accounts/contacts/contacts.py:93 | bearer JWT matching username |  |
|  | balancereader | GET | /version | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderController.java::BalanceReaderController.version | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderController.java:106 |  |  |
|  | balancereader | GET | /ready | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderController.java::BalanceReaderController.readiness | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderController.java:116 |  |  |
|  | balancereader | GET | /healthy | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderController.java::BalanceReaderController.liveness | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderController.java:127 |  |  |
|  | balancereader | GET | /balances/{accountId} | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderController.java::BalanceReaderController.getBalance | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderController.java:147 | bearer JWT matching acct |  |
|  | ledgerwriter | GET | /version | src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterController.java::LedgerWriterController.version | src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterController.java:108 |  |  |
|  | ledgerwriter | GET | /ready | src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterController.java::LedgerWriterController.readiness | src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterController.java:118 |  |  |
|  | ledgerwriter | POST | /transactions | src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterController.java::LedgerWriterController.addTransaction | src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterController.java:132 | bearer JWT |  |
|  | transactionhistory | GET | /version | src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryController.java::TransactionHistoryController.version | src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryController.java:126 |  |  |
|  | transactionhistory | GET | /ready | src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryController.java::TransactionHistoryController.readiness | src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryController.java:136 |  |  |
|  | transactionhistory | GET | /healthy | src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryController.java::TransactionHistoryController.liveness | src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryController.java:147 |  |  |
|  | transactionhistory | GET | /transactions/{accountId} | src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryController.java::TransactionHistoryController.getTransactions | src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryController.java:166 | bearer JWT matching acct |  |
|  | ledgermonolith | GET | /version | src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithController.java::LedgerMonolithController.version | src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithController.java:187 |  |  |
|  | ledgermonolith | GET | /ready | src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithController.java::LedgerMonolithController.readiness | src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithController.java:197 |  |  |
|  | ledgermonolith | GET | /healthy | src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithController.java::LedgerMonolithController.liveness | src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithController.java:208 |  |  |
|  | ledgermonolith | POST | /transactions | src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithController.java::LedgerMonolithController.addTransaction | src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithController.java:230 | bearer JWT |  |
|  | ledgermonolith | GET | /balances/{accountId} | src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithController.java::LedgerMonolithController.getBalance | src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithController.java:321 | bearer JWT matching acct |  |
|  | ledgermonolith | GET | /transactions/{accountId} | src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithController.java::LedgerMonolithController.getTransactions | src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithController.java:365 | bearer JWT matching acct |  |

### page

| module | template | title | rendered_by | at | route | also | includes |
| --- | --- | --- | --- | --- | --- | --- | --- |
| frontend | src/frontend/templates/index.html | Bank of Anthos / CymbalBank; heading Checking Account | src/frontend/frontend.py::home | src/frontend/frontend.py:158 | /home | / | src/frontend/templates/shared/html_head.html, src/frontend/templates/shared/platform_banner.html, src/frontend/templates/shared/navigation.html, src/frontend/templates/shared/footer.html, src/frontend/templates/shared/scripts.html |
| frontend | src/frontend/templates/login.html | Bank of Anthos / CymbalBank; heading SIGN IN | src/frontend/frontend.py::login_page | src/frontend/frontend.py:415 | /login | / | src/frontend/templates/shared/html_head.html, src/frontend/templates/shared/platform_banner.html, src/frontend/templates/shared/navigation.html, src/frontend/templates/shared/footer.html, src/frontend/templates/shared/scripts.html |
| frontend | src/frontend/templates/signup.html | Bank of Anthos / CymbalBank; heading Register a new account | src/frontend/frontend.py::signup_page | src/frontend/frontend.py:568 | /signup |  | src/frontend/templates/shared/html_head.html, src/frontend/templates/shared/platform_banner.html, src/frontend/templates/shared/navigation.html, src/frontend/templates/shared/footer.html, src/frontend/templates/shared/scripts.html |
| frontend | src/frontend/templates/consent.html | Bank of Anthos / CymbalBank; heading Do you consent? | src/frontend/frontend.py::consent_page | src/frontend/frontend.py:497 | /consent |  | src/frontend/templates/shared/html_head.html, src/frontend/templates/shared/platform_banner.html, src/frontend/templates/shared/navigation.html, src/frontend/templates/shared/footer.html, src/frontend/templates/shared/scripts.html |

### partial

| module | template | used_by |
| --- | --- | --- |
| frontend | src/frontend/templates/shared/html_head.html | src/frontend/templates/index.html:19, src/frontend/templates/login.html:19, src/frontend/templates/signup.html:19, src/frontend/templates/consent.html:19 |
| frontend | src/frontend/templates/shared/platform_banner.html | src/frontend/templates/index.html:22, src/frontend/templates/login.html:22, src/frontend/templates/signup.html:22, src/frontend/templates/consent.html:22 |
| frontend | src/frontend/templates/shared/navigation.html | src/frontend/templates/index.html:23, src/frontend/templates/login.html:23, src/frontend/templates/signup.html:23, src/frontend/templates/consent.html:23 |
| frontend | src/frontend/templates/shared/footer.html | src/frontend/templates/index.html:374, src/frontend/templates/login.html:91, src/frontend/templates/signup.html:310, src/frontend/templates/consent.html:50 |
| frontend | src/frontend/templates/shared/scripts.html | src/frontend/templates/index.html:375, src/frontend/templates/login.html:92, src/frontend/templates/signup.html:311, src/frontend/templates/consent.html:51 |

### main

| kind | module | symbol | at | started_by |
| --- | --- | --- | --- | --- |
|  | frontend | src/frontend/frontend.py::create_app | src/frontend/frontend.py:55 | src/frontend/Dockerfile:49 |
|  | userservice | src/accounts/userservice/userservice.py::create_app | src/accounts/userservice/userservice.py:42 | src/accounts/userservice/Dockerfile:49 |
|  | contacts | src/accounts/contacts/contacts.py::create_app | src/accounts/contacts/contacts.py:42 | src/accounts/contacts/Dockerfile:48 |
|  | balancereader | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderApplication.java::BalanceReaderApplication.main | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderApplication.java:54 |  |
|  | ledgerwriter | src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterApplication.java::LedgerWriterApplication.main | src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterApplication.java:56 |  |
|  | transactionhistory | src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryApplication.java::TransactionHistoryApplication.main | src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryApplication.java:54 |  |
|  | ledgermonolith | src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithApplication.java::LedgerMonolithApplication.main | src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithApplication.java:48 | src/ledgermonolith/init/install-script.sh:118 |
|  | loadgenerator | src/loadgenerator/locustfile.py::WebsiteUser | src/loadgenerator/locustfile.py:210 | src/loadgenerator/Dockerfile:49 |
| container init script | accounts-db |  | src/accounts/accounts-db/initdb/1-load-testdata.sh:91 |  |
| container init script | ledger-db |  | src/ledger/ledger-db/initdb/1_create_transactions.sh:102 |  |

### background

| module | symbol | at | interval |
| --- | --- | --- | --- |
| balancereader | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/LedgerReader.java::LedgerReader.startWithCallback | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/LedgerReader.java:85 | POLL_MS (default 100ms) |
| transactionhistory | src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/LedgerReader.java::LedgerReader.startWithCallback | src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/LedgerReader.java:85 | POLL_MS (default 100ms) |
| ledgermonolith | src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerReader.java::LedgerReader.startWithCallback | src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerReader.java:85 | POLL_MS (default 100ms) |

### lifecycle

| kind | module | symbol | at |
| --- | --- | --- | --- |
| atexit | userservice | src/accounts/userservice/userservice.py::_shutdown | src/accounts/userservice/userservice.py:214 |
| atexit | contacts | src/accounts/contacts/contacts.py::_shutdown | src/accounts/contacts/contacts.py:189 |
| PreDestroy | balancereader | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderApplication.java::BalanceReaderApplication.destroy | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderApplication.java:71 |
| PreDestroy | ledgerwriter | src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterApplication.java::LedgerWriterApplication.destroy | src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterApplication.java:77 |
| PreDestroy | transactionhistory | src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryApplication.java::TransactionHistoryApplication.destroy | src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryApplication.java:70 |

### test

| module | at | runner |
| --- | --- | --- |
| userservice | src/accounts/userservice/tests/test_userservice.py:1 | pytest |
| userservice | src/accounts/userservice/tests/test_db.py:28 | pytest |
| contacts | src/accounts/contacts/tests/test_contacts.py:1 | pytest |
| contacts | src/accounts/contacts/tests/test_db.py:26 | pytest |
| balancereader | src/ledger/balancereader/src/test/java/anthos/samples/bankofanthos/balancereader/BalanceReaderControllerTest.java:47 | junit5 |
| ledgerwriter | src/ledger/ledgerwriter/src/test/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterControllerTest.java:49 | junit5 |
| ledgerwriter | src/ledger/ledgerwriter/src/test/java/anthos/samples/bankofanthos/ledgerwriter/TransactionValidatorTest.java:1 | junit5 |
| transactionhistory | src/ledger/transactionhistory/src/test/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryControllerTest.java:43 | junit5 |
| .github/workflows/ui-tests | .github/workflows/ui-tests/cypress/integration/home_page_spec.js:17 | cypress |
| .github/workflows/ui-tests | .github/workflows/ui-tests/cypress/integration/login_spec.js:42 | cypress |
| .github/workflows/ui-tests | .github/workflows/ui-tests/cypress/integration/create_spec.js:19 | cypress |
| .github/workflows/ui-tests | .github/workflows/ui-tests/cypress/integration/deposit_spec.js:20 | cypress |
| .github/workflows/ui-tests | .github/workflows/ui-tests/cypress/integration/transfer_spec.js:20 | cypress |

### workflow

| kind | module | at |
| --- | --- | --- |
| Cloud Build PR CI | bank-of-anthos | .github/cloudbuild/ci-pr.yaml:15 |
| Cloud Build delivery | frontend | src/frontend/cloudbuild.yaml:15 |
| Cloud Build delivery | bank-of-anthos | src/accounts/cloudbuild.yaml:15 |
| Cloud Build delivery | bank-of-anthos | src/ledger/cloudbuild.yaml:15 |
| GitHub Actions manual release | bank-of-anthos | .github/workflows/make-release.yaml:15 |
| GitHub Actions Terraform validation | bank-of-anthos | .github/workflows/terraform-validate-ci.yaml:15 |

## 10. Routes and their callers

| kind | module | method | path | caller | handler | note | through |
| --- | --- | --- | --- | --- | --- | --- | --- |
|  | frontend | GET | / | src/frontend/templates/shared/navigation.html:7 | src/frontend/frontend.py::root |  |  |
|  | frontend | POST | /logout | src/frontend/templates/shared/navigation.html:27 | src/frontend/frontend.py::logout |  |  |
|  | frontend | POST | /login | src/frontend/templates/login.html:54 | src/frontend/frontend.py::login | OAuth query parameters attached |  |
|  | frontend | POST | /login | src/frontend/templates/login.html:56 | src/frontend/frontend.py::login |  |  |
|  | frontend | GET | /signup | src/frontend/templates/login.html:82 | src/frontend/frontend.py::signup_page |  |  |
|  | frontend | GET | /login | src/frontend/templates/signup.html:28 | src/frontend/frontend.py::login_page |  |  |
|  | frontend | POST | /signup | src/frontend/templates/signup.html:39 | src/frontend/frontend.py::signup |  |  |
|  | frontend | POST | /deposit | src/frontend/templates/index.html:213 | src/frontend/frontend.py::deposit |  |  |
|  | frontend | POST | /payment | src/frontend/templates/index.html:302 | src/frontend/frontend.py::payment |  |  |
|  | frontend | POST | /consent | src/frontend/templates/consent.html:40 | src/frontend/frontend.py::consent | formaction with consent=true |  |
|  | frontend | POST | /consent | src/frontend/templates/consent.html:41 | src/frontend/frontend.py::consent | formaction with consent=false |  |
| redirect | frontend | GET | /login | src/frontend/frontend.py:105 | src/frontend/frontend.py::login_page |  |  |
| redirect | frontend | GET | /home | src/frontend/frontend.py:242 | src/frontend/frontend.py::home |  |  |
| redirect | frontend | GET | /home | src/frontend/frontend.py:252 | src/frontend/frontend.py::home |  |  |
| redirect | frontend | GET | /home | src/frontend/frontend.py:260 | src/frontend/frontend.py::home |  |  |
| redirect | frontend | GET | /home | src/frontend/frontend.py:309 | src/frontend/frontend.py::home |  |  |
| redirect | frontend | GET | /home | src/frontend/frontend.py:319 | src/frontend/frontend.py::home |  |  |
| redirect | frontend | GET | /home | src/frontend/frontend.py:324 | src/frontend/frontend.py::home |  |  |
| redirect via url_for('login') | frontend | GET | /login | src/frontend/frontend.py:390 | src/frontend/frontend.py::login_page |  |  |
| redirect via url_for('login') | frontend | GET | /login | src/frontend/frontend.py:395 | src/frontend/frontend.py::login_page |  |  |
| redirect via url_for('consent') | frontend | GET | /consent | src/frontend/frontend.py:401 | src/frontend/frontend.py::consent_page |  |  |
| redirect | frontend | GET | /home | src/frontend/frontend.py:411 | src/frontend/frontend.py::home |  |  |
| redirect via url_for('consent') | frontend | GET | /consent | src/frontend/frontend.py:459 | src/frontend/frontend.py::consent_page |  |  |
| redirect | frontend | GET | /home | src/frontend/frontend.py:466 | src/frontend/frontend.py::home |  |  |
| redirect via url_for('login') | frontend | GET | /login | src/frontend/frontend.py:474 | src/frontend/frontend.py::login_page |  |  |
| redirect via url_for('login') | frontend | GET | /login | src/frontend/frontend.py:509 | src/frontend/frontend.py::login_page |  |  |
| redirect | frontend | GET | /home | src/frontend/frontend.py:565 | src/frontend/frontend.py::home |  |  |
| redirect via url_for('login') | frontend | GET | /login | src/frontend/frontend.py:598 | src/frontend/frontend.py::login_page |  |  |
| redirect | frontend | GET | /login | src/frontend/frontend.py:609 | src/frontend/frontend.py::login_page |  |  |
|  | balancereader | GET | /balances/{accountId} | src/frontend/frontend.py:118 | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderController.java::BalanceReaderController.getBalance |  | src/frontend/api_call.py:45 |
|  | ledgermonolith | GET | /balances/{accountId} | src/frontend/frontend.py:118 | src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithController.java::LedgerMonolithController.getBalance | when BALANCES_API_ADDR points to ledgermonolith | src/frontend/api_call.py:45 |
|  | transactionhistory | GET | /transactions/{accountId} | src/frontend/frontend.py:124 | src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryController.java::TransactionHistoryController.getTransactions |  | src/frontend/api_call.py:45 |
|  | ledgermonolith | GET | /transactions/{accountId} | src/frontend/frontend.py:124 | src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithController.java::LedgerMonolithController.getTransactions | when HISTORY_API_ADDR points to ledgermonolith | src/frontend/api_call.py:45 |
|  | contacts | GET | /contacts/<username> | src/frontend/frontend.py:130 | src/accounts/contacts/contacts.py::get_contacts |  | src/frontend/api_call.py:45 |
|  | ledgerwriter | POST | /transactions | src/frontend/frontend.py:334 | src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterController.java::LedgerWriterController.addTransaction |  |  |
|  | ledgermonolith | POST | /transactions | src/frontend/frontend.py:334 | src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithController.java::LedgerMonolithController.addTransaction | when TRANSACTIONS_API_ADDR points to ledgermonolith |  |
|  | contacts | POST | /contacts/<username> | src/frontend/frontend.py:364 | src/accounts/contacts/contacts.py::add_contact |  |  |
|  | userservice | GET | /login | src/frontend/frontend.py:445 | src/accounts/userservice/userservice.py::login |  |  |
|  | userservice | POST | /users | src/frontend/frontend.py:587 | src/accounts/userservice/userservice.py::create_user |  |  |
|  | balancereader | GET | /balances/{accountId} | src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterController.java:215 | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderController.java::BalanceReaderController.getBalance |  |  |
|  | frontend | POST | /signup | src/loadgenerator/locustfile.py:49 | src/frontend/frontend.py::signup |  |  |
|  | frontend | GET | /login | src/loadgenerator/locustfile.py:81 | src/frontend/frontend.py::login_page |  |  |
|  | frontend | GET | /signup | src/loadgenerator/locustfile.py:92 | src/frontend/frontend.py::signup_page |  |  |
|  | frontend | GET | / | src/loadgenerator/locustfile.py:129 | src/frontend/frontend.py::root |  |  |
|  | frontend | GET | /home | src/loadgenerator/locustfile.py:140 | src/frontend/frontend.py::home |  |  |
|  | frontend | POST | /payment | src/loadgenerator/locustfile.py:155 | src/frontend/frontend.py::payment |  |  |
|  | frontend | POST | /deposit | src/loadgenerator/locustfile.py:173 | src/frontend/frontend.py::deposit |  |  |
|  | frontend | POST | /login | src/loadgenerator/locustfile.py:185 | src/frontend/frontend.py::login |  |  |
|  | frontend | POST | /logout | src/loadgenerator/locustfile.py:201 | src/frontend/frontend.py::logout |  |  |
| e2e test | frontend | GET | / | .github/workflows/ui-tests/cypress/integration/home_page_spec.js:19 | src/frontend/frontend.py::root |  |  |
| e2e test | frontend | GET | /login | .github/workflows/ui-tests/cypress/integration/create_spec.js:21 | src/frontend/frontend.py::login_page |  |  |
| e2e test | frontend | GET | /signup | .github/workflows/ui-tests/cypress/integration/create_spec.js:28 | src/frontend/frontend.py::signup_page |  |  |
| e2e test | frontend | GET | /login | .github/workflows/ui-tests/cypress/integration/login_spec.js:24 | src/frontend/frontend.py::login_page |  |  |
| e2e test | frontend | GET | /login | .github/workflows/ui-tests/cypress/integration/login_spec.js:76 | src/frontend/frontend.py::login_page |  |  |
| e2e test | frontend | GET | /signup | .github/workflows/ui-tests/cypress/integration/login_spec.js:79 | src/frontend/frontend.py::signup_page |  |  |
| e2e test | frontend | GET | /home | .github/workflows/ui-tests/cypress/integration/login_spec.js:100 | src/frontend/frontend.py::home |  |  |
| e2e test | frontend | GET | /home | .github/workflows/ui-tests/cypress/integration/deposit_spec.js:58 | src/frontend/frontend.py::home |  |  |
| e2e test | frontend | GET | /home | .github/workflows/ui-tests/cypress/integration/deposit_spec.js:100 | src/frontend/frontend.py::home |  |  |
| e2e test | frontend | GET | /home | .github/workflows/ui-tests/cypress/integration/deposit_spec.js:114 | src/frontend/frontend.py::home |  |  |
| e2e test | frontend | GET | /home | .github/workflows/ui-tests/cypress/integration/deposit_spec.js:148 | src/frontend/frontend.py::home |  |  |
| e2e test | frontend | GET | /home | .github/workflows/ui-tests/cypress/integration/transfer_spec.js:61 | src/frontend/frontend.py::home |  |  |
| e2e test | frontend | GET | /home | .github/workflows/ui-tests/cypress/integration/transfer_spec.js:66 | src/frontend/frontend.py::home |  |  |
| e2e test | frontend | GET | /home | .github/workflows/ui-tests/cypress/integration/transfer_spec.js:115 | src/frontend/frontend.py::home |  |  |
| e2e test | frontend | GET | /home | .github/workflows/ui-tests/cypress/integration/transfer_spec.js:127 | src/frontend/frontend.py::home |  |  |
| e2e test | frontend | GET | /home | .github/workflows/ui-tests/cypress/integration/transfer_spec.js:159 | src/frontend/frontend.py::home |  |  |
| e2e test | frontend | GET | /login | .github/workflows/ui-tests/cypress/support/commands.js:23 | src/frontend/frontend.py::login_page |  |  |
| e2e test | frontend | POST | /login | .github/workflows/ui-tests/cypress/support/commands.js:37 | src/frontend/frontend.py::login |  |  |
| e2e test | frontend | GET | /signup | .github/workflows/ui-tests/cypress/support/commands.js:54 | src/frontend/frontend.py::signup_page |  |  |
| e2e test | frontend | POST | /payment | .github/workflows/ui-tests/cypress/support/commands.js:123 | src/frontend/frontend.py::payment |  |  |
| k8s livenessProbe | frontend | GET | /ready | kubernetes-manifests/frontend.yaml:107 | src/frontend/frontend.py::readiness |  |  |
| k8s readinessProbe | frontend | GET | /ready | kubernetes-manifests/frontend.yaml:115 | src/frontend/frontend.py::readiness |  |  |
| k8s readinessProbe | userservice | GET | /ready | kubernetes-manifests/userservice.yaml:91 | src/accounts/userservice/userservice.py::readiness |  |  |
| k8s readinessProbe | contacts | GET | /ready | kubernetes-manifests/contacts.yaml:84 | src/accounts/contacts/contacts.py::ready |  |  |
| k8s livenessProbe | balancereader | GET | /healthy | kubernetes-manifests/balance-reader.yaml:95 | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderController.java::BalanceReaderController.liveness |  |  |
| k8s readinessProbe | balancereader | GET | /ready | kubernetes-manifests/balance-reader.yaml:103 | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderController.java::BalanceReaderController.readiness |  |  |
| k8s startupProbe | balancereader | GET | /healthy | kubernetes-manifests/balance-reader.yaml:127 | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderController.java::BalanceReaderController.liveness |  |  |
| k8s readinessProbe | ledgerwriter | GET | /ready | kubernetes-manifests/ledger-writer.yaml:94 | src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterController.java::LedgerWriterController.readiness |  |  |
| k8s startupProbe | ledgerwriter | GET | /ready | kubernetes-manifests/ledger-writer.yaml:118 | src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterController.java::LedgerWriterController.readiness |  |  |
| k8s livenessProbe | transactionhistory | GET | /healthy | kubernetes-manifests/transaction-history.yaml:99 | src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryController.java::TransactionHistoryController.liveness |  |  |
| k8s readinessProbe | transactionhistory | GET | /ready | kubernetes-manifests/transaction-history.yaml:107 | src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryController.java::TransactionHistoryController.readiness |  |  |
| k8s startupProbe | transactionhistory | GET | /healthy | kubernetes-manifests/transaction-history.yaml:131 | src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryController.java::TransactionHistoryController.liveness |  |  |

## 11. Calls to external services

| method | path | to | what | caller |
| --- | --- | --- | --- | --- |
| POST | {redirect_uri} | External OAuth client | posts OAuth state and customer JWT id_token to registered redirect_uri | src/frontend/frontend.py:541 |
| GET | /computeMetadata/v1/instance/attributes/cluster-name | gcp.gce | reads GKE cluster name from GCP metadata server at startup | src/frontend/frontend.py:691 |
| GET | /computeMetadata/v1/instance/zone | gcp.gce | reads GKE node zone from GCP metadata server at startup | src/frontend/frontend.py:707 |
|  |  | google-stackdriver | exports OpenTelemetry trace spans to Cloud Trace when ENABLE_TRACING is true | src/frontend/frontend.py:729 |
|  |  | google-stackdriver | exports OpenTelemetry trace spans to Cloud Trace when ENABLE_TRACING is true | src/accounts/userservice/userservice.py:229 |
|  |  | google-stackdriver | exports OpenTelemetry trace spans to Cloud Trace when ENABLE_TRACING is true | src/accounts/contacts/contacts.py:204 |
|  |  | google-stackdriver | exports Micrometer JVM and Guava cache metrics to Stackdriver | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderApplication.java:83 |
|  |  | gcp.gce | queries GCP metadata server for project ID, zone, and cluster name via MetadataConfig | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderApplication.java:101 |
|  |  | google-stackdriver | exports Micrometer JVM and Guava cache metrics to Stackdriver | src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterApplication.java:90 |
|  |  | gcp.gce | queries GCP metadata server for project ID, zone, and cluster name via MetadataConfig | src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterApplication.java:107 |
|  |  | google-stackdriver | exports Micrometer JVM and Guava cache metrics to Stackdriver | src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryApplication.java:83 |
|  |  | gcp.gce | queries GCP metadata server for project ID, zone, and cluster name via MetadataConfig | src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryApplication.java:101 |
|  |  | google-stackdriver | enables Spring Cloud GCP trace export when ENABLE_TRACING is true | src/ledgermonolith/src/main/resources/application.properties:19 |
| GET | /bootstrap-material-design@4.1.1/dist/css/bootstrap-material-design.min.css | unpkg | browser loads Bootstrap Material Design CSS | src/frontend/templates/shared/html_head.html:10 |
| GET | /popper.js@1.12.6/dist/umd/popper.js | unpkg | browser loads Popper.js | src/frontend/templates/shared/scripts.html:3 |
| GET | /bootstrap-material-design@4.1.1/dist/js/bootstrap-material-design.js | unpkg | browser loads Bootstrap Material Design JS | src/frontend/templates/shared/scripts.html:4 |
| GET | /css2?family=Roboto:wght@400;500;700&display=swap | Google Fonts | browser loads Roboto font stylesheet | src/frontend/templates/shared/html_head.html:12 |
| GET | /icon?family=Material+Icons | Google Fonts | browser loads Material Icons stylesheet | src/frontend/templates/shared/html_head.html:13 |
| GET | /jquery-3.2.1.slim.min.js | jQuery CDN | browser loads jQuery slim | src/frontend/templates/shared/scripts.html:2 |
| GET | /computeMetadata/v1/instance/attributes/gcs-bucket | gcp.gce | VM startup script reads gcs-bucket custom metadata | src/ledgermonolith/init/install-script.sh:154 |
| GET | /computeMetadata/v1/instance/attributes/env-config | gcp.gce | VM startup script reads optional env-config custom metadata | src/ledgermonolith/init/install-script.sh:172 |
|  |  | gcp.gcs | VM startup script pulls ledgermonolith JAR, env config, and initdb scripts | src/ledgermonolith/init/install-script.sh:168 |
|  |  | gcp.gcs | uploads packaged ledgermonolith JAR, init scripts, and ledger-db initdb scripts | src/ledgermonolith/scripts/build-artifacts.sh:44 |
|  |  | gcp.gce | provisions GCE VM ledgermonolith-service | src/ledgermonolith/scripts/deploy-monolith.sh:60 |
|  |  | gcp.gcs | uploads Cypress failure screenshots to artifacts bucket | .github/workflows/ui-tests/run_for_env.sh:42 |
|  |  | gcp.gcs | downloads and re-uploads Skaffold build cache | .github/cloudbuild/ci-pr.yaml:40 |
|  |  | gcp.artifactregistry | pushes PR service container images | .github/cloudbuild/ci-pr.yaml:46 |
|  |  | gcp.gke | deploys ephemeral PR namespace and tears it down | .github/cloudbuild/ci-pr.yaml:69 |
|  |  | gcp.artifactregistry | builds and pushes versioned release container images | docs/releasing/make-release.sh:81 |
|  |  | docker-hub | pulls python:3.14.7-slim base image at build | src/frontend/Dockerfile:16 |
|  |  | GitHub Container Registry | pulls ghcr.io/astral-sh/uv:latest at build | src/frontend/Dockerfile:17 |
|  |  | docker-hub | pulls postgres:16.15-alpine base image at build | src/accounts/accounts-db/Dockerfile:15 |
|  |  | docker-hub | Jib pulls eclipse-temurin:17.0.4.1_1-jre-alpine base image at build | src/ledger/balancereader/pom.xml:184 |
|  |  | docker-hub | pulls cypress/included:13.17.0 base image at build | .github/workflows/ui-tests/Dockerfile:12 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads | through |
| --- | --- | --- | --- | --- | --- | --- |
| accounts-db/users | PostgreSQL table | src/accounts/accounts-db/initdb/0-accounts-schema.sql:17, src/accounts/userservice/db.py:34 | entità | src/accounts/userservice/db.py::UserDb.add_user, src/accounts/accounts-db/initdb/1-load-testdata.sh:38, src/accounts/accounts-db/initdb/1-load-testdata.sql:18 | src/accounts/userservice/db.py::UserDb.get_user, src/accounts/userservice/db.py::UserDb.generate_accountid | `{"writes": ["src/accounts/userservice/userservice.py::create_user"], "reads": ["src/accounts/userservice/userservice.py::create_user", "src/accounts/userservice/userservice.py::login"]}` |
| accounts-db/contacts | PostgreSQL table | src/accounts/accounts-db/initdb/0-accounts-schema.sql:36, src/accounts/contacts/db.py:34 | entità | src/accounts/contacts/db.py::ContactsDb.add_contact, src/accounts/accounts-db/initdb/1-load-testdata.sh:47, src/accounts/accounts-db/initdb/1-load-testdata.sh:56, src/accounts/accounts-db/initdb/1-load-testdata.sql:25 | src/accounts/contacts/db.py::ContactsDb.get_contacts | `{"writes": ["src/accounts/contacts/contacts.py::add_contact"], "reads": ["src/accounts/contacts/contacts.py::get_contacts", "src/accounts/contacts/contacts.py::_check_contact_allowed"]}` |
| ledger-db/TRANSACTIONS | PostgreSQL append-only table (update and delete blocked by rules) | src/ledger/ledger-db/initdb/0_init_tables.sql:15, src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/Transaction.java:39, src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/Transaction.java:38, src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/Transaction.java:35, src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/Transaction.java:39 | entità | src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterController.java::LedgerWriterController.addTransaction, src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithController.java::LedgerMonolithController.addTransaction, src/ledger/ledger-db/initdb/1_create_transactions.sh:46 | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/TransactionRepository.java::TransactionRepository.findBalance, src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/TransactionRepository.java::TransactionRepository.findLatest, src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/TransactionRepository.java::TransactionRepository.latestTransactionId, src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionRepository.java::TransactionRepository.findForAccount, src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionRepository.java::TransactionRepository.findLatest, src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionRepository.java::TransactionRepository.latestTransactionId, src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/TransactionRepository.java::TransactionRepository.findBalance, src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/TransactionRepository.java::TransactionRepository.findForAccount, src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/TransactionRepository.java::TransactionRepository.findLatest, src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/TransactionRepository.java::TransactionRepository.latestTransactionId |  |
| cookies/token | browser cookie holding RS256 JWT | src/frontend/frontend.py:678 | entità | src/frontend/frontend.py::_login_helper, src/frontend/frontend.py::logout | src/frontend/frontend.py::root, src/frontend/frontend.py::home, src/frontend/frontend.py::payment, src/frontend/frontend.py::deposit, src/frontend/frontend.py::_submit_transaction, src/frontend/frontend.py::_add_contact, src/frontend/frontend.py::login_page, src/frontend/frontend.py::consent_page, src/frontend/frontend.py::consent, src/frontend/frontend.py::signup_page |  |
| cookies/consented | browser cookie recording OAuth consent | src/frontend/frontend.py:679 | entità | src/frontend/frontend.py::consent, src/frontend/frontend.py::logout | src/frontend/frontend.py::consent_page |  |
| memory/balance-cache | Guava LoadingCache<String, Long> | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceCache.java:53 | entità | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderController.java:91, src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderController.java:96 | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderController.java::BalanceReaderController.getBalance |  |
| memory/duplicate-tx-cache | Guava Cache<String, Long> (1h TTL) deduplicating request UUIDs | src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterController.java:96 | entità | src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterController.java:172 | src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterController.java:150 |  |
| memory/history-cache | Guava LoadingCache<String, Deque<Transaction>> | src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionCache.java:58 | entità | src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryController.java::TransactionHistoryController.processTransaction | src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryController.java::TransactionHistoryController.getTransactions |  |
| memory/monolith-ledger-cache | Guava LoadingCache<String, AccountInfo> | src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerReaderCache.java:58 | entità | src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithController.java::LedgerMonolithController.processTransaction | src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithController.java::LedgerMonolithController.getAvailableBalance, src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithController.java::LedgerMonolithController.getBalance, src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithController.java::LedgerMonolithController.getTransactions |  |
| memory/monolith-duplicate-tx-cache | Guava Cache<String, Long> (1h TTL) deduplicating request UUIDs | src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithController.java:120 | entità | src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithController.java:268 | src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithController.java:248 |  |
| files/jwt-public-key | PEM RSA public key file at PUB_KEY_PATH | kubernetes-manifests/config.yaml:21 | filesystem |  | src/frontend/frontend.py:674, src/accounts/userservice/userservice.py:241, src/accounts/contacts/contacts.py:216, src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/JWTVerifierGenerator.java:51, src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/JWTVerifierGenerator.java:51, src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/JWTVerifierGenerator.java:50, src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/JWTVerifierGenerator.java:51 |  |
| files/jwt-private-key | PEM RSA private key file at PRIV_KEY_PATH | kubernetes-manifests/userservice.yaml:75 | filesystem |  | src/accounts/userservice/userservice.py:240 |  |
| files/ledgermonolith-log | monolith runtime log file (/var/log/ledgermonolith.log and /var/log/monolith.log) | src/ledgermonolith/src/main/resources/application.properties:2, src/ledgermonolith/init/install-script.sh:150 | filesystem | src/ledgermonolith/src/main/resources/application.properties:2, src/ledgermonolith/init/install-script.sh:118 |  |  |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| kubernetes-manifests/config.yaml:20 | LOCAL_ROUTING_NUM | src/frontend/frontend.py:675, src/accounts/contacts/contacts.py:215, src/accounts/accounts-db/initdb/1-load-testdata.sh:30, src/ledger/ledger-db/initdb/1_create_transactions.sh:64, src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderApplication.java:47, src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterApplication.java:48, src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryApplication.java:47, src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithApplication.java:41 |
| kubernetes-manifests/config.yaml:21 | PUB_KEY_PATH | src/frontend/frontend.py:674, src/accounts/userservice/userservice.py:241, src/accounts/contacts/contacts.py:216, src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/JWTVerifierGenerator.java:46, src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/JWTVerifierGenerator.java:46, src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/JWTVerifierGenerator.java:45, src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/JWTVerifierGenerator.java:46 |
| kubernetes-manifests/userservice.yaml:75 | PRIV_KEY_PATH | src/accounts/userservice/userservice.py:240 |
| kubernetes-manifests/config.yaml:28 | TRANSACTIONS_API_ADDR | src/frontend/frontend.py:663 |
| kubernetes-manifests/config.yaml:29 | BALANCES_API_ADDR | src/frontend/frontend.py:667, src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterController.java:86 |
| kubernetes-manifests/config.yaml:30 | HISTORY_API_ADDR | src/frontend/frontend.py:669 |
| kubernetes-manifests/config.yaml:31 | CONTACTS_API_ADDR | src/frontend/frontend.py:673 |
| kubernetes-manifests/config.yaml:32 | USERSERVICE_API_ADDR | src/frontend/frontend.py:665, src/frontend/frontend.py:671 |
| kubernetes-manifests/accounts-db.yaml:17 | ACCOUNTS_DB_URI | src/accounts/userservice/userservice.py:245, src/accounts/contacts/contacts.py:220 |
| kubernetes-manifests/ledger-db.yaml:21 | SPRING_DATASOURCE_URL | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderApplication.java:49, src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterApplication.java:51, src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryApplication.java:49, src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithApplication.java:43 |
| kubernetes-manifests/ledger-db.yaml:22 | SPRING_DATASOURCE_USERNAME | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderApplication.java:50, src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterApplication.java:52, src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryApplication.java:50, src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithApplication.java:44 |
| kubernetes-manifests/ledger-db.yaml:20 | SPRING_DATASOURCE_PASSWORD | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderApplication.java:51, src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterApplication.java:53, src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryApplication.java:51, src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithApplication.java:45 |
| kubernetes-manifests/frontend.yaml:69, kubernetes-manifests/userservice.yaml:69, kubernetes-manifests/contacts.yaml:69, kubernetes-manifests/balance-reader.yaml:69, kubernetes-manifests/ledger-writer.yaml:69, kubernetes-manifests/transaction-history.yaml:69 | PORT | src/frontend/Dockerfile:49, src/accounts/userservice/Dockerfile:49, src/accounts/contacts/Dockerfile:48, src/ledger/balancereader/src/main/resources/application.properties:15, src/ledger/ledgerwriter/src/main/resources/application.properties:15, src/ledger/transactionhistory/src/main/resources/application.properties:15, src/ledgermonolith/src/main/resources/application.properties:1 |
| kubernetes-manifests/frontend.yaml:67, kubernetes-manifests/userservice.yaml:67, kubernetes-manifests/contacts.yaml:67, kubernetes-manifests/balance-reader.yaml:67, kubernetes-manifests/ledger-writer.yaml:67, kubernetes-manifests/transaction-history.yaml:67 | VERSION | src/frontend/frontend.py:69, src/accounts/userservice/userservice.py:238, src/accounts/contacts/contacts.py:214, src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderController.java:69, src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterController.java:88, src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryController.java:77, src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithController.java:109 |
| kubernetes-manifests/frontend.yaml:71 | ENABLE_TRACING | src/frontend/frontend.py:726, src/accounts/userservice/userservice.py:225, src/accounts/contacts/contacts.py:200, src/ledger/balancereader/src/main/resources/application.properties:19, src/ledger/ledgerwriter/src/main/resources/application.properties:19, src/ledger/transactionhistory/src/main/resources/application.properties:19, src/ledgermonolith/src/main/resources/application.properties:19 |
| kubernetes-manifests/balance-reader.yaml:73 | ENABLE_METRICS | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderApplication.java:88, src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterApplication.java:95, src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryApplication.java:88 |
| kubernetes-manifests/userservice.yaml:73 | TOKEN_EXPIRY_SECONDS | src/accounts/userservice/userservice.py:239 |
| kubernetes-manifests/frontend.yaml:73 | SCHEME | src/frontend/frontend.py:681 |
| kubernetes-manifests/frontend.yaml:77 | DEFAULT_USERNAME | src/frontend/frontend.py:421 |
| kubernetes-manifests/frontend.yaml:82 | DEFAULT_PASSWORD | src/frontend/frontend.py:420 |
| kubernetes-manifests/frontend.yaml:87 | REGISTERED_OAUTH_CLIENT_ID | src/frontend/frontend.py:385, src/frontend/frontend.py:389 |
| kubernetes-manifests/frontend.yaml:93 | ALLOWED_OAUTH_REDIRECT_URI | src/frontend/frontend.py:386, src/frontend/frontend.py:394 |
| kubernetes-manifests/loadgenerator.yaml:43 | FRONTEND_ADDR | src/loadgenerator/Dockerfile:49 |
| kubernetes-manifests/loadgenerator.yaml:45 | USERS | src/loadgenerator/Dockerfile:49 |
| kubernetes-manifests/config.yaml:39 | USE_DEMO_DATA | src/accounts/accounts-db/initdb/1-load-testdata.sh:20, src/ledger/ledger-db/initdb/1_create_transactions.sh:27 |
| kubernetes-manifests/balance-reader.yaml:75, kubernetes-manifests/transaction-history.yaml:75 | POLL_MS | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/LedgerReader.java:52, src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/LedgerReader.java:51, src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerReader.java:52 |
| kubernetes-manifests/balance-reader.yaml:77, kubernetes-manifests/transaction-history.yaml:77 | CACHE_SIZE | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceCache.java:54, src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionCache.java:59, src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerReaderCache.java:59 |
| kubernetes-manifests/transaction-history.yaml:79 | CACHE_MINUTES | src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionCache.java:60, src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerReaderCache.java:60 |
| kubernetes-manifests/transaction-history.yaml:81 | HISTORY_LIMIT | src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryController.java:57, src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionCache.java:62, src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithController.java:68, src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerReaderCache.java:62 |
| src/ledger/transactionhistory/k8s/base/transactionhistory.yaml:65 | EXTRA_LATENCY_MILLIS | src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryController.java:55, src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithController.java:66 |
| kubernetes-manifests/accounts-db.yaml:18, kubernetes-manifests/ledger-db.yaml:17 | POSTGRES_DB | src/accounts/accounts-db/initdb/1-load-testdata.sh:28, src/ledger/ledger-db/initdb/1_create_transactions.sh:35 |
| kubernetes-manifests/accounts-db.yaml:20, kubernetes-manifests/ledger-db.yaml:19 | POSTGRES_USER | src/accounts/accounts-db/initdb/1-load-testdata.sh:29, src/ledger/ledger-db/initdb/1_create_transactions.sh:36 |
| kubernetes-manifests/accounts-db.yaml:19, kubernetes-manifests/ledger-db.yaml:18 | POSTGRES_PASSWORD | src/ledger/ledger-db/initdb/1_create_transactions.sh:37 |
| kubernetes-manifests/frontend.yaml:75, kubernetes-manifests/userservice.yaml:77, kubernetes-manifests/contacts.yaml:73, kubernetes-manifests/balance-reader.yaml:81, kubernetes-manifests/ledger-writer.yaml:77, kubernetes-manifests/transaction-history.yaml:85, kubernetes-manifests/loadgenerator.yaml:47 | LOG_LEVEL | src/frontend/Dockerfile:49, src/accounts/userservice/Dockerfile:49, src/accounts/contacts/Dockerfile:48, src/loadgenerator/Dockerfile:49, src/ledger/balancereader/src/main/resources/log4j2.xml:29, src/ledger/ledgerwriter/src/main/resources/log4j2.xml:29, src/ledger/transactionhistory/src/main/resources/log4j2.xml:29, src/ledgermonolith/src/main/resources/log4j2.xml:29 |
| extras/postgres-hpa/kubernetes-manifests/frontend.yaml:74 | BACKEND_TIMEOUT | src/frontend/frontend.py:677 |
|  | BANK_NAME | src/frontend/frontend.py:161 |
|  | CYMBAL_LOGO | src/frontend/frontend.py:164 |
|  | ENV_PLATFORM | src/frontend/frontend.py:741 |
|  | METADATA_SERVER | src/frontend/frontend.py:684 |
|  | CLUSTER_NAME | src/frontend/frontend.py:689 |
|  | POD_ZONE | src/frontend/frontend.py:705 |
| kubernetes-manifests/balance-reader.yaml:83, kubernetes-manifests/ledger-writer.yaml:79, kubernetes-manifests/transaction-history.yaml:87 | NAMESPACE | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderApplication.java:127, src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterApplication.java:133, src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryApplication.java:127 |
|  | HOSTNAME | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderApplication.java:120, src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterApplication.java:126, src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryApplication.java:120 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | whole_system | runner | scope | before | needs | in_daodan | surface | port | port_in | shell | ports | from_docs | also_in | env | note |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests |  |  |  | . | skaffold, test, --build-artifacts=/workspace/artifacts.json, --assume-yes, --profile=development | ci | dichiarato | .github/cloudbuild/ci-pr.yaml:58 | skaffold test --build-artifacts=/workspace/artifacts.json --assume-yes --profile=development | Runs all Skaffold custom unit test, coverage, and lint checks across every service in PR CI. | yes | skaffold | unit | `[{"root": ".", "argv": ["skaffold", "build", "--file-output=/workspace/artifacts.json", "--default-repo=$CONTAINER_REGISTRY", "--cache-file=/workspace/$CACHE", "--profile=development"], "declared_in": ".github/cloudbuild/ci-pr.yaml:46"}]` | `{"tools": [{"name": "skaffold", "at": ".github/cloudbuild/ci-pr.yaml:52"}, {"name": "uv", "at": ".github/cloudbuild/ci-pr.yaml:57"}, {"name": "maven", "at": "src/ledger/balancereader/skaffold.yaml:44"}], "files": [{"name": "/workspace/artifacts.json", "at": ".github/cloudbuild/ci-pr.yaml:46"}]}` | not measured |  |  |  |  |  |  |  |  |  |
| tests |  |  |  | . | make, test-unit | project | dichiarato | Makefile:86 | test-unit: | Runs Maven unit tests for all Java modules and pytest unit tests for contacts and userservice. | yes | maven, pytest | unit |  | `{"tools": [{"name": "mvn", "at": "Makefile:87"}, {"name": "uv", "at": "Makefile:90"}]}` | not measured |  |  |  |  |  |  |  |  |  |
| tests | bank-of-anthos |  | Makefile:86 | . | mvn, test | project | dichiarato | Makefile:87 | mvn test | Runs JUnit 5 unit tests across all Java Maven modules from the repository root. |  | junit5 | unit |  | `{"tools": [{"name": "mvn", "at": "Makefile:87"}]}` | not measured |  |  |  |  |  |  |  |  |  |
| tests |  | Web frontend |  | . | skaffold, verify, --build-artifacts=/workspace/artifacts.json, --profile=development, -m, frontend, --env-file=.env | ci | dichiarato | .github/cloudbuild/ci-pr.yaml:80 | skaffold verify --build-artifacts=/workspace/artifacts.json --profile=development -m frontend --env-file=.env | Runs the containerized Cypress E2E UI verification suite against the deployed PR frontend. | yes | cypress | ui | `[{"root": ".", "argv": ["skaffold", "deploy", "--namespace=$NAMESPACE", "--build-artifacts=/workspace/artifacts.json", "--assume-yes", "--profile=development", "--iterative-status-check=false"], "declared_in": ".github/cloudbuild/ci-pr.yaml:69"}]` | `{"services": [{"name": "frontend", "at": ".github/cloudbuild/ci-pr.yaml:76"}], "env": [{"name": "CYPRESS_baseUrl", "at": ".github/cloudbuild/ci-pr.yaml:76"}, {"name": "ROLLOUT", "at": ".github/cloudbuild/ci-pr.yaml:77"}, {"name": "ARTIFACTS_BUCKET_NAME", "at": ".github/cloudbuild/ci-pr.yaml:83"}], "tools": [{"name": "skaffold", "at": ".github/cloudbuild/ci-pr.yaml:70"}, {"name": "kubectl", "at": ".github/cloudbuild/ci-pr.yaml:76"}]}` | not measured | web | 80 | kubernetes-manifests/frontend.yaml:27 |  |  |  |  |  |  |
| tests |  | Web frontend |  | . | make, test-e2e | project | dichiarato | Makefile:82 | test-e2e: | Launches Cypress in Docker against the Kubernetes frontend LoadBalancer IP. | yes | cypress | ui |  | `{"services": [{"name": "frontend", "at": "Makefile:83"}], "tools": [{"name": "kubectl", "at": "Makefile:83"}, {"name": "docker", "at": "Makefile:84"}]}` | not measured | web | 80 | kubernetes-manifests/frontend.yaml:27 |  |  |  |  |  |  |
| builds |  |  |  | . | skaffold, build, --file-output=/workspace/artifacts.json, --default-repo=$CONTAINER_REGISTRY, --cache-file=/workspace/$CACHE, --profile=development | ci | dichiarato | .github/cloudbuild/ci-pr.yaml:46 | skaffold build --file-output=/workspace/artifacts.json --default-repo=$CONTAINER_REGISTRY | Builds and pushes container images for all services and databases using Skaffold development profile. | yes |  |  |  | `{"env": [{"name": "CONTAINER_REGISTRY", "at": ".github/cloudbuild/ci-pr.yaml:46"}, {"name": "CACHE", "at": ".github/cloudbuild/ci-pr.yaml:46"}, {"name": "MAVEN_USER_HOME", "at": ".github/cloudbuild/ci-pr.yaml:46"}], "tools": [{"name": "skaffold", "at": ".github/cloudbuild/ci-pr.yaml:42"}]}` | not measured |  |  |  | yes |  |  |  |  |  |
| starts |  | Web frontend |  | . | make, deploy-continuous | project | dichiarato | Makefile:32 | deploy-continuous: check-env | Fetches GKE cluster credentials and runs skaffold dev for continuous deployment of the full stack. | yes |  |  |  | `{"env": [{"name": "PROJECT_ID", "at": "Makefile:101"}, {"name": "ZONE", "at": "Makefile:103"}], "tools": [{"name": "gcloud", "at": "Makefile:33"}, {"name": "skaffold", "at": "Makefile:34"}]}` | not measured | web |  |  |  | `[{"service": "frontend", "port": 80, "port_in": "kubernetes-manifests/frontend.yaml:27"}, {"service": "userservice", "port": 8080, "port_in": "kubernetes-manifests/userservice.yaml:27"}, {"service": "contacts", "port": 8080, "port_in": "kubernetes-manifests/contacts.yaml:27"}, {"service": "balancereader", "port": 8080, "port_in": "kubernetes-manifests/balance-reader.yaml:27"}, {"service": "ledgerwriter", "port": 8080, "port_in": "kubernetes-manifests/ledger-writer.yaml:27"}, {"service": "transactionhistory", "port": 8080, "port_in": "kubernetes-manifests/transaction-history.yaml:27"}, {"service": "accounts-db", "port": 5432, "port_in": "kubernetes-manifests/accounts-db.yaml:43"}, {"service": "ledger-db", "port": 5432, "port_in": "kubernetes-manifests/ledger-db.yaml:45"}]` |  |  |  |  |
| starts |  | Web frontend | Makefile:32 | . | skaffold, dev, --default-repo=us-central1-docker.pkg.dev/${PROJECT_ID}/bank-of-anthos | project | dichiarato | Makefile:34 | skaffold dev --default-repo=us-central1-docker.pkg.dev/${PROJECT_ID}/bank-of-anthos | Continuously builds and deploys the full Bank of Anthos stack to Kubernetes via Skaffold. | yes |  |  |  | `{"env": [{"name": "PROJECT_ID", "at": "Makefile:34"}], "tools": [{"name": "skaffold", "at": "Makefile:34"}, {"name": "kubectl", "at": "src/frontend/skaffold.yaml:43"}, {"name": "docker", "at": "docs/development.md:23"}]}` | not measured | web |  |  | yes | `[{"service": "frontend", "port": 80, "port_in": "kubernetes-manifests/frontend.yaml:27"}, {"service": "userservice", "port": 8080, "port_in": "kubernetes-manifests/userservice.yaml:27"}, {"service": "contacts", "port": 8080, "port_in": "kubernetes-manifests/contacts.yaml:27"}, {"service": "balancereader", "port": 8080, "port_in": "kubernetes-manifests/balance-reader.yaml:27"}, {"service": "ledgerwriter", "port": 8080, "port_in": "kubernetes-manifests/ledger-writer.yaml:27"}, {"service": "transactionhistory", "port": 8080, "port_in": "kubernetes-manifests/transaction-history.yaml:27"}, {"service": "accounts-db", "port": 5432, "port_in": "kubernetes-manifests/accounts-db.yaml:43"}, {"service": "ledger-db", "port": 5432, "port_in": "kubernetes-manifests/ledger-db.yaml:45"}]` |  |  |  |  |
| starts |  | Web frontend |  | . | make, deploy | project | dichiarato | Makefile:27 | deploy: check-env | Fetches GKE cluster credentials and runs skaffold run to deploy the full stack once. | yes |  |  |  | `{"env": [{"name": "PROJECT_ID", "at": "Makefile:101"}, {"name": "ZONE", "at": "Makefile:103"}], "tools": [{"name": "gcloud", "at": "Makefile:29"}, {"name": "skaffold", "at": "Makefile:30"}]}` | not measured | web |  |  |  | `[{"service": "frontend", "port": 80, "port_in": "kubernetes-manifests/frontend.yaml:27"}, {"service": "userservice", "port": 8080, "port_in": "kubernetes-manifests/userservice.yaml:27"}, {"service": "contacts", "port": 8080, "port_in": "kubernetes-manifests/contacts.yaml:27"}, {"service": "balancereader", "port": 8080, "port_in": "kubernetes-manifests/balance-reader.yaml:27"}, {"service": "ledgerwriter", "port": 8080, "port_in": "kubernetes-manifests/ledger-writer.yaml:27"}, {"service": "transactionhistory", "port": 8080, "port_in": "kubernetes-manifests/transaction-history.yaml:27"}, {"service": "accounts-db", "port": 5432, "port_in": "kubernetes-manifests/accounts-db.yaml:43"}, {"service": "ledger-db", "port": 5432, "port_in": "kubernetes-manifests/ledger-db.yaml:45"}]` |  |  |  |  |
| starts |  | Web frontend | Makefile:27 | . | skaffold, run, --default-repo=us-central1-docker.pkg.dev/${PROJECT_ID}/bank-of-anthos, -l, skaffold.dev/run-id=${CLUSTER}-${PROJECT_ID}-${ZONE} | project | dichiarato | Makefile:30 | skaffold run --default-repo=us-central1-docker.pkg.dev/${PROJECT_ID}/bank-of-anthos | Builds and deploys the full Bank of Anthos stack once to a GKE cluster. | yes |  |  |  | `{"env": [{"name": "PROJECT_ID", "at": "Makefile:30"}, {"name": "ZONE", "at": "Makefile:30"}], "tools": [{"name": "skaffold", "at": "Makefile:30"}, {"name": "gcloud", "at": "Makefile:29"}]}` | not measured | web |  |  | yes | `[{"service": "frontend", "port": 80, "port_in": "kubernetes-manifests/frontend.yaml:27"}, {"service": "userservice", "port": 8080, "port_in": "kubernetes-manifests/userservice.yaml:27"}, {"service": "contacts", "port": 8080, "port_in": "kubernetes-manifests/contacts.yaml:27"}, {"service": "balancereader", "port": 8080, "port_in": "kubernetes-manifests/balance-reader.yaml:27"}, {"service": "ledgerwriter", "port": 8080, "port_in": "kubernetes-manifests/ledger-writer.yaml:27"}, {"service": "transactionhistory", "port": 8080, "port_in": "kubernetes-manifests/transaction-history.yaml:27"}, {"service": "accounts-db", "port": 5432, "port_in": "kubernetes-manifests/accounts-db.yaml:43"}, {"service": "ledger-db", "port": 5432, "port_in": "kubernetes-manifests/ledger-db.yaml:45"}]` |  |  |  |  |
| starts |  | Web frontend |  | . | kubectl, apply, -f, ./kubernetes-manifests | project | dichiarato | README.md:83 | kubectl apply -f ./kubernetes-manifests | Deploys pre-built release images of all services and databases directly to a Kubernetes cluster. | yes |  |  | `[{"root": ".", "argv": ["kubectl", "apply", "-f", "./extras/jwt/jwt-secret.yaml"], "declared_in": "README.md:82"}]` | `{"tools": [{"name": "kubectl", "at": "README.md:83"}]}` | not measured | web | 80 | kubernetes-manifests/frontend.yaml:27 |  |  | yes |  |  |  |
| prepares | frontend |  |  | src/frontend | uv, sync, --frozen, --no-dev, --no-install-project | project | dichiarato | src/frontend/Dockerfile:26 | RUN uv sync --frozen --no-dev --no-install-project | Installs locked runtime Python dependencies for frontend. |  |  |  |  | `{"tools": [{"name": "uv", "at": "src/frontend/Dockerfile:17"}], "files": [{"name": "src/frontend/pyproject.toml", "at": "src/frontend/Dockerfile:25"}, {"name": "src/frontend/uv.lock", "at": "src/frontend/Dockerfile:25"}]}` | not measured |  |  |  |  |  |  |  |  |  |
| builds | frontend |  |  | . | skaffold, build, --file-output=/workspace/artifacts.json, --default-repo=$_CONTAINER_REGISTRY, --cache-file=/workspace/$_CACHE, --module=$_TEAM | ci | dichiarato | src/frontend/cloudbuild.yaml:20 | "skaffold" | Builds and pushes the frontend Docker image in Cloud Build. |  |  |  |  | `{"tools": [{"name": "skaffold", "at": "src/frontend/cloudbuild.yaml:18"}]}` | not measured |  |  |  | yes |  |  |  |  |  |
| starts | frontend | Web frontend |  | src/frontend | gunicorn, -b, :$PORT, --threads, 4, --log-config, logging.conf, --log-level=$LOG_LEVEL, frontend:create_app() | project | dichiarato | src/frontend/Dockerfile:49 | CMD gunicorn -b :$PORT --threads 4 --log-config logging.conf --log-level=$LOG_LEVEL "frontend:create_app()" | Starts the Flask web frontend server under Gunicorn. |  |  |  |  | `{"services": [{"name": "userservice", "at": "src/frontend/frontend.py:665"}, {"name": "contacts", "at": "src/frontend/frontend.py:673"}, {"name": "balancereader", "at": "src/frontend/frontend.py:667"}, {"name": "ledgerwriter", "at": "src/frontend/frontend.py:663"}, {"name": "transactionhistory", "at": "src/frontend/frontend.py:669"}], "env": [{"name": "PORT", "at": "src/frontend/Dockerfile:49"}, {"name": "LOG_LEVEL", "at": "src/frontend/Dockerfile:49"}, {"name": "TRANSACTIONS_API_ADDR", "at": "src/frontend/frontend.py:663"}, {"name": "USERSERVICE_API_ADDR", "at": "src/frontend/frontend.py:665"}, {"name": "BALANCES_API_ADDR", "at": "src/frontend/frontend.py:667"}, {"name": "HISTORY_API_ADDR", "at": "src/frontend/frontend.py:669"}, {"name": "CONTACTS_API_ADDR", "at": "src/frontend/frontend.py:673"}, {"name": "PUB_KEY_PATH", "at": "src/frontend/frontend.py:674"}, {"name": "LOCAL_ROUTING_NUM", "at": "src/frontend/frontend.py:675"}, {"name": "ENABLE_TRACING", "at": "src/frontend/frontend.py:726"}]}` | not measured | web | 8080 | kubernetes-manifests/frontend.yaml:70 | yes |  |  |  |  |  |
| prepares | userservice |  |  | src/accounts/userservice | uv, sync, --frozen, --no-dev, --no-install-project | project | dichiarato | src/accounts/userservice/Dockerfile:26 | RUN uv sync --frozen --no-dev --no-install-project | Installs locked runtime Python dependencies for userservice. |  |  |  |  | `{"tools": [{"name": "uv", "at": "src/accounts/userservice/Dockerfile:17"}]}` | not measured |  |  |  |  |  |  |  |  |  |
| tests | userservice |  |  | src/accounts/userservice | uv, run, pytest, -v, -p, no:warnings | project | dichiarato | src/accounts/userservice/skaffold.yaml:49 | uv run pytest -v -p no:warnings | Runs pytest unit tests for userservice routes and SQLite in-memory database logic. |  | pytest | unit |  | `{"tools": [{"name": "uv", "at": "src/accounts/userservice/skaffold.yaml:49"}]}` | not measured |  |  |  |  |  |  | Makefile:90 |  |  |
| tests | userservice |  |  | src/accounts/userservice | uv, run, pytest, --cov=./, tests/ | project | dichiarato | src/accounts/userservice/skaffold.yaml:60 | uv run pytest --cov=./ tests/ | Runs userservice unit tests with pytest-cov code coverage reporting. |  | pytest | unit |  | `{"tools": [{"name": "uv", "at": "src/accounts/userservice/skaffold.yaml:60"}]}` | not measured |  |  |  |  |  |  |  |  |  |
| tests | userservice |  |  | . | skaffold, test, --build-artifacts=/workspace/artifacts.json, --module=$SERVICE, --assume-yes | ci | dichiarato | src/accounts/cloudbuild.yaml:38 | skaffold test --build-artifacts=/workspace/artifacts.json --module=$SERVICE --assume-yes | Runs userservice Skaffold tests in the accounts Cloud Build pipeline when SERVICE=userservice. |  | pytest | unit |  | `{"tools": [{"name": "skaffold", "at": "src/accounts/cloudbuild.yaml:31"}, {"name": "uv", "at": "src/accounts/cloudbuild.yaml:36"}]}` | not measured |  |  |  | yes |  |  |  |  |  |
| builds | userservice |  |  | . | skaffold, build, --file-output=/workspace/artifacts.json, --default-repo=$_CONTAINER_REGISTRY, --cache-file=/workspace/$_CACHE, --module=$_SERVICE | ci | dichiarato | src/accounts/cloudbuild.yaml:22 | "skaffold" | Builds and pushes the userservice Docker image in Cloud Build when _SERVICE=userservice. |  |  |  |  | `{"tools": [{"name": "skaffold", "at": "src/accounts/cloudbuild.yaml:19"}]}` | not measured |  |  |  | yes |  |  |  |  |  |
| starts | userservice |  |  | src/accounts/userservice | gunicorn, -b, :$PORT, --threads, 2, --log-config, logging.conf, --log-level=$LOG_LEVEL, userservice:create_app() | project | dichiarato | src/accounts/userservice/Dockerfile:49 | CMD gunicorn -b :$PORT --threads 2 --log-config logging.conf --log-level=$LOG_LEVEL "userservice:create_app()" | Starts the userservice Flask API under Gunicorn. |  |  |  |  | `{"services": [{"name": "accounts-db", "at": "src/accounts/userservice/userservice.py:245"}], "env": [{"name": "PORT", "at": "src/accounts/userservice/Dockerfile:49"}, {"name": "LOG_LEVEL", "at": "src/accounts/userservice/Dockerfile:49"}, {"name": "VERSION", "at": "src/accounts/userservice/userservice.py:238"}, {"name": "TOKEN_EXPIRY_SECONDS", "at": "src/accounts/userservice/userservice.py:239"}, {"name": "PRIV_KEY_PATH", "at": "src/accounts/userservice/userservice.py:240"}, {"name": "PUB_KEY_PATH", "at": "src/accounts/userservice/userservice.py:241"}, {"name": "ACCOUNTS_DB_URI", "at": "src/accounts/userservice/userservice.py:245"}, {"name": "ENABLE_TRACING", "at": "src/accounts/userservice/userservice.py:225"}]}` | not measured |  | 8080 | kubernetes-manifests/userservice.yaml:70 | yes |  |  |  |  |  |
| prepares | contacts |  |  | src/accounts/contacts | uv, sync, --frozen, --no-dev, --no-install-project | project | dichiarato | src/accounts/contacts/Dockerfile:26 | RUN uv sync --frozen --no-dev --no-install-project | Installs locked runtime Python dependencies for contacts. |  |  |  |  | `{"tools": [{"name": "uv", "at": "src/accounts/contacts/Dockerfile:17"}]}` | not measured |  |  |  |  |  |  |  |  |  |
| tests | contacts |  |  | src/accounts/contacts | uv, run, pytest, -v, -p, no:warnings | project | dichiarato | src/accounts/contacts/skaffold.yaml:51 | uv run pytest -v -p no:warnings | Runs pytest unit tests for contacts routes and SQLite in-memory database logic. |  | pytest | unit |  | `{"tools": [{"name": "uv", "at": "src/accounts/contacts/skaffold.yaml:51"}]}` | not measured |  |  |  |  |  |  | Makefile:90 |  |  |
| tests | contacts |  |  | src/accounts/contacts | uv, run, pytest, --cov=./, tests/ | project | dichiarato | src/accounts/contacts/skaffold.yaml:62 | uv run pytest --cov=./ tests/ | Runs contacts unit tests with pytest-cov code coverage reporting. |  | pytest | unit |  | `{"tools": [{"name": "uv", "at": "src/accounts/contacts/skaffold.yaml:62"}]}` | not measured |  |  |  |  |  |  |  |  |  |
| tests | contacts |  |  | . | skaffold, test, --build-artifacts=/workspace/artifacts.json, --module=$SERVICE, --assume-yes | ci | dichiarato | src/accounts/cloudbuild.yaml:38 | skaffold test --build-artifacts=/workspace/artifacts.json --module=$SERVICE --assume-yes | Runs contacts Skaffold tests in the accounts Cloud Build pipeline when SERVICE=contacts. |  | pytest | unit |  | `{"tools": [{"name": "skaffold", "at": "src/accounts/cloudbuild.yaml:31"}, {"name": "uv", "at": "src/accounts/cloudbuild.yaml:36"}]}` | not measured |  |  |  | yes |  |  |  |  |  |
| builds | contacts |  |  | . | skaffold, build, --file-output=/workspace/artifacts.json, --default-repo=$_CONTAINER_REGISTRY, --cache-file=/workspace/$_CACHE, --module=$_SERVICE | ci | dichiarato | src/accounts/cloudbuild.yaml:22 | "skaffold" | Builds and pushes the contacts Docker image in Cloud Build when _SERVICE=contacts. |  |  |  |  | `{"tools": [{"name": "skaffold", "at": "src/accounts/cloudbuild.yaml:19"}]}` | not measured |  |  |  | yes |  |  |  |  |  |
| starts | contacts |  |  | src/accounts/contacts | gunicorn, -b, :$PORT, --threads, 4, --log-config, logging.conf, --log-level=$LOG_LEVEL, contacts:create_app() | project | dichiarato | src/accounts/contacts/Dockerfile:48 | CMD gunicorn -b :$PORT --threads 4 --log-config logging.conf --log-level=$LOG_LEVEL "contacts:create_app()" | Starts the contacts Flask API under Gunicorn. |  |  |  |  | `{"services": [{"name": "accounts-db", "at": "src/accounts/contacts/contacts.py:220"}], "env": [{"name": "PORT", "at": "src/accounts/contacts/Dockerfile:48"}, {"name": "LOG_LEVEL", "at": "src/accounts/contacts/Dockerfile:48"}, {"name": "VERSION", "at": "src/accounts/contacts/contacts.py:214"}, {"name": "LOCAL_ROUTING_NUM", "at": "src/accounts/contacts/contacts.py:215"}, {"name": "PUB_KEY_PATH", "at": "src/accounts/contacts/contacts.py:216"}, {"name": "ACCOUNTS_DB_URI", "at": "src/accounts/contacts/contacts.py:220"}, {"name": "ENABLE_TRACING", "at": "src/accounts/contacts/contacts.py:200"}]}` | not measured |  | 8080 | kubernetes-manifests/contacts.yaml:70 | yes |  |  |  |  |  |
| tests | balancereader |  |  | src/ledger/balancereader | ../../../mvnw, test | project | dichiarato | src/ledger/balancereader/skaffold.yaml:44 | ../../../mvnw test | Runs JUnit 5 and Mockito unit tests for balancereader. |  | junit5 | unit |  | `{"tools": [{"name": "java", "at": "src/ledger/balancereader/pom.xml:35"}]}` | not measured |  |  |  |  |  |  |  |  |  |
| tests | balancereader |  |  | . | skaffold, test, --build-artifacts=/workspace/artifacts.json, --module=$SERVICE, --assume-yes | ci | dichiarato | src/ledger/cloudbuild.yaml:33 | MAVEN_USER_HOME=$MAVEN_USER_HOME skaffold test --build-artifacts=/workspace/artifacts.json --module=$SERVICE --assume-yes | Runs balancereader Skaffold tests in the ledger Cloud Build pipeline when SERVICE=balancereader. |  | junit5 | unit |  | `{"env": [{"name": "MAVEN_USER_HOME", "at": "src/ledger/cloudbuild.yaml:37"}], "tools": [{"name": "skaffold", "at": "src/ledger/cloudbuild.yaml:31"}]}` | not measured |  |  |  | yes |  |  |  | `{"MAVEN_USER_HOME": "/workspace/.m2"}` |  |
| builds | balancereader |  |  | . | skaffold, build, --file-output=/workspace/artifacts.json, --default-repo=$_CONTAINER_REGISTRY, --cache-file=/workspace/$_CACHE, --module=$_SERVICE | ci | dichiarato | src/ledger/cloudbuild.yaml:22 | "skaffold" | Builds and pushes the balancereader container image via Jib in Cloud Build. |  |  |  |  | `{"tools": [{"name": "skaffold", "at": "src/ledger/cloudbuild.yaml:19"}]}` | not measured |  |  |  | yes |  |  |  |  |  |
| builds | balancereader |  |  | src/ledger/balancereader | ../../../mvnw, package | convention | dichiarato | src/ledger/balancereader/pom.xml:23 | <packaging>jar</packaging> | Packages the balancereader Spring Boot JAR using Maven. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| tests | ledgerwriter |  |  | src/ledger/ledgerwriter | ../../../mvnw, test | project | dichiarato | src/ledger/ledgerwriter/skaffold.yaml:44 | ../../../mvnw test | Runs JUnit 5 and Mockito unit tests for ledgerwriter controller and transaction validator. |  | junit5 | unit |  | `{"tools": [{"name": "java", "at": "src/ledger/ledgerwriter/pom.xml:35"}]}` | not measured |  |  |  |  |  |  |  |  |  |
| tests | ledgerwriter |  |  | . | skaffold, test, --build-artifacts=/workspace/artifacts.json, --module=$SERVICE, --assume-yes | ci | dichiarato | src/ledger/cloudbuild.yaml:33 | MAVEN_USER_HOME=$MAVEN_USER_HOME skaffold test --build-artifacts=/workspace/artifacts.json --module=$SERVICE --assume-yes | Runs ledgerwriter Skaffold tests in the ledger Cloud Build pipeline when SERVICE=ledgerwriter. |  | junit5 | unit |  | `{"env": [{"name": "MAVEN_USER_HOME", "at": "src/ledger/cloudbuild.yaml:37"}], "tools": [{"name": "skaffold", "at": "src/ledger/cloudbuild.yaml:31"}]}` | not measured |  |  |  | yes |  |  |  | `{"MAVEN_USER_HOME": "/workspace/.m2"}` |  |
| builds | ledgerwriter |  |  | . | skaffold, build, --file-output=/workspace/artifacts.json, --default-repo=$_CONTAINER_REGISTRY, --cache-file=/workspace/$_CACHE, --module=$_SERVICE | ci | dichiarato | src/ledger/cloudbuild.yaml:22 | "skaffold" | Builds and pushes the ledgerwriter container image via Jib in Cloud Build. |  |  |  |  | `{"tools": [{"name": "skaffold", "at": "src/ledger/cloudbuild.yaml:19"}]}` | not measured |  |  |  | yes |  |  |  |  |  |
| builds | ledgerwriter |  |  | src/ledger/ledgerwriter | ../../../mvnw, package | convention | dichiarato | src/ledger/ledgerwriter/pom.xml:23 | <packaging>jar</packaging> | Packages the ledgerwriter Spring Boot JAR using Maven. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |
| tests | transactionhistory |  |  | src/ledger/transactionhistory | ../../../mvnw, test | project | dichiarato | src/ledger/transactionhistory/skaffold.yaml:44 | ../../../mvnw test | Runs JUnit 5 and Mockito unit tests for transactionhistory. |  | junit5 | unit |  | `{"tools": [{"name": "java", "at": "src/ledger/transactionhistory/pom.xml:35"}]}` | not measured |  |  |  |  |  |  |  |  |  |
| tests | transactionhistory |  |  | . | skaffold, test, --build-artifacts=/workspace/artifacts.json, --module=$SERVICE, --assume-yes | ci | dichiarato | src/ledger/cloudbuild.yaml:33 | MAVEN_USER_HOME=$MAVEN_USER_HOME skaffold test --build-artifacts=/workspace/artifacts.json --module=$SERVICE --assume-yes | Runs transactionhistory Skaffold tests in the ledger Cloud Build pipeline when SERVICE=transactionhistory. |  | junit5 | unit |  | `{"env": [{"name": "MAVEN_USER_HOME", "at": "src/ledger/cloudbuild.yaml:37"}], "tools": [{"name": "skaffold", "at": "src/ledger/cloudbuild.yaml:31"}]}` | not measured |  |  |  | yes |  |  |  | `{"MAVEN_USER_HOME": "/workspace/.m2"}` |  |
| builds | transactionhistory |  |  | . | skaffold, build, --file-output=/workspace/artifacts.json, --default-repo=$_CONTAINER_REGISTRY, --cache-file=/workspace/$_CACHE, --module=$_SERVICE | ci | dichiarato | src/ledger/cloudbuild.yaml:22 | "skaffold" | Builds and pushes the transactionhistory container image via Jib in Cloud Build. |  |  |  |  | `{"tools": [{"name": "skaffold", "at": "src/ledger/cloudbuild.yaml:19"}]}` | not measured |  |  |  | yes |  |  |  |  |  |
| builds | transactionhistory |  |  | src/ledger/transactionhistory | ../../../mvnw, package | convention | dichiarato | src/ledger/transactionhistory/pom.xml:23 | <packaging>jar</packaging> | Packages the transactionhistory JAR using Maven. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |  | pom.xml:193 specifies mainClass TransActionHistoryApplication (capital A typo), which causes spring-boot:repackage to fail unless overridden. |
| builds | ledgermonolith |  | Makefile:40 | . | mvn, -f, src/ledgermonolith/, package | project | dichiarato | Makefile:46 | mvn -f src/ledgermonolith/ package | Builds the executable ledgermonolith Spring Boot JAR. |  |  |  |  | `{"tools": [{"name": "mvn", "at": "Makefile:46"}]}` | not measured |  |  |  |  |  |  | Makefile:64 |  |  |
| starts | ledgermonolith |  | src/ledgermonolith/init/install-script.sh:113 | src/ledgermonolith | java, -jar, ${MONOLITH_DIR}/${APP_JAR}, >, ${MONOLITH_LOG} | project | dichiarato | src/ledgermonolith/init/install-script.sh:118 | java -jar ${MONOLITH_DIR}/${APP_JAR} > ${MONOLITH_LOG} | Starts the packaged ledgermonolith Spring Boot JAR via systemd on a GCE VM. |  |  |  |  | `{"services": [{"name": "postgresql", "at": "src/ledgermonolith/init/install-script.sh:50"}], "env": [{"name": "VERSION", "at": "src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithApplication.java:39"}, {"name": "PORT", "at": "src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithApplication.java:40"}, {"name": "LOCAL_ROUTING_NUM", "at": "src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithApplication.java:41"}, {"name": "PUB_KEY_PATH", "at": "src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithApplication.java:42"}, {"name": "SPRING_DATASOURCE_URL", "at": "src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithApplication.java:43"}, {"name": "SPRING_DATASOURCE_USERNAME", "at": "src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithApplication.java:44"}, {"name": "SPRING_DATASOURCE_PASSWORD", "at": "src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithApplication.java:45"}, {"name": "ENABLE_TRACING", "at": "src/ledgermonolith/src/main/resources/application.properties:19"}]}` | not measured |  | 8080 | src/ledgermonolith/config.yaml:31 | yes |  |  |  |  |  |
| prepares | loadgenerator |  |  | src/loadgenerator | uv, sync, --frozen, --no-dev, --no-install-project | project | dichiarato | src/loadgenerator/Dockerfile:26 | RUN uv sync --frozen --no-dev --no-install-project | Installs locked Locust runtime dependencies for loadgenerator. |  |  |  |  | `{"tools": [{"name": "uv", "at": "src/loadgenerator/Dockerfile:17"}]}` | not measured |  |  |  |  |  |  |  |  |  |
| starts | loadgenerator |  |  | src/loadgenerator | locust, --host="http://${FRONTEND_ADDR}", --loglevel, $LOG_LEVEL, --headless, --users="${USERS:-10}", 2>&1 | project | dichiarato | src/loadgenerator/Dockerfile:49 | ENTRYPOINT locust --host="http://${FRONTEND_ADDR}" --loglevel $LOG_LEVEL --headless --users="${USERS:-10}" 2>&1 | Starts the headless Locust traffic generator against the frontend service. |  |  |  |  | `{"services": [{"name": "frontend", "at": "src/loadgenerator/Dockerfile:49"}], "env": [{"name": "FRONTEND_ADDR", "at": "src/loadgenerator/Dockerfile:49"}, {"name": "LOG_LEVEL", "at": "src/loadgenerator/Dockerfile:49"}, {"name": "USERS", "at": "src/loadgenerator/Dockerfile:49"}]}` | not measured |  |  |  | yes |  |  |  |  | Runs in headless mode as an HTTP client targeting frontend; does not expose a listening port. |
| tests | .github/workflows/ui-tests | Web frontend |  | .github/workflows/ui-tests | ./run_for_env.sh | project | dichiarato | .github/workflows/ui-tests/Dockerfile:32 | ENTRYPOINT [ "/bin/bash", "-c", "./run_for_env.sh" ] | Container entrypoint script resolving the target frontend URL and invoking Cypress E2E specs. |  | cypress | ui |  | `{"services": [{"name": "frontend", "at": ".github/workflows/ui-tests/run_for_env.sh:26"}], "env": [{"name": "CYPRESS_baseUrl", "at": ".github/workflows/ui-tests/run_for_env.sh:20"}], "tools": [{"name": "cypress", "at": ".github/workflows/ui-tests/run_for_env.sh:36"}]}` | not measured | web | 80 | kubernetes-manifests/frontend.yaml:27 |  |  |  |  |  |  |
| tests | .github/workflows/ui-tests | Web frontend | .github/workflows/ui-tests/Dockerfile:32 | .github/workflows/ui-tests | cypress, run, --reporter, json-stream, --browser, chrome, --headed | project | dichiarato | .github/workflows/ui-tests/run_for_env.sh:36 | CYPRESS_baseUrl=$CYPRESS_baseUrl NO_COLOR=1 cypress run --reporter json-stream --browser chrome --headed | Executes all five Cypress browser E2E specs against the live Bank of Anthos frontend. |  | cypress | ui |  | `{"services": [{"name": "frontend", "at": ".github/workflows/ui-tests/run_for_env.sh:36"}], "env": [{"name": "CYPRESS_baseUrl", "at": ".github/workflows/ui-tests/run_for_env.sh:36"}], "tools": [{"name": "cypress", "at": ".github/workflows/ui-tests/Dockerfile:12"}]}` | not measured | web | 80 | kubernetes-manifests/frontend.yaml:27 |  |  |  |  | `{"NO_COLOR": "1"}` |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | surface | port | rests_on | note | needs | in_daodan | port_in | shell | env |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| starts | frontend | Web frontend | src/frontend | uv, run, python, frontend.py | proposal | proposto | Starts the frontend Flask development server directly without Gunicorn. | frontend.py exposes a __main__ entrypoint calling FRONTEND.run() for local development without Gunicorn. | web |  | src/frontend/frontend.py:768, src/frontend/frontend.py:771, src/frontend/pyproject.toml:16 | FRONTEND.run() takes no port argument, so Flask falls back to its default port 5000 (not declared in project files). | `{"env": [{"name": "TRANSACTIONS_API_ADDR", "at": "src/frontend/frontend.py:663"}, {"name": "USERSERVICE_API_ADDR", "at": "src/frontend/frontend.py:665"}, {"name": "BALANCES_API_ADDR", "at": "src/frontend/frontend.py:667"}, {"name": "HISTORY_API_ADDR", "at": "src/frontend/frontend.py:669"}, {"name": "CONTACTS_API_ADDR", "at": "src/frontend/frontend.py:673"}, {"name": "PUB_KEY_PATH", "at": "src/frontend/frontend.py:674"}, {"name": "LOCAL_ROUTING_NUM", "at": "src/frontend/frontend.py:675"}, {"name": "ENABLE_TRACING", "at": "src/frontend/frontend.py:726"}]}` | not measured |  |  |  |
| debug | frontend | Web frontend | src/frontend | uv, run, python, -m, debugpy, --listen, 0.0.0.0:5678, frontend.py | proposal | proposto | Runs the frontend Flask app with a debugpy server listening on port 5678. | No debug configuration is declared; debugpy is the standard Python remote debugger for launching frontend.py. | web |  | src/frontend/frontend.py:768, src/frontend/Dockerfile:49 |  |  | not measured |  |  |  |
| debug | userservice |  | src/accounts/userservice | uv, run, python, -m, debugpy, --listen, 0.0.0.0:5678, userservice.py | proposal | proposto | Runs userservice with debugpy listening on port 5678. | No debug configuration is declared; debugpy is the standard Python debugger for userservice.py. |  |  | src/accounts/userservice/userservice.py:252, src/accounts/userservice/Dockerfile:49 |  |  | not measured |  |  |  |
| debug | contacts |  | src/accounts/contacts | uv, run, python, -m, debugpy, --listen, 0.0.0.0:5678, contacts.py | proposal | proposto | Runs contacts with debugpy listening on port 5678. | No debug configuration is declared; debugpy is the standard Python debugger for contacts.py. |  |  | src/accounts/contacts/contacts.py:227, src/accounts/contacts/Dockerfile:48 |  |  | not measured |  |  |  |
| builds | accounts-db |  | src/accounts/accounts-db | docker, build, -t, accounts-db, . | proposal | proposto | Builds the PostgreSQL accounts-db container image with schema and seed init scripts. | Skaffold builds the accounts-db container image from src/accounts/accounts-db/Dockerfile. |  |  | src/accounts/accounts-db/Dockerfile:15, src/accounts/accounts-db/skaffold.yaml:27 |  |  | not measured |  |  |  |
| starts | accounts-db |  | src/accounts/accounts-db | docker, run, --rm, -p, 5432:5432, -e, POSTGRES_DB=$POSTGRES_DB, -e, POSTGRES_USER=$POSTGRES_USER, -e, POSTGRES_PASSWORD=$POSTGRES_PASSWORD, -e, USE_DEMO_DATA=True, -e, LOCAL_ROUTING_NUM=883745000, accounts-db | proposal | proposto | Starts the accounts-db PostgreSQL container locally on port 5432 with schema and optional demo data. | accounts-db is defined as a PostgreSQL container image initialized on first startup via /docker-entrypoint-initdb.d. |  | 5432 | src/accounts/accounts-db/Dockerfile:15, kubernetes-manifests/accounts-db.yaml:93, src/accounts/accounts-db/initdb/1-load-testdata.sh:27 |  | `{"env": [{"name": "POSTGRES_DB", "at": "src/accounts/accounts-db/initdb/1-load-testdata.sh:28"}, {"name": "POSTGRES_USER", "at": "src/accounts/accounts-db/initdb/1-load-testdata.sh:29"}, {"name": "POSTGRES_PASSWORD", "at": "kubernetes-manifests/accounts-db.yaml:19"}, {"name": "USE_DEMO_DATA", "at": "src/accounts/accounts-db/initdb/1-load-testdata.sh:20"}, {"name": "LOCAL_ROUTING_NUM", "at": "src/accounts/accounts-db/initdb/1-load-testdata.sh:30"}]}` | not measured | kubernetes-manifests/accounts-db.yaml:93 | yes |  |
| starts | balancereader |  | src/ledger/balancereader | ../../../mvnw, spring-boot:run | proposal | proposto | Starts the balancereader Spring Boot service locally on PORT. | balancereader is a Spring Boot application packaged with spring-boot-maven-plugin and launched by Jib in containers. |  | 8080 | src/ledger/balancereader/pom.xml:190, src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderApplication.java:54, kubernetes-manifests/balance-reader.yaml:70 |  | `{"services": [{"name": "ledger-db", "at": "kubernetes-manifests/ledger-db.yaml:21"}], "env": [{"name": "VERSION", "at": "src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderApplication.java:45"}, {"name": "PORT", "at": "src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderApplication.java:46"}, {"name": "LOCAL_ROUTING_NUM", "at": "src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderApplication.java:47"}, {"name": "PUB_KEY_PATH", "at": "src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderApplication.java:48"}, {"name": "SPRING_DATASOURCE_URL", "at": "src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderApplication.java:49"}, {"name": "SPRING_DATASOURCE_USERNAME", "at": "src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderApplication.java:50"}, {"name": "SPRING_DATASOURCE_PASSWORD", "at": "src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderApplication.java:51"}, {"name": "ENABLE_TRACING", "at": "src/ledger/balancereader/src/main/resources/application.properties:19"}]}` | not measured | kubernetes-manifests/balance-reader.yaml:70 |  |  |
| debug | balancereader |  | src/ledger/balancereader | ../../../mvnw, spring-boot:run, -Dspring-boot.run.jvmArguments=-agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=*:5005 | proposal | proposto | Starts balancereader with JDWP remote debugging enabled on port 5005. | No debug configuration is declared; JDWP agent attachment is the standard JVM debugging mechanism. |  |  | src/ledger/balancereader/pom.xml:190, src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderApplication.java:54 |  |  | not measured |  |  |  |
| starts | ledgerwriter |  | src/ledger/ledgerwriter | ../../../mvnw, spring-boot:run | proposal | proposto | Starts the ledgerwriter Spring Boot service locally on PORT. | ledgerwriter is a Spring Boot application packaged with spring-boot-maven-plugin and launched by Jib in containers. |  | 8080 | src/ledger/ledgerwriter/pom.xml:180, src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterApplication.java:56, kubernetes-manifests/ledger-writer.yaml:70 |  | `{"services": [{"name": "ledger-db", "at": "kubernetes-manifests/ledger-db.yaml:21"}, {"name": "balancereader", "at": "src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterController.java:86"}], "env": [{"name": "VERSION", "at": "src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterApplication.java:46"}, {"name": "PORT", "at": "src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterApplication.java:47"}, {"name": "LOCAL_ROUTING_NUM", "at": "src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterApplication.java:48"}, {"name": "BALANCES_API_ADDR", "at": "src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterApplication.java:49"}, {"name": "PUB_KEY_PATH", "at": "src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterApplication.java:50"}, {"name": "SPRING_DATASOURCE_URL", "at": "src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterApplication.java:51"}, {"name": "SPRING_DATASOURCE_USERNAME", "at": "src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterApplication.java:52"}, {"name": "SPRING_DATASOURCE_PASSWORD", "at": "src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterApplication.java:53"}, {"name": "ENABLE_TRACING", "at": "src/ledger/ledgerwriter/src/main/resources/application.properties:19"}]}` | not measured | kubernetes-manifests/ledger-writer.yaml:70 |  |  |
| debug | ledgerwriter |  | src/ledger/ledgerwriter | ../../../mvnw, spring-boot:run, -Dspring-boot.run.jvmArguments=-agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=*:5005 | proposal | proposto | Starts ledgerwriter with JDWP remote debugging enabled on port 5005. | No debug configuration is declared; JDWP agent attachment is the standard JVM debugging mechanism. |  |  | src/ledger/ledgerwriter/pom.xml:180, src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterApplication.java:56 |  |  | not measured |  |  |  |
| starts | transactionhistory |  | src/ledger/transactionhistory | ../../../mvnw, spring-boot:run, -Dspring-boot.run.main-class=anthos.samples.bankofanthos.transactionhistory.TransactionHistoryApplication | proposal | proposto | Starts the transactionhistory Spring Boot service locally on PORT. | transactionhistory is a Spring Boot application; explicit main-class works around the TransActionHistoryApplication typo in pom.xml:193. |  | 8080 | src/ledger/transactionhistory/pom.xml:190, src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryApplication.java:54, kubernetes-manifests/transaction-history.yaml:70 |  | `{"services": [{"name": "ledger-db", "at": "kubernetes-manifests/ledger-db.yaml:21"}], "env": [{"name": "VERSION", "at": "src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryApplication.java:45"}, {"name": "PORT", "at": "src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryApplication.java:46"}, {"name": "LOCAL_ROUTING_NUM", "at": "src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryApplication.java:47"}, {"name": "PUB_KEY_PATH", "at": "src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryApplication.java:48"}, {"name": "SPRING_DATASOURCE_URL", "at": "src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryApplication.java:49"}, {"name": "SPRING_DATASOURCE_USERNAME", "at": "src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryApplication.java:50"}, {"name": "SPRING_DATASOURCE_PASSWORD", "at": "src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryApplication.java:51"}, {"name": "ENABLE_TRACING", "at": "src/ledger/transactionhistory/src/main/resources/application.properties:19"}]}` | not measured | kubernetes-manifests/transaction-history.yaml:70 |  |  |
| debug | transactionhistory |  | src/ledger/transactionhistory | ../../../mvnw, spring-boot:run, -Dspring-boot.run.main-class=anthos.samples.bankofanthos.transactionhistory.TransactionHistoryApplication, -Dspring-boot.run.jvmArguments=-agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=*:5005 | proposal | proposto | Starts transactionhistory with JDWP remote debugging enabled on port 5005. | No debug configuration is declared; JDWP agent attachment is the standard JVM debugging mechanism. |  |  | src/ledger/transactionhistory/pom.xml:190, src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryApplication.java:54 |  |  | not measured |  |  |  |
| builds | ledger-db |  | src/ledger/ledger-db | docker, build, -t, ledger-db, . | proposal | proposto | Builds the PostgreSQL ledger-db container image with schema and transaction seed scripts. | Skaffold builds the ledger-db container image from src/ledger/ledger-db/Dockerfile. |  |  | src/ledger/ledger-db/Dockerfile:15, src/ledger/ledger-db/skaffold.yaml:27 |  |  | not measured |  |  |  |
| starts | ledger-db |  | src/ledger/ledger-db | docker, run, --rm, -p, 5432:5432, -e, POSTGRES_DB=$POSTGRES_DB, -e, POSTGRES_USER=$POSTGRES_USER, -e, POSTGRES_PASSWORD=$POSTGRES_PASSWORD, -e, USE_DEMO_DATA=True, -e, LOCAL_ROUTING_NUM=883745000, ledger-db | proposal | proposto | Starts the ledger-db PostgreSQL container locally on port 5432 with schema and optional demo transactions. | ledger-db is defined as a PostgreSQL container image initialized on first startup via /docker-entrypoint-initdb.d. |  | 5432 | src/ledger/ledger-db/Dockerfile:15, kubernetes-manifests/ledger-db.yaml:94, src/ledger/ledger-db/initdb/1_create_transactions.sh:34 |  | `{"env": [{"name": "POSTGRES_DB", "at": "src/ledger/ledger-db/initdb/1_create_transactions.sh:35"}, {"name": "POSTGRES_USER", "at": "src/ledger/ledger-db/initdb/1_create_transactions.sh:36"}, {"name": "POSTGRES_PASSWORD", "at": "kubernetes-manifests/ledger-db.yaml:18"}, {"name": "USE_DEMO_DATA", "at": "src/ledger/ledger-db/initdb/1_create_transactions.sh:27"}, {"name": "LOCAL_ROUTING_NUM", "at": "src/ledger/ledger-db/initdb/1_create_transactions.sh:64"}]}` | not measured | kubernetes-manifests/ledger-db.yaml:94 | yes |  |
| debug | ledgermonolith |  | src/ledgermonolith | java, -agentlib:jdwp=transport=dt_socket,server=y,suspend=n,address=*:5005, -jar, target/ledgermonolith-1.0.jar | proposal | proposto | Runs the ledgermonolith JAR with JDWP remote debugging enabled on port 5005. | No debug configuration is declared; JDWP agent attachment is the standard JVM debugging mechanism. |  |  | src/ledgermonolith/init/install-script.sh:118, src/ledgermonolith/scripts/build-artifacts.sh:44 |  |  | not measured |  |  |  |
| debug | loadgenerator |  | src/loadgenerator | uv, run, python, -m, debugpy, --listen, 0.0.0.0:5678, -m, locust, --host=http://$FRONTEND_ADDR, --headless | proposal | proposto | Runs the Locust loadgenerator under debugpy with gevent debugging enabled. | Dockerfile sets GEVENT_SUPPORT=True for debugger compatibility but declares no debug command; debugpy attaches to Python/gevent. |  |  | src/loadgenerator/Dockerfile:43, src/loadgenerator/Dockerfile:49 |  |  | not measured |  | yes | `{"GEVENT_SUPPORT": "True"}` |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| VERSION | Service version string returned by /version; Java services abort startup if unset. | no | frontend, userservice, contacts, balancereader, ledgerwriter, transactionhistory, ledgermonolith | starts | src/frontend/frontend.py:69, src/accounts/userservice/userservice.py:238, src/accounts/contacts/contacts.py:214, src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderApplication.java:45, src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterApplication.java:46, src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryApplication.java:45, src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithApplication.java:39 | yes |  | `[{"where": "deployment", "at": "kubernetes-manifests/frontend.yaml:68", "how": "literal"}, {"where": "deployment", "at": "kubernetes-manifests/userservice.yaml:68", "how": "literal"}, {"where": "deployment", "at": "kubernetes-manifests/contacts.yaml:68", "how": "literal"}, {"where": "deployment", "at": "kubernetes-manifests/balance-reader.yaml:68", "how": "literal"}, {"where": "deployment", "at": "kubernetes-manifests/ledger-writer.yaml:68", "how": "literal"}, {"where": "deployment", "at": "kubernetes-manifests/transaction-history.yaml:68", "how": "literal"}, {"where": "env file", "at": "src/ledgermonolith/init/ledgermonolith.env", "how": "literal"}]` |  |
| PORT | HTTP listening port for each web and API service (8080 in Kubernetes manifests). | no | frontend, userservice, contacts, balancereader, ledgerwriter, transactionhistory, ledgermonolith | starts | src/frontend/Dockerfile:49, src/accounts/userservice/Dockerfile:49, src/accounts/contacts/Dockerfile:48, src/ledger/balancereader/src/main/resources/application.properties:15, src/ledger/ledgerwriter/src/main/resources/application.properties:15, src/ledger/transactionhistory/src/main/resources/application.properties:15, src/ledgermonolith/src/main/resources/application.properties:1 | yes |  | `[{"where": "deployment", "at": "kubernetes-manifests/frontend.yaml:70", "how": "literal"}, {"where": "deployment", "at": "kubernetes-manifests/userservice.yaml:70", "how": "literal"}, {"where": "deployment", "at": "kubernetes-manifests/contacts.yaml:70", "how": "literal"}, {"where": "deployment", "at": "kubernetes-manifests/balance-reader.yaml:70", "how": "literal"}, {"where": "deployment", "at": "kubernetes-manifests/ledger-writer.yaml:70", "how": "literal"}, {"where": "deployment", "at": "kubernetes-manifests/transaction-history.yaml:70", "how": "literal"}, {"where": "env file", "at": "src/ledgermonolith/init/ledgermonolith.env", "how": "literal"}]` |  |
| LOCAL_ROUTING_NUM | Nine-digit bank routing number identifying internal Bank of Anthos accounts. | no | frontend, contacts, accounts-db, balancereader, ledgerwriter, transactionhistory, ledger-db, ledgermonolith | starts, prepares | src/frontend/frontend.py:675, src/accounts/contacts/contacts.py:215, src/accounts/accounts-db/initdb/1-load-testdata.sh:30, src/ledger/ledger-db/initdb/1_create_transactions.sh:64, src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderApplication.java:47, src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterApplication.java:48, src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryApplication.java:47, src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithApplication.java:41 | yes |  | `[{"where": "deployment", "at": "kubernetes-manifests/config.yaml:20", "how": "literal"}, {"where": "deployment", "at": "src/ledgermonolith/config.yaml:21", "how": "literal"}, {"where": "env file", "at": "src/ledgermonolith/init/ledgermonolith.env", "how": "literal"}]` |  |
| PUB_KEY_PATH | Filesystem path to the PEM-encoded RS256 public key used to verify JWTs. | no | frontend, userservice, contacts, balancereader, ledgerwriter, transactionhistory, ledgermonolith | starts | src/frontend/frontend.py:674, src/accounts/userservice/userservice.py:241, src/accounts/contacts/contacts.py:216, src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/JWTVerifierGenerator.java:46, src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/JWTVerifierGenerator.java:46, src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/JWTVerifierGenerator.java:45, src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/JWTVerifierGenerator.java:46 | yes |  | `[{"where": "deployment", "at": "kubernetes-manifests/config.yaml:21", "how": "literal"}, {"where": "deployment", "at": "src/ledgermonolith/config.yaml:22", "how": "literal"}, {"where": "env file", "at": "src/ledgermonolith/init/ledgermonolith.env", "how": "literal"}]` |  |
| PRIV_KEY_PATH | Filesystem path to the mounted PEM-encoded RS256 private key file used by userservice to sign JWTs. | no | userservice | starts | src/accounts/userservice/userservice.py:240 | yes |  | `[{"where": "deployment", "at": "kubernetes-manifests/userservice.yaml:76", "how": "literal"}]` |  |
| TOKEN_EXPIRY_SECONDS | Lifetime in seconds for JWT tokens issued by userservice. | no | userservice | starts | src/accounts/userservice/userservice.py:239 | yes |  | `[{"where": "deployment", "at": "kubernetes-manifests/userservice.yaml:74", "how": "literal"}]` |  |
| TRANSACTIONS_API_ADDR | Host and port of ledgerwriter (or ledgermonolith) for submitting transactions. | no | frontend | starts | src/frontend/frontend.py:663 | yes |  | `[{"where": "deployment", "at": "kubernetes-manifests/config.yaml:28", "how": "literal"}, {"where": "deployment", "at": "src/ledgermonolith/config.yaml:31", "how": "literal"}]` |  |
| BALANCES_API_ADDR | Host and port of balancereader (or ledgermonolith) for querying account balances. | no | frontend, ledgerwriter | starts | src/frontend/frontend.py:667, src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterController.java:86 | yes |  | `[{"where": "deployment", "at": "kubernetes-manifests/config.yaml:29", "how": "literal"}, {"where": "deployment", "at": "src/ledgermonolith/config.yaml:32", "how": "literal"}]` |  |
| HISTORY_API_ADDR | Host and port of transactionhistory (or ledgermonolith) for fetching account history. | no | frontend | starts | src/frontend/frontend.py:669 | yes |  | `[{"where": "deployment", "at": "kubernetes-manifests/config.yaml:30", "how": "literal"}, {"where": "deployment", "at": "src/ledgermonolith/config.yaml:33", "how": "literal"}]` |  |
| CONTACTS_API_ADDR | Host and port of the contacts service. | no | frontend | starts | src/frontend/frontend.py:673 | yes |  | `[{"where": "deployment", "at": "kubernetes-manifests/config.yaml:31", "how": "literal"}, {"where": "deployment", "at": "src/ledgermonolith/config.yaml:34", "how": "literal"}]` |  |
| USERSERVICE_API_ADDR | Host and port of userservice for registration and login. | no | frontend | starts | src/frontend/frontend.py:665, src/frontend/frontend.py:671 | yes |  | `[{"where": "deployment", "at": "kubernetes-manifests/config.yaml:32", "how": "literal"}, {"where": "deployment", "at": "src/ledgermonolith/config.yaml:35", "how": "literal"}]` |  |
| ACCOUNTS_DB_URI | SQLAlchemy PostgreSQL connection URI (including credentials) for accounts-db. | yes | userservice, contacts | starts | src/accounts/userservice/userservice.py:245, src/accounts/contacts/contacts.py:220 | yes |  | `[{"where": "deployment", "at": "kubernetes-manifests/accounts-db.yaml:17", "how": "literal"}]` |  |
| SPRING_DATASOURCE_URL | JDBC connection URL for ledger-db PostgreSQL. | no | balancereader, ledgerwriter, transactionhistory, ledgermonolith | starts | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderApplication.java:49, src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterApplication.java:51, src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryApplication.java:49, src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithApplication.java:43 | yes |  | `[{"where": "deployment", "at": "kubernetes-manifests/ledger-db.yaml:21", "how": "literal"}, {"where": "env file", "at": "src/ledgermonolith/init/ledgermonolith.env", "how": "literal"}]` |  |
| SPRING_DATASOURCE_USERNAME | Database username for ledger-db JDBC connections. | no | balancereader, ledgerwriter, transactionhistory, ledgermonolith | starts | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderApplication.java:50, src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterApplication.java:52, src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryApplication.java:50, src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithApplication.java:44 | yes |  | `[{"where": "deployment", "at": "kubernetes-manifests/ledger-db.yaml:22", "how": "literal"}, {"where": "env file", "at": "src/ledgermonolith/init/ledgermonolith.env", "how": "literal"}]` |  |
| SPRING_DATASOURCE_PASSWORD | Database password for ledger-db JDBC connections. | yes | balancereader, ledgerwriter, transactionhistory, ledgermonolith | starts | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderApplication.java:51, src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterApplication.java:53, src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryApplication.java:51, src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithApplication.java:45 | yes |  | `[{"where": "deployment", "at": "kubernetes-manifests/ledger-db.yaml:20", "how": "literal"}, {"where": "env file", "at": "src/ledgermonolith/init/ledgermonolith.env", "how": "literal"}]` |  |
| POSTGRES_DB | PostgreSQL database name initialized on container startup. | no | accounts-db, ledger-db, ledgermonolith | starts, prepares | src/accounts/accounts-db/initdb/1-load-testdata.sh:28, src/ledger/ledger-db/initdb/1_create_transactions.sh:35 | yes |  | `[{"where": "deployment", "at": "kubernetes-manifests/accounts-db.yaml:18", "how": "literal"}, {"where": "deployment", "at": "kubernetes-manifests/ledger-db.yaml:17", "how": "literal"}, {"where": "env file", "at": "src/ledgermonolith/init/ledgermonolith.env", "how": "literal"}]` |  |
| POSTGRES_USER | PostgreSQL superuser name used by database initialization scripts. | no | accounts-db, ledger-db, ledgermonolith | starts, prepares | src/accounts/accounts-db/initdb/1-load-testdata.sh:29, src/ledger/ledger-db/initdb/1_create_transactions.sh:36 | yes |  | `[{"where": "deployment", "at": "kubernetes-manifests/accounts-db.yaml:20", "how": "literal"}, {"where": "deployment", "at": "kubernetes-manifests/ledger-db.yaml:19", "how": "literal"}, {"where": "env file", "at": "src/ledgermonolith/init/ledgermonolith.env", "how": "literal"}]` |  |
| POSTGRES_PASSWORD | PostgreSQL database password for accounts-db and ledger-db containers. | yes | accounts-db, ledger-db, ledgermonolith | starts, prepares | src/ledger/ledger-db/initdb/1_create_transactions.sh:37 | yes |  | `[{"where": "deployment", "at": "kubernetes-manifests/accounts-db.yaml:19", "how": "literal"}, {"where": "deployment", "at": "kubernetes-manifests/ledger-db.yaml:18", "how": "literal"}, {"where": "env file", "at": "src/ledgermonolith/init/ledgermonolith.env", "how": "literal"}]` |  |
| USE_DEMO_DATA | Enables seeding demo users, contacts, and historical transactions when set to True. | no | accounts-db, ledger-db, ledgermonolith | starts, prepares | src/accounts/accounts-db/initdb/1-load-testdata.sh:20, src/ledger/ledger-db/initdb/1_create_transactions.sh:27 | no |  | `[{"where": "deployment", "at": "kubernetes-manifests/config.yaml:39", "how": "literal"}, {"where": "deployment", "at": "src/ledgermonolith/config.yaml:42", "how": "literal"}, {"where": "env file", "at": "src/ledgermonolith/init/ledgermonolith.env", "how": "literal"}]` | demo user and transaction seeding |
| ENABLE_TRACING | Toggles OpenTelemetry / Spring Cloud GCP tracing export; Python services raise KeyError if unset. | no | frontend, userservice, contacts, balancereader, ledgerwriter, transactionhistory, ledgermonolith | starts | src/frontend/frontend.py:726, src/accounts/userservice/userservice.py:225, src/accounts/contacts/contacts.py:200, src/ledger/balancereader/src/main/resources/application.properties:19, src/ledger/ledgerwriter/src/main/resources/application.properties:19, src/ledger/transactionhistory/src/main/resources/application.properties:19, src/ledgermonolith/src/main/resources/application.properties:19 | yes |  | `[{"where": "deployment", "at": "kubernetes-manifests/frontend.yaml:72", "how": "literal"}, {"where": "deployment", "at": "kubernetes-manifests/userservice.yaml:72", "how": "literal"}, {"where": "deployment", "at": "kubernetes-manifests/contacts.yaml:72", "how": "literal"}, {"where": "deployment", "at": "kubernetes-manifests/balance-reader.yaml:72", "how": "literal"}, {"where": "deployment", "at": "kubernetes-manifests/ledger-writer.yaml:72", "how": "literal"}, {"where": "deployment", "at": "kubernetes-manifests/transaction-history.yaml:72", "how": "literal"}, {"where": "env file", "at": "src/ledgermonolith/init/ledgermonolith.env", "how": "literal"}]` |  |
| ENABLE_METRICS | Controls whether Java microservices push Micrometer metrics to Google Cloud Stackdriver. | no | balancereader, ledgerwriter, transactionhistory | starts | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderApplication.java:88, src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterApplication.java:95, src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryApplication.java:88 | no | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderApplication.java:86 | `[{"where": "deployment", "at": "kubernetes-manifests/balance-reader.yaml:74", "how": "literal"}, {"where": "deployment", "at": "kubernetes-manifests/ledger-writer.yaml:74", "how": "literal"}, {"where": "deployment", "at": "kubernetes-manifests/transaction-history.yaml:74", "how": "literal"}, {"where": "env file", "at": "src/ledgermonolith/init/ledgermonolith.env", "how": "literal"}]` | Stackdriver metrics export |
| LOG_LEVEL | Logging verbosity for Gunicorn, Locust, and Log4j2. | no | frontend, userservice, contacts, balancereader, ledgerwriter, transactionhistory, ledgermonolith, loadgenerator | starts | src/frontend/Dockerfile:49, src/accounts/userservice/Dockerfile:49, src/accounts/contacts/Dockerfile:48, src/loadgenerator/Dockerfile:49, src/ledger/balancereader/src/main/resources/log4j2.xml:29, src/ledger/ledgerwriter/src/main/resources/log4j2.xml:29, src/ledger/transactionhistory/src/main/resources/log4j2.xml:29, src/ledgermonolith/src/main/resources/log4j2.xml:29 | no | src/frontend/Dockerfile:40 | `[{"where": "dockerfile", "at": "src/frontend/Dockerfile:40", "how": "literal"}, {"where": "dockerfile", "at": "src/accounts/userservice/Dockerfile:40", "how": "literal"}, {"where": "dockerfile", "at": "src/accounts/contacts/Dockerfile:40", "how": "literal"}, {"where": "dockerfile", "at": "src/loadgenerator/Dockerfile:46", "how": "literal"}, {"where": "deployment", "at": "kubernetes-manifests/frontend.yaml:76", "how": "literal"}, {"where": "deployment", "at": "kubernetes-manifests/userservice.yaml:78", "how": "literal"}, {"where": "deployment", "at": "kubernetes-manifests/contacts.yaml:74", "how": "literal"}, {"where": "deployment", "at": "kubernetes-manifests/balance-reader.yaml:82", "how": "literal"}, {"where": "deployment", "at": "kubernetes-manifests/ledger-writer.yaml:78", "how": "literal"}, {"where": "deployment", "at": "kubernetes-manifests/transaction-history.yaml:86", "how": "literal"}, {"where": "deployment", "at": "kubernetes-manifests/loadgenerator.yaml:48", "how": "literal"}]` |  |
| SCHEME | URL scheme (http or https) used when constructing external redirects in frontend. | no | frontend | starts | src/frontend/frontend.py:681 | no | src/frontend/frontend.py:681 | `[{"where": "deployment", "at": "kubernetes-manifests/frontend.yaml:74", "how": "literal"}]` |  |
| DEFAULT_USERNAME | Optional default username pre-populated in the sign-in form. | no | frontend | starts | src/frontend/frontend.py:421 | no | src/frontend/frontend.py:421 | `[{"where": "deployment", "at": "kubernetes-manifests/frontend.yaml:77", "how": "reference"}]` | pre-filled login username |
| DEFAULT_PASSWORD | Optional default password pre-populated in the sign-in form from demo-data-config. | yes | frontend | starts | src/frontend/frontend.py:420 | no | src/frontend/frontend.py:420 | `[{"where": "deployment", "at": "kubernetes-manifests/frontend.yaml:82", "how": "reference"}]` | pre-filled login password |
| REGISTERED_OAUTH_CLIENT_ID | Allowed third-party OAuth client ID validated on /login?response_type=code. | no | frontend | starts | src/frontend/frontend.py:385, src/frontend/frontend.py:389 | no |  | `[{"where": "deployment", "at": "kubernetes-manifests/frontend.yaml:87", "how": "reference"}]` | OAuth 2.0 authorization code flow |
| ALLOWED_OAUTH_REDIRECT_URI | Allowed OAuth callback URI posted to with state and id_token on user consent. | no | frontend | starts | src/frontend/frontend.py:386, src/frontend/frontend.py:394 | no |  | `[{"where": "deployment", "at": "kubernetes-manifests/frontend.yaml:93", "how": "reference"}]` | OAuth 2.0 authorization code flow |
| BACKEND_TIMEOUT | HTTP timeout in seconds for frontend requests to backend services (default 4). | no | frontend | starts | src/frontend/frontend.py:677 | no | src/frontend/frontend.py:677 | `[{"where": "deployment", "at": "extras/postgres-hpa/kubernetes-manifests/frontend.yaml:75", "how": "literal"}]` |  |
| BANK_NAME | Custom bank display title shown in the navbar and page title (default Bank of Anthos). | no | frontend | starts | src/frontend/frontend.py:161 | no | src/frontend/frontend.py:161 |  |  |
| CYMBAL_LOGO | Switches frontend branding to CymbalBank logo and title when set to true. | no | frontend | starts | src/frontend/frontend.py:164 | no | src/frontend/frontend.py:164 |  |  |
| ENV_PLATFORM | Optional platform indicator (gcp, aws, azure, alibaba, local, onprem) for banner styling. | no | frontend | starts | src/frontend/frontend.py:741 | no | src/frontend/frontend.py:741 |  | cloud platform banner |
| METADATA_SERVER | Hostname of the GCE metadata server queried for cluster name and zone. | no | frontend | starts | src/frontend/frontend.py:684 | no | src/frontend/frontend.py:684 |  |  |
| CLUSTER_NAME | Fallback cluster name displayed in the footer and /whereami when metadata server is unreachable. | no | frontend | starts | src/frontend/frontend.py:689 | no | src/frontend/frontend.py:689 |  |  |
| POD_ZONE | Fallback zone name displayed in the footer and /whereami when metadata server is unreachable. | no | frontend | starts | src/frontend/frontend.py:705 | no | src/frontend/frontend.py:705 |  |  |
| POLL_MS | Polling interval in milliseconds for background LedgerReader threads (default 100). | no | balancereader, transactionhistory, ledgermonolith | starts | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/LedgerReader.java:52, src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/LedgerReader.java:51, src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerReader.java:52 | no | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/LedgerReader.java:52 | `[{"where": "deployment", "at": "kubernetes-manifests/balance-reader.yaml:76", "how": "literal"}, {"where": "deployment", "at": "kubernetes-manifests/transaction-history.yaml:76", "how": "literal"}]` |  |
| CACHE_SIZE | Maximum number of account entries held in Guava LoadingCache instances. | no | balancereader, transactionhistory, ledgermonolith | starts | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceCache.java:54, src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionCache.java:59, src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerReaderCache.java:59 | no | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceCache.java:54 | `[{"where": "deployment", "at": "kubernetes-manifests/balance-reader.yaml:78", "how": "literal"}, {"where": "deployment", "at": "kubernetes-manifests/transaction-history.yaml:78", "how": "literal"}]` |  |
| CACHE_MINUTES | Write expiration TTL in minutes for transaction history caches (default 60). | no | transactionhistory, ledgermonolith | starts | src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionCache.java:60, src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerReaderCache.java:60 | no | src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionCache.java:60 | `[{"where": "deployment", "at": "kubernetes-manifests/transaction-history.yaml:80", "how": "literal"}]` |  |
| HISTORY_LIMIT | Maximum number of recent transactions retained and returned per account (default 100). | no | transactionhistory, ledgermonolith | starts | src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryController.java:57, src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithController.java:68 | no | src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryController.java:57 | `[{"where": "deployment", "at": "kubernetes-manifests/transaction-history.yaml:82", "how": "literal"}]` |  |
| EXTRA_LATENCY_MILLIS | Optional sleep duration in milliseconds injected into GET /transactions/{accountId}. | no | transactionhistory, ledgermonolith | starts | src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryController.java:55, src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithController.java:66 | no | src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryController.java:55 |  | artificial response latency injection |
| JVM_OPTS | JVM heap and GC flags configured on Java microservice containers and monolith. | no | balancereader, ledgerwriter, transactionhistory, ledgermonolith | starts | kubernetes-manifests/balance-reader.yaml:79 | no |  | `[{"where": "deployment", "at": "kubernetes-manifests/balance-reader.yaml:80", "how": "literal"}, {"where": "deployment", "at": "kubernetes-manifests/ledger-writer.yaml:76", "how": "literal"}, {"where": "deployment", "at": "kubernetes-manifests/transaction-history.yaml:84", "how": "literal"}, {"where": "env file", "at": "src/ledgermonolith/init/ledgermonolith.env", "how": "literal"}]` |  |
| NAMESPACE | Kubernetes pod namespace used for Stackdriver resource labels and ephemeral PR deployments. | no | balancereader, ledgerwriter, transactionhistory | starts, builds, tests | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderApplication.java:127, src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterApplication.java:133, src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryApplication.java:127, .github/cloudbuild/ci-pr.yaml:68 | no |  | `[{"where": "deployment", "at": "kubernetes-manifests/balance-reader.yaml:83", "how": "reference"}, {"where": "deployment", "at": "kubernetes-manifests/ledger-writer.yaml:79", "how": "reference"}, {"where": "deployment", "at": "kubernetes-manifests/transaction-history.yaml:87", "how": "reference"}, {"where": "ci", "at": ".github/cloudbuild/ci-pr.yaml:93", "how": "variable"}]` | Kubernetes namespace label on Stackdriver metrics and PR CI namespace |
| HOSTNAME | Kubernetes pod name (expected to contain a hyphen) used by Java services to label Stackdriver metrics when ENABLE_METRICS is not false. | no | balancereader, ledgerwriter, transactionhistory | starts | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderApplication.java:120, src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterApplication.java:126, src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryApplication.java:120 | no |  |  | Stackdriver metrics k8s_container resource labels |
| FRONTEND_ADDR | Host and port of the frontend targeted by the Locust load generator. | no | loadgenerator | starts | src/loadgenerator/Dockerfile:49 | yes |  | `[{"where": "deployment", "at": "kubernetes-manifests/loadgenerator.yaml:44", "how": "literal"}]` |  |
| USERS | Number of concurrent simulated Locust users (default 10). | no | loadgenerator | starts | src/loadgenerator/Dockerfile:49 | no | src/loadgenerator/Dockerfile:49 | `[{"where": "deployment", "at": "kubernetes-manifests/loadgenerator.yaml:46", "how": "literal"}]` |  |
| CYPRESS_baseUrl | Base URL of the deployed Bank of Anthos frontend under Cypress E2E testing. | no | .github/workflows/ui-tests | tests | .github/workflows/ui-tests/run_for_env.sh:20, .github/workflows/ui-tests/run_for_env.sh:36 | yes |  | `[{"where": "ci", "at": ".github/cloudbuild/ci-pr.yaml:76", "how": "variable"}, {"where": "script", "at": "Makefile:84", "how": "reference"}]` |  |
| ROLLOUT | Release/PR rollout identifier used when uploading failed Cypress screenshots. | no | .github/workflows/ui-tests | tests | .github/workflows/ui-tests/run_for_env.sh:40 | no |  | `[{"where": "ci", "at": ".github/cloudbuild/ci-pr.yaml:82", "how": "variable"}]` | GCS screenshot upload path on failure |
| ARTIFACTS_BUCKET_NAME | Google Cloud Storage bucket URI where Cypress failure screenshots are uploaded. | no | .github/workflows/ui-tests | tests | .github/workflows/ui-tests/run_for_env.sh:40 | no |  | `[{"where": "ci", "at": ".github/cloudbuild/ci-pr.yaml:83", "how": "variable"}]` | GCS screenshot upload on failure |
| ANTHOS_MEMBERSHIP | Anthos Fleet membership resource path used by run_for_env.sh to resolve CYPRESS_baseUrl when unset. | no | .github/workflows/ui-tests | tests | .github/workflows/ui-tests/run_for_env.sh:22 | no |  |  | automatic staging/production frontend URL lookup in Cloud Deploy |
| PIPELINE | Cloud Deploy delivery pipeline name used to construct ARTIFACTS_BUCKET_NAME when CYPRESS_baseUrl is unset. | no | .github/workflows/ui-tests | tests | .github/workflows/ui-tests/run_for_env.sh:23 | no |  |  | automatic delivery artifacts bucket resolution in Cloud Deploy |
| PROJECT | GCP project ID used by run_for_env.sh to construct ARTIFACTS_BUCKET_NAME when CYPRESS_baseUrl is unset. | no | .github/workflows/ui-tests | tests | .github/workflows/ui-tests/run_for_env.sh:23 | no |  |  | automatic delivery artifacts bucket resolution in Cloud Deploy |
| E2E_FLAGS | Optional extra arguments (such as --spec) passed to Cypress by make test-e2e. | no | .github/workflows/ui-tests | tests | Makefile:84 | no |  | `[{"where": "docs", "at": ".github/workflows/ui-tests/README.md:46", "how": "literal"}]` | Cypress CLI flags for make test-e2e |
| PROJECT_ID | Google Cloud project ID for GKE deployment, Artifact Registry, and GCE monolith provisioning. | no | bank-of-anthos, ledgermonolith | starts, builds, release | Makefile:101, src/ledgermonolith/scripts/build-artifacts.sh:21, src/ledgermonolith/scripts/deploy-monolith.sh:19 | yes |  | `[{"where": "docs", "at": "docs/development.md:10", "how": "literal"}]` |  |
| ZONE | Google Cloud compute zone for GKE cluster operations and ledgermonolith VM creation. | no | bank-of-anthos, ledgermonolith | starts, release | Makefile:103, src/ledgermonolith/scripts/deploy-monolith.sh:22 | yes |  |  |  |
| GCS_BUCKET | Google Cloud Storage bucket holding built ledgermonolith JAR and init artifacts. | no | ledgermonolith | builds, starts, release | src/ledgermonolith/scripts/build-artifacts.sh:24, src/ledgermonolith/scripts/deploy-monolith.sh:32 | no | src/ledgermonolith/scripts/deploy-monolith.sh:34 |  |  |
| CONTAINER_REGISTRY | Container registry repository passed to Skaffold during Cloud Build PR builds. | no | bank-of-anthos | builds | .github/cloudbuild/ci-pr.yaml:46 | yes |  | `[{"where": "ci", "at": ".github/cloudbuild/ci-pr.yaml:96", "how": "variable"}]` |  |
| CACHE | Skaffold cache filename inside the Cloud Build workspace. | no | bank-of-anthos | builds | .github/cloudbuild/ci-pr.yaml:46 | no |  | `[{"where": "ci", "at": ".github/cloudbuild/ci-pr.yaml:97", "how": "variable"}]` |  |
| MAVEN_USER_HOME | Custom Maven local repository path used during Cloud Build runs. | no | bank-of-anthos, balancereader, ledgerwriter, transactionhistory | builds, tests | .github/cloudbuild/ci-pr.yaml:45, src/ledger/cloudbuild.yaml:33 | no |  | `[{"where": "ci", "at": ".github/cloudbuild/ci-pr.yaml:95", "how": "literal"}, {"where": "ci", "at": "src/ledger/cloudbuild.yaml:37", "how": "literal"}]` |  |
| NEW_VERSION | Semantic version tag (vX.Y.Z) for the release build and manifest rendering script. | no | bank-of-anthos | release | docs/releasing/make-release.sh:29 | yes |  | `[{"where": "ci", "at": ".github/workflows/make-release.yaml:86", "how": "variable"}]` |  |
| REPO_PREFIX | Artifact Registry prefix for tagged release images. | no | bank-of-anthos | release | docs/releasing/make-release.sh:19 | no | docs/releasing/make-release.sh:19 | `[{"where": "ci", "at": ".github/workflows/make-release.yaml:87", "how": "variable"}]` |  |
| GCP_WORKLOAD_IDENTITY_PROVIDER | Google Cloud Workload Identity Federation provider for GitHub Actions release builds. | yes | bank-of-anthos | release | .github/workflows/make-release.yaml:70 | no |  | `[{"where": "ci", "at": ".github/workflows/make-release.yaml:70", "how": "secret"}]` |  |
| GCP_SERVICE_ACCOUNT | Google Cloud service account email impersonated during GitHub Actions releases. | yes | bank-of-anthos | release | .github/workflows/make-release.yaml:71 | no |  | `[{"where": "ci", "at": ".github/workflows/make-release.yaml:71", "how": "secret"}]` |  |
| GCP_CREDENTIALS_JSON | Fallback service account JSON key for GitHub Actions release authentication. | yes | bank-of-anthos | release | .github/workflows/make-release.yaml:72 | no |  | `[{"where": "ci", "at": ".github/workflows/make-release.yaml:72", "how": "secret"}]` |  |
| RELEASE_PAT | Optional GitHub personal access token for pushing release branches and creating PRs. | yes | bank-of-anthos | release | .github/workflows/make-release.yaml:44, .github/workflows/make-release.yaml:97 | no |  | `[{"where": "ci", "at": ".github/workflows/make-release.yaml:44", "how": "secret"}]` |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| userservice | Sign-in screen | form | @app.route('/login', methods=['POST']) | Sign in via the web login form using the seeded demo customer account (testuser, alice, bob, or eve). | src/frontend/frontend.py:431 | src/accounts/userservice/userservice.py:187 | `{"from": "seed", "user": "testuser", "env": ["DEFAULT_USERNAME", "DEFAULT_PASSWORD"], "at": "src/accounts/accounts-db/initdb/1-load-testdata.sh:64", "documented_in": "kubernetes-manifests/config.yaml:40"}` | tests of .github/workflows/ui-tests, Account overview display, Payment to a contact, External funds deposit, Customer sign-out, OAuth authorization and consent |
| userservice | Sign-up screen | form | @app.route("/signup", methods=['POST']) | Self-register a new bank customer account via /signup, which immediately signs in and sets the JWT token cookie. | src/frontend/frontend.py:577 | src/accounts/userservice/userservice.py:187 | `{"from": "registration", "env": [], "at": "src/accounts/userservice/userservice.py:119"}` | Customer registration, Customer sign-in, Synthetic load generation |
| contacts |  | token | @app.route("/contacts/<username>", methods=["GET"]) | RS256 Bearer JWT issued by userservice GET /login, verified against PUB_KEY_PATH and matched to the path username. | src/accounts/contacts/contacts.py:64 | src/accounts/contacts/contacts.py:77 | `{"from": "seed", "user": "testuser", "env": ["PUB_KEY_PATH", "PRIV_KEY_PATH"], "at": "src/accounts/userservice/userservice.py:200"}` | Account overview display, Payment to a contact, External funds deposit |
| balancereader |  | token | @GetMapping("/balances/{accountId}") | RS256 Bearer JWT verified by JWTVerifierGenerator and matched to the path accountId claim. | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderController.java:147 | src/ledger/balancereader/src/main/java/anthos/samples/bankofanthos/balancereader/BalanceReaderController.java:156 | `{"from": "seed", "user": "testuser", "env": ["PUB_KEY_PATH", "PRIV_KEY_PATH"], "at": "src/accounts/userservice/userservice.py:200"}` | Account overview display, Payment to a contact |
| ledgerwriter |  | token | @PostMapping(value = "/transactions", consumes = "application/json") | RS256 Bearer JWT verified by JWTVerifierGenerator; internal transfers must originate from the JWT acct claim. | src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterController.java:132 | src/ledger/ledgerwriter/src/main/java/anthos/samples/bankofanthos/ledgerwriter/LedgerWriterController.java:147 | `{"from": "seed", "user": "testuser", "env": ["PUB_KEY_PATH", "PRIV_KEY_PATH"], "at": "src/accounts/userservice/userservice.py:200"}` | Payment to a contact, External funds deposit |
| transactionhistory |  | token | @GetMapping("/transactions/{accountId}") | RS256 Bearer JWT verified by JWTVerifierGenerator and matched to the path accountId claim. | src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryController.java:166 | src/ledger/transactionhistory/src/main/java/anthos/samples/bankofanthos/transactionhistory/TransactionHistoryController.java:175 | `{"from": "seed", "user": "testuser", "env": ["PUB_KEY_PATH", "PRIV_KEY_PATH"], "at": "src/accounts/userservice/userservice.py:200"}` | Account overview display |
| ledgermonolith |  | token | @PostMapping(value = "/transactions", consumes = "application/json") | RS256 Bearer JWT verified by LedgerMonolithController for transactions, balances, and history endpoints. | src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithController.java:230 | src/ledgermonolith/src/main/java/anthos/samples/bankofanthos/ledgermonolith/LedgerMonolithController.java:245 | `{"from": "seed", "user": "testuser", "env": ["PUB_KEY_PATH", "PRIV_KEY_PATH"], "at": "src/accounts/userservice/userservice.py:200"}` | Monolith transaction submission, Monolith balance and history lookup |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| docs/ folder (except docs/releasing/make-release.sh) | Documentation, architecture diagrams, and guides, not runtime source code. |
| extras/ folder | Optional deployment add-ons (Cloud SQL, Istio, ASM, Apigee, Prometheus, Postgres HPA, Backup, TLS, Cloud Shell tutorial, and sample JWT secret manifest) not part of the default deployment. |
| .mvn/ folder and .github/ community/bot configs | Maven wrapper tooling and GitHub repository metadata (CODEOWNERS, issue/PR templates, Renovate, auto-approve, license header lint). |
| Cloud SQL managed database mode | Optional production/staging overlay replaces in-cluster PostgreSQL StatefulSets with Google Cloud SQL via cloud-sql-proxy sidecars (src/components/cloud-sql/ and extras/cloudsql/); not active in the default development manifests. |
| Cloud Deploy delivery pipelines | src/frontend/cloudbuild.yaml, src/accounts/cloudbuild.yaml, and src/ledger/cloudbuild.yaml trigger gcloud deploy releases create, whose target clusters and promotion rules are provisioned by iac/tf-multienv-cicd-anthos-autopilot/ rather than run locally. |
| PGPool Kubernetes operator (extras/postgres-hpa/helm-postgres-ha/pgpool-operator/pgpool.py) | Standalone optional Kopf operator under extras/ with no manifest or build wiring in the main system. |
| No database migration tool | Both accounts-db and ledger-db initialize schemas via one-shot PostgreSQL /docker-entrypoint-initdb.d SQL scripts rather than a migration framework. |
| No password reset, profile editing, or user deletion | User service only implements POST /users and GET /login; dati dell'utente, comunicazioni, and amministrazione areas are absent. |

### Of the graph

| what | class |
| --- | --- |
| frontend calls backend services through environment-configured base URIs (TRANSACTIONS_API_ADDR, BALANCES_API_ADDR, HISTORY_API_ADDR, CONTACTS_API_ADDR, USERSERVICE_API_ADDR) assembled in frontend.py:662-673; in monolith mode (src/ledgermonolith/config.yaml:31-33) the three ledger URIs point to ledgermonolith instead of the three ledger microservices | address_from_environment |
| frontend /home fans out balance, history, and contacts HTTP GET calls concurrently through TracedThreadPoolExecutor.submit -> ApiCall.make_call (src/frontend/frontend.py:145 -> src/frontend/traced_thread_pool_executor.py:34 -> src/frontend/api_call.py:45) | dynamic_dispatch |
| LedgerReader in balancereader, transactionhistory, and ledgermonolith invokes a registered lambda callback (callback.processTransaction) from a background polling thread (LedgerReader.java:135) | callback |
| frontend.py calls url_for('login', ...) and url_for('consent', ...) for redirects (lines 390, 395, 401, 459, 474, 509, 598); those endpoint names belong to the POST handlers, while the browser follows the HTTP 302 redirect with GET to login_page and consent_page | reverse_routing |
| GET /version on all 7 services and GET /whereami on frontend have no caller in the repository | no_caller_in_repository |
| ledgermonolith GET /version, GET /ready, and GET /healthy have no Kubernetes probe or in-repo caller because ledgermonolith runs as a systemd service on a GCE VM | no_caller_in_repository |
| frontend.py:541 posts id_token and state to a runtime redirect_uri query parameter validated against ALLOWED_OAUTH_REDIRECT_URI; the external OAuth/Apigee server lives outside the repository | dynamic_url |
| transactionhistory/pom.xml:193 declares mainClass with a typo (TransActionHistoryApplication instead of TransactionHistoryApplication), which does not affect Jib builds using main class discovery but breaks spring-boot:repackage if invoked | note |
| userservice and contacts pyproject.toml list transitive dependencies alongside direct imports, and all four Java pom.xml files declare lettuce-core despite no Redis client usage in Java source | unused_or_transitive_dependency |
| src/frontend/templates/shared/html_head.html:15 and platform_banner.html:2 check template variable platform_name while frontend.py passes platform and platform_display_name | note |
| src/ledgermonolith/init/ledgermonolith.env values were not read (only variable names were listed) | environment_file |
| extras/jwt/jwt-secret.yaml, extras/cloudsql/kubernetes-manifests/jwt-secret.yaml, and iac/acm-multienv-cicd-anthos-autopilot/base/jwt-secret.yaml contain RSA key material and were not opened | secret_file_unopened |
| extras/postgres-hpa/helm-postgres-ha/pgpool-operator/pgpool.py is a standalone optional Kopf operator with no package manifest or integration in the main deployment | optional_extra |
| iac/tf-anthos-gke and iac/tf-multienv-cicd-anthos-autopilot are Terraform infrastructure modules validated in GitHub Actions rather than application runtime modules | infrastructure_as_code |
| Kubernetes manifests embed literal demo passwords and database credentials in ConfigMaps (kubernetes-manifests/config.yaml:42, accounts-db.yaml:17,19, ledger-db.yaml:18,20); those lines were masked and omitted | secret_in_source |
| Spring Boot Actuator is on the classpath of all four Java services (pom.xml), adding framework-managed actuator endpoints not declared in controller source | framework_callback |
| observing all flows requires live PostgreSQL instances, RSA key files, Kubernetes/GKE or GCE metadata, and optional Cloud Trace/Stackdriver and Apigee OAuth endpoints | needs_live_service |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| bank-of-anthos | Root Maven parent pom.xml is an aggregator module and is not started directly. | pom.xml declares packaging=pom aggregating the four Java modules; the whole system is started via Skaffold or kubectl. | not_started |
| bank-of-anthos | No whole-system debug command is declared. | Debug configurations are absent from Makefile, Skaffold configs, and repository dotfiles. | no_debug |
| frontend | frontend has no unit test suite. | src/frontend contains no test directory or pytest dependency; only pylint style checks and external Cypress E2E UI tests exist. | no_unit_tests |
| frontend | Direct Flask startup (python frontend.py) does not declare a listening port in project files. | src/frontend/frontend.py:771 calls FRONTEND.run() with no port argument, relying on Flask's default port 5000; port 8080 is only declared for Gunicorn via PORT in Kubernetes manifests. | port_not_declared |
| frontend | OAuth consent screen (/consent) has no UI test. | The five Cypress E2E specs under .github/workflows/ui-tests/cypress/integration/ exercise home, login, signup, deposit, and transfer, but never visit /consent. | no_ui_tests |
| accounts-db | accounts-db has no automated test suite. | src/accounts/accounts-db contains only Dockerfile, SQL/bash init scripts, and Kubernetes manifests. | no_tests |
| accounts-db | accounts-db has no debug command. | Standard PostgreSQL container image with no application debugger. | no_debug |
| ledger-db | ledger-db has no automated test suite. | src/ledger/ledger-db contains only Dockerfile, SQL/bash init scripts, and Kubernetes manifests. | no_tests |
| ledger-db | ledger-db has no debug command. | Standard PostgreSQL container image with no application debugger. | no_debug |
| ledgermonolith | ledgermonolith has no test files. | src/ledgermonolith/pom.xml declares junit-jupiter-engine and mockito-core, but src/ledgermonolith/src/test does not exist. | no_tests |
| loadgenerator | loadgenerator has no automated test suite. | src/loadgenerator contains only locustfile.py and container deployment files. | no_tests |
| .github/workflows/ui-tests | ui-tests is a Cypress test runner container, not a long-running service. | Its Dockerfile ENTRYPOINT executes run_for_env.sh and exits after Cypress completes. | not_started |
| .github/workflows/ui-tests | No interactive or remote debug command is declared for Cypress UI tests. | run_for_env.sh runs cypress run headlessly/headed for CI without cypress open. | no_debug |
| bank-of-anthos | Non-test/build/start commands: make checkstyle, make cluster, make monolith-fw-rule, make upgrade-py-deps, docs/releasing/make-release.sh, addlicense check in ci-pr.yaml, terraform init/validate in terraform-validate-ci.yaml. | Linting, dependency upgrades, infrastructure provisioning, Terraform validation, and release automation fall outside the five command kinds. | other_kind |
| frontend | Lint command: uv run pylint --rcfile=../../.pylintrc *.py (src/frontend/skaffold.yaml:34, Makefile:78). | Static code style check rather than unit/integration/UI test. | other_kind |
| userservice | Lint command: uv run pylint --rcfile=../../../.pylintrc *.py (src/accounts/userservice/skaffold.yaml:37, Makefile:80). | Static code style check rather than unit/integration/UI test. | other_kind |
| contacts | Lint command: uv run pylint --rcfile=../../../.pylintrc *.py (src/accounts/contacts/skaffold.yaml:39, Makefile:79). | Static code style check rather than unit/integration/UI test. | other_kind |
| balancereader | Style and coverage commands: ../../../mvnw checkstyle:check and ../../../mvnw jacoco:report (src/ledger/balancereader/skaffold.yaml:39,50). | Code style and coverage reporting commands fall outside the five command kinds. | other_kind |
| ledgerwriter | Style and coverage commands: ../../../mvnw checkstyle:check and ../../../mvnw jacoco:report (src/ledger/ledgerwriter/skaffold.yaml:39,50). | Code style and coverage reporting commands fall outside the five command kinds. | other_kind |
| transactionhistory | Style and coverage commands: ../../../mvnw checkstyle:check and ../../../mvnw jacoco:report (src/ledger/transactionhistory/skaffold.yaml:39,50). | Code style and coverage reporting commands fall outside the five command kinds. | other_kind |
| ledgermonolith | Deployment and cleanup scripts: src/ledgermonolith/scripts/build-artifacts.sh, deploy-monolith.sh, delete-artifacts.sh, teardown-monolith.sh, and mvn checkstyle:check. | GCS artifact upload, GCE VM provisioning/teardown, and code style checks fall outside the five command kinds. | other_kind |
| ledgermonolith | Tracked environment file src/ledgermonolith/init/ledgermonolith.env. | Only its 14 variable names were read; its values were intentionally not opened. | environment_file |
|  | Literal demo passwords and database credentials committed in kubernetes-manifests/config.yaml:42, kubernetes-manifests/accounts-db.yaml:17,19, kubernetes-manifests/ledger-db.yaml:18,20, src/ledgermonolith/config.yaml:45, src/loadgenerator/locustfile.py:28, and .github/workflows/ui-tests/cypress.config.js:51. | Values are literal demo credentials in tracked configuration/test files and were masked and omitted. | secret_in_source |
|  | Sample RSA JWT keypair manifests in extras/jwt/jwt-secret.yaml, extras/cloudsql/kubernetes-manifests/jwt-secret.yaml, and iac/acm-multienv-cicd-anthos-autopilot/base/jwt-secret.yaml. | Files contain key material and were not opened. | secret_in_source |
| bank-of-anthos | Cloud Deploy delivery pipelines, GKE cluster credentials, and optional Apigee OAuth authorization server. | Referenced by cloudbuild.yaml, run_for_env.sh, and frontend OAuth configuration, but hosted in external GCP projects. | outside_repository |
