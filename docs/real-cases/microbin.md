# MicroBin (`microbin`)

Written by `python tests/references/case_pages.py` from the references in `examples/microbin/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/szabodanika/microbin |
| commit | 5268924116f87139dc83459893457d8f02ad1149 |
| licence | BSD-3-Clause |
| why | Single Rust crate (Actix-web 4 + Askama server-rendered pages) that is a self-hosted pastebin, file share and URL shortener configured only by MICROBIN_* clap settings, storing uploads in embedded SQLite or a JSON file plus an attachments folder, with client-side and server-side encryption, a daily telemetry thread, Docker and GitHub Actions release. |
| made | 2026-12-02 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 47 |
| flows | 26 |
| flow steps | 138 |
| modules | 1 |
| entry points | 54 |
| routes joined to callers | 105 |
| external calls | 11 |
| stores | 4 |
| declared commands | 11 |
| proposed commands | 0 |
| environment variables | 57 |
| of which secret | 7 |
| logins | 3 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | routes | registry | family | role | mode |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MicroBin | altro |  |  |  | Self-hosted pastebin, file share and URL shortener: one Rust executable serving server-rendered pages, storing uploads in SQLite or a JSON file and attachments on disk. | . | `[{"at": "Cargo.toml:2", "has": "name = \"microbin\""}, {"at": "README.md:11", "has": "self-hosted paste bin web application"}]` |  |  |  |  |  |  |
| Uploader | attore | external |  |  | Person who creates an upload (text, files or a URL) with expiry, burn-after and privacy choices, optionally giving the uploader password. |  | `[{"at": "templates/index.html:2", "has": "id=\"pasta-form\""}]` | templates/index.html:2, src/endpoints/create.rs:112 |  |  |  |  |  |
| Visitor | attore | external |  |  | Person who opens, downloads, edits or removes an upload from its link, entering its password or key when it is protected. |  | `[{"at": "templates/list.html:45", "has": "/upload/{{pasta.id_as_animals()}}"}]` | templates/upload.html:15, templates/list.html:45 |  |  |  |  |  |
| Administrator | attore | external |  |  | Person who signs in with the admin username and password to see every upload, the settings and the update notice. |  | `[{"at": "templates/auth_admin.html:3", "has": "/admin/"}]` | templates/auth_admin.html:3, src/endpoints/admin.rs:49 |  |  |  |  |  |
| Operator | attore | external |  |  | Person who installs and runs MicroBin with the Docker setup script, Docker Compose or the cargo-installed binary. |  | `[{"at": "docker-setup.sh:13", "has": "read install_dir"}]` | docker-setup.sh:13, README.md:18 |  |  |  |  |  |
| Developer | attore | external |  |  | Maintainer who pushes to master, opens pull requests and pushes version tags that trigger CI and releases. |  | `[{"at": ".github/workflows/release.yml:6", "has": "v[0-9]+.[0-9]+.[0-9]+*"}]` | .github/workflows/rust.yml:4, .github/workflows/release.yml:6 |  |  |  |  |  |
| Browser | dispositivo | external |  |  | Web browser rendering the Askama pages, running the AES client-side encryption and JSZip scripts, and answering HTTP basic authentication. |  | `[{"at": "templates/header.html:18", "has": "/static/water.css"}]` | templates/header.html:18, src/main.rs:145 |  |  |  |  |  |
| Web application | applicazione |  | MicroBin | Browser | Actix-web 4 HTTP server with Askama templates: upload form, upload pages, raw and redirect links, file and archive downloads, editing, removal, list, QR codes, guide and admin panel, all configured by MICROBIN_* settings. | src/main.rs, src/args.rs, src/pasta.rs, src/endpoints, src/util, templates, Cargo.toml, Cargo.lock, .cargo/config.toml | `[{"at": "src/main.rs:104", "has": "HttpServer::new(move \|\| {"}, {"at": "src/main.rs:166", "has": ".bind((ARGS.bind, ARGS.port))?"}]` |  |  |  |  |  |  |
| Database | database |  | MicroBin | SQLite | Upload store: the pasta table of an embedded SQLite file {data_dir}/database.sqlite by default, or the JSON file pasta_data/database.json when MICROBIN_JSON_DB is set. | src/util/db.rs, src/util/db_sqlite.rs, src/util/db_json.rs | `[{"at": "src/util/db.rs:8", "has": "if ARGS.json_db {"}, {"at": "src/util/db_sqlite.rs:108", "has": "CREATE TABLE IF NOT EXISTS pasta ("}]` |  |  |  |  |  |  |
| Upload | entità |  | Database | Database | An upload (pasta): text or URL content, primary file and attachments, syntax extension, privacy flags, encrypted key, expiry, burn-after limit and read statistics. | src/pasta.rs::Pasta, store:sqlite/pasta, store:json/database.json | `[{"at": "src/pasta.rs:74", "has": "pub struct Pasta"}, {"at": "src/util/db_sqlite.rs:217", "has": "INSERT INTO pasta ("}]` |  |  |  |  |  |  |
| JSON database file | filesystem |  | Database |  | pasta_data/database.json, relative to the working directory (not under MICROBIN_DATA_DIR), rewritten whole through a .tmp file on every change when MICROBIN_JSON_DB is set. | src/util/db_json.rs, store:json/database.json | `[{"at": "src/util/db_json.rs:7", "has": "\"pasta_data/database.json\""}, {"at": "src/util/db_json.rs:30", "has": "std::fs::rename(tmp_file_path, DATABASE_PATH)"}]` |  |  |  |  |  |  |
| Attachment storage | filesystem |  | Web application |  | {data_dir}/attachments/<animal-id>/ folders holding the uploaded files, or their .enc versions for server-encrypted uploads. | store:files/attachments, src/endpoints/file.rs | `[{"at": "src/endpoints/create.rs:276", "has": "\"{}/attachments/{}\""}, {"at": "src/util/misc.rs:79", "has": "format!(\"{}/attachments\", ARGS.data_dir)"}]` |  |  |  |  |  |  |
| In-memory upload list | altro |  | Web application |  | Mutex-protected Vec of every upload, loaded from the database at start and read by every request; each change is written back to the database. | src/main.rs::AppState, store:memory/pastas | `[{"at": "src/main.rs:57", "has": "pub pastas: Mutex<Vec<Pasta>>"}, {"at": "src/main.rs:97", "has": "pastas: Mutex::new(read_all())"}]` |  |  |  |  |  |  |
| Settings | funzionalità |  | Web application |  | Clap command-line options, each also read from a MICROBIN_* environment variable; secret options accept a file: or file:// path to read the value from. | src/args.rs | `[{"at": "src/args.rs:11", "has": "pub static ref ARGS: Args = Args::parse();"}, {"at": "src/args.rs:270", "has": "strip_prefix(\"file://\")"}]` |  |  |  |  |  |  |
| HTTP basic authentication | autenticazione |  | Web application |  | Optional HTTP basic authentication over the protected scope (new upload, list, edit, remove, admin) when MICROBIN_BASIC_AUTH_USERNAME is set. | src/util/auth.rs::auth_validator | `[{"at": "src/main.rs:145", "has": "HttpAuthentication::basic(util::auth::auth_validator)"}, {"at": "src/util/auth.rs:10", "has": "auth_validator("}]` |  |  |  |  |  |  |
| Server-side encryption | funzionalità |  | Web application |  | magic-crypt AES-256 encryption of upload content, keys and files with the upload password or the client's random key. | src/util/misc.rs::encrypt, src/util/misc.rs::decrypt, src/util/misc.rs::encrypt_file, src/util/misc.rs::decrypt_file | `[{"at": "src/util/misc.rs:115", "has": "new_magic_crypt!(key_str, 256)"}, {"at": "src/util/misc.rs:147", "has": "File::create(format!(\"{}.enc\", input_file_path))"}]` |  |  |  |  |  |  |
| Client-side encryption | funzionalità |  | Web application |  | Browser-side AES-CTR encryption of the content, the random key and the files (zipped with JSZip when several) before the upload form is sent, for the secret privacy level. | templates/assets/aes.js, templates/assets/jszip.min.js | `[{"at": "templates/index.html:404", "has": "function encryptWithPassword(password, plaintext)"}, {"at": "templates/index.html:449", "has": "new JSZip()"}]` |  |  |  |  |  |  |
| Expiry cleanup | funzionalità |  | Web application |  | Drops uploads past their expiry, their burn-after read limit or MICROBIN_GC_DAYS without reads, deletes their rows and files, and removes orphaned attachment folders; called at the start of most requests. | src/util/misc.rs::remove_expired | `[{"at": "src/util/misc.rs:14", "has": "pub fn remove_expired(pastas: &mut Vec<Pasta>)"}, {"at": "src/util/misc.rs:33", "has": "ARGS.gc_days"}]` |  |  |  |  |  |  |
| Upload identifiers | funzionalità |  | Web application |  | Turns the numeric upload id into animal names or, with MICROBIN_HASH_IDS, a Hashids string, and back; also encodes the short-lived owner token. | src/util/animalnumbers.rs, src/util/hashids.rs | `[{"at": "src/util/animalnumbers.rs:11", "has": "pub fn to_animal_names(number: u64)"}, {"at": "src/util/hashids.rs:5", "has": "Harsh::builder().length(6)"}]` |  |  |  |  |  |  |
| Syntax highlighting | funzionalità |  | Web application |  | Server-side syntect highlighting of text uploads by extension, with highlight.js served for the browser. | src/util/syntaxhighlighter.rs, templates/assets/highlight | `[{"at": "src/util/syntaxhighlighter.rs:8", "has": "pub fn html_highlight(text: &str, extension: &str)"}]` |  |  |  |  |  |  |
| Update check | funzionalità |  | Web application |  | Fetches the latest released version from the MicroBin API and compares it with the running version for the admin panel. | src/util/version.rs, src/util/http_client.rs | `[{"at": "src/util/version.rs:47", "has": "pub async fn fetch_latest_version()"}, {"at": "src/util/version.rs:48", "has": "https://api.microbin.eu/version/"}]` |  |  |  |  |  |  |
| Daily telemetry report | lavoro a orario |  | Web application |  | Background thread started at launch unless MICROBIN_DISABLE_TELEMETRY is set; every 24 hours posts the settings without secrets to the MicroBin API. | src/util/telemetry.rs | `[{"at": "src/util/telemetry.rs:18", "has": "Duration::from_secs(60 * 60 * 24)"}, {"at": "src/main.rs:101", "has": "start_telemetry_thread()"}]` |  |  |  |  |  |  |
| New upload | schermata |  | Web application | Browser | Home page with the upload form: content, files, expiry, burn-after, syntax, privacy, password and uploader password. | templates/index.html, src/endpoints/create.rs::index, src/endpoints/create.rs::index_with_status | `[{"at": "src/endpoints/create.rs:30", "has": "#[get(\"/\")]"}, {"at": "templates/index.html:2", "has": "id=\"pasta-form\""}]` |  | GET /, GET /{status} |  |  |  |  |
| Upload view | schermata |  | Web application | Browser | Page of one upload: highlighted text, file cards with previews, copy, raw, QR, edit, remove and download-all links; decrypts secret uploads in the browser. | templates/upload.html, templates/assets/file_card.html, src/endpoints/pasta.rs::getpasta, src/endpoints/pasta.rs::getshortpasta | `[{"at": "src/endpoints/pasta.rs:148", "has": "#[get(\"/upload/{id}\")]"}, {"at": "templates/upload.html:15", "has": "/raw/{{pasta.id_as_animals()}}"}]` |  | GET /upload/{id}, GET /p/{id} |  |  |  |  |
| Password prompt | schermata |  | Web application | Browser | Password or key form shown before opening, reading raw, editing, downloading or removing a protected upload; posts to the route named by its path. | templates/auth_upload.html, src/endpoints/auth_upload.rs | `[{"at": "src/endpoints/auth_upload.rs:21", "has": "#[get(\"/auth/{id}\")]"}, {"at": "templates/auth_upload.html:5", "has": "id=\"auth-form\""}]` |  | GET /auth/{id}, GET /auth/{id}/{status}, GET /auth_raw/{id}, GET /auth_raw/{id}/{status}, GET /auth_edit_private/{id}, GET /auth_edit_private/{id}/{status}, GET /auth_file/{id}, GET /auth_file/{id}/{status}, GET /auth_remove_private/{id}, GET /auth_remove_private/{id}/{status} |  |  |  |  |
| Edit upload | schermata |  | Web application | Browser | Form to change the text of an editable upload, asking the password again for protected ones. | templates/edit.html, src/endpoints/edit.rs::get_edit, src/endpoints/edit.rs::get_edit_with_status | `[{"at": "src/endpoints/edit.rs:24", "has": "#[get(\"/edit/{id}\")]"}, {"at": "templates/edit.html:2", "has": "method=\"POST\""}]` |  | GET /edit/{id}, GET /edit/{id}/{status} |  |  |  |  |
| Upload list | schermata |  | Web application | Browser | Public list of uploads in reverse creation order with open, raw, file, edit, remove and copy links, unless MICROBIN_NO_LISTING. | templates/list.html, src/endpoints/list.rs | `[{"at": "src/endpoints/list.rs:16", "has": "#[get(\"/list\")]"}, {"at": "src/endpoints/list.rs:18", "has": "ARGS.no_listing"}]` |  | GET /list |  |  |  |  |
| QR code | schermata |  | Web application | Browser | SVG QR code pointing at the upload or its redirect link, built from the public or short path. | templates/qr.html, src/endpoints/qr.rs | `[{"at": "src/endpoints/qr.rs:19", "has": "#[get(\"/qr/{id}\")]"}, {"at": "src/endpoints/qr.rs:46", "has": "misc::string_to_qr_svg("}]` |  | GET /qr/{id} |  |  |  |  |
| Guide | schermata |  | Web application | Browser | Help page explaining expiration, burn-after, syntax, privacy, passwords and encryption. | templates/guide.html, src/endpoints/guide.rs | `[{"at": "src/endpoints/guide.rs:11", "has": "#[get(\"/guide\")]"}]` |  | GET /guide |  |  |  |  |
| Admin login | schermata |  | Web application | Browser | Admin username and password form posting to /admin/. | templates/auth_admin.html, src/endpoints/auth_admin.rs | `[{"at": "src/endpoints/auth_admin.rs:12", "has": "#[get(\"/auth_admin\")]"}, {"at": "templates/auth_admin.html:3", "has": "/admin/"}]` |  | GET /auth_admin, GET /auth_admin/{status} |  |  |  |  |
| Admin dashboard | schermata |  | Web application | Browser | Admin page listing every upload, the status and warnings, the version and update notice, and the current settings. | templates/admin.html | `[{"at": "src/endpoints/admin.rs:12", "has": "#[template(path = \"admin.html\")]"}]` |  |  |  |  |  |  |
| Not found page | schermata |  | Web application | Browser | Error page for unknown uploads and for any path no route matches. | templates/error.html, src/endpoints/errors.rs | `[{"at": "src/main.rs:164", "has": ".default_service(web::route().to(errors::not_found))"}]` |  |  |  |  |  |  |
| Upload creation route | servizio o API |  | Web application |  | Multipart handler that builds the upload, checks the uploader password, stores files, encrypts server-side when asked, saves the row and redirects. | src/endpoints/create.rs::create | `[{"at": "src/main.rs:161", "has": "web::resource(\"/upload\").route(web::post().to(create::create))"}]` |  | POST /upload |  |  |  |  |
| Upload reading routes | servizio o API |  | Web application |  | Open an upload with its password, serve raw text and follow URL uploads, counting reads and updating the last read time. | src/endpoints/pasta.rs | `[{"at": "src/endpoints/pasta.rs:128", "has": "#[post(\"/upload/{id}\")]"}, {"at": "src/endpoints/pasta.rs:268", "has": "#[get(\"/url/{id}\")]"}]` |  | POST /upload/{id}, POST /p/{id}, GET /raw/{id}, POST /raw/{id}, GET /url/{id}, GET /u/{id} |  |  |  |  |
| File download routes | servizio o API |  | Web application |  | Stream a file of an upload, decrypt a server-encrypted file with its password, or zip all files of an upload. | src/endpoints/file.rs, src/endpoints/archive.rs | `[{"at": "src/endpoints/file.rs:121", "has": "#[get(\"/file/{id}\")]"}, {"at": "src/endpoints/archive.rs:13", "has": "#[get(\"/archive/{id}\")]"}]` |  | GET /file/{id}, POST /secure_file/{id}, GET /archive/{id} |  |  |  |  |
| Edit routes | servizio o API |  | Web application |  | Save new text of an editable upload, or decrypt a private upload for editing and re-encrypt the new text. | src/endpoints/edit.rs::post_edit, src/endpoints/edit.rs::post_edit_private, src/endpoints/edit.rs::post_submit_edit_private | `[{"at": "src/endpoints/edit.rs:310", "has": "#[post(\"/edit/{id}\")]"}, {"at": "src/endpoints/edit.rs:211", "has": "#[post(\"/submit_edit_private/{id}\")]"}]` |  | POST /edit/{id}, POST /edit_private/{id}, POST /submit_edit_private/{id} |  |  |  |  |
| Removal routes | servizio o API |  | Web application |  | Delete an upload and its attachment folder, asking for its password or the admin password when it is protected or not editable. | src/endpoints/remove.rs | `[{"at": "src/endpoints/remove.rs:16", "has": "#[get(\"/remove/{id}\")]"}, {"at": "src/endpoints/remove.rs:68", "has": "#[post(\"/remove/{id}\")]"}]` |  | GET /remove/{id}, POST /remove/{id} |  |  |  |  |
| Admin routes | servizio o API |  | Web application |  | Redirect to the admin login, and check the admin credentials before rendering the admin dashboard. | src/endpoints/admin.rs | `[{"at": "src/endpoints/admin.rs:22", "has": "#[get(\"/admin\")]"}, {"at": "src/endpoints/admin.rs:29", "has": "#[post(\"/admin\")]"}]` |  | GET /admin, POST /admin |  |  |  |  |
| Static assets route | servizio o API |  | Web application |  | Serves the CSS, scripts, logos and favicon embedded at build time with rust-embed. | src/endpoints/static_resources.rs, templates/assets | `[{"at": "src/endpoints/static_resources.rs:6", "has": "#[folder = \"templates/assets/\"]"}, {"at": "src/endpoints/static_resources.rs:18", "has": "/static/{_:.*}"}]` |  | GET /static/{_:.*} |  |  |  |  |
| Container deployment | altro |  | MicroBin |  | Two-stage Docker image (rust:1 build, distroless runtime), the Compose service with its named data volume, the interactive setup script and the committed file of MICROBIN_* values. | Dockerfile, compose.yaml, docker-setup.sh, .env | `[{"at": "Dockerfile:40", "has": "ENTRYPOINT [\"/usr/bin/microbin\"]"}, {"at": "compose.yaml:14", "has": "microbin_data:/app/microbin_data"}]` |  |  |  |  |  |  |
| CI and release workflows | altro |  | MicroBin |  | GitHub Actions workflows: build and test on master, weekly Clippy SARIF scan, and tag-triggered cross-compiled release archives and Docker Hub image. | .github/workflows | `[{"at": ".github/workflows/rust.yml:22", "has": "cargo test --verbose"}, {"at": ".github/workflows/release.yml:173", "has": "docker/build-push-action@v2"}]` |  |  |  |  |  |  |
| SQLite | database | external |  |  | Default storage engine of the pasta table, compiled into the binary. |  | `[{"at": "src/util/db_sqlite.rs:15", "has": "format!(\"{}/database.sqlite\", ARGS.data_dir)"}]` | Cargo.toml:40, src/util/db_sqlite.rs:15 |  | sqlite | provider | embedded database engine | bundled rusqlite on the local file {data_dir}/database.sqlite |
| MicroBin API | servizio o API | external |  |  | The project's own web API at api.microbin.eu. |  | `[{"at": "src/util/telemetry.rs:34", "has": "https://api.microbin.eu/telemetry/"}]` | src/util/telemetry.rs:34, src/util/version.rs:48 |  |  | piattaforma di integrazione | telemetry collector and source of the latest version | HTTPS JSON calls: daily POST of the settings, GET of the latest version from the admin panel |
| Github Actions | servizio o API | external |  |  | Runs the build, test, Clippy and release jobs. |  | `[{"at": ".github/workflows/rust.yml:15", "has": "runs-on: ubuntu-latest"}]` | .github/workflows/rust.yml, .github/workflows/rust-clippy.yml, .github/workflows/release.yml |  | github.actions | provider | CI and release runner | workflow files triggered by pushes, pull requests, a weekly schedule and version tags |
| GitHub | servizio o API | external |  |  | Hosts the release archives and serves the raw deployment files. |  | `[{"at": ".github/workflows/release.yml:137", "has": "softprops/action-gh-release@v0.1.15"}]` | .github/workflows/release.yml:137, docker-setup.sh:19 |  | github | provider | release host and source of the deployment files | release archives uploaded by a workflow action; .env and compose.yaml downloaded raw by the setup script |
| GitHub CodeQL | servizio o API | external |  |  | Receives the Clippy findings as code scanning alerts. |  | `[{"at": ".github/workflows/rust-clippy.yml:51", "has": "github/codeql-action/upload-sarif@v1"}]` | .github/workflows/rust-clippy.yml:51 |  | github.codeql | provider | code scanning results store | SARIF upload from the Clippy workflow |
| Docker Hub | altro | external |  |  | Supplies the Rust build image and hosts the published MicroBin image. |  | `[{"at": "compose.yaml:3", "has": "image: danielszabo99/microbin:latest"}]` | Dockerfile:1, .github/workflows/release.yml:173, compose.yaml:3 |  | docker-hub | provider | base image source and published image registry | rust:1 pulled at image build; danielszabo99/microbin pushed by the release workflow and pulled by Compose |

## 4. Flows

### Upload creation

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Uploader, New upload, Upload creation route, Attachment storage, Server-side encryption, In-memory upload list, Upload, Upload identifiers, Upload view |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | New upload | Save button of the upload form |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Upload | upload stored in SQLite or the JSON file |
| state change | Attachment storage | files written, encrypted for private uploads |
| state change | In-memory upload list | upload appended |
| shown value | Upload view | new upload page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Uploader | New upload | text, URL or files with expiry, burn-after, syntax and privacy choices | attiva | templates/index.html:2 | id="pasta-form" |
| 2 | New upload | Upload creation route | multipart form POST /upload | chiama | templates/index.html:373 | xhr.open('POST' |
| 3 | Upload creation route | Attachment storage | uploaded file bytes under attachments/<animal-id>/ | scrive | src/endpoints/create.rs:293 | std::fs::File::create(filepath) |
| 4 | Upload creation route | Server-side encryption | content and files with the password for private uploads | chiama | src/endpoints/create.rs:344 | encrypt(&new_pasta.content, &plain_key) |
| 5 | Server-side encryption | Attachment storage | encrypted .enc file replacing the original | scrive | src/util/misc.rs:147 | File::create(format!("{}.enc", input_file_path)) |
| 6 | Upload creation route | In-memory upload list | new upload record | scrive | src/endpoints/create.rs:378 | pastas.push(new_pasta) |
| 7 | Upload creation route | Upload | new row of the pasta table or rewritten JSON file | scrive | src/endpoints/create.rs:382 | insert(Some(&pastas), Some(pasta)) |
| 8 | Upload creation route | Upload identifiers | numeric id turned into the animal-name or Hashids slug | chiama | src/endpoints/create.rs:390 | to_animal_names(id) |
| 9 | Upload creation route | Upload view | redirect to /upload/<slug> with a 15-second owner_token cookie | chiama | src/endpoints/create.rs:411 | format!("{}/upload/{}", ARGS.public_path_as_str(), slug) |

### Secret upload with client-side encryption

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Uploader, New upload, Client-side encryption, Upload creation route, Server-side encryption, Upload, Password prompt |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | New upload | Save with the secret privacy level selected |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Upload | doubly encrypted upload stored |
| shown value | Password prompt | key prompt with the success notice |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Uploader | New upload | secret privacy level and password | attiva | templates/index.html:213 | <label for="privacy"> |
| 2 | New upload | Client-side encryption | content, random key and files to encrypt with the password | chiama | templates/index.html:326 | encryptWithPassword(passwordField.value.trim(), contentInput.value) |
| 3 | Client-side encryption | Upload creation route | AES-CTR ciphertext, password-encrypted random key and .enc files | chiama | templates/index.html:373 | xhr.open('POST' |
| 4 | Upload creation route | Server-side encryption | ciphertext encrypted again with the random key | chiama | src/endpoints/create.rs:342 | encrypt(&new_pasta.content, &random_key) |
| 5 | Upload creation route | Upload | upload row with encrypt_client and encrypted_key | scrive | src/endpoints/create.rs:382 | insert(Some(&pastas), Some(pasta)) |
| 6 | Upload creation route | Password prompt | redirect to /auth/<slug>/success | chiama | src/endpoints/create.rs:395 | "{}/auth/{}/success" |

### Upload viewing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Upload list, Upload view, In-memory upload list, Expiry cleanup, Upload, Syntax highlighting |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Upload view | GET /upload/{id} or GET /p/{id} |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Upload | read count and last read time saved |
| shown value | Upload view | upload page rendered from upload.html |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Upload list | click on an upload in the list | attiva | templates/list.html:45 | /upload/{{pasta.id_as_animals()}} |
| 2 | Upload list | Upload view | GET /upload/{id} | chiama | templates/list.html:45 | /upload/{{pasta.id_as_animals()}} |
| 3 | In-memory upload list | Upload view | upload record found by id | legge | src/endpoints/pasta.rs:31 | data.pastas.lock().unwrap() |
| 4 | Upload view | Expiry cleanup | upload list to purge before the lookup | chiama | src/endpoints/pasta.rs:40 | remove_expired(&mut pastas) |
| 5 | Upload view | Upload | incremented read count and last read time | scrive | src/endpoints/pasta.rs:68 | update(Some(&pastas), Some(&pastas[index])) |
| 6 | Upload view | Syntax highlighting | text and extension to highlight | chiama | templates/upload.html:90 | pasta.content_syntax_highlighted() |

### Protected upload unlocking

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Upload view, Password prompt, Upload reading routes, In-memory upload list, Upload |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Password prompt | password form of /auth/{id} |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Upload view | decrypted upload page |
| state change | Upload | read count saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Upload view | Password prompt | redirect to /auth/{id} for a server-encrypted upload | chiama | src/endpoints/pasta.rs:58 | format!("{}/auth/{}", ARGS.public_path_as_str(), pastas[index].id_as_animals()) |
| 2 | Visitor | Password prompt | upload password | attiva | templates/auth_upload.html:5 | id="auth-form" |
| 3 | Password prompt | Upload reading routes | multipart password, POST /upload/{id} | chiama | src/endpoints/auth_upload.rs:43 | path: String::from("upload") |
| 4 | In-memory upload list | Upload reading routes | encrypted upload content | legge | src/endpoints/pasta.rs:31 | data.pastas.lock().unwrap() |
| 5 | Upload reading routes | Upload | incremented read count | scrive | src/endpoints/pasta.rs:68 | update(Some(&pastas), Some(&pastas[index])) |
| 6 | Upload reading routes | Password prompt | redirect to /auth/{id}/incorrect on a wrong password | chiama | src/endpoints/pasta.rs:84 | "{}/auth/{}/incorrect" |
| 7 | Upload reading routes | Upload view | content decrypted for this response only | chiama | src/endpoints/pasta.rs:92 | PastaTemplate { |

### Raw text access

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Upload view, Upload reading routes, In-memory upload list, Upload, Password prompt |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Upload reading routes | GET /raw/{id} |
| controllo dell'interfaccia | Password prompt | password form of /auth_raw/{id} |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Upload reading routes | text/plain content of the upload |
| state change | Upload | read count saved; after POST /raw/{id} the stored content is the decrypted plain text |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Upload view | click on Raw Text | attiva | templates/upload.html:15 | /raw/{{pasta.id_as_animals()}} |
| 2 | Upload view | Upload reading routes | GET /raw/{id} | chiama | templates/upload.html:15 | /raw/{{pasta.id_as_animals()}} |
| 3 | In-memory upload list | Upload reading routes | upload content | legge | src/endpoints/pasta.rs:284 | data.pastas.lock().unwrap() |
| 4 | Upload reading routes | Upload | incremented read count | scrive | src/endpoints/pasta.rs:320 | update(Some(&pastas), Some(&pastas[index])) |
| 5 | Upload reading routes | Password prompt | redirect to /auth_raw/{id} for an encrypted upload | chiama | src/endpoints/pasta.rs:311 | /auth_raw/{} |
| 6 | Password prompt | Upload reading routes | password, POST /raw/{id} | chiama | src/endpoints/auth_upload.rs:118 | path: String::from("raw") |
| 7 | Upload reading routes | Upload | upload saved with its content decrypted and the new last read time (restored in memory only afterwards) | scrive | src/endpoints/pasta.rs:427 | update(Some(&pastas), Some(&pastas[index])) |

### Short URL redirect

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Upload list, Upload reading routes, In-memory upload list, Upload, Browser |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Upload reading routes | GET /url/{id} or GET /u/{id} |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Browser | browser sent to the stored URL |
| state change | Upload | read count saved |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Upload list | click on Redirect | attiva | templates/list.html:154 | /url/{{pasta.id_as_animals()}} |
| 2 | Upload list | Upload reading routes | GET /url/{id} (or /u/{id} from the short path) | chiama | templates/list.html:154 | /url/{{pasta.id_as_animals()}} |
| 3 | In-memory upload list | Upload reading routes | URL upload | legge | src/endpoints/pasta.rs:202 | data.pastas.lock().unwrap() |
| 4 | Upload reading routes | Upload | incremented read count and last read time | scrive | src/endpoints/pasta.rs:230 | update(Some(&pastas), Some(&pastas[index])) |
| 5 | Upload reading routes | Browser | 302 redirect to the stored URL | chiama | src/endpoints/pasta.rs:235 | String::from(&pastas[index].content) |

### File download

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Upload view, File download routes, In-memory upload list, Attachment storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | File download routes | GET /file/{id} |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | File download routes | file sent as attachment or inline preview |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Upload view | click on a file card | attiva | templates/upload.html:173 | /file/{{pasta.id_as_animals()}}?fname= |
| 2 | Upload view | File download routes | GET /file/{id}?fname= | chiama | templates/upload.html:173 | /file/{{pasta.id_as_animals()}}?fname= |
| 3 | In-memory upload list | File download routes | upload with its file names | legge | src/endpoints/file.rs:129 | data.pastas.lock().unwrap() |
| 4 | Attachment storage | File download routes | file streamed with range support | legge | src/endpoints/file.rs:198 | actix_files::NamedFile::open(file_path)? |

### Encrypted file download

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, File download routes, Password prompt, Attachment storage, Server-side encryption, Upload view |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Password prompt | password form of /auth_file/{id} |
| controllo dell'interfaccia | Upload view | download of a file of a decrypted secret upload |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | File download routes | decrypted file sent as attachment |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | File download routes | Password prompt | redirect to /auth_file/{id} for a server-encrypted upload | chiama | src/endpoints/file.rs:182 | /auth_file/{} |
| 2 | Visitor | Password prompt | upload password | attiva | templates/auth_upload.html:5 | id="auth-form" |
| 3 | Password prompt | File download routes | password, POST /secure_file/{id} | chiama | src/endpoints/auth_upload.rs:268 | path: String::from("secure_file") |
| 4 | Upload view | File download routes | key-bearing POST /secure_file/{id} from the page script | chiama | templates/upload.html:349 | /secure_file/{{ pasta.id_as_animals() }} |
| 5 | Attachment storage | File download routes | encrypted .enc file | legge | src/endpoints/file.rs:95 | File::open(&enc_path) |
| 6 | File download routes | Server-side encryption | ciphertext and password | chiama | src/endpoints/file.rs:98 | decrypt_file(&password, &file)? |

### Archive download

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Visitor, Upload view, File download routes, In-memory upload list, Attachment storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | File download routes | GET /archive/{id} |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | File download routes | <animal-id>.zip sent as attachment |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Upload view | click on Download all as ZIP | attiva | templates/upload.html:43 | /archive/{{pasta.id_as_animals()}} |
| 2 | Upload view | File download routes | GET /archive/{id} | chiama | templates/upload.html:43 | /archive/{{pasta.id_as_animals()}} |
| 3 | In-memory upload list | File download routes | upload with its primary file and attachments | legge | src/endpoints/archive.rs:19 | data.pastas.lock().unwrap() |
| 4 | Attachment storage | File download routes | each file, or its .enc version, added to a temporary zip | legge | src/endpoints/archive.rs:55 | File::open(path)? |

### Upload editing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Upload list, Edit upload, Edit routes, In-memory upload list, Upload, Upload view |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Edit upload | Save of the edit form |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Upload | content replaced |
| shown value | Upload view | edited upload page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Upload list | click on Edit | attiva | templates/list.html:91 | /edit/{{pasta.id_as_animals()}} |
| 2 | Upload list | Edit upload | GET /edit/{id} | chiama | templates/list.html:91 | /edit/{{pasta.id_as_animals()}} |
| 3 | Edit upload | Edit routes | new content and password, POST /edit/{id} | chiama | src/endpoints/edit.rs:57 | path: &String::from("edit") |
| 4 | In-memory upload list | Edit routes | upload to change | legge | src/endpoints/edit.rs:343 | data.pastas.lock().unwrap() |
| 5 | Edit routes | Upload | new content | scrive | src/endpoints/edit.rs:376 | update(Some(&pastas), Some(&pastas[i])) |
| 6 | Edit routes | Upload view | redirect to /upload/{id} | chiama | src/endpoints/edit.rs:383 | "{}/upload/{}", |

### Private upload editing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Edit upload, Password prompt, Edit routes, Server-side encryption, Upload |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Password prompt | password form of /auth_edit_private/{id} |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Upload | stored content decrypted when the edit form opens, then replaced by the re-encrypted new text on submit |
| shown value | Password prompt | key prompt with the success notice |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Edit upload | Password prompt | redirect to /auth_edit_private/{id} for a server-encrypted upload | chiama | src/endpoints/edit.rs:48 | /auth_edit_private/{} |
| 2 | Visitor | Password prompt | upload password | attiva | templates/auth_upload.html:5 | id="auth-form" |
| 3 | Password prompt | Edit routes | password, POST /edit_private/{id} | chiama | src/endpoints/auth_upload.rs:193 | path: String::from("edit_private") |
| 4 | Edit routes | Server-side encryption | stored ciphertext and password to decrypt, new text to encrypt | chiama | src/endpoints/edit.rs:167 | decrypt(&original_content, &password) |
| 5 | Edit routes | Upload | upload saved with its content decrypted before the edit form is served (restored in memory only afterwards) | scrive | src/endpoints/edit.rs:173 | update(Some(&pastas), Some(&pastas[index])) |
| 6 | Edit routes | Edit upload | decrypted text in the edit form posting to submit_edit_private | chiama | src/endpoints/edit.rs:193 | String::from("submit_edit_private") |
| 7 | Edit upload | Edit routes | new text and password, POST /submit_edit_private/{id} | chiama | templates/edit.html:2 | method="POST" |
| 8 | Edit routes | Upload | new text re-encrypted with the password | scrive | src/endpoints/edit.rs:283 | update(Some(&pastas), Some(&pastas[index])) |
| 9 | Edit routes | Password prompt | redirect to /auth/{id}/success | chiama | src/endpoints/edit.rs:301 | "{}/auth/{}/success" |

### Upload removal

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Visitor, Upload list, Removal routes, Password prompt, Settings, Attachment storage, Upload, In-memory upload list |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Removal routes | GET /remove/{id} |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Upload | upload deleted |
| state change | Attachment storage | attachment folder deleted |
| state change | In-memory upload list | upload dropped |
| shown value | Upload list | list without the upload |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Upload list | click on Remove | attiva | templates/list.html:96 | /remove/{{pasta.id_as_animals()}} |
| 2 | Upload list | Removal routes | GET /remove/{id} | chiama | templates/list.html:96 | /remove/{{pasta.id_as_animals()}} |
| 3 | Removal routes | Password prompt | redirect to /auth_remove_private/{id} for a protected or non-editable upload | chiama | src/endpoints/remove.rs:34 | /auth_remove_private/{} |
| 4 | Password prompt | Removal routes | upload or admin password, POST /remove/{id} | chiama | src/endpoints/auth_upload.rs:343 | path: String::from("remove") |
| 5 | Settings | Removal routes | admin password accepted for any upload | legge | src/endpoints/remove.rs:92 | ARGS.auth_admin_password |
| 6 | Removal routes | Attachment storage | deletion of the upload's attachment folder | scrive | src/endpoints/remove.rs:40 | fs::remove_dir_all(format!( |
| 7 | Removal routes | In-memory upload list | upload removed from the list | scrive | src/endpoints/remove.rs:51 | pastas.remove(i) |
| 8 | Removal routes | Upload | deleted row | scrive | src/endpoints/remove.rs:53 | delete(Some(&pastas), Some(id)) |
| 9 | Removal routes | Upload list | redirect to /list | chiama | src/endpoints/remove.rs:56 | format!("{}/list", ARGS.public_path_as_str()) |

### Upload list browsing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Upload list, Settings, In-memory upload list, Expiry cleanup, Upload |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Upload list | GET /list |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Upload list | list page |
| state change | Upload | expired uploads deleted |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Upload list | click on List in the header | attiva | templates/header.html:51 | /list" style= |
| 2 | Settings | Upload list | MICROBIN_NO_LISTING switch | legge | src/endpoints/list.rs:18 | ARGS.no_listing |
| 3 | In-memory upload list | Upload list | all uploads, sorted newest first | legge | src/endpoints/list.rs:24 | data.pastas.lock().unwrap() |
| 4 | Upload list | Expiry cleanup | upload list to purge | chiama | src/endpoints/list.rs:26 | remove_expired(&mut pastas) |
| 5 | Expiry cleanup | Upload | deletion of expired uploads | scrive | src/util/misc.rs:39 | delete(None, Some(p.id)) |

### QR code display

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Visitor, Upload view, QR code, In-memory upload list, Settings |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | QR code | GET /qr/{id} |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | QR code | SVG QR code of the upload link |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Upload view | click on QR | attiva | templates/upload.html:18 | /qr/{{pasta.id_as_animals()}} |
| 2 | Upload view | QR code | GET /qr/{id} | chiama | templates/upload.html:18 | /qr/{{pasta.id_as_animals()}} |
| 3 | In-memory upload list | QR code | upload type | legge | src/endpoints/qr.rs:22 | data.pastas.lock().unwrap() |
| 4 | Settings | QR code | short path or public path for the encoded link | legge | src/endpoints/qr.rs:47 | ARGS.short_path.as_ref() |

### Admin dashboard access

| field | value |
| --- | --- |
| area | amministrazione |
| types | funzionale |
| nodes | Administrator, Admin login, Admin routes, Settings, In-memory upload list, Expiry cleanup, Admin dashboard |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Admin login | Login button of /auth_admin |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Admin dashboard | admin page with every upload |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Administrator | Admin login | admin username and password | attiva | templates/auth_admin.html:3 | id="auth-form" |
| 2 | Admin login | Admin routes | multipart POST /admin/ (trailing slash trimmed by NormalizePath) | chiama | templates/auth_admin.html:3 | /admin/ |
| 3 | Settings | Admin routes | configured admin username and password | legge | src/endpoints/admin.rs:49 | username != **ARGS.auth_admin_username |
| 4 | Admin routes | Admin login | redirect to /auth_admin/incorrect on wrong credentials | chiama | src/endpoints/admin.rs:51 | /auth_admin/incorrect |
| 5 | In-memory upload list | Admin routes | every upload, sorted newest first | legge | src/endpoints/admin.rs:55 | data.pastas.lock().unwrap() |
| 6 | Admin routes | Expiry cleanup | upload list to purge | chiama | src/endpoints/admin.rs:57 | remove_expired(&mut pastas) |
| 7 | Admin routes | Admin dashboard | uploads, status, warnings, version and settings | chiama | src/endpoints/admin.rs:95 | AdminTemplate { |

### Update availability check

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | funzionale |
| nodes | Admin routes, Settings, Update check, MicroBin API, Admin dashboard |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Admin routes | POST /admin after a successful admin login |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | Admin dashboard | update notice |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Settings | Admin routes | MICROBIN_DISABLE_UPDATE_CHECKING switch | legge | src/endpoints/admin.rs:78 | ARGS.disable_update_checking |
| 2 | Admin routes | Update check | request for the latest version | chiama | src/endpoints/admin.rs:79 | fetch_latest_version().await |
| 3 | Update check | MicroBin API | GET https://api.microbin.eu/version/ | chiama | src/util/version.rs:50 | http_client.get(url).send().await? |
| 4 | MicroBin API | Update check | latest version as JSON | legge | src/util/version.rs:51 | response.json::<Version>() |
| 5 | Admin routes | Admin dashboard | newer version, when there is one | chiama | src/endpoints/admin.rs:101 | update: &update |

### HTTP basic authentication

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Browser, HTTP basic authentication, Settings, New upload |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Browser | any request to /, /upload, /list, /edit, /remove or /admin |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | New upload | protected page served, or 400 Invalid login details |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Browser | username and password typed in the browser dialog | attiva | src/main.rs:145 | HttpAuthentication::basic |
| 2 | Browser | HTTP basic authentication | Authorization: Basic header on the protected scope | chiama | src/main.rs:145 | HttpAuthentication::basic(util::auth::auth_validator) |
| 3 | Settings | HTTP basic authentication | basic auth username that turns the check on | legge | src/main.rs:143 | ARGS.auth_basic_username.is_some() |
| 4 | HTTP basic authentication | New upload | request let through to the home page and the other protected routes | chiama | src/main.rs:147 | .service(create::index) |

### Uploader password check

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Uploader, New upload, Upload creation route, Settings |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | New upload | Save with MICROBIN_READONLY and an uploader password set |

**Effects**

| kind | node | what |
| --- | --- | --- |
| shown value | New upload | incorrect password notice, or the upload goes on |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Uploader | New upload | uploader password | attiva | templates/index.html:268 | name="uploader_password" |
| 2 | New upload | Upload creation route | multipart form with uploader_password | chiama | templates/index.html:373 | xhr.open('POST' |
| 3 | Settings | Upload creation route | read-only mode and configured uploader password | legge | src/endpoints/create.rs:325 | ARGS.readonly && ARGS.uploader_password.is_some() |
| 4 | Upload creation route | New upload | redirect to /incorrect on a mismatch | chiama | src/endpoints/create.rs:329 | /incorrect |

### Expired upload cleanup

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Settings, Expiry cleanup, In-memory upload list, Upload, Attachment storage |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Expiry cleanup | called at the start of view, raw, redirect, file, archive, edit, list, QR, remove and admin requests |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Upload | expired uploads deleted |
| state change | Attachment storage | their files and orphaned folders deleted |
| state change | In-memory upload list | expired uploads dropped |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Settings | Expiry cleanup | MICROBIN_GC_DAYS without reads | legge | src/util/misc.rs:33 | ARGS.gc_days |
| 2 | In-memory upload list | Expiry cleanup | expiry, burn-after limit and last read of each upload | legge | src/util/misc.rs:24 | pastas.retain(\|p\| { |
| 3 | Expiry cleanup | Upload | deleted rows | scrive | src/util/misc.rs:39 | delete(None, Some(p.id)) |
| 4 | Expiry cleanup | Attachment storage | deleted files and orphaned folders | scrive | src/util/misc.rs:89 | fs::remove_dir_all(entry.path()) |

### Daily telemetry report

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Settings, Daily telemetry report, MicroBin API |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Daily telemetry report | at start, then every 24 hours, unless MICROBIN_DISABLE_TELEMETRY |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external message | MicroBin API | settings report received |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Settings | Daily telemetry report | settings with secrets removed | legge | src/util/telemetry.rs:30 | without_secrets() |
| 2 | Daily telemetry report | MicroBin API | JSON settings report, POST /telemetry/ | chiama | src/util/telemetry.rs:34 | https://api.microbin.eu/telemetry/ |

### Startup data load

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Settings, Upload, JSON database file, In-memory upload list, Daily telemetry report |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Settings | microbin started with its arguments and MICROBIN_* variables |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | In-memory upload list | uploads loaded into memory |
| state change | Daily telemetry report | telemetry thread running |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Settings | In-memory upload list | choice of SQLite or JSON storage | legge | src/util/db.rs:8 | if ARGS.json_db { |
| 2 | Upload | In-memory upload list | every stored upload from the pasta table | legge | src/main.rs:97 | pastas: Mutex::new(read_all()) |
| 3 | JSON database file | In-memory upload list | every stored upload from database.json | legge | src/util/db_json.rs:34 | File::open(DATABASE_PATH) |
| 4 | Settings | Daily telemetry report | telemetry thread started unless disabled | attiva | src/main.rs:100 | if !ARGS.disable_telemetry { |

### Upload record in memory and in storage

| field | value |
| --- | --- |
| area | esercizio |
| types | dati |
| nodes | In-memory upload list, Upload, JSON database file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| cambio di un dato | In-memory upload list | any change of an upload |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Upload | SQLite row updated |
| state change | JSON database file | JSON file rewritten |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | In-memory upload list | Upload | upload record kept both in the Mutex list and in the pasta table | stessa informazione | src/main.rs:57 | pub pastas: Mutex<Vec<Pasta>> |
| 2 | In-memory upload list | JSON database file | whole upload list serialized to database.json on every change | stessa informazione | src/util/db_json.rs:28 | serde_json::to_writer(writer, &pasta_data) |

### Continuous integration build and tests

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, CI and release workflows, Web application |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push or pull request on master |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Web application | build and test result of the commit |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | push or pull request on master | attiva | .github/workflows/rust.yml:4 | push: |
| 2 | Github Actions | CI and release workflows | run of the Rust workflow | attiva | .github/workflows/rust.yml:15 | runs-on: ubuntu-latest |
| 3 | CI and release workflows | Web application | debug build of the crate | chiama | .github/workflows/rust.yml:20 | cargo build --verbose |
| 4 | CI and release workflows | Web application | unit tests of the crate | chiama | .github/workflows/rust.yml:22 | cargo test --verbose |

### Clippy code scanning

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, CI and release workflows, Web application, GitHub CodeQL |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Github Actions | Fridays 12:35 UTC, and pushes or pull requests on master |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external message | GitHub CodeQL | code scanning alerts updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | push or pull request on master | attiva | .github/workflows/rust-clippy.yml:13 | push: |
| 2 | Github Actions | CI and release workflows | run of the Clippy workflow, also weekly | attiva | .github/workflows/rust-clippy.yml:19 | cron: '35 12 * * 5' |
| 3 | CI and release workflows | Web application | Clippy lint of all features as JSON | chiama | .github/workflows/rust-clippy.yml:45 | cargo clippy |
| 4 | CI and release workflows | GitHub CodeQL | rust-clippy-results.sarif | scrive | .github/workflows/rust-clippy.yml:51 | github/codeql-action/upload-sarif@v1 |

### Release publishing

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, Github Actions, CI and release workflows, Web application, GitHub, Container deployment, Docker Hub |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | Github Actions | push of a v*.*.* tag |

**Effects**

| kind | node | what |
| --- | --- | --- |
| external message | GitHub | release with binary archives |
| external message | Docker Hub | image for linux/amd64 and linux/arm64 |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Github Actions | push of a version tag | attiva | .github/workflows/release.yml:6 | v[0-9]+.[0-9]+.[0-9]+* |
| 2 | Github Actions | CI and release workflows | release job for ten targets | attiva | .github/workflows/release.yml:56 | runs-on: ${{matrix.os}} |
| 3 | CI and release workflows | Web application | locked release cross-build per target | chiama | .github/workflows/release.yml:97 | actions-rs/cargo@v1 |
| 4 | CI and release workflows | GitHub | tar.gz or zip archive of the binary | scrive | .github/workflows/release.yml:137 | softprops/action-gh-release@v0.1.15 |
| 5 | CI and release workflows | Container deployment | multi-platform image build from the Dockerfile | chiama | .github/workflows/release.yml:173 | docker/build-push-action@v2 |
| 6 | Docker Hub | Container deployment | rust:1 build image | legge | Dockerfile:1 | FROM rust:1 AS build |
| 7 | Container deployment | Docker Hub | pushed image tags | scrive | .github/workflows/release.yml:181 | push: ${{ github.ref_type == 'tag' }} |

### Docker Compose installation

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Operator, Container deployment, GitHub, Docker Hub, Web application |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Operator | bash docker-setup.sh |

**Effects**

| kind | node | what |
| --- | --- | --- |
| state change | Web application | MicroBin running on the chosen port |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Operator | Container deployment | installation directory, public path and port answers | attiva | docker-setup.sh:13 | read install_dir |
| 2 | GitHub | Container deployment | .env and compose.yaml from the master branch | legge | docker-setup.sh:19 | master/.env |
| 3 | Docker Hub | Container deployment | danielszabo99/microbin:latest image | legge | compose.yaml:3 | image: danielszabo99/microbin:latest |
| 4 | Container deployment | Web application | container started with the .env values and the data volume | attiva | docker-setup.sh:38 | docker compose --env-file .env up --detach |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | no |
| amministrazione | yes |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| cargo-crate | . | Cargo.toml |

## 6. Modules

| name | category | kind | surfaces | runnable | root | tool | manifest | lockfile | languages | toolchains | technologies | start | test | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| microbin | module | app | web | yes | . | cargo | Cargo.toml | Cargo.lock | rust, html, javascript, css, shell, dockerfile, yaml, toml | `[{"tool": "rust", "version": "1.88.0", "declared_in": "Cargo.toml"}, {"tool": "rust", "version": "1", "declared_in": "Dockerfile"}, {"tool": "rust", "version": "stable", "declared_in": ".github/workflows/rust-clippy.yml"}, {"tool": "rust", "version": "stable", "declared_in": ".github/workflows/release.yml"}]` | rust, cargo, actix-web, actix-multipart, actix-files, actix-web-httpauth, askama, askama-filters, clap, rusqlite, sqlite, serde, serde_json, reqwest, openssl, rustls, rustls-rustcrypto, webpki-roots, magic-crypt, syntect, rust-embed, qrcode-generator, harsh, linkify, zip, tempfile, bytesize, chrono, env_logger, log, lazy_static, once_cell, futures, rand, mime_guess, sanitize-filename, html-escape, percent-encoding, bytes, highlight.js, aes-js, jszip, docker, docker-compose, distroless, github.actions, clippy | `{"command": "/usr/bin/microbin", "declared_in": "Dockerfile:40", "port": 8080}` | `{"command": "cargo test --verbose", "declared_in": ".github/workflows/rust.yml:22", "runner": "cargo test", "source": "ci"}` | Self-hosted pastebin, file share and URL shortener served as Actix-web server-rendered pages. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry | used_by |
| --- | --- | --- | --- | --- |
|  | database | Cargo.toml:40, src/util/db_sqlite.rs:15 | sqlite | src/util/db_sqlite.rs::rewrite_all_to_db, src/util/db_sqlite.rs::select_all_from_db, src/util/db_sqlite.rs::insert, src/util/db_sqlite.rs::update, src/util/db_sqlite.rs::delete_by_id |
| MicroBin API | servizio o API | src/util/telemetry.rs:34, src/util/version.rs:48 |  | src/util/telemetry.rs::send_telemetry, src/util/version.rs::fetch_latest_version |
|  | servizio o API | .github/workflows/rust.yml:15, .github/workflows/rust-clippy.yml:24, .github/workflows/release.yml:56 | github.actions | .github/workflows/rust.yml, .github/workflows/rust-clippy.yml, .github/workflows/release.yml |
|  | servizio o API | .github/workflows/release.yml:137, docker-setup.sh:19, docker-setup.sh:20 | github | .github/workflows/release.yml, docker-setup.sh |
|  | servizio o API | .github/workflows/rust-clippy.yml:51 | github.codeql | .github/workflows/rust-clippy.yml |
|  | altro | Dockerfile:1, compose.yaml:3, .github/workflows/release.yml:168 | docker-hub | Dockerfile, compose.yaml, .github/workflows/release.yml |

## 9. Entry points

### route

| module | method | path | handler | at | auth | literal |
| --- | --- | --- | --- | --- | --- | --- |
| microbin | GET | / | src/endpoints/create.rs::index | src/endpoints/create.rs:30 | HTTP basic when MICROBIN_BASIC_AUTH_USERNAME is set |  |
| microbin | GET | /{status} | src/endpoints/create.rs::index_with_status | src/endpoints/create.rs:44 | HTTP basic when MICROBIN_BASIC_AUTH_USERNAME is set |  |
| microbin | POST | /upload | src/endpoints/create.rs::create | src/main.rs:161 | HTTP basic when MICROBIN_BASIC_AUTH_USERNAME is set; uploader password when MICROBIN_READONLY and MICROBIN_UPLOADER_PASSWORD |  |
| microbin | GET | /upload/{id} | src/endpoints/pasta.rs::getpasta | src/endpoints/pasta.rs:148 |  |  |
| microbin | POST | /upload/{id} | src/endpoints/pasta.rs::postpasta | src/endpoints/pasta.rs:128 | upload password |  |
| microbin | GET | /p/{id} | src/endpoints/pasta.rs::getshortpasta | src/endpoints/pasta.rs:195 |  |  |
| microbin | POST | /p/{id} | src/endpoints/pasta.rs::postshortpasta | src/endpoints/pasta.rs:138 | upload password |  |
| microbin | GET | /raw/{id} | src/endpoints/pasta.rs::getrawpasta | src/endpoints/pasta.rs:278 |  |  |
| microbin | POST | /raw/{id} | src/endpoints/pasta.rs::postrawpasta | src/endpoints/pasta.rs:348 | upload password |  |
| microbin | GET | /url/{id} | src/endpoints/pasta.rs::redirecturl | src/endpoints/pasta.rs:268 |  |  |
| microbin | GET | /u/{id} | src/endpoints/pasta.rs::shortredirecturl | src/endpoints/pasta.rs:273 |  |  |
| microbin | GET | /qr/{id} | src/endpoints/qr.rs::getqr | src/endpoints/qr.rs:19 |  |  |
| microbin | GET | /file/{id} | src/endpoints/file.rs::get_file | src/endpoints/file.rs:121 |  |  |
| microbin | POST | /secure_file/{id} | src/endpoints/file.rs::post_secure_file | src/endpoints/file.rs:16 | upload password |  |
| microbin | GET | /archive/{id} | src/endpoints/archive.rs::get_archive | src/endpoints/archive.rs:13 |  |  |
| microbin | GET | /static/{_:.*} | src/endpoints/static_resources.rs::static_resources | src/endpoints/static_resources.rs:18 |  |  |
| microbin | GET | /guide | src/endpoints/guide.rs::guide | src/endpoints/guide.rs:11 |  |  |
| microbin | GET | /auth/{id} | src/endpoints/auth_upload.rs::auth_upload | src/endpoints/auth_upload.rs:21 |  |  |
| microbin | GET | /auth/{id}/{status} | src/endpoints/auth_upload.rs::auth_upload_with_status | src/endpoints/auth_upload.rs:56 |  |  |
| microbin | GET | /auth_raw/{id} | src/endpoints/auth_upload.rs::auth_raw_pasta | src/endpoints/auth_upload.rs:96 |  |  |
| microbin | GET | /auth_raw/{id}/{status} | src/endpoints/auth_upload.rs::auth_raw_pasta_with_status | src/endpoints/auth_upload.rs:131 |  |  |
| microbin | GET | /auth_edit_private/{id} | src/endpoints/auth_upload.rs::auth_edit_private | src/endpoints/auth_upload.rs:171 |  |  |
| microbin | GET | /auth_edit_private/{id}/{status} | src/endpoints/auth_upload.rs::auth_edit_private_with_status | src/endpoints/auth_upload.rs:206 |  |  |
| microbin | GET | /auth_file/{id} | src/endpoints/auth_upload.rs::auth_file | src/endpoints/auth_upload.rs:246 |  |  |
| microbin | GET | /auth_file/{id}/{status} | src/endpoints/auth_upload.rs::auth_file_with_status | src/endpoints/auth_upload.rs:281 |  |  |
| microbin | GET | /auth_remove_private/{id} | src/endpoints/auth_upload.rs::auth_remove_private | src/endpoints/auth_upload.rs:321 |  |  |
| microbin | GET | /auth_remove_private/{id}/{status} | src/endpoints/auth_upload.rs::auth_remove_private_with_status | src/endpoints/auth_upload.rs:356 |  |  |
| microbin | GET | /auth_admin | src/endpoints/auth_admin.rs::auth_admin | src/endpoints/auth_admin.rs:12 | HTTP basic when MICROBIN_BASIC_AUTH_USERNAME is set |  |
| microbin | GET | /auth_admin/{status} | src/endpoints/auth_admin.rs::auth_admin_with_status | src/endpoints/auth_admin.rs:24 | HTTP basic when MICROBIN_BASIC_AUTH_USERNAME is set |  |
| microbin | GET | /admin | src/endpoints/admin.rs::get_admin | src/endpoints/admin.rs:22 | HTTP basic when MICROBIN_BASIC_AUTH_USERNAME is set |  |
| microbin | POST | /admin | src/endpoints/admin.rs::post_admin | src/endpoints/admin.rs:29 | admin username and password; HTTP basic when MICROBIN_BASIC_AUTH_USERNAME is set |  |
| microbin | GET | /edit/{id} | src/endpoints/edit.rs::get_edit | src/endpoints/edit.rs:24 | HTTP basic when MICROBIN_BASIC_AUTH_USERNAME is set |  |
| microbin | GET | /edit/{id}/{status} | src/endpoints/edit.rs::get_edit_with_status | src/endpoints/edit.rs:71 | HTTP basic when MICROBIN_BASIC_AUTH_USERNAME is set |  |
| microbin | POST | /edit/{id} | src/endpoints/edit.rs::post_edit | src/endpoints/edit.rs:310 | HTTP basic when set; upload password for read-only or private uploads |  |
| microbin | POST | /edit_private/{id} | src/endpoints/edit.rs::post_edit_private | src/endpoints/edit.rs:123 | HTTP basic when set; upload password |  |
| microbin | POST | /submit_edit_private/{id} | src/endpoints/edit.rs::post_submit_edit_private | src/endpoints/edit.rs:211 | HTTP basic when set; upload password |  |
| microbin | GET | /remove/{id} | src/endpoints/remove.rs::remove | src/endpoints/remove.rs:16 | HTTP basic when MICROBIN_BASIC_AUTH_USERNAME is set |  |
| microbin | POST | /remove/{id} | src/endpoints/remove.rs::post_remove | src/endpoints/remove.rs:68 | HTTP basic when set; upload password or admin password |  |
| microbin | GET | /list | src/endpoints/list.rs::list | src/endpoints/list.rs:16 | HTTP basic when MICROBIN_BASIC_AUTH_USERNAME is set |  |
| microbin | * | * | src/endpoints/errors.rs::not_found | src/main.rs:164 |  | default_service |

### page

| module | template | rendered_by | at | route |
| --- | --- | --- | --- | --- |
| microbin | templates/index.html | src/endpoints/create.rs::index | src/endpoints/create.rs:22 | / |
| microbin | templates/upload.html | src/endpoints/pasta.rs::pastaresponse | src/endpoints/pasta.rs:18 | /upload/{id} |
| microbin | templates/auth_upload.html | src/endpoints/auth_upload.rs::auth_upload | src/endpoints/auth_upload.rs:11 | /auth/{id} |
| microbin | templates/edit.html | src/endpoints/edit.rs::get_edit | src/endpoints/edit.rs:16 | /edit/{id} |
| microbin | templates/list.html | src/endpoints/list.rs::list | src/endpoints/list.rs:10 | /list |
| microbin | templates/qr.html | src/endpoints/qr.rs::getqr | src/endpoints/qr.rs:12 | /qr/{id} |
| microbin | templates/guide.html | src/endpoints/guide.rs::guide | src/endpoints/guide.rs:6 | /guide |
| microbin | templates/auth_admin.html | src/endpoints/auth_admin.rs::auth_admin | src/endpoints/auth_admin.rs:6 | /auth_admin |
| microbin | templates/admin.html | src/endpoints/admin.rs::post_admin | src/endpoints/admin.rs:12 | /admin |
| microbin | templates/error.html | src/endpoints/errors.rs::not_found | src/endpoints/errors.rs:7 |  |

### main

| module | what | symbol | at |
| --- | --- | --- | --- |
| microbin | Actix-web server: loads the uploads, starts telemetry and binds MICROBIN_BIND:MICROBIN_PORT | src/main.rs::main | src/main.rs:61 |

### scheduled

| module | what | symbol | at | schedule |
| --- | --- | --- | --- | --- |
| microbin | posts the settings without secrets to api.microbin.eu | src/util/telemetry.rs::start_telemetry_thread | src/util/telemetry.rs:10 | at start, then every 24 hours |

### test

| module | symbol | at | runner | scope |
| --- | --- | --- | --- | --- |
| microbin | src/util/animalnumbers.rs::test_to_animal_names | src/util/animalnumbers.rs:32 | cargo test | unit |
| microbin | src/util/animalnumbers.rs::test_animal_name_to_u64 | src/util/animalnumbers.rs:56 | cargo test | unit |

## 10. Routes and their callers

| kind | module | method | path | caller | handler | in | middleware |
| --- | --- | --- | --- | --- | --- | --- | --- |
|  | microbin | POST | /upload | templates/index.html:2 | src/endpoints/create.rs::create |  |  |
|  | microbin | POST | /upload | templates/index.html:373 | src/endpoints/create.rs::create |  |  |
|  | microbin | GET | /upload/{id} | templates/list.html:45 | src/endpoints/pasta.rs::getpasta |  |  |
|  | microbin | GET | /upload/{id} | templates/list.html:135 | src/endpoints/pasta.rs::getpasta |  |  |
|  | microbin | GET | /upload/{id} | templates/admin.html:91 | src/endpoints/pasta.rs::getpasta |  |  |
|  | microbin | GET | /upload/{id} | templates/qr.html:4 | src/endpoints/pasta.rs::getpasta |  |  |
|  | microbin | GET | /upload/{id} | templates/upload.html:28 | src/endpoints/pasta.rs::getpasta |  |  |
| redirect | microbin | GET | /upload/{id} | src/endpoints/create.rs:411 | src/endpoints/pasta.rs::getpasta |  |  |
| redirect | microbin | GET | /upload/{id} | src/endpoints/edit.rs:383 | src/endpoints/pasta.rs::getpasta |  |  |
|  | microbin | POST | /upload/{id} | templates/auth_upload.html:5 | src/endpoints/pasta.rs::postpasta | src/endpoints/auth_upload.rs:43 |  |
|  | microbin | POST | /raw/{id} | templates/auth_upload.html:5 | src/endpoints/pasta.rs::postrawpasta | src/endpoints/auth_upload.rs:118 |  |
|  | microbin | POST | /edit_private/{id} | templates/auth_upload.html:5 | src/endpoints/edit.rs::post_edit_private | src/endpoints/auth_upload.rs:193 |  |
|  | microbin | POST | /secure_file/{id} | templates/auth_upload.html:5 | src/endpoints/file.rs::post_secure_file | src/endpoints/auth_upload.rs:268 |  |
|  | microbin | POST | /remove/{id} | templates/auth_upload.html:5 | src/endpoints/remove.rs::post_remove | src/endpoints/auth_upload.rs:343 |  |
|  | microbin | GET | /raw/{id} | templates/upload.html:15 | src/endpoints/pasta.rs::getrawpasta |  |  |
|  | microbin | GET | /raw/{id} | templates/list.html:67 | src/endpoints/pasta.rs::getrawpasta |  |  |
|  | microbin | GET | /raw/{id} | templates/admin.html:125 | src/endpoints/pasta.rs::getrawpasta |  |  |
|  | microbin | GET | /url/{id} | templates/list.html:154 | src/endpoints/pasta.rs::redirecturl |  |  |
|  | microbin | GET | /url/{id} | templates/qr.html:10 | src/endpoints/pasta.rs::redirecturl |  |  |
|  | microbin | GET | /qr/{id} | templates/upload.html:18 | src/endpoints/qr.rs::getqr |  |  |
|  | microbin | GET | /file/{id} | templates/upload.html:173 | src/endpoints/file.rs::get_file |  |  |
|  | microbin | GET | /file/{id} | templates/assets/file_card.html:36 | src/endpoints/file.rs::get_file |  |  |
|  | microbin | GET | /file/{id} | templates/list.html:76 | src/endpoints/file.rs::get_file |  |  |
|  | microbin | GET | /file/{id} | templates/admin.html:128 | src/endpoints/file.rs::get_file |  |  |
|  | microbin | POST | /secure_file/{id} | templates/upload.html:349 | src/endpoints/file.rs::post_secure_file |  |  |
|  | microbin | GET | /archive/{id} | templates/upload.html:43 | src/endpoints/archive.rs::get_archive |  |  |
|  | microbin | GET | /static/{_:.*} | templates/header.html:18 | src/endpoints/static_resources.rs::static_resources |  |  |
|  | microbin | GET | /static/{_:.*} | templates/header.html:15 | src/endpoints/static_resources.rs::static_resources |  |  |
|  | microbin | GET | /static/{_:.*} | templates/index.html:289 | src/endpoints/static_resources.rs::static_resources |  |  |
|  | microbin | GET | /static/{_:.*} | templates/upload.html:211 | src/endpoints/static_resources.rs::static_resources |  |  |
|  | microbin | GET | /guide | templates/header.html:54 | src/endpoints/guide.rs::guide |  |  |
|  | microbin | GET | /list | templates/header.html:51 | src/endpoints/list.rs::list |  |  |
| redirect | microbin | GET | /list | src/endpoints/remove.rs:56 | src/endpoints/list.rs::list |  |  |
|  | microbin | GET | /edit/{id} | templates/upload.html:20 | src/endpoints/edit.rs::get_edit |  |  |
|  | microbin | GET | /edit/{id} | templates/list.html:91 | src/endpoints/edit.rs::get_edit |  |  |
|  | microbin | POST | /edit/{id} | templates/edit.html:2 | src/endpoints/edit.rs::post_edit | src/endpoints/edit.rs:57 |  |
|  | microbin | POST | /submit_edit_private/{id} | templates/edit.html:2 | src/endpoints/edit.rs::post_submit_edit_private | src/endpoints/edit.rs:193 |  |
|  | microbin | GET | /remove/{id} | templates/upload.html:23 | src/endpoints/remove.rs::remove |  |  |
|  | microbin | GET | /remove/{id} | templates/list.html:96 | src/endpoints/remove.rs::remove |  |  |
|  | microbin | GET | /remove/{id} | templates/admin.html:154 | src/endpoints/remove.rs::remove |  |  |
|  | microbin | POST | /admin | templates/auth_admin.html:3 | src/endpoints/admin.rs::post_admin |  | src/main.rs:107 |
| redirect | microbin | GET | /auth_admin | src/endpoints/admin.rs:25 | src/endpoints/auth_admin.rs::auth_admin |  |  |
| redirect | microbin | GET | /auth_admin/{status} | src/endpoints/admin.rs:51 | src/endpoints/auth_admin.rs::auth_admin_with_status |  |  |
| redirect | microbin | GET | /auth/{id} | src/endpoints/pasta.rs:58 | src/endpoints/auth_upload.rs::auth_upload |  |  |
| redirect | microbin | GET | /auth/{id}/{status} | src/endpoints/create.rs:395 | src/endpoints/auth_upload.rs::auth_upload_with_status |  |  |
| redirect | microbin | GET | /auth_raw/{id} | src/endpoints/pasta.rs:311 | src/endpoints/auth_upload.rs::auth_raw_pasta |  |  |
| redirect | microbin | GET | /auth_edit_private/{id} | src/endpoints/edit.rs:48 | src/endpoints/auth_upload.rs::auth_edit_private |  |  |
| redirect | microbin | GET | /auth_file/{id} | src/endpoints/file.rs:182 | src/endpoints/auth_upload.rs::auth_file |  |  |
| redirect | microbin | GET | /auth_remove_private/{id} | src/endpoints/remove.rs:34 | src/endpoints/auth_upload.rs::auth_remove_private |  |  |
| redirect | microbin | GET | /auth_remove_private/{id}/{status} | src/endpoints/remove.rs:141 | src/endpoints/auth_upload.rs::auth_remove_private_with_status |  |  |
| redirect | microbin | GET | /{status} | src/endpoints/create.rs:329 | src/endpoints/create.rs::index_with_status |  |  |
|  | microbin | GET | / | templates/header.html:47 | src/endpoints/create.rs::index |  |  |
|  | microbin | GET | / | templates/list.html:7 | src/endpoints/create.rs::index |  |  |
|  | microbin | GET | / | templates/error.html:7 | src/endpoints/create.rs::index |  |  |
| redirect | microbin | GET | / | src/endpoints/edit.rs:40 | src/endpoints/create.rs::index |  |  |
| redirect | microbin | GET | / | src/endpoints/edit.rs:92 | src/endpoints/create.rs::index |  |  |
| redirect | microbin | GET | / | src/endpoints/list.rs:20 | src/endpoints/create.rs::index |  |  |
|  | microbin | GET | /upload/{id} | templates/list.html:71 | src/endpoints/pasta.rs::getpasta |  |  |
|  | microbin | GET | /upload/{id} | templates/admin.html:201 | src/endpoints/pasta.rs::getpasta |  |  |
|  | microbin | GET | /upload/{id} | templates/qr.html:14 | src/endpoints/pasta.rs::getpasta |  |  |
| redirect | microbin | GET | /upload/{id} | src/endpoints/remove.rs:159 | src/endpoints/pasta.rs::getpasta |  |  |
|  | microbin | GET | /raw/{id} | templates/admin.html:232 | src/endpoints/pasta.rs::getrawpasta |  |  |
|  | microbin | GET | /file/{id} | templates/admin.html:236 | src/endpoints/file.rs::get_file |  |  |
|  | microbin | GET | /file/{id} | templates/assets/file_card.html:4 | src/endpoints/file.rs::get_file |  |  |
|  | microbin | GET | /file/{id} | templates/assets/file_card.html:5 | src/endpoints/file.rs::get_file |  |  |
|  | microbin | GET | /file/{id} | templates/assets/file_card.html:8 | src/endpoints/file.rs::get_file |  |  |
|  | microbin | GET | /file/{id} | templates/upload.html:103 | src/endpoints/file.rs::get_file |  |  |
|  | microbin | GET | /file/{id} | templates/upload.html:114 | src/endpoints/file.rs::get_file |  |  |
|  | microbin | GET | /file/{id} | templates/upload.html:119 | src/endpoints/file.rs::get_file |  |  |
|  | microbin | GET | /file/{id} | templates/upload.html:130 | src/endpoints/file.rs::get_file |  |  |
|  | microbin | GET | /file/{id} | templates/upload.html:135 | src/endpoints/file.rs::get_file |  |  |
|  | microbin | GET | /file/{id} | templates/upload.html:186 | src/endpoints/file.rs::get_file |  |  |
|  | microbin | GET | /remove/{id} | templates/admin.html:262 | src/endpoints/remove.rs::remove |  |  |
|  | microbin | GET | /remove/{id} | templates/list.html:164 | src/endpoints/remove.rs::remove |  |  |
|  | microbin | GET | /edit/{id} | templates/list.html:159 | src/endpoints/edit.rs::get_edit |  |  |
| redirect | microbin | GET | /edit/{id}/{status} | src/endpoints/edit.rs:272 | src/endpoints/edit.rs::get_edit_with_status |  |  |
| redirect | microbin | GET | /edit/{id}/{status} | src/endpoints/edit.rs:361 | src/endpoints/edit.rs::get_edit_with_status |  |  |
| redirect | microbin | GET | /edit/{id}/{status} | src/endpoints/edit.rs:369 | src/endpoints/edit.rs::get_edit_with_status |  |  |
| redirect | microbin | GET | /auth_edit_private/{id} | src/endpoints/edit.rs:100 | src/endpoints/auth_upload.rs::auth_edit_private |  |  |
| redirect | microbin | GET | /auth_edit_private/{id}/{status} | src/endpoints/edit.rs:179 | src/endpoints/auth_upload.rs::auth_edit_private_with_status |  |  |
| redirect | microbin | GET | /auth_edit_private/{id}/{status} | src/endpoints/edit.rs:289 | src/endpoints/auth_upload.rs::auth_edit_private_with_status |  |  |
| redirect | microbin | GET | /auth/{id} | src/endpoints/pasta.rs:384 | src/endpoints/auth_upload.rs::auth_upload |  |  |
| redirect | microbin | GET | /auth/{id}/{status} | src/endpoints/pasta.rs:84 | src/endpoints/auth_upload.rs::auth_upload_with_status |  |  |
| redirect | microbin | GET | /auth/{id}/{status} | src/endpoints/pasta.rs:408 | src/endpoints/auth_upload.rs::auth_upload_with_status |  |  |
| redirect | microbin | GET | /auth/{id}/{status} | src/endpoints/edit.rs:301 | src/endpoints/auth_upload.rs::auth_upload_with_status |  |  |
| redirect | microbin | GET | /list | src/endpoints/remove.rs:134 | src/endpoints/list.rs::list |  |  |
| redirect | microbin | GET | /auth_remove_private/{id}/{status} | src/endpoints/remove.rs:149 | src/endpoints/auth_upload.rs::auth_remove_private_with_status |  |  |
|  | microbin | GET | /guide | templates/index.html:6 | src/endpoints/guide.rs::guide |  |  |
|  | microbin | GET | /guide | templates/index.html:125 | src/endpoints/guide.rs::guide |  |  |
|  | microbin | GET | /guide | templates/index.html:171 | src/endpoints/guide.rs::guide |  |  |
|  | microbin | GET | /guide | templates/index.html:213 | src/endpoints/guide.rs::guide |  |  |
|  | microbin | GET | /guide | templates/index.html:242 | src/endpoints/guide.rs::guide |  |  |
|  | microbin | GET | /guide | templates/upload.html:56 | src/endpoints/guide.rs::guide |  |  |
|  | microbin | GET | /guide | templates/auth_upload.html:13 | src/endpoints/guide.rs::guide |  |  |
|  | microbin | GET | /guide | templates/auth_upload.html:71 | src/endpoints/guide.rs::guide |  |  |
|  | microbin | GET | /guide | templates/edit.html:14 | src/endpoints/guide.rs::guide |  |  |
|  | microbin | GET | /static/{_:.*} | templates/header.html:13 | src/endpoints/static_resources.rs::static_resources |  |  |
|  | microbin | GET | /static/{_:.*} | templates/header.html:42 | src/endpoints/static_resources.rs::static_resources |  |  |
|  | microbin | GET | /static/{_:.*} | templates/upload.html:212 | src/endpoints/static_resources.rs::static_resources |  |  |
|  | microbin | GET | /static/{_:.*} | templates/upload.html:214 | src/endpoints/static_resources.rs::static_resources |  |  |
|  | microbin | POST | /upload/{id} | templates/auth_upload.html:63 | src/endpoints/pasta.rs::postpasta | src/endpoints/auth_upload.rs:43 |  |
|  | microbin | POST | /raw/{id} | templates/auth_upload.html:63 | src/endpoints/pasta.rs::postrawpasta | src/endpoints/auth_upload.rs:118 |  |
|  | microbin | POST | /edit_private/{id} | templates/auth_upload.html:63 | src/endpoints/edit.rs::post_edit_private | src/endpoints/auth_upload.rs:193 |  |
|  | microbin | POST | /secure_file/{id} | templates/auth_upload.html:63 | src/endpoints/file.rs::post_secure_file | src/endpoints/auth_upload.rs:268 |  |
|  | microbin | POST | /remove/{id} | templates/auth_upload.html:63 | src/endpoints/remove.rs::post_remove | src/endpoints/auth_upload.rs:343 |  |

## 11. Calls to external services

| to | what | caller | used_by |
| --- | --- | --- | --- |
| sqlite | rusqlite connection to {data_dir}/database.sqlite to rewrite the pasta table | src/util/db_sqlite.rs:15 | src/util/db_sqlite.rs:103 |
| MicroBin API | daily POST of the settings without secrets to /telemetry/ | src/util/telemetry.rs:34 |  |
| MicroBin API | GET of the latest version from /version/ for the admin dashboard | src/util/version.rs:50 |  |
| github | upload of the release archive to the tag's GitHub release | .github/workflows/release.yml:137 |  |
| github.codeql | SARIF upload of the Clippy findings | .github/workflows/rust-clippy.yml:51 |  |
| docker-hub | login to Docker Hub with the repository secrets | .github/workflows/release.yml:168 |  |
| docker-hub | multi-platform image build and push | .github/workflows/release.yml:173 |  |
| docker-hub | pull of the rust:1 build image | Dockerfile:1 |  |
| docker-hub | pull of danielszabo99/microbin:latest | compose.yaml:3 |  |
| github | raw download of .env from the master branch | docker-setup.sh:19 |  |
| github | raw download of compose.yaml from the master branch | docker-setup.sh:20 |  |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| sqlite/pasta | SQLite table | src/util/db_sqlite.rs:28, src/util/db_sqlite.rs:108 | entità | src/util/db_sqlite.rs::insert, src/util/db_sqlite.rs::update, src/util/db_sqlite.rs::delete_by_id, src/util/db_sqlite.rs::rewrite_all_to_db, src/endpoints/create.rs::create, src/endpoints/pasta.rs::pastaresponse, src/endpoints/pasta.rs::urlresponse, src/endpoints/pasta.rs::getrawpasta, src/endpoints/pasta.rs::postrawpasta, src/endpoints/edit.rs::post_edit, src/endpoints/edit.rs::post_edit_private, src/endpoints/edit.rs::post_submit_edit_private, src/endpoints/remove.rs::remove, src/endpoints/remove.rs::post_remove, src/util/misc.rs::remove_expired | src/util/db_sqlite.rs::select_all_from_db, src/main.rs::main |
| json/database.json | JSON file of all uploads | src/util/db_json.rs:7 | filesystem | src/util/db_json.rs::save_to_file, src/util/db.rs::insert, src/util/db.rs::update, src/util/db.rs::delete | src/util/db_json.rs::load_from_file, src/main.rs::main |
| files/attachments | folder per upload under {data_dir}/attachments | src/endpoints/create.rs:276, src/util/misc.rs:79 | filesystem | src/endpoints/create.rs::create, src/util/misc.rs::encrypt_file, src/util/misc.rs::remove_expired, src/endpoints/remove.rs::remove, src/endpoints/remove.rs::post_remove | src/endpoints/file.rs::get_file, src/endpoints/file.rs::post_secure_file, src/endpoints/archive.rs::get_archive, src/util/misc.rs::encrypt_file |
| memory/pastas | in-memory Mutex<Vec<Pasta>> of AppState | src/main.rs:57, src/main.rs:97 | altro | src/main.rs::main, src/endpoints/create.rs::create, src/endpoints/pasta.rs::pastaresponse, src/endpoints/pasta.rs::urlresponse, src/endpoints/pasta.rs::getrawpasta, src/endpoints/pasta.rs::postrawpasta, src/endpoints/edit.rs::post_edit, src/endpoints/edit.rs::post_edit_private, src/endpoints/edit.rs::post_submit_edit_private, src/endpoints/remove.rs::remove, src/endpoints/remove.rs::post_remove, src/util/misc.rs::remove_expired | src/endpoints/pasta.rs::pastaresponse, src/endpoints/pasta.rs::urlresponse, src/endpoints/pasta.rs::getrawpasta, src/endpoints/pasta.rs::postrawpasta, src/endpoints/file.rs::get_file, src/endpoints/file.rs::post_secure_file, src/endpoints/archive.rs::get_archive, src/endpoints/qr.rs::getqr, src/endpoints/list.rs::list, src/endpoints/admin.rs::post_admin, src/endpoints/edit.rs::get_edit, src/endpoints/edit.rs::get_edit_with_status, src/endpoints/edit.rs::post_edit, src/endpoints/edit.rs::post_edit_private, src/endpoints/edit.rs::post_submit_edit_private, src/endpoints/remove.rs::remove, src/endpoints/remove.rs::post_remove, src/endpoints/auth_upload.rs::auth_upload, src/endpoints/auth_upload.rs::auth_upload_with_status, src/endpoints/auth_upload.rs::auth_raw_pasta, src/endpoints/auth_upload.rs::auth_raw_pasta_with_status, src/endpoints/auth_upload.rs::auth_edit_private, src/endpoints/auth_upload.rs::auth_edit_private_with_status, src/endpoints/auth_upload.rs::auth_file, src/endpoints/auth_upload.rs::auth_file_with_status, src/endpoints/auth_upload.rs::auth_remove_private, src/endpoints/auth_upload.rs::auth_remove_private_with_status |

## 13. Configuration

| declared_in | key | reads |
| --- | --- | --- |
| src/args.rs:17, compose.yaml:16 | MICROBIN_BASIC_AUTH_USERNAME | src/main.rs:143 |
| src/args.rs:20, compose.yaml:17 | MICROBIN_BASIC_AUTH_PASSWORD | src/util/auth.rs:16 |
| src/args.rs:23, compose.yaml:18 | MICROBIN_ADMIN_USERNAME | src/endpoints/admin.rs:49 |
| src/args.rs:26, compose.yaml:19 | MICROBIN_ADMIN_PASSWORD | src/endpoints/admin.rs:49, src/endpoints/remove.rs:92 |
| src/args.rs:29, compose.yaml:20 | MICROBIN_EDITABLE | src/endpoints/create.rs:131 |
| src/args.rs:32, compose.yaml:21 | MICROBIN_FOOTER_TEXT | templates/footer.html:4 |
| src/args.rs:35, compose.yaml:22 | MICROBIN_HIDE_FOOTER | templates/footer.html:1 |
| src/args.rs:38, compose.yaml:23 | MICROBIN_HIDE_HEADER | templates/header.html:34 |
| src/args.rs:41, compose.yaml:24 | MICROBIN_HIDE_LOGO | templates/header.html:38 |
| src/args.rs:44, compose.yaml:25 | MICROBIN_NO_LISTING | src/endpoints/list.rs:18 |
| src/args.rs:47, compose.yaml:26 | MICROBIN_HIGHLIGHTSYNTAX | templates/guide.html:24 |
| src/args.rs:50, compose.yaml:6 | MICROBIN_PORT | src/main.rs:166 |
| src/args.rs:53, compose.yaml:27 | MICROBIN_BIND | src/main.rs:166 |
| src/args.rs:56, compose.yaml:28 | MICROBIN_PRIVATE | templates/index.html:211 |
| src/args.rs:59, compose.yaml:29 | MICROBIN_PURE_HTML | templates/header.html:16 |
| src/args.rs:62, compose.yaml:31 | MICROBIN_JSON_DB | src/util/db.rs:8 |
| src/args.rs:65, compose.yaml:32 | MICROBIN_PUBLIC_PATH | src/endpoints/admin.rs:66, src/args.rs:164 |
| src/args.rs:68, compose.yaml:33 | MICROBIN_SHORT_PATH | src/endpoints/qr.rs:47, src/args.rs:172 |
| src/args.rs:71, compose.yaml:35 | MICROBIN_UPLOADER_PASSWORD | src/endpoints/create.rs:325 |
| src/args.rs:74, compose.yaml:34 | MICROBIN_READONLY | src/endpoints/create.rs:325, templates/index.html:263 |
| src/args.rs:77, compose.yaml:36 | MICROBIN_SHOW_READ_STATS | templates/upload.html:199 |
| src/args.rs:80, compose.yaml:37 | MICROBIN_TITLE | templates/header.html:5 |
| src/args.rs:83, compose.yaml:38 | MICROBIN_THREADS | src/main.rs:167 |
| src/args.rs:86, compose.yaml:39 | MICROBIN_GC_DAYS | src/util/misc.rs:33 |
| src/args.rs:89, compose.yaml:40 | MICROBIN_ENABLE_BURN_AFTER | templates/guide.html:14 |
| src/args.rs:92, compose.yaml:41 | MICROBIN_DEFAULT_BURN_AFTER | templates/index.html:127 |
| src/args.rs:95, compose.yaml:42 | MICROBIN_WIDE | templates/header.html:24 |
| src/args.rs:98, compose.yaml:43 | MICROBIN_QR | templates/upload.html:17 |
| src/args.rs:101, compose.yaml:44 | MICROBIN_ETERNAL_PASTA | src/endpoints/create.rs:93 |
| src/args.rs:104, compose.yaml:45 | MICROBIN_ENABLE_READONLY | src/endpoints/create.rs:174 |
| src/args.rs:107, compose.yaml:46 | MICROBIN_DEFAULT_EXPIRY | src/endpoints/create.rs:140 |
| src/args.rs:110 | MICROBIN_MAX_EXPIRY | src/endpoints/create.rs:207 |
| src/args.rs:113, compose.yaml:30 | MICROBIN_DATA_DIR | src/main.rs:81, src/util/db_sqlite.rs:15 |
| src/args.rs:116, compose.yaml:47 | MICROBIN_NO_FILE_UPLOAD | src/endpoints/create.rs:255 |
| src/args.rs:119, compose.yaml:48 | MICROBIN_CUSTOM_CSS | templates/header.html:16 |
| src/args.rs:122, compose.yaml:49 | MICROBIN_HASH_IDS | src/endpoints/create.rs:387 |
| src/args.rs:125, compose.yaml:57 | MICROBIN_LIST_SERVER | src/args.rs:226 |
| src/args.rs:128, compose.yaml:56 | MICROBIN_DISABLE_TELEMETRY | src/main.rs:100 |
| src/args.rs:131, compose.yaml:55 | MICROBIN_DISABLE_UPDATE_CHECKING | src/endpoints/admin.rs:78 |
| src/args.rs:134, compose.yaml:50 | MICROBIN_ENCRYPTION_CLIENT_SIDE | templates/index.html:211 |
| src/args.rs:137, compose.yaml:51 | MICROBIN_ENCRYPTION_SERVER_SIDE | templates/index.html:211 |
| src/args.rs:140, compose.yaml:52 | MICROBIN_DEFAULT_PRIVACY | src/endpoints/create.rs:36 |
| src/args.rs:145, compose.yaml:53 | MICROBIN_MAX_FILE_SIZE_ENCRYPTED_MB | src/endpoints/create.rs:298, templates/index.html:427 |
| src/args.rs:152, compose.yaml:54 | MICROBIN_MAX_FILE_SIZE_UNENCRYPTED_MB | src/endpoints/create.rs:299 |
| src/args.rs:159 | MICROBIN_DEFAULT_VIEW | src/args.rs:249 |

## 14. Commands the project declares

| kind | unit | interface | root | argv | source | grade | declared_in | has | what | runner | scope | before | needs | in_daodan | note | from_docs | surface | port | port_in | configured_in | whole_system |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | microbin |  | . | cargo, test, --verbose | ci | dichiarato | .github/workflows/rust.yml:22 | cargo test --verbose | Runs the crate's unit tests (two #[test] functions in src/util/animalnumbers.rs) on ubuntu-latest for every push and pull request on master. | cargo test | unit | `[{"root": ".", "argv": ["cargo", "build", "--verbose"], "declared_in": ".github/workflows/rust.yml:20"}]` | `{"env": [{"name": "CARGO_TERM_COLOR", "at": ".github/workflows/rust.yml:10"}]}` | not measured |  |  |  |  |  |  |  |
| builds | microbin |  | . | cargo, build, --verbose | ci | dichiarato | .github/workflows/rust.yml:20 | cargo build --verbose | Debug build of the crate with the default features in the Rust CI workflow. |  |  |  | `{"env": [{"name": "CARGO_TERM_COLOR", "at": ".github/workflows/rust.yml:10"}]}` | not measured |  |  |  |  |  |  |  |
| builds | microbin |  | . | cargo, build, --release | project | dichiarato | Dockerfile:12 | cargo build --release | Release build of the binary inside the rust:1 build stage of the Dockerfile; the binary is copied into a distroless image. |  |  | `[{"root": ".", "argv": ["apt-get", "update"], "declared_in": "Dockerfile:6"}, {"root": ".", "argv": ["apt-get", "-y", "install", "--no-install-recommends", "ca-certificates", "tzdata"], "declared_in": "Dockerfile:7"}]` | `{"env": [{"name": "CARGO_NET_GIT_FETCH_WITH_CLI", "at": "Dockerfile:12"}]}` | not measured | Runs in WORKDIR /app of the build stage (Dockerfile:3) after COPY . . |  |  |  |  |  |  |
| prepares | microbin |  | . | apt-get, -y, install, --no-install-recommends, ca-certificates, tzdata | project | dichiarato | Dockerfile:7 | apt-get -y install --no-install-recommends ca-certificates tzdata | Installs CA certificates and time zone data in the build stage; both are copied into the runtime image. |  |  | `[{"root": ".", "argv": ["apt-get", "update"], "declared_in": "Dockerfile:6"}]` | `{"env": [{"name": "DEBIAN_FRONTEND", "at": "Dockerfile:5"}]}` | not measured | WORKDIR /app (Dockerfile:3). |  |  |  |  |  |  |
| prepares | microbin |  | . | cargo, install, microbin | project | dichiarato | README.md:24 | cargo install microbin; | Installs the published microbin crate from crates.io as documented in the README. |  |  |  |  | not measured |  | yes |  |  |  |  |  |
| prepares | microbin |  | . | sudo, apt-get, install, -y, libssl-dev | ci | dichiarato | .github/workflows/release.yml:84 | run: sudo apt-get install -y libssl-dev | Installs the OpenSSL headers before the release build of each target. |  |  |  |  | not measured | Only on the Linux runners of the release matrix (if: runner.os == 'Linux', .github/workflows/release.yml:83). |  |  |  |  |  |  |
| builds | microbin |  | . | docker, build, . | convention | dichiarato | Dockerfile:1 | FROM rust:1 AS build | Builds the two-stage image: release build in rust:1, binary copied into distroless cc-debian12. |  |  |  | `{"tools": [{"name": "docker", "at": "Dockerfile:1"}]}` | not measured | The release job builds and pushes the same Dockerfile for linux/amd64 and linux/arm64 with docker/build-push-action (.github/workflows/release.yml:173), passing build-args REPO and VER that the Dockerfile does not declare. |  |  |  |  |  |  |
| starts | microbin | Web application | . | /usr/bin/microbin | project | dichiarato | Dockerfile:40 | ENTRYPOINT ["/usr/bin/microbin"] | Entry point of the distroless runtime image: starts the Actix-web server on MICROBIN_BIND:MICROBIN_PORT (0.0.0.0:8080 by default) as user 65532. |  |  |  |  | not measured | WORKDIR /app (Dockerfile:19); data in the /app/microbin_data volume. |  | web | 8080 | Dockerfile:38 | src/args.rs:50 |  |
| starts |  | Web application | . | docker, compose, --env-file, .env, up, --detach | project | dichiarato | docker-setup.sh:38 | docker compose --env-file .env up --detach | Starts the published danielszabo99/microbin:latest container with every MICROBIN_* variable taken from .env; the host port is MICROBIN_PORT mapped to 8080. |  |  |  |  | not measured | docker-setup.sh first downloads .env and compose.yaml from the master branch into the chosen folder and asks the port and public path. |  | web | 8080 | compose.yaml:6 | compose.yaml:3 | yes |
| starts | microbin | Web application | . | microbin | project | dichiarato | README.md:27 | microbin | Starts the installed binary with the MICROBIN_* variables exported by sourcing .env, as the README documents. |  |  | `[{"root": ".", "argv": ["cargo", "install", "microbin"], "declared_in": "README.md:24"}, {"root": ".", "argv": ["curl", "-L", "-O", "https://raw.githubusercontent.com/szabodanika/microbin/master/.env"], "declared_in": "README.md:25"}, {"root": ".", "argv": ["source", ".env"], "declared_in": "README.md:26"}]` |  | not measured |  | yes | web | 8080 | src/args.rs:50 | src/args.rs:50 |  |
| starts | microbin |  | . | cargo, run | convention | dichiarato | Cargo.toml:2 | name = "microbin" | Starts the pastebin server from source. |  |  |  |  | not measured |  |  | web | 8080 | src/args.rs:50 |  |  |

## 15. Commands proposed where the project declares none

None.

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| MICROBIN_BASIC_AUTH_USERNAME | Username of the optional HTTP basic authentication; when set, basic auth guards the protected scope (src/main.rs:143). | no | microbin | starts | src/args.rs:17 | no |  | `[{"where": "compose", "at": "compose.yaml:16", "how": "reference"}]` |
| MICROBIN_BASIC_AUTH_PASSWORD | Password of the optional HTTP basic authentication (src/util/auth.rs:16). | yes | microbin | starts | src/args.rs:20 | no |  | `[{"where": "compose", "at": "compose.yaml:17", "how": "reference"}]` |
| MICROBIN_ADMIN_USERNAME | Admin login username, admin by default (checked at src/endpoints/admin.rs:49). | no | microbin | starts | src/args.rs:23 | no | src/args.rs:23 | `[{"where": "compose", "at": "compose.yaml:18", "how": "reference"}, {"where": "env file", "at": ".env", "how": "literal"}]` |
| MICROBIN_ADMIN_PASSWORD | Admin login password (src/endpoints/admin.rs:49); also accepted to remove any upload (src/endpoints/remove.rs:92). Its default is a literal in the source. | yes | microbin | starts | src/args.rs:26 | no | src/args.rs:26 | `[{"where": "compose", "at": "compose.yaml:19", "how": "reference"}, {"where": "env file", "at": ".env", "how": "literal"}]` |
| MICROBIN_EDITABLE | Whether new uploads can be edited, true by default (copied into each upload at src/endpoints/create.rs:131). | no | microbin | starts | src/args.rs:29 | no | src/args.rs:29 | `[{"where": "compose", "at": "compose.yaml:20", "how": "reference"}, {"where": "env file", "at": ".env", "how": "literal"}]` |
| MICROBIN_FOOTER_TEXT | Custom footer text (templates/footer.html:4). | no | microbin | starts | src/args.rs:32 | no |  | `[{"where": "compose", "at": "compose.yaml:21", "how": "reference"}]` |
| MICROBIN_HIDE_FOOTER | Hides the page footer (templates/footer.html:1). | no | microbin | starts | src/args.rs:35 | no |  | `[{"where": "compose", "at": "compose.yaml:22", "how": "reference"}, {"where": "env file", "at": ".env", "how": "literal"}]` |
| MICROBIN_HIDE_HEADER | Hides the page header (templates/header.html:34). | no | microbin | starts | src/args.rs:38 | no |  | `[{"where": "compose", "at": "compose.yaml:23", "how": "reference"}, {"where": "env file", "at": ".env", "how": "literal"}]` |
| MICROBIN_HIDE_LOGO | Hides the logo in the header (templates/header.html:38). | no | microbin | starts | src/args.rs:41 | no |  | `[{"where": "compose", "at": "compose.yaml:24", "how": "reference"}, {"where": "env file", "at": ".env", "how": "literal"}]` |
| MICROBIN_NO_LISTING | Turns off the /list page (src/endpoints/list.rs:18). | no | microbin | starts | src/args.rs:44 | no |  | `[{"where": "compose", "at": "compose.yaml:25", "how": "reference"}, {"where": "env file", "at": ".env", "how": "literal"}]` |
| MICROBIN_HIGHLIGHTSYNTAX | Syntax highlighting of text uploads, true by default (templates/guide.html:24). | no | microbin | starts | src/args.rs:47 | no | src/args.rs:47 | `[{"where": "compose", "at": "compose.yaml:26", "how": "reference"}, {"where": "env file", "at": ".env", "how": "literal"}]` |
| MICROBIN_PORT | Port the server binds, 8080 by default (src/main.rs:166); compose uses it only as the host side of the port mapping (compose.yaml:6). | no | microbin | starts | src/args.rs:50 | no | src/args.rs:50 | `[{"where": "env file", "at": ".env", "how": "literal"}, {"where": "script", "at": "docker-setup.sh:32", "how": "variable"}]` |
| MICROBIN_BIND | Address the server binds, 0.0.0.0 by default (src/main.rs:166). | no | microbin | starts | src/args.rs:53 | no | src/args.rs:53 | `[{"where": "compose", "at": "compose.yaml:27", "how": "reference"}, {"where": "env file", "at": ".env", "how": "literal"}]` |
| MICROBIN_PRIVATE | Offers the private privacy levels in the upload form, true by default (templates/index.html:211). | no | microbin | starts | src/args.rs:56 | no | src/args.rs:56 | `[{"where": "compose", "at": "compose.yaml:28", "how": "reference"}, {"where": "env file", "at": ".env", "how": "literal"}]` |
| MICROBIN_PURE_HTML | Serves the pages without the bundled stylesheet (templates/header.html:16). | no | microbin | starts | src/args.rs:59 | no |  | `[{"where": "compose", "at": "compose.yaml:29", "how": "reference"}, {"where": "env file", "at": ".env", "how": "literal"}]` |
| MICROBIN_JSON_DB | Keeps the uploads in pasta_data/database.json instead of SQLite (src/util/db.rs:8). | no | microbin | starts | src/args.rs:62 | no |  | `[{"where": "compose", "at": "compose.yaml:31", "how": "reference"}, {"where": "env file", "at": ".env", "how": "literal"}]` |
| MICROBIN_PUBLIC_PATH | Public URL of the instance (docker-setup.sh:31 rewrites its line in .env, where it is commented out at .env:109), prefixed to every link and redirect (src/args.rs:164); the admin page warns when it is not set (src/endpoints/admin.rs:66). | no | microbin | starts | src/args.rs:65 | no |  | `[{"where": "compose", "at": "compose.yaml:32", "how": "reference"}, {"where": "script", "at": "docker-setup.sh:31", "how": "variable"}]` |
| MICROBIN_SHORT_PATH | Short public URL used for the /p and /u links and the QR code (src/endpoints/qr.rs:47). | no | microbin | starts | src/args.rs:68 | no |  | `[{"where": "compose", "at": "compose.yaml:33", "how": "reference"}]` |
| MICROBIN_UPLOADER_PASSWORD | Password an uploader must give in read-only mode (src/endpoints/create.rs:325). | yes | microbin | starts | src/args.rs:71 | no |  | `[{"where": "compose", "at": "compose.yaml:35", "how": "reference"}]` |
| MICROBIN_READONLY | Read-only mode: with an uploader password set, new uploads need it (src/endpoints/create.rs:325, templates/index.html:263). | no | microbin | starts | src/args.rs:74 | no |  | `[{"where": "compose", "at": "compose.yaml:34", "how": "reference"}, {"where": "env file", "at": ".env", "how": "literal"}]` |
| MICROBIN_SHOW_READ_STATS | Shows the read count on the upload page, true by default (templates/upload.html:199). | no | microbin | starts | src/args.rs:77 | no | src/args.rs:77 | `[{"where": "compose", "at": "compose.yaml:36", "how": "reference"}, {"where": "env file", "at": ".env", "how": "literal"}]` |
| MICROBIN_TITLE | Custom title in the header (templates/header.html:5). | no | microbin | starts | src/args.rs:80 | no |  | `[{"where": "compose", "at": "compose.yaml:37", "how": "reference"}]` |
| MICROBIN_THREADS | Number of Actix workers, 1 by default (src/main.rs:167). | no | microbin | starts | src/args.rs:83 | no | src/args.rs:83 | `[{"where": "compose", "at": "compose.yaml:38", "how": "reference"}, {"where": "env file", "at": ".env", "how": "literal"}]` |
| MICROBIN_GC_DAYS | Days without reads after which an upload is deleted, 90 by default and 0 to turn it off (src/util/misc.rs:33). | no | microbin | starts | src/args.rs:86 | no | src/args.rs:86 | `[{"where": "compose", "at": "compose.yaml:39", "how": "reference"}, {"where": "env file", "at": ".env", "how": "literal"}]` |
| MICROBIN_ENABLE_BURN_AFTER | Offers the burn-after-reads choice, true by default (templates/guide.html:14). | no | microbin | starts | src/args.rs:89 | no | src/args.rs:89 | `[{"where": "compose", "at": "compose.yaml:40", "how": "reference"}, {"where": "env file", "at": ".env", "how": "literal"}]` |
| MICROBIN_DEFAULT_BURN_AFTER | Preselected burn-after-reads value, 0 (never) by default (templates/index.html:127). | no | microbin | starts | src/args.rs:92 | no | src/args.rs:92 | `[{"where": "compose", "at": "compose.yaml:41", "how": "reference"}, {"where": "env file", "at": ".env", "how": "literal"}]` |
| MICROBIN_WIDE | Wider page layout (templates/header.html:24). | no | microbin | starts | src/args.rs:95 | no |  | `[{"where": "compose", "at": "compose.yaml:42", "how": "reference"}, {"where": "env file", "at": ".env", "how": "literal"}]` |
| MICROBIN_QR | Shows the QR link on the upload page when a public path is set (templates/upload.html:17). | no | microbin | starts | src/args.rs:98 | no |  | `[{"where": "compose", "at": "compose.yaml:43", "how": "reference"}, {"where": "env file", "at": ".env", "how": "literal"}]` |
| MICROBIN_ETERNAL_PASTA | Allows uploads that never expire (src/endpoints/create.rs:93). | no | microbin | starts | src/args.rs:101 | no |  | `[{"where": "compose", "at": "compose.yaml:44", "how": "reference"}, {"where": "env file", "at": ".env", "how": "literal"}]` |
| MICROBIN_ENABLE_READONLY | Offers the read-only privacy level, true by default (src/endpoints/create.rs:174). | no | microbin | starts | src/args.rs:104 | no | src/args.rs:104 | `[{"where": "compose", "at": "compose.yaml:45", "how": "reference"}, {"where": "env file", "at": ".env", "how": "literal"}]` |
| MICROBIN_DEFAULT_EXPIRY | Preselected expiry, 24hour by default (src/endpoints/create.rs:140, templates/index.html:10). | no | microbin | starts | src/args.rs:107 | no | src/args.rs:107 | `[{"where": "compose", "at": "compose.yaml:46", "how": "reference"}, {"where": "env file", "at": ".env", "how": "literal"}]` |
| MICROBIN_MAX_EXPIRY | Longest expiry accepted, 1week by default (src/endpoints/create.rs:207). | no | microbin | starts | src/args.rs:110 | no | src/args.rs:110 | `[{"where": "env file", "at": ".env", "how": "literal"}]` |
| MICROBIN_DATA_DIR | Folder of the SQLite database and the attachments, microbin_data by default (src/util/db_sqlite.rs:15, src/main.rs:81). | no | microbin | starts | src/args.rs:113 | no | src/args.rs:113 | `[{"where": "compose", "at": "compose.yaml:30", "how": "reference"}, {"where": "env file", "at": ".env", "how": "literal"}]` |
| MICROBIN_NO_FILE_UPLOAD | Turns off file uploads (src/endpoints/create.rs:255, templates/index.html:254). | no | microbin | starts | src/args.rs:116 | no |  | `[{"where": "compose", "at": "compose.yaml:47", "how": "reference"}, {"where": "env file", "at": ".env", "how": "literal"}]` |
| MICROBIN_CUSTOM_CSS | URL of a stylesheet used instead of the bundled one (templates/header.html:16). | no | microbin | starts | src/args.rs:119 | no |  | `[{"where": "compose", "at": "compose.yaml:48", "how": "reference"}]` |
| MICROBIN_HASH_IDS | Uses Hashids instead of animal names for upload identifiers (src/endpoints/create.rs:387). | no | microbin | starts | src/args.rs:122 | no |  | `[{"where": "compose", "at": "compose.yaml:49", "how": "reference"}, {"where": "env file", "at": ".env", "how": "literal"}]` |
| MICROBIN_LIST_SERVER | Flag with no reader in the code besides its copy into the settings sent with the telemetry report (src/args.rs:226). | no | microbin | starts | src/args.rs:125 | no |  | `[{"where": "compose", "at": "compose.yaml:57", "how": "reference"}, {"where": "env file", "at": ".env", "how": "literal"}]` |
| MICROBIN_DISABLE_TELEMETRY | Stops the daily telemetry thread (src/main.rs:100). | no | microbin | starts | src/args.rs:128 | no |  | `[{"where": "compose", "at": "compose.yaml:56", "how": "reference"}, {"where": "env file", "at": ".env", "how": "literal"}]` |
| MICROBIN_DISABLE_UPDATE_CHECKING | Stops the latest-version check of the admin page (src/endpoints/admin.rs:78). | no | microbin | starts | src/args.rs:131 | no |  | `[{"where": "compose", "at": "compose.yaml:55", "how": "reference"}, {"where": "env file", "at": ".env", "how": "literal"}]` |
| MICROBIN_ENCRYPTION_CLIENT_SIDE | Offers the secret level encrypted in the browser, true by default (templates/index.html:211). | no | microbin | starts | src/args.rs:134 | no | src/args.rs:134 | `[{"where": "compose", "at": "compose.yaml:50", "how": "reference"}, {"where": "env file", "at": ".env", "how": "literal"}]` |
| MICROBIN_ENCRYPTION_SERVER_SIDE | Offers the private levels encrypted on the server, true by default (templates/index.html:211). | no | microbin | starts | src/args.rs:137 | no | src/args.rs:137 | `[{"where": "compose", "at": "compose.yaml:51", "how": "reference"}, {"where": "env file", "at": ".env", "how": "literal"}]` |
| MICROBIN_DEFAULT_PRIVACY | Preselected privacy level of the upload form, public when unset (src/endpoints/create.rs:36). | no | microbin | starts | src/args.rs:140 | no | src/endpoints/create.rs:36 | `[{"where": "compose", "at": "compose.yaml:52", "how": "reference"}]` |
| MICROBIN_MAX_FILE_SIZE_ENCRYPTED_MB | Largest encrypted file in MB, 256 by default (src/endpoints/create.rs:298, templates/index.html:427). | no | microbin | starts | src/args.rs:145 | no | src/args.rs:146 | `[{"where": "compose", "at": "compose.yaml:53", "how": "reference"}, {"where": "env file", "at": ".env", "how": "literal"}]` |
| MICROBIN_MAX_FILE_SIZE_UNENCRYPTED_MB | Largest unencrypted file in MB, 2048 by default (src/endpoints/create.rs:299). | no | microbin | starts | src/args.rs:152 | no | src/args.rs:153 | `[{"where": "compose", "at": "compose.yaml:54", "how": "reference"}, {"where": "env file", "at": ".env", "how": "literal"}]` |
| MICROBIN_DEFAULT_VIEW | Setting with no reader in the code besides its copy into the settings sent with the telemetry report (src/args.rs:249); gallery by default. | no | microbin | starts | src/args.rs:159 | no | src/args.rs:159 |  |
| CARGO_TERM_COLOR | Colored cargo output in the Rust CI workflow. | no | microbin | tests, builds | .github/workflows/rust.yml:10 | no |  | `[{"where": "ci", "at": ".github/workflows/rust.yml:10", "how": "literal"}]` |
| CARGO_NET_GIT_FETCH_WITH_CLI | Makes cargo fetch git dependencies with the git command during the image build. | no | microbin | builds | Dockerfile:12 | no |  | `[{"where": "dockerfile", "at": "Dockerfile:12", "how": "literal"}]` |
| DEBIAN_FRONTEND | Non-interactive apt-get in the build stage. | no | microbin | prepares | Dockerfile:5 | no |  | `[{"where": "dockerfile", "at": "Dockerfile:5", "how": "literal"}]` |
| GITHUB_TOKEN | Token of the release job that uploads the archives to the GitHub release. | yes | microbin | release | .github/workflows/release.yml:144 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:144", "how": "secret"}]` |
| DOCKERHUB_REPO | Docker Hub image name the release job tags and pushes. | yes | microbin | release | .github/workflows/release.yml:156 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:156", "how": "secret"}]` |
| DOCKERHUB_USERNAME | Docker Hub login of the release job. | yes | microbin | release | .github/workflows/release.yml:170 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:170", "how": "secret"}]` |
| DOCKERHUB_TOKEN | Docker Hub password or token of the release job. | yes | microbin | release | .github/workflows/release.yml:171 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:171", "how": "secret"}]` |
| GITHUB_REF | Pushed tag ref; its last part becomes the release version (set by the runner). | no | microbin | release | .github/workflows/release.yml:65 | yes |  |  |
| GITHUB_REPOSITORY | Repository name; its last part is the binary name archived (set by the runner). | no | microbin | release | .github/workflows/release.yml:112 | yes |  |  |
| RUNNER_OS | Runner operating system; Windows gets .exe and a 7z zip archive, the others a tar.gz (lines 118 and 126; set by the runner). | no | microbin | release | .github/workflows/release.yml:118 | yes |  |  |
| target | Matrix target triple, used in the archive name and the binary path (lines 115-116). | no | microbin | release | .github/workflows/release.yml:115 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:107", "how": "variable"}]` |
| version | Version from the Check Tag step output, used in the archive name. | no | microbin | release | .github/workflows/release.yml:115 | yes |  | `[{"where": "ci", "at": ".github/workflows/release.yml:108", "how": "variable"}]` |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| microbin | Admin login | form | /admin/ | Admin username and password form posted to /admin; the account is the pair of settings, with a username of admin and a password literal by default. | templates/auth_admin.html:3 | src/endpoints/admin.rs:49 | `{"from": "seed", "env": ["MICROBIN_ADMIN_USERNAME", "MICROBIN_ADMIN_PASSWORD"], "at": "src/args.rs:23", "user": "admin"}` | Admin dashboard access, Update availability check |
| microbin | HTTP basic authentication | basic | HttpAuthentication::basic | Optional HTTP basic authentication over /, /upload, /list, /edit, /remove, /auth_admin and /admin, active only when MICROBIN_BASIC_AUTH_USERNAME is set. | src/main.rs:145 | src/util/auth.rs:15 | `{"from": "seed", "env": ["MICROBIN_BASIC_AUTH_USERNAME", "MICROBIN_BASIC_AUTH_PASSWORD"], "at": "src/args.rs:17"}` | HTTP basic authentication, Upload creation, Upload editing, Upload removal, Upload list browsing, Admin dashboard access |
| microbin | New upload | form | name="uploader_password" | Uploader password field of the upload form, checked only when MICROBIN_READONLY is on and MICROBIN_UPLOADER_PASSWORD is set. | templates/index.html:268 | src/endpoints/create.rs:325 | `{"from": "seed", "env": ["MICROBIN_UPLOADER_PASSWORD"], "at": "src/args.rs:71"}` | Uploader password check, Upload creation |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| README.md, SECURITY.md, LICENSE, .github/ISSUE_TEMPLATE/, .github/index.png, .github/logo.png and .gitignore | Documentation, licence, issue templates and README images, not part of the running system. |
| The gcr.io/distroless/cc-debian12 runtime image (Dockerfile:17) | A base image of the container, not a service the system talks to; it has no node of its own and lives inside Container deployment. |
| The one-line installer https://microbin.eu/docker.sh (README.md:18) | Served outside the repository; the repository holds docker-setup.sh, which may or may not be the same file. |
| MICROBIN_LIST_SERVER and MICROBIN_DEFAULT_VIEW | Declared in src/args.rs (lines 125 and 159) but read by no code besides their copy into the settings sent with the telemetry report (src/args.rs:226 and 249); no flow can show their effect. |
| The {data_dir}/public folder created at start (src/main.rs:81) | No file of the project reads or writes it. |

### Of the graph

| what | class |
| --- | --- |
| MICROBIN_LIST_SERVER and MICROBIN_DEFAULT_VIEW have no reader besides their copy into the settings sent with the telemetry report (src/args.rs:226 and 249, sent at src/util/telemetry.rs:30) | unused_setting |
| the JSON store path pasta_data/database.json is hard-coded relative to the working directory (src/util/db_json.rs:7), not under MICROBIN_DATA_DIR; the image only creates /app/microbin_data and no code creates the pasta_data folder, so the first save (File::create of database.json.tmp, src/util/db_json.rs:23) fails where the folder is missing | configuration_mismatch |
| {data_dir}/public is created at start (src/main.rs:81) but no file of the project reads or writes it | unused_store |
| auth_upload.html and edit.html post to {{path}}/{{id}}; each target is joined from the handler line that sets path (field in of routes), not from the form line itself | dynamic_url |
| the copy buttons of list.html and upload.html build /p/{id} and /u/{id} links from MICROBIN_SHORT_PATH (templates/upload.html:223); they are copied to the clipboard, not called, so they are not joined callers; the QR code page encodes the same /p/{id}, /u/{id}, /upload/{id} or /url/{id} links (src/endpoints/qr.rs:47-53) | reverse_routing |
| routes with no caller in the repository: GET /admin (no page links it; it only redirects to /auth_admin), GET /p/{id}, POST /p/{id} and GET /u/{id} (reached only from copied links and QR codes), GET /auth_raw/{id}/{status} and GET /auth_file/{id}/{status} (a wrong password on POST /raw/{id} redirects to /auth/{id}/incorrect, src/endpoints/pasta.rs:408, and post_secure_file returns an error instead of a redirect, src/endpoints/file.rs:98) | no_caller_in_repository |
| templates/upload.html:473 fetches each file of a client-encrypted upload with a url built in script; the exact route was not joined | not_established |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| microbin | No browser or HTTP tests of the pages and routes. | The only tests are the two #[test] functions of src/util/animalnumbers.rs (lines 32 and 56). | no_ui_tests |
| microbin | No debug launch configuration. | The repository has no editor launch file or debug profile; Rust has no attach convention to propose. | no_debug |
| microbin | Clippy lint of all features converted to SARIF (.github/workflows/rust-clippy.yml:45, after cargo install clippy-sarif sarif-fmt at line 41); release job: archive of each target's binary uploaded to the GitHub release (.github/workflows/release.yml:137) and multi-platform image build and push to Docker Hub (.github/workflows/release.yml:173). | Lint with code scanning upload and publishing are none of tests, starts, builds, prepares or debug. | other_kind |
| microbin | The release build of each target is a uses: actions-rs/cargo@v1 step with command build (.github/workflows/release.yml:100) and args --locked --release --target=${{ matrix.target }} ${{ matrix.cargo-flags }} (line 101; --no-default-features --features no-c-deps for one target, line 28). | The arguments are written, but the program is chosen by the action: cargo, or cross where the matrix sets use-cross (line 99). | not_established |
| microbin | .env is a tracked file of literal values for 35 MICROBIN_* variables, used by docker-setup.sh:38 and README.md:26. | Its values were not read; only the names were taken. | environment_file |
| microbin | MICROBIN_ADMIN_PASSWORD has a literal default_value at src/args.rs:26 (the line, never the value). | A default admin password ships in the source. | secret_in_source |
| microbin | src/endpoints/admin.rs:71 compares ARGS.auth_admin_password with the same literal to warn about default credentials (the line, never the value). | The default admin password is written in the source a second time. | secret_in_source |
| microbin | MICROBIN_ADMIN_PASSWORD is set by a literal at .env:39 (the line, never the value). | A tracked file of values holds an admin password. | secret_in_source |
| microbin | The release image push needs DOCKERHUB_USERNAME, DOCKERHUB_TOKEN and DOCKERHUB_REPO repository secrets (.github/workflows/release.yml:156, 170, 171). | A Docker Hub account of the maintainers. | external_account_required |
| microbin | The one-line installer bash <(curl -s https://microbin.eu/docker.sh) of README.md:18. | The script is served by microbin.eu; the repository holds docker-setup.sh, which may or may not be the same file. | outside_repository |
