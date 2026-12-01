# NestJS Boilerplate (`stack-nestjs-boilerplate`)

Written by `python benchmarks/system-map/case_pages.py` from the references in `benchmarks/project-model/fixtures/real-stack-nestjs-boilerplate/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/brocoders/nestjs-boilerplate |
| commit | 9620f159eefe38f47747d02ab162852367c5472c |
| licence | MIT |
| why | NestJS API template that switches between a relational (TypeORM, PostgreSQL) and a document (Mongoose, MongoDB) persistence through separate compose and env files |
| made | 2026-11-29 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 50 |
| flows | 44 |
| flow steps | 181 |
| modules | 1 |
| entry points | 53 |
| routes joined to callers | 47 |
| external calls | 13 |
| stores | 12 |
| declared commands | 79 |
| proposed commands | 0 |
| environment variables | 62 |
| of which secret | 16 |
| logins | 10 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | routes | where | evidence | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NestJS Boilerplate | altro |  |  |  | A NestJS REST API template with authentication, users, files and mail, that runs on PostgreSQL through TypeORM or on MongoDB through Mongoose. | src, test, .hygen, .hygen.js, .install-scripts | `[{"at": "package.json:2", "has": "nestjs-boilerplate"}]` |  |  |  |  |  |  |  |
| API | servizio o API |  | NestJS Boilerplate |  | The NestJS server: bootstrap, root module, configuration, global prefix, URI versioning, validation and serialization. | src/main.ts, src/app.module.ts, src/config, src/utils | `[{"at": "src/main.ts:18", "has": "NestFactory.create(AppModule)"}]` |  |  |  |  |  |  |  |
| E-mail authentication | autenticazione |  | API |  | The routes that register, confirm, sign in and reset the password of an account with e-mail and password. | src/auth/auth.controller.ts::AuthController.login, src/auth/auth.controller.ts::AuthController.register, src/auth/auth.controller.ts::AuthController.confirmEmail, src/auth/auth.controller.ts::AuthController.forgotPassword, src/auth/auth.controller.ts::AuthController.resetPassword, src/auth/auth.service.ts::AuthService.validateLogin, src/auth/auth.service.ts::AuthService.register, src/auth/auth.service.ts::AuthService.confirmEmail, src/auth/auth.service.ts::AuthService.forgotPassword, src/auth/auth.service.ts::AuthService.resetPassword, src/auth/dto/auth-email-login.dto.ts, src/auth/dto/auth-register-login.dto.ts, src/auth/dto/auth-confirm-email.dto.ts, src/auth/dto/auth-forgot-password.dto.ts, src/auth/dto/auth-reset-password.dto.ts, src/auth/dto/login-response.dto.ts, src/auth/config, src/auth/auth-providers.enum.ts | `[{"at": "src/auth/auth.controller.ts:42", "has": "@Post('email/login')"}]` | POST /api/v1/auth/email/login, POST /api/v1/auth/email/register, POST /api/v1/auth/email/confirm, POST /api/v1/auth/forgot/password, POST /api/v1/auth/reset/password |  |  |  |  |  |  |
| Profile and session | servizio o API |  | API |  | The routes of the signed-in user: own profile, its update and deletion, the confirmation of a new e-mail, token refresh and sign-out. | src/auth/auth.controller.ts::AuthController.me, src/auth/auth.controller.ts::AuthController.update, src/auth/auth.controller.ts::AuthController.delete, src/auth/auth.controller.ts::AuthController.refresh, src/auth/auth.controller.ts::AuthController.logout, src/auth/auth.controller.ts::AuthController.confirmNewEmail, src/auth/auth.service.ts::AuthService.me, src/auth/auth.service.ts::AuthService.update, src/auth/auth.service.ts::AuthService.softDelete, src/auth/auth.service.ts::AuthService.refreshToken, src/auth/auth.service.ts::AuthService.logout, src/auth/auth.service.ts::AuthService.confirmNewEmail, src/auth/dto/auth-update.dto.ts, src/auth/dto/refresh-response.dto.ts, src/session/session.service.ts, src/session/session.module.ts | `[{"at": "src/auth/auth.controller.ts:94", "has": "@Get('me')"}]` | GET /api/v1/auth/me, PATCH /api/v1/auth/me, DELETE /api/v1/auth/me, POST /api/v1/auth/refresh, POST /api/v1/auth/logout, POST /api/v1/auth/email/confirm/new |  |  |  |  |  |  |
| Google sign-in | autenticazione |  | API |  | The route that signs in with a Google ID token: the token is verified, the user is found or created, a session is opened. | src/auth-google, src/auth/auth.service.ts::AuthService.validateSocialLogin, src/social | `[{"at": "src/auth-google/auth-google.controller.ts:17", "has": "path: 'auth/google'"}]` | POST /api/v1/auth/google/login |  |  |  |  |  |  |
| Apple sign-in | autenticazione |  | API |  | The route that signs in with an Apple ID token: the token is verified, the user is found or created, a session is opened. | src/auth-apple, src/auth/auth.service.ts::AuthService.validateSocialLogin, src/social | `[{"at": "src/auth-apple/auth-apple.controller.ts:17", "has": "path: 'auth/apple'"}]` | POST /api/v1/auth/apple/login |  |  |  |  |  |  |
| Facebook sign-in | autenticazione |  | API |  | The route that signs in with a Facebook access token: the token is checked against the app, the profile is fetched, the user is found or created, a session is opened. | src/auth-facebook, src/auth/auth.service.ts::AuthService.validateSocialLogin, src/social | `[{"at": "src/auth-facebook/auth-facebook.controller.ts:17", "has": "path: 'auth/facebook'"}]` | POST /api/v1/auth/facebook/login |  |  |  |  |  |  |
| Access control | autenticazione |  | API |  | The Passport strategies that verify the bearer access token and the refresh token, and the guard that checks the role of the caller. | src/auth/strategies, src/auth/auth.module.ts, src/roles/roles.guard.ts, src/roles/roles.decorator.ts | `[{"at": "src/auth/strategies/jwt.strategy.ts:13", "has": "ExtractJwt.fromAuthHeaderAsBearerToken()"}]` |  |  |  |  |  |  |  |
| User administration | servizio o API |  | API |  | The routes, reserved to administrators, that create, list, read, update and remove users. | src/users/users.controller.ts, src/users/users.service.ts, src/users/users.module.ts, src/users/dto | `[{"at": "src/users/users.controller.ts:44", "has": "path: 'users'"}]` | POST /api/v1/users, GET /api/v1/users, GET /api/v1/users/:id, PATCH /api/v1/users/:id, DELETE /api/v1/users/:id |  |  |  |  |  |  |
| File storage | servizio o API |  | API |  | The upload of images, with the driver that FILE_DRIVER chooses at start: the local folder, S3 through the server, or S3 with a presigned address. | src/files/files.module.ts, src/files/files.service.ts, src/files/config, src/files/dto, src/files/domain | `[{"at": "src/files/files.module.ts:25", "has": "driver === FileDriver.LOCAL"}]` |  |  |  |  |  |  |  |
| Local upload | servizio o API |  | File storage |  | The routes of the local driver: an image is saved in the folder ./files and served back by its name. | src/files/infrastructure/uploader/local | `[{"at": "src/files/infrastructure/uploader/local/files.controller.ts:38", "has": "@Post('upload')"}]` | POST /api/v1/files/upload, GET /api/v1/files/:path |  |  |  |  |  |  |
| S3 upload | servizio o API |  | File storage |  | The route of the S3 driver: the server receives the image and sends it to the bucket. | src/files/infrastructure/uploader/s3 | `[{"at": "src/files/infrastructure/uploader/s3/files.controller.ts:33", "has": "@Post('upload')"}]` | POST /api/v1/files/upload |  |  |  |  |  |  |
| S3 presigned upload | servizio o API |  | File storage |  | The route of the presigned driver: the server signs an address the client uploads to, and records the file. | src/files/infrastructure/uploader/s3-presigned | `[{"at": "src/files/infrastructure/uploader/s3-presigned/files.controller.ts:21", "has": "@Post('upload')"}]` | POST /api/v1/files/upload |  |  |  |  |  |  |
| Home | servizio o API |  | API |  | The root route, outside the API prefix, that answers the name of the application. | src/home | `[{"at": "src/home/home.controller.ts:11", "has": "@Get()"}]` | GET / |  |  |  |  |  |  |
| API docs | schermata |  | API | Browser | The Swagger page of the API, served at /docs from the OpenAPI document built at start. | src/main.ts::SwaggerModule | `[{"at": "src/main.ts:70", "has": "SwaggerModule.setup('docs'"}]` | GET /docs |  |  |  |  |  |  |
| Mail | funzionalità |  | API |  | The three e-mails of the product (activation, password reset, confirmation of a new e-mail) and the mailer that renders and sends them. | src/mail/mail.service.ts, src/mail/mail.module.ts, src/mail/config, src/mail/interfaces, src/mailer | `[{"at": "src/mailer/mailer.service.ts:41", "has": "this.transporter.sendMail("}]` |  |  |  |  |  |  |  |
| Mail templates | filesystem |  | API |  | The Handlebars templates of the e-mails, read from disk each time a mail is sent. | src/mail/mail-templates | `[{"at": "src/mailer/mailer.service.ts:35", "has": "fs.readFile(templatePath"}]` |  |  |  |  |  |  |  |
| Translations | filesystem |  | API |  | The JSON files of the texts in seven languages, loaded and watched from disk by nestjs-i18n. | src/i18n | `[{"at": "src/app.module.ts:67", "has": "path.join(__dirname, '/i18n/')"}]` |  |  |  |  |  |  |  |
| Database | database |  | NestJS Boilerplate | Postgres, MongoDB | The persistence of the API: PostgreSQL through TypeORM entities and migrations, or MongoDB through Mongoose schemas, chosen by DATABASE_TYPE when the modules load. | src/database/config, src/database/typeorm-config.service.ts, src/database/mongoose-config.service.ts, src/users/infrastructure/persistence, src/session/infrastructure/persistence, src/files/infrastructure/persistence, src/roles/infrastructure/persistence, src/statuses/infrastructure/persistence | `[{"at": "src/database/config/database.config.ts:79", "has": "isDocumentDatabase: ['mongodb'].includes("}]` |  |  |  |  |  |  |  |
| User | entità |  | Database | Database | An account: e-mail, password hash, provider and social id, names, photo, role and status. | src/users/domain/user.ts, src/users/infrastructure/persistence/relational/entities/user.entity.ts, src/users/infrastructure/persistence/document/entities/user.schema.ts, store:postgres/user, store:mongodb/UserSchemaClass | `[{"at": "src/users/infrastructure/persistence/relational/entities/user.entity.ts:21", "has": "name: 'user'"}]` |  |  |  |  |  |  |  |
| Session | entità |  | Database | Database | An open sign-in of a user, with the hash that the refresh token must carry. | src/session/domain/session.ts, src/session/infrastructure/persistence/relational/entities/session.entity.ts, src/session/infrastructure/persistence/document/entities/session.schema.ts, store:postgres/session, store:mongodb/SessionSchemaClass | `[{"at": "src/session/infrastructure/persistence/relational/entities/session.entity.ts:16", "has": "name: 'session'"}]` |  |  |  |  |  |  |  |
| File | entità |  | Database | Database | The record of an uploaded file: its id and its path or object key. | src/files/domain/file.ts, src/files/infrastructure/persistence/relational/entities/file.entity.ts, src/files/infrastructure/persistence/document/entities/file.schema.ts, store:postgres/file, store:mongodb/FileSchemaClass | `[{"at": "src/files/infrastructure/persistence/relational/entities/file.entity.ts:9", "has": "@Entity({ name: 'file' })"}]` |  |  |  |  |  |  |  |
| Role | entità |  | Database | Database | The role of a user, admin or user: a table in the relational variant, an id embedded in the user in the document variant. | src/roles/domain/role.ts, src/roles/roles.enum.ts, src/roles/dto, src/roles/infrastructure/persistence/relational/entities/role.entity.ts, src/roles/infrastructure/persistence/document/entities/role.schema.ts, store:postgres/role | `[{"at": "src/roles/infrastructure/persistence/relational/entities/role.entity.ts:5", "has": "name: 'role'"}]` |  |  |  |  |  |  |  |
| Status | entità |  | Database | Database | The status of a user, active or inactive: a table in the relational variant, an id embedded in the user in the document variant. | src/statuses/domain/status.ts, src/statuses/statuses.enum.ts, src/statuses/dto, src/statuses/infrastructure/persistence/relational/entities/status.entity.ts, src/statuses/infrastructure/persistence/document/entities/status.schema.ts, store:postgres/status | `[{"at": "src/statuses/infrastructure/persistence/relational/entities/status.entity.ts:6", "has": "name: 'status'"}]` |  |  |  |  |  |  |  |
| Migrations | altro |  | Database |  | The TypeORM migrations of the relational schema and the data source the TypeORM command line uses. | src/database/migrations, src/database/data-source.ts | `[{"at": "package.json:13", "has": "migration:run"}]` |  |  |  |  |  |  |  |
| Relational seed | altro |  | Database |  | The program that fills the relational database with the roles, the statuses, an administrator and a user. | src/database/seeds/relational | `[{"at": "package.json:33", "has": "./src/database/seeds/relational/run-seed.ts"}]` |  |  |  |  |  |  |  |
| Document seed | altro |  | Database |  | The program that fills the document database with an administrator and a user. | src/database/seeds/document | `[{"at": "package.json:34", "has": "./src/database/seeds/document/run-seed.ts"}]` |  |  |  |  |  |  |  |
| Code generators | altro |  | NestJS Boilerplate |  | The hygen templates that write a new resource, a new property or a new seed into src, for one persistence or for both. | .hygen, .hygen.js | `[{"at": "package.json:20", "has": "hygen generate relational-resource"}]` |  |  |  |  |  |  |  |
| Install scripts | altro |  | NestJS Boilerplate |  | The one-off prompt that removes from the template the persistence and the sign-in providers a new project does not want. | .install-scripts | `[{"at": "package.json:32", "has": "./.install-scripts/index.ts"}]` |  |  |  |  |  |  |  |
| End-to-end tests | altro |  | NestJS Boilerplate |  | The Jest specs that call the running API over HTTP, and the suites that run the code generators and check what they wrote. | test | `[{"at": "test/jest-e2e.json:5", "has": ".e2e-spec.ts$"}]` |  |  |  |  |  |  |  |
| Container stacks | altro |  | NestJS Boilerplate |  | The compose files, the images and the start scripts that run the API with its database and MailDev: one set per persistence, for development, for the tests and for the CI. | docker-compose.yaml, docker-compose.document.yaml, docker-compose.relational.test.yaml, docker-compose.document.test.yaml, docker-compose.generators-relational.test.yaml, docker-compose.relational.ci.yaml, docker-compose.document.ci.yaml, Dockerfile, document.Dockerfile, relational.test.Dockerfile, document.test.Dockerfile, relational.e2e.Dockerfile, document.e2e.Dockerfile, maildev.Dockerfile, startup.relational.dev.sh, startup.document.dev.sh, startup.relational.test.sh, startup.document.test.sh, startup.relational.ci.sh, startup.document.ci.sh, wait-for-it.sh | `[{"at": "docker-compose.yaml:36", "has": "dockerfile: Dockerfile"}]` |  |  |  |  |  |  |  |
| Frontend app | applicazione | unseen | NestJS Boilerplate |  | The web front end that calls the API and that the links of the e-mails open. |  | `[{"at": "README.md:22", "has": "extensive-react-boilerplate"}]` |  | another repository, github.com/brocoders/extensive-react-boilerplate (README.md:22); the API knows it only as FRONTEND_DOMAIN | README.md:22, src/mail/mail.service.ts:37, src/config/app.config.ts:63 |  |  |  |  |
| Postgres | database | external |  |  | The PostgreSQL server of the relational compose files. |  | `[{"at": "docker-compose.yaml:3", "has": "postgres:17.9-alpine"}]` |  |  | docker-compose.yaml:3, package.json:90, env-example-relational:11 | postgresql | provider | database server of the relational variant | TypeORM connection with the pg driver |
| MongoDB | database | external |  |  | The MongoDB server of the document compose files. |  | `[{"at": "docker-compose.document.yaml:11", "has": "mongo:8.2.6"}]` |  |  | docker-compose.document.yaml:11, package.json:80, env-example-document:11 | mongodb | provider | database server of the document variant | Mongoose connection |
| SMTP server | servizio o API | external |  | MailDev | The mail server that MAIL_HOST and MAIL_PORT name; in the compose files it is MailDev. |  | `[{"at": "src/mailer/mailer.service.ts:12", "has": "nodemailer.createTransport("}]` |  |  | src/mailer/mailer.service.ts:12, src/mail/config/mail.config.ts:54, env-example-relational:33 |  | provider | outgoing e-mail | mail protocol |
| MailDev | servizio o API | external |  |  | The MailDev container of every compose file, built from maildev.Dockerfile. |  | `[{"at": "maildev.Dockerfile:3", "has": "maildev@2.0.5"}]` |  |  | maildev.Dockerfile:3, docker-compose.yaml:13, test/user/auth.e2e-spec.ts:14 | maildev | provider | mail catcher of the development and test stacks | mail protocol on port 1025; its web inbox and HTTP interface on port 1080, read by the tests |
| Adminer | servizio o API | external |  |  | The Adminer container of docker-compose.yaml, on port 8080. |  | `[{"at": "docker-compose.yaml:22", "has": "image: adminer"}]` |  |  | docker-compose.yaml:21 | adminer | provider | database client of the relational development stack | a container beside the database; no code of the project calls it |
| Mongo Express | servizio o API | external |  |  | The Mongo Express container of docker-compose.document.yaml, on port 8081. |  | `[{"at": "docker-compose.document.yaml:22", "has": "image: mongo-express"}]` |  |  | docker-compose.document.yaml:21 | mongoexpress | provider | database client of the document development stack | a container beside the database; no code of the project calls it |
| AWS S3 | database | external |  |  | The S3 bucket that holds the uploaded images when FILE_DRIVER is s3 or s3-presigned. |  | `[{"at": "src/files/infrastructure/uploader/s3/files.module.ts:35", "has": "new S3Client("}]` |  |  | src/files/infrastructure/uploader/s3/files.module.ts:35, src/files/config/file.config.ts:44, package.json:59 | aws.s3 | provider | storage of the uploaded files | uploads through the AWS SDK and presigned addresses |
| Google OAuth | autenticazione | external |  |  | Google's identity service, which issues the ID token the client sends. |  | `[{"at": "src/auth-google/auth-google.service.ts:26", "has": "this.google.verifyIdToken("}]` |  |  | src/auth-google/auth-google.service.ts:7, package.json:77 | google.oauth | provider | identity provider of the Google sign-in | verification of the ID token with google-auth-library |
| Sign in with Apple | autenticazione | external |  |  | Apple's identity service, which issues the ID token the client sends. |  | `[{"at": "src/auth-apple/auth-apple.service.ts:19", "has": "appleSigninAuth.verifyIdToken("}]` |  |  | src/auth-apple/auth-apple.service.ts:6, package.json:72 | apple.signin | provider | identity provider of the Apple sign-in | verification of the ID token with apple-signin-auth |
| Facebook | servizio o API | external |  |  | Facebook's Graph API, asked to check the access token and to give the profile. |  | `[{"at": "src/auth-facebook/auth-facebook.service.ts:11", "has": "https://graph.facebook.com"}]` |  |  | src/auth-facebook/auth-facebook.service.ts:11 | facebook | provider | identity provider of the Facebook sign-in | HTTP calls to the Graph API, without an SDK |
| Github Actions | servizio o API | external |  |  | The runner of the two workflows: the end-to-end tests in containers and the tests of the code generators. |  | `[{"at": ".github/workflows/docker-e2e.yml:1", "has": "NestJS API CI"}]` |  |  | .github/workflows/docker-e2e.yml, .github/workflows/cli.yml | github.actions | provider | continuous integration | workflows started by a push or a pull request to main |
| Heroku | servizio o API | external |  |  | The platform of the demo the README links, which starts the processes the Procfile declares. |  | `[{"at": "README.md:20", "has": "herokuapp.com"}]` |  |  | README.md:20, Procfile | heroku | provider | hosting of the public demo | the web and release processes of the Procfile |
| Uploaded files folder | filesystem | external |  |  | The folder ./files of the working directory, where the local driver saves the uploaded images; it is not tracked. |  | `[{"at": "src/files/infrastructure/uploader/local/files.module.ts:51", "has": "destination: './files'"}]` |  |  | src/files/infrastructure/uploader/local/files.module.ts:51, .gitignore:38 |  |  |  |  |
| Browser | dispositivo | external |  |  | The browser that opens the Swagger page of the API. |  | `[{"at": "src/main.ts:70", "has": "SwaggerModule.setup('docs'"}]` |  |  | src/main.ts:70 |  |  |  |  |
| Guest | attore | external |  |  | A person not signed in: registers, signs in, confirms an e-mail, asks for a password reset. |  | `[{"at": "src/auth/auth.controller.ts:51", "has": "@Post('email/register')"}]` |  |  | src/auth/auth.controller.ts:51, src/auth/auth.controller.ts:42 |  |  |  |  |
| Signed-in user | attore | external |  |  | A person with a valid access token: reads and changes the own profile, uploads files, refreshes the token, signs out. |  | `[{"at": "src/auth/auth.controller.ts:95", "has": "AuthGuard('jwt')"}]` |  |  | src/auth/auth.controller.ts:95 |  |  |  |  |
| Administrator | attore | external |  |  | A signed-in user with the admin role: manages the users. |  | `[{"at": "src/users/users.controller.ts:40", "has": "@Roles(RoleEnum.admin)"}]` |  |  | src/users/users.controller.ts:40 |  |  |  |  |
| Developer | attore | external |  |  | Who builds a project on the template: runs migrations, seeds, generators and the install scripts, and reads the API docs. |  | `[{"at": "package.json:39", "has": "start:dev"}]` |  |  | package.json:13, package.json:20, package.json:32 |  |  |  |  |

## 4. Flows

### Registration with e-mail

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Guest, E-mail authentication, User, Mail, SMTP server, Frontend app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | E-mail authentication | POST /api/v1/auth/email/register |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | an inactive user is saved |
| event emitted | SMTP server | the activation e-mail is sent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Guest | E-mail authentication | e-mail, password, first and last name | chiama | src/auth/auth.controller.ts:51 | @Post('email/register') |
| 2 | User | E-mail authentication | user that already has that e-mail, if any: then the registration is refused | legge | src/users/users.service.ts:43 | this.usersRepository.findByEmail( |
| 3 | E-mail authentication | User | new inactive user with the hashed password | scrive | src/auth/auth.service.ts:201 | this.usersService.create({ |
| 4 | E-mail authentication | Mail | recipient and signed confirmation token | chiama | src/auth/auth.service.ts:226 | this.mailService.userSignUp({ |
| 5 | Mail | Frontend app | address of the confirmation page with the token | usa | src/mail/mail.service.ts:37 | '/confirm-email' |
| 6 | Mail | SMTP server | activation e-mail | trasferisce | src/mailer/mailer.service.ts:41 | this.transporter.sendMail( |

### E-mail confirmation

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Guest, E-mail authentication, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | E-mail authentication | POST /api/v1/auth/email/confirm |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | the user becomes active |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Guest | E-mail authentication | confirmation token of the e-mail | chiama | src/auth/auth.controller.ts:57 | @Post('email/confirm') |
| 2 | User | E-mail authentication | user of the token, still inactive | legge | src/auth/auth.service.ts:257 | this.usersService.findById(userId) |
| 3 | E-mail authentication | User | status active | scrive | src/auth/auth.service.ts:273 | this.usersService.update(user.id, user) |

### Sign-in with e-mail and password

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Guest, E-mail authentication, User, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | E-mail authentication | POST /api/v1/auth/email/login |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Session | a session is opened |
| value returned | E-mail authentication | access token, refresh token, expiry and the user |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Guest | E-mail authentication | e-mail and password | chiama | src/auth/auth.controller.ts:42 | @Post('email/login') |
| 2 | User | E-mail authentication | user with that e-mail and its password hash | legge | src/auth/auth.service.ts:43 | this.usersService.findByEmail(loginDto.email) |
| 3 | E-mail authentication | Session | new session with a random hash | scrive | src/auth/auth.service.ts:79 | this.sessionService.create({ |

### Sign-in with Google

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Guest, Google sign-in, Google OAuth, User, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Google sign-in | POST /api/v1/auth/google/login |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Session | a session is opened |
| state change | User | a new active user is saved, or the one found is updated |
| value returned | Google sign-in | access token, refresh token, expiry and the user |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Guest | Google sign-in | Google ID token | chiama | src/auth-google/auth-google.controller.ts:32 | @Post('login') |
| 2 | Google sign-in | Google OAuth | verification of the ID token for the client id | chiama | src/auth-google/auth-google.service.ts:26 | this.google.verifyIdToken( |
| 3 | User | Google sign-in | user with that e-mail | legge | src/auth/auth.service.ts:117 | this.usersService.findByEmail(socialEmail) |
| 4 | User | Google sign-in | user with that social id and provider | legge | src/auth/auth.service.ts:121 | this.usersService.findBySocialIdAndProvider({ |
| 5 | Google sign-in | User | existing user with that social id, with the e-mail of the provider where no user has it | scrive | src/auth/auth.service.ts:131 | this.usersService.update(user.id, user) |
| 6 | Google sign-in | User | provider and social id, on a still inactive user with that e-mail | scrive | src/auth/auth.service.ts:139 | this.usersService.update(user.id, user) |
| 7 | Google sign-in | User | new active user of the provider, when none is found | scrive | src/auth/auth.service.ts:149 | this.usersService.create({ |
| 8 | Google sign-in | Session | new session with a random hash | scrive | src/auth/auth.service.ts:176 | this.sessionService.create({ |

### Sign-in with Apple

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Guest, Apple sign-in, Sign in with Apple, User, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Apple sign-in | POST /api/v1/auth/apple/login |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Session | a session is opened |
| state change | User | a new active user is saved, or the one found is updated |
| value returned | Apple sign-in | access token, refresh token, expiry and the user |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Guest | Apple sign-in | Apple ID token, first and last name | chiama | src/auth-apple/auth-apple.controller.ts:32 | @Post('login') |
| 2 | Apple sign-in | Sign in with Apple | verification of the ID token for the app audience | chiama | src/auth-apple/auth-apple.service.ts:19 | appleSigninAuth.verifyIdToken( |
| 3 | User | Apple sign-in | user with that e-mail | legge | src/auth/auth.service.ts:117 | this.usersService.findByEmail(socialEmail) |
| 4 | User | Apple sign-in | user with that social id and provider | legge | src/auth/auth.service.ts:121 | this.usersService.findBySocialIdAndProvider({ |
| 5 | Apple sign-in | User | existing user with that social id, with the e-mail of the provider where no user has it | scrive | src/auth/auth.service.ts:131 | this.usersService.update(user.id, user) |
| 6 | Apple sign-in | User | provider and social id, on a still inactive user with that e-mail | scrive | src/auth/auth.service.ts:139 | this.usersService.update(user.id, user) |
| 7 | Apple sign-in | User | new active user of the provider, when none is found | scrive | src/auth/auth.service.ts:149 | this.usersService.create({ |
| 8 | Apple sign-in | Session | new session with a random hash | scrive | src/auth/auth.service.ts:176 | this.sessionService.create({ |

### Sign-in with Facebook

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Guest, Facebook sign-in, Facebook, User, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Facebook sign-in | POST /api/v1/auth/facebook/login |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Session | a session is opened |
| state change | User | a new active user is saved, or the one found is updated |
| value returned | Facebook sign-in | access token, refresh token, expiry and the user |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Guest | Facebook sign-in | Facebook access token | chiama | src/auth-facebook/auth-facebook.controller.ts:32 | @Post('login') |
| 2 | Facebook sign-in | Facebook | access token to check against the app (debug_token) | chiama | src/auth-facebook/auth-facebook.service.ts:114 | fetch(debugUrl.toString() |
| 3 | Facebook sign-in | Facebook | request of the profile: id, names and e-mail | chiama | src/auth-facebook/auth-facebook.service.ts:34 | fetch(profileUrl.toString() |
| 4 | User | Facebook sign-in | user with that e-mail | legge | src/auth/auth.service.ts:117 | this.usersService.findByEmail(socialEmail) |
| 5 | User | Facebook sign-in | user with that social id and provider | legge | src/auth/auth.service.ts:121 | this.usersService.findBySocialIdAndProvider({ |
| 6 | Facebook sign-in | User | existing user with that social id, with the e-mail of the provider where no user has it | scrive | src/auth/auth.service.ts:131 | this.usersService.update(user.id, user) |
| 7 | Facebook sign-in | User | provider and social id, on a still inactive user with that e-mail | scrive | src/auth/auth.service.ts:139 | this.usersService.update(user.id, user) |
| 8 | Facebook sign-in | User | new active user of the provider, when none is found | scrive | src/auth/auth.service.ts:149 | this.usersService.create({ |
| 9 | Facebook sign-in | Session | new session with a random hash | scrive | src/auth/auth.service.ts:176 | this.sessionService.create({ |

### Token refresh

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Signed-in user, Profile and session, Access control, Session, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Profile and session | POST /api/v1/auth/refresh |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Session | the hash of the session changes, so the old refresh token stops working |
| value returned | Profile and session | new access token, refresh token and expiry |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Profile and session | refresh token | chiama | src/auth/auth.controller.ts:113 | @Post('refresh') |
| 2 | Profile and session | Access control | refresh token to verify | usa | src/auth/auth.controller.ts:114 | AuthGuard('jwt-refresh') |
| 3 | Profile and session | Session | new hash, only where the old one matches | scrive | src/auth/auth.service.ts:531 | this.sessionService.updateByHash( |
| 4 | User | Profile and session | user of the session and its role | legge | src/auth/auth.service.ts:540 | this.usersService.findById(session.user.id) |

### Sign-out

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Signed-in user, Profile and session, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Profile and session | POST /api/v1/auth/logout |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Session | the session is removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Profile and session | access token | chiama | src/auth/auth.controller.ts:126 | @Post('logout') |
| 2 | Profile and session | Session | removal of the session of the token | scrive | src/auth/auth.service.ts:567 | this.sessionService.deleteById(data.sessionId) |

### Password reset request

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Guest, E-mail authentication, User, Mail, SMTP server, Frontend app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | E-mail authentication | POST /api/v1/auth/forgot/password |

**Effects**

| kind | node | what |
| --- | --- | --- |
| event emitted | SMTP server | the password reset e-mail is sent |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Guest | E-mail authentication | e-mail of the account | chiama | src/auth/auth.controller.ts:73 | @Post('forgot/password') |
| 2 | User | E-mail authentication | user with that e-mail | legge | src/auth/auth.service.ts:320 | this.usersService.findByEmail(email) |
| 3 | E-mail authentication | Mail | recipient, reset token and its expiry | chiama | src/auth/auth.service.ts:358 | this.mailService.forgotPassword({ |
| 4 | Mail | Frontend app | address of the password page with the token | usa | src/mail/mail.service.ts:89 | '/password-change' |
| 5 | Mail | SMTP server | password reset e-mail | trasferisce | src/mailer/mailer.service.ts:41 | this.transporter.sendMail( |

### Password change with the reset link

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Guest, E-mail authentication, User, Session |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | E-mail authentication | POST /api/v1/auth/reset/password |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | the password changes, so the link stops working |
| state change | Session | every session of the user is removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Guest | E-mail authentication | reset token and new password | chiama | src/auth/auth.controller.ts:81 | @Post('reset/password') |
| 2 | User | E-mail authentication | user of the token and its current password hash | legge | src/auth/auth.service.ts:384 | this.usersService.findById(userId) |
| 3 | E-mail authentication | Session | removal of every session of the user | scrive | src/auth/auth.service.ts:415 | this.sessionService.deleteByUserId({ |
| 4 | E-mail authentication | User | new password | scrive | src/auth/auth.service.ts:419 | this.usersService.update(user.id, user) |

### Access token verification

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | Profile and session, User administration, Local upload, S3 upload, S3 presigned upload, Access control |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Profile and session | GET, PATCH and DELETE /api/v1/auth/me, POST /api/v1/auth/logout |
| rotta | User administration | every route of /api/v1/users |
| rotta | Local upload | POST /api/v1/files/upload, when FILE_DRIVER is local |
| rotta | S3 upload | POST /api/v1/files/upload, when FILE_DRIVER is s3 |
| rotta | S3 presigned upload | POST /api/v1/files/upload, when FILE_DRIVER is s3-presigned |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value returned | Access control | the payload of the token (user id, role, session id) on the request, or a refusal; the roles guard also refuses a caller whose role is not the one required |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Profile and session | Access control | bearer access token | usa | src/auth/auth.controller.ts:95 | @UseGuards(AuthGuard('jwt')) |
| 2 | User administration | Access control | bearer access token and the admin role required | usa | src/users/users.controller.ts:41 | @UseGuards(AuthGuard('jwt'), RolesGuard) |
| 3 | Local upload | Access control | bearer access token | usa | src/files/infrastructure/uploader/local/files.controller.ts:37 | @UseGuards(AuthGuard('jwt')) |
| 4 | S3 upload | Access control | bearer access token | usa | src/files/infrastructure/uploader/s3/files.controller.ts:32 | @UseGuards(AuthGuard('jwt')) |
| 5 | S3 presigned upload | Access control | bearer access token | usa | src/files/infrastructure/uploader/s3-presigned/files.controller.ts:20 | @UseGuards(AuthGuard('jwt')) |

### Profile view

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Signed-in user, Profile and session, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Profile and session | GET /api/v1/auth/me |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value returned | Profile and session | the own user, serialized with the group me |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Profile and session | access token | chiama | src/auth/auth.controller.ts:94 | @Get('me') |
| 2 | User | Profile and session | user of the token | legge | src/auth/auth.service.ts:423 | this.usersService.findById(userJwtPayload.id) |

### Profile update

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Signed-in user, Profile and session, User, Session, File, Mail, SMTP server, Frontend app |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Profile and session | PATCH /api/v1/auth/me |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | the profile changes; the e-mail waits for its confirmation |
| state change | Session | the other sessions are removed, when the password changes |
| event emitted | SMTP server | the confirmation e-mail goes to the new address |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Profile and session | names, photo, new e-mail, new and old password | chiama | src/auth/auth.controller.ts:141 | @Patch('me') |
| 2 | User | Profile and session | current user and its password hash | legge | src/auth/auth.service.ts:430 | this.usersService.findById(userJwtPayload.id) |
| 3 | Profile and session | Session | removal of the other sessions, when the password changes | scrive | src/auth/auth.service.ts:473 | this.sessionService.deleteByUserIdWithExclude({ |
| 4 | User | Profile and session | user with the new e-mail, if any: another user's e-mail is refused | legge | src/auth/auth.service.ts:481 | this.usersService.findByEmail(userDto.email) |
| 5 | Profile and session | Mail | new e-mail and signed confirmation token, when the e-mail changes | chiama | src/auth/auth.service.ts:507 | this.mailService.confirmNewEmail({ |
| 6 | Mail | Frontend app | address of the page that confirms the new e-mail | usa | src/mail/mail.service.ts:141 | '/confirm-new-email' |
| 7 | Mail | SMTP server | e-mail that confirms the new address | trasferisce | src/mailer/mailer.service.ts:41 | this.transporter.sendMail( |
| 8 | File | Profile and session | file of the new photo | legge | src/users/users.service.ts:214 | this.filesService.findById( |
| 9 | Profile and session | User | changed fields, without the e-mail | scrive | src/auth/auth.service.ts:518 | this.usersService.update(userJwtPayload.id, userDto) |

### New e-mail confirmation

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Guest, Profile and session, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Profile and session | POST /api/v1/auth/email/confirm/new |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | the e-mail of the user changes |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Guest | Profile and session | confirmation token that carries the new e-mail | chiama | src/auth/auth.controller.ts:65 | @Post('email/confirm/new') |
| 2 | User | Profile and session | user of the token | legge | src/auth/auth.service.ts:302 | this.usersService.findById(userId) |
| 3 | Profile and session | User | new e-mail and status active | scrive | src/auth/auth.service.ts:316 | this.usersService.update(user.id, user) |

### Account deletion

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Signed-in user, Profile and session, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Profile and session | DELETE /api/v1/auth/me |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | the user is removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Profile and session | access token | chiama | src/auth/auth.controller.ts:155 | @Delete('me') |
| 2 | Profile and session | User | removal of the own user (soft delete in the relational variant) | scrive | src/auth/auth.service.ts:563 | this.usersService.remove(userJwtPayload.id) |

### File upload to the local folder

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Signed-in user, Local upload, Uploaded files folder, File |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Local upload | POST /api/v1/files/upload, when FILE_DRIVER is local |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Uploaded files folder | the image is on disk |
| state change | File | the file is recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Local upload | image as multipart form data | chiama | src/files/infrastructure/uploader/local/files.controller.ts:38 | @Post('upload') |
| 2 | Local upload | Uploaded files folder | image under a random name | scrive | src/files/infrastructure/uploader/local/files.module.ts:51 | destination: './files' |
| 3 | Local upload | File | path of the saved file under the API prefix | scrive | src/files/infrastructure/uploader/local/files.service.ts:30 | this.fileRepository.create({ |

### Download of an uploaded file

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Guest, Local upload, Uploaded files folder |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Local upload | GET /api/v1/files/:path, when FILE_DRIVER is local |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value returned | Local upload | the file, without a token |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Guest | Local upload | name of the file | chiama | src/files/infrastructure/uploader/local/files.controller.ts:58 | @Get(':path') |
| 2 | Uploaded files folder | Local upload | content of the file | legge | src/files/infrastructure/uploader/local/files.controller.ts:61 | response.sendFile(path, { root: './files' }) |

### File upload to S3

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Signed-in user, S3 upload, AWS S3, File |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | S3 upload | POST /api/v1/files/upload, when FILE_DRIVER is s3 |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | AWS S3 | the image is in the bucket |
| state change | File | the file is recorded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | S3 upload | image as multipart form data | chiama | src/files/infrastructure/uploader/s3/files.controller.ts:33 | @Post('upload') |
| 2 | S3 upload | AWS S3 | image under a random key, in the default bucket | trasferisce | src/files/infrastructure/uploader/s3/files.module.ts:63 | storage: multerS3({ |
| 3 | S3 upload | File | object key | scrive | src/files/infrastructure/uploader/s3/files.service.ts:24 | this.fileRepository.create({ |

### Presigned upload to S3

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Signed-in user, S3 presigned upload, AWS S3, File |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | S3 presigned upload | POST /api/v1/files/upload, when FILE_DRIVER is s3-presigned |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value returned | S3 presigned upload | the record of the file and the address the client uploads to |
| state change | File | the file is recorded before the client uploads it |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | S3 presigned upload | name and size of the file | chiama | src/files/infrastructure/uploader/s3-presigned/files.controller.ts:21 | @Post('upload') |
| 2 | S3 presigned upload | AWS S3 | signed address of a PUT for the random key, valid one hour | usa | src/files/infrastructure/uploader/s3-presigned/files.service.ts:84 | getSignedUrl(this.s3, command |
| 3 | S3 presigned upload | File | object key | scrive | src/files/infrastructure/uploader/s3-presigned/files.service.ts:85 | this.fileRepository.create({ |

### Signed address of a stored file

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | tecnico |
| nodes | File storage, AWS S3 |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | File storage | every response that serializes a file (the profile, the users, an upload), when FILE_DRIVER is s3 or s3-presigned |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value returned | File storage | the path of the file as a signed address; with the local driver, as BACKEND_DOMAIN plus the path |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | File storage | AWS S3 | signed address of a GET for the object key, valid one hour | usa | src/files/domain/file.ts:46 | getSignedUrl(s3, command |

### User creation by an administrator

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, User administration, File, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | User administration | POST /api/v1/users |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | a user is saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | User administration | e-mail, password, names, photo, role and status | chiama | src/users/users.controller.ts:56 | @Post() |
| 2 | User | User administration | user that already has that e-mail, if any: then the creation is refused | legge | src/users/users.service.ts:43 | this.usersRepository.findByEmail( |
| 3 | File | User administration | file of the photo | legge | src/users/users.service.ts:60 | this.filesService.findById( |
| 4 | User administration | User | new user with the hashed password | scrive | src/users/users.service.ts:116 | this.usersRepository.create({ |

### User list for administrators

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, User administration, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | User administration | GET /api/v1/users |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value returned | User administration | one page of users, serialized with the group admin, and whether a next page exists |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | User administration | page, limit, role filter and sort | chiama | src/users/users.controller.ts:68 | @Get() |
| 2 | User | User administration | one page of users | legge | src/users/users.service.ts:140 | this.usersRepository.findManyWithPagination({ |

### User view by an administrator

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, User administration, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | User administration | GET /api/v1/users/:id |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value returned | User administration | the user, serialized with the group admin, or nothing |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | User administration | id of one user | chiama | src/users/users.controller.ts:98 | @Get(':id') |
| 2 | User | User administration | the user with that id | legge | src/users/users.service.ts:148 | this.usersRepository.findById(id) |

### User update by an administrator

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, User administration, File, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | User administration | PATCH /api/v1/users/:id |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | the user changes |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | User administration | id of the user and the fields to change | chiama | src/users/users.controller.ts:115 | @Patch(':id') |
| 2 | User | User administration | user with the new e-mail, if any: another user's e-mail is refused | legge | src/users/users.service.ts:193 | this.usersRepository.findByEmail( |
| 3 | File | User administration | file of the photo | legge | src/users/users.service.ts:214 | this.filesService.findById( |
| 4 | User administration | User | changed fields, with any changed password hashed | scrive | src/users/users.service.ts:270 | this.usersRepository.update(id, { |

### User removal by an administrator

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, User administration, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | User administration | DELETE /api/v1/users/:id |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | the user is removed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | User administration | id of the user | chiama | src/users/users.controller.ts:129 | @Delete(':id') |
| 2 | User administration | User | removal of the user (soft delete in the relational variant) | scrive | src/users/users.service.ts:286 | this.usersRepository.remove(id) |

### Copy of the photo in the user document

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | dati |
| nodes | User administration, File, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | User administration | POST /api/v1/users with a photo, in the document variant |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | the user document holds its own copy of the file record |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | File | User administration | file of the photo | legge | src/users/users.service.ts:60 | this.filesService.findById( |
| 2 | User administration | User | user with its photo | scrive | src/users/users.service.ts:116 | this.usersRepository.create({ |
| 3 | File | User | id and path of the file, embedded in the user document (the relational variant keeps a foreign key) | stessa informazione | src/users/infrastructure/persistence/document/mappers/user.mapper.ts:56 | photo.path = domainEntity.photo.path |

### E-mail delivery

| field | value |
| --- | --- |
| area | comunicazioni |
| types | tecnico |
| nodes | E-mail authentication, Profile and session, Mail, Translations, Mail templates, SMTP server |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | E-mail authentication | POST /api/v1/auth/email/register |
| rotta | E-mail authentication | POST /api/v1/auth/forgot/password |
| rotta | Profile and session | PATCH /api/v1/auth/me with a new e-mail |

**Effects**

| kind | node | what |
| --- | --- | --- |
| event emitted | SMTP server | the e-mail is handed to the mail server |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | E-mail authentication | Mail | recipient and confirmation token | chiama | src/auth/auth.service.ts:226 | this.mailService.userSignUp({ |
| 2 | E-mail authentication | Mail | recipient, reset token and its expiry | chiama | src/auth/auth.service.ts:358 | this.mailService.forgotPassword({ |
| 3 | Profile and session | Mail | new e-mail and confirmation token | chiama | src/auth/auth.service.ts:507 | this.mailService.confirmNewEmail({ |
| 4 | Translations | Mail | title and texts of the e-mail in the language of the request | legge | src/mail/mail.service.ts:27 | i18n.t('common.confirmEmail') |
| 5 | Mail templates | Mail | Handlebars template of the e-mail | legge | src/mailer/mailer.service.ts:35 | fs.readFile(templatePath |
| 6 | Mail | SMTP server | e-mail with subject, text and rendered HTML, from the default sender | trasferisce | src/mailer/mailer.service.ts:41 | this.transporter.sendMail( |

### Application info

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Guest, Home |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Home | GET / |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value returned | Home | the name of the application, from APP_NAME |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Guest | Home | request of the root address | chiama | src/home/home.controller.ts:11 | @Get() |

### API documentation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Developer, API docs, API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | API docs | GET /docs |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value returned | API docs | the page that lists and tries the routes |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | API docs | request of the Swagger page | usa | src/main.ts:70 | SwaggerModule.setup('docs' |
| 2 | API | API docs | OpenAPI document of every controller, with bearer authentication and the language header | legge | src/main.ts:69 | SwaggerModule.createDocument(app, options) |

### Database selection at start

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | API, Database, Postgres, MongoDB |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | API | the modules load, when the API starts (each seed imports one persistence, without the choice) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Database | the repositories of one persistence are bound for the life of the process |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | API | Database | DATABASE_TYPE: mongodb loads the Mongoose modules, anything else the TypeORM ones | usa | src/app.module.ts:32 | databaseConfig() as DatabaseConfig |
| 2 | Database | Postgres | connection options: type, address or host and port, user, database name, pool size and TLS | chiama | src/database/typeorm-config.service.ts:14 | this.configService.get('database.host' |
| 3 | Database | MongoDB | connection options: address, database name and user | chiama | src/database/mongoose-config.service.ts:16 | uri: this.configService.get('database.url' |

### Migration of the relational schema

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Migrations, Postgres |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Migrations | npm run migration:run |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Postgres | the schema is at the last migration |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Migrations | command npm run migration:run | attiva | package.json:13 | migration:run |
| 2 | Migrations | Postgres | tables role, status, file, user and session, with their indexes and foreign keys | scrive | src/database/migrations/1715028537217-CreateUser.ts:8 | CREATE TABLE "role" |

### Migration generation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Migrations, Database, Postgres |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Migrations | npm run migration:generate -- src/database/migrations/Name |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Migrations | a migration file with the differences is written |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Migrations | command npm run migration:generate with the path of the new migration | attiva | package.json:10 | migration:generate |
| 2 | Database | Migrations | TypeORM entities | legge | src/database/data-source.ts:18 | entities: [__dirname |
| 3 | Postgres | Migrations | connection to the schema that the entities are compared with | legge | src/database/data-source.ts:4 | new DataSource({ |

### Seeding of the relational database

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Relational seed, Role, Status, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Relational seed | npm run seed:run:relational |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Role | the two roles exist |
| state change | Status | the two statuses exist |
| state change | User | the administrator and the user of the tests exist |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Relational seed | command npm run seed:run:relational | attiva | package.json:33 | seed:run:relational |
| 2 | Relational seed | Role | roles User and Admin, where missing | scrive | src/database/seeds/relational/role/role-seed.service.ts:22 | this.repository.save( |
| 3 | Relational seed | Status | statuses Active and Inactive, where the table is empty | scrive | src/database/seeds/relational/status/status-seed.service.ts:18 | this.repository.save([ |
| 4 | Relational seed | User | an administrator and a user, where no user has that role | scrive | src/database/seeds/relational/user/user-seed.service.ts:30 | this.repository.save( |

### Seeding of the document database

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Document seed, User |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Document seed | npm run seed:run:document |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | User | the administrator and the user of the tests exist |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Document seed | command npm run seed:run:document | attiva | package.json:34 | seed:run:document |
| 2 | Document seed | User | an administrator and a user, where their e-mails are missing | scrive | src/database/seeds/document/user/user-seed.service.ts:37 | await data.save() |

### Seeded accounts of the tests

| field | value |
| --- | --- |
| area | esercizio |
| types | dati |
| nodes | Relational seed, Document seed, End-to-end tests |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Relational seed | npm run seed:run:relational or npm run seed:run:document, before the tests |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value returned | End-to-end tests | the specs sign in with the accounts the seed wrote |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Relational seed | End-to-end tests | e-mail and password of the seeded administrator and user | stessa informazione | test/utils/constants.ts:4 | ADMIN_EMAIL |
| 2 | Document seed | End-to-end tests | e-mail and password of the seeded administrator and user | stessa informazione | test/utils/constants.ts:2 | TESTER_EMAIL |
| 3 | Relational seed | Document seed | the two seeded accounts, written once per persistence | stessa informazione | src/database/seeds/document/user/user-seed.service.ts:18 | email: 'admin@example.com' |

### End-to-end tests in CI

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, Container stacks, API, Migrations, Relational seed, Document seed, End-to-end tests, E-mail authentication, Profile and session, User administration, MailDev |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push or pull request to main (workflow NestJS API CI) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value returned | Github Actions | the result of the job; on a failure the log of the API is uploaded as an artifact |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | Container stacks | relational CI stack, built and started; the exit code is the one of the api container | attiva | .github/workflows/docker-e2e.yml:19 | docker-compose.relational.ci.yaml |
| 2 | Github Actions | Container stacks | document CI stack, built and started; the exit code is the one of the api container | attiva | .github/workflows/docker-e2e.yml:29 | docker-compose.document.ci.yaml |
| 3 | Container stacks | Migrations | start script of the relational container: migrations first | attiva | startup.relational.ci.sh:5 | npm run migration:run |
| 4 | Container stacks | Relational seed | start script of the relational container: seed | attiva | startup.relational.ci.sh:6 | npm run seed:run:relational |
| 5 | Container stacks | Document seed | start script of the document container: seed | attiva | startup.document.ci.sh:5 | npm run seed:run:document |
| 6 | Container stacks | API | start script of the relational container: the built API in the background | attiva | startup.relational.ci.sh:7 | npm run start:prod |
| 7 | Container stacks | API | start script of the document container: the built API in the background | attiva | startup.document.ci.sh:6 | npm run start:prod |
| 8 | Container stacks | End-to-end tests | start script of the relational container: lint, then the specs one at a time | attiva | startup.relational.ci.sh:11 | npm run test:e2e -- --runInBand |
| 9 | Container stacks | End-to-end tests | start script of the document container: lint, then the specs one at a time | attiva | startup.document.ci.sh:10 | npm run test:e2e -- --runInBand |
| 10 | End-to-end tests | E-mail authentication | registration, sign-in, confirmation and password reset requests | chiama | test/user/auth.e2e-spec.ts:23 | .post('/api/v1/auth/email/register') |
| 11 | End-to-end tests | Profile and session | profile, refresh, update, new e-mail confirmation and deletion requests | chiama | test/user/auth.e2e-spec.ts:199 | .get('/api/v1/auth/me') |
| 12 | End-to-end tests | User administration | user creation, update and list requests as the administrator | chiama | test/admin/users.e2e-spec.ts:83 | .post(`/api/v1/users`) |
| 13 | MailDev | End-to-end tests | received e-mails, to take the token out of the link | legge | test/user/auth.e2e-spec.ts:63 | .get('/email') |

### Generator tests in CI

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Github Actions, End-to-end tests, Code generators, Container stacks, API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push or pull request to main (workflow CLI tests) |

**Effects**

| kind | node | what |
| --- | --- | --- |
| value returned | Github Actions | the result of the four jobs; the generated code is removed at the end of each script |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Github Actions | End-to-end tests | static suite of the generators, once per persistence | attiva | .github/workflows/cli.yml:19 | npm run test:generators:relational |
| 2 | Github Actions | End-to-end tests | CRUD suite of the generated resources in containers, once per persistence | attiva | .github/workflows/cli.yml:45 | npm run test:e2e:generators:relational:docker |
| 3 | End-to-end tests | Code generators | generator commands for the resources Tag, Comment and Article and their properties | attiva | test/generators/_matrix.sh:13 | npm run "$GEN_RES" -- --name Tag |
| 4 | Code generators | API | generated resource folders and the root module patched with their imports | scrive | .hygen/generate/relational-resource/app-module.ejs.t:3 | to: src/app.module.ts |
| 5 | End-to-end tests | Container stacks | relational test stack with the generated source, for the CRUD suite | attiva | test/generators/run-crud-relational.sh:49 | up -d --build |
| 6 | End-to-end tests | Container stacks | document test stack with the generated source, for the CRUD suite | attiva | test/generators/run-crud-document.sh:42 | up -d --build |
| 7 | Container stacks | API | start script of the generator stack: the API with the generated source | attiva | test/generators/startup.relational.test.sh:14 | npm run start:dev |
| 8 | End-to-end tests | API | requests to the routes of the generated resources | chiama | test/generators/generators-relational.e2e-spec.ts:33 | .post('/api/v1/articles') |

### Resource generation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Code generators, API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Code generators | npm run generate:resource:relational, generate:resource:document or generate:resource:all-db |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | API | the source tree has the new resource, imported by the root module |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Code generators | name of the resource | attiva | package.json:20 | hygen generate relational-resource |
| 2 | Code generators | API | controller, service, module, DTOs, domain and persistence files of the resource under src | scrive | .hygen/generate/relational-resource/controller.ejs.t:2 | to: src/<%= |

### Property addition to a resource

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Code generators, API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Code generators | npm run add:property:to-relational, add:property:to-document or add:property:to-all-db |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | API | the files of the resource have the new property |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Code generators | resource and property, with its kind, type and reference type | attiva | package.json:30 | hygen property add-to-relational |
| 2 | Code generators | API | property in the domain, the DTOs, the entity or schema, the mapper and the service of the resource | scrive | .hygen/property/add-to-relational/domain/domain.ejs.t:3 | to: src/<%= |

### Seed creation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Code generators, Relational seed, Document seed |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Code generators | npm run seed:create:relational or seed:create:document |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Relational seed | the relational seed runs the new one too |
| state change | Document seed | the document seed runs the new one too |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Code generators | name of the entity of a relational seed | attiva | package.json:16 | hygen seeds create-relational |
| 2 | Developer | Code generators | name of the entity of a document seed | attiva | package.json:18 | hygen seeds create-document |
| 3 | Code generators | Relational seed | seed module and service, and their call in run-seed.ts | scrive | .hygen/seeds/create-relational/run-seed-service.ejs.t:3 | to: src/database/seeds/relational/run-seed.ts |
| 4 | Code generators | Document seed | seed module and service, and their call in run-seed.ts | scrive | .hygen/seeds/create-document/run-seed-service.ejs.t:3 | to: src/database/seeds/document/run-seed.ts |

### Start of the relational stack

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Container stacks, Postgres, MailDev, Adminer, Migrations, Relational seed, API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Container stacks | docker compose up -d |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | API | the API listens on APP_PORT, on a migrated and seeded PostgreSQL |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Container stacks | start of the services of docker-compose.yaml | attiva | docs/installing-and-running.md:162 | docker compose up -d |
| 2 | Container stacks | Postgres | database container with its user, password and database name | attiva | docker-compose.yaml:3 | postgres:17.9-alpine |
| 3 | Container stacks | MailDev | mail catcher container | attiva | docker-compose.yaml:16 | maildev.Dockerfile |
| 4 | Container stacks | Adminer | database client container | attiva | docker-compose.yaml:22 | image: adminer |
| 5 | Container stacks | Migrations | start script of the API container, once the database answers: migrations | attiva | startup.relational.dev.sh:5 | npm run migration:run |
| 6 | Container stacks | Relational seed | start script of the API container: seed | attiva | startup.relational.dev.sh:6 | npm run seed:run:relational |
| 7 | Container stacks | API | start script of the API container: the built API | attiva | startup.relational.dev.sh:7 | npm run start:prod |

### Start of the document stack

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Container stacks, MongoDB, MailDev, Mongo Express, Document seed, API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Container stacks | docker compose -f docker-compose.document.yaml up -d |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | API | the API listens on APP_PORT, on a seeded MongoDB |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Container stacks | start of the services of docker-compose.document.yaml | attiva | docs/installing-and-running.md:195 | docker compose -f docker-compose.document.yaml up -d |
| 2 | Container stacks | MongoDB | database container with its user and password | attiva | docker-compose.document.yaml:11 | mongo:8.2.6 |
| 3 | Container stacks | MailDev | mail catcher container | attiva | docker-compose.document.yaml:5 | maildev.Dockerfile |
| 4 | Container stacks | Mongo Express | database client container | attiva | docker-compose.document.yaml:22 | image: mongo-express |
| 5 | Mongo Express | MongoDB | address of the database with its user | usa | docker-compose.document.yaml:29 | ME_CONFIG_MONGODB_URL |
| 6 | Container stacks | Document seed | start script of the API container, once the database answers: seed | attiva | startup.document.dev.sh:6 | npm run seed:run:document |
| 7 | Container stacks | API | start script of the API container: the built API | attiva | startup.document.dev.sh:7 | npm run start:prod |

### Project configuration

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Install scripts, Database, Container stacks, Code generators, Facebook sign-in, Google sign-in, Apple sign-in |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Install scripts | npm run app:config, once, on a new project |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Install scripts | the source tree keeps only what was chosen, and the install scripts remove themselves |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Install scripts | answers: which database, which sign-in providers | attiva | package.json:32 | app:config |
| 2 | Install scripts | Database | removal of the persistence that was not chosen | scrive | .install-scripts/index.ts:62 | removePostgreSql() |
| 3 | Install scripts | Container stacks | removal of the compose files, images and start scripts of the persistence that was not chosen | scrive | .install-scripts/scripts/remove-postgresql.ts:54 | docker-compose.yaml |
| 4 | Install scripts | Code generators | removal of the generators that do not fit the chosen databases | scrive | .install-scripts/index.ts:55 | removeRelationalResourceGeneration() |
| 5 | Install scripts | Facebook sign-in | removal of the module, where not wanted | scrive | .install-scripts/index.ts:78 | removeFacebookAuth() |
| 6 | Install scripts | Google sign-in | removal of the module, where not wanted | scrive | .install-scripts/index.ts:82 | removeGoogleAuth() |
| 7 | Install scripts | Apple sign-in | removal of the module, where not wanted | scrive | .install-scripts/index.ts:86 | removeAppleAuth() |

### Release phase on the hosting platform

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Heroku, Migrations, Relational seed, API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Heroku | the release and web processes of the Procfile |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | API | the API runs on a migrated and seeded relational database |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Heroku | Migrations | release process: an empty .env, then the migrations | attiva | Procfile:2 | npm run migration:run |
| 2 | Heroku | Relational seed | release process: the seed after the migrations | attiva | Procfile:2 | npm run seed:run:relational |
| 3 | Heroku | API | web process: the built API | attiva | Procfile:1 | web: npm run start:prod |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | no |
| comunicazioni | yes |
| amministrazione | yes |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| npm-package | . | package.json |

## 6. Modules

| name | root | tool | manifest | lockfile | languages | toolchains | technologies | start | build | test | lint |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| nestjs-boilerplate | . | npm | package.json | package-lock.json | typescript, javascript, shell, markup | `[{"tool": "node", "version": ">=16.0.0", "declared_in": "package.json:159"}, {"tool": "npm", "version": ">=8.0.0", "declared_in": "package.json:160"}, {"tool": "node", "version": "24.14.1", "declared_in": ".nvmrc"}, {"tool": "node", "version": "24.14.1", "declared_in": "Dockerfile:1"}, {"tool": "node", "version": "24", "declared_in": ".github/workflows/cli.yml:15"}, {"tool": "typescript", "version": "5.9.3", "declared_in": "package.json:139"}]` | nodejs, npm, nestjs, express, typeorm, pg, postgresql, mongoose, mongoose-autopopulate, mongodb, class-validator, class-transformer, passport, passport-jwt, passport-anonymous, @nestjs/jwt, @nestjs/swagger, @nestjs/config, bcryptjs, dotenv, jest, typescript, ts-node, swc, eslint, prettier, docker, docker-compose, github-actions, maildev, nodemailer, handlebars, nestjs-i18n, multer, multer-s3, @aws-sdk/client-s3, @aws-sdk/s3-request-presigner, google-auth-library, apple-signin-auth, swagger-ui-express, helmet, rxjs, supertest, ts-jest, env-cmd, hygen, prompts, husky, commitlint, release-it, renovate, bash | `{"command": "nest start --watch", "declared_in": "package.json:39", "port": 3001}` | `{"command": "nest build", "declared_in": "package.json:36"}` | `{"command": "env-cmd -- jest --config ./test/jest-e2e.json", "declared_in": "package.json:48"}` | `{"command": "eslint \"{src,apps,libs,test}/**/*.ts\"", "declared_in": "package.json:43"}` |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry | used_by | url |
| --- | --- | --- | --- | --- | --- |
|  | database | docker-compose.yaml:3, docker-compose.relational.test.yaml:3, docker-compose.relational.ci.yaml:3, docker-compose.generators-relational.test.yaml:14, package.json:90, env-example-relational:11 | postgresql | src/database/typeorm-config.service.ts::TypeOrmConfigService, src/database/data-source.ts::AppDataSource |  |
|  | database | docker-compose.document.yaml:11, docker-compose.document.test.yaml:3, docker-compose.document.ci.yaml:3, package.json:80, env-example-document:11 | mongodb | src/database/mongoose-config.service.ts::MongooseConfigService |  |
|  | servizio o API | maildev.Dockerfile:3, docker-compose.yaml:13, docker-compose.document.yaml:2, docker-compose.relational.test.yaml:11, docker-compose.document.test.yaml:11, docker-compose.generators-relational.test.yaml:22, docker-compose.relational.ci.yaml:11, docker-compose.document.ci.yaml:11 | maildev | test/user/auth.e2e-spec.ts:62, test/user/auth.e2e-spec.ts:84, test/user/auth.e2e-spec.ts:145, test/user/auth.e2e-spec.ts:341 |  |
| SMTP server | servizio o API | src/mail/config/mail.config.ts:54, env-example-relational:33, env-example-document:25 |  | src/mailer/mailer.service.ts::MailerService |  |
|  | servizio o API | docker-compose.yaml:21 | adminer |  |  |
|  | servizio o API | docker-compose.document.yaml:21 | mongoexpress |  |  |
|  | database | package.json:59, package.json:60, package.json:84, src/files/config/file.config.ts:44 | aws.s3 | src/files/infrastructure/uploader/s3/files.module.ts::FilesS3Module, src/files/infrastructure/uploader/s3-presigned/files.module.ts::FilesS3PresignedModule, src/files/infrastructure/uploader/s3-presigned/files.service.ts::FilesS3PresignedService, src/files/domain/file.ts::FileType |  |
|  | autenticazione | package.json:77 | google.oauth | src/auth-google/auth-google.service.ts::AuthGoogleService |  |
|  | autenticazione | package.json:72 | apple.signin | src/auth-apple/auth-apple.service.ts::AuthAppleService |  |
|  | servizio o API | src/auth-facebook/auth-facebook.service.ts:11 | facebook | src/auth-facebook/auth-facebook.service.ts::AuthFacebookService | https://graph.facebook.com |
|  | servizio o API | .github/workflows/docker-e2e.yml, .github/workflows/cli.yml | github.actions |  |  |
|  | servizio o API | Procfile, README.md:20 | heroku |  |  |

## 9. Entry points

### route

| module | method | path | handler | at | literal | middleware | when |
| --- | --- | --- | --- | --- | --- | --- | --- |
| nestjs-boilerplate | GET | / | src/home/home.controller.ts::HomeController.appInfo | src/home/home.controller.ts:11 | @Get() |  |  |
| nestjs-boilerplate | POST | /api/v1/auth/email/login | src/auth/auth.controller.ts::AuthController.login | src/auth/auth.controller.ts:42 | 'email/login' |  |  |
| nestjs-boilerplate | POST | /api/v1/auth/email/register | src/auth/auth.controller.ts::AuthController.register | src/auth/auth.controller.ts:51 | 'email/register' |  |  |
| nestjs-boilerplate | POST | /api/v1/auth/email/confirm | src/auth/auth.controller.ts::AuthController.confirmEmail | src/auth/auth.controller.ts:57 | 'email/confirm' |  |  |
| nestjs-boilerplate | POST | /api/v1/auth/email/confirm/new | src/auth/auth.controller.ts::AuthController.confirmNewEmail | src/auth/auth.controller.ts:65 | 'email/confirm/new' |  |  |
| nestjs-boilerplate | POST | /api/v1/auth/forgot/password | src/auth/auth.controller.ts::AuthController.forgotPassword | src/auth/auth.controller.ts:73 | 'forgot/password' |  |  |
| nestjs-boilerplate | POST | /api/v1/auth/reset/password | src/auth/auth.controller.ts::AuthController.resetPassword | src/auth/auth.controller.ts:81 | 'reset/password' |  |  |
| nestjs-boilerplate | GET | /api/v1/auth/me | src/auth/auth.controller.ts::AuthController.me | src/auth/auth.controller.ts:94 | @Get('me') | src/auth/strategies/jwt.strategy.ts::JwtStrategy |  |
| nestjs-boilerplate | POST | /api/v1/auth/refresh | src/auth/auth.controller.ts::AuthController.refresh | src/auth/auth.controller.ts:113 | 'refresh' | src/auth/strategies/jwt-refresh.strategy.ts::JwtRefreshStrategy |  |
| nestjs-boilerplate | POST | /api/v1/auth/logout | src/auth/auth.controller.ts::AuthController.logout | src/auth/auth.controller.ts:126 | 'logout' | src/auth/strategies/jwt.strategy.ts::JwtStrategy |  |
| nestjs-boilerplate | PATCH | /api/v1/auth/me | src/auth/auth.controller.ts::AuthController.update | src/auth/auth.controller.ts:141 | @Patch('me') | src/auth/strategies/jwt.strategy.ts::JwtStrategy |  |
| nestjs-boilerplate | DELETE | /api/v1/auth/me | src/auth/auth.controller.ts::AuthController.delete | src/auth/auth.controller.ts:155 | @Delete('me') | src/auth/strategies/jwt.strategy.ts::JwtStrategy |  |
| nestjs-boilerplate | POST | /api/v1/auth/google/login | src/auth-google/auth-google.controller.ts::AuthGoogleController.login | src/auth-google/auth-google.controller.ts:32 | @Post('login') |  |  |
| nestjs-boilerplate | POST | /api/v1/auth/apple/login | src/auth-apple/auth-apple.controller.ts::AuthAppleController.login | src/auth-apple/auth-apple.controller.ts:32 | @Post('login') |  |  |
| nestjs-boilerplate | POST | /api/v1/auth/facebook/login | src/auth-facebook/auth-facebook.controller.ts::AuthFacebookController.login | src/auth-facebook/auth-facebook.controller.ts:32 | @Post('login') |  |  |
| nestjs-boilerplate | POST | /api/v1/users | src/users/users.controller.ts::UsersController.create | src/users/users.controller.ts:56 | @Post() | src/auth/strategies/jwt.strategy.ts::JwtStrategy, src/roles/roles.guard.ts::RolesGuard |  |
| nestjs-boilerplate | GET | /api/v1/users | src/users/users.controller.ts::UsersController.findAll | src/users/users.controller.ts:68 | @Get() | src/auth/strategies/jwt.strategy.ts::JwtStrategy, src/roles/roles.guard.ts::RolesGuard |  |
| nestjs-boilerplate | GET | /api/v1/users/:id | src/users/users.controller.ts::UsersController.findOne | src/users/users.controller.ts:98 | @Get(':id') | src/auth/strategies/jwt.strategy.ts::JwtStrategy, src/roles/roles.guard.ts::RolesGuard |  |
| nestjs-boilerplate | PATCH | /api/v1/users/:id | src/users/users.controller.ts::UsersController.update | src/users/users.controller.ts:115 | @Patch(':id') | src/auth/strategies/jwt.strategy.ts::JwtStrategy, src/roles/roles.guard.ts::RolesGuard |  |
| nestjs-boilerplate | DELETE | /api/v1/users/:id | src/users/users.controller.ts::UsersController.remove | src/users/users.controller.ts:129 | @Delete(':id') | src/auth/strategies/jwt.strategy.ts::JwtStrategy, src/roles/roles.guard.ts::RolesGuard |  |
| nestjs-boilerplate | POST | /api/v1/files/upload | src/files/infrastructure/uploader/local/files.controller.ts::FilesLocalController.uploadFile | src/files/infrastructure/uploader/local/files.controller.ts:38 | @Post('upload') | src/auth/strategies/jwt.strategy.ts::JwtStrategy | FILE_DRIVER=local |
| nestjs-boilerplate | GET | /api/v1/files/:path | src/files/infrastructure/uploader/local/files.controller.ts::FilesLocalController.download | src/files/infrastructure/uploader/local/files.controller.ts:58 | @Get(':path') |  | FILE_DRIVER=local |
| nestjs-boilerplate | POST | /api/v1/files/upload | src/files/infrastructure/uploader/s3/files.controller.ts::FilesS3Controller.uploadFile | src/files/infrastructure/uploader/s3/files.controller.ts:33 | @Post('upload') | src/auth/strategies/jwt.strategy.ts::JwtStrategy | FILE_DRIVER=s3 |
| nestjs-boilerplate | POST | /api/v1/files/upload | src/files/infrastructure/uploader/s3-presigned/files.controller.ts::FilesS3PresignedController.uploadFile | src/files/infrastructure/uploader/s3-presigned/files.controller.ts:21 | @Post('upload') | src/auth/strategies/jwt.strategy.ts::JwtStrategy | FILE_DRIVER=s3-presigned |
| nestjs-boilerplate | GET | /docs | src/main.ts::bootstrap | src/main.ts:70 | 'docs' |  |  |

### page

| module | title | rendered_by | at | route |
| --- | --- | --- | --- | --- |
| nestjs-boilerplate | API docs | src/main.ts::SwaggerModule | src/main.ts:70 | /docs |

### action

None.

### main

| module | symbol | how |
| --- | --- | --- |
| nestjs-boilerplate | src/main.ts::bootstrap | nest start, or node dist/main after nest build |
| nestjs-boilerplate | src/database/seeds/relational/run-seed.ts::runSeed | npm run seed:run:relational (ts-node) |
| nestjs-boilerplate | src/database/seeds/document/run-seed.ts::runSeed | npm run seed:run:document (ts-node) |
| nestjs-boilerplate | src/database/data-source.ts::AppDataSource | loaded by the TypeORM command line: npm run migration:run, migration:generate, migration:revert, schema:drop |
| nestjs-boilerplate | .install-scripts/index.ts | npm run app:config (ts-node), one-off prompt |
| nestjs-boilerplate | .hygen.js | hygen reads it for the templates of the generate:resource, add:property and seed:create scripts |
| nestjs-boilerplate | startup.relational.dev.sh | CMD of Dockerfile |
| nestjs-boilerplate | startup.document.dev.sh | CMD of document.Dockerfile |
| nestjs-boilerplate | startup.relational.test.sh | CMD of relational.test.Dockerfile |
| nestjs-boilerplate | startup.document.test.sh | CMD of document.test.Dockerfile |
| nestjs-boilerplate | startup.relational.ci.sh | CMD of relational.e2e.Dockerfile |
| nestjs-boilerplate | startup.document.ci.sh | CMD of document.e2e.Dockerfile |
| nestjs-boilerplate | test/generators/startup.relational.test.sh | mounted over /opt/startup.relational.test.sh by docker-compose.generators-relational.test.yaml |
| nestjs-boilerplate | test/generators/run-static.sh | npm run test:generators:relational or test:generators:document |
| nestjs-boilerplate | test/generators/run-crud-relational.sh | npm run test:e2e:generators:relational:docker |
| nestjs-boilerplate | test/generators/run-crud-document.sh | npm run test:e2e:generators:document:docker |

### scheduled

None.

### event

| what | at | runs_in |
| --- | --- | --- |
| NestJS API CI: end-to-end tests of the two persistences, on a push or a pull request to main | .github/workflows/docker-e2e.yml:3 | Github Actions |
| CLI tests: four suites of the code generators, on a push or a pull request to main | .github/workflows/cli.yml:2 | Github Actions |
| release phase: an empty .env, the migrations and the relational seed | Procfile:2 | Heroku |
| git hook before a commit: lint and jest | .husky/pre-commit:1 | husky |
| git hook on the commit message: commitlint | .husky/commit-msg:1 | husky |

### test

| module | at | runner | note |
| --- | --- | --- | --- |
| nestjs-boilerplate | test/admin/auth.e2e-spec.ts:5 | jest |  |
| nestjs-boilerplate | test/admin/users.e2e-spec.ts:7 | jest |  |
| nestjs-boilerplate | test/user/auth.e2e-spec.ts:12 | jest |  |
| nestjs-boilerplate | test/generators/generators-file-assertions.e2e-spec.ts:61 | jest | only after the generators wrote their source; left out of npm run test:e2e by testPathIgnorePatterns |
| nestjs-boilerplate | test/generators/generators-relational.e2e-spec.ts:8 | jest | only after the generators wrote their source; left out of npm run test:e2e by testPathIgnorePatterns |
| nestjs-boilerplate | test/generators/generators-document.e2e-spec.ts:8 | jest | only after the generators wrote their source; left out of npm run test:e2e by testPathIgnorePatterns |

## 10. Routes and their callers

| module | method | path | caller | handler |
| --- | --- | --- | --- | --- |
| nestjs-boilerplate | POST | /api/v1/auth/email/login | test/admin/auth.e2e-spec.ts:11 | src/auth/auth.controller.ts::AuthController.login |
| nestjs-boilerplate | POST | /api/v1/auth/email/login | test/admin/users.e2e-spec.ts:13 | src/auth/auth.controller.ts::AuthController.login |
| nestjs-boilerplate | POST | /api/v1/auth/email/register | test/admin/users.e2e-spec.ts:29 | src/auth/auth.controller.ts::AuthController.register |
| nestjs-boilerplate | POST | /api/v1/auth/email/login | test/admin/users.e2e-spec.ts:38 | src/auth/auth.controller.ts::AuthController.login |
| nestjs-boilerplate | PATCH | /api/v1/users/:id | test/admin/users.e2e-spec.ts:48 | src/users/users.controller.ts::UsersController.update |
| nestjs-boilerplate | POST | /api/v1/auth/email/login | test/admin/users.e2e-spec.ts:62 | src/auth/auth.controller.ts::AuthController.login |
| nestjs-boilerplate | POST | /api/v1/users | test/admin/users.e2e-spec.ts:83 | src/users/users.controller.ts::UsersController.create |
| nestjs-boilerplate | POST | /api/v1/users | test/admin/users.e2e-spec.ts:93 | src/users/users.controller.ts::UsersController.create |
| nestjs-boilerplate | POST | /api/v1/auth/email/login | test/admin/users.e2e-spec.ts:115 | src/auth/auth.controller.ts::AuthController.login |
| nestjs-boilerplate | GET | /api/v1/users | test/admin/users.e2e-spec.ts:133 | src/users/users.controller.ts::UsersController.findAll |
| nestjs-boilerplate | POST | /api/v1/auth/email/register | test/user/auth.e2e-spec.ts:23 | src/auth/auth.controller.ts::AuthController.register |
| nestjs-boilerplate | POST | /api/v1/auth/email/register | test/user/auth.e2e-spec.ts:38 | src/auth/auth.controller.ts::AuthController.register |
| nestjs-boilerplate | POST | /api/v1/auth/email/login | test/user/auth.e2e-spec.ts:51 | src/auth/auth.controller.ts::AuthController.login |
| nestjs-boilerplate | POST | /api/v1/auth/email/confirm | test/user/auth.e2e-spec.ts:76 | src/auth/auth.controller.ts::AuthController.confirmEmail |
| nestjs-boilerplate | POST | /api/v1/auth/email/confirm | test/user/auth.e2e-spec.ts:98 | src/auth/auth.controller.ts::AuthController.confirmEmail |
| nestjs-boilerplate | POST | /api/v1/auth/email/login | test/user/auth.e2e-spec.ts:110 | src/auth/auth.controller.ts::AuthController.login |
| nestjs-boilerplate | POST | /api/v1/auth/email/register | test/user/auth.e2e-spec.ts:131 | src/auth/auth.controller.ts::AuthController.register |
| nestjs-boilerplate | POST | /api/v1/auth/forgot/password | test/user/auth.e2e-spec.ts:141 | src/auth/auth.controller.ts::AuthController.forgotPassword |
| nestjs-boilerplate | POST | /api/v1/auth/reset/password | test/user/auth.e2e-spec.ts:159 | src/auth/auth.controller.ts::AuthController.resetPassword |
| nestjs-boilerplate | POST | /api/v1/auth/email/login | test/user/auth.e2e-spec.ts:164 | src/auth/auth.controller.ts::AuthController.login |
| nestjs-boilerplate | POST | /api/v1/auth/reset/password | test/user/auth.e2e-spec.ts:174 | src/auth/auth.controller.ts::AuthController.resetPassword |
| nestjs-boilerplate | POST | /api/v1/auth/email/login | test/user/auth.e2e-spec.ts:179 | src/auth/auth.controller.ts::AuthController.login |
| nestjs-boilerplate | POST | /api/v1/auth/email/login | test/user/auth.e2e-spec.ts:190 | src/auth/auth.controller.ts::AuthController.login |
| nestjs-boilerplate | GET | /api/v1/auth/me | test/user/auth.e2e-spec.ts:199 | src/auth/auth.controller.ts::AuthController.me |
| nestjs-boilerplate | POST | /api/v1/auth/email/login | test/user/auth.e2e-spec.ts:214 | src/auth/auth.controller.ts::AuthController.login |
| nestjs-boilerplate | POST | /api/v1/auth/refresh | test/user/auth.e2e-spec.ts:219 | src/auth/auth.controller.ts::AuthController.refresh |
| nestjs-boilerplate | POST | /api/v1/auth/refresh | test/user/auth.e2e-spec.ts:227 | src/auth/auth.controller.ts::AuthController.refresh |
| nestjs-boilerplate | POST | /api/v1/auth/email/login | test/user/auth.e2e-spec.ts:241 | src/auth/auth.controller.ts::AuthController.login |
| nestjs-boilerplate | POST | /api/v1/auth/refresh | test/user/auth.e2e-spec.ts:246 | src/auth/auth.controller.ts::AuthController.refresh |
| nestjs-boilerplate | POST | /api/v1/auth/refresh | test/user/auth.e2e-spec.ts:253 | src/auth/auth.controller.ts::AuthController.refresh |
| nestjs-boilerplate | POST | /api/v1/auth/email/login | test/user/auth.e2e-spec.ts:265 | src/auth/auth.controller.ts::AuthController.login |
| nestjs-boilerplate | PATCH | /api/v1/auth/me | test/user/auth.e2e-spec.ts:270 | src/auth/auth.controller.ts::AuthController.update |
| nestjs-boilerplate | PATCH | /api/v1/auth/me | test/user/auth.e2e-spec.ts:281 | src/auth/auth.controller.ts::AuthController.update |
| nestjs-boilerplate | POST | /api/v1/auth/email/login | test/user/auth.e2e-spec.ts:293 | src/auth/auth.controller.ts::AuthController.login |
| nestjs-boilerplate | PATCH | /api/v1/auth/me | test/user/auth.e2e-spec.ts:301 | src/auth/auth.controller.ts::AuthController.update |
| nestjs-boilerplate | POST | /api/v1/auth/email/register | test/user/auth.e2e-spec.ts:317 | src/auth/auth.controller.ts::AuthController.register |
| nestjs-boilerplate | POST | /api/v1/auth/email/login | test/user/auth.e2e-spec.ts:327 | src/auth/auth.controller.ts::AuthController.login |
| nestjs-boilerplate | PATCH | /api/v1/auth/me | test/user/auth.e2e-spec.ts:332 | src/auth/auth.controller.ts::AuthController.update |
| nestjs-boilerplate | GET | /api/v1/auth/me | test/user/auth.e2e-spec.ts:356 | src/auth/auth.controller.ts::AuthController.me |
| nestjs-boilerplate | POST | /api/v1/auth/email/login | test/user/auth.e2e-spec.ts:366 | src/auth/auth.controller.ts::AuthController.login |
| nestjs-boilerplate | POST | /api/v1/auth/email/confirm/new | test/user/auth.e2e-spec.ts:371 | src/auth/auth.controller.ts::AuthController.confirmNewEmail |
| nestjs-boilerplate | GET | /api/v1/auth/me | test/user/auth.e2e-spec.ts:378 | src/auth/auth.controller.ts::AuthController.me |
| nestjs-boilerplate | POST | /api/v1/auth/email/login | test/user/auth.e2e-spec.ts:388 | src/auth/auth.controller.ts::AuthController.login |
| nestjs-boilerplate | POST | /api/v1/auth/email/login | test/user/auth.e2e-spec.ts:395 | src/auth/auth.controller.ts::AuthController.login |
| nestjs-boilerplate | DELETE | /api/v1/auth/me | test/user/auth.e2e-spec.ts:399 | src/auth/auth.controller.ts::AuthController.delete |
| nestjs-boilerplate | POST | /api/v1/auth/email/login | test/user/auth.e2e-spec.ts:404 | src/auth/auth.controller.ts::AuthController.login |
| nestjs-boilerplate | POST | /api/v1/auth/email/login | test/generators/helpers/auth.ts:12 | src/auth/auth.controller.ts::AuthController.login |

## 11. Calls to external services

| to | what | caller |
| --- | --- | --- |
| google.oauth | verification of the ID token with google-auth-library | src/auth-google/auth-google.service.ts:26 |
| apple.signin | verification of the ID token with apple-signin-auth | src/auth-apple/auth-apple.service.ts:19 |
| facebook | GET https://graph.facebook.com/debug_token | src/auth-facebook/auth-facebook.service.ts:114 |
| facebook | GET https://graph.facebook.com/v23.0/me | src/auth-facebook/auth-facebook.service.ts:34 |
| facebook | GET https://graph.facebook.com/oauth/access_token, in exchangeForLongLivedToken, which nothing calls | src/auth-facebook/auth-facebook.service.ts:184 |
| SMTP server | sending of an e-mail with nodemailer | src/mailer/mailer.service.ts:41 |
| aws.s3 | upload of an image through the multer-s3 storage | src/files/infrastructure/uploader/s3/files.module.ts:63 |
| aws.s3 | signature of a PutObject address, valid one hour; the client uses it | src/files/infrastructure/uploader/s3-presigned/files.service.ts:84 |
| aws.s3 | signature of a GetObject address, valid one hour, when a file is serialized | src/files/domain/file.ts:46 |
| maildev | GET /email: received e-mails, for the confirmation token | test/user/auth.e2e-spec.ts:63 |
| maildev | GET /email: received e-mails, for the confirmation token | test/user/auth.e2e-spec.ts:85 |
| maildev | GET /email: received e-mails, for the reset token | test/user/auth.e2e-spec.ts:146 |
| maildev | GET /email: received e-mails, for the token of the new e-mail | test/user/auth.e2e-spec.ts:342 |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads | through |
| --- | --- | --- | --- | --- | --- | --- |
| postgres/user | postgres table, soft delete on deletedAt | src/users/infrastructure/persistence/relational/entities/user.entity.ts:21, src/database/migrations/1715028537217-CreateUser.ts:17 | entità | src/users/infrastructure/persistence/relational/repositories/user.repository.ts::UsersRelationalRepository.create, src/users/infrastructure/persistence/relational/repositories/user.repository.ts::UsersRelationalRepository.update, src/users/infrastructure/persistence/relational/repositories/user.repository.ts::UsersRelationalRepository.remove, src/database/seeds/relational/user/user-seed.service.ts::UserSeedService.run | src/users/infrastructure/persistence/relational/repositories/user.repository.ts::UsersRelationalRepository.findManyWithPagination, src/users/infrastructure/persistence/relational/repositories/user.repository.ts::UsersRelationalRepository.findById, src/users/infrastructure/persistence/relational/repositories/user.repository.ts::UsersRelationalRepository.findByIds, src/users/infrastructure/persistence/relational/repositories/user.repository.ts::UsersRelationalRepository.findByEmail, src/users/infrastructure/persistence/relational/repositories/user.repository.ts::UsersRelationalRepository.findBySocialIdAndProvider, src/users/infrastructure/persistence/relational/repositories/user.repository.ts::UsersRelationalRepository.update, src/database/seeds/relational/user/user-seed.service.ts::UserSeedService.run, src/session/infrastructure/persistence/relational/entities/session.entity.ts::SessionEntity.user | `{"writes": ["src/users/users.service.ts::UsersService.create", "src/users/users.service.ts::UsersService.update", "src/users/users.service.ts::UsersService.remove"], "reads": ["src/users/users.service.ts::UsersService.findManyWithPagination", "src/users/users.service.ts::UsersService.findById", "src/users/users.service.ts::UsersService.findByIds", "src/users/users.service.ts::UsersService.findByEmail", "src/users/users.service.ts::UsersService.findBySocialIdAndProvider"]}` |
| postgres/session | postgres table, soft delete on deletedAt | src/session/infrastructure/persistence/relational/entities/session.entity.ts:16, src/database/migrations/1715028537217-CreateUser.ts:29 | entità | src/session/infrastructure/persistence/relational/repositories/session.repository.ts::SessionRelationalRepository.create, src/session/infrastructure/persistence/relational/repositories/session.repository.ts::SessionRelationalRepository.update, src/session/infrastructure/persistence/relational/repositories/session.repository.ts::SessionRelationalRepository.updateByHash, src/session/infrastructure/persistence/relational/repositories/session.repository.ts::SessionRelationalRepository.deleteById, src/session/infrastructure/persistence/relational/repositories/session.repository.ts::SessionRelationalRepository.deleteByUserId, src/session/infrastructure/persistence/relational/repositories/session.repository.ts::SessionRelationalRepository.deleteByUserIdWithExclude | src/session/infrastructure/persistence/relational/repositories/session.repository.ts::SessionRelationalRepository.findById, src/session/infrastructure/persistence/relational/repositories/session.repository.ts::SessionRelationalRepository.update, src/session/infrastructure/persistence/relational/repositories/session.repository.ts::SessionRelationalRepository.updateByHash | `{"writes": ["src/session/session.service.ts::SessionService.create", "src/session/session.service.ts::SessionService.update", "src/session/session.service.ts::SessionService.updateByHash", "src/session/session.service.ts::SessionService.deleteById", "src/session/session.service.ts::SessionService.deleteByUserId", "src/session/session.service.ts::SessionService.deleteByUserIdWithExclude"], "reads": ["src/session/session.service.ts::SessionService.findById"]}` |
| postgres/file | postgres table | src/files/infrastructure/persistence/relational/entities/file.entity.ts:9, src/database/migrations/1715028537217-CreateUser.ts:14 | entità | src/files/infrastructure/persistence/relational/repositories/file.repository.ts::FileRelationalRepository.create | src/files/infrastructure/persistence/relational/repositories/file.repository.ts::FileRelationalRepository.findById, src/files/infrastructure/persistence/relational/repositories/file.repository.ts::FileRelationalRepository.findByIds, src/users/infrastructure/persistence/relational/entities/user.entity.ts::UserEntity.photo | `{"writes": ["src/files/infrastructure/uploader/local/files.service.ts::FilesLocalService.create", "src/files/infrastructure/uploader/s3/files.service.ts::FilesS3Service.create", "src/files/infrastructure/uploader/s3-presigned/files.service.ts::FilesS3PresignedService.create"], "reads": ["src/files/files.service.ts::FilesService.findById", "src/files/files.service.ts::FilesService.findByIds"]}` |
| postgres/role | postgres table | src/roles/infrastructure/persistence/relational/entities/role.entity.ts:5, src/database/migrations/1715028537217-CreateUser.ts:8 | entità | src/database/seeds/relational/role/role-seed.service.ts::RoleSeedService.run | src/database/seeds/relational/role/role-seed.service.ts::RoleSeedService.run, src/users/infrastructure/persistence/relational/entities/user.entity.ts::UserEntity.role |  |
| postgres/status | postgres table | src/statuses/infrastructure/persistence/relational/entities/status.entity.ts:6, src/database/migrations/1715028537217-CreateUser.ts:11 | entità | src/database/seeds/relational/status/status-seed.service.ts::StatusSeedService.run | src/database/seeds/relational/status/status-seed.service.ts::StatusSeedService.run, src/users/infrastructure/persistence/relational/entities/user.entity.ts::UserEntity.status |  |
| mongodb/UserSchemaClass | mongoose model; role, status and photo are embedded | src/users/infrastructure/persistence/document/entities/user.schema.ts:75, src/users/infrastructure/persistence/document/document-persistence.module.ts:10 | entità | src/users/infrastructure/persistence/document/repositories/user.repository.ts::UsersDocumentRepository.create, src/users/infrastructure/persistence/document/repositories/user.repository.ts::UsersDocumentRepository.update, src/users/infrastructure/persistence/document/repositories/user.repository.ts::UsersDocumentRepository.remove, src/database/seeds/document/user/user-seed.service.ts::UserSeedService.run | src/users/infrastructure/persistence/document/repositories/user.repository.ts::UsersDocumentRepository.findManyWithPagination, src/users/infrastructure/persistence/document/repositories/user.repository.ts::UsersDocumentRepository.findById, src/users/infrastructure/persistence/document/repositories/user.repository.ts::UsersDocumentRepository.findByIds, src/users/infrastructure/persistence/document/repositories/user.repository.ts::UsersDocumentRepository.findByEmail, src/users/infrastructure/persistence/document/repositories/user.repository.ts::UsersDocumentRepository.findBySocialIdAndProvider, src/users/infrastructure/persistence/document/repositories/user.repository.ts::UsersDocumentRepository.update, src/database/seeds/document/user/user-seed.service.ts::UserSeedService.run | `{"writes": ["src/users/users.service.ts::UsersService.create", "src/users/users.service.ts::UsersService.update", "src/users/users.service.ts::UsersService.remove"], "reads": ["src/users/users.service.ts::UsersService.findManyWithPagination", "src/users/users.service.ts::UsersService.findById", "src/users/users.service.ts::UsersService.findByIds", "src/users/users.service.ts::UsersService.findByEmail", "src/users/users.service.ts::UsersService.findBySocialIdAndProvider"]}` |
| mongodb/SessionSchemaClass | mongoose model | src/session/infrastructure/persistence/document/entities/session.schema.ts:31, src/session/infrastructure/persistence/document/document-persistence.module.ts:10 | entità | src/session/infrastructure/persistence/document/repositories/session.repository.ts::SessionDocumentRepository.create, src/session/infrastructure/persistence/document/repositories/session.repository.ts::SessionDocumentRepository.update, src/session/infrastructure/persistence/document/repositories/session.repository.ts::SessionDocumentRepository.updateByHash, src/session/infrastructure/persistence/document/repositories/session.repository.ts::SessionDocumentRepository.deleteById, src/session/infrastructure/persistence/document/repositories/session.repository.ts::SessionDocumentRepository.deleteByUserId, src/session/infrastructure/persistence/document/repositories/session.repository.ts::SessionDocumentRepository.deleteByUserIdWithExclude | src/session/infrastructure/persistence/document/repositories/session.repository.ts::SessionDocumentRepository.findById, src/session/infrastructure/persistence/document/repositories/session.repository.ts::SessionDocumentRepository.update, src/session/infrastructure/persistence/document/repositories/session.repository.ts::SessionDocumentRepository.updateByHash | `{"writes": ["src/session/session.service.ts::SessionService.create", "src/session/session.service.ts::SessionService.update", "src/session/session.service.ts::SessionService.updateByHash", "src/session/session.service.ts::SessionService.deleteById", "src/session/session.service.ts::SessionService.deleteByUserId", "src/session/session.service.ts::SessionService.deleteByUserIdWithExclude"], "reads": ["src/session/session.service.ts::SessionService.findById"]}` |
| mongodb/FileSchemaClass | mongoose model | src/files/infrastructure/persistence/document/entities/file.schema.ts:18, src/files/infrastructure/persistence/document/document-persistence.module.ts:10 | entità | src/files/infrastructure/persistence/document/repositories/file.repository.ts::FileDocumentRepository.create | src/files/infrastructure/persistence/document/repositories/file.repository.ts::FileDocumentRepository.findById, src/files/infrastructure/persistence/document/repositories/file.repository.ts::FileDocumentRepository.findByIds | `{"writes": ["src/files/infrastructure/uploader/local/files.service.ts::FilesLocalService.create", "src/files/infrastructure/uploader/s3/files.service.ts::FilesS3Service.create", "src/files/infrastructure/uploader/s3-presigned/files.service.ts::FilesS3PresignedService.create"], "reads": ["src/files/files.service.ts::FilesService.findById", "src/files/files.service.ts::FilesService.findByIds"]}` |
| disk/files | folder ./files of the working directory, when FILE_DRIVER is local | src/files/infrastructure/uploader/local/files.module.ts:51 | filesystem | src/files/infrastructure/uploader/local/files.module.ts::FilesLocalModule | src/files/infrastructure/uploader/local/files.controller.ts::FilesLocalController.download |  |
| aws.s3/default bucket | S3 bucket named by AWS_DEFAULT_S3_BUCKET, when FILE_DRIVER is s3 or s3-presigned | src/files/config/file.config.ts:44 | database | src/files/infrastructure/uploader/s3/files.module.ts::FilesS3Module |  |  |
| disk/mail templates | Handlebars templates read from src/mail/mail-templates under the working directory | src/mail/mail-templates | filesystem |  | src/mailer/mailer.service.ts::MailerService.sendMail |  |
| disk/translations | JSON files of seven languages, loaded and watched by nestjs-i18n | src/app.module.ts:67, nest-cli.json:6 | filesystem |  | src/mail/mail.service.ts::MailService.userSignUp, src/mail/mail.service.ts::MailService.forgotPassword, src/mail/mail.service.ts::MailService.confirmNewEmail |  |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| env-example-relational:1, env-example-document:1 | NODE_ENV | src/config/app.config.ts:60, src/auth/config/auth.config.ts:27, src/database/data-source.ts:17 |
| env-example-relational:2, env-example-document:2 | APP_PORT | src/config/app.config.ts:73, test/utils/constants.ts:1, docker-compose.yaml:38, docker-compose.document.yaml:42 |
|  | PORT | src/config/app.config.ts:75 |
|  | PWD | src/config/app.config.ts:62 |
| env-example-relational:3, env-example-document:3 | APP_NAME | src/config/app.config.ts:61 |
| env-example-relational:4, env-example-document:4 | API_PREFIX | src/config/app.config.ts:78 |
| env-example-relational:5, env-example-document:5 | APP_FALLBACK_LANGUAGE | src/config/app.config.ts:79 |
| env-example-relational:6, env-example-document:6 | APP_HEADER_LANGUAGE | src/config/app.config.ts:80, src/main.ts:62 |
| env-example-relational:7, env-example-document:7 | FRONTEND_DOMAIN | src/config/app.config.ts:63, src/config/app.config.ts:67 |
| env-example-relational:8, env-example-document:8 | BACKEND_DOMAIN | src/config/app.config.ts:64 |
| env-example-relational:9, env-example-document:9 | APP_CORS_ORIGINS | src/config/app.config.ts:66 |
| env-example-relational:11, env-example-document:11 | DATABASE_TYPE | src/database/config/database.config.ts:79, src/database/config/database.config.ts:81, src/database/data-source.ts:5 |
| env-example-relational:12 | DATABASE_HOST | src/database/config/database.config.ts:82, src/database/data-source.ts:7 |
| env-example-relational:13, env-example-document:12 | DATABASE_PORT | src/database/config/database.config.ts:83, src/database/data-source.ts:8, docker-compose.yaml:5, docker-compose.document.yaml:19, docker-compose.document.yaml:29 |
| env-example-relational:14, env-example-document:13 | DATABASE_USERNAME | src/database/config/database.config.ts:88, src/database/data-source.ts:11, docker-compose.yaml:9, docker-compose.document.yaml:14, docker-compose.document.yaml:27, docker-compose.document.yaml:29, docker-compose.relational.test.yaml:7, docker-compose.document.test.yaml:6, docker-compose.relational.ci.yaml:7, docker-compose.document.ci.yaml:6, docker-compose.generators-relational.test.yaml:18 |
| env-example-relational:15, env-example-document:14 | DATABASE_PASSWORD | src/database/config/database.config.ts:86, src/database/data-source.ts:12, docker-compose.yaml:10, docker-compose.document.yaml:15, docker-compose.document.yaml:28, docker-compose.document.yaml:29, docker-compose.relational.test.yaml:8, docker-compose.document.test.yaml:7, docker-compose.relational.ci.yaml:8, docker-compose.document.ci.yaml:7, docker-compose.generators-relational.test.yaml:19 |
| env-example-relational:16, env-example-document:15 | DATABASE_NAME | src/database/config/database.config.ts:87, src/database/data-source.ts:13, docker-compose.yaml:11, docker-compose.relational.test.yaml:9, docker-compose.relational.ci.yaml:9, docker-compose.generators-relational.test.yaml:20 |
| env-example-relational:24, env-example-document:16 | DATABASE_URL | src/database/config/database.config.ts:80, src/database/data-source.ts:6 |
| env-example-relational:17 | DATABASE_SYNCHRONIZE | src/database/config/database.config.ts:89, src/database/data-source.ts:14 |
| env-example-relational:18 | DATABASE_MAX_CONNECTIONS | src/database/config/database.config.ts:90, src/database/data-source.ts:28 |
| env-example-relational:19 | DATABASE_SSL_ENABLED | src/database/config/database.config.ts:93, src/database/data-source.ts:32 |
| env-example-relational:20 | DATABASE_REJECT_UNAUTHORIZED | src/database/config/database.config.ts:94, src/database/data-source.ts:35 |
| env-example-relational:21 | DATABASE_CA | src/database/config/database.config.ts:95, src/database/data-source.ts:36 |
| env-example-relational:22 | DATABASE_KEY | src/database/config/database.config.ts:96, src/database/data-source.ts:37 |
| env-example-relational:23 | DATABASE_CERT | src/database/config/database.config.ts:97, src/database/data-source.ts:38 |
| env-example-relational:27, env-example-document:19 | FILE_DRIVER | src/files/config/file.config.ts:41 |
| env-example-relational:28, env-example-document:20 | ACCESS_KEY_ID | src/files/config/file.config.ts:42 |
| env-example-relational:29, env-example-document:21 | SECRET_ACCESS_KEY | src/files/config/file.config.ts:43 |
| env-example-relational:30, env-example-document:22 | AWS_S3_REGION | src/files/config/file.config.ts:45 |
| env-example-relational:31, env-example-document:23 | AWS_DEFAULT_S3_BUCKET | src/files/config/file.config.ts:44 |
| env-example-relational:33, env-example-document:25 | MAIL_HOST | src/mail/config/mail.config.ts:54, test/utils/constants.ts:6 |
| env-example-relational:34, env-example-document:26 | MAIL_PORT | src/mail/config/mail.config.ts:53, docker-compose.yaml:19, docker-compose.document.yaml:8 |
| env-example-relational:35, env-example-document:27 | MAIL_USER | src/mail/config/mail.config.ts:55 |
| env-example-relational:36, env-example-document:28 | MAIL_PASSWORD | src/mail/config/mail.config.ts:56 |
| env-example-relational:37, env-example-document:29 | MAIL_IGNORE_TLS | src/mail/config/mail.config.ts:59 |
| env-example-relational:38, env-example-document:30 | MAIL_SECURE | src/mail/config/mail.config.ts:60 |
| env-example-relational:39, env-example-document:31 | MAIL_REQUIRE_TLS | src/mail/config/mail.config.ts:61 |
| env-example-relational:40, env-example-document:32 | MAIL_DEFAULT_EMAIL | src/mail/config/mail.config.ts:57 |
| env-example-relational:41, env-example-document:33 | MAIL_DEFAULT_NAME | src/mail/config/mail.config.ts:58 |
| env-example-relational:42, env-example-document:34 | MAIL_CLIENT_PORT | test/utils/constants.ts:7, docker-compose.yaml:18, docker-compose.document.yaml:7 |
| env-example-relational:44, env-example-document:36 | AUTH_JWT_SECRET | src/auth/config/auth.config.ts:69 |
| env-example-relational:45, env-example-document:37 | AUTH_JWT_TOKEN_EXPIRES_IN | src/auth/config/auth.config.ts:70 |
| env-example-relational:46, env-example-document:38 | AUTH_REFRESH_SECRET | src/auth/config/auth.config.ts:71 |
| env-example-relational:47, env-example-document:39 | AUTH_REFRESH_TOKEN_EXPIRES_IN | src/auth/config/auth.config.ts:72 |
| env-example-relational:48, env-example-document:40 | AUTH_FORGOT_SECRET | src/auth/config/auth.config.ts:73 |
| env-example-relational:49, env-example-document:41 | AUTH_FORGOT_TOKEN_EXPIRES_IN | src/auth/config/auth.config.ts:74 |
| env-example-relational:50, env-example-document:42 | AUTH_CONFIRM_EMAIL_SECRET | src/auth/config/auth.config.ts:75 |
| env-example-relational:51, env-example-document:43 | AUTH_CONFIRM_EMAIL_TOKEN_EXPIRES_IN | src/auth/config/auth.config.ts:77 |
| env-example-relational:52, env-example-document:44 | AUTH_UNIFORM_ERRORS | src/auth/config/auth.config.ts:78 |
| env-example-relational:54, env-example-document:46 | FACEBOOK_APP_ID | src/auth-facebook/config/facebook.config.ts:21 |
| env-example-relational:55, env-example-document:47 | FACEBOOK_APP_SECRET | src/auth-facebook/config/facebook.config.ts:22 |
| env-example-relational:57, env-example-document:49 | GOOGLE_CLIENT_ID | src/auth-google/config/google.config.ts:21 |
| env-example-relational:58, env-example-document:50 | GOOGLE_CLIENT_SECRET | src/auth-google/config/google.config.ts:22 |
| env-example-relational:60, env-example-document:52 | APPLE_APP_AUDIENCE | src/auth-apple/config/apple.config.ts:17 |
| env-example-relational:62, env-example-document:54 | WORKER_HOST |  |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | runner | scope | configured_in | note | in_daodan | interactive | needs | before | whole_system | shell | port | port_in | surface | also_in | ports | from_docs |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | nestjs-boilerplate |  |  | . | jest | project | dichiarato | package.json:44 | "test": "jest" | The unit tests of src, files that end in .spec.ts. | jest | unit | package.json:141 | No file of the checkout matches: without --passWithNoTests jest finds no test. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | nestjs-boilerplate |  |  | . | npm, run, test, --, --passWithNoTests | project | dichiarato | .husky/pre-commit:2 | npm run test -- --passWithNoTests | The unit tests before a commit, which accept that there are none. | jest | unit | package.json:141 |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | nestjs-boilerplate |  |  | . | jest, --watch | project | dichiarato | package.json:45 | jest --watch | The unit tests again at each change. | jest | unit | package.json:141 |  | not measured | yes |  |  |  |  |  |  |  |  |  |  |
| tests | nestjs-boilerplate |  |  | . | jest, --coverage | project | dichiarato | package.json:46 | jest --coverage | The unit tests with their coverage. | jest | unit | package.json:141 |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | nestjs-boilerplate |  |  | . | env-cmd, --, jest, --config, ./test/jest-e2e.json | project | dichiarato | package.json:48 | env-cmd -- jest --config ./test/jest-e2e.json | The end-to-end tests against the API on PostgreSQL. | jest | integration | test/jest-e2e.json:5 | The API must already run, in another terminal. Outside containers DATABASE_HOST and MAIL_HOST of .env are set to localhost (docs/installing-and-running.md:35 and 37). | not measured |  | `{"services": [{"name": "PostgreSQL", "at": "docker-compose.yaml:3"}, {"name": "MailDev", "at": "docker-compose.yaml:13"}, {"name": "the running API", "at": "test/utils/constants.ts:1"}], "env": [{"name": "APP_PORT", "at": "test/utils/constants.ts:1"}, {"name": "MAIL_HOST", "at": "test/utils/constants.ts:6"}, {"name": "MAIL_CLIENT_PORT", "at": "test/utils/constants.ts:7"}], "files": [{"name": ".env, a copy of env-example-relational", "at": "docs/installing-and-running.md:32"}]}` | `[{"root": ".", "argv": ["cp", "env-example-relational", ".env"], "declared_in": "docs/installing-and-running.md:32"}, {"root": ".", "argv": ["docker", "compose", "up", "-d", "postgres", "adminer", "maildev"], "declared_in": "docs/installing-and-running.md:42"}, {"root": ".", "argv": ["npm", "install"], "declared_in": "docs/installing-and-running.md:48"}, {"root": ".", "argv": ["npm", "run", "migration:run"], "declared_in": "docs/installing-and-running.md:64"}, {"root": ".", "argv": ["npm", "run", "seed:run:relational"], "declared_in": "docs/installing-and-running.md:70"}, {"root": ".", "argv": ["npm", "run", "start:dev"], "declared_in": "docs/installing-and-running.md:76"}]` |  |  |  |  |  |  |  |  |
| tests | nestjs-boilerplate |  |  | . | env-cmd, --, jest, --config, ./test/jest-e2e.json | project | dichiarato | package.json:48 | env-cmd -- jest --config ./test/jest-e2e.json | The end-to-end tests against the API on MongoDB. | jest | integration | test/jest-e2e.json:5 | The API must already run, in another terminal. Outside containers DATABASE_URL of .env names localhost (docs/installing-and-running.md:102), and MAIL_HOST must be localhost too, which the documentation says only for the relational variant. | not measured |  | `{"services": [{"name": "MongoDB", "at": "docker-compose.document.yaml:11"}, {"name": "MailDev", "at": "docker-compose.document.yaml:2"}, {"name": "the running API", "at": "test/utils/constants.ts:1"}], "env": [{"name": "APP_PORT", "at": "test/utils/constants.ts:1"}, {"name": "MAIL_HOST", "at": "test/utils/constants.ts:6"}, {"name": "MAIL_CLIENT_PORT", "at": "test/utils/constants.ts:7"}], "files": [{"name": ".env, a copy of env-example-document", "at": "docs/installing-and-running.md:99"}]}` | `[{"root": ".", "argv": ["cp", "env-example-document", ".env"], "declared_in": "docs/installing-and-running.md:99"}, {"root": ".", "argv": ["docker", "compose", "-f", "docker-compose.document.yaml", "up", "-d", "mongo", "mongo-express", "maildev"], "declared_in": "docs/installing-and-running.md:107"}, {"root": ".", "argv": ["npm", "install"], "declared_in": "docs/installing-and-running.md:113"}, {"root": ".", "argv": ["npm", "run", "seed:run:document"], "declared_in": "docs/installing-and-running.md:129"}, {"root": ".", "argv": ["npm", "run", "start:dev"], "declared_in": "docs/installing-and-running.md:135"}]` |  |  |  |  |  |  |  |  |
| tests |  |  |  | . | docker, compose, -f, docker-compose.relational.ci.yaml, --env-file, env-example-relational, -p, ci-relational, up, --build, --exit-code-from, api | ci | dichiarato | .github/workflows/docker-e2e.yml:19 | docker-compose.relational.ci.yaml | Builds and starts the API with PostgreSQL and MailDev and runs the end-to-end tests inside the api container. | jest | integration |  |  | not measured |  | `{"tools": [{"name": "docker compose", "at": ".github/workflows/docker-e2e.yml:19"}], "files": [{"name": "env-example-relational", "at": "docker-compose.relational.ci.yaml:30"}]}` |  | yes |  |  |  |  |  |  |  |
| tests |  |  |  | . | docker, compose, -f, docker-compose.document.ci.yaml, --env-file, env-example-document, -p, ci-document, up, --build, --exit-code-from, api | ci | dichiarato | .github/workflows/docker-e2e.yml:29 | docker-compose.document.ci.yaml | Builds and starts the API with MongoDB and MailDev and runs the end-to-end tests inside the api container. | jest | integration |  | The earlier step of the job is the relational suite: it prepares nothing for this one. | not measured |  | `{"tools": [{"name": "docker compose", "at": ".github/workflows/docker-e2e.yml:29"}], "files": [{"name": "env-example-document", "at": "docker-compose.document.ci.yaml:30"}]}` | `[{"root": ".", "argv": ["docker", "compose", "-f", "docker-compose.relational.ci.yaml", "--env-file", "env-example-relational", "-p", "ci-relational", "up", "--build", "--exit-code-from", "api"], "declared_in": ".github/workflows/docker-e2e.yml:19"}]` | yes |  |  |  |  |  |  |  |
| tests | nestjs-boilerplate |  |  | . | /opt/startup.relational.ci.sh | project | dichiarato | relational.e2e.Dockerfile:22 | CMD ["/opt/startup.relational.ci.sh"] | The command of the relational CI image: migrations, seed, API in the background, lint, end-to-end tests. | jest | integration |  | Runs inside the container, from /usr/src/app. | not measured |  | `{"services": [{"name": "PostgreSQL", "at": "startup.relational.ci.sh:4"}, {"name": "MailDev", "at": "startup.relational.ci.sh:8"}]}` |  |  |  |  |  |  |  |  |  |
| tests | nestjs-boilerplate |  |  | . | /opt/startup.document.ci.sh | project | dichiarato | document.e2e.Dockerfile:22 | CMD ["/opt/startup.document.ci.sh"] | The command of the document CI image: seed, API in the background, lint, end-to-end tests. | jest | integration |  | Runs inside the container, from /usr/src/app. | not measured |  | `{"services": [{"name": "MongoDB", "at": "startup.document.ci.sh:4"}, {"name": "MailDev", "at": "startup.document.ci.sh:7"}]}` |  |  |  |  |  |  |  |  |  |
| tests | nestjs-boilerplate |  | startup.relational.ci.sh | . | npm, run, test:e2e, --, --runInBand | project | dichiarato | startup.relational.ci.sh:11 | npm run test:e2e -- --runInBand | The end-to-end tests, one file at a time, in the relational CI container. | jest | integration | test/jest-e2e.json:5 |  | not measured |  |  | `[{"root": ".", "argv": ["/opt/wait-for-it.sh", "postgres:5432"], "declared_in": "startup.relational.ci.sh:4"}, {"root": ".", "argv": ["npm", "run", "migration:run"], "declared_in": "startup.relational.ci.sh:5"}, {"root": ".", "argv": ["npm", "run", "seed:run:relational"], "declared_in": "startup.relational.ci.sh:6"}, {"root": ".", "argv": ["npm", "run", "start:prod", ">", "prod.log", "2>&1", "&"], "declared_in": "startup.relational.ci.sh:7"}, {"root": ".", "argv": ["/opt/wait-for-it.sh", "maildev:1080"], "declared_in": "startup.relational.ci.sh:8"}, {"root": ".", "argv": ["/opt/wait-for-it.sh", "localhost:3001"], "declared_in": "startup.relational.ci.sh:9"}, {"root": ".", "argv": ["npm", "run", "lint"], "declared_in": "startup.relational.ci.sh:10"}]` |  |  |  |  |  |  |  |  |
| tests | nestjs-boilerplate |  | startup.document.ci.sh | . | npm, run, test:e2e, --, --runInBand | project | dichiarato | startup.document.ci.sh:10 | npm run test:e2e -- --runInBand | The end-to-end tests, one file at a time, in the document CI container. | jest | integration | test/jest-e2e.json:5 |  | not measured |  |  | `[{"root": ".", "argv": ["/opt/wait-for-it.sh", "mongo:27017"], "declared_in": "startup.document.ci.sh:4"}, {"root": ".", "argv": ["npm", "run", "seed:run:document"], "declared_in": "startup.document.ci.sh:5"}, {"root": ".", "argv": ["npm", "run", "start:prod", ">", "prod.log", "2>&1", "&"], "declared_in": "startup.document.ci.sh:6"}, {"root": ".", "argv": ["/opt/wait-for-it.sh", "maildev:1080"], "declared_in": "startup.document.ci.sh:7"}, {"root": ".", "argv": ["/opt/wait-for-it.sh", "localhost:3001"], "declared_in": "startup.document.ci.sh:8"}, {"root": ".", "argv": ["npm", "run", "lint"], "declared_in": "startup.document.ci.sh:9"}]` |  |  |  |  |  |  |  |  |
| tests |  |  |  | . | docker, compose, -f, docker-compose.relational.test.yaml, --env-file, env-example-relational, -p, tests, up, -d, --build, &&, docker, compose, -f, docker-compose.relational.test.yaml, -p, tests, exec, api, /opt/wait-for-it.sh, -t, 0, localhost:3001, --, npm, run, test:e2e, --, --watchAll, --runInBand, &&, docker, compose, -f, docker-compose.relational.test.yaml, -p, tests, down, &&, docker, compose, -p, tests, rm, -svf | project | dichiarato | package.json:54 | "test:e2e:relational:docker" | Starts the relational test stack and watches the end-to-end tests inside the api container, then takes the stack down. | jest | integration | docker-compose.relational.test.yaml:25 |  | not measured | yes | `{"tools": [{"name": "docker compose", "at": "package.json:54"}], "files": [{"name": "env-example-relational", "at": "docker-compose.relational.test.yaml:30"}]}` |  | yes | yes |  |  |  |  |  |  |
| tests |  |  |  | . | docker, compose, -f, docker-compose.document.test.yaml, --env-file, env-example-document, -p, tests, up, -d, --build, &&, docker, compose, -f, docker-compose.document.test.yaml, -p, tests, exec, api, /opt/wait-for-it.sh, -t, 0, localhost:3001, --, npm, run, test:e2e, --, --watchAll, --runInBand, &&, docker, compose, -f, docker-compose.document.test.yaml, -p, tests, down, &&, docker, compose, -p, tests, rm, -svf | project | dichiarato | package.json:53 | "test:e2e:document:docker" | Starts the document test stack and watches the end-to-end tests inside the api container, then takes the stack down. | jest | integration | docker-compose.document.test.yaml:25 |  | not measured | yes | `{"tools": [{"name": "docker compose", "at": "package.json:53"}], "files": [{"name": "env-example-document", "at": "docker-compose.document.test.yaml:30"}]}` |  | yes | yes |  |  |  |  |  |  |
| tests | nestjs-boilerplate |  |  | . | npm, run, test:generators:relational | ci | dichiarato | .github/workflows/cli.yml:19 | npm run test:generators:relational | The static suite of the relational code generators. | jest | integration |  |  | not measured |  | `{"tools": [{"name": "node 24", "at": ".github/workflows/cli.yml:15"}]}` | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/cli.yml:17"}]` |  |  |  |  |  |  |  |  |
| tests | nestjs-boilerplate |  |  | . | npm, run, test:generators:document | ci | dichiarato | .github/workflows/cli.yml:32 | npm run test:generators:document | The static suite of the document code generators. | jest | integration |  |  | not measured |  | `{"tools": [{"name": "node 24", "at": ".github/workflows/cli.yml:28"}]}` | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/cli.yml:30"}]` |  |  |  |  |  |  |  |  |
| tests | nestjs-boilerplate |  |  | . | npm, run, test:e2e:generators:relational:docker | ci | dichiarato | .github/workflows/cli.yml:45 | npm run test:e2e:generators:relational:docker | The CRUD suite of resources generated for PostgreSQL, against the API in containers. | jest | integration |  |  | not measured |  | `{"tools": [{"name": "node 24", "at": ".github/workflows/cli.yml:41"}, {"name": "docker compose", "at": "test/generators/run-crud-relational.sh:49"}]}` | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/cli.yml:43"}]` |  |  |  |  |  |  |  |  |
| tests | nestjs-boilerplate |  |  | . | npm, run, test:e2e:generators:document:docker | ci | dichiarato | .github/workflows/cli.yml:58 | npm run test:e2e:generators:document:docker | The CRUD suite of resources generated for MongoDB, against the API in containers. | jest | integration |  |  | not measured |  | `{"tools": [{"name": "node 24", "at": ".github/workflows/cli.yml:54"}, {"name": "docker compose", "at": "test/generators/run-crud-document.sh:42"}]}` | `[{"root": ".", "argv": ["npm", "ci"], "declared_in": ".github/workflows/cli.yml:56"}]` |  |  |  |  |  |  |  |  |
| tests | nestjs-boilerplate |  |  | . | bash, test/generators/run-static.sh, relational | project | dichiarato | package.json:49 | bash test/generators/run-static.sh relational | Runs the relational generators, lint and build, checks the written files and reverts src. | jest | integration |  | Needs a clean tracked working tree (test/generators/run-static.sh:22); it reverts src with git at the end. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | nestjs-boilerplate |  |  | . | bash, test/generators/run-static.sh, document | project | dichiarato | package.json:50 | bash test/generators/run-static.sh document | Runs the document generators, lint and build, checks the written files and reverts src. | jest | integration |  | Needs a clean tracked working tree (test/generators/run-static.sh:22); it reverts src with git at the end. | not measured |  |  |  |  |  |  |  |  |  |  |  |
| tests | nestjs-boilerplate |  |  | . | bash, test/generators/run-crud-relational.sh | project | dichiarato | package.json:51 | bash test/generators/run-crud-relational.sh | Runs the relational generators, starts the stack with the generated source and tests its routes. | jest | integration |  | Needs a clean tracked working tree (test/generators/run-crud-relational.sh:19); it reverts src with git at the end. | not measured |  | `{"tools": [{"name": "docker compose", "at": "test/generators/run-crud-relational.sh:49"}]}` |  |  |  |  |  |  |  |  |  |
| tests | nestjs-boilerplate |  |  | . | bash, test/generators/run-crud-document.sh | project | dichiarato | package.json:52 | bash test/generators/run-crud-document.sh | Runs the document generators, starts the stack with the generated source and tests its routes. | jest | integration |  | Needs a clean tracked working tree (test/generators/run-crud-document.sh:15); it reverts src with git at the end. | not measured |  | `{"tools": [{"name": "docker compose", "at": "test/generators/run-crud-document.sh:42"}]}` |  |  |  |  |  |  |  |  |  |
| tests | nestjs-boilerplate |  | test/generators/run-static.sh | . | npx, jest, --config, test/jest-e2e.json, --testPathIgnorePatterns=/node_modules/, --testPathPatterns=generators-file-assertions, --runInBand | project | dichiarato | test/generators/run-static.sh:45 | --testPathPatterns=generators-file-assertions | The checks on the files the generators wrote. | jest | integration | test/jest-e2e.json:5 |  | not measured |  |  | `[{"root": ".", "argv": ["run_matrix", "$VARIANT"], "declared_in": "test/generators/run-static.sh:40"}, {"root": ".", "argv": ["npm", "run", "lint"], "declared_in": "test/generators/run-static.sh:42"}, {"root": ".", "argv": ["npm", "run", "build"], "declared_in": "test/generators/run-static.sh:43"}]` |  |  |  |  |  |  |  |  |
| tests | nestjs-boilerplate |  | test/generators/run-crud-relational.sh | . | docker, compose, -f, $COMPOSE_FILE, -p, $COMPOSE_PROJECT, exec, api, /opt/wait-for-it.sh, -t, 0, localhost:3001, --, npx, jest, --config, test/jest-e2e.json, --testPathIgnorePatterns=/node_modules/, --testPathPatterns=generators-relational, --runInBand | project | dichiarato | test/generators/run-crud-relational.sh:53 | --testPathPatterns=generators-relational | The CRUD specs of the generated relational resources, inside the api container. | jest | integration | test/jest-e2e.json:5 | The command is on two lines, 52 and 53. | not measured |  |  | `[{"root": ".", "argv": ["run_matrix", "relational"], "declared_in": "test/generators/run-crud-relational.sh:42"}, {"root": ".", "argv": ["npm", "run", "lint"], "declared_in": "test/generators/run-crud-relational.sh:46"}, {"root": ".", "argv": ["npm", "run", "build"], "declared_in": "test/generators/run-crud-relational.sh:47"}, {"root": ".", "argv": ["docker", "compose", "-f", "$COMPOSE_FILE", "--env-file", "env-example-relational", "-p", "$COMPOSE_PROJECT", "up", "-d", "--build"], "declared_in": "test/generators/run-crud-relational.sh:49"}]` |  | yes |  |  |  |  |  |  |
| tests | nestjs-boilerplate |  | test/generators/run-crud-document.sh | . | docker, compose, -f, $COMPOSE_FILE, -p, $COMPOSE_PROJECT, exec, api, /opt/wait-for-it.sh, -t, 0, localhost:3001, --, npx, jest, --config, test/jest-e2e.json, --testPathIgnorePatterns=/node_modules/, --testPathPatterns=generators-document, --runInBand | project | dichiarato | test/generators/run-crud-document.sh:45 | --testPathPatterns=generators-document | The CRUD specs of the generated document resources, inside the api container. | jest | integration | test/jest-e2e.json:5 | The command is on two lines, 44 and 45. | not measured |  |  | `[{"root": ".", "argv": ["run_matrix", "document"], "declared_in": "test/generators/run-crud-document.sh:37"}, {"root": ".", "argv": ["npm", "run", "lint"], "declared_in": "test/generators/run-crud-document.sh:39"}, {"root": ".", "argv": ["npm", "run", "build"], "declared_in": "test/generators/run-crud-document.sh:40"}, {"root": ".", "argv": ["docker", "compose", "-f", "$COMPOSE_FILE", "--env-file", "env-example-document", "-p", "$COMPOSE_PROJECT", "up", "-d", "--build"], "declared_in": "test/generators/run-crud-document.sh:42"}]` |  | yes |  |  |  |  |  |  |
| starts | nestjs-boilerplate |  |  | . | nest, start, --watch | project | dichiarato | package.json:39 | nest start --watch | Starts the API on PostgreSQL in development, again at each change. |  |  |  | Outside containers DATABASE_HOST and MAIL_HOST of .env are set to localhost (docs/installing-and-running.md:35 and 37). | not measured |  | `{"services": [{"name": "PostgreSQL", "at": "docker-compose.yaml:3"}], "env": [{"name": "DATABASE_TYPE", "at": "src/database/config/database.config.ts:22"}, {"name": "DATABASE_HOST", "at": "src/database/config/database.config.ts:26"}, {"name": "DATABASE_PORT", "at": "src/database/config/database.config.ts:32"}, {"name": "DATABASE_USERNAME", "at": "src/database/config/database.config.ts:44"}, {"name": "DATABASE_PASSWORD", "at": "src/database/config/database.config.ts:36"}, {"name": "DATABASE_NAME", "at": "src/database/config/database.config.ts:40"}, {"name": "FILE_DRIVER", "at": "src/files/config/file.config.ts:9"}, {"name": "MAIL_HOST", "at": "src/mail/config/mail.config.ts:23"}, {"name": "MAIL_DEFAULT_EMAIL", "at": "src/mail/config/mail.config.ts:34"}, {"name": "MAIL_DEFAULT_NAME", "at": "src/mail/config/mail.config.ts:37"}, {"name": "MAIL_IGNORE_TLS", "at": "src/mail/config/mail.config.ts:40"}, {"name": "MAIL_SECURE", "at": "src/mail/config/mail.config.ts:43"}, {"name": "MAIL_REQUIRE_TLS", "at": "src/mail/config/mail.config.ts:46"}, {"name": "AUTH_JWT_SECRET", "at": "src/auth/config/auth.config.ts:36"}, {"name": "AUTH_JWT_TOKEN_EXPIRES_IN", "at": "src/auth/config/auth.config.ts:39"}, {"name": "AUTH_REFRESH_SECRET", "at": "src/auth/config/auth.config.ts:42"}, {"name": "AUTH_REFRESH_TOKEN_EXPIRES_IN", "at": "src/auth/config/auth.config.ts:45"}, {"name": "AUTH_FORGOT_SECRET", "at": "src/auth/config/auth.config.ts:48"}, {"name": "AUTH_FORGOT_TOKEN_EXPIRES_IN", "at": "src/auth/config/auth.config.ts:51"}, {"name": "AUTH_CONFIRM_EMAIL_SECRET", "at": "src/auth/config/auth.config.ts:54"}, {"name": "AUTH_CONFIRM_EMAIL_TOKEN_EXPIRES_IN", "at": "src/auth/config/auth.config.ts:57"}], "files": [{"name": ".env, a copy of env-example-relational", "at": "docs/installing-and-running.md:32"}]}` | `[{"root": ".", "argv": ["cp", "env-example-relational", ".env"], "declared_in": "docs/installing-and-running.md:32"}, {"root": ".", "argv": ["docker", "compose", "up", "-d", "postgres", "adminer", "maildev"], "declared_in": "docs/installing-and-running.md:42"}, {"root": ".", "argv": ["npm", "install"], "declared_in": "docs/installing-and-running.md:48"}, {"root": ".", "argv": ["npm", "run", "migration:run"], "declared_in": "docs/installing-and-running.md:64"}, {"root": ".", "argv": ["npm", "run", "seed:run:relational"], "declared_in": "docs/installing-and-running.md:70"}]` |  |  | 3001 | env-example-relational:2 |  |  |  |  |
| starts | nestjs-boilerplate |  |  | . | nest, start, --watch | project | dichiarato | package.json:39 | nest start --watch | Starts the API on MongoDB in development, again at each change. |  |  |  | Outside containers DATABASE_URL of .env names localhost (docs/installing-and-running.md:102). | not measured |  | `{"services": [{"name": "MongoDB", "at": "docker-compose.document.yaml:11"}], "env": [{"name": "DATABASE_TYPE", "at": "src/database/config/database.config.ts:79"}, {"name": "DATABASE_URL", "at": "src/database/mongoose-config.service.ts:16"}, {"name": "DATABASE_USERNAME", "at": "src/database/mongoose-config.service.ts:18"}, {"name": "DATABASE_PASSWORD", "at": "src/database/mongoose-config.service.ts:19"}, {"name": "DATABASE_NAME", "at": "src/database/mongoose-config.service.ts:17"}, {"name": "FILE_DRIVER", "at": "src/files/config/file.config.ts:9"}, {"name": "MAIL_HOST", "at": "src/mail/config/mail.config.ts:23"}, {"name": "MAIL_DEFAULT_EMAIL", "at": "src/mail/config/mail.config.ts:34"}, {"name": "MAIL_DEFAULT_NAME", "at": "src/mail/config/mail.config.ts:37"}, {"name": "MAIL_IGNORE_TLS", "at": "src/mail/config/mail.config.ts:40"}, {"name": "MAIL_SECURE", "at": "src/mail/config/mail.config.ts:43"}, {"name": "MAIL_REQUIRE_TLS", "at": "src/mail/config/mail.config.ts:46"}, {"name": "AUTH_JWT_SECRET", "at": "src/auth/config/auth.config.ts:36"}, {"name": "AUTH_JWT_TOKEN_EXPIRES_IN", "at": "src/auth/config/auth.config.ts:39"}, {"name": "AUTH_REFRESH_SECRET", "at": "src/auth/config/auth.config.ts:42"}, {"name": "AUTH_REFRESH_TOKEN_EXPIRES_IN", "at": "src/auth/config/auth.config.ts:45"}, {"name": "AUTH_FORGOT_SECRET", "at": "src/auth/config/auth.config.ts:48"}, {"name": "AUTH_FORGOT_TOKEN_EXPIRES_IN", "at": "src/auth/config/auth.config.ts:51"}, {"name": "AUTH_CONFIRM_EMAIL_SECRET", "at": "src/auth/config/auth.config.ts:54"}, {"name": "AUTH_CONFIRM_EMAIL_TOKEN_EXPIRES_IN", "at": "src/auth/config/auth.config.ts:57"}], "files": [{"name": ".env, a copy of env-example-document", "at": "docs/installing-and-running.md:99"}]}` | `[{"root": ".", "argv": ["cp", "env-example-document", ".env"], "declared_in": "docs/installing-and-running.md:99"}, {"root": ".", "argv": ["docker", "compose", "-f", "docker-compose.document.yaml", "up", "-d", "mongo", "mongo-express", "maildev"], "declared_in": "docs/installing-and-running.md:107"}, {"root": ".", "argv": ["npm", "install"], "declared_in": "docs/installing-and-running.md:113"}, {"root": ".", "argv": ["npm", "run", "seed:run:document"], "declared_in": "docs/installing-and-running.md:129"}]` |  |  | 3001 | env-example-document:2 |  |  |  |  |
| starts | nestjs-boilerplate | API docs |  | . | nest, start, --watch | project | dichiarato | package.json:39 | nest start --watch | Starts the API, which serves the Swagger page at /docs. |  |  |  | The same start, with what it needs, is the two entries of the API: PostgreSQL or MongoDB. | not measured |  | `{"files": [{"name": ".env", "at": "src/app.module.ts:59"}]}` |  |  |  | 3001 | env-example-relational:2 | web |  |  |  |
| starts | nestjs-boilerplate |  |  | . | nest, start | project | dichiarato | package.json:38 | "start": "nest start" | Starts the API once, compiled by the Nest command line. |  |  |  |  | not measured |  | `{"files": [{"name": ".env", "at": "src/app.module.ts:59"}]}` |  |  |  | 3001 | env-example-relational:2 |  |  |  |  |
| starts | nestjs-boilerplate |  |  | . | nest, start, -b, swc, -w | project | dichiarato | package.json:40 | nest start -b swc -w | Starts the API compiled by SWC, again at each change. |  |  |  |  | not measured |  | `{"files": [{"name": ".env", "at": "src/app.module.ts:59"}]}` |  |  |  | 3001 | env-example-relational:2 |  |  |  |  |
| starts | nestjs-boilerplate |  |  | . | node, dist/main | project | dichiarato | package.json:42 | node dist/main | Starts the built API. |  |  |  | With NODE_ENV=production it refuses the placeholder secrets of the templates (src/auth/config/auth.config.ts:27). | not measured |  | `{"commands": [{"name": "npm run build", "at": "package.json:36"}], "files": [{"name": ".env", "at": "src/main.ts:1"}]}` |  |  |  | 3001 | env-example-relational:2 |  |  |  |  |
| starts | nestjs-boilerplate |  | startup.relational.dev.sh | . | npm, run, start:prod | project | dichiarato | startup.relational.dev.sh:7 | npm run start:prod | Starts the built API in the relational container. |  |  |  |  | not measured |  |  | `[{"root": ".", "argv": ["/opt/wait-for-it.sh", "postgres:5432"], "declared_in": "startup.relational.dev.sh:4"}, {"root": ".", "argv": ["npm", "run", "migration:run"], "declared_in": "startup.relational.dev.sh:5"}, {"root": ".", "argv": ["npm", "run", "seed:run:relational"], "declared_in": "startup.relational.dev.sh:6"}]` |  |  | 3001 | env-example-relational:2 |  |  |  |  |
| starts | nestjs-boilerplate |  | startup.document.dev.sh | . | npm, run, start:prod | project | dichiarato | startup.document.dev.sh:7 | npm run start:prod | Starts the built API in the document container. |  |  |  |  | not measured |  |  | `[{"root": ".", "argv": ["/opt/wait-for-it.sh", "mongo:27017"], "declared_in": "startup.document.dev.sh:4"}, {"root": ".", "argv": ["npm", "run", "seed:run:document"], "declared_in": "startup.document.dev.sh:6"}]` |  |  | 3001 | env-example-document:2 |  |  |  |  |
| starts | nestjs-boilerplate |  |  | . | npm, run, start:prod | project | dichiarato | Procfile:1 | web: npm run start:prod | The web process of the hosting platform: the built API. |  |  |  | The platform gives PORT (src/config/app.config.ts:75). | not measured |  |  |  |  |  |  |  |  |  |  |  |
| starts | nestjs-boilerplate |  | startup.relational.ci.sh | . | npm, run, start:prod, >, prod.log, 2>&1, & | project | dichiarato | startup.relational.ci.sh:7 | npm run start:prod > prod.log 2>&1 & | Starts the built API in the background of the CI container, with its log in a file. |  |  |  |  | not measured |  |  |  |  | yes | 3001 | startup.relational.ci.sh:9 |  | startup.document.ci.sh:6 |  |  |
| starts | nestjs-boilerplate |  | startup.relational.test.sh | . | npm, run, start:dev | project | dichiarato | startup.relational.test.sh:9 | npm run start:dev | Starts the API in the relational test container. |  |  |  |  | not measured |  |  | `[{"root": ".", "argv": ["/opt/wait-for-it.sh", "postgres:5432"], "declared_in": "startup.relational.test.sh:4"}, {"root": ".", "argv": ["/opt/wait-for-it.sh", "maildev:1080"], "declared_in": "startup.relational.test.sh:5"}, {"root": ".", "argv": ["npm", "install"], "declared_in": "startup.relational.test.sh:6"}, {"root": ".", "argv": ["npm", "run", "migration:run"], "declared_in": "startup.relational.test.sh:7"}, {"root": ".", "argv": ["npm", "run", "seed:run:relational"], "declared_in": "startup.relational.test.sh:8"}]` |  |  | 3001 | env-example-relational:2 |  | test/generators/startup.relational.test.sh:14 |  |  |
| starts | nestjs-boilerplate |  | startup.document.test.sh | . | npm, run, start:dev | project | dichiarato | startup.document.test.sh:8 | npm run start:dev | Starts the API in the document test container. |  |  |  |  | not measured |  |  | `[{"root": ".", "argv": ["/opt/wait-for-it.sh", "mongo:27017"], "declared_in": "startup.document.test.sh:4"}, {"root": ".", "argv": ["/opt/wait-for-it.sh", "maildev:1080"], "declared_in": "startup.document.test.sh:5"}, {"root": ".", "argv": ["npm", "install"], "declared_in": "startup.document.test.sh:6"}, {"root": ".", "argv": ["npm", "run", "seed:run:document"], "declared_in": "startup.document.test.sh:7"}]` |  |  | 3001 | env-example-document:2 |  |  |  |  |
| starts | nestjs-boilerplate |  |  | . | /opt/startup.relational.dev.sh | project | dichiarato | Dockerfile:22 | CMD ["/opt/startup.relational.dev.sh"] | The command of the relational image: migrations, seed and the built API. |  |  |  | Runs inside the container, from /usr/src/app. | not measured |  | `{"services": [{"name": "PostgreSQL", "at": "startup.relational.dev.sh:4"}]}` |  |  |  | 3001 | env-example-relational:2 |  |  |  |  |
| starts | nestjs-boilerplate |  |  | . | /opt/startup.document.dev.sh | project | dichiarato | document.Dockerfile:22 | CMD ["/opt/startup.document.dev.sh"] | The command of the document image: seed and the built API. |  |  |  | Runs inside the container, from /usr/src/app. | not measured |  | `{"services": [{"name": "MongoDB", "at": "startup.document.dev.sh:4"}]}` |  |  |  | 3001 | env-example-document:2 |  |  |  |  |
| starts | nestjs-boilerplate |  |  | . | /opt/startup.relational.test.sh | project | dichiarato | relational.test.Dockerfile:22 | CMD ["/opt/startup.relational.test.sh"] | The command of the relational test image: install, migrations, seed and the API in watch mode. |  |  |  | docker-compose.generators-relational.test.yaml mounts another script on the same path (line 41). | not measured |  | `{"services": [{"name": "PostgreSQL", "at": "startup.relational.test.sh:4"}, {"name": "MailDev", "at": "startup.relational.test.sh:5"}]}` |  |  |  | 3001 | env-example-relational:2 |  |  |  |  |
| starts | nestjs-boilerplate |  |  | . | /opt/startup.document.test.sh | project | dichiarato | document.test.Dockerfile:22 | CMD ["/opt/startup.document.test.sh"] | The command of the document test image: install, seed and the API in watch mode. |  |  |  | Runs inside the container, from /usr/src/app. | not measured |  | `{"services": [{"name": "MongoDB", "at": "startup.document.test.sh:4"}, {"name": "MailDev", "at": "startup.document.test.sh:5"}]}` |  |  |  | 3001 | env-example-document:2 |  |  |  |  |
| starts | nestjs-boilerplate |  |  | . | maildev | project | dichiarato | maildev.Dockerfile:5 | CMD maildev | The command of the MailDev image, the mail catcher of every stack. |  |  |  |  | not measured |  |  |  |  | yes | 1080 | docker-compose.yaml:18 |  |  | `[{"service": "web inbox", "port": 1080, "port_in": "docker-compose.yaml:18"}, {"service": "SMTP", "port": 1025, "port_in": "docker-compose.yaml:19"}]` |  |
| starts |  |  |  | . | docker, compose, up, -d | project | dichiarato | docs/installing-and-running.md:162 | docker compose up -d | Starts PostgreSQL, MailDev, Adminer and the API, migrated and seeded. |  |  | docker-compose.yaml:33 |  | not measured |  | `{"files": [{"name": ".env, a copy of env-example-relational", "at": "docs/installing-and-running.md:156"}], "tools": [{"name": "docker compose", "at": "docs/installing-and-running.md:162"}]}` | `[{"root": ".", "argv": ["cp", "env-example-relational", ".env"], "declared_in": "docs/installing-and-running.md:156"}]` | yes |  | 3001 | env-example-relational:2 |  |  | `[{"service": "api", "port": 3001, "port_in": "env-example-relational:2"}, {"service": "postgres", "port": 5432, "port_in": "env-example-relational:13"}, {"service": "maildev inbox", "port": 1080, "port_in": "env-example-relational:42"}, {"service": "maildev SMTP", "port": 1025, "port_in": "env-example-relational:34"}, {"service": "adminer", "port": 8080, "port_in": "docker-compose.yaml:25"}]` | yes |
| starts |  |  |  | . | docker, compose, -f, docker-compose.document.yaml, up, -d | project | dichiarato | docs/installing-and-running.md:195 | docker compose -f docker-compose.document.yaml up -d | Starts MongoDB, MailDev, Mongo Express and the API, seeded. |  |  | docker-compose.document.yaml:37 |  | not measured |  | `{"files": [{"name": ".env, a copy of env-example-document", "at": "docs/installing-and-running.md:189"}], "tools": [{"name": "docker compose", "at": "docs/installing-and-running.md:195"}]}` | `[{"root": ".", "argv": ["cp", "env-example-document", ".env"], "declared_in": "docs/installing-and-running.md:189"}]` | yes |  | 3001 | env-example-document:2 |  |  | `[{"service": "api", "port": 3001, "port_in": "env-example-document:2"}, {"service": "mongo", "port": 27017, "port_in": "env-example-document:12"}, {"service": "maildev inbox", "port": 1080, "port_in": "env-example-document:34"}, {"service": "maildev SMTP", "port": 1025, "port_in": "env-example-document:26"}, {"service": "mongo-express", "port": 8081, "port_in": "docker-compose.document.yaml:25"}]` | yes |
| starts |  |  | test/generators/run-crud-relational.sh | . | docker, compose, -f, $COMPOSE_FILE, --env-file, env-example-relational, -p, $COMPOSE_PROJECT, up, -d, --build | project | dichiarato | test/generators/run-crud-relational.sh:49 | --env-file env-example-relational | Starts the relational stack of the generator tests with the generated source. |  |  | docker-compose.generators-relational.test.yaml:30 |  | not measured |  |  |  | yes | yes | 3001 | docker-compose.generators-relational.test.yaml:37 |  |  |  |  |
| starts |  |  | test/generators/run-crud-document.sh | . | docker, compose, -f, $COMPOSE_FILE, --env-file, env-example-document, -p, $COMPOSE_PROJECT, up, -d, --build | project | dichiarato | test/generators/run-crud-document.sh:42 | --env-file env-example-document | Starts the document test stack with the generated source. |  |  | docker-compose.document.test.yaml:25 |  | not measured |  |  |  | yes | yes | 3001 | env-example-document:2 |  |  |  |  |
| builds | nestjs-boilerplate |  |  | . | nest, build | project | dichiarato | package.json:36 | "build": "nest build" | Compiles src to dist and copies the translations. |  |  | nest-cli.json:4 | npm runs the prebuild script first. | not measured |  |  | `[{"root": ".", "argv": ["rimraf", "dist"], "declared_in": "package.json:35"}]` |  |  |  |  |  |  |  |  |
| builds | nestjs-boilerplate |  |  | . | npm, run, build | project | dichiarato | Dockerfile:20 | RUN npm run build | Builds the API inside the image. |  |  |  |  | not measured |  |  |  |  |  |  |  |  | document.Dockerfile:20, relational.e2e.Dockerfile:20, document.e2e.Dockerfile:20 |  |  |
| builds | nestjs-boilerplate |  | test/generators/run-static.sh | . | npm, run, build | project | dichiarato | test/generators/run-static.sh:43 | npm run build | Builds the API with the generated source. |  |  |  |  | not measured |  |  |  |  |  |  |  |  | test/generators/run-crud-relational.sh:47, test/generators/run-crud-document.sh:40 |  |  |
| prepares | nestjs-boilerplate |  |  | . | npm, ci | ci | dichiarato | .github/workflows/cli.yml:17 | run: npm ci | Installs the locked dependencies. |  |  |  |  | not measured |  | `{"tools": [{"name": "node 24", "at": ".github/workflows/cli.yml:15"}]}` |  |  |  |  |  |  | .github/workflows/cli.yml:30, .github/workflows/cli.yml:43, .github/workflows/cli.yml:56 |  |  |
| prepares | nestjs-boilerplate |  |  | . | cd, /tmp/app, &&, npm, install | project | dichiarato | Dockerfile:7 | RUN cd /tmp/app && npm install | Installs the dependencies inside the image. |  |  |  |  | not measured |  |  |  |  | yes |  |  |  | document.Dockerfile:7, relational.test.Dockerfile:7, document.test.Dockerfile:7, relational.e2e.Dockerfile:7, document.e2e.Dockerfile:7 |  |  |
| prepares | nestjs-boilerplate |  | startup.relational.test.sh | . | npm, install | project | dichiarato | startup.relational.test.sh:6 | npm install | Installs the dependencies when a test container starts. |  |  |  | The documentation writes the same words for a local install (docs/installing-and-running.md:48 and 113). | not measured |  |  |  |  |  |  |  |  | startup.document.test.sh:6, test/generators/startup.relational.test.sh:6 |  |  |
| prepares | nestjs-boilerplate |  |  | . | apk, add, --no-cache, bash | project | dichiarato | Dockerfile:3 | apk add --no-cache bash | Installs bash inside the image, for the start scripts. |  |  |  |  | not measured |  |  |  |  |  |  |  |  | document.Dockerfile:3, relational.test.Dockerfile:3, document.test.Dockerfile:3, relational.e2e.Dockerfile:3, document.e2e.Dockerfile:3 |  |  |
| prepares | nestjs-boilerplate |  |  | . | npm, i, -g, @nestjs/cli, typescript, ts-node | project | dichiarato | Dockerfile:4 | npm i -g @nestjs/cli typescript ts-node | Installs the Nest and TypeScript command lines inside the image. |  |  |  |  | not measured |  |  |  |  |  |  |  |  | document.Dockerfile:4, relational.test.Dockerfile:4, document.test.Dockerfile:4, relational.e2e.Dockerfile:4, document.e2e.Dockerfile:4 |  |  |
| prepares | nestjs-boilerplate |  |  | . | cp, -a, /tmp/app/node_modules, /usr/src/app | project | dichiarato | Dockerfile:10 | cp -a /tmp/app/node_modules /usr/src/app | Puts the installed dependencies beside the source inside the image. |  |  |  |  | not measured |  |  |  |  |  |  |  |  | document.Dockerfile:10, relational.e2e.Dockerfile:10, document.e2e.Dockerfile:10 |  |  |
| prepares | nestjs-boilerplate |  |  | . | if, [, !, -f, .env, ];, then, cp, env-example-relational, .env;, fi | project | dichiarato | Dockerfile:19 | cp env-example-relational .env | Gives the relational image the template as its .env, where there is none. |  |  |  |  | not measured |  |  |  |  | yes |  |  |  |  |  |  |
| prepares | nestjs-boilerplate |  |  | . | if, [, !, -f, .env, ];, then, cp, env-example-document, .env;, fi | project | dichiarato | document.Dockerfile:19 | cp env-example-document .env | Gives the document image the template as its .env, where there is none. |  |  |  |  | not measured |  |  |  |  | yes |  |  |  |  |  |  |
| prepares | nestjs-boilerplate |  |  | . | echo, "", >, .env | project | dichiarato | relational.e2e.Dockerfile:19 | echo "" > .env | Gives the test and CI images an empty .env: the variables come from the env_file of the compose file. |  |  |  |  | not measured |  |  |  |  | yes |  |  |  | document.e2e.Dockerfile:19, relational.test.Dockerfile:20, document.test.Dockerfile:20 |  |  |
| prepares | nestjs-boilerplate |  |  | . | npm, i, -g, maildev@2.0.5 | project | dichiarato | maildev.Dockerfile:3 | npm i -g maildev@2.0.5 | Installs MailDev inside its image. |  |  |  |  | not measured |  |  |  |  |  |  |  |  |  |  |  |
| prepares | nestjs-boilerplate |  |  | . | docker, compose, up, -d, postgres, adminer, maildev | project | dichiarato | docs/installing-and-running.md:42 | docker compose up -d postgres adminer maildev | Starts the services the API needs on PostgreSQL, when it runs outside a container. |  |  | docker-compose.yaml:2 |  | not measured |  | `{"tools": [{"name": "docker compose", "at": "docs/installing-and-running.md:42"}], "files": [{"name": ".env, a copy of env-example-relational", "at": "docs/installing-and-running.md:32"}]}` |  |  |  |  |  |  |  |  | yes |
| prepares | nestjs-boilerplate |  |  | . | docker, compose, -f, docker-compose.document.yaml, up, -d, mongo, mongo-express, maildev | project | dichiarato | docs/installing-and-running.md:107 | up -d mongo mongo-express maildev | Starts the services the API needs on MongoDB, when it runs outside a container. |  |  | docker-compose.document.yaml:10 |  | not measured |  | `{"tools": [{"name": "docker compose", "at": "docs/installing-and-running.md:107"}], "files": [{"name": ".env, a copy of env-example-document", "at": "docs/installing-and-running.md:99"}]}` |  |  |  |  |  |  |  |  | yes |
| prepares | nestjs-boilerplate |  |  | . | cp, env-example-relational, .env | project | dichiarato | docs/installing-and-running.md:32 | cp env-example-relational .env | Makes the file of the variables for the relational variant. |  |  |  |  | not measured |  |  |  |  |  |  |  |  | docs/installing-and-running.md:156 |  | yes |
| prepares | nestjs-boilerplate |  |  | . | cp, env-example-document, .env | project | dichiarato | docs/installing-and-running.md:99 | cp env-example-document .env | Makes the file of the variables for the document variant. |  |  |  |  | not measured |  |  |  |  |  |  |  |  | docs/installing-and-running.md:189 |  | yes |
| prepares | nestjs-boilerplate |  |  | . | npm, run, typeorm, --, --dataSource=src/database/data-source.ts, migration:run | project | dichiarato | package.json:13 | "migration:run" | Applies the migrations to PostgreSQL. |  |  | src/database/data-source.ts:4 |  | not measured |  | `{"services": [{"name": "PostgreSQL", "at": "docker-compose.yaml:3"}], "env": [{"name": "DATABASE_TYPE", "at": "src/database/data-source.ts:5"}, {"name": "DATABASE_HOST", "at": "src/database/data-source.ts:7"}, {"name": "DATABASE_PORT", "at": "src/database/data-source.ts:8"}, {"name": "DATABASE_USERNAME", "at": "src/database/data-source.ts:11"}, {"name": "DATABASE_PASSWORD", "at": "src/database/data-source.ts:12"}, {"name": "DATABASE_NAME", "at": "src/database/data-source.ts:13"}], "files": [{"name": ".env, which env-cmd loads (it may be empty)", "at": "package.json:9"}]}` |  |  |  |  |  |  |  |  |  |
| prepares | nestjs-boilerplate |  | startup.relational.dev.sh | . | npm, run, migration:run | project | dichiarato | startup.relational.dev.sh:5 | npm run migration:run | Applies the migrations when a relational container starts. |  |  |  |  | not measured |  |  |  |  |  |  |  |  | startup.relational.ci.sh:5, startup.relational.test.sh:7, test/generators/startup.relational.test.sh:9, test/generators/startup.relational.test.sh:12 |  |  |
| prepares | nestjs-boilerplate |  |  | . | npm, run, typeorm, --, --dataSource=src/database/data-source.ts, migration:generate | project | dichiarato | package.json:10 | "migration:generate" | Writes a migration with the differences between the entities and the schema. |  |  | src/database/data-source.ts:4 | It takes the path of the new migration as its argument; npm then runs lint with --fix (package.json:11). | not measured |  | `{"services": [{"name": "PostgreSQL", "at": "docker-compose.yaml:3"}], "env": [{"name": "DATABASE_TYPE", "at": "src/database/data-source.ts:5"}, {"name": "DATABASE_HOST", "at": "src/database/data-source.ts:7"}, {"name": "DATABASE_PORT", "at": "src/database/data-source.ts:8"}, {"name": "DATABASE_USERNAME", "at": "src/database/data-source.ts:11"}, {"name": "DATABASE_PASSWORD", "at": "src/database/data-source.ts:12"}, {"name": "DATABASE_NAME", "at": "src/database/data-source.ts:13"}], "files": [{"name": ".env, which env-cmd loads (it may be empty)", "at": "package.json:9"}]}` |  |  |  |  |  |  |  |  |  |
| prepares | nestjs-boilerplate |  | test/generators/startup.relational.test.sh | . | npm, run, migration:generate, --, src/database/migrations/GeneratorE2E | project | dichiarato | test/generators/startup.relational.test.sh:11 | migrations/GeneratorE2E | Writes the migration of the generated resources, in the container of the generator tests. |  |  |  |  | not measured |  |  | `[{"root": ".", "argv": ["npm", "run", "migration:run"], "declared_in": "test/generators/startup.relational.test.sh:9"}]` |  |  |  |  |  |  |  |  |
| prepares | nestjs-boilerplate |  |  | . | ts-node, -r, tsconfig-paths/register, ./src/database/seeds/relational/run-seed.ts | project | dichiarato | package.json:33 | ./src/database/seeds/relational/run-seed.ts | Seeds the roles, the statuses, an administrator and a user in PostgreSQL. |  |  |  |  | not measured |  | `{"services": [{"name": "PostgreSQL", "at": "docker-compose.yaml:3"}], "env": [{"name": "DATABASE_TYPE", "at": "src/database/config/database.config.ts:22"}, {"name": "DATABASE_HOST", "at": "src/database/config/database.config.ts:26"}, {"name": "DATABASE_PORT", "at": "src/database/config/database.config.ts:32"}, {"name": "DATABASE_USERNAME", "at": "src/database/config/database.config.ts:44"}, {"name": "DATABASE_PASSWORD", "at": "src/database/config/database.config.ts:36"}, {"name": "DATABASE_NAME", "at": "src/database/config/database.config.ts:40"}], "commands": [{"name": "npm run migration:run", "at": "startup.relational.dev.sh:5"}], "files": [{"name": ".env", "at": "src/database/seeds/relational/seed.module.ts:21"}]}` |  |  |  |  |  |  |  |  |  |
| prepares | nestjs-boilerplate |  | startup.relational.dev.sh | . | npm, run, seed:run:relational | project | dichiarato | startup.relational.dev.sh:6 | npm run seed:run:relational | Seeds PostgreSQL when a relational container starts. |  |  |  |  | not measured |  |  |  |  |  |  |  |  | startup.relational.ci.sh:6, startup.relational.test.sh:8, test/generators/startup.relational.test.sh:13 |  |  |
| prepares | nestjs-boilerplate |  |  | . | ts-node, -r, tsconfig-paths/register, ./src/database/seeds/document/run-seed.ts | project | dichiarato | package.json:34 | ./src/database/seeds/document/run-seed.ts | Seeds an administrator and a user in MongoDB. |  |  |  |  | not measured |  | `{"services": [{"name": "MongoDB", "at": "docker-compose.document.yaml:11"}], "env": [{"name": "DATABASE_URL", "at": "src/database/mongoose-config.service.ts:16"}, {"name": "DATABASE_USERNAME", "at": "src/database/mongoose-config.service.ts:18"}, {"name": "DATABASE_PASSWORD", "at": "src/database/mongoose-config.service.ts:19"}, {"name": "DATABASE_NAME", "at": "src/database/mongoose-config.service.ts:17"}], "files": [{"name": ".env", "at": "src/database/seeds/document/seed.module.ts:17"}]}` |  |  |  |  |  |  |  |  |  |
| prepares | nestjs-boilerplate |  | startup.document.dev.sh | . | npm, run, seed:run:document | project | dichiarato | startup.document.dev.sh:6 | npm run seed:run:document | Seeds MongoDB when a document container starts. |  |  |  |  | not measured |  |  |  |  |  |  |  |  | startup.document.ci.sh:5, startup.document.test.sh:7 |  |  |
| prepares | nestjs-boilerplate |  |  | . | echo, '', >, .env, &&, npm, run, migration:run, &&, npm, run, seed:run:relational | project | dichiarato | Procfile:2 | release: echo '' > .env | The release process of the hosting platform: an empty .env, migrations and seed. |  |  |  |  | not measured |  |  |  |  | yes |  |  |  |  |  |  |
| prepares | nestjs-boilerplate |  |  | . | ts-node, -r, tsconfig-paths/register, ./.install-scripts/index.ts, &&, npm, install, &&, npm, run, lint, --, --fix | project | dichiarato | package.json:32 | "app:config" | Asks which database and sign-in providers to keep and removes the rest from the source. |  |  |  | Once, on a new project made from the template; it changes the tracked source and removes itself. | not measured | yes |  |  |  | yes |  |  |  |  |  |  |
| prepares | nestjs-boilerplate |  |  | . | is-ci, \|\|, husky | project | dichiarato | package.json:55 | is-ci \|\| husky | Installs the git hooks after an install, outside a CI. |  |  |  |  | not measured |  |  |  |  | yes |  |  |  |  |  |  |
| prepares | nestjs-boilerplate |  | test/generators/run-static.sh | . | run_matrix, $VARIANT | project | dichiarato | test/generators/run-static.sh:40 | run_matrix "$VARIANT" | Runs the generators of the tested variant: three resources and their properties. |  |  | test/generators/_matrix.sh:6 | A shell function of test/generators/_matrix.sh, sourced by the script. | not measured |  |  |  |  | yes |  |  |  |  |  |  |
| prepares | nestjs-boilerplate |  | test/generators/run-crud-relational.sh | . | run_matrix, relational | project | dichiarato | test/generators/run-crud-relational.sh:42 | run_matrix relational | Runs the relational generators for the CRUD suite. |  |  | test/generators/_matrix.sh:6 |  | not measured |  |  |  |  | yes |  |  |  |  |  |  |
| prepares | nestjs-boilerplate |  | test/generators/run-crud-document.sh | . | run_matrix, document | project | dichiarato | test/generators/run-crud-document.sh:37 | run_matrix document | Runs the document generators for the CRUD suite. |  |  | test/generators/_matrix.sh:6 |  | not measured |  |  |  |  | yes |  |  |  |  |  |  |
| debug | nestjs-boilerplate |  |  | . | nest, start, --debug, --watch | project | dichiarato | package.json:41 | nest start --debug --watch | Starts the API in watch mode with the Node inspector open. |  |  |  |  | not measured |  | `{"files": [{"name": ".env", "at": "src/app.module.ts:59"}]}` |  |  |  |  |  |  |  |  |  |
| debug | nestjs-boilerplate |  |  | . | node, --inspect-brk, -r, tsconfig-paths/register, -r, ts-node/register, node_modules/.bin/jest, --runInBand | project | dichiarato | package.json:47 | node --inspect-brk -r tsconfig-paths/register | Runs the unit tests under the Node inspector, stopped at the first line. |  |  | package.json:141 | No unit test is in the checkout. | not measured | yes |  |  |  |  |  |  |  |  |  |  |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in | feature |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| NODE_ENV | The environment: with production the placeholder secrets are refused and the queries are not logged. | no | nestjs-boilerplate | starts, prepares | src/config/app.config.ts:60, src/auth/config/auth.config.ts:27, src/database/data-source.ts:17 | no | src/config/app.config.ts:60 | `[{"where": "template", "at": "env-example-relational:1", "how": "literal"}, {"where": "template", "at": "env-example-document:1", "how": "literal"}]` |  |
| APP_PORT | The port of the API; the end-to-end tests build their address from it without a default. | no | nestjs-boilerplate | starts, tests | src/config/app.config.ts:73, test/utils/constants.ts:1, docker-compose.yaml:38, docker-compose.document.yaml:42 | yes | src/config/app.config.ts:77 | `[{"where": "template", "at": "env-example-relational:2", "how": "literal"}, {"where": "template", "at": "env-example-document:2", "how": "literal"}]` |  |
| PORT | The port of the API where APP_PORT is missing, as a hosting platform gives it. | no | nestjs-boilerplate | starts | src/config/app.config.ts:75 | no | src/config/app.config.ts:77 |  |  |
| PWD | The working directory of the shell, under which the mail templates are read. | no | nestjs-boilerplate | starts | src/config/app.config.ts:62 | no | src/config/app.config.ts:62 |  |  |
| APP_NAME | The name of the application, answered at the root address and written in the e-mails. | no | nestjs-boilerplate | starts | src/config/app.config.ts:61 | no | src/config/app.config.ts:61 | `[{"where": "template", "at": "env-example-relational:3", "how": "literal"}, {"where": "template", "at": "env-example-document:3", "how": "literal"}]` |  |
| API_PREFIX | The prefix of the routes; the tests write it as api. | no | nestjs-boilerplate | starts | src/config/app.config.ts:78 | no | src/config/app.config.ts:78 | `[{"where": "template", "at": "env-example-relational:4", "how": "literal"}, {"where": "template", "at": "env-example-document:4", "how": "literal"}]` |  |
| APP_FALLBACK_LANGUAGE | The language of the texts where the request names none. | no | nestjs-boilerplate | starts | src/config/app.config.ts:79 | no | src/config/app.config.ts:79 | `[{"where": "template", "at": "env-example-relational:5", "how": "literal"}, {"where": "template", "at": "env-example-document:5", "how": "literal"}]` |  |
| APP_HEADER_LANGUAGE | The header that carries the language of the request. | no | nestjs-boilerplate | starts | src/config/app.config.ts:80, src/main.ts:62 | no | src/config/app.config.ts:80 | `[{"where": "template", "at": "env-example-relational:6", "how": "literal"}, {"where": "template", "at": "env-example-document:6", "how": "literal"}]` |  |
| FRONTEND_DOMAIN | The address of the front end in the links of the e-mails, and the allowed origin where APP_CORS_ORIGINS is missing; without it no e-mail can be composed (src/mail/mail.service.ts:35). | no | nestjs-boilerplate | starts | src/config/app.config.ts:63, src/config/app.config.ts:67 | no |  | `[{"where": "template", "at": "env-example-relational:7", "how": "literal"}, {"where": "template", "at": "env-example-document:7", "how": "literal"}]` | outgoing e-mail |
| BACKEND_DOMAIN | The address of the API in the paths of the files of the local driver. | no | nestjs-boilerplate | starts | src/config/app.config.ts:64 | no | src/config/app.config.ts:64 | `[{"where": "template", "at": "env-example-relational:8", "how": "literal"}, {"where": "template", "at": "env-example-document:8", "how": "literal"}]` |  |
| APP_CORS_ORIGINS | The origins a browser may call the API from. | no | nestjs-boilerplate | starts | src/config/app.config.ts:66 | no | src/config/app.config.ts:68 | `[{"where": "template", "at": "env-example-relational:9", "how": "literal"}, {"where": "template", "at": "env-example-document:9", "how": "literal"}]` |  |
| DATABASE_TYPE | The persistence: mongodb for the document one, postgres for the relational one. | no | nestjs-boilerplate | starts, prepares | src/database/config/database.config.ts:79, src/database/data-source.ts:5 | yes |  | `[{"where": "template", "at": "env-example-relational:11", "how": "literal"}, {"where": "template", "at": "env-example-document:11", "how": "literal"}]` |  |
| DATABASE_HOST | The host of PostgreSQL; required where DATABASE_URL is empty (src/database/config/database.config.ts:24). | no | nestjs-boilerplate | starts, prepares | src/database/config/database.config.ts:82, src/database/data-source.ts:7 | yes |  | `[{"where": "template", "at": "env-example-relational:12", "how": "literal"}]` |  |
| DATABASE_PORT | The port of the database, published by the development compose files; required where DATABASE_URL is empty (src/database/config/database.config.ts:28). | no | nestjs-boilerplate | starts, prepares | src/database/config/database.config.ts:83, src/database/data-source.ts:8, docker-compose.yaml:5, docker-compose.document.yaml:19 | yes | src/database/config/database.config.ts:85 | `[{"where": "template", "at": "env-example-relational:13", "how": "literal"}, {"where": "template", "at": "env-example-document:12", "how": "literal"}]` |  |
| DATABASE_USERNAME | The user of the database, which the compose files create; required where DATABASE_URL is empty (src/database/config/database.config.ts:42). | no | nestjs-boilerplate | starts, prepares | src/database/config/database.config.ts:88, src/database/data-source.ts:11 | yes |  | `[{"where": "template", "at": "env-example-relational:14", "how": "literal"}, {"where": "template", "at": "env-example-document:13", "how": "literal"}]` |  |
| DATABASE_PASSWORD | The password of the database; required where DATABASE_URL is empty (src/database/config/database.config.ts:34). | yes | nestjs-boilerplate | starts, prepares | src/database/config/database.config.ts:86, src/database/data-source.ts:12 | yes |  | `[{"where": "template", "at": "env-example-relational:15", "how": "literal"}, {"where": "template", "at": "env-example-document:14", "how": "literal"}]` |  |
| DATABASE_NAME | The name of the database; required where DATABASE_URL is empty (src/database/config/database.config.ts:38). | no | nestjs-boilerplate | starts, prepares | src/database/config/database.config.ts:87, src/database/data-source.ts:13 | yes |  | `[{"where": "template", "at": "env-example-relational:16", "how": "literal"}, {"where": "template", "at": "env-example-document:15", "how": "literal"}]` |  |
| DATABASE_URL | The address of the database: the only address the document variant uses (src/database/mongoose-config.service.ts:16), empty in the relational one, where it stands for host, port and credentials. | yes | nestjs-boilerplate | starts, prepares | src/database/config/database.config.ts:80, src/database/data-source.ts:6 | yes |  | `[{"where": "template", "at": "env-example-relational:24", "how": "empty"}, {"where": "template", "at": "env-example-document:16", "how": "literal"}]` |  |
| DATABASE_SYNCHRONIZE | With true TypeORM changes the schema at start. | no | nestjs-boilerplate | starts, prepares | src/database/config/database.config.ts:89, src/database/data-source.ts:14 | no |  | `[{"where": "template", "at": "env-example-relational:17", "how": "literal"}]` | schema synchronisation by TypeORM |
| DATABASE_MAX_CONNECTIONS | The size of the pool of connections to PostgreSQL. | no | nestjs-boilerplate | starts, prepares | src/database/config/database.config.ts:90, src/database/data-source.ts:28 | no | src/database/config/database.config.ts:92 | `[{"where": "template", "at": "env-example-relational:18", "how": "literal"}]` |  |
| DATABASE_SSL_ENABLED | With true the connection to PostgreSQL uses TLS. | no | nestjs-boilerplate | starts, prepares | src/database/config/database.config.ts:93, src/database/data-source.ts:32 | no |  | `[{"where": "template", "at": "env-example-relational:19", "how": "literal"}]` | TLS to PostgreSQL |
| DATABASE_REJECT_UNAUTHORIZED | With true the certificate of PostgreSQL is verified. | no | nestjs-boilerplate | starts, prepares | src/database/config/database.config.ts:94, src/database/data-source.ts:35 | no |  | `[{"where": "template", "at": "env-example-relational:20", "how": "literal"}]` | verification of the database's certificate |
| DATABASE_CA | The certificate authority of PostgreSQL. | no | nestjs-boilerplate | starts, prepares | src/database/config/database.config.ts:95, src/database/data-source.ts:36 | no |  | `[{"where": "template", "at": "env-example-relational:21", "how": "empty"}]` | TLS to PostgreSQL |
| DATABASE_KEY | The client key for PostgreSQL. | yes | nestjs-boilerplate | starts, prepares | src/database/config/database.config.ts:96, src/database/data-source.ts:37 | no |  | `[{"where": "template", "at": "env-example-relational:22", "how": "empty"}]` | TLS to PostgreSQL |
| DATABASE_CERT | The client certificate for PostgreSQL. | no | nestjs-boilerplate | starts, prepares | src/database/config/database.config.ts:97, src/database/data-source.ts:38 | no |  | `[{"where": "template", "at": "env-example-relational:23", "how": "empty"}]` | TLS to PostgreSQL |
| FILE_DRIVER | Where uploads go: local, s3 or s3-presigned. The code has a default, but the validation before it refuses a missing value (src/files/config/file.config.ts:8). | no | nestjs-boilerplate | starts | src/files/config/file.config.ts:41 | yes | src/files/config/file.config.ts:41 | `[{"where": "template", "at": "env-example-relational:27", "how": "literal"}, {"where": "template", "at": "env-example-document:19", "how": "literal"}]` |  |
| ACCESS_KEY_ID | The access key of AWS, for the S3 drivers. | yes | nestjs-boilerplate | starts | src/files/config/file.config.ts:42 | no |  | `[{"where": "template", "at": "env-example-relational:28", "how": "empty"}, {"where": "template", "at": "env-example-document:20", "how": "empty"}]` | file storage on S3 |
| SECRET_ACCESS_KEY | The secret key of AWS, for the S3 drivers. | yes | nestjs-boilerplate | starts | src/files/config/file.config.ts:43 | no |  | `[{"where": "template", "at": "env-example-relational:29", "how": "empty"}, {"where": "template", "at": "env-example-document:21", "how": "empty"}]` | file storage on S3 |
| AWS_S3_REGION | The region of the bucket. | no | nestjs-boilerplate | starts | src/files/config/file.config.ts:45 | no |  | `[{"where": "template", "at": "env-example-relational:30", "how": "empty"}, {"where": "template", "at": "env-example-document:22", "how": "empty"}]` | file storage on S3 |
| AWS_DEFAULT_S3_BUCKET | The bucket of the uploads. | no | nestjs-boilerplate | starts | src/files/config/file.config.ts:44 | no |  | `[{"where": "template", "at": "env-example-relational:31", "how": "empty"}, {"where": "template", "at": "env-example-document:23", "how": "empty"}]` | file storage on S3 |
| MAIL_HOST | The host of the mail server; the tests read the inbox of MailDev on the same host. | no | nestjs-boilerplate | starts, tests | src/mail/config/mail.config.ts:54, test/utils/constants.ts:6 | yes |  | `[{"where": "template", "at": "env-example-relational:33", "how": "literal"}, {"where": "template", "at": "env-example-document:25", "how": "literal"}]` |  |
| MAIL_PORT | The port of the mail server, published by the development compose files. | no | nestjs-boilerplate | starts | src/mail/config/mail.config.ts:53, docker-compose.yaml:19, docker-compose.document.yaml:8 | no | src/mail/config/mail.config.ts:53 | `[{"where": "template", "at": "env-example-relational:34", "how": "literal"}, {"where": "template", "at": "env-example-document:26", "how": "literal"}]` |  |
| MAIL_USER | The user of the mail server. | no | nestjs-boilerplate | starts | src/mail/config/mail.config.ts:55 | no |  | `[{"where": "template", "at": "env-example-relational:35", "how": "empty"}, {"where": "template", "at": "env-example-document:27", "how": "empty"}]` | authentication at the mail server |
| MAIL_PASSWORD | The password of the mail server. | yes | nestjs-boilerplate | starts | src/mail/config/mail.config.ts:56 | no |  | `[{"where": "template", "at": "env-example-relational:36", "how": "empty"}, {"where": "template", "at": "env-example-document:28", "how": "empty"}]` | authentication at the mail server |
| MAIL_IGNORE_TLS | Whether the mail connection ignores TLS. | no | nestjs-boilerplate | starts | src/mail/config/mail.config.ts:59 | yes |  | `[{"where": "template", "at": "env-example-relational:37", "how": "literal"}, {"where": "template", "at": "env-example-document:29", "how": "literal"}]` |  |
| MAIL_SECURE | Whether the mail connection starts with TLS. | no | nestjs-boilerplate | starts | src/mail/config/mail.config.ts:60 | yes |  | `[{"where": "template", "at": "env-example-relational:38", "how": "literal"}, {"where": "template", "at": "env-example-document:30", "how": "literal"}]` |  |
| MAIL_REQUIRE_TLS | Whether the mail connection must use TLS. | no | nestjs-boilerplate | starts | src/mail/config/mail.config.ts:61 | yes |  | `[{"where": "template", "at": "env-example-relational:39", "how": "literal"}, {"where": "template", "at": "env-example-document:31", "how": "literal"}]` |  |
| MAIL_DEFAULT_EMAIL | The sender's address. | no | nestjs-boilerplate | starts | src/mail/config/mail.config.ts:57 | yes |  | `[{"where": "template", "at": "env-example-relational:40", "how": "literal"}, {"where": "template", "at": "env-example-document:32", "how": "literal"}]` |  |
| MAIL_DEFAULT_NAME | The sender's name. | no | nestjs-boilerplate | starts | src/mail/config/mail.config.ts:58 | yes |  | `[{"where": "template", "at": "env-example-relational:41", "how": "literal"}, {"where": "template", "at": "env-example-document:33", "how": "literal"}]` |  |
| MAIL_CLIENT_PORT | The port of the inbox of MailDev, which the tests read and the development compose files publish. | no | nestjs-boilerplate | tests, starts | test/utils/constants.ts:7, docker-compose.yaml:18, docker-compose.document.yaml:7 | yes |  | `[{"where": "template", "at": "env-example-relational:42", "how": "literal"}, {"where": "template", "at": "env-example-document:34", "how": "literal"}]` |  |
| AUTH_JWT_SECRET | The key that signs the access tokens; the template's placeholder is refused in production. | yes | nestjs-boilerplate | starts | src/auth/config/auth.config.ts:69 | yes |  | `[{"where": "template", "at": "env-example-relational:44", "how": "literal"}, {"where": "template", "at": "env-example-document:36", "how": "literal"}]` |  |
| AUTH_JWT_TOKEN_EXPIRES_IN | How long an access token lasts. | no | nestjs-boilerplate | starts | src/auth/config/auth.config.ts:70 | yes |  | `[{"where": "template", "at": "env-example-relational:45", "how": "literal"}, {"where": "template", "at": "env-example-document:37", "how": "literal"}]` |  |
| AUTH_REFRESH_SECRET | The key that signs the refresh tokens; the template's placeholder is refused in production. | yes | nestjs-boilerplate | starts | src/auth/config/auth.config.ts:71 | yes |  | `[{"where": "template", "at": "env-example-relational:46", "how": "literal"}, {"where": "template", "at": "env-example-document:38", "how": "literal"}]` |  |
| AUTH_REFRESH_TOKEN_EXPIRES_IN | How long a refresh token lasts. | no | nestjs-boilerplate | starts | src/auth/config/auth.config.ts:72 | yes |  | `[{"where": "template", "at": "env-example-relational:47", "how": "literal"}, {"where": "template", "at": "env-example-document:39", "how": "literal"}]` |  |
| AUTH_FORGOT_SECRET | The key that signs the password reset links; the template's placeholder is refused in production. | yes | nestjs-boilerplate | starts | src/auth/config/auth.config.ts:73 | yes |  | `[{"where": "template", "at": "env-example-relational:48", "how": "literal"}, {"where": "template", "at": "env-example-document:40", "how": "literal"}]` |  |
| AUTH_FORGOT_TOKEN_EXPIRES_IN | How long a password reset link lasts. | no | nestjs-boilerplate | starts | src/auth/config/auth.config.ts:74 | yes |  | `[{"where": "template", "at": "env-example-relational:49", "how": "literal"}, {"where": "template", "at": "env-example-document:41", "how": "literal"}]` |  |
| AUTH_CONFIRM_EMAIL_SECRET | The key that signs the e-mail confirmation links; the template's placeholder is refused in production. | yes | nestjs-boilerplate | starts | src/auth/config/auth.config.ts:75 | yes |  | `[{"where": "template", "at": "env-example-relational:50", "how": "literal"}, {"where": "template", "at": "env-example-document:42", "how": "literal"}]` |  |
| AUTH_CONFIRM_EMAIL_TOKEN_EXPIRES_IN | How long an e-mail confirmation link lasts. | no | nestjs-boilerplate | starts | src/auth/config/auth.config.ts:77 | yes |  | `[{"where": "template", "at": "env-example-relational:51", "how": "literal"}, {"where": "template", "at": "env-example-document:43", "how": "literal"}]` |  |
| AUTH_UNIFORM_ERRORS | With true the sign-in and the password reset answer alike for a known and an unknown e-mail. | no | nestjs-boilerplate | starts | src/auth/config/auth.config.ts:78 | no |  | `[{"where": "template", "at": "env-example-relational:52", "how": "literal"}, {"where": "template", "at": "env-example-document:44", "how": "literal"}]` | errors that do not reveal whether an e-mail is registered |
| FACEBOOK_APP_ID | The id of the Facebook app the access token must belong to. | no | nestjs-boilerplate | starts | src/auth-facebook/config/facebook.config.ts:21 | no |  | `[{"where": "template", "at": "env-example-relational:54", "how": "empty"}, {"where": "template", "at": "env-example-document:46", "how": "empty"}]` | sign-in with Facebook |
| FACEBOOK_APP_SECRET | The secret of the Facebook app, to check an access token. | yes | nestjs-boilerplate | starts | src/auth-facebook/config/facebook.config.ts:22 | no |  | `[{"where": "template", "at": "env-example-relational:55", "how": "empty"}, {"where": "template", "at": "env-example-document:47", "how": "empty"}]` | sign-in with Facebook |
| GOOGLE_CLIENT_ID | The client id the Google ID token must be for. | no | nestjs-boilerplate | starts | src/auth-google/config/google.config.ts:21 | no |  | `[{"where": "template", "at": "env-example-relational:57", "how": "empty"}, {"where": "template", "at": "env-example-document:49", "how": "empty"}]` | sign-in with Google |
| GOOGLE_CLIENT_SECRET | The client secret given to Google's library. | yes | nestjs-boilerplate | starts | src/auth-google/config/google.config.ts:22 | no |  | `[{"where": "template", "at": "env-example-relational:58", "how": "empty"}, {"where": "template", "at": "env-example-document:50", "how": "empty"}]` | sign-in with Google |
| APPLE_APP_AUDIENCE | The app ids the Apple ID token must be for, as a JSON list. | no | nestjs-boilerplate | starts | src/auth-apple/config/apple.config.ts:17 | no | src/auth-apple/config/apple.config.ts:17 | `[{"where": "template", "at": "env-example-relational:60", "how": "literal"}, {"where": "template", "at": "env-example-document:52", "how": "literal"}]` | sign-in with Apple |
| POSTGRES_USER | The user the PostgreSQL container creates, from DATABASE_USERNAME. | no |  | starts, tests | docker-compose.yaml:9 | no |  | `[{"where": "compose", "at": "docker-compose.yaml:9", "how": "reference"}, {"where": "compose", "at": "docker-compose.relational.test.yaml:7", "how": "reference"}, {"where": "compose", "at": "docker-compose.relational.ci.yaml:7", "how": "reference"}, {"where": "compose", "at": "docker-compose.generators-relational.test.yaml:18", "how": "reference"}]` |  |
| POSTGRES_PASSWORD | The password of the user the PostgreSQL container creates, from DATABASE_PASSWORD. | yes |  | starts, tests | docker-compose.yaml:10 | yes |  | `[{"where": "compose", "at": "docker-compose.yaml:10", "how": "reference"}, {"where": "compose", "at": "docker-compose.relational.test.yaml:8", "how": "reference"}, {"where": "compose", "at": "docker-compose.relational.ci.yaml:8", "how": "reference"}, {"where": "compose", "at": "docker-compose.generators-relational.test.yaml:19", "how": "reference"}]` |  |
| POSTGRES_DB | The database the PostgreSQL container creates, from DATABASE_NAME. | no |  | starts, tests | docker-compose.yaml:11 | no |  | `[{"where": "compose", "at": "docker-compose.yaml:11", "how": "reference"}, {"where": "compose", "at": "docker-compose.relational.test.yaml:9", "how": "reference"}, {"where": "compose", "at": "docker-compose.relational.ci.yaml:9", "how": "reference"}, {"where": "compose", "at": "docker-compose.generators-relational.test.yaml:20", "how": "reference"}]` |  |
| MONGO_INITDB_ROOT_USERNAME | The root user the MongoDB container creates, from DATABASE_USERNAME. | no |  | starts, tests | docker-compose.document.yaml:14 | no |  | `[{"where": "compose", "at": "docker-compose.document.yaml:14", "how": "reference"}, {"where": "compose", "at": "docker-compose.document.test.yaml:6", "how": "reference"}, {"where": "compose", "at": "docker-compose.document.ci.yaml:6", "how": "reference"}]` |  |
| MONGO_INITDB_ROOT_PASSWORD | The password of the root user of the MongoDB container, from DATABASE_PASSWORD. | yes |  | starts, tests | docker-compose.document.yaml:15 | no |  | `[{"where": "compose", "at": "docker-compose.document.yaml:15", "how": "reference"}, {"where": "compose", "at": "docker-compose.document.test.yaml:7", "how": "reference"}, {"where": "compose", "at": "docker-compose.document.ci.yaml:7", "how": "reference"}]` |  |
| ME_CONFIG_BASICAUTH_USERNAME | The user Mongo Express asks for, from DATABASE_USERNAME. | no |  | starts | docker-compose.document.yaml:27 | no |  | `[{"where": "compose", "at": "docker-compose.document.yaml:27", "how": "reference"}]` |  |
| ME_CONFIG_BASICAUTH_PASSWORD | The password Mongo Express asks for, from DATABASE_PASSWORD. | yes |  | starts | docker-compose.document.yaml:28 | no |  | `[{"where": "compose", "at": "docker-compose.document.yaml:28", "how": "reference"}]` |  |
| ME_CONFIG_MONGODB_URL | The address of MongoDB for Mongo Express, with the user and the password of the database. | yes |  | starts | docker-compose.document.yaml:29 | no |  | `[{"where": "compose", "at": "docker-compose.document.yaml:29", "how": "reference"}]` |  |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for | external |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| nestjs-boilerplate |  | form | @Post('email/login') | Sign-in of the seeded administrator with e-mail and password, in the body of a request. | src/auth/auth.controller.ts:42 | src/auth/auth.service.ts:63 | `{"from": "seed", "env": [], "at": "src/database/seeds/relational/user/user-seed.service.ts:34", "also_in": ["src/database/seeds/document/user/user-seed.service.ts:26"], "user": "admin@example.com"}` | tests of nestjs-boilerplate, User creation by an administrator, User list for administrators, User view by an administrator, User update by an administrator, User removal by an administrator |  |
| nestjs-boilerplate |  | form | @Post('email/login') | Sign-in of the seeded user with e-mail and password, in the body of a request. | src/auth/auth.controller.ts:42 | src/auth/auth.service.ts:63 | `{"from": "seed", "env": [], "at": "src/database/seeds/relational/user/user-seed.service.ts:64", "also_in": ["src/database/seeds/document/user/user-seed.service.ts:49"], "user": "john.doe@example.com"}` | tests of nestjs-boilerplate, Profile view, Profile update, Account deletion, Sign-out, Token refresh |  |
| nestjs-boilerplate |  | form | @Post('email/login') | Sign-in of a person who registered; it works before the e-mail is confirmed too. | src/auth/auth.controller.ts:42 | src/auth/auth.service.ts:63 | `{"from": "registration", "env": [], "at": "src/auth/auth.controller.ts:51"}` | Registration with e-mail, E-mail confirmation |  |
| nestjs-boilerplate |  | form | @Post('email/login') | Sign-in of the accounts the end-to-end specs register, with an address made from the time. | src/auth/auth.controller.ts:42 | src/auth/auth.service.ts:63 | `{"from": "fixture", "env": [], "at": "test/user/auth.e2e-spec.ts:38"}` | tests of nestjs-boilerplate |  |
| nestjs-boilerplate | API docs | token | .addBearerAuth() | The bearer access token of a sign-in, which the Swagger page sends to the guarded routes; the page itself opens without it. | src/main.ts:58 | src/auth/strategies/jwt.strategy.ts:13 | `{"from": "seed", "env": [], "at": "src/database/seeds/relational/user/user-seed.service.ts:34", "also_in": ["src/database/seeds/document/user/user-seed.service.ts:26"], "user": "admin@example.com"}` | Profile view, User list for administrators, File upload to the local folder |  |
| nestjs-boilerplate |  | token | AuthGuard('jwt-refresh') | The bearer refresh token of a sign-in, valid once, which gives new tokens. | src/auth/auth.controller.ts:114 | src/auth/strategies/jwt-refresh.strategy.ts:16 | `{"from": "seed", "env": [], "at": "src/database/seeds/relational/user/user-seed.service.ts:64", "also_in": ["src/database/seeds/document/user/user-seed.service.ts:49"], "user": "john.doe@example.com"}` | Token refresh |  |
| nestjs-boilerplate |  | external provider | @Post('login') | Sign-in with a Google ID token that the client obtained. | src/auth-google/auth-google.controller.ts:32 | src/auth-google/auth-google.service.ts:26 | `{"from": "external", "env": [], "at": "src/auth-google/auth-google.service.ts:26"}` | Sign-in with Google | Google OAuth |
| nestjs-boilerplate |  | external provider | @Post('login') | Sign-in with an Apple ID token that the client obtained. | src/auth-apple/auth-apple.controller.ts:32 | src/auth-apple/auth-apple.service.ts:19 | `{"from": "external", "env": [], "at": "src/auth-apple/auth-apple.service.ts:19"}` | Sign-in with Apple | Sign in with Apple |
| nestjs-boilerplate |  | external provider | @Post('login') | Sign-in with a Facebook access token that the client obtained. | src/auth-facebook/auth-facebook.controller.ts:32 | src/auth-facebook/auth-facebook.service.ts:114 | `{"from": "external", "env": [], "at": "src/auth-facebook/auth-facebook.service.ts:34"}` | Sign-in with Facebook | Facebook |
|  | Mongo Express | basic | ME_CONFIG_BASICAUTH_USERNAME | The basic authentication of the Mongo Express container, with the user of the database. | docker-compose.document.yaml:27 |  | `{"from": "seed", "env": ["DATABASE_USERNAME", "DATABASE_PASSWORD"], "at": "docker-compose.document.yaml:27"}` |  | Mongo Express |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| which persistence runs: both are drawn inside one Database node | DATABASE_TYPE decides it when the modules load (src/database/config/database.config.ts:79); the checkout ships both, and a project made from the template keeps one or both after the install scripts |
| which file driver runs: the three upload nodes declare the same route POST /api/v1/files/upload | FILE_DRIVER decides it when the modules load (src/files/files.module.ts:24); only one of the three controllers is registered in a running process |
| the callers of the routes: the arrows from Guest, Signed-in user and Administrator are declared | no client is in the checkout: the front end is another repository, and the only code that calls the routes is the end-to-end specs |
| the pages /confirm-email, /password-change and /confirm-new-email of the front end | only the links of the e-mails name them (src/mail/mail.service.ts:37, 89, 141); their code is outside the checkout |
| the names of the MongoDB collections | no schema sets a collection name: the store keys are the model names (UserSchemaClass, SessionSchemaClass, FileSchemaClass) and the collection is Mongoose's own plural of them |
| Role and Status in the document variant have no store | RoleSchema and StatusSchema are plain classes without @Schema: the user document embeds their id |
| Heroku as the platform of the Procfile | the Procfile names no platform; the README links a demo on herokuapp.com (README.md:20) and the release process type is that platform's, so the link is an inference |
| what a person does in Adminer, in Mongo Express and in the inbox of MailDev | they are containers of the development stacks that a person opens: the checkout only starts them, and no file links Adminer to a database |
| the upload of the client to the presigned address | the code that uploads is the client's, outside the checkout; the API only signs the address (src/files/infrastructure/uploader/s3-presigned/files.service.ts:84) |
| the multer storage of the presigned driver (src/files/infrastructure/uploader/s3-presigned/files.module.ts:63) is in no flow | its controller has no FileInterceptor, so no request reaches that storage |
| AnonymousStrategy (src/auth/strategies/anonymous.strategy.ts:6) is in no flow | auth.module.ts provides it and no route uses a guard with that strategy |
| GET /docs-json and GET /docs-yaml, the OpenAPI document beside the Swagger page | Swagger's setup adds them with its own defaults, no line of the checkout names them |
| Redis and WORKER_HOST | the redis service is commented out in every compose file and no code reads WORKER_HOST (env-example-relational:62): not a node |
| AuthFacebookService.exchangeForLongLivedToken (src/auth-facebook/auth-facebook.service.ts:164) is in no flow | nothing in the checkout calls it |
| Renovate (renovate.json) and the release with release-it (package.json:56, 162) have no node and no flow | repository tooling outside the running product; the release publishes a GitHub release and writes CHANGELOG.md, with no line of code to cite beyond the configuration |
| docs | documentation |
| .github | CI configuration: cited as the evidence of Github Actions and of the two CI flows, not a member of a node |
| .husky, .vscode, .claude | tooling: git hooks (commitlint, lint and jest before a commit), editor settings and an assistant skill |

### Of the graph

| what | class |
| --- | --- |
| the prefix /api of every route but GET / and GET /docs is the variable API_PREFIX (default api, src/config/app.config.ts:78), set by setGlobalPrefix (src/main.ts:37), and /v1 is the version of the controller added by the URI versioning (src/main.ts:43): no line holds the whole path | framework_wiring |
| POST /api/v1/files/upload is declared by three controllers; FILE_DRIVER chooses the one module that is registered when the modules load (src/files/files.module.ts:24) | same_path_two_services |
| each repository port (UserRepository, SessionRepository, FileRepository) has two implementations; DATABASE_TYPE chooses the persistence module when the modules load (src/users/users.module.ts:16, src/app.module.ts:32), so a service reaches one of two stores | framework_wiring |
| the calls of the specs go to http://localhost:${APP_PORT} (test/utils/constants.ts:1): they join the routes by method and path | address_from_environment |
| no client of the product is in the checkout: the 47 joined callers are all in the end-to-end specs, and 12 of the 25 route declarations have none: GET /, GET /docs, POST /api/v1/auth/logout, the three social sign-ins, the four file routes, GET and DELETE /api/v1/users/:id | inbound_from_external |
| 12 calls of the generator specs (test/generators/generators-relational.e2e-spec.ts and generators-document.e2e-spec.ts) go to /api/v1/tags and /api/v1/articles, routes that exist only while the generated source is in src | generated |
| the templates of .hygen declare controllers with five routes each for a resource to come: they are templates, not routes of the project | generated |
| the path of a file saved by the local driver, /api/v1/files/<name> (src/files/infrastructure/uploader/local/files.service.ts:31), is a value of the store that a client later requests from GET /api/v1/files/:path | link_through_store |
| the confirmation and reset links of the e-mails open pages of the front end (FRONTEND_DOMAIN), which then calls the API: the front end is another repository | link_through_store |
| the multer-s3 storage of the presigned driver (src/files/infrastructure/uploader/s3-presigned/files.module.ts:63) is configured and no route reaches it: its controller has no FileInterceptor | note |
| AnonymousStrategy, AuthFacebookService.exchangeForLongLivedToken, UsersService.findByIds, FilesService.findByIds, SessionService.findById and SessionService.update are called by nothing in src or test; the property templates of .hygen write calls of findByIds into the resources they change | note |
| the collections of MongoDB have the plural Mongoose gives to the model names; no schema writes them | note |
| WORKER_HOST is in the two templates and nothing reads it; the redis service is commented out in every compose file | note |
| the document of the OpenAPI at /docs-json and /docs-yaml is added by Swagger's setup with its defaults: no line of the checkout names those routes | framework_wiring |
| the sign-in with Google, Apple and Facebook and the S3 drivers need accounts of those services: no test reaches them | needs_credentials |
| that the platform of the Procfile is Heroku rests on the demo's address in the README, not on a configuration | note |
| the code that the Swagger page runs in the browser is the swagger-ui-express package's: its actions are not entry points of the project | not_modelled |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| nestjs-boilerplate | the sign-in of Adminer (docker-compose.yaml:21) is not in logins | no file of the project declares it: its form is the image's own | not_established |
| nestjs-boilerplate | npm test is configured for src/**/*.spec.ts and no such file is in the checkout | the only specs are the six end-to-end files under test | no_unit_tests |
| nestjs-boilerplate | the Swagger page (API docs) has no test | no browser runner is declared; the specs call the API over HTTP | no_ui_tests |
| nestjs-boilerplate | lint (package.json:43), format (package.json:37), release (package.json:56), typeorm, migration:create, migration:revert and schema:drop (package.json:9, 12, 14, 15), the code generators seed:create:*, generate:resource:* and add:property:* (package.json:16 to 31) with their post scripts, the commit hooks lint and commitlint (.husky/pre-commit:1, .husky/commit-msg:1), the load test of docs/benchmarking.md:10, the one-liner that makes secrets (docs/auth.md:82) and the copy of prod.log from a failed CI container (.github/workflows/docker-e2e.yml:23 and 33) | none tests, starts, builds, prepares or debugs the module | other_kind |
| nestjs-boilerplate | the port of the Node inspector in start:debug and test:debug | no file names it: it is Node's default | port_not_declared |
| nestjs-boilerplate | the port of the web process of the Procfile | the hosting platform gives PORT; the code falls back to 3000 (src/config/app.config.ts:77) | port_not_declared |
| nestjs-boilerplate | the password of the seeded accounts is written in src/database/seeds/relational/user/user-seed.service.ts:28 and 58, src/database/seeds/document/user/user-seed.service.ts:23 and 46 | the seeds take it from the code, not from a variable | secret_in_source |
| nestjs-boilerplate | the passwords of the seeded accounts in test/utils/constants.ts:3 and 5, and those of the accounts the specs register (test/admin/users.e2e-spec.ts:24, 25 and 78, test/user/auth.e2e-spec.ts:18, 127, 128, 263 and 313) | the specs write them in the code | secret_in_source |
| nestjs-boilerplate | placeholder signing keys and a database password in the templates (env-example-relational:15, 44, 46, 48 and 50; env-example-document:14, 36, 38, 40 and 42) and the same placeholder keys in src/auth/config/auth.config.ts:10 to 13 | the templates give working values for development; the code holds the placeholders to refuse them in production | secret_in_source |
| nestjs-boilerplate | the sign-ins with Google, Apple and Facebook need an app and an account of the provider | the token comes from the provider; no test reaches them | external_account_required |
| nestjs-boilerplate | the drivers s3 and s3-presigned need a bucket and keys of AWS | no file of the project offers a local replacement; the templates use the local driver | external_account_required |
| nestjs-boilerplate | the 19 generator commands of test/generators/_matrix.sh (lines 13 to 39) are not entries of their own | they are the body of run_matrix, whose three calls are entries; they change only the arguments | not_established |
| nestjs-boilerplate | the chmod and sed lines of the Dockerfiles (Dockerfile:12, 14, 15 and 16 and the same lines of the other five images) are not entries | they make the copied scripts executable and strip carriage returns: plumbing of the image | not_established |
| nestjs-boilerplate | npm run seed:run (docs/database.md:246) is not a script of package.json | the documentation names a script that does not exist: the scripts are seed:run:relational and seed:run:document | not_established |
| nestjs-boilerplate | the variables of release-it (a GitHub token) are not in environment | no file of the project names them; package.json:167 only turns the GitHub release on | not_established |
| nestjs-boilerplate | WORKER_HOST of the templates (env-example-relational:62, env-example-document:54) is not in environment | nothing reads it | not_established |
| nestjs-boilerplate | test:debug gives a file of node_modules/.bin to node | whether that file is a script node can load depends on the platform that installed it; nothing was run | not_established |
