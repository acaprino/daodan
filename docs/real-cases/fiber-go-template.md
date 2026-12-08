# Fiber backend template (`fiber-go-template`)

Written by `python tests/references/case_pages.py` from the references in `examples/fiber-go-template/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/create-go-app/fiber-go-template |
| commit | 286d0d84d3373668634fcc30a3cec60740a8f4dc |
| licence | Apache-2.0 |
| why | single Go module on Fiber whose PostgreSQL, MySQL and Redis appear only in .env.example and in docker run commands of the Makefile |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 24 |
| flows | 21 |
| flow steps | 76 |
| modules | 1 |
| entry points | 20 |
| routes joined to callers | 14 |
| external calls | 24 |
| stores | 5 |
| declared commands | 24 |
| proposed commands | 1 |
| environment variables | 31 |
| of which secret | 6 |
| logins | 3 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | registry | evidence | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Fiber backend template | altro |  |  |  | A REST API template in Go on Fiber: accounts sign up and sign in with JWT and manage books kept in PostgreSQL (or MySQL), with each account's refresh token in Redis. | . | `[{"at": "go.mod:1", "has": "module github.com/create-go-app/fiber-go-template"}, {"at": "README.md:1", "has": "Fiber backend template"}]` |  |  |  |  |  |  |
| API server | servizio o API |  | Fiber backend template | Docker | The one Go program: a Fiber app with CORS and a request logger, the public and private routes under /api/v1, the Swagger page and a JSON 404 for every other path. | main.go, app/controllers, app/models, pkg, docs, go.mod, Dockerfile, Makefile | `[{"at": "main.go:35", "has": "fiber.New(config)"}, {"at": "pkg/utils/start_server.go:47", "has": "a.Listen(fiberConnURL)"}, {"at": "Makefile:50", "has": "--name cgapp-fiber"}]` |  |  |  |  |  |  |
| Book routes | servizio o API |  | API server |  | The routes of the books: list and read for anyone; create, update and delete with an access token that carries the matching credential, update and delete only by the book's creator. | app/controllers/book_controller.go | `[{"at": "pkg/routes/public_routes.go:14", "has": "controllers.GetBooks"}, {"at": "pkg/routes/private_routes.go:15", "has": "controllers.CreateBook"}]` | GET /api/v1/books, GET /api/v1/book/:id, POST /api/v1/book, PUT /api/v1/book, DELETE /api/v1/book |  |  |  |  |  |
| User routes | servizio o API |  | API server |  | Sign-up (the caller names its own role), sign-in that answers an access and a refresh token, and sign-out that deletes the refresh token. | app/controllers/auth_controller.go, app/models/auth_model.go | `[{"at": "pkg/routes/public_routes.go:18", "has": "controllers.UserSignUp"}, {"at": "pkg/routes/private_routes.go:16", "has": "controllers.UserSignOut"}]` | POST /api/v1/user/sign/up, POST /api/v1/user/sign/in, POST /api/v1/user/sign/out |  |  |  |  |  |
| Token routes | servizio o API |  | API server |  | The route that answers a new pair of access and refresh tokens to a caller whose access token is still valid and whose refresh token has not expired. | app/controllers/token_controller.go, app/models/token_model.go | `[{"at": "pkg/routes/private_routes.go:17", "has": "controllers.RenewTokens"}]` | POST /api/v1/token/renew |  |  |  |  |  |
| API Docs | schermata |  | API server | Browser | The Swagger UI page at /swagger/index.html, drawn from the document that swag generates from the annotations of the controllers. | pkg/routes/swagger_route.go, docs | `[{"at": "pkg/routes/swagger_route.go:15", "has": "swagger.HandlerDefault"}, {"at": "README.md:35", "has": "swagger/index.html"}, {"at": "docs/docs.go:585", "has": "swag.Register("}]` | GET /swagger/* |  |  |  |  |  |
| JWT authentication | autenticazione |  | API server |  | What issues and checks the tokens: the middleware in front of the private routes, the HS256 access token with the book credentials of the account's role, the refresh token, the role names and the bcrypt password hash. | pkg/middleware/jwt_middleware.go, pkg/utils/jwt_generator.go, pkg/utils/jwt_parser.go, pkg/utils/credentials.go, pkg/utils/roles.go, pkg/utils/password_generator.go, pkg/repository | `[{"at": "pkg/middleware/jwt_middleware.go:13", "has": "func JWTProtected()"}, {"at": "pkg/utils/jwt_generator.go:22", "has": "func GenerateNewTokens"}, {"at": "pkg/utils/credentials.go:10", "has": "func GetCredentialsByRole"}]` |  |  |  |  |  |  |
| Database | database |  | Fiber backend template | Postgres, Mysql | The relational database of the accounts and the books: the connection chosen by DB_TYPE, the SQL queries and the one migration that creates the two tables. | platform/database, platform/migrations, app/queries | `[{"at": "platform/database/open_db_connection.go:17", "has": "func OpenDBConnection()"}, {"at": "platform/migrations/000001_create_init_tables.up.sql:10", "has": "CREATE TABLE users"}]` |  |  |  |  |  |  |
| User | entità |  | Database | Database | An account: e-mail, bcrypt password hash, status and role (admin, moderator or user). | app/models/user_model.go, store:database/users | `[{"at": "app/models/user_model.go:10", "has": "type User struct"}, {"at": "platform/migrations/000001_create_init_tables.up.sql:10", "has": "CREATE TABLE users"}]` |  |  |  |  |  |  |
| Book | entità |  | Database | Database | A book: title, author, status, a JSON of attributes (picture, description, rating) and the account that created it. | app/models/book_model.go, store:database/books | `[{"at": "app/models/book_model.go:13", "has": "type Book struct"}, {"at": "platform/migrations/000001_create_init_tables.up.sql:21", "has": "CREATE TABLE books"}]` |  |  |  |  |  |  |
| Cache | database |  | Fiber backend template | Redis | The Redis connection of the server, used only to keep the refresh token of each account. | platform/cache | `[{"at": "platform/cache/redis.go:13", "has": "func RedisConnection()"}]` |  |  |  |  |  |  |
| Refresh token | entità |  | Cache | Cache | The refresh token of an account, kept under the account's id with no expiry: set at sign-in and at renewal, deleted at sign-out. | pkg/utils/jwt_generator.go::Tokens, store:cache/user-id | `[{"at": "app/controllers/auth_controller.go:199", "has": "connRedis.Set(context.Background(), userID, tokens.Refresh, 0)"}, {"at": "pkg/utils/jwt_generator.go:78", "has": "func generateNewRefreshToken()"}]` |  |  |  |  |  |  |
| Postgres | database | external |  |  | The PostgreSQL server: reached at DB_HOST and DB_PORT, started for local use by a docker run target of the Makefile. |  | `[{"at": "platform/database/postgres.go:30", "has": "sqlx.Connect(\"pgx\", postgresConnURL)"}, {"at": "Makefile:57", "has": "--name cgapp-postgres"}]` |  | postgresql | platform/database/postgres.go:30, go.mod:15, .env.example:18, Makefile:55 | provider | relational database of the accounts and the books, the default (DB_TYPE pgx) | SQL through sqlx with the pgx driver, a connection opened on each request |
| Mysql | database | external |  |  | A MySQL server the same code can connect to instead of PostgreSQL; no file of the project starts one or gives it a schema. |  | `[{"at": "platform/database/mysql.go:30", "has": "sqlx.Connect(\"mysql\", mysqlConnURL)"}, {"at": "platform/database/open_db_connection.go:31", "has": "case \"mysql\":"}]` |  | mysql | platform/database/mysql.go:30, platform/database/open_db_connection.go:31, go.mod:9, .env.example:18 | provider | alternative relational database, chosen with DB_TYPE mysql | SQL through sqlx with the go-sql-driver/mysql driver, a connection opened on each request |
| Redis | database | external |  |  | The Redis server: reached at REDIS_HOST and REDIS_PORT, started for local use by a docker run target of the Makefile. |  | `[{"at": "platform/cache/redis.go:30", "has": "redis.NewClient(options)"}, {"at": "Makefile:68", "has": "--name cgapp-redis"}]` |  | redis | platform/cache/redis.go:30, go.mod:18, .env.example:30, Makefile:66 | provider | store of each account's refresh token | Redis protocol through go-redis, a client created on each sign-in, sign-out and renewal |
| Docker | altro | external |  |  | The Docker engine of the developer's machine: it builds the image of the server and runs the three containers on the network dev-network. |  | `[{"at": "Makefile:46", "has": "docker build -t fiber ."}, {"at": "Dockerfile:25", "has": "ENTRYPOINT [\"/apiserver\"]"}]` |  | docker | Dockerfile, Makefile:39 | provider | container engine that runs the API server, PostgreSQL and Redis on one network for local use | docker build and docker run commands of the Makefile |
| Dependabot | servizio o API | external |  |  | The dependency updater of GitHub, configured for the Go module at the root. |  | `[{"at": ".github/dependabot.yml:3", "has": "package-ecosystem: gomod"}]` |  | dependabot | .github/dependabot.yml | provider | daily update of the dependencies of the Go module | configuration file in the repository, answered with pull requests |
| Browser | dispositivo | external |  |  | The web browser in which a person opens the API Docs page. |  | `[{"at": "README.md:35", "has": "127.0.0.1:5000/swagger/index.html"}]` |  |  | README.md:35, pkg/routes/swagger_route.go:15 |  |  |  |
| Environment file | filesystem | external |  |  | The .env file of the working directory, loaded into the environment when the server starts and copied into the image; the route tests load .env.test instead. |  | `[{"at": "main.go:15", "has": "godotenv/autoload"}, {"at": "Dockerfile:22", "has": "/build/.env"}]` |  |  | main.go:15, Dockerfile:22, .env.example, .gitignore:12, pkg/routes/private_routes_test.go:18 |  |  |  |
| Visitor | attore | external |  |  | Anyone who calls the public routes without a token: lists and reads books, signs up, signs in. |  | `[{"at": "pkg/routes/public_routes.go:9", "has": "func PublicRoutes"}]` |  |  | pkg/routes/public_routes.go:9 |  |  |  |
| Signed-in user | attore | external |  |  | An account with a valid access token, whatever its role: it signs out, renews its tokens and creates books; with the role user it can do nothing more on books. |  | `[{"at": "pkg/utils/credentials.go:29", "has": "case repository.UserRoleName:"}, {"at": "pkg/repository/roles_names.go:11", "has": "UserRoleName string = \"user\""}]` |  |  | pkg/routes/private_routes.go:10, pkg/repository/roles_names.go:11, pkg/utils/credentials.go:29 |  |  |  |
| Moderator | attore | external |  |  | An account with the role moderator: it creates books and updates the ones it created. |  | `[{"at": "pkg/utils/credentials.go:23", "has": "case repository.ModeratorRoleName:"}, {"at": "pkg/repository/roles_names.go:8", "has": "ModeratorRoleName string = \"moderator\""}]` |  |  | pkg/repository/roles_names.go:8, pkg/utils/credentials.go:23 |  |  |  |
| Admin | attore | external |  |  | An account with the role admin, the only one with all three book credentials: it creates books, and updates and deletes the ones it created. |  | `[{"at": "pkg/utils/credentials.go:16", "has": "case repository.AdminRoleName:"}, {"at": "pkg/repository/roles_names.go:5", "has": "AdminRoleName string = \"admin\""}]` |  |  | pkg/repository/roles_names.go:5, pkg/utils/credentials.go:16 |  |  |  |
| Developer | attore | external |  |  | Who works on the template: runs the targets of the Makefile and opens the API Docs page. |  | `[{"at": "README.md:32", "has": "make docker.run"}, {"at": "Makefile:1", "has": ".PHONY: clean critic security lint test build run"}]` |  |  | Makefile:1, README.md:32 |  |  |  |

## 4. Flows

### User sign-up

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, User routes, JWT authentication, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | User routes | POST /api/v1/user/sign/up |

**Effects**

| node | what |
| --- | --- |
| User | a new row of the users table |
| User routes | the new account answered without its password hash |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | User routes | e-mail, password and role | chiama | pkg/routes/public_routes.go:18 | /user/sign/up |
| 2 | User routes | JWT authentication | role name to check | chiama | app/controllers/auth_controller.go:63 | utils.VerifyRole(signUp.UserRole) |
| 3 | User routes | JWT authentication | password to hash | chiama | app/controllers/auth_controller.go:79 | utils.GeneratePassword(signUp.Password) |
| 4 | User routes | User | new account with its password hash, status and role | scrive | app/controllers/auth_controller.go:93 | db.CreateUser(user) |

### User sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, User routes, User, JWT authentication, Refresh token |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | User routes | POST /api/v1/user/sign/in |

**Effects**

| node | what |
| --- | --- |
| User routes | the access and the refresh token answered |
| Refresh token | the account's refresh token replaced in Redis |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | User routes | e-mail and password | chiama | pkg/routes/public_routes.go:19 | /user/sign/in |
| 2 | User | User routes | account found by its e-mail, with password hash and role | legge | app/controllers/auth_controller.go:146 | db.GetUserByEmail(signIn.Email) |
| 3 | User routes | JWT authentication | stored hash and given password to compare | chiama | app/controllers/auth_controller.go:156 | utils.ComparePasswords( |
| 4 | User routes | JWT authentication | account id and the credentials of its role, for a new pair of tokens | chiama | app/controllers/auth_controller.go:176 | utils.GenerateNewTokens(foundedUser.ID.String(), credentials) |
| 5 | User routes | Refresh token | refresh token under the account id | scrive | app/controllers/auth_controller.go:199 | connRedis.Set( |

### User sign-out

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Signed-in user, User routes, JWT authentication, Refresh token |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | User routes | POST /api/v1/user/sign/out |

**Effects**

| node | what |
| --- | --- |
| Refresh token | the account's refresh token deleted from Redis |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | User routes | access token in the Authorization header | chiama | pkg/routes/private_routes.go:16 | /user/sign/out |
| 2 | User routes | JWT authentication | access token, for the account id | chiama | app/controllers/auth_controller.go:230 | utils.ExtractTokenMetadata(c) |
| 3 | User routes | Refresh token | deletion of the key of the account id | scrive | app/controllers/auth_controller.go:253 | connRedis.Del( |

### Token renewal

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Signed-in user, Token routes, JWT authentication, User, Refresh token |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Token routes | POST /api/v1/token/renew |

**Effects**

| node | what |
| --- | --- |
| Token routes | a new access and refresh token answered |
| Refresh token | the account's refresh token replaced in Redis |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Token routes | access token in the header and refresh token in the body | chiama | pkg/routes/private_routes.go:17 | /token/renew |
| 2 | Token routes | JWT authentication | access token, for the account id and its expiry | chiama | app/controllers/token_controller.go:30 | utils.ExtractTokenMetadata(c) |
| 3 | Token routes | JWT authentication | refresh token from the body, for its expiry | chiama | app/controllers/token_controller.go:64 | utils.ParseRefreshToken(renew.RefreshToken) |
| 4 | User | Token routes | account found by its id, for its role | legge | app/controllers/token_controller.go:89 | db.GetUserByID(userID) |
| 5 | Token routes | JWT authentication | account id and the credentials of its role, for a new pair of tokens | chiama | app/controllers/token_controller.go:109 | utils.GenerateNewTokens(userID.String(), credentials) |
| 6 | Token routes | Refresh token | new refresh token under the account id | scrive | app/controllers/token_controller.go:129 | connRedis.Set( |

### Access token check

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | Signed-in user, JWT authentication, Book routes, User routes, Token routes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | JWT authentication | every private route under /api/v1 |

**Effects**

| node | what |
| --- | --- |
| JWT authentication | 400 for a missing or malformed token, 401 for any other refusal, before the controller |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | JWT authentication | access token in the Authorization header of a private route | chiama | pkg/middleware/jwt_middleware.go:21 | jwtMiddleware.New(config) |
| 2 | JWT authentication | Book routes | request whose token is valid | attiva | pkg/routes/private_routes.go:15 | middleware.JWTProtected(), controllers.CreateBook |
| 3 | JWT authentication | User routes | request whose token is valid | attiva | pkg/routes/private_routes.go:16 | middleware.JWTProtected(), controllers.UserSignOut |
| 4 | JWT authentication | Token routes | request whose token is valid | attiva | pkg/routes/private_routes.go:17 | middleware.JWTProtected(), controllers.RenewTokens |

### Book list

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Book routes, Book |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Book routes | GET /api/v1/books |

**Effects**

| node | what |
| --- | --- |
| Book routes | the books and their count answered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Book routes | request for all the books | chiama | pkg/routes/public_routes.go:14 | route.Get("/books" |
| 2 | Book | Book routes | every row of the books table | legge | app/controllers/book_controller.go:34 | db.GetBooks() |

### Book lookup by id

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Book routes, Book |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Book routes | GET /api/v1/book/:id |

**Effects**

| node | what |
| --- | --- |
| Book routes | the book answered, or 404 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Book routes | id of a book in the path | chiama | pkg/routes/public_routes.go:15 | /book/:id |
| 2 | Book | Book routes | the book with that id | legge | app/controllers/book_controller.go:84 | db.GetBook(id) |

### Book creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signed-in user, Book routes, JWT authentication, Book |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Book routes | POST /api/v1/book |

**Effects**

| node | what |
| --- | --- |
| Book | a new row of the books table |
| Book routes | the new book answered |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Book routes | title, author and attributes, with the access token | chiama | pkg/routes/private_routes.go:15 | route.Post("/book" |
| 2 | Book routes | JWT authentication | access token, for its expiry, the account id and the credential book:create | chiama | app/controllers/book_controller.go:120 | utils.ExtractTokenMetadata(c) |
| 3 | Book routes | Book | new book of the token's account | scrive | app/controllers/book_controller.go:194 | db.CreateBook(book) |

### Book update

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Moderator, Admin, Book routes, JWT authentication, Book |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Book routes | PUT /api/v1/book |

**Effects**

| node | what |
| --- | --- |
| Book | the row of the book changed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Moderator | Book routes | id and new fields of a book it created, with the access token | chiama | pkg/routes/private_routes.go:20 | route.Put("/book" |
| 2 | Admin | Book routes | id and new fields of a book it created, with the access token | chiama | pkg/routes/private_routes.go:20 | controllers.UpdateBook |
| 3 | Book routes | JWT authentication | access token, for its expiry, the account id and the credential book:update | chiama | app/controllers/book_controller.go:230 | utils.ExtractTokenMetadata(c) |
| 4 | Book | Book routes | the stored book, for its creator | legge | app/controllers/book_controller.go:286 | db.GetBook(book.ID) |
| 5 | Book routes | Book | new title, author, status and attributes | scrive | app/controllers/book_controller.go:316 | db.UpdateBook(foundedBook.ID, book) |

### Book deletion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Admin, Book routes, JWT authentication, Book |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Book routes | DELETE /api/v1/book |

**Effects**

| node | what |
| --- | --- |
| Book | the row of the book deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Admin | Book routes | id of a book it created, with the access token | chiama | pkg/routes/private_routes.go:23 | route.Delete("/book" |
| 2 | Book routes | JWT authentication | access token, for its expiry, the account id and the credential book:delete | chiama | app/controllers/book_controller.go:353 | utils.ExtractTokenMetadata(c) |
| 3 | Book | Book routes | the stored book, for its creator | legge | app/controllers/book_controller.go:421 | db.GetBook(book.ID) |
| 4 | Book routes | Book | deletion of the row of the book | scrive | app/controllers/book_controller.go:436 | db.DeleteBook(foundedBook.ID) |

### API documentation reading

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, API Docs, Book routes, User routes, Token routes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | API Docs | GET /swagger/index.html |

**Effects**

| node | what |
| --- | --- |
| API Docs | the routes shown with their parameters and answers |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | API Docs | request for the page | chiama | pkg/routes/swagger_route.go:15 | route.Get("*", swagger.HandlerDefault) |
| 2 | API Docs | Book routes | requests tried from the page, under the base path /api | chiama | docs/docs.go:250 | "/v1/books": { |
| 3 | API Docs | User routes | requests tried from the page, under the base path /api | chiama | docs/docs.go:386 | "/v1/user/sign/up": { |
| 4 | API Docs | Token routes | requests tried from the page, under the base path /api | chiama | docs/docs.go:276 | "/v1/token/renew": { |

### Server start

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | API server, Environment file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | API server | the apiserver binary starts (main) |

**Effects**

| node | what |
| --- | --- |
| API server | listening on SERVER_HOST:SERVER_PORT, with a graceful shutdown unless STAGE_STATUS is dev |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Environment file | API server | settings of the server, the tokens, the database and Redis | legge | main.go:15 | godotenv/autoload |

### Database connection

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Book routes, User routes, Token routes, Database, Postgres, Mysql |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Book routes | every route of the books |
| rotta | User routes | sign-up and sign-in |
| rotta | Token routes | POST /api/v1/token/renew |

**Effects**

| node | what |
| --- | --- |
| Database | a new connection pool for the request, which no line closes |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Book routes | Database | request for a connection with the queries of the books | usa | app/controllers/book_controller.go:24 | database.OpenDBConnection() |
| 2 | User routes | Database | request for a connection with the queries of the accounts | usa | app/controllers/auth_controller.go:53 | database.OpenDBConnection() |
| 3 | Token routes | Database | request for a connection with the queries of the accounts | usa | app/controllers/token_controller.go:79 | database.OpenDBConnection() |
| 4 | Database | Postgres | connection opened with the DB_* settings, then a ping | chiama | platform/database/postgres.go:30 | sqlx.Connect("pgx" |
| 5 | Database | Mysql | connection opened with the DB_* settings, then a ping, when DB_TYPE is mysql | chiama | platform/database/mysql.go:30 | sqlx.Connect("mysql" |

### Redis connection

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | User routes, Token routes, Cache, Redis |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | User routes | sign-in and sign-out |
| rotta | Token routes | POST /api/v1/token/renew |

**Effects**

| node | what |
| --- | --- |
| Cache | a new Redis client for the request |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | User routes | Cache | request for a Redis client | usa | app/controllers/auth_controller.go:189 | cache.RedisConnection() |
| 2 | Token routes | Cache | request for a Redis client | usa | app/controllers/token_controller.go:119 | cache.RedisConnection() |
| 3 | Cache | Redis | client for REDIS_HOST:REDIS_PORT with the password and the database number | chiama | platform/cache/redis.go:30 | redis.NewClient(options) |

### Local stack start

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Docker, Postgres, Redis, API server, API Docs, Database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Docker | make docker.run |

**Effects**

| node | what |
| --- | --- |
| API server | the API on port 5000 of the host, beside PostgreSQL and Redis |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Docker | make docker.run: the network and the three containers | attiva | Makefile:39 | docker.run: docker.network docker.postgres |
| 2 | Developer | API Docs | make docker.run: the Swagger document written again before the image is built | attiva | Makefile:39 | swag docker.fiber |
| 3 | Developer | Database | make docker.run: the migration, last | attiva | Makefile:39 | migrate.up |
| 4 | Docker | Postgres | container cgapp-postgres on dev-network, port 5432 | attiva | Makefile:57 | --name cgapp-postgres |
| 5 | Docker | API server | image fiber built from the Dockerfile, run as cgapp-fiber on port 5000 | attiva | Makefile:50 | --name cgapp-fiber |
| 6 | Docker | Redis | container cgapp-redis on dev-network, port 6379 | attiva | Makefile:68 | --name cgapp-redis |

### Local stack stop

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Docker, Postgres, Redis, API server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Docker | make docker.stop |

**Effects**

| node | what |
| --- | --- |
| Docker | the three containers stopped and, started with --rm, removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Docker | make docker.stop: the stop of the three containers | attiva | Makefile:73 | docker.stop: docker.stop.fiber |
| 2 | Docker | API server | stop of the container cgapp-fiber | attiva | Makefile:76 | docker stop cgapp-fiber |
| 3 | Docker | Postgres | stop of the container cgapp-postgres | attiva | Makefile:79 | docker stop cgapp-postgres |
| 4 | Docker | Redis | stop of the container cgapp-redis | attiva | Makefile:82 | docker stop cgapp-redis |

### Schema migration

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Database, Postgres |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Database | make migrate.up |

**Effects**

| node | what |
| --- | --- |
| Postgres | the two tables created (or dropped by migrate.down) |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Database | make migrate.up, migrate.down or migrate.force, with the migrate tool on the migrations folder | attiva | Makefile:31 | migrate -path $(MIGRATIONS_FOLDER) |
| 2 | Database | Postgres | the tables users and books with their indexes | scrive | platform/migrations/000001_create_init_tables.up.sql:21 | CREATE TABLE books |

### API documentation generation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, dati |
| nodes | Developer, API Docs, Book routes, User routes, Token routes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | API Docs | make swag (swag init) |

**Effects**

| node | what |
| --- | --- |
| API Docs | docs/docs.go, docs/swagger.json and docs/swagger.yaml written again |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | API Docs | make swag: the Swagger document written again in docs/ | attiva | Makefile:85 | swag init |
| 2 | Book routes | API Docs | paths, parameters and answers of the routes of the books | stessa informazione | app/controllers/book_controller.go:21 | @Router /v1/books [get] |
| 3 | User routes | API Docs | paths, parameters and answers of the routes of the accounts | stessa informazione | app/controllers/auth_controller.go:26 | @Router /v1/user/sign/up [post] |
| 4 | Token routes | API Docs | path, parameters and answers of the renewal route | stessa informazione | app/controllers/token_controller.go:24 | @Router /v1/token/renew [post] |

### Test run

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, API server, Environment file, JWT authentication, Book routes, Database |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | API server | make test |

**Effects**

| node | what |
| --- | --- |
| API server | the result of the two route tests and the coverage per function |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | API server | make test: clean, gocritic, gosec and golangci-lint, then the Go tests with coverage | attiva | Makefile:21 | go test -v -timeout 30s |
| 2 | Environment file | API server | settings of the tests, from .env.test | legge | pkg/routes/private_routes_test.go:18 | godotenv.Load( |
| 3 | API server | JWT authentication | a random account id and the credential book:delete, or none, for the tokens of the tests | chiama | pkg/routes/private_routes_test.go:26 | utils.GenerateNewTokens( |
| 4 | API server | Book routes | deletions of a book, sent inside the process with no token, a token without credentials and a token that may delete | chiama | pkg/routes/private_routes_test.go:96 | app.Test(req, -1) |
| 5 | API server | Book routes | lookups of a book, sent inside the process, by a new id and by one that is no UUID | chiama | pkg/routes/public_routes_test.go:54 | app.Test(req, -1) |
| 6 | Book routes | Database | connection opened by the lookup that expects 404 | usa | app/controllers/book_controller.go:74 | database.OpenDBConnection() |
| 7 | Book routes | Database | connection opened by the deletion that expects 404 | usa | app/controllers/book_controller.go:411 | database.OpenDBConnection() |

### Server build

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, API server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | API server | make build |

**Effects**

| node | what |
| --- | --- |
| API server | the binary build/apiserver, which make run starts |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | API server | make build: after the tests, the static binary build/apiserver from main.go | attiva | Makefile:25 | go build -ldflags |

### Dependency update

| field | value |
| --- | --- |
| area | esercizio |
| types | devops, operativo |
| nodes | Dependabot, API server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Dependabot | every day at 11:00 |

**Effects**

| node | what |
| --- | --- |
| API server | up to ten open pull requests on go.mod and go.sum |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Dependabot | API server | pull requests that raise the versions of the Go modules in go.mod | scrive | .github/dependabot.yml:3 | package-ecosystem: gomod |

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
| go-module | . | go.mod |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/create-go-app/fiber-go-template | module | service |  | yes | . | go | go.mod | go.sum | go, sql | `[{"tool": "go", "version": "1.24.0", "declared_in": "go.mod:3"}, {"tool": "go", "version": "go1.24.1", "declared_in": "go.mod:5"}, {"tool": "go", "version": "golang:1.23-alpine", "declared_in": "Dockerfile:1"}]` | fiber, sqlx, testify, pgx, go-sql-driver/mysql, go-redis, golang-jwt, gofiber/contrib/jwt, gofiber/swagger, swag, go-playground/validator, godotenv, bcrypt, uuid, postgresql, mysql, redis, docker, make, golang-migrate, gocritic, gosec, golangci-lint | A Fiber REST API template in Go: JWT sign-up, sign-in and token renewal, CRUD of books on PostgreSQL or MySQL, Redis for tokens and a Swagger page. |

## 7. Edges between modules

None.

## 8. External services and projects

| type | declared_in | registry | used_by | selected_by |
| --- | --- | --- | --- | --- |
| database | go.mod:15, .env.example:18, Makefile:55, platform/database/postgres.go:13 | postgresql | platform/database/postgres.go::PostgreSQLConnection, app/queries/user_query.go::UserQueries, app/queries/book_query.go::BookQueries, platform/migrations/000001_create_init_tables.up.sql, platform/migrations/000001_create_init_tables.down.sql |  |
| database | go.mod:9, .env.example:18, platform/database/mysql.go:13 | mysql | platform/database/mysql.go::MysqlConnection | DB_TYPE=mysql (platform/database/open_db_connection.go:31) |
| database | go.mod:18, .env.example:30, Makefile:66 | redis | platform/cache/redis.go::RedisConnection, app/controllers/auth_controller.go::UserSignIn, app/controllers/auth_controller.go::UserSignOut, app/controllers/token_controller.go::RenewTokens |  |
| altro | Dockerfile, .dockerignore, Makefile:39 | docker |  |  |
| servizio o API | .github/dependabot.yml | dependabot |  |  |

## 9. Entry points

### route

| module | method | path | literal | prefix | group_at | handler | at | auth | middleware | handler_of |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/create-go-app/fiber-go-template | GET | /api/v1/books | /books | /api/v1 | pkg/routes/public_routes.go:11 | app/controllers/book_controller.go::GetBooks | pkg/routes/public_routes.go:14 | none |  |  |
| github.com/create-go-app/fiber-go-template | GET | /api/v1/book/:id | /book/:id | /api/v1 | pkg/routes/public_routes.go:11 | app/controllers/book_controller.go::GetBook | pkg/routes/public_routes.go:15 | none |  |  |
| github.com/create-go-app/fiber-go-template | POST | /api/v1/user/sign/up | /user/sign/up | /api/v1 | pkg/routes/public_routes.go:11 | app/controllers/auth_controller.go::UserSignUp | pkg/routes/public_routes.go:18 | none |  |  |
| github.com/create-go-app/fiber-go-template | POST | /api/v1/user/sign/in | /user/sign/in | /api/v1 | pkg/routes/public_routes.go:11 | app/controllers/auth_controller.go::UserSignIn | pkg/routes/public_routes.go:19 | none |  |  |
| github.com/create-go-app/fiber-go-template | POST | /api/v1/book | /book | /api/v1 | pkg/routes/private_routes.go:12 | app/controllers/book_controller.go::CreateBook | pkg/routes/private_routes.go:15 | access token with the credential book:create | pkg/middleware/jwt_middleware.go::JWTProtected |  |
| github.com/create-go-app/fiber-go-template | POST | /api/v1/user/sign/out | /user/sign/out | /api/v1 | pkg/routes/private_routes.go:12 | app/controllers/auth_controller.go::UserSignOut | pkg/routes/private_routes.go:16 | access token | pkg/middleware/jwt_middleware.go::JWTProtected |  |
| github.com/create-go-app/fiber-go-template | POST | /api/v1/token/renew | /token/renew | /api/v1 | pkg/routes/private_routes.go:12 | app/controllers/token_controller.go::RenewTokens | pkg/routes/private_routes.go:17 | access token not expired, and a refresh token not expired in the body | pkg/middleware/jwt_middleware.go::JWTProtected |  |
| github.com/create-go-app/fiber-go-template | PUT | /api/v1/book | /book | /api/v1 | pkg/routes/private_routes.go:12 | app/controllers/book_controller.go::UpdateBook | pkg/routes/private_routes.go:20 | access token with the credential book:update, and only the book's creator | pkg/middleware/jwt_middleware.go::JWTProtected |  |
| github.com/create-go-app/fiber-go-template | DELETE | /api/v1/book | /book | /api/v1 | pkg/routes/private_routes.go:12 | app/controllers/book_controller.go::DeleteBook | pkg/routes/private_routes.go:23 | access token with the credential book:delete, and only the book's creator | pkg/middleware/jwt_middleware.go::JWTProtected |  |
| github.com/create-go-app/fiber-go-template | GET | /swagger/* | "*" | /swagger | pkg/routes/swagger_route.go:12 | pkg/routes/swagger_route.go:15 | pkg/routes/swagger_route.go:15 | none |  | github.com/gofiber/swagger.HandlerDefault |

### middleware

| module | what | symbol | at | registered_at | handler |
| --- | --- | --- | --- | --- | --- |
| github.com/create-go-app/fiber-go-template | CORS and the request logger of Fiber, on every request | pkg/middleware/fiber_middleware.go::FiberMiddleware | pkg/middleware/fiber_middleware.go:12 | main.go:38 |  |
| github.com/create-go-app/fiber-go-template | JSON 404 for every path that no route matched, registered last | pkg/routes/not_found_route.go::NotFoundRoute | pkg/routes/not_found_route.go:8 | main.go:44 | pkg/routes/not_found_route.go:10 |

### page

| module | path | node | title | at | rendered_by | reads |
| --- | --- | --- | --- | --- | --- | --- |
| github.com/create-go-app/fiber-go-template | /swagger/index.html | API Docs | API Docs (Swagger UI) | pkg/routes/swagger_route.go:15 | pkg/routes/swagger_route.go::SwaggerRoute | docs/docs.go |

### main

| module | symbol | at | how |
| --- | --- | --- | --- |
| github.com/create-go-app/fiber-go-template | main.go::main | main.go:30 | the binary built from main.go (build/apiserver of the Makefile, /apiserver of the image); it listens on SERVER_HOST:SERVER_PORT |

### scheduled

| what | at | runs_in |
| --- | --- | --- |
| Dependabot: check of the Go modules every day at 11:00, at most ten open pull requests | .github/dependabot.yml:5 | Dependabot |
| stale bot: an issue without activity for 60 days is marked, and closed 7 days later | .github/stale.yml:2 | the GitHub app Stale, if it is installed on the repository |

### event

| module | what | symbol | at | runs_in |
| --- | --- | --- | --- | --- |
| github.com/create-go-app/fiber-go-template | interrupt signal: the server shuts down gracefully, when STAGE_STATUS is not dev | pkg/utils/start_server.go::StartServerWithGracefulShutdown | pkg/utils/start_server.go:18 |  |
|  | welcome comments on a first issue, a first pull request and a first merge |  | .github/config.yml:3 | the GitHub apps of behaviorbot, if they are installed on the repository |

### test

| module | symbol | at | runner |
| --- | --- | --- | --- |
| github.com/create-go-app/fiber-go-template | pkg/routes/private_routes_test.go::TestPrivateRoutes | pkg/routes/private_routes_test.go:16 | go test |
| github.com/create-go-app/fiber-go-template | pkg/routes/public_routes_test.go::TestPublicRoutes | pkg/routes/public_routes_test.go:14 | go test |

## 10. Routes and their callers

| module | method | path | from | caller | handler | address | method_at | sent_at | in_process | resolves_to | path_at | base_at | generated_from |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/create-go-app/fiber-go-template | GET | /api/v1/book/:id | TestPublicRoutes | pkg/routes/public_routes_test.go:29 | app/controllers/book_controller.go::GetBook | "/api/v1/book/" + uuid.New().String() | pkg/routes/public_routes_test.go:50 | pkg/routes/public_routes_test.go:54 | yes |  |  |  |  |
| github.com/create-go-app/fiber-go-template | GET | /api/v1/book/:id | TestPublicRoutes | pkg/routes/public_routes_test.go:35 | app/controllers/book_controller.go::GetBook | /api/v1/book/123456 | pkg/routes/public_routes_test.go:50 | pkg/routes/public_routes_test.go:54 | yes |  |  |  |  |
| github.com/create-go-app/fiber-go-template | DELETE | /api/v1/book | TestPrivateRoutes | pkg/routes/private_routes_test.go:55 | app/controllers/book_controller.go::DeleteBook | /api/v1/book | pkg/routes/private_routes_test.go:56 | pkg/routes/private_routes_test.go:96 | yes |  |  |  |  |
| github.com/create-go-app/fiber-go-template | DELETE | /api/v1/book | TestPrivateRoutes | pkg/routes/private_routes_test.go:64 | app/controllers/book_controller.go::DeleteBook | /api/v1/book | pkg/routes/private_routes_test.go:65 | pkg/routes/private_routes_test.go:96 | yes |  |  |  |  |
| github.com/create-go-app/fiber-go-template | DELETE | /api/v1/book | TestPrivateRoutes | pkg/routes/private_routes_test.go:73 | app/controllers/book_controller.go::DeleteBook | /api/v1/book | pkg/routes/private_routes_test.go:74 | pkg/routes/private_routes_test.go:96 | yes |  |  |  |  |
| github.com/create-go-app/fiber-go-template | GET | /api/v1/books | API Docs | docs/docs.go:251 | app/controllers/book_controller.go::GetBooks | {{.BasePath}}/v1/books |  |  |  | /api/v1/books | docs/docs.go:250 | docs/docs.go:547 | app/controllers/book_controller.go:21 |
| github.com/create-go-app/fiber-go-template | GET | /api/v1/book/:id | API Docs | docs/docs.go:219 | app/controllers/book_controller.go::GetBook | {{.BasePath}}/v1/book/{id} |  |  |  | /api/v1/book/{id} | docs/docs.go:218 | docs/docs.go:547 | app/controllers/book_controller.go:62 |
| github.com/create-go-app/fiber-go-template | POST | /api/v1/book | API Docs | docs/docs.go:116 | app/controllers/book_controller.go::CreateBook | {{.BasePath}}/v1/book |  |  |  | /api/v1/book | docs/docs.go:33 | docs/docs.go:547 | app/controllers/book_controller.go:114 |
| github.com/create-go-app/fiber-go-template | PUT | /api/v1/book | API Docs | docs/docs.go:34 | app/controllers/book_controller.go::UpdateBook | {{.BasePath}}/v1/book |  |  |  | /api/v1/book | docs/docs.go:33 | docs/docs.go:547 | app/controllers/book_controller.go:224 |
| github.com/create-go-app/fiber-go-template | DELETE | /api/v1/book | API Docs | docs/docs.go:180 | app/controllers/book_controller.go::DeleteBook | {{.BasePath}}/v1/book |  |  |  | /api/v1/book | docs/docs.go:33 | docs/docs.go:547 | app/controllers/book_controller.go:347 |
| github.com/create-go-app/fiber-go-template | POST | /api/v1/user/sign/up | API Docs | docs/docs.go:387 | app/controllers/auth_controller.go::UserSignUp | {{.BasePath}}/v1/user/sign/up |  |  |  | /api/v1/user/sign/up | docs/docs.go:386 | docs/docs.go:547 | app/controllers/auth_controller.go:26 |
| github.com/create-go-app/fiber-go-template | POST | /api/v1/user/sign/in | API Docs | docs/docs.go:316 | app/controllers/auth_controller.go::UserSignIn | {{.BasePath}}/v1/user/sign/in |  |  |  | /api/v1/user/sign/in | docs/docs.go:315 | docs/docs.go:547 | app/controllers/auth_controller.go:121 |
| github.com/create-go-app/fiber-go-template | POST | /api/v1/user/sign/out | API Docs | docs/docs.go:359 | app/controllers/auth_controller.go::UserSignOut | {{.BasePath}}/v1/user/sign/out |  |  |  | /api/v1/user/sign/out | docs/docs.go:358 | docs/docs.go:547 | app/controllers/auth_controller.go:227 |
| github.com/create-go-app/fiber-go-template | POST | /api/v1/token/renew | API Docs | docs/docs.go:277 | app/controllers/token_controller.go::RenewTokens | {{.BasePath}}/v1/token/renew |  |  |  | /api/v1/token/renew | docs/docs.go:276 | docs/docs.go:547 | app/controllers/token_controller.go:24 |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| postgresql | sqlx.Connect with the pgx driver and the address built from DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME and DB_SSL_MODE, then a ping (line 44); on every request that uses the database, when DB_TYPE is pgx | platform/database/postgres.go:30 |
| mysql | sqlx.Connect with the mysql driver and the address built from DB_USER, DB_PASSWORD, DB_HOST, DB_PORT and DB_NAME, then a ping (line 44); on every request that uses the database, when DB_TYPE is mysql | platform/database/mysql.go:30 |
| postgresql | SELECT * FROM users WHERE id = $1 | app/queries/user_query.go:23 |
| postgresql | SELECT * FROM users WHERE email = $1 | app/queries/user_query.go:42 |
| postgresql | INSERT INTO users, seven positional values | app/queries/user_query.go:58 |
| postgresql | SELECT * FROM books | app/queries/book_query.go:23 |
| postgresql | SELECT * FROM books WHERE author = $1 (GetBooksByAuthor, which nothing calls) | app/queries/book_query.go:42 |
| postgresql | SELECT * FROM books WHERE id = $1 | app/queries/book_query.go:61 |
| postgresql | INSERT INTO books, eight positional values | app/queries/book_query.go:77 |
| postgresql | UPDATE books SET updated_at, title, author, book_status, book_attrs WHERE id = $1 | app/queries/book_query.go:93 |
| postgresql | DELETE FROM books WHERE id = $1 | app/queries/book_query.go:109 |
| redis | a go-redis client for REDIS_HOST:REDIS_PORT with REDIS_PASSWORD and REDIS_DB_NUMBER; created on each sign-in, sign-out and renewal | platform/cache/redis.go:30 |
| redis | SET <user id> <refresh token>, no expiry, at sign-in | app/controllers/auth_controller.go:199 |
| redis | DEL <user id>, at sign-out | app/controllers/auth_controller.go:253 |
| redis | SET <user id> <refresh token>, no expiry, at renewal | app/controllers/token_controller.go:129 |
| postgresql | migrate up on platform/migrations, at the address of the make variable DATABASE_URL (Makefile:6) | Makefile:31 |
| postgresql | migrate down, same address | Makefile:34 |
| postgresql | migrate force $(version), same address | Makefile:37 |
| docker | docker network inspect, else docker network create -d bridge dev-network | Makefile:42 |
| docker | docker build -t fiber . (the base image golang:1.23-alpine of Dockerfile:1 is pulled) | Makefile:46 |
| docker | docker run of the image fiber as cgapp-fiber on dev-network, port 5000 | Makefile:49 |
| docker | docker run of the image postgres (no tag) as cgapp-postgres on dev-network, port 5432, data in ${HOME}/dev-postgres/data | Makefile:56 |
| docker | docker run of the image redis (no tag) as cgapp-redis on dev-network, port 6379 | Makefile:67 |
| docker | docker stop cgapp-fiber; lines 79 and 82 stop cgapp-postgres and cgapp-redis | Makefile:76 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads | through |
| --- | --- | --- | --- | --- | --- | --- |
| database/users | table of PostgreSQL (of MySQL with DB_TYPE mysql, for which the project has no schema) | platform/migrations/000001_create_init_tables.up.sql:10, app/models/user_model.go:10 | entità | app/queries/user_query.go::UserQueries.CreateUser, platform/migrations/000001_create_init_tables.up.sql, platform/migrations/000001_create_init_tables.down.sql | app/queries/user_query.go::UserQueries.GetUserByID, app/queries/user_query.go::UserQueries.GetUserByEmail | `{"writes": ["app/controllers/auth_controller.go::UserSignUp"], "reads": ["app/controllers/auth_controller.go::UserSignIn", "app/controllers/token_controller.go::RenewTokens"]}` |
| database/books | table of PostgreSQL (of MySQL with DB_TYPE mysql, for which the project has no schema); user_id refers to users with ON DELETE CASCADE | platform/migrations/000001_create_init_tables.up.sql:21, app/models/book_model.go:13 | entità | app/queries/book_query.go::BookQueries.CreateBook, app/queries/book_query.go::BookQueries.UpdateBook, app/queries/book_query.go::BookQueries.DeleteBook, platform/migrations/000001_create_init_tables.up.sql, platform/migrations/000001_create_init_tables.down.sql | app/queries/book_query.go::BookQueries.GetBooks, app/queries/book_query.go::BookQueries.GetBook, app/queries/book_query.go::BookQueries.GetBooksByAuthor | `{"writes": ["app/controllers/book_controller.go::CreateBook", "app/controllers/book_controller.go::UpdateBook", "app/controllers/book_controller.go::DeleteBook"], "reads": ["app/controllers/book_controller.go::GetBooks", "app/controllers/book_controller.go::GetBook", "app/controllers/book_controller.go::UpdateBook", "app/controllers/book_controller.go::DeleteBook"]}` |
| cache/user-id | Redis string: the refresh token of the account, under its id, with no expiry | app/controllers/auth_controller.go:199, pkg/utils/jwt_generator.go:78 | entità | app/controllers/auth_controller.go::UserSignIn, app/controllers/auth_controller.go::UserSignOut, app/controllers/token_controller.go::RenewTokens |  |  |
| filesystem/.env | file .env of the working directory, not tracked: loaded into the environment when the program starts, and copied beside the binary in the image | main.go:15, Dockerfile:22, .gitignore:12 | filesystem |  | main.go:15 |  |
| filesystem/.env.test | tracked file of values, loaded by the two route tests; a variable already set in the environment is kept | pkg/routes/private_routes_test.go:18, pkg/routes/public_routes_test.go:16 | filesystem |  | pkg/routes/private_routes_test.go::TestPrivateRoutes, pkg/routes/public_routes_test.go::TestPublicRoutes |  |

## 13. Configuration

| kind | declared_in | key | reads |
| --- | --- | --- | --- |
|  | .env.example:4 | STAGE_STATUS | main.go:47 |
|  | .env.example:7 | SERVER_HOST | pkg/utils/connection_url_builder.go:47 |
|  | .env.example:8 | SERVER_PORT | pkg/utils/connection_url_builder.go:48 |
|  | .env.example:9 | SERVER_READ_TIMEOUT | pkg/configs/fiber_config.go:15 |
|  | .env.example:12 | JWT_SECRET_KEY | pkg/middleware/jwt_middleware.go:16, pkg/utils/jwt_generator.go:45, pkg/utils/jwt_parser.go:79 |
|  | .env.example:13 | JWT_SECRET_KEY_EXPIRE_MINUTES_COUNT | pkg/utils/jwt_generator.go:48 |
|  | .env.example:14 | JWT_REFRESH_KEY | pkg/utils/jwt_generator.go:83 |
|  | .env.example:15 | JWT_REFRESH_KEY_EXPIRE_HOURS_COUNT | pkg/utils/jwt_generator.go:93 |
|  | .env.example:18 | DB_TYPE | platform/database/open_db_connection.go:25 |
|  | .env.example:19 | DB_HOST | pkg/utils/connection_url_builder.go:19, pkg/utils/connection_url_builder.go:32 |
|  | .env.example:20 | DB_PORT | pkg/utils/connection_url_builder.go:20, pkg/utils/connection_url_builder.go:33 |
|  | .env.example:21 | DB_USER | pkg/utils/connection_url_builder.go:21, pkg/utils/connection_url_builder.go:30 |
|  | .env.example:22 | DB_PASSWORD | pkg/utils/connection_url_builder.go:22, pkg/utils/connection_url_builder.go:31 |
|  | .env.example:23 | DB_NAME | pkg/utils/connection_url_builder.go:23, pkg/utils/connection_url_builder.go:34 |
|  | .env.example:24 | DB_SSL_MODE | pkg/utils/connection_url_builder.go:24 |
|  | .env.example:25 | DB_MAX_CONNECTIONS | platform/database/postgres.go:19, platform/database/mysql.go:19 |
|  | .env.example:26 | DB_MAX_IDLE_CONNECTIONS | platform/database/postgres.go:20, platform/database/mysql.go:20 |
|  | .env.example:27 | DB_MAX_LIFETIME_CONNECTIONS | platform/database/postgres.go:21, platform/database/mysql.go:21 |
|  | .env.example:30 | REDIS_HOST | pkg/utils/connection_url_builder.go:40 |
|  | .env.example:31 | REDIS_PORT | pkg/utils/connection_url_builder.go:41 |
|  | .env.example:32 | REDIS_PASSWORD | platform/cache/redis.go:26 |
|  | .env.example:33 | REDIS_DB_NUMBER | platform/cache/redis.go:15 |
| make variable | Makefile:6 | DATABASE_URL | Makefile:31, Makefile:34, Makefile:37 |
| variable of the postgres container | Makefile:59 | POSTGRES_USER |  |
| variable of the postgres container | Makefile:60 | POSTGRES_PASSWORD |  |
| variable of the postgres container | Makefile:61 | POSTGRES_DB |  |
| variable of the Go build | Dockerfile:16, Makefile:25 | CGO_ENABLED |  |
| variable of the Go build | Dockerfile:16 | GOOS |  |
| variable of the Go build | Dockerfile:16 | GOARCH |  |
| variable of the shell, read by make |  | PWD | Makefile:4, Makefile:5 |
| variable of the shell, read by make |  | HOME | Makefile:62 |
| make variable given on the command line of migrate.force |  | version | Makefile:37 |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | runner | scope | needs | note | in_daodan | evidence | whole_system | port | port_in | ports | shell | before | env |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | github.com/create-go-app/fiber-go-template |  |  | . | make, test | project | dichiarato | Makefile:20 | test: clean critic security lint | Removes the build folder, runs gocritic, gosec and golangci-lint, then the Go tests with coverage and the coverage report per function. | go test | integration | `{"services": [{"name": "PostgreSQL", "at": "platform/database/postgres.go:30"}], "env": [{"name": "DB_TYPE", "at": "platform/database/open_db_connection.go:25"}, {"name": "DB_HOST", "at": "pkg/utils/connection_url_builder.go:19"}, {"name": "DB_PORT", "at": "pkg/utils/connection_url_builder.go:20"}, {"name": "DB_USER", "at": "pkg/utils/connection_url_builder.go:21"}, {"name": "DB_PASSWORD", "at": "pkg/utils/connection_url_builder.go:22"}, {"name": "DB_NAME", "at": "pkg/utils/connection_url_builder.go:23"}, {"name": "JWT_SECRET_KEY", "at": "pkg/middleware/jwt_middleware.go:16"}, {"name": "JWT_SECRET_KEY_EXPIRE_MINUTES_COUNT", "at": "pkg/utils/jwt_generator.go:48"}], "files": [{"name": ".env.test", "at": "pkg/routes/private_routes_test.go:18"}], "tools": [{"name": "go", "at": "go.mod:3"}, {"name": "gocritic", "at": "Makefile:12"}, {"name": "gosec", "at": "Makefile:15"}, {"name": "golangci-lint", "at": "Makefile:18"}]}` | make runs the four prerequisites itself and stops at the first that fails, so the tests start only after the three checks pass. The service is the one DB_TYPE names; MySQL is the alternative. | not measured |  |  |  |  |  |  |  |  |
| tests | github.com/create-go-app/fiber-go-template |  | Makefile:20 | . | go, test, -v, -timeout, 30s, -coverprofile=cover.out, -cover, ./... | project | dichiarato | Makefile:21 | go test -v -timeout 30s -coverprofile=cover.out | Runs the two route tests of the module, inside the process, with a coverage profile in cover.out. | go test | integration | `{"services": [{"name": "PostgreSQL", "at": "platform/database/postgres.go:30"}], "env": [{"name": "DB_TYPE", "at": "platform/database/open_db_connection.go:25"}, {"name": "DB_HOST", "at": "pkg/utils/connection_url_builder.go:19"}, {"name": "DB_PORT", "at": "pkg/utils/connection_url_builder.go:20"}, {"name": "DB_USER", "at": "pkg/utils/connection_url_builder.go:21"}, {"name": "DB_PASSWORD", "at": "pkg/utils/connection_url_builder.go:22"}, {"name": "DB_NAME", "at": "pkg/utils/connection_url_builder.go:23"}, {"name": "JWT_SECRET_KEY", "at": "pkg/middleware/jwt_middleware.go:16"}, {"name": "JWT_SECRET_KEY_EXPIRE_MINUTES_COUNT", "at": "pkg/utils/jwt_generator.go:48"}], "files": [{"name": ".env.test", "at": "pkg/routes/private_routes_test.go:18"}], "tools": [{"name": "go", "at": "go.mod:3"}]}` | The tests load .env.test, which keeps a variable already set. Two of the five cases expect a 404 that comes only after the database connection opened (app/controllers/book_controller.go:74 and 411); any error of the query gives the same 404, so the tables need not exist. Redis and the server are not needed. | not measured | pkg/routes/private_routes_test.go:16, pkg/routes/public_routes_test.go:14 |  |  |  |  |  |  |  |
| starts |  | API Docs |  | . | make, docker.run | project | dichiarato | Makefile:39 | docker.run: docker.network docker.postgres swag docker.fiber docker.redis migrate.up | Starts the whole system in containers: the network, PostgreSQL, the Swagger document, the image and container of the server, Redis, then the migration. |  |  | `{"env": [{"name": "HOME", "at": "Makefile:62"}, {"name": "PWD", "at": "Makefile:5"}], "files": [{"name": ".env", "at": "Dockerfile:22"}], "tools": [{"name": "docker", "at": "README.md:21"}, {"name": "migrate", "at": "README.md:23"}, {"name": "swag", "at": "README.md:24"}]}` | make runs the six targets itself, in the written order. The documentation names it as the way to run the project (README.md:32) and gives the page 127.0.0.1:5000/swagger/index.html (README.md:35). The migration runs on the host against the container name cgapp-postgres: see the gap. | not measured |  | yes | 5000 | Makefile:52 | `[{"service": "cgapp-fiber", "port": 5000, "port_in": "Makefile:52"}, {"service": "cgapp-postgres", "port": 5432, "port_in": "Makefile:63"}, {"service": "cgapp-redis", "port": 6379, "port_in": "Makefile:70"}]` |  |  |  |
| starts | github.com/create-go-app/fiber-go-template | API Docs |  | . | make, run | project | dichiarato | Makefile:27 | run: swag build | Writes the Swagger document again, runs the checks, the tests and the build, then starts the binary of the server on the host. |  |  | `{"services": [{"name": "PostgreSQL", "at": "platform/database/postgres.go:30"}, {"name": "Redis", "at": "platform/cache/redis.go:30"}], "env": [{"name": "SERVER_HOST", "at": "pkg/utils/connection_url_builder.go:47"}, {"name": "SERVER_PORT", "at": "pkg/utils/connection_url_builder.go:48"}, {"name": "JWT_SECRET_KEY", "at": "pkg/middleware/jwt_middleware.go:16"}, {"name": "JWT_SECRET_KEY_EXPIRE_MINUTES_COUNT", "at": "pkg/utils/jwt_generator.go:48"}, {"name": "JWT_REFRESH_KEY", "at": "pkg/utils/jwt_generator.go:83"}, {"name": "DB_TYPE", "at": "platform/database/open_db_connection.go:25"}, {"name": "DB_HOST", "at": "pkg/utils/connection_url_builder.go:19"}, {"name": "DB_PORT", "at": "pkg/utils/connection_url_builder.go:20"}, {"name": "DB_USER", "at": "pkg/utils/connection_url_builder.go:21"}, {"name": "DB_PASSWORD", "at": "pkg/utils/connection_url_builder.go:22"}, {"name": "DB_NAME", "at": "pkg/utils/connection_url_builder.go:23"}, {"name": "REDIS_HOST", "at": "pkg/utils/connection_url_builder.go:40"}, {"name": "REDIS_PORT", "at": "pkg/utils/connection_url_builder.go:41"}, {"name": "PWD", "at": "Makefile:4"}], "commands": [{"name": "make migrate.up", "at": "Makefile:30"}], "files": [{"name": ".env", "at": "main.go:15"}, {"name": ".env.test", "at": "pkg/routes/private_routes_test.go:18"}], "tools": [{"name": "go", "at": "go.mod:3"}, {"name": "swag", "at": "README.md:24"}, {"name": "gosec", "at": "README.md:25"}, {"name": "gocritic", "at": "README.md:26"}, {"name": "golangci-lint", "at": "README.md:27"}]}` | Outside the Docker network DB_HOST and REDIS_HOST must be changed: .env.example names the containers (.env.example:19 and 30). The build depends on the tests, so it needs a database even to build. | not measured |  |  | 5000 | .env.example:8 |  |  |  |  |
| starts | github.com/create-go-app/fiber-go-template | API Docs | Makefile:27 | . | $(BUILD_DIR)/$(APP_NAME) | project | dichiarato | Makefile:28 | $(BUILD_DIR)/$(APP_NAME) | Starts the built binary, build/apiserver, which loads .env from the working directory. |  |  | `{"services": [{"name": "PostgreSQL", "at": "platform/database/postgres.go:30"}, {"name": "Redis", "at": "platform/cache/redis.go:30"}], "env": [{"name": "DB_TYPE", "at": "platform/database/open_db_connection.go:25"}, {"name": "DB_HOST", "at": "pkg/utils/connection_url_builder.go:19"}, {"name": "DB_PORT", "at": "pkg/utils/connection_url_builder.go:20"}, {"name": "DB_USER", "at": "pkg/utils/connection_url_builder.go:21"}, {"name": "DB_PASSWORD", "at": "pkg/utils/connection_url_builder.go:22"}, {"name": "DB_NAME", "at": "pkg/utils/connection_url_builder.go:23"}, {"name": "JWT_SECRET_KEY_EXPIRE_MINUTES_COUNT", "at": "pkg/utils/jwt_generator.go:48"}, {"name": "PWD", "at": "Makefile:4"}], "commands": [{"name": "make build", "at": "Makefile:24"}, {"name": "make migrate.up", "at": "Makefile:30"}], "files": [{"name": ".env", "at": "main.go:15"}]}` | BUILD_DIR and APP_NAME are make variables (Makefile:4 and 3): the path is $(PWD)/build/apiserver. The process starts without PostgreSQL and Redis; they are opened by the requests that use them. | not measured |  |  | 5000 | .env.example:8 |  | yes | `[{"root": ".", "argv": ["swag", "init"], "declared_in": "Makefile:85"}, {"root": ".", "argv": ["go", "build", "-ldflags=\"-w -s\"", "-o", "$(BUILD_DIR)/$(APP_NAME)", "main.go"], "declared_in": "Makefile:25"}]` |  |
| starts | github.com/create-go-app/fiber-go-template | API Docs |  | . | make, docker.fiber | project | dichiarato | Makefile:48 | docker.fiber: docker.fiber.build | Builds the image of the server and starts its container on port 5000. |  |  | `{"services": [{"name": "PostgreSQL", "at": "Makefile:55"}, {"name": "Redis", "at": "Makefile:66"}], "commands": [{"name": "make docker.network", "at": "Makefile:41"}, {"name": "make docker.postgres", "at": "Makefile:55"}, {"name": "make docker.redis", "at": "Makefile:66"}, {"name": "make migrate.up", "at": "Makefile:30"}], "files": [{"name": ".env", "at": "Dockerfile:22"}], "tools": [{"name": "docker", "at": "README.md:21"}]}` |  | not measured |  |  | 5000 | Makefile:52 |  |  |  |  |
| starts | github.com/create-go-app/fiber-go-template | API Docs | Makefile:48 | . | docker, run, --rm, -d, --name, cgapp-fiber, --network, dev-network, -p, 5000:5000, fiber | project | dichiarato | Makefile:49 | docker run --rm -d | Starts the container cgapp-fiber from the image fiber on the network dev-network. |  |  | `{"services": [{"name": "PostgreSQL", "at": "Makefile:55"}, {"name": "Redis", "at": "Makefile:66"}], "commands": [{"name": "make docker.network", "at": "Makefile:41"}], "tools": [{"name": "docker", "at": "README.md:21"}]}` | The command goes on over Makefile:49 to 53. The container listens on the SERVER_PORT of the .env copied into the image; 5000 is the published port. | not measured |  |  | 5000 | Makefile:52 |  |  | `[{"root": ".", "argv": ["docker", "build", "-t", "fiber", "."], "declared_in": "Makefile:46"}]` |  |
| starts | github.com/create-go-app/fiber-go-template | API Docs |  | . | /apiserver | project | dichiarato | Dockerfile:25 | ENTRYPOINT ["/apiserver"] | The entry point of the image: the server's binary, with the .env copied beside it. |  |  | `{"services": [{"name": "PostgreSQL", "at": "platform/database/postgres.go:30"}, {"name": "Redis", "at": "platform/cache/redis.go:30"}], "env": [{"name": "DB_TYPE", "at": "platform/database/open_db_connection.go:25"}, {"name": "DB_HOST", "at": "pkg/utils/connection_url_builder.go:19"}, {"name": "DB_PORT", "at": "pkg/utils/connection_url_builder.go:20"}, {"name": "DB_USER", "at": "pkg/utils/connection_url_builder.go:21"}, {"name": "DB_PASSWORD", "at": "pkg/utils/connection_url_builder.go:22"}, {"name": "DB_NAME", "at": "pkg/utils/connection_url_builder.go:23"}, {"name": "JWT_SECRET_KEY_EXPIRE_MINUTES_COUNT", "at": "pkg/utils/jwt_generator.go:48"}], "files": [{"name": ".env", "at": "Dockerfile:22"}]}` | It runs in the root folder / of an image made from scratch, not in a folder of the project. | not measured |  |  | 5000 | .env.example:8 |  |  |  |  |
| builds | github.com/create-go-app/fiber-go-template |  |  | . | make, build | project | dichiarato | Makefile:24 | build: test | Runs the target test, then builds the static binary build/apiserver. |  |  | `{"services": [{"name": "PostgreSQL", "at": "platform/database/postgres.go:30"}], "env": [{"name": "DB_TYPE", "at": "platform/database/open_db_connection.go:25"}, {"name": "DB_HOST", "at": "pkg/utils/connection_url_builder.go:19"}, {"name": "DB_PORT", "at": "pkg/utils/connection_url_builder.go:20"}, {"name": "DB_USER", "at": "pkg/utils/connection_url_builder.go:21"}, {"name": "DB_PASSWORD", "at": "pkg/utils/connection_url_builder.go:22"}, {"name": "DB_NAME", "at": "pkg/utils/connection_url_builder.go:23"}, {"name": "JWT_SECRET_KEY", "at": "pkg/middleware/jwt_middleware.go:16"}, {"name": "JWT_SECRET_KEY_EXPIRE_MINUTES_COUNT", "at": "pkg/utils/jwt_generator.go:48"}, {"name": "PWD", "at": "Makefile:4"}], "files": [{"name": ".env.test", "at": "pkg/routes/private_routes_test.go:18"}], "tools": [{"name": "go", "at": "go.mod:3"}, {"name": "gosec", "at": "README.md:25"}, {"name": "gocritic", "at": "README.md:26"}, {"name": "golangci-lint", "at": "README.md:27"}]}` | It needs a database only because it depends on the tests. | not measured |  |  |  |  |  |  |  |  |
| builds | github.com/create-go-app/fiber-go-template |  | Makefile:24 | . | go, build, -ldflags="-w -s", -o, $(BUILD_DIR)/$(APP_NAME), main.go | project | dichiarato | Makefile:25 | CGO_ENABLED=0 go build -ldflags= | Builds the static binary build/apiserver from main.go. |  |  | `{"env": [{"name": "PWD", "at": "Makefile:4"}], "tools": [{"name": "go", "at": "go.mod:3"}]}` |  | not measured |  |  |  |  |  | yes |  | `{"CGO_ENABLED": "0"}` |
| builds | github.com/create-go-app/fiber-go-template |  |  | . | make, docker.fiber.build | project | dichiarato | Makefile:45 | docker.fiber.build: | Builds the image fiber of the server. |  |  | `{"files": [{"name": ".env", "at": "Dockerfile:22"}], "tools": [{"name": "docker", "at": "README.md:21"}]}` |  | not measured |  |  |  |  |  |  |  |  |
| builds | github.com/create-go-app/fiber-go-template |  | Makefile:45 | . | docker, build, -t, fiber, . | project | dichiarato | Makefile:46 | docker build -t fiber . | Builds the image fiber from the Dockerfile at the root. |  |  | `{"files": [{"name": ".env", "at": "Dockerfile:22"}], "tools": [{"name": "docker", "at": "README.md:21"}]}` | The image copies /build/.env, a file that is not tracked: the build fails where it was not made from .env.example. | not measured |  |  |  |  |  |  |  |  |
| builds | github.com/create-go-app/fiber-go-template |  |  | . | go, build, -ldflags="-s -w", -o, apiserver, . | project | dichiarato | Dockerfile:17 | RUN go build -ldflags="-s -w" -o apiserver . | Builds the server's binary for linux/amd64 inside the image's builder stage. |  |  | `{"env": [{"name": "CGO_ENABLED", "at": "Dockerfile:16"}, {"name": "GOOS", "at": "Dockerfile:16"}, {"name": "GOARCH", "at": "Dockerfile:16"}], "tools": [{"name": "go", "at": "Dockerfile:1"}]}` | The three variables are set by an ENV line of the Dockerfile, not in front of the command. | not measured |  |  |  |  |  | yes | `[{"root": ".", "argv": ["go", "mod", "download"], "declared_in": "Dockerfile:10"}]` |  |
| prepares | github.com/create-go-app/fiber-go-template |  |  | . | go, mod, download | project | dichiarato | Dockerfile:10 | RUN go mod download | Downloads the Go modules in the image's builder stage. |  |  | `{"tools": [{"name": "go", "at": "Dockerfile:1"}]}` |  | not measured |  |  |  |  |  |  |  |  |
| prepares | github.com/create-go-app/fiber-go-template |  |  | . | make, swag | project | dichiarato | Makefile:84 | swag: | Generates the Swagger document in docs/ from the annotations of the code. |  |  | `{"tools": [{"name": "swag", "at": "README.md:24"}]}` |  | not measured |  |  |  |  |  |  |  |  |
| prepares | github.com/create-go-app/fiber-go-template |  | Makefile:84 | . | swag, init | project | dichiarato | Makefile:85 | swag init | Writes docs/docs.go, docs/swagger.json and docs/swagger.yaml again. |  |  | `{"tools": [{"name": "swag", "at": "README.md:24"}]}` | The three files are tracked: a start does not need it unless the annotations changed. | not measured |  |  |  |  |  |  |  |  |
| prepares | github.com/create-go-app/fiber-go-template |  |  | . | make, docker.network | project | dichiarato | Makefile:41 | docker.network: | Creates the Docker network dev-network where it does not exist. |  |  | `{"tools": [{"name": "docker", "at": "README.md:21"}]}` |  | not measured |  |  |  |  |  |  |  |  |
| prepares | github.com/create-go-app/fiber-go-template |  | Makefile:41 | . | docker, network, create, -d, bridge, dev-network | project | dichiarato | Makefile:43 | docker network create -d bridge dev-network | Creates the bridge network dev-network that the containers of the Makefile join (run only where docker network inspect finds none). |  |  | `{"tools": [{"name": "docker", "at": "README.md:21"}]}` |  | not measured |  |  |  |  |  |  |  |  |
| prepares | github.com/create-go-app/fiber-go-template |  |  | . | make, docker.postgres | project | dichiarato | Makefile:55 | docker.postgres: | Starts the PostgreSQL container that the server and the migrations use. |  |  | `{"env": [{"name": "HOME", "at": "Makefile:62"}], "commands": [{"name": "make docker.network", "at": "Makefile:41"}], "tools": [{"name": "docker", "at": "README.md:21"}]}` |  | not measured |  |  |  |  |  |  |  |  |
| prepares | github.com/create-go-app/fiber-go-template |  | Makefile:55 | . | docker, run, --rm, -d, --name, cgapp-postgres, --network, dev-network, -e, POSTGRES_USER=postgres, -e, POSTGRES_PASSWORD=$POSTGRES_PASSWORD, -e, POSTGRES_DB=postgres, -v, ${HOME}/dev-postgres/data/:/var/lib/postgresql/data, -p, 5432:5432, postgres | project | dichiarato | Makefile:56 | docker run --rm -d | Starts the container cgapp-postgres on port 5432, with its data in a folder of the home directory. |  |  | `{"env": [{"name": "HOME", "at": "Makefile:62"}, {"name": "POSTGRES_PASSWORD", "at": "Makefile:60"}], "commands": [{"name": "make docker.network", "at": "Makefile:41"}], "tools": [{"name": "docker", "at": "README.md:21"}]}` | The command goes on over Makefile:56 to 64. The password the Makefile writes at line 60 is replaced here by $POSTGRES_PASSWORD and never copied. The image has no tag. | not measured |  |  |  |  |  | yes |  |  |
| prepares | github.com/create-go-app/fiber-go-template |  |  | . | make, docker.redis | project | dichiarato | Makefile:66 | docker.redis: | Starts the Redis container that the server uses. |  |  | `{"commands": [{"name": "make docker.network", "at": "Makefile:41"}], "tools": [{"name": "docker", "at": "README.md:21"}]}` |  | not measured |  |  |  |  |  |  |  |  |
| prepares | github.com/create-go-app/fiber-go-template |  | Makefile:66 | . | docker, run, --rm, -d, --name, cgapp-redis, --network, dev-network, -p, 6379:6379, redis | project | dichiarato | Makefile:67 | docker run --rm -d | Starts the container cgapp-redis on port 6379. |  |  | `{"commands": [{"name": "make docker.network", "at": "Makefile:41"}], "tools": [{"name": "docker", "at": "README.md:21"}]}` | The command goes on over Makefile:67 to 71. The image has no tag. | not measured |  |  |  |  |  |  |  |  |
| prepares | github.com/create-go-app/fiber-go-template |  |  | . | make, migrate.up | project | dichiarato | Makefile:30 | migrate.up: | Creates the tables users and books in PostgreSQL with the migrate tool. |  |  | `{"services": [{"name": "PostgreSQL", "at": "Makefile:6"}], "env": [{"name": "DATABASE_URL", "at": "Makefile:6"}, {"name": "PWD", "at": "Makefile:5"}], "tools": [{"name": "migrate", "at": "README.md:23"}]}` |  | not measured |  |  |  |  |  |  |  |  |
| prepares | github.com/create-go-app/fiber-go-template |  | Makefile:30 | . | migrate, -path, $(MIGRATIONS_FOLDER), -database, "$(DATABASE_URL)", up | project | dichiarato | Makefile:31 | migrate -path $(MIGRATIONS_FOLDER) -database "$(DATABASE_URL)" up | Applies the migrations of platform/migrations at the address of DATABASE_URL. |  |  | `{"services": [{"name": "PostgreSQL", "at": "Makefile:6"}], "env": [{"name": "DATABASE_URL", "at": "Makefile:6"}, {"name": "PWD", "at": "Makefile:5"}], "files": [{"name": "platform/migrations", "at": "Makefile:5"}], "tools": [{"name": "migrate", "at": "README.md:23"}]}` | MIGRATIONS_FOLDER and DATABASE_URL are make variables (Makefile:5 and 6); the address names the container cgapp-postgres, and make takes another one on its command line. | not measured |  |  |  |  |  | yes |  |  |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | interactive | rests_on | port | port_in | needs | note | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | github.com/create-go-app/fiber-go-template | API Docs | . | dlv, debug, . | proposal | proposto | Starts the server under the Delve debugger. | The module is one Go program whose main is at the root and Delve is the debugger of Go: it builds and starts the same program as the target run. | yes | main.go:30, go.mod:3, Makefile:25, Makefile:28 | 5000 | .env.example:8 | `{"services": [{"name": "PostgreSQL", "at": "platform/database/postgres.go:30"}, {"name": "Redis", "at": "platform/cache/redis.go:30"}], "env": [{"name": "DB_TYPE", "at": "platform/database/open_db_connection.go:25"}, {"name": "DB_HOST", "at": "pkg/utils/connection_url_builder.go:19"}, {"name": "DB_PORT", "at": "pkg/utils/connection_url_builder.go:20"}, {"name": "DB_USER", "at": "pkg/utils/connection_url_builder.go:21"}, {"name": "DB_PASSWORD", "at": "pkg/utils/connection_url_builder.go:22"}, {"name": "DB_NAME", "at": "pkg/utils/connection_url_builder.go:23"}, {"name": "JWT_SECRET_KEY_EXPIRE_MINUTES_COUNT", "at": "pkg/utils/jwt_generator.go:48"}], "files": [{"name": ".env", "at": "main.go:15"}], "tools": [{"name": "go", "at": "go.mod:3"}]}` | It also needs the tool dlv, which no file of the project names. | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| STAGE_STATUS | With the value dev the server starts without a graceful shutdown; with any other value, or none, with it. | no | github.com/create-go-app/fiber-go-template | starts, debug | main.go:47 | no |  | `[{"where": "template", "at": ".env.example:4", "how": "literal"}, {"where": "docs", "at": "README.md:79", "how": "literal"}, {"where": "env file", "at": ".env.test", "how": "literal"}]` |  |
| SERVER_HOST | The address the server listens on; an empty one listens on every address. | no | github.com/create-go-app/fiber-go-template | starts, debug | pkg/utils/connection_url_builder.go:47 | no |  | `[{"where": "template", "at": ".env.example:7", "how": "literal"}, {"where": "docs", "at": "README.md:82", "how": "literal"}, {"where": "env file", "at": ".env.test", "how": "literal"}]` |  |
| SERVER_PORT | The port the server listens on; the code has no default, and with none the address ends in a colon and the system chooses the port. | no | github.com/create-go-app/fiber-go-template | starts, debug | pkg/utils/connection_url_builder.go:48 | no |  | `[{"where": "template", "at": ".env.example:8", "how": "literal"}, {"where": "docs", "at": "README.md:83", "how": "literal"}, {"where": "env file", "at": ".env.test", "how": "literal"}]` |  |
| SERVER_READ_TIMEOUT | Seconds the server waits for a whole request; a missing value counts as zero, no limit. | no | github.com/create-go-app/fiber-go-template | starts, debug | pkg/configs/fiber_config.go:15 | no |  | `[{"where": "template", "at": ".env.example:9", "how": "literal"}, {"where": "docs", "at": "README.md:84", "how": "literal"}, {"where": "env file", "at": ".env.test", "how": "literal"}]` |  |
| JWT_SECRET_KEY | The key that signs and checks the access tokens; no line refuses an empty one, which anyone could then sign with. | yes | github.com/create-go-app/fiber-go-template | tests, starts, debug | pkg/middleware/jwt_middleware.go:16, pkg/utils/jwt_generator.go:45, pkg/utils/jwt_parser.go:79 | no |  | `[{"where": "template", "at": ".env.example:12", "how": "literal"}, {"where": "docs", "at": "README.md:87", "how": "literal"}, {"where": "env file", "at": ".env.test", "how": "literal"}]` |  |
| JWT_SECRET_KEY_EXPIRE_MINUTES_COUNT | Minutes an access token lasts; a missing value counts as zero, so every token is born expired: the private routes refuse it and TestPrivateRoutes fails, while the server itself starts. | no | github.com/create-go-app/fiber-go-template | tests, starts, debug | pkg/utils/jwt_generator.go:48 | yes |  | `[{"where": "template", "at": ".env.example:13", "how": "literal"}, {"where": "docs", "at": "README.md:88", "how": "literal"}, {"where": "env file", "at": ".env.test", "how": "literal"}]` |  |
| JWT_REFRESH_KEY | The salt of the hash that makes a refresh token; an empty one is accepted. | yes | github.com/create-go-app/fiber-go-template | tests, starts, debug | pkg/utils/jwt_generator.go:83 | no |  | `[{"where": "template", "at": ".env.example:14", "how": "literal"}, {"where": "docs", "at": "README.md:89", "how": "literal"}, {"where": "env file", "at": ".env.test", "how": "literal"}]` |  |
| JWT_REFRESH_KEY_EXPIRE_HOURS_COUNT | Hours a refresh token lasts; a missing value counts as zero and the renewal refuses the token. | no | github.com/create-go-app/fiber-go-template | tests, starts, debug | pkg/utils/jwt_generator.go:93 | no |  | `[{"where": "template", "at": ".env.example:15", "how": "literal"}, {"where": "docs", "at": "README.md:90", "how": "literal"}, {"where": "env file", "at": ".env.test", "how": "literal"}]` | token renewal |
| DB_TYPE | Chooses the database: pgx (PostgreSQL) or mysql; with any other value no connection is opened and no error is given. | no | github.com/create-go-app/fiber-go-template | tests, starts, debug | platform/database/open_db_connection.go:25 | yes |  | `[{"where": "template", "at": ".env.example:18", "how": "literal"}, {"where": "docs", "at": "README.md:93", "how": "literal"}, {"where": "env file", "at": ".env.test", "how": "literal"}]` |  |
| DB_HOST | Host of the database; the template names the container, which only the Docker network resolves. The server starts without it, the tests and every request that uses the database do not. | no | github.com/create-go-app/fiber-go-template | tests, starts, debug | pkg/utils/connection_url_builder.go:19, pkg/utils/connection_url_builder.go:32 | yes |  | `[{"where": "template", "at": ".env.example:19", "how": "literal"}, {"where": "docs", "at": "README.md:94", "how": "literal"}, {"where": "env file", "at": ".env.test", "how": "literal"}]` |  |
| DB_PORT | Port of the database. | no | github.com/create-go-app/fiber-go-template | tests, starts, debug | pkg/utils/connection_url_builder.go:20, pkg/utils/connection_url_builder.go:33 | yes |  | `[{"where": "template", "at": ".env.example:20", "how": "literal"}, {"where": "docs", "at": "README.md:95", "how": "literal"}, {"where": "env file", "at": ".env.test", "how": "literal"}]` |  |
| DB_USER | Account of the database. | no | github.com/create-go-app/fiber-go-template | tests, starts, debug | pkg/utils/connection_url_builder.go:21, pkg/utils/connection_url_builder.go:30 | yes |  | `[{"where": "template", "at": ".env.example:21", "how": "literal"}, {"where": "docs", "at": "README.md:96", "how": "literal"}, {"where": "env file", "at": ".env.test", "how": "literal"}]` |  |
| DB_PASSWORD | Password of the database account; it must be the one the database was created with. | yes | github.com/create-go-app/fiber-go-template | tests, starts, debug | pkg/utils/connection_url_builder.go:22, pkg/utils/connection_url_builder.go:31 | yes |  | `[{"where": "template", "at": ".env.example:22", "how": "literal"}, {"where": "docs", "at": "README.md:97", "how": "literal"}, {"where": "env file", "at": ".env.test", "how": "literal"}]` |  |
| DB_NAME | Name of the database. | no | github.com/create-go-app/fiber-go-template | tests, starts, debug | pkg/utils/connection_url_builder.go:23, pkg/utils/connection_url_builder.go:34 | yes |  | `[{"where": "template", "at": ".env.example:23", "how": "literal"}, {"where": "docs", "at": "README.md:98", "how": "literal"}, {"where": "env file", "at": ".env.test", "how": "literal"}]` |  |
| DB_SSL_MODE | TLS mode of the PostgreSQL connection, not read for MySQL. | no | github.com/create-go-app/fiber-go-template | tests, starts, debug | pkg/utils/connection_url_builder.go:24 | no |  | `[{"where": "template", "at": ".env.example:24", "how": "literal"}, {"where": "docs", "at": "README.md:99", "how": "literal"}, {"where": "env file", "at": ".env.test", "how": "literal"}]` |  |
| DB_MAX_CONNECTIONS | Most open connections of a pool; a missing value counts as zero, no limit. | no | github.com/create-go-app/fiber-go-template | tests, starts, debug | platform/database/postgres.go:19, platform/database/mysql.go:19 | no |  | `[{"where": "template", "at": ".env.example:25", "how": "literal"}, {"where": "docs", "at": "README.md:100", "how": "literal"}, {"where": "env file", "at": ".env.test", "how": "literal"}]` |  |
| DB_MAX_IDLE_CONNECTIONS | Most idle connections of a pool; a missing value counts as zero. | no | github.com/create-go-app/fiber-go-template | tests, starts, debug | platform/database/postgres.go:20, platform/database/mysql.go:20 | no |  | `[{"where": "template", "at": ".env.example:26", "how": "literal"}, {"where": "docs", "at": "README.md:101", "how": "literal"}, {"where": "env file", "at": ".env.test", "how": "literal"}]` |  |
| DB_MAX_LIFETIME_CONNECTIONS | Lifetime of a connection, which the code takes as nanoseconds; a missing value counts as zero, no limit. | no | github.com/create-go-app/fiber-go-template | tests, starts, debug | platform/database/postgres.go:21, platform/database/mysql.go:21 | no |  | `[{"where": "template", "at": ".env.example:27", "how": "literal"}, {"where": "docs", "at": "README.md:102", "how": "literal"}, {"where": "env file", "at": ".env.test", "how": "literal"}]` |  |
| REDIS_HOST | Host of Redis; the template names the container, which only the Docker network resolves. | no | github.com/create-go-app/fiber-go-template | starts, debug | pkg/utils/connection_url_builder.go:40 | no |  | `[{"where": "template", "at": ".env.example:30", "how": "literal"}, {"where": "docs", "at": "README.md:105", "how": "literal"}, {"where": "env file", "at": ".env.test", "how": "literal"}]` | sign-in, sign-out and token renewal |
| REDIS_PORT | Port of Redis. | no | github.com/create-go-app/fiber-go-template | starts, debug | pkg/utils/connection_url_builder.go:41 | no |  | `[{"where": "template", "at": ".env.example:31", "how": "literal"}, {"where": "docs", "at": "README.md:106", "how": "literal"}, {"where": "env file", "at": ".env.test", "how": "literal"}]` | sign-in, sign-out and token renewal |
| REDIS_PASSWORD | Password of Redis; the Redis of the Makefile has none. | yes | github.com/create-go-app/fiber-go-template | starts, debug | platform/cache/redis.go:26 | no |  | `[{"where": "template", "at": ".env.example:32", "how": "empty"}, {"where": "docs", "at": "README.md:107", "how": "empty"}, {"where": "env file", "at": ".env.test", "how": "literal"}]` |  |
| REDIS_DB_NUMBER | Number of the Redis database; a missing value counts as zero. | no | github.com/create-go-app/fiber-go-template | starts, debug | platform/cache/redis.go:15 | no |  | `[{"where": "template", "at": ".env.example:33", "how": "literal"}, {"where": "docs", "at": "README.md:108", "how": "literal"}, {"where": "env file", "at": ".env.test", "how": "literal"}]` |  |
| DATABASE_URL | Address, with the password in it, of the PostgreSQL that the migrations change; a make variable, so a value of the environment does not replace it and one on make's command line does. | yes | github.com/create-go-app/fiber-go-template | prepares | Makefile:31, Makefile:34, Makefile:37 | yes | Makefile:6 | `[{"where": "script", "at": "Makefile:6", "how": "literal"}]` |  |
| POSTGRES_USER | Account that the PostgreSQL container creates; the postgres image defaults to postgres. | no |  | prepares | Makefile:59 | no | Makefile:59 | `[{"where": "script", "at": "Makefile:59", "how": "literal"}]` |  |
| POSTGRES_PASSWORD | Password of the account that the PostgreSQL container creates. | yes |  | prepares | Makefile:60 | yes | Makefile:60 | `[{"where": "script", "at": "Makefile:60", "how": "literal"}]` |  |
| POSTGRES_DB | Database that the PostgreSQL container creates. | no |  | prepares | Makefile:61 | no | Makefile:61 | `[{"where": "script", "at": "Makefile:61", "how": "literal"}]` |  |
| CGO_ENABLED | Turns cgo off, so that the binary is static and runs in an image made from scratch. | no | github.com/create-go-app/fiber-go-template | builds | Makefile:25, Dockerfile:16 | no | Makefile:25 | `[{"where": "script", "at": "Makefile:25", "how": "literal"}, {"where": "dockerfile", "at": "Dockerfile:16", "how": "literal"}]` |  |
| GOOS | Operating system the image's binary is built for. | no | github.com/create-go-app/fiber-go-template | builds | Dockerfile:16 | no | Dockerfile:16 | `[{"where": "dockerfile", "at": "Dockerfile:16", "how": "literal"}]` |  |
| GOARCH | Processor the image's binary is built for. | no | github.com/create-go-app/fiber-go-template | builds | Dockerfile:16 | no | Dockerfile:16 | `[{"where": "dockerfile", "at": "Dockerfile:16", "how": "literal"}]` |  |
| HOME | The person's home directory, given by the shell: it holds the data folder of the PostgreSQL container. | no | github.com/create-go-app/fiber-go-template | prepares, starts | Makefile:62 | no |  |  |  |
| PWD | The working directory, given by the shell: make makes the build and the migrations folder from it. | no | github.com/create-go-app/fiber-go-template | builds, starts, prepares | Makefile:4, Makefile:5 | yes |  |  |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| github.com/create-go-app/fiber-go-template |  | form | /user/sign/in | E-mail and password sent as JSON give an access and a refresh token; a person registers with the role they name, so an admin account needs nobody's help. | pkg/routes/public_routes.go:19 | app/controllers/auth_controller.go:156 | `{"from": "registration", "env": [], "at": "pkg/routes/public_routes.go:18"}` | User sign-in, User sign-out, Token renewal, Book creation, Book update, Book deletion, Access token check |
| github.com/create-go-app/fiber-go-template |  | token | middleware.JWTProtected() | The private routes ask for the access token of a sign-in in the Authorization header, as Bearer. | pkg/routes/private_routes.go:15 | pkg/middleware/jwt_middleware.go:16 | `{"from": "registration", "env": [], "at": "pkg/routes/public_routes.go:18"}` | User sign-out, Token renewal, Book creation, Book update, Book deletion, Access token check |
| github.com/create-go-app/fiber-go-template |  | token | route.Delete("/book", middleware.JWTProtected() | The private test signs its own access tokens, with JWT_SECRET_KEY, for a random account id that no database holds, one with book:delete and one with no credential. | pkg/routes/private_routes.go:23 | pkg/middleware/jwt_middleware.go:16 | `{"from": "fixture", "env": [], "at": "pkg/routes/private_routes_test.go:26"}` | tests of github.com/create-go-app/fiber-go-template, Test run |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| The refresh token kept in Redis has no reader: no flow has an arrow that reads it. | The only Redis calls are two Set and one Del (app/controllers/auth_controller.go:199 and 253, app/controllers/token_controller.go:129); the renewal checks only the expiry written inside the token the caller sends (app/controllers/token_controller.go:64). |
| Whether the system works on MySQL was not established; Mysql is a node only because the code can connect to it. | DB_TYPE mysql opens the connection (platform/database/open_db_connection.go:31), but the queries use the $1 placeholders (app/queries/book_query.go:58), the one migration uses uuid-ossp and JSONB (platform/migrations/000001_create_init_tables.up.sql:2 and 29), and no target of the Makefile starts a MySQL server. |
| The values of .env and .env.test were not read. | .env is not tracked (.gitignore:12) and .env.test is a tracked file of values: the settings are known by name from .env.example and from the lines that read them. |
| .github is owned by no node except through Dependabot: the stale-issue bot (.github/stale.yml), the welcome comments (.github/config.yml), the issue templates and FUNDING.yml have no node and no flow. | They are housekeeping of the repository on GitHub, read by GitHub apps the repository cannot show to be installed; there is no CI workflow. |
| The tools the Makefile runs (migrate, swag, gocritic, gosec, golangci-lint) are not nodes. | They are developer tools installed outside the repository (README.md:23); the flows name them in the data of their arrows. |
| CORS, the request logger and the JSON 404 for an unknown path have no node and no flow of their own. | They are middleware of the API server (pkg/middleware/fiber_middleware.go:12, pkg/routes/not_found_route.go:8) with no second node to draw an arrow to; the log goes to the standard output. |
| The folder of PostgreSQL's data on the developer's machine is not a filesystem node. | The docker run of the Makefile mounts it into the PostgreSQL container (Makefile:62): the program never opens it. |
| Which of the two tools a deployment uses to run the server (the binary of make run or the container) is not said beyond local use. | The repository has no deployment file: API server is drawn on Docker because make docker.run is the documented start (README.md:32). |

### Of the graph

| what | class |
| --- | --- |
| PostgreSQL, MySQL and Redis are in no compose file and in no manifest of services: they appear as Go drivers in go.mod, as host names in .env.example (DB_HOST, REDIS_HOST) and as docker run targets of the Makefile, of which MySQL has none | service_from_config |
| the address of every service is built by ConnectionURLBuilder from a name given as a string (postgres, mysql, redis, fiber) and environment variables: no line of code holds a host or a port | address_from_environment |
| MySQL is an alternative to PostgreSQL chosen by DB_TYPE in one switch (platform/database/open_db_connection.go:28); the same queries, written with $1 placeholders, and a migration that uses uuid-ossp and JSONB serve both, and whether they run on MySQL was not established. Every query is listed under postgresql | alternative_backend |
| a DB_TYPE that is neither pgx nor mysql leaves the connection nil with no error (platform/database/open_db_connection.go:28): OpenDBConnection answers no error and queries that hold a nil *sqlx.DB | unhandled_case |
| a route's path is the prefix of a Group (/api/v1, /swagger) plus the literal of the line that registers it; PublicRoutes and PrivateRoutes each open their own group on the same prefix, so GET /api/v1/book/:id and POST, PUT, DELETE /api/v1/book are declared in two files | path_prefix |
| the same path /api/v1/book serves three methods with three handlers, and /api/v1/book/:id a fourth: a join by path alone links a caller to the wrong handler | same_path_several_methods |
| the test builds its path by joining "/api/v1/book/" and a new UUID, and the Swagger document writes /v1/book/{id} under the base path /api: both join the route /api/v1/book/:id only by treating the last segment as a parameter | path_parameter |
| the controllers and the queries have functions of the same name (GetBooks, GetBook, CreateBook, UpdateBook, DeleteBook): db.GetBook inside controllers.GetBook is the method of queries.BookQueries, not the controller calling itself | forbidden_link |
| db.CreateUser and db.GetBook resolve through two levels of embedding: database.Queries embeds *queries.UserQueries and *queries.BookQueries, which embed *sqlx.DB (q.Get, q.Select, q.Exec); no call names the type that holds the method | framework_wiring |
| three things are wired by blank imports with no call: godotenv/autoload loads .env (main.go:15), the docs package registers the Swagger document in its init (main.go:13, docs/docs.go:585), and the pgx and mysql drivers register themselves (platform/database/postgres.go:13, platform/database/mysql.go:13) | framework_wiring |
| the handler of /swagger/* is swagger.HandlerDefault of a library and the 404 handler is an anonymous function given to a.Use: neither is a symbol of the project | anonymous_handler |
| the callers of the routes are the two tests, which send requests inside the process with app.Test, and the generated Swagger document that the API Docs page reads; no client code calls the API. The controls of the Swagger UI (Try it out, Authorize) are the library's and are not listed as actions | generated_client |
| docs/ is generated by swag init from the annotations of the controllers: docs/docs.go is what the server serves, docs/swagger.json and docs/swagger.yaml are copies that nothing reads. The comment of pkg/routes/swagger_route.go:15 (get one user by ID) does not describe its route | generated_code |
| the refresh token written in Redis is never read: RenewTokens checks only the expiry inside the token the caller sends (app/controllers/token_controller.go:64) and writes a new one | store_without_reader |
| queries.BookQueries.GetBooksByAuthor (app/queries/book_query.go:34) has no caller | unused_symbol |
| the JWT middleware keeps the verified token under the context key jwt (pkg/middleware/jwt_middleware.go:17), which no line reads: each private controller parses the Authorization header again (pkg/utils/jwt_parser.go:56) and compares the expiry by hand | store_without_reader |
| the role of a new account comes from the body of the sign-up request and is only checked to be one of the three names (app/controllers/auth_controller.go:63): the roles separate the credentials of a token, not who may have them | authorization |
| every request that uses the database opens a new pool with sqlx.Connect and a ping, and no line closes it after a success; the same holds for the Redis client | resource_lifecycle |
| the image is built from a file .env that is not tracked (Dockerfile:22 copies /build/.env, .gitignore:12 excludes it, .dockerignore:5 excludes only .env.*): a fresh checkout has none | untracked_file |
| go.mod asks for go 1.24.0 with the toolchain go1.24.1, the Dockerfile builds on golang:1.23-alpine and the README's badge says Go 1.19+: whether the image builds was not established | toolchain_mismatch |
| the two route tests run in the process but one case of each expects a 404 that comes only after OpenDBConnection succeeded (app/controllers/book_controller.go:74 and 411): they reach the database that .env.test names, a file of values whose values were not read. Any error of the query answers 404 too, so the tables need not exist; Redis is not reached | tests_need_services |
| migrate runs on the host (Makefile:31) while DATABASE_URL names the container cgapp-postgres (Makefile:6), a host name of the Docker network dev-network: whether make docker.run reaches the database from the host was not established | host_name_of_container |
| there is no CI workflow: .github holds only the configuration of Dependabot, of the stale bot and of the welcome comments, and the issue templates | no_ci |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| github.com/create-go-app/fiber-go-template | The interface API Docs has no test of its own. | The two test files (pkg/routes/private_routes_test.go, pkg/routes/public_routes_test.go) send requests to the API inside the process; nothing opens the Swagger page. | no_ui_tests |
| github.com/create-go-app/fiber-go-template | make clean (rm -rf ./build, Makefile:8), make critic (gocritic check -enableAll ./..., Makefile:11), make security (gosec ./..., Makefile:14), make lint (golangci-lint run ./..., Makefile:17), go tool cover -func=cover.out (Makefile:22), make migrate.down (Makefile:33), make migrate.force (Makefile:36, with the make variable version), make docker.stop and its three targets (Makefile:73 to 82), cgapp create (README.md:12). | They clean, check, report coverage, undo or force a migration, stop containers or create another project from this template: none tests, starts, builds, prepares or debugs the module. | other_kind |
| github.com/create-go-app/fiber-go-template | .env.test is a tracked file of values, loaded by the two tests: its 22 names were read, its values were not. | It is not a template. Which host, port and database the tests expect, and so whether they start without the Docker network, is therefore unknown. | environment_file |
| github.com/create-go-app/fiber-go-template | Makefile:6 writes the password of the database inside DATABASE_URL. | The address of the migrations is a literal of the Makefile. | secret_in_source |
| github.com/create-go-app/fiber-go-template | Makefile:60 writes the password of the PostgreSQL container. | The docker run of the target docker.postgres passes it as a literal. | secret_in_source |
| github.com/create-go-app/fiber-go-template | Whether make migrate.up, and so make docker.run to its end, reaches the database from the host. | DATABASE_URL names the container cgapp-postgres (Makefile:6), which only the network dev-network resolves, while migrate runs on the host (Makefile:31); nothing waits for PostgreSQL to accept connections either. | not_established |
| github.com/create-go-app/fiber-go-template | Whether the image builds. | The builder is golang:1.23-alpine (Dockerfile:1) while go.mod asks for go 1.24.0 and the toolchain go1.24.1 (go.mod:3 and 5): it depends on whether that image may download a newer toolchain. | not_established |
| github.com/create-go-app/fiber-go-template | Whether the commands work with MySQL. | DB_TYPE mysql opens the connection (platform/database/open_db_connection.go:31), but no command starts a MySQL server, and the migration and the $1 placeholders are PostgreSQL's. | not_established |
| github.com/create-go-app/fiber-go-template | Whether an empty JWT_SECRET_KEY and an empty DB_SSL_MODE are accepted and an empty SERVER_PORT makes the system choose the port (all three are written as not required), and whether a token that expires the second it is made is refused (JWT_SECRET_KEY_EXPIRE_MINUTES_COUNT is written as required). | No line of the project refuses an empty value; what the libraries do with it is outside the checkout. | not_established |
