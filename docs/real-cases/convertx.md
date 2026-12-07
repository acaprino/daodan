# ConvertX (`convertx`)

Written by `python tests/references/case_pages.py` from the references in `examples/convertx/`: never edited by hand. It is what Daodan should give for this project, written by reading the source at the commit below, without running it and without Daodan.

## 1. Source

| field | value |
| --- | --- |
| repo | https://github.com/C4illin/ConvertX |
| commit | 6c4e3eca96b831efae1932bcd77bc9914e514bd4 |
| licence | AGPL-3.0 |
| why | Self-hosted multi-format online file converter built with Bun, Elysia, server-rendered JSX (@kitajs/html), typed Eden client scripts, embedded SQLite (bun:sqlite), and 21 external CLI converters invoked via child_process.execFile plus an in-process VCF-to-CSV converter. |
| made | 2026-12-01 |

## 2. At a glance

| what | count |
| --- | --- |
| nodes | 51 |
| flows | 21 |
| flow steps | 160 |
| modules | 1 |
| entry points | 81 |
| routes joined to callers | 67 |
| external calls | 30 |
| stores | 10 |
| declared commands | 27 |
| proposed commands | 1 |
| environment variables | 25 |
| of which secret | 3 |
| logins | 2 |

## 3. System nodes

| name | type | position | inside | on | what | members | proof | evidence | family | role | mode | registry | routes |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| ConvertX | altro |  |  |  | Self-hosted multi-format online file converter: an Elysia web application running on Bun with an embedded SQLite database, 22 converters (21 external CLI wrappers plus an in-process VCF converter), a Bun test suite, container packaging and CI automation. | . | `[{"at": "README.md:3", "has": "# ConvertX"}, {"at": "src/index.tsx:32", "has": "const app = new Elysia("}]` |  |  |  |  |  |  |
| Visitor | attore | external |  |  | An unauthenticated person visiting the setup, registration or login screen, or using the converter when ALLOW_UNAUTHENTICATED is enabled. |  | `[{"at": "src/pages/user.tsx:180", "has": "Welcome to ConvertX!"}]` | src/pages/user.tsx:167, src/pages/user.tsx:228, src/pages/user.tsx:339 |  |  |  |  |  |
| Signed-in user | attore | external |  |  | A signed-in (or anonymous session) person who uploads files, runs conversions, polls results, downloads outputs, deletes jobs and updates account credentials. |  | `[{"at": "src/pages/root.tsx:174", "has": "Choose a file"}]` | src/pages/root.tsx:152, src/pages/history.tsx:60, src/pages/user.tsx:416 |  |  |  |  |  |
| Developer | attore | external |  |  | The person who develops, tests, builds, runs locally or pushes changes and release tags to GitHub. |  | `[{"at": "README.md:154", "has": "bun run dev"}]` | README.md:149, package.json:8, .github/workflows/run-bun-test.yml:6 |  |  |  |  |  |
| Browser | dispositivo | external |  |  | The web browser that renders the server-generated pages, runs the bundled client scripts (script.js, results.js, history.js) and stores the auth and jobId cookies. |  | `[{"at": "src/components/base.tsx:15", "has": "width=device-width"}, {"at": "package.json:17", "has": "--target browser"}]` | src/components/base.tsx:15, public/script.ts:20, package.json:17 |  |  |  |  |  |
| Docker container | dispositivo | external |  |  | The Linux container (debian:testing-slim in release) running entrypoint.sh, the compiled /app/convertx binary, /app/data storage and the installed CLI converter tools. |  | `[{"at": "Dockerfile:9", "has": "FROM debian:testing-slim AS release"}, {"at": "Dockerfile:90", "has": "EXPOSE 3000/tcp"}]` | Dockerfile:9, entrypoint.sh:1, compose.yaml:4 |  |  |  |  |  |
| External CLI converters | altro | external |  |  | The 21 system CLI converter binaries invoked by ConvertX adapters: assimp, ebook-convert (Calibre), dasel, ddjvu (DjVuLibre), dvisvgm, ffmpeg, gm (GraphicsMagick), magick (ImageMagick), inkscape, heif-convert (libheif), djxl/cjxl (libjxl), soffice (LibreOffice), markitdown, msgconvert, pandoc, pdftops (Poppler), potrace, resvg, vips, vtracer and latexmk/xelatex. |  | `[{"at": "src/converters/ffmpeg.ts:911", "has": "\"ffmpeg\""}, {"at": "Dockerfile:26", "has": "ffmpeg"}]` | src/converters/ffmpeg.ts:910, src/converters/imagemagick.ts:482, src/converters/libreoffice.ts:186, src/converters/pandoc.ts:148, Dockerfile:17 | provider | file format conversion command-line binaries | local child processes spawned via node:child_process execFile |  |  |
| Github Actions | servizio o API | external |  |  | Runs unit tests, linting, autofix formatting, integration tests inside the built Docker test stage, and multi-arch container image builds and publishing. |  | `[{"at": ".github/workflows/run-bun-test.yml:19", "has": "runs-on: ubuntu-latest"}]` | .github/workflows/run-bun-test.yml:19, .github/workflows/check-lint.yml:19, .github/workflows/docker-publish.yml:36 | provider | CI test, lint, autofix and multi-arch Docker image publishing runner | workflow files triggered by pushes, pull requests and manual dispatch | github.actions |  |
| GitHub | servizio o API | external |  |  | Hosts the repository, release tarballs downloaded during image builds (VTracer 0.6.4 and devcontainer Bun 1.4.2), and linked issue reporting. |  | `[{"at": "Dockerfile:75", "has": "github.com/visioncortex/vtracer/releases"}, {"at": "src/components/base.tsx:30", "has": "https://github.com/C4illin/ConvertX"}]` | Dockerfile:75, .devcontainer/Dockerfile:48, src/components/base.tsx:30, src/pages/user.tsx:217 | provider | source repository, issue tracker and release binary host | release tarball downloads during Docker build and issue/source links in pages | github |  |
| Docker Hub | servizio o API | external |  |  | Provides base images (oven/bun:1.4.5-slim, debian:testing-slim, debian:trixie-slim) and hosts published multi-arch ConvertX images and repository description. |  | `[{"at": "Dockerfile:1", "has": "FROM oven/bun:1.4.5-slim AS base"}, {"at": ".github/workflows/docker-publish.yml:166", "has": "Login to Docker Hub"}]` | Dockerfile:1, Dockerfile:9, .github/workflows/docker-publish.yml:167, .github/workflows/dockerhub-description.yml:23 | provider | base image source and published container image registry | image pull during Docker build and manifest/README push from CI | docker-hub |  |
| GitHub Container Registry | servizio o API | external |  |  | Hosts published ghcr.io/c4illin/convertx container images, tag cleanup and devcontainer features. |  | `[{"at": ".github/workflows/docker-publish.yml:73", "has": "registry: ghcr.io"}]` | .github/workflows/docker-publish.yml:73, .github/workflows/remove-docker-tag.yml:18, .devcontainer/devcontainer.json:7 | provider | published container image registry and devcontainer features host | OCI digest/manifest push from CI and devcontainer feature pull |  |  |
| Debian APT repositories | servizio o API | external |  |  | Supplies the Debian packages for FFmpeg, ImageMagick, GraphicsMagick, LibreOffice, Calibre, Pandoc, Inkscape, Vips, TeX Live and other CLI tools. |  | `[{"at": "Dockerfile:17", "has": "RUN apt-get update && apt-get install -y"}]` | Dockerfile:17, .devcontainer/Dockerfile:5 | provider | Linux system package source for CLI converter tools | apt-get install during Docker image build |  |  |
| PyPI | servizio o API | external |  |  | Supplies markitdown[all] and updated Brotli/brotlicffi packages installed into /opt/pipx during release image build. |  | `[{"at": "Dockerfile:59", "has": "pipx install \"markitdown[all]\""}]` | Dockerfile:59, Dockerfile:63 | provider | Python package index for markitdown and Brotli | pipx install during Docker image build |  |  |
| npm registry | servizio o API | external |  |  | Supplies Elysia, KitaJS HTML, Tailwind CSS, ESLint, Happy DOM and the other packages pinned in bun.lock. |  | `[{"at": "Dockerfile:4", "has": "RUN bun install --frozen-lockfile"}]` | Dockerfile:4, .github/workflows/run-bun-test.yml:30, bun.lock:1 | provider | JavaScript and TypeScript package registry | package downloads by bun install during build and CI | npm |  |
| Renovate | servizio o API | external |  |  | Bot that proposes dependency updates and automerges lockfile maintenance according to renovate.json. |  | `[{"at": "renovate.json:2", "has": "docs.renovatebot.com/renovate-schema.json"}]` | renovate.json:2, .github/release.yml:4 | provider | automated dependency and lockfile updates | configuration file read by the Renovate bot | renovate |  |
| autofix.ci | servizio o API | external |  |  | Applies ESLint and Bun formatting diffs back to pull requests. |  | `[{"at": ".github/workflows/autofix.yml:30", "has": "autofix-ci/action"}]` | .github/workflows/autofix.yml:30 | provider | automated formatting fixes on pull requests | GitHub Action step in autofix workflow |  |  |
| Web app | applicazione |  | ConvertX | Browser, Docker container | The Bun and Elysia full-stack web application serving server-rendered JSX pages, typed Eden client scripts, file upload/conversion/download routes and periodic cleanup. | src/index.tsx, src/eden.ts, src/pages, src/components, src/icons, src/services, src/converters, src/helpers, src/main.css, src/theme, public | `[{"at": "src/index.tsx:32", "has": "const app = new Elysia("}, {"at": "src/index.tsx:76", "has": "app.listen(process.env.PORT \|\| 3000)"}]` |  |  |  |  |  |  |
| Database | database |  | ConvertX | Database file | Embedded SQLite database opened via bun:sqlite in WAL mode, storing users, conversion jobs and converted file records. | src/db/db.ts, src/db/types.ts | `[{"at": "src/db/db.ts:1", "has": "import { Database } from \"bun:sqlite\""}, {"at": "src/db/db.ts:50", "has": "PRAGMA journal_mode = WAL;"}]` |  |  |  |  |  |  |
| Test suite | altro |  | ConvertX |  | Bun unit, client-DOM (Happy DOM), route/page, database, Eden composition and Docker-only converter integration tests. | tests, bunfig.toml | `[{"at": "bunfig.toml:1", "has": "[test]"}, {"at": "tests/preload.ts:10", "has": "process.env.DB_PATH"}]` |  |  |  |  |  |  |
| Container image | altro |  | ConvertX |  | Multi-stage Docker build (base, release, test), runtime PUID/PGID/UMASK entrypoint wrapper, local compose setup and VS Code devcontainer. | Dockerfile, entrypoint.sh, compose.yaml, .dockerignore, .devcontainer | `[{"at": "Dockerfile:7", "has": "RUN bun run build:bin"}, {"at": "entrypoint.sh:51", "has": "exec gosu convertx"}]` |  |  |  |  |  |  |
| Repository automation | altro |  | ConvertX |  | GitHub Actions workflows for testing, linting, autofix, PR labeling and multi-arch Docker publishing, plus Renovate and release changelog rules. | .github, renovate.json | `[{"at": ".github/workflows/run-bun-test.yml:1", "has": "name: Check Tests"}, {"at": ".github/workflows/docker-publish.yml:1", "has": "name: Docker"}]` |  |  |  |  |  |  |
| Page frame | schermata |  | Web app | Browser | Shared HTML shell, navigation bar (Home, History, Account, Logout / Login, Register), SVG icons, footer version link and Tailwind CSS theme. | src/components/base.tsx, src/components/header.tsx, src/icons, src/main.css, src/theme | `[{"at": "src/components/base.tsx:3", "has": "export const BaseHtml"}, {"at": "src/components/header.tsx:1", "has": "export const Header"}]` |  |  |  |  |  |  |
| Setup and Register | schermata |  | Web app | Browser | The first-run account creation screen (ConvertX \| Setup) and the open registration screen (ConvertX \| Register). | src/pages/user.tsx::user | `[{"at": "src/pages/user.tsx:173", "has": "title=\"ConvertX \| Setup\""}, {"at": "src/pages/user.tsx:234", "has": "title=\"ConvertX \| Register\""}]` |  |  |  |  |  | GET /setup, GET /register |
| Login | schermata |  | Web app | Browser | The sign-in form with email, password, error banner and optional Register link. | src/pages/user.tsx::LoginPage | `[{"at": "src/pages/user.tsx:34", "has": "title=\"ConvertX \| Login\""}]` |  |  |  |  |  | GET /login |
| Account | schermata |  | Web app | Browser | The account settings form allowing a signed-in user to update email and password after confirming current password. | src/pages/user.tsx::AccountPage | `[{"at": "src/pages/user.tsx:100", "has": "title=\"ConvertX \| Account\""}]` |  |  |  |  |  | GET /account |
| Convert | schermata |  | Web app | Browser | The home page with drag-and-drop file uploader, staged file table, searchable target format/converter picker (supporting ?to and ?converter presets) and Convert button. | src/pages/root.tsx, public/script.ts, src/helpers/findPresetTarget.ts | `[{"at": "src/pages/root.tsx:152", "has": "<h1 class=\"mb-4 text-xl\">Convert</h1>"}, {"at": "public/script.ts:29", "has": "const api = edenFetch<App>(webroot);"}]` |  |  |  |  |  | GET / |
| Results | schermata |  | Web app | Browser | The job results screen showing live progress polling, per-file conversion status, preview/download icons, Download All, Tar archive download and Delete job button. | src/pages/results.tsx, public/results.ts, src/helpers/buildDownloadUrl.ts | `[{"at": "src/pages/results.tsx:183", "has": "title=\"ConvertX \| Result\""}, {"at": "public/results.ts:15", "has": "function refreshData()"}]` |  |  |  |  |  | GET /results/:jobId |
| History | schermata |  | Web app | Browser | The conversion history screen listing the user's past jobs with expandable input-to-output details, links to results, single delete and multi-select bulk deletion. | src/pages/history.tsx, public/history.ts, src/helpers/historySelection.ts | `[{"at": "src/pages/history.tsx:43", "has": "title=\"ConvertX \| Results\""}, {"at": "public/history.ts:61", "has": "deleteButton?.addEventListener"}]` |  |  |  |  |  | GET /history |
| Converters | schermata |  | Web app | Browser | The reference table displaying all 22 registered converters with their supported input and output formats and counts. | src/pages/listConverters.tsx | `[{"at": "src/pages/listConverters.tsx:13", "has": "title=\"ConvertX \| Converters\""}]` |  |  |  |  |  | GET /converters |
| Server | servizio o API |  | Web app |  | Elysia HTTP server bootstrap: loads environment settings, mounts static assets and route plugins under WEBROOT, serves on-the-fly Tailwind CSS in development, prints converter versions in production, starts cleanup and handles graceful shutdown. | src/index.tsx, src/eden.ts, src/helpers/env.ts, src/helpers/tailwind.ts, src/helpers/printVersions.ts | `[{"at": "src/index.tsx:36", "has": "prefix: WEBROOT"}, {"at": "src/index.tsx:69", "has": "app.get(\"/generated.css\""}]` |  |  |  |  |  | GET /generated.css, GET /* |
| Account routes | servizio o API |  | Web app |  | Handles first-run setup, account registration, login credential verification, logout cookie clearing and account email/password updates. | src/pages/user.tsx | `[{"at": "src/pages/user.tsx:284", "has": "\"/register\""}, {"at": "src/pages/user.tsx:361", "has": "\"/login\""}]` |  |  |  |  |  | GET /setup, GET /register, POST /register, GET /login, POST /login, GET /logoff, POST /logoff, GET /account, POST /account |
| Upload and conversion routes | servizio o API |  | Web app |  | Receives uploaded files, deletes staged files before conversion, computes compatible target format fragments and dispatches asynchronous batch conversions. | src/pages/upload.tsx, src/pages/chooseConverter.tsx, src/pages/convert.tsx, src/pages/deleteFile.tsx | `[{"at": "src/pages/upload.tsx:10", "has": "\"/upload\""}, {"at": "src/pages/convert.tsx:15", "has": "\"/convert\""}]` |  |  |  |  |  | POST /upload, POST /conversions, POST /convert, POST /delete |
| Results and download routes | servizio o API |  | Web app |  | Renders job results and progress fragments, serves individual converted files and builds deduplicated .tar archives of job outputs. | src/pages/results.tsx, src/pages/download.tsx | `[{"at": "src/pages/results.tsx:207", "has": "\"/progress/:jobId\""}, {"at": "src/pages/download.tsx:46", "has": "\"/archive/:jobId\""}]` |  |  |  |  |  | GET /results/:jobId, POST /progress/:jobId, GET /download/:userId/:jobId/:fileName, GET /archive/:jobId |
| History and deletion routes | servizio o API |  | Web app |  | Loads user job history and deletes individual or batches of up to 100 jobs from SQLite and disk. | src/pages/history.tsx, src/pages/deleteJob.tsx | `[{"at": "src/pages/deleteJob.tsx:16", "has": "\"/delete/:jobId\""}, {"at": "src/pages/deleteJob.tsx:46", "has": "\"/delete-multiple\""}]` |  |  |  |  |  | GET /history, POST /delete/:jobId, POST /delete-multiple |
| Healthcheck route | servizio o API |  | Web app |  | Unauthenticated liveness endpoint returning JSON status ok. | src/pages/healthcheck.tsx | `[{"at": "src/pages/healthcheck.tsx:6", "has": "\"/healthcheck\""}]` |  |  |  |  |  | GET /healthcheck |
| Session authentication | autenticazione |  | Web app |  | Elysia JWT plugin and auth macro verifying the auth cookie, redirecting HTML GET/HEAD requests to /login and returning 401 JSON otherwise. | src/services/user.ts, src/helpers/isHtmlPageRequest.ts | `[{"at": "src/services/user.ts:9", "has": "export const userService = new Elysia"}, {"at": "src/services/user.ts:34", "has": ".macro(\"auth\""}]` |  |  |  |  |  |  |
| Conversion engine | funzionalità |  | Web app |  | Registry of 22 converters, file extension normalization, chunked concurrency orchestration (MAX_CONVERT_PROCESS), in-process VCF-to-CSV converter and 21 CLI converter adapters. | src/converters, src/helpers/normalizeFiletype.ts | `[{"at": "src/converters/main.ts:170", "has": "export async function handleConvert"}, {"at": "src/converters/vcf.ts:59", "has": "export async function convert("}]` |  |  |  |  |  |  |
| Job auto-cleanup | lavoro a orario |  | Web app |  | Periodic scheduled task running every AUTO_DELETE_EVERY_N_HOURS (default 24h) to remove expired jobs from SQLite and delete their upload and output folders. | src/index.tsx::clearJobs, src/helpers/scheduleDelayed.ts | `[{"at": "src/index.tsx:99", "has": "const clearJobs = () =>"}, {"at": "src/index.tsx:120", "has": "scheduleDelayed(autoDeleteIntervalMs, clearJobs)"}]` |  |  |  |  |  |  |
| Session cookies | entità |  | Web app | Browser | HTTP-only browser cookies: auth (signed JWT holding user id) and jobId (current upload job id created on GET /). | src/services/user.ts::userService, store:cookies/auth, store:cookies/jobId | `[{"at": "src/services/user.ts:25", "has": "session: t.Cookie({"}, {"at": "src/pages/root.tsx:124", "has": "jobId.set({"}]` |  |  |  |  |  |  |
| Uploads directory | filesystem |  | Web app |  | Disk directory ./data/uploads/<userId>/<jobId>/ holding uploaded input files until deleted by the user or auto-cleanup. | src/index.tsx::uploadsDir, store:files/data/uploads | `[{"at": "src/index.tsx:26", "has": "export const uploadsDir = \"./data/uploads/\";"}]` |  |  |  |  |  |  |
| Output directory | filesystem |  | Web app |  | Disk directory ./data/output/<userId>/<jobId>/ holding converted output files and built converted_files_<jobId>.tar archives. | src/index.tsx::outputDir, store:files/data/output | `[{"at": "src/index.tsx:27", "has": "export const outputDir = \"./data/output/\";"}]` |  |  |  |  |  |  |
| Static assets | filesystem |  | Web app |  | Public folder served by @elysiajs/static: icons, manifest, robots.txt, bundled client scripts (script.js, results.js, history.js) and generated.css. | public | `[{"at": "src/index.tsx:40", "has": "await staticPlugin({"}]` |  |  |  |  |  |  |
| Database file | filesystem |  | Database |  | SQLite file on disk at DB_PATH or ./data/mydb.sqlite (plus WAL sidecar files). | src/db/db.ts, store:files/data/mydb.sqlite | `[{"at": "src/db/db.ts:53", "has": "const dbPath = process.env.DB_PATH ?? \"./data/mydb.sqlite\";"}]` |  |  |  |  |  |  |
| User | entità |  | Database | Database | A registered user account in the users table with id, email and Bun.password hash. | src/db/types.ts::User, store:database/users | `[{"at": "src/db/db.ts:11", "has": "CREATE TABLE IF NOT EXISTS users"}, {"at": "src/db/types.ts:19", "has": "export class User"}]` |  |  |  |  |  |  |
| Job | entità |  | Database | Database | A conversion job in the jobs table belonging to a user_id, tracking creation time, status and file count. | src/db/types.ts::Jobs, store:database/jobs | `[{"at": "src/db/db.ts:24", "has": "CREATE TABLE IF NOT EXISTS jobs"}, {"at": "src/db/types.ts:9", "has": "export class Jobs"}]` |  |  |  |  |  |  |
| Converted file | entità |  | Database | Database | One converted output file record in the file_names table linked to a job_id with input name, output name and status. | src/db/types.ts::Filename, store:database/file_names | `[{"at": "src/db/db.ts:16", "has": "CREATE TABLE IF NOT EXISTS file_names"}, {"at": "src/db/types.ts:1", "has": "export class Filename"}]` |  |  |  |  |  |  |
| Test workflow | altro |  | Repository automation | Github Actions | GitHub Actions workflow installing Bun from .bun-version and running bun run test on pushes and PRs to main. | .github/workflows/run-bun-test.yml | `[{"at": ".github/workflows/run-bun-test.yml:33", "has": "run: bun run test"}]` |  |  |  |  |  |  |
| Lint workflow | altro |  | Repository automation | Github Actions | GitHub Actions workflow running bun run lint (tsc, knip, eslint, bun fmt --check, xss-scan). | .github/workflows/check-lint.yml | `[{"at": ".github/workflows/check-lint.yml:33", "has": "run: bun run lint"}]` |  |  |  |  |  |  |
| Autofix workflow | altro |  | Repository automation | Github Actions | GitHub Actions workflow running ESLint and Bun formatters and pushing fixes via autofix.ci. | .github/workflows/autofix.yml | `[{"at": ".github/workflows/autofix.yml:28", "has": "bun run format:eslint"}]` |  |  |  |  |  |  |
| Docker publish workflow | altro |  | Repository automation | Github Actions | GitHub Actions workflows that build amd64/arm64 Docker images, run integration tests in convertx:test, merge and push multi-arch manifests to GHCR and Docker Hub, sync README and remove tags. | .github/workflows/docker-publish.yml, .github/workflows/dockerhub-description.yml, .github/workflows/remove-docker-tag.yml | `[{"at": ".github/workflows/docker-publish.yml:91", "has": "bun test tests/integration"}, {"at": ".github/workflows/docker-publish.yml:180", "has": "docker buildx imagetools create"}]` |  |  |  |  |  |  |
| Repository metadata and bots | altro |  | Repository automation | Github Actions | Conventional PR labeling workflow, release changelog categories, Renovate update settings, funding config and issue templates. | .github/workflows/conventional-label.yml, .github/release.yml, .github/FUNDING.yml, .github/ISSUE_TEMPLATE, renovate.json | `[{"at": ".github/workflows/conventional-label.yml:13", "has": "c4illin/autolabel@main"}, {"at": "renovate.json:3", "has": "config:recommended"}]` |  |  |  |  |  |  |

## 4. Flows

### First-run account setup

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Setup and Register, Account routes, User, Session cookies, Convert |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Setup and Register | Create account button on GET /setup |

**Effects**

| node | what |
| --- | --- |
| User | first user account created and FIRST_RUN cleared |
| Session cookies | HTTP-only auth cookie set |
| Convert | user redirected to converter home screen |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Setup and Register | opening of /setup with email and password | attiva | src/pages/user.tsx:167 | .get("/setup" |
| 2 | Setup and Register | Account routes | first account credentials | chiama | src/pages/user.tsx:183 | action={`${WEBROOT}/register`} |
| 3 | User | Account routes | check whether email already exists | legge | src/pages/user.tsx:294 | SELECT * FROM users WHERE email = ? |
| 4 | Account routes | User | first user record with hashed password | scrive | src/pages/user.tsx:303 | INSERT INTO users (email, password) |
| 5 | Account routes | Session cookies | signed 7-day JWT auth cookie | scrive | src/pages/user.tsx:326 | auth.set({ |
| 6 | Account routes | Convert | redirect to home page | chiama | src/pages/user.tsx:334 | return redirect(`${WEBROOT}/`, 302) |

### Account registration

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Login, Setup and Register, Account routes, User, Session cookies, Convert |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Setup and Register | Register button on GET /register |

**Effects**

| node | what |
| --- | --- |
| User | new user persisted in SQLite |
| Session cookies | auth JWT cookie set |
| Convert | browser redirected to / |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Login | click on Register when ACCOUNT_REGISTRATION is enabled | attiva | src/pages/user.tsx:80 | href={`${WEBROOT}/register`} |
| 2 | Login | Setup and Register | navigation to registration form | chiama | src/pages/user.tsx:228 | .get("/register" |
| 3 | Visitor | Setup and Register | email and password submission | attiva | src/pages/user.tsx:275 | value="Register" |
| 4 | Setup and Register | Account routes | POST /register form data | chiama | src/pages/user.tsx:284 | "/register" |
| 5 | User | Account routes | duplicate email lookup | legge | src/pages/user.tsx:294 | SELECT * FROM users WHERE email = ? |
| 6 | Account routes | User | new user row with hashed password | scrive | src/pages/user.tsx:303 | INSERT INTO users (email, password) |
| 7 | Account routes | Session cookies | signed 7-day JWT auth cookie | scrive | src/pages/user.tsx:326 | auth.set({ |
| 8 | Account routes | Convert | redirect to home page | chiama | src/pages/user.tsx:334 | return redirect(`${WEBROOT}/`, 302) |

### Sign-in

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Visitor, Login, Account routes, User, Session cookies, Convert |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Login | Login submit button on GET /login |

**Effects**

| node | what |
| --- | --- |
| Session cookies | HTTP-only auth cookie issued on valid password |
| Convert | browser redirected to / (or 403 LoginPage error banner on invalid credentials) |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Login | email and password | attiva | src/pages/user.tsx:88 | value="Login" |
| 2 | Login | Account routes | POST /login credentials | chiama | src/pages/user.tsx:361 | "/login" |
| 3 | User | Account routes | user row and password hash for verification | legge | src/pages/user.tsx:363 | SELECT * FROM users WHERE email = ? |
| 4 | Account routes | Session cookies | signed 7-day JWT auth cookie | scrive | src/pages/user.tsx:389 | auth.set({ |
| 5 | Account routes | Convert | redirect to converter home | chiama | src/pages/user.tsx:397 | return redirect(`${WEBROOT}/`, 302) |

### Sign-out

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Signed-in user, Page frame, Account routes, Session cookies, Login |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Page frame | Logout link in header |
| rotta | Account routes | GET /logoff or POST /logoff |

**Effects**

| node | what |
| --- | --- |
| Session cookies | auth cookie removed |
| Login | browser redirected to /login |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Page frame | click on Logout in navigation bar | attiva | src/components/header.tsx:55 | Logout |
| 2 | Page frame | Account routes | GET /logoff request | chiama | src/components/header.tsx:53 | href={`${webroot}/logoff`} |
| 3 | Account routes | Session cookies | removal of auth cookie | scrive | src/pages/user.tsx:403 | auth.remove() |
| 4 | Account routes | Login | redirect to login screen | chiama | src/pages/user.tsx:406 | return redirect(`${WEBROOT}/login`, 302) |

### Account profile update

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale |
| nodes | Signed-in user, Page frame, Account, Account routes, Session authentication, Session cookies, User, Convert |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Account | Update button on GET /account |

**Effects**

| node | what |
| --- | --- |
| User | email and/or password hash updated in users table |
| Convert | browser redirected to / (or error banner shown on wrong password or duplicate email) |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Page frame | click on Account in navigation bar | attiva | src/components/header.tsx:42 | Account |
| 2 | Page frame | Account routes | GET /account request | chiama | src/components/header.tsx:40 | href={`${webroot}/account`} |
| 3 | Session cookies | Session authentication | auth JWT cookie | legge | src/services/user.ts:55 | await jwt.verify(auth.value) |
| 4 | Session authentication | Account routes | verified user id | chiama | src/pages/user.tsx:431 | auth: true |
| 5 | User | Account routes | current user email for account form | legge | src/pages/user.tsx:422 | SELECT * FROM users WHERE id = ? |
| 6 | Account routes | Account | account form prefilled with email | trasferisce | src/pages/user.tsx:428 | return <AccountPage email={userData.email} /> |
| 7 | Signed-in user | Account | new email, optional new password and current password | attiva | src/pages/user.tsx:155 | value="Update" |
| 8 | Account | Account routes | POST /account form submission | chiama | src/pages/user.tsx:435 | "/account" |
| 9 | Session cookies | Account routes | auth JWT token | legge | src/pages/user.tsx:441 | await jwt.verify(auth.value) |
| 10 | User | Account routes | existing credentials and email uniqueness check | legge | src/pages/user.tsx:445 | SELECT * FROM users WHERE id = ? |
| 11 | Account routes | User | updated email and/or hashed password | scrive | src/pages/user.tsx:483 | UPDATE users SET |
| 12 | Account routes | Convert | redirect to home screen | chiama | src/pages/user.tsx:488 | return redirect(`${WEBROOT}/`, 302) |

### Session initialization on home

| field | value |
| --- | --- |
| area | accesso e identità |
| types | funzionale, tecnico |
| nodes | Visitor, Convert, Session cookies, User, Job, Setup and Register, Login |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Convert | GET / |

**Effects**

| node | what |
| --- | --- |
| Job | new job row created for the session |
| Session cookies | jobId cookie (and anonymous auth cookie if configured) stored |
| Login | unauthenticated visitors redirected to /login |
| Setup and Register | first-run visitors redirected to /setup |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Visitor | Convert | GET / request | attiva | src/pages/root.tsx:23 | "/" |
| 2 | Convert | Setup and Register | redirect on first run when auth is required | chiama | src/pages/root.tsx:27 | return redirect(`${WEBROOT}/setup`, 302) |
| 3 | Session cookies | Convert | existing auth JWT cookie | legge | src/pages/root.tsx:41 | await jwt.verify(auth.value) |
| 4 | User | Convert | check that registered user still exists | legge | src/pages/root.tsx:95 | SELECT * FROM users WHERE id = ? |
| 5 | Convert | Session cookies | anonymous JWT auth cookie (when ALLOW_UNAUTHENTICATED) and new jobId cookie | scrive | src/pages/root.tsx:73 | auth.set({ |
| 6 | Convert | Login | redirect when unauthenticated and anonymous mode is off | chiama | src/pages/root.tsx:107 | return redirect(`${WEBROOT}/login`, 302) |
| 7 | Convert | Job | new empty job row for the upcoming upload | scrive | src/pages/root.tsx:111 | INSERT INTO jobs (user_id, date_created) |

### Protected route authorization

| field | value |
| --- | --- |
| area | accesso e identità |
| types | tecnico |
| nodes | Session cookies, Session authentication, Login, Upload and conversion routes, Results and download routes, History and deletion routes |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Session authentication | Elysia auth macro running before protected routes |

**Effects**

| node | what |
| --- | --- |
| Login | browser redirected to /login for unauthenticated HTML requests |
| Session cookies | invalid JWT cookie cleared |
| Upload and conversion routes | authorized user context injected |
| Results and download routes | authorized user context injected |
| History and deletion routes | authorized user context injected |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Session cookies | Session authentication | auth cookie value | legge | src/services/user.ts:55 | await jwt.verify(auth.value) |
| 2 | Session authentication | Session cookies | removal of invalid or expired auth cookie | scrive | src/services/user.ts:57 | auth.remove() |
| 3 | Session authentication | Login | 302 redirect for unauthorized HTML page requests | chiama | src/services/user.ts:39 | set.headers.location = `${WEBROOT}/login` |
| 4 | Session authentication | Upload and conversion routes | verified user id passed to upload, delete and convert handlers | chiama | src/pages/upload.tsx:42 | auth: true |
| 5 | Session authentication | Results and download routes | verified user id passed to results, progress, download and archive handlers | chiama | src/pages/results.tsx:204 | { auth: true } |
| 6 | Session authentication | History and deletion routes | verified user id passed to history and job delete handlers | chiama | src/pages/history.tsx:251 | auth: true |

### File upload and format discovery

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signed-in user, Convert, Upload and conversion routes, Session authentication, Session cookies, Job, Uploads directory, Conversion engine |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Convert | Dropzone and file input on GET / |

**Effects**

| node | what |
| --- | --- |
| Uploads directory | uploaded files written to ./data/uploads/<userId>/<jobId>/ |
| Convert | target format picker updated for the uploaded file type |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Convert | dropped or selected files | attiva | public/script.ts:252 | fileInput.addEventListener("change" |
| 2 | Convert | Upload and conversion routes | multipart file upload via XMLHttpRequest POST /upload | chiama | public/script.ts:328 | xhr.open("POST", `${webroot}/upload` |
| 3 | Session cookies | Session authentication | auth cookie | legge | src/services/user.ts:55 | await jwt.verify(auth.value) |
| 4 | Session authentication | Upload and conversion routes | authenticated user id | chiama | src/pages/upload.tsx:42 | auth: true |
| 5 | Session cookies | Upload and conversion routes | jobId cookie | legge | src/pages/upload.tsx:12 | if (!jobId?.value) |
| 6 | Job | Upload and conversion routes | active job ownership verification | legge | src/pages/upload.tsx:17 | SELECT * FROM jobs WHERE id = ? AND user_id = ? |
| 7 | Upload and conversion routes | Uploads directory | sanitized uploaded file bytes | scrive | src/pages/upload.tsx:30 | await Bun.write(`${userUploadsDir}${santizedFileName}` |
| 8 | Convert | Upload and conversion routes | file extension and file name via Eden POST /conversions | chiama | public/script.ts:33 | api("/conversions", { method: "POST" |
| 9 | Upload and conversion routes | Conversion engine | file name and extension lookup | chiama | src/pages/chooseConverter.tsx:12 | getPossibleTargets(fileType) |
| 10 | Conversion engine | Upload and conversion routes | compatible converters and target formats | trasferisce | src/converters/main.ts:331 | return possibleTargets[fromClean] \|\| {} |
| 11 | Upload and conversion routes | Convert | HTML fragment of target format buttons and hidden select | trasferisce | public/script.ts:127 | selectContainer.innerHTML = html |

### Staged file removal

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signed-in user, Convert, Upload and conversion routes, Session authentication, Session cookies, Job, Uploads directory |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Convert | Remove button on a staged file row |

**Effects**

| node | what |
| --- | --- |
| Uploads directory | staged file unlinked from ./data/uploads/<userId>/<jobId>/ |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Convert | click on Remove button for a staged file | attiva | public/script.ts:102 | deleteRow(removeBtn) |
| 2 | Convert | Upload and conversion routes | filename via Eden POST /delete | chiama | public/script.ts:39 | api("/delete", { method: "POST" |
| 3 | Session cookies | Session authentication | auth cookie | legge | src/services/user.ts:55 | await jwt.verify(auth.value) |
| 4 | Session authentication | Upload and conversion routes | verified user id | chiama | src/pages/deleteFile.tsx:46 | auth: true |
| 5 | Session cookies | Upload and conversion routes | jobId cookie | legge | src/pages/deleteFile.tsx:15 | if (!jobId?.value) |
| 6 | Job | Upload and conversion routes | active job verification | legge | src/pages/deleteFile.tsx:20 | SELECT * FROM jobs WHERE id = ? AND user_id = ? |
| 7 | Upload and conversion routes | Uploads directory | deletion of uploaded file on disk | scrive | src/pages/deleteFile.tsx:33 | await unlink(targetPath) |

### File conversion

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | Signed-in user, Convert, Upload and conversion routes, Session authentication, Session cookies, Job, Output directory, Uploads directory, Conversion engine, External CLI converters, Converted file, Results |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Convert | Convert submit button on GET / |

**Effects**

| node | what |
| --- | --- |
| Output directory | converted files created under ./data/output/<userId>/<jobId>/ |
| Converted file | file_names rows recorded with status |
| Job | job status updated from pending to completed |
| Results | user redirected to job results page |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Convert | chosen target format, converter and Convert click | attiva | src/pages/root.tsx:262 | value="Convert" |
| 2 | Convert | Upload and conversion routes | POST /convert with convert_to and file_names JSON | chiama | src/pages/root.tsx:186 | action={`${WEBROOT}/convert`} |
| 3 | Session cookies | Session authentication | auth JWT cookie | legge | src/services/user.ts:55 | await jwt.verify(auth.value) |
| 4 | Session authentication | Upload and conversion routes | verified user id | chiama | src/pages/convert.tsx:111 | auth: true |
| 5 | Session cookies | Upload and conversion routes | jobId cookie | legge | src/pages/convert.tsx:26 | if (!jobId?.value) |
| 6 | Job | Upload and conversion routes | existing job verification | legge | src/pages/convert.tsx:31 | SELECT * FROM jobs WHERE id = ? AND user_id = ? |
| 7 | Upload and conversion routes | Output directory | creation of job output directory | scrive | src/pages/convert.tsx:44 | await mkdir(userOutputDir |
| 8 | Upload and conversion routes | Job | num_files and status set to pending | scrive | src/pages/convert.tsx:83 | UPDATE jobs SET num_files = ?1, status = 'pending' |
| 9 | Upload and conversion routes | Conversion engine | background batch conversion dispatch | chiama | src/pages/convert.tsx:89 | handleConvert(fileNames |
| 10 | Uploads directory | Conversion engine | uploaded source file paths and VCF content | legge | src/converters/vcf.ts:66 | await readFile(filePath |
| 11 | Conversion engine | External CLI converters | input path, format flags and target output path | chiama | src/converters/main.ts:280 | await converterFunc(inputFilePath |
| 12 | Conversion engine | Output directory | converted CSV/stdout output files | scrive | src/converters/vcf.ts:69 | await writeFile(targetPath |
| 13 | Output directory | Conversion engine | listing of produced output files (including multi-page files) | legge | src/converters/main.ts:201 | .readdirSync(dir) |
| 14 | Conversion engine | Converted file | output filenames and per-file conversion status | scrive | src/converters/main.ts:217 | query.run(jobId.value, fileName, outputFile, r) |
| 15 | Upload and conversion routes | Job | status updated to completed after all files finish | scrive | src/pages/convert.tsx:93 | UPDATE jobs SET status = 'completed' |
| 16 | Upload and conversion routes | Results | immediate 302 redirect to /results/:jobId | chiama | src/pages/convert.tsx:104 | return redirect(`${WEBROOT}/results/${jobId.value}`, 302) |

### Conversion progress polling

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale, operativo |
| nodes | Signed-in user, Results, Results and download routes, Session authentication, Session cookies, Job, Converted file |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Results | GET /results/:jobId and 1-second timer in public/results.ts |

**Effects**

| node | what |
| --- | --- |
| Results | progress bar, file rows and action buttons updated live |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Results | opening of /results/:jobId | attiva | src/pages/results.tsx:156 | "/results/:jobId" |
| 2 | Results | Results and download routes | 1-second polling via Eden POST /progress/:jobId until completed | chiama | public/results.ts:18 | api("/progress/:jobId" |
| 3 | Session cookies | Session authentication | auth cookie | legge | src/services/user.ts:55 | await jwt.verify(auth.value) |
| 4 | Session authentication | Results and download routes | authenticated user id | chiama | src/pages/results.tsx:235 | { auth: true } |
| 5 | Job | Results and download routes | job status and total file count | legge | src/pages/results.tsx:215 | SELECT * FROM jobs WHERE user_id = ? AND id = ? |
| 6 | Converted file | Results and download routes | converted files and their statuses | legge | src/pages/results.tsx:229 | SELECT * FROM file_names WHERE job_id = ? |
| 7 | Results and download routes | Results | rendered ResultsArticle HTML fragment | trasferisce | public/results.ts:29 | main.innerHTML = res.data |

### Converted file and archive download

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signed-in user, Results, Results and download routes, Session authentication, Session cookies, Job, Output directory |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Results | Preview, Download, All and Tar controls on GET /results/:jobId |

**Effects**

| node | what |
| --- | --- |
| Output directory | tar archive cached on disk when requested |
| Signed-in user | converted file or tar archive downloaded |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Results | click on preview/download link, All button or Tar button | attiva | src/pages/results.tsx:46 | href={`${WEBROOT}/archive/${job.id}`} |
| 2 | Results | Results and download routes | GET /download/:userId/:jobId/:fileName or GET /archive/:jobId | chiama | src/pages/results.tsx:136 | buildDownloadUrl(WEBROOT, outputPath |
| 3 | Session cookies | Session authentication | auth cookie | legge | src/services/user.ts:55 | await jwt.verify(auth.value) |
| 4 | Session authentication | Results and download routes | authenticated user id | chiama | src/pages/download.tsx:42 | auth: true |
| 5 | Job | Results and download routes | job ownership check | legge | src/pages/download.tsx:22 | SELECT * FROM jobs WHERE user_id = ? AND id = ? |
| 6 | Output directory | Results and download routes | converted output file(s) | legge | src/pages/download.tsx:33 | const file = Bun.file(filePath) |
| 7 | Results and download routes | Output directory | atomically written converted_files_<jobId>.tar archive | scrive | src/pages/download.tsx:79 | await Bun.Archive.write(outputTarTemp, files) |
| 8 | Results and download routes | Signed-in user | streamed converted file or .tar archive | trasferisce | src/pages/download.tsx:94 | return Bun.file(outputTar) |

### Conversion history viewing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signed-in user, Page frame, History and deletion routes, Session authentication, Session cookies, Job, Converted file, History |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Page frame | History navigation link |

**Effects**

| node | what |
| --- | --- |
| History | past jobs and expandable input-to-output rows displayed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Page frame | click on History in navigation bar | attiva | src/components/header.tsx:29 | History |
| 2 | Page frame | History and deletion routes | GET /history request | chiama | src/components/header.tsx:27 | href={`${webroot}/history`} |
| 3 | Session cookies | Session authentication | auth cookie | legge | src/services/user.ts:55 | await jwt.verify(auth.value) |
| 4 | Session authentication | History and deletion routes | authenticated user id | chiama | src/pages/history.tsx:251 | auth: true |
| 5 | Job | History and deletion routes | all jobs belonging to the user | legge | src/pages/history.tsx:30 | SELECT * FROM jobs WHERE user_id = ? |
| 6 | Converted file | History and deletion routes | file details per job | legge | src/pages/history.tsx:33 | SELECT * FROM file_names WHERE job_id = ? |
| 7 | History and deletion routes | History | HTML table of non-empty conversion jobs | trasferisce | src/pages/history.tsx:43 | title="ConvertX \| Results" |

### Supported converters listing

| field | value |
| --- | --- |
| area | funzioni principali |
| types | funzionale |
| nodes | Signed-in user, Converters, Session authentication, Session cookies, Conversion engine |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Converters | GET /converters |

**Effects**

| node | what |
| --- | --- |
| Signed-in user | complete list of converters and supported formats shown |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Converters | GET /converters request | attiva | src/pages/listConverters.tsx:10 | "/converters" |
| 2 | Session cookies | Session authentication | auth cookie | legge | src/services/user.ts:55 | await jwt.verify(auth.value) |
| 3 | Session authentication | Converters | authenticated user context | chiama | src/pages/listConverters.tsx:78 | auth: true |
| 4 | Conversion engine | Converters | registered converters with input and target format lists | legge | src/pages/listConverters.tsx:45 | Object.entries(getAllTargets()) |
| 5 | Converters | Signed-in user | HTML table of all 22 converters and format counts | trasferisce | src/pages/listConverters.tsx:28 | <h1 class="mb-4 text-xl">Converters</h1> |

### Job deletion

| field | value |
| --- | --- |
| area | dati dell'utente |
| types | funzionale |
| nodes | Signed-in user, Results, History, History and deletion routes, Session authentication, Session cookies, Job, Uploads directory, Output directory |

**Entries**

| kind | node | what |
| --- | --- | --- |
| controllo dell'interfaccia | Results | Delete button on GET /results/:jobId |
| controllo dell'interfaccia | History | Row Delete button and Delete Selected button on GET /history |

**Effects**

| node | what |
| --- | --- |
| Uploads directory | job uploads removed from disk |
| Output directory | job outputs and tar archives removed from disk |
| Job | job row deleted from SQLite |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Signed-in user | Results | click on Delete button for current job | attiva | src/pages/results.tsx:34 | action={`${WEBROOT}/delete/${job.id}`} |
| 2 | Results | History and deletion routes | POST /delete/:jobId | chiama | src/pages/results.tsx:34 | action={`${WEBROOT}/delete/${job.id}`} |
| 3 | Signed-in user | History | single job delete or Delete Selected bulk action | attiva | public/history.ts:61 | deleteButton?.addEventListener |
| 4 | History | History and deletion routes | POST /delete/:jobId or batched Eden POST /delete-multiple | chiama | public/history.ts:71 | api("/delete-multiple" |
| 5 | Session cookies | Session authentication | auth cookie | legge | src/services/user.ts:55 | await jwt.verify(auth.value) |
| 6 | Session authentication | History and deletion routes | authenticated user id | chiama | src/pages/deleteJob.tsx:42 | auth: true |
| 7 | Job | History and deletion routes | job ownership verification | legge | src/pages/deleteJob.tsx:19 | SELECT * FROM jobs WHERE user_id = ? AND id = ? |
| 8 | History and deletion routes | Output directory | recursive removal of job output folder | scrive | src/pages/deleteJob.tsx:28 | rmSync(`${outputDir}${job.user_id}/${job.id}` |
| 9 | History and deletion routes | Uploads directory | recursive removal of job uploads folder | scrive | src/pages/deleteJob.tsx:32 | rmSync(`${uploadsDir}${job.user_id}/${job.id}` |
| 10 | History and deletion routes | Job | DELETE FROM jobs row removal | scrive | src/pages/deleteJob.tsx:38 | DELETE FROM jobs WHERE id = ? |

### External CLI converter execution

| field | value |
| --- | --- |
| area | integrazioni esterne |
| types | operativo |
| nodes | Conversion engine, Uploads directory, External CLI converters, Output directory |

**Entries**

| kind | node | what |
| --- | --- | --- |
| comando | Conversion engine | Adapter invocation via child_process.execFile |

**Effects**

| node | what |
| --- | --- |
| Output directory | converted file produced on disk |
| Conversion engine | Done status or error returned |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Conversion engine | External CLI converters | child process command and converter-specific flags (plus FFMPEG_ARGS/FFMPEG_OUTPUT_ARGS) | chiama | src/converters/ffmpeg.ts:910 | execFile( |
| 2 | Uploads directory | External CLI converters | input file read from disk by converter binary | legge | src/converters/imagemagick.ts:484 | [...inputArgs, filePath, ...outputArgs, targetPath] |
| 3 | External CLI converters | Output directory | converted file written to targetPath | scrive | src/converters/ffmpeg.ts:912 | targetPath] |
| 4 | External CLI converters | Conversion engine | process exit status, stdout and stderr | trasferisce | src/converters/ffmpeg.ts:914 | (error, stdout, stderr) => |

### Expired job auto-cleanup

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Job auto-cleanup, Job, Output directory, Uploads directory |

**Entries**

| kind | node | what |
| --- | --- | --- |
| orario | Job auto-cleanup | Recursive scheduleDelayed timer every AUTO_DELETE_EVERY_N_HOURS (default 24h) |

**Effects**

| node | what |
| --- | --- |
| Output directory | expired outputs removed |
| Uploads directory | expired uploads removed |
| Job | expired rows deleted from jobs table |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Job | Job auto-cleanup | jobs older than AUTO_DELETE_EVERY_N_HOURS | legge | src/index.tsx:101 | SELECT * FROM jobs WHERE date_created < ? |
| 2 | Job auto-cleanup | Output directory | recursive deletion of expired output directory | scrive | src/index.tsx:107 | rmSync(`${outputDir}${job.user_id}/${job.id}` |
| 3 | Job auto-cleanup | Uploads directory | recursive deletion of expired uploads directory | scrive | src/index.tsx:111 | rmSync(`${uploadsDir}${job.user_id}/${job.id}` |
| 4 | Job auto-cleanup | Job | deletion of expired job row | scrive | src/index.tsx:117 | DELETE FROM jobs WHERE id = ? |

### Server startup and version check

| field | value |
| --- | --- |
| area | esercizio |
| types | tecnico |
| nodes | Developer, Container image, Server, Database, Database file, Static assets, External CLI converters, Job auto-cleanup |

**Entries**

| kind | node | what |
| --- | --- | --- |
| avvio di un processo | Container image | /entrypoint.sh /app/convertx or bun run dev |

**Effects**

| node | what |
| --- | --- |
| Database file | SQLite schema ready in WAL mode |
| Server | HTTP server listening on PORT (default 3000) |
| Job auto-cleanup | auto-delete schedule armed |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | Container image | container launch with PUID, PGID, UMASK and app env vars | attiva | Dockerfile:94 | ENTRYPOINT [ "/entrypoint.sh" ] |
| 2 | Container image | Server | exec /app/convertx (dropping privileges via gosu when PUID is non-zero) | attiva | entrypoint.sh:51 | exec gosu convertx |
| 3 | Server | Database | schema initialization, version-1 migration and WAL pragma | chiama | src/db/db.ts:56 | initializeDatabase(db) |
| 4 | Database | Database file | creation/opening of SQLite file | scrive | src/db/db.ts:55 | new Database(dbPath, { create: true }) |
| 5 | Server | Static assets | static file plugin mount for public/ | chiama | src/index.tsx:40 | await staticPlugin({ |
| 6 | Server | External CLI converters | production version probes for 17 installed converter tools | chiama | src/helpers/printVersions.ts:20 | exec("pandoc -v" |
| 7 | Server | Job auto-cleanup | initial cleanup run and recurring schedule | attiva | src/index.tsx:124 | clearJobs(); |

### Health check

| field | value |
| --- | --- |
| area | esercizio |
| types | operativo |
| nodes | Docker container, Healthcheck route |

**Entries**

| kind | node | what |
| --- | --- | --- |
| rotta | Healthcheck route | GET /healthcheck |

**Effects**

| node | what |
| --- | --- |
| Docker container | 200 OK liveness status returned |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Docker container | Healthcheck route | GET /healthcheck probe | chiama | src/pages/healthcheck.tsx:6 | "/healthcheck" |
| 2 | Healthcheck route | Docker container | JSON { status: "ok" } | trasferisce | src/pages/healthcheck.tsx:8 | return { status: "ok" } |

### Continuous testing and linting

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, GitHub, Github Actions, Test workflow, Lint workflow, Autofix workflow, Repository metadata and bots, npm registry, Test suite, autofix.ci, Renovate |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub | push or pull_request to main |

**Effects**

| node | what |
| --- | --- |
| Test suite | unit, client DOM and page route tests verified |
| autofix.ci | formatting fixes applied to PRs |
| GitHub | check statuses, labels and dependency PRs updated |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | GitHub | push or pull request to main | attiva | .github/workflows/run-bun-test.yml:6 | push: |
| 2 | GitHub | Github Actions | repository event dispatch | attiva | .github/workflows/run-bun-test.yml:5 | on: |
| 3 | Github Actions | Test workflow | unit test job execution | attiva | .github/workflows/run-bun-test.yml:17 | test: |
| 4 | Test workflow | npm registry | bun install dependency download | chiama | .github/workflows/run-bun-test.yml:30 | run: bun install |
| 5 | Test workflow | Test suite | bun run test execution | chiama | .github/workflows/run-bun-test.yml:33 | run: bun run test |
| 6 | Github Actions | Lint workflow | lint job execution | attiva | .github/workflows/check-lint.yml:17 | lint: |
| 7 | Lint workflow | npm registry | bun install dependency download | chiama | .github/workflows/check-lint.yml:30 | run: bun install |
| 8 | Github Actions | Autofix workflow | format job execution | attiva | .github/workflows/autofix.yml:14 | autofix: |
| 9 | Autofix workflow | autofix.ci | formatting diff commit back to PR | chiama | .github/workflows/autofix.yml:30 | autofix-ci/action |
| 10 | Github Actions | Repository metadata and bots | conventional commit PR labeling | attiva | .github/workflows/conventional-label.yml:13 | c4illin/autolabel@main |
| 11 | Repository metadata and bots | Renovate | dependency update policy in renovate.json | legge | renovate.json:2 | renovate-schema.json |
| 12 | Renovate | GitHub | automated dependency update pull requests | chiama | renovate.json:5 | "enabled": true |

### Multi-arch container image publishing

| field | value |
| --- | --- |
| area | esercizio |
| types | devops |
| nodes | Developer, GitHub, Github Actions, Docker publish workflow, Container image, Docker Hub, npm registry, Debian APT repositories, PyPI, Test suite, GitHub Container Registry |

**Entries**

| kind | node | what |
| --- | --- | --- |
| evento del repository | GitHub | push to main, v*.*.* tag, pull request or workflow_dispatch |

**Effects**

| node | what |
| --- | --- |
| Test suite | all-formats and printVersions integration tests verified on amd64 |
| GitHub Container Registry | multi-arch OCI image published |
| Docker Hub | multi-arch image and README description published |

**Steps**

| # | from | to | data | kind | cite | has |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Developer | GitHub | push to main, v*.*.* tag or README update | attiva | .github/workflows/docker-publish.yml:8 | tags: ["v*.*.*"] |
| 2 | GitHub | Github Actions | workflow trigger | attiva | .github/workflows/docker-publish.yml:5 | on: |
| 3 | Github Actions | Docker publish workflow | amd64/arm64 build, merge and description sync jobs | attiva | .github/workflows/docker-publish.yml:22 | build: |
| 4 | Docker publish workflow | Container image | docker buildx build for test and release targets | chiama | .github/workflows/docker-publish.yml:82 | target: test |
| 5 | Container image | Docker Hub | pull oven/bun:1.4.5-slim and debian:testing-slim base images | chiama | Dockerfile:1 | FROM oven/bun:1.4.5-slim AS base |
| 6 | Container image | npm registry | bun install --frozen-lockfile | chiama | Dockerfile:4 | RUN bun install --frozen-lockfile |
| 7 | Container image | Debian APT repositories | apt-get install of converter packages | chiama | Dockerfile:17 | apt-get update && apt-get install |
| 8 | Container image | PyPI | pipx install markitdown[all] and Brotli upgrade | chiama | Dockerfile:59 | pipx install "markitdown[all]" |
| 9 | Container image | GitHub | curl download of VTracer 0.6.4 release tarball | chiama | Dockerfile:75 | vtracer/releases/download/0.6.4 |
| 10 | Docker publish workflow | Test suite | bun test tests/integration inside convertx:test on amd64 | chiama | .github/workflows/docker-publish.yml:91 | bun test tests/integration |
| 11 | Docker publish workflow | GitHub Container Registry | push per-arch digests and merged multi-arch manifest list | scrive | .github/workflows/docker-publish.yml:104 | ghcr.io/${{ env.REPO }} |
| 12 | Docker publish workflow | Docker Hub | push merged multi-arch manifest list and README description | scrive | .github/workflows/docker-publish.yml:167 | docker/login-action@v4 |

## 5. Areas and packages

| name | present |
| --- | --- |
| accesso e identità | yes |
| funzioni principali | yes |
| pagamenti e abbonamenti | no |
| dati dell'utente | yes |
| integrazioni esterne | yes |
| comunicazioni | no |
| amministrazione | no |
| esercizio | yes |

| kind | path | manifest |
| --- | --- | --- |
| npm-package | . | package.json |

## 6. Modules

| name | type | root | tool | manifest | lockfile | languages | toolchains | technologies | start | build | lint | test | runnable | description |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| convertx-frontend | web | . | bun | package.json | bun.lock | typescript, javascript, css, shell, dockerfile | `[{"tool": "bun", "version": "1.4.5", "declared_in": ".bun-version"}, {"tool": "bun", "version": "1.4.5", "declared_in": "mise.toml"}, {"tool": "bun", "version": "1.4.5-slim", "declared_in": "Dockerfile"}, {"tool": "bun", "version": "1.4.2", "declared_in": ".devcontainer/Dockerfile"}]` | bun, typescript, elysia, elysia-eden, elysia-html, elysia-jwt, elysia-static, kitajs-html, sanitize-filename, sqlite, tailwindcss, postcss, tailwind-scrollbar, happy-dom, bun-test, eslint, typescript-eslint, knip, npm-run-all2, biome, prettier, docker, docker-compose, github-actions, renovate, mise, bash, assimp, calibre, dasel, djvulibre, dvisvgm, ffmpeg, graphicsmagick, imagemagick, inkscape, libheif, libjxl, libreoffice, markitdown, msgconvert, pandoc, poppler, potrace, resvg, libvips, vtracer, xelatex | `{"command": "bun run dev", "declared_in": "package.json:8", "port": 3000}` | `{"command": "bun run build", "declared_in": "package.json:21"}` | `{"command": "bun run lint", "declared_in": "package.json:22"}` | `{"command": "bun test", "declared_in": "package.json:28", "runner": "bun test", "source": "project"}` | yes | ConvertX, a self-hosted online file converter: a Bun and Elysia server with server-rendered pages, SQLite and external converter programs. |

## 7. Edges between modules

None.

## 8. External services and projects

| name | type | declared_in | registry | used_by | url |
| --- | --- | --- | --- | --- | --- |
| SQLite | database | src/db/db.ts:1, src/db/db.ts:55 | sqlite | src/db/db.ts::initializeDatabase, src/pages/user.tsx::user, src/pages/root.tsx::root, src/pages/upload.tsx::upload, src/pages/convert.tsx::convert, src/pages/results.tsx::results, src/pages/download.tsx::download, src/pages/history.tsx::history, src/pages/deleteJob.tsx::deleteJob, src/pages/deleteFile.tsx::deleteFile, src/converters/main.ts::handleConvert, src/index.tsx::clearJobs |  |
| FFmpeg | altro | Dockerfile:26, src/converters/ffmpeg.ts:911 | ffmpeg | src/converters/ffmpeg.ts::convert, src/helpers/printVersions.ts:31 |  |
| Assimp | altro | Dockerfile:18, src/converters/assimp.ts:126 |  | src/converters/assimp.ts::convert, src/helpers/printVersions.ts:131 |  |
| Calibre | altro | Dockerfile:20, src/converters/calibre.ts:83 |  | src/converters/calibre.ts::convert, src/helpers/printVersions.ts:143 |  |
| Dasel | altro | Dockerfile:22, src/converters/dasel.ts:30 |  | src/converters/dasel.ts::convert, src/helpers/printVersions.ts:97 |  |
| DjVuLibre | altro | Dockerfile:24, src/converters/djvu.ts:23 |  | src/converters/djvu.ts::convert |  |
| dvisvgm | altro | Dockerfile:25, src/converters/dvisvgm.ts:34 |  | src/converters/dvisvgm.ts::convert |  |
| GraphicsMagick | altro | Dockerfile:29, src/converters/graphicsmagick.ts:324 |  | src/converters/graphicsmagick.ts::convert, src/helpers/printVersions.ts:64 |  |
| ImageMagick | altro | Dockerfile:30, src/converters/imagemagick.ts:483 |  | src/converters/imagemagick.ts::convert, src/helpers/printVersions.ts:53 |  |
| Inkscape | altro | Dockerfile:31, src/converters/inkscape.ts:41 |  | src/converters/inkscape.ts::convert, src/helpers/printVersions.ts:75 |  |
| libheif | altro | Dockerfile:33, src/converters/libheif.ts:23 |  | src/converters/libheif.ts::convert, src/helpers/printVersions.ts:154 |  |
| libjxl | altro | Dockerfile:34, src/converters/libjxl.ts:27, src/converters/libjxl.ts:31 |  | src/converters/libjxl.ts::convert, src/helpers/printVersions.ts:86 |  |
| LibreOffice | altro | Dockerfile:35, src/converters/libreoffice.ts:186 |  | src/converters/libreoffice.ts::convert, src/helpers/printVersions.ts:177 |  |
| MarkItDown | altro | Dockerfile:59, src/converters/markitdown.ts:38 |  | src/converters/markitdown.ts::convert, src/helpers/printVersions.ts:203 |  |
| msgconvert | altro | Dockerfile:41, src/converters/msgconvert.ts:29 |  | src/converters/msgconvert.ts::convert, src/helpers/printVersions.ts:189 |  |
| Pandoc | altro | Dockerfile:44, src/converters/pandoc.ts:148 |  | src/converters/pandoc.ts::convert, src/helpers/printVersions.ts:20 |  |
| Poppler pdftops | altro | Dockerfile:45, src/converters/pdftops.ts:31 |  | src/converters/pdftops.ts::convert |  |
| Potrace | altro | Dockerfile:46, src/converters/potrace.ts:35 |  | src/converters/potrace.ts::convert, src/helpers/printVersions.ts:165 |  |
| resvg | altro | Dockerfile:49, src/converters/resvg.ts:23 |  | src/converters/resvg.ts::convert, src/helpers/printVersions.ts:120 |  |
| libvips | altro | Dockerfile:39, src/converters/vips.ts:124 |  | src/converters/vips.ts::convert, src/helpers/printVersions.ts:42 |  |
| VTracer | altro | Dockerfile:75, src/converters/vtracer.ts:64 |  | src/converters/vtracer.ts::convert |  |
| TeX Live XeLaTeX | altro | Dockerfile:32, Dockerfile:54, src/converters/xelatex.ts:27 |  | src/converters/xelatex.ts::convert, src/helpers/printVersions.ts:109 |  |
| Github Actions | servizio o API | .github/workflows/run-bun-test.yml:19, .github/workflows/check-lint.yml:19, .github/workflows/autofix.yml:15, .github/workflows/docker-publish.yml:36 | github.actions | .github/workflows/run-bun-test.yml, .github/workflows/check-lint.yml, .github/workflows/autofix.yml, .github/workflows/docker-publish.yml, .github/workflows/dockerhub-description.yml, .github/workflows/remove-docker-tag.yml, .github/workflows/conventional-label.yml |  |
| GitHub | servizio o API | Dockerfile:75, .devcontainer/Dockerfile:48, src/components/base.tsx:30, src/pages/user.tsx:217 | github | Dockerfile, .devcontainer/Dockerfile, src/components/base.tsx, src/pages/user.tsx |  |
| Docker Hub | servizio o API | Dockerfile:1, Dockerfile:9, .github/workflows/docker-publish.yml:167, .github/workflows/dockerhub-description.yml:23 | docker-hub | Dockerfile, .devcontainer/Dockerfile, .github/workflows/docker-publish.yml, .github/workflows/dockerhub-description.yml |  |
| GitHub Container Registry | servizio o API | .github/workflows/docker-publish.yml:73, .github/workflows/remove-docker-tag.yml:18, .devcontainer/devcontainer.json:7 |  | .github/workflows/docker-publish.yml, .github/workflows/remove-docker-tag.yml, .devcontainer/devcontainer.json | https://ghcr.io |
| Debian APT repositories | servizio o API | Dockerfile:17, .devcontainer/Dockerfile:5 |  | Dockerfile, .devcontainer/Dockerfile |  |
| PyPI | servizio o API | Dockerfile:59, Dockerfile:63 |  | Dockerfile |  |
| npm registry | servizio o API | Dockerfile:4, .github/workflows/run-bun-test.yml:30, bun.lock:1 | npm | Dockerfile, .github/workflows/run-bun-test.yml, .github/workflows/check-lint.yml, .github/workflows/autofix.yml |  |
| Renovate | servizio o API | renovate.json:2 | renovate | renovate.json |  |
| autofix.ci | servizio o API | .github/workflows/autofix.yml:30 |  | .github/workflows/autofix.yml |  |

## 9. Entry points

### route

| kind | module | method | path | handler | at | auth | note | literal | static |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | convertx-frontend | GET | / | src/pages/root.tsx::root | src/pages/root.tsx:23 | manual JWT or anonymous session |  |  |  |
|  | convertx-frontend | GET | /setup | src/pages/user.tsx::user | src/pages/user.tsx:167 | FIRST_RUN only |  |  |  |
|  | convertx-frontend | GET | /register | src/pages/user.tsx::user | src/pages/user.tsx:228 | ACCOUNT_REGISTRATION only |  |  |  |
|  | convertx-frontend | POST | /register | src/pages/user.tsx::user | src/pages/user.tsx:284 | FIRST_RUN or ACCOUNT_REGISTRATION |  |  |  |
|  | convertx-frontend | GET | /login | src/pages/user.tsx::user | src/pages/user.tsx:339 |  |  |  |  |
|  | convertx-frontend | POST | /login | src/pages/user.tsx::user | src/pages/user.tsx:361 |  |  |  |  |
|  | convertx-frontend | GET | /logoff | src/pages/user.tsx::user | src/pages/user.tsx:401 |  |  |  |  |
|  | convertx-frontend | POST | /logoff | src/pages/user.tsx::user | src/pages/user.tsx:408 |  |  |  |  |
|  | convertx-frontend | GET | /account | src/pages/user.tsx::user | src/pages/user.tsx:416 | userService auth macro |  |  |  |
|  | convertx-frontend | POST | /account | src/pages/user.tsx::user | src/pages/user.tsx:435 | manual JWT check on auth cookie |  |  |  |
|  | convertx-frontend | POST | /upload | src/pages/upload.tsx::upload | src/pages/upload.tsx:10 | userService auth macro |  |  |  |
|  | convertx-frontend | POST | /conversions | src/pages/chooseConverter.tsx::chooseConverter | src/pages/chooseConverter.tsx:7 |  |  |  |  |
|  | convertx-frontend | POST | /convert | src/pages/convert.tsx::convert | src/pages/convert.tsx:15 | userService auth macro |  |  |  |
|  | convertx-frontend | POST | /delete | src/pages/deleteFile.tsx::deleteFile | src/pages/deleteFile.tsx:13 | userService auth macro |  |  |  |
|  | convertx-frontend | GET | /results/:jobId | src/pages/results.tsx::results | src/pages/results.tsx:156 | userService auth macro |  |  |  |
|  | convertx-frontend | POST | /progress/:jobId | src/pages/results.tsx::results | src/pages/results.tsx:207 | userService auth macro |  |  |  |
|  | convertx-frontend | GET | /download/:userId/:jobId/:fileName | src/pages/download.tsx::download | src/pages/download.tsx:18 | userService auth macro |  |  |  |
|  | convertx-frontend | GET | /archive/:jobId | src/pages/download.tsx::download | src/pages/download.tsx:46 | userService auth macro |  |  |  |
|  | convertx-frontend | GET | /history | src/pages/history.tsx::history | src/pages/history.tsx:20 | userService auth macro |  |  |  |
|  | convertx-frontend | POST | /delete/:jobId | src/pages/deleteJob.tsx::deleteJob | src/pages/deleteJob.tsx:16 | userService auth macro |  |  |  |
|  | convertx-frontend | POST | /delete-multiple | src/pages/deleteJob.tsx::deleteJob | src/pages/deleteJob.tsx:46 | userService auth macro |  |  |  |
|  | convertx-frontend | GET | /converters | src/pages/listConverters.tsx::listConverters | src/pages/listConverters.tsx:10 | userService auth macro |  |  |  |
|  | convertx-frontend | GET | /healthcheck | src/pages/healthcheck.tsx::healthcheck | src/pages/healthcheck.tsx:6 | no |  |  |  |
|  | convertx-frontend | GET | /generated.css | src/index.tsx:69 | src/index.tsx:69 |  | registered dynamically only when NODE_ENV !== production; in production served from public/generated.css |  |  |
| static files served from public/ via @elysiajs/static | convertx-frontend | GET | /* |  | src/index.tsx:40 |  |  | staticPlugin | public |

### page

| kind | module | template | route | title | rendered_by | at | components | script |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
|  | convertx-frontend | src/pages/root.tsx | / | ConvertX | src/pages/root.tsx::root | src/pages/root.tsx:135 | BaseHtml, Header | public/script.ts |
|  | convertx-frontend | src/pages/user.tsx | /setup | ConvertX \| Setup | src/pages/user.tsx::user | src/pages/user.tsx:173 | BaseHtml |  |
|  | convertx-frontend | src/pages/user.tsx | /register | ConvertX \| Register | src/pages/user.tsx::user | src/pages/user.tsx:234 | BaseHtml, Header |  |
|  | convertx-frontend | src/pages/user.tsx | /login | ConvertX \| Login | src/pages/user.tsx::LoginPage | src/pages/user.tsx:32 | BaseHtml, Header, ErrorBanner |  |
|  | convertx-frontend | src/pages/user.tsx | /account | ConvertX \| Account | src/pages/user.tsx::AccountPage | src/pages/user.tsx:98 | BaseHtml, Header, ErrorBanner |  |
|  | convertx-frontend | src/pages/results.tsx | /results/:jobId | ConvertX \| Result | src/pages/results.tsx::results | src/pages/results.tsx:183 | BaseHtml, Header, ResultsArticle | public/results.ts |
| HTML fragment | convertx-frontend | src/pages/results.tsx | /progress/:jobId |  | src/pages/results.tsx::ResultsArticle | src/pages/results.tsx:14 |  |  |
|  | convertx-frontend | src/pages/history.tsx | /history | ConvertX \| Results | src/pages/history.tsx::history | src/pages/history.tsx:43 | BaseHtml, Header, DeleteIcon, EyeIcon | public/history.ts |
|  | convertx-frontend | src/pages/listConverters.tsx | /converters | ConvertX \| Converters | src/pages/listConverters.tsx::listConverters | src/pages/listConverters.tsx:13 | BaseHtml, Header |  |
| HTML fragment | convertx-frontend | src/pages/chooseConverter.tsx | /conversions |  | src/pages/chooseConverter.tsx::chooseConverter | src/pages/chooseConverter.tsx:14 |  |  |

### component

| kind | module | symbol | at |
| --- | --- | --- | --- |
| HTML shell layout | convertx-frontend | src/components/base.tsx::BaseHtml | src/components/base.tsx:3 |
| navigation header | convertx-frontend | src/components/header.tsx::Header | src/components/header.tsx:1 |
| alert banner | convertx-frontend | src/pages/user.tsx::ErrorBanner | src/pages/user.tsx:21 |
| SVG icon | convertx-frontend | src/icons/delete.tsx::DeleteIcon | src/icons/delete.tsx:1 |
| SVG icon | convertx-frontend | src/icons/download.tsx::DownloadIcon | src/icons/download.tsx:1 |
| SVG icon | convertx-frontend | src/icons/eye.tsx::EyeIcon | src/icons/eye.tsx:1 |

### client_script

| module | what | at | bundle | used_by | uses_eden | symbol |
| --- | --- | --- | --- | --- | --- | --- |
| convertx-frontend | Drag-and-drop/file upload via XHR, format discovery via Eden POST /conversions, staged file removal via Eden POST /delete and preset target selection | public/script.ts:29 | public/script.js | src/pages/root.tsx:267 | yes |  |
| convertx-frontend | Polls Eden POST /progress/:jobId every 1s until conversion finishes and triggers staggered Download All clicks | public/results.ts:11 | public/results.js | src/pages/results.tsx:199 | yes |  |
| convertx-frontend | Expands job detail rows, tracks checkbox selection and posts batched Eden POST /delete-multiple requests | public/history.ts:15 | public/history.js | src/pages/history.tsx:245 | yes |  |
| convertx-frontend | Typed Eden client factory derived from composed Elysia App type | src/eden.ts:42 |  | src/index.tsx:93 |  | src/eden.ts::createEdenClient |

### action

| label | in | at | does | handler |
| --- | --- | --- | --- | --- |
| Branding / Home | src/components/header.tsx | src/components/header.tsx:98 | GET / |  |
| History | src/components/header.tsx | src/components/header.tsx:27 | GET /history (when loggedIn and !hideHistory) |  |
| Account | src/components/header.tsx | src/components/header.tsx:40 | GET /account (when loggedIn and !allowUnauthenticated) |  |
| Logout | src/components/header.tsx | src/components/header.tsx:53 | GET /logoff (when loggedIn and !allowUnauthenticated) |  |
| Login | src/components/header.tsx | src/components/header.tsx:70 | GET /login (when logged out) |  |
| Register (header) | src/components/header.tsx | src/components/header.tsx:82 | GET /register (when logged out and accountRegistration) |  |
| Create account | src/pages/user.tsx | src/pages/user.tsx:208 | POST /register from /setup form |  |
| Register (login page link) | src/pages/user.tsx | src/pages/user.tsx:81 | GET /register (when ACCOUNT_REGISTRATION) |  |
| Login (submit) | src/pages/user.tsx | src/pages/user.tsx:88 | POST /login |  |
| Register (submit) | src/pages/user.tsx | src/pages/user.tsx:275 | POST /register |  |
| Update | src/pages/user.tsx | src/pages/user.tsx:155 | POST /account |  |
| Choose a file / Dropzone | src/pages/root.tsx | src/pages/root.tsx:176 | uploads via XHR POST /upload and queries POST /conversions | public/script.ts:252 |
| Remove staged file | public/script.ts | public/script.ts:102 | POST /delete via Eden | public/script.ts::deleteRow |
| Search for conversions / target button | src/pages/root.tsx | src/pages/root.tsx:191 | filters and picks target format and converter | public/script.ts::updateSearchBar |
| Convert | src/pages/root.tsx | src/pages/root.tsx:261 | POST /convert with file_names JSON and convert_to |  |
| Delete job (results page) | src/pages/results.tsx | src/pages/results.tsx:34 | POST /delete/:jobId |  |
| Tar | src/pages/results.tsx | src/pages/results.tsx:46 | GET /archive/:jobId |  |
| All | src/pages/results.tsx | src/pages/results.tsx:53 | clicks each file download link with 300ms stagger | public/results.ts:42 |
| Preview converted file | src/pages/results.tsx | src/pages/results.tsx:127 | GET /download/:userId/:jobId/:fileName |  |
| Download converted file | src/pages/results.tsx | src/pages/results.tsx:136 | GET /download/:userId/:jobId/:fileName |  |
| Delete Selected | src/pages/history.tsx | src/pages/history.tsx:63 | batched Eden POST /delete-multiple | public/history.ts:61 |
| View job results (history row) | src/pages/history.tsx | src/pages/history.tsx:193 | GET /results/:jobId |  |
| Delete job (history row) | src/pages/history.tsx | src/pages/history.tsx:197 | POST /delete/:jobId |  |
| Expand job details | src/pages/history.tsx | src/pages/history.tsx:162 | toggles file list row in DOM | public/history.ts:21 |

### main

| module | what | at |
| --- | --- | --- |
| convertx-frontend | Elysia HTTP server entrypoint listening on process.env.PORT \|\| 3000 | src/index.tsx:76 |
| convertx-frontend | Docker container entrypoint configuring PUID, PGID, UMASK and execing /app/convertx | entrypoint.sh:1 |

### scheduled

| module | what | symbol | at | schedule |
| --- | --- | --- | --- | --- |
| convertx-frontend | Deletes expired jobs from SQLite and removes their upload and output directories | src/index.tsx::clearJobs | src/index.tsx:99 | every AUTO_DELETE_EVERY_N_HOURS hours (default 24h) via scheduleDelayed |

### event

| kind | module | what | symbol | at |
| --- | --- | --- | --- | --- |
| Elysia auth macro | convertx-frontend | Verifies auth JWT cookie on every route with auth: true | src/services/user.ts::userService | src/services/user.ts:34 |
| Elysia onError hook | convertx-frontend | Logs 404 warnings and uncaught server errors |  | src/index.tsx:57 |
| SIGINT/SIGTERM signal handler | convertx-frontend | Cancels cleanup timer, stops Elysia server and closes SQLite DB | src/index.tsx::handleShutdown | src/index.tsx:144 |

### test

| module | what | at | runner | scope |
| --- | --- | --- | --- | --- |
| convertx-frontend | Preload hook isolating DB_PATH, CONVERTX_TEST_ROOT, env flags and src/index dirs for all 48 non-integration test files | tests/preload.ts:1 | bun test | unit |
| convertx-frontend | Happy DOM harness testing public/script.ts, public/results.ts and public/history.ts | tests/client/dom.ts:46 | bun test | unit |
| convertx-frontend | In-process Elysia app harness used by 13 of the 14 tests/pages/*.test.ts files (tests/pages/auth.test.ts builds a minimal Elysia instance directly) | tests/pages/helpers/app.ts:33 | bun test | unit |
| convertx-frontend | Verifies src/eden.ts app route composition | tests/eden/app.test.ts:5 | bun test | unit |
| convertx-frontend | Runs real CLI converters in Docker test image against sample inputs and matches snapshot | tests/integration/converters/all-formats.test.ts:24 | bun test | integration |
| convertx-frontend | Verifies production version logging of all installed CLI binaries inside Docker test image | tests/integration/printVersions.test.ts:17 | bun test | integration |

## 10. Routes and their callers

| kind | module | method | path | caller | handler | note | through |
| --- | --- | --- | --- | --- | --- | --- | --- |
|  | convertx-frontend | GET | / | src/components/header.tsx:98 | src/pages/root.tsx::root |  |  |
|  | convertx-frontend | GET | /history | src/components/header.tsx:27 | src/pages/history.tsx::history |  |  |
|  | convertx-frontend | GET | /account | src/components/header.tsx:40 | src/pages/user.tsx::user |  |  |
|  | convertx-frontend | GET | /logoff | src/components/header.tsx:53 | src/pages/user.tsx::user |  |  |
|  | convertx-frontend | GET | /login | src/components/header.tsx:70 | src/pages/user.tsx::user |  |  |
|  | convertx-frontend | GET | /register | src/components/header.tsx:82 | src/pages/user.tsx::user |  |  |
|  | convertx-frontend | GET | /generated.css | src/components/base.tsx:18 | src/index.tsx:69 | dev route or static public/generated.css |  |
| static asset apple-touch-icon.png | convertx-frontend | GET | /* | src/components/base.tsx:19 |  |  |  |
| static asset favicon-32x32.png | convertx-frontend | GET | /* | src/components/base.tsx:20 |  |  |  |
| static asset favicon-16x16.png | convertx-frontend | GET | /* | src/components/base.tsx:21 |  |  |  |
| static asset site.webmanifest | convertx-frontend | GET | /* | src/components/base.tsx:22 |  |  |  |
| form post to current URL | convertx-frontend | POST | /login | src/pages/user.tsx:50 | src/pages/user.tsx::user |  |  |
|  | convertx-frontend | GET | /register | src/pages/user.tsx:81 | src/pages/user.tsx::user |  |  |
| form post to current URL | convertx-frontend | POST | /account | src/pages/user.tsx:117 | src/pages/user.tsx::user |  |  |
|  | convertx-frontend | POST | /register | src/pages/user.tsx:183 | src/pages/user.tsx::user |  |  |
| form post to current URL | convertx-frontend | POST | /register | src/pages/user.tsx:250 | src/pages/user.tsx::user |  |  |
|  | convertx-frontend | POST | /convert | src/pages/root.tsx:186 | src/pages/convert.tsx::convert |  |  |
| static script script.js | convertx-frontend | GET | /* | src/pages/root.tsx:267 |  |  |  |
| Eden client call | convertx-frontend | POST | /conversions | public/script.ts:33 | src/pages/chooseConverter.tsx::chooseConverter |  |  |
| Eden client call | convertx-frontend | POST | /delete | public/script.ts:39 | src/pages/deleteFile.tsx::deleteFile |  |  |
| XMLHttpRequest multipart upload | convertx-frontend | POST | /upload | public/script.ts:328 | src/pages/upload.tsx::upload |  |  |
|  | convertx-frontend | POST | /delete/:jobId | src/pages/results.tsx:34 | src/pages/deleteJob.tsx::deleteJob |  |  |
|  | convertx-frontend | GET | /archive/:jobId | src/pages/results.tsx:46 | src/pages/download.tsx::download |  |  |
|  | convertx-frontend | GET | /download/:userId/:jobId/:fileName | src/pages/results.tsx:127 | src/pages/download.tsx::download |  | src/helpers/buildDownloadUrl.ts::buildDownloadUrl |
|  | convertx-frontend | GET | /download/:userId/:jobId/:fileName | src/pages/results.tsx:136 | src/pages/download.tsx::download |  | src/helpers/buildDownloadUrl.ts::buildDownloadUrl |
| static script results.js | convertx-frontend | GET | /* | src/pages/results.tsx:199 |  |  |  |
| Eden client polling call | convertx-frontend | POST | /progress/:jobId | public/results.ts:18 | src/pages/results.tsx::results |  |  |
|  | convertx-frontend | GET | /results/:jobId | src/pages/history.tsx:193 | src/pages/results.tsx::results |  |  |
|  | convertx-frontend | POST | /delete/:jobId | src/pages/history.tsx:197 | src/pages/deleteJob.tsx::deleteJob |  |  |
| static script history.js | convertx-frontend | GET | /* | src/pages/history.tsx:245 |  |  |  |
| Eden client batched call | convertx-frontend | POST | /delete-multiple | public/history.ts:71 | src/pages/deleteJob.tsx::deleteJob |  |  |
| 302 redirect on unauthorized HTML request | convertx-frontend | GET | /login | src/services/user.ts:39 | src/pages/user.tsx::user |  |  |
| redirect | convertx-frontend | GET | /login | src/pages/user.tsx:169 | src/pages/user.tsx::user |  |  |
| redirect | convertx-frontend | GET | /login | src/pages/user.tsx:230 | src/pages/user.tsx::user |  |  |
| redirect | convertx-frontend | GET | /login | src/pages/user.tsx:287 | src/pages/user.tsx::user |  |  |
| redirect | convertx-frontend | GET | / | src/pages/user.tsx:334 | src/pages/root.tsx::root |  |  |
| redirect | convertx-frontend | GET | /setup | src/pages/user.tsx:342 | src/pages/user.tsx::user |  |  |
| redirect | convertx-frontend | GET | / | src/pages/user.tsx:350 | src/pages/root.tsx::root |  |  |
| redirect | convertx-frontend | GET | / | src/pages/user.tsx:397 | src/pages/root.tsx::root |  |  |
| redirect | convertx-frontend | GET | /login | src/pages/user.tsx:406 | src/pages/user.tsx::user |  |  |
| redirect | convertx-frontend | GET | /login | src/pages/user.tsx:413 | src/pages/user.tsx::user |  |  |
| redirect | convertx-frontend | GET | / | src/pages/user.tsx:419 | src/pages/root.tsx::root |  |  |
| redirect | convertx-frontend | GET | / | src/pages/user.tsx:425 | src/pages/root.tsx::root |  |  |
| redirect | convertx-frontend | GET | /login | src/pages/user.tsx:438 | src/pages/user.tsx::user |  |  |
| redirect | convertx-frontend | GET | /login | src/pages/user.tsx:443 | src/pages/user.tsx::user |  |  |
| redirect | convertx-frontend | GET | /login | src/pages/user.tsx:451 | src/pages/user.tsx::user |  |  |
| redirect | convertx-frontend | GET | / | src/pages/user.tsx:488 | src/pages/root.tsx::root |  |  |
| redirect | convertx-frontend | GET | /setup | src/pages/root.tsx:27 | src/pages/user.tsx::user |  |  |
| redirect | convertx-frontend | GET | /login | src/pages/root.tsx:31 | src/pages/user.tsx::user |  |  |
| redirect | convertx-frontend | GET | /login | src/pages/root.tsx:101 | src/pages/user.tsx::user |  |  |
| redirect | convertx-frontend | GET | /login | src/pages/root.tsx:107 | src/pages/user.tsx::user |  |  |
| redirect | convertx-frontend | GET | / | src/pages/upload.tsx:13 | src/pages/root.tsx::root |  |  |
| redirect | convertx-frontend | GET | / | src/pages/upload.tsx:21 | src/pages/root.tsx::root |  |  |
| redirect | convertx-frontend | GET | /login | src/pages/convert.tsx:18 | src/pages/user.tsx::user |  |  |
| redirect | convertx-frontend | GET | /login | src/pages/convert.tsx:23 | src/pages/user.tsx::user |  |  |
| redirect | convertx-frontend | GET | / | src/pages/convert.tsx:27 | src/pages/root.tsx::root |  |  |
| redirect | convertx-frontend | GET | / | src/pages/convert.tsx:36 | src/pages/root.tsx::root |  |  |
| redirect | convertx-frontend | GET | / | src/pages/convert.tsx:61 | src/pages/root.tsx::root |  |  |
| redirect | convertx-frontend | GET | / | src/pages/convert.tsx:68 | src/pages/root.tsx::root |  |  |
| redirect | convertx-frontend | GET | / | src/pages/convert.tsx:72 | src/pages/root.tsx::root |  |  |
| redirect | convertx-frontend | GET | / | src/pages/convert.tsx:76 | src/pages/root.tsx::root |  |  |
| redirect | convertx-frontend | GET | /results/:jobId | src/pages/convert.tsx:104 | src/pages/results.tsx::results |  |  |
| redirect | convertx-frontend | GET | / | src/pages/deleteFile.tsx:16 | src/pages/root.tsx::root |  |  |
| redirect | convertx-frontend | GET | / | src/pages/deleteFile.tsx:24 | src/pages/root.tsx::root |  |  |
| redirect | convertx-frontend | GET | / | src/pages/history.tsx:23 | src/pages/root.tsx::root |  |  |
| redirect | convertx-frontend | GET | /login | src/pages/history.tsx:27 | src/pages/user.tsx::user |  |  |
| redirect | convertx-frontend | GET | /history | src/pages/deleteJob.tsx:39 | src/pages/history.tsx::history |  |  |

## 11. Calls to external services

| to | what | caller | used_by |
| --- | --- | --- | --- |
| Assimp | execFile assimp export <input> <output> -f<format> | src/converters/assimp.ts:125 | src/converters/main.ts::mainConverter |
| Calibre | execFile ebook-convert <input> <output> | src/converters/calibre.ts:83 | src/converters/main.ts::mainConverter |
| Dasel | execFile dasel reading input format and writing converted output via fs.writeFile | src/converters/dasel.ts:30 | src/converters/main.ts::mainConverter |
| DjVuLibre | execFile ddjvu -format=<convertTo> <input> <output> | src/converters/djvu.ts:23 | src/converters/main.ts::mainConverter |
| dvisvgm | execFile dvisvgm converting DVI/EPS/PDF/PS to SVG/SVGZ | src/converters/dvisvgm.ts:34 | src/converters/main.ts::mainConverter |
| ffmpeg | execFile ffmpeg with FFMPEG_ARGS, codec/audio flags, FFMPEG_OUTPUT_ARGS and 50MB maxBuffer | src/converters/ffmpeg.ts:910 | src/converters/main.ts::mainConverter |
| GraphicsMagick | execFile gm convert <input> -auto-orient <output> | src/converters/graphicsmagick.ts:324 | src/converters/main.ts::mainConverter |
| ImageMagick | execFile magick converting raster/vector/PDF/EMF images with -auto-orient | src/converters/imagemagick.ts:482 | src/converters/main.ts::mainConverter |
| Inkscape | execFile inkscape <input> -o <output> | src/converters/inkscape.ts:41 | src/converters/main.ts::mainConverter |
| libheif | execFile heif-convert <input> <output> | src/converters/libheif.ts:23 | src/converters/main.ts::mainConverter |
| libjxl | execFile djxl or cjxl <input> <output> | src/converters/libjxl.ts:35 | src/converters/main.ts::mainConverter |
| LibreOffice | execFile soffice --headless --convert-to <target> ... | src/converters/libreoffice.ts:186 | src/converters/main.ts::mainConverter |
| MarkItDown | execFile markitdown <input> -o <output> | src/converters/markitdown.ts:38 | src/converters/main.ts::mainConverter |
| msgconvert | execFile msgconvert converting Outlook .msg to .eml | src/converters/msgconvert.ts:29 | src/converters/main.ts::mainConverter |
| Pandoc | execFile pandoc converting documents across markup and office formats | src/converters/pandoc.ts:148 | src/converters/main.ts::mainConverter |
| Poppler pdftops | execFile pdftops converting PDF to PS/EPS | src/converters/pdftops.ts:31 | src/converters/main.ts::mainConverter |
| Potrace | execFile potrace tracing bitmap to vector output | src/converters/potrace.ts:35 | src/converters/main.ts::mainConverter |
| resvg | execFile resvg rendering SVG to PNG | src/converters/resvg.ts:23 | src/converters/main.ts::mainConverter |
| libvips | execFile vips converting images | src/converters/vips.ts:124 | src/converters/main.ts::mainConverter |
| VTracer | execFile vtracer tracing raster images to SVG | src/converters/vtracer.ts:64 | src/converters/main.ts::mainConverter |
| TeX Live XeLaTeX | execFile latexmk -xelatex compiling LaTeX to PDF | src/converters/xelatex.ts:26 | src/converters/main.ts::mainConverter |
| Pandoc | exec pandoc -v on production startup (alongside 16 other CLI version probes in printVersions.ts:31-203) | src/helpers/printVersions.ts:20 |  |
| docker-hub | pulls oven/bun:1.4.5-slim and debian:testing-slim base images at build time | Dockerfile:1 |  |
| npm | bun install --frozen-lockfile downloads npm packages at build time | Dockerfile:4 |  |
| Debian APT repositories | apt-get install downloads converter system packages at build time | Dockerfile:17 |  |
| PyPI | pipx install markitdown[all] and Brotli upgrade at build time | Dockerfile:59 |  |
| github | curl downloads VTracer 0.6.4 release tarball from GitHub Releases at build time | Dockerfile:75 |  |
| GitHub Container Registry | pushes per-arch digests and merged multi-arch manifest to ghcr.io | .github/workflows/docker-publish.yml:104 |  |
| docker-hub | pushes merged multi-arch image manifest and README description to Docker Hub | .github/workflows/docker-publish.yml:167 |  |
| autofix.ci | commits lint/format fixes on pull requests | .github/workflows/autofix.yml:30 |  |

## 12. Stores

| store | kind | declared_in | node_type | writes | reads |
| --- | --- | --- | --- | --- | --- |
| database/users | SQLite table | src/db/db.ts:11, src/db/types.ts:19 | entità | src/pages/user.tsx::user | src/pages/user.tsx::user, src/pages/root.tsx::root |
| database/jobs | SQLite table | src/db/db.ts:24, src/db/types.ts:9 | entità | src/pages/root.tsx::root, src/pages/convert.tsx::convert, src/pages/deleteJob.tsx::deleteJob, src/index.tsx::clearJobs | src/pages/root.tsx::root, src/pages/upload.tsx::upload, src/pages/convert.tsx::convert, src/pages/results.tsx::results, src/pages/download.tsx::download, src/pages/history.tsx::history, src/pages/deleteJob.tsx::deleteJob, src/pages/deleteFile.tsx::deleteFile, src/index.tsx::clearJobs |
| database/file_names | SQLite table | src/db/db.ts:16, src/db/types.ts:1 | entità | src/converters/main.ts::handleConvert | src/pages/results.tsx::results, src/pages/history.tsx::history |
| cookies/auth | HTTP-only signed JWT cookie in browser | src/services/user.ts:26, src/services/user.ts:30 | entità | src/pages/user.tsx::user, src/pages/root.tsx::root, src/services/user.ts::userService | src/services/user.ts::userService, src/pages/user.tsx::user, src/pages/root.tsx::root, src/pages/convert.tsx::convert |
| cookies/jobId | HTTP-only cookie tracking current upload job id | src/services/user.ts:27, src/pages/root.tsx:124 | entità | src/pages/root.tsx::root | src/pages/upload.tsx::upload, src/pages/convert.tsx::convert, src/pages/deleteFile.tsx::deleteFile |
| cookies/job_id | cookie name read/removed by results routes (mismatched with jobId) | src/pages/results.tsx:157, src/pages/results.tsx:208 | entità | src/pages/results.tsx::results | src/pages/results.tsx::results |
| files/data/mydb.sqlite | SQLite database file at DB_PATH or ./data/mydb.sqlite | src/db/db.ts:53 | filesystem | src/db/db.ts::initializeDatabase | src/db/db.ts::initializeDatabase |
| files/data/uploads | directory ./data/uploads/<userId>/<jobId>/ holding uploaded input files | src/index.tsx:26 | filesystem | src/pages/upload.tsx::upload, src/pages/deleteFile.tsx::deleteFile, src/pages/deleteJob.tsx::deleteJob, src/index.tsx::clearJobs | src/converters/main.ts::handleConvert, src/converters/vcf.ts::convert |
| files/data/output | directory ./data/output/<userId>/<jobId>/ holding converted files and .tar archives | src/index.tsx:27 | filesystem | src/pages/convert.tsx::convert, src/converters/vcf.ts::convert, src/converters/dasel.ts::convert, src/pages/download.tsx::download, src/pages/deleteJob.tsx::deleteJob, src/index.tsx::clearJobs | src/converters/main.ts::handleConvert, src/pages/download.tsx::download |
| files/public | static assets folder served by @elysiajs/static including generated JS bundles and CSS | src/index.tsx:41, package.json:16, package.json:17 | filesystem | package.json:16, package.json:17 | src/index.tsx:40 |

## 13. Configuration

| declared_in | key | reads | value | note |
| --- | --- | --- | --- | --- |
| src/helpers/env.ts:1, compose.yaml:15 | ACCOUNT_REGISTRATION | src/pages/user.tsx:39, src/pages/user.tsx:79, src/pages/user.tsx:229, src/pages/user.tsx:286, src/pages/root.tsx:140 | no |  |
| src/helpers/env.ts:4, compose.yaml:17 | HTTP_ALLOWED | src/pages/user.tsx:329, src/pages/user.tsx:392, src/pages/root.tsx:76, src/pages/root.tsx:127 | no |  |
| src/helpers/env.ts:6, compose.yaml:18 | ALLOW_UNAUTHENTICATED | src/pages/root.tsx:25, src/pages/root.tsx:37, src/pages/user.tsx:40, src/pages/history.tsx:48, src/pages/results.tsx:187, src/pages/listConverters.tsx:17 | no |  |
| src/helpers/env.ts:9, compose.yaml:19 | AUTO_DELETE_EVERY_N_HOURS | src/index.tsx:96, src/index.tsx:123 | 24 |  |
| src/helpers/env.ts:13, compose.yaml:22 | HIDE_HISTORY | src/pages/history.tsx:22, src/pages/root.tsx:142, src/pages/user.tsx:41 | no |  |
| src/helpers/env.ts:15 | BRANDING | src/pages/root.tsx:139, src/pages/user.tsx:38, src/pages/history.tsx:47, src/pages/results.tsx:189, src/pages/listConverters.tsx:18 | ConvertX |  |
| src/helpers/env.ts:17, compose.yaml:21 | WEBROOT | src/index.tsx:36, src/services/user.ts:39, src/pages/user.tsx:34, src/pages/root.tsx:27, src/pages/upload.tsx:13, src/pages/convert.tsx:18, src/pages/results.tsx:34, src/pages/download.tsx:26, src/pages/history.tsx:23, src/pages/deleteJob.tsx:24, src/pages/deleteFile.tsx:16, src/pages/listConverters.tsx:13 |  |  |
| src/helpers/env.ts:19 | LANGUAGE | src/pages/history.tsx:180 | en |  |
| src/helpers/env.ts:21 | MAX_CONVERT_PROCESS | src/converters/main.ts:182 | 0 |  |
| src/helpers/env.ts:26, compose.yaml:24 | UNAUTHENTICATED_USER_SHARING | src/pages/root.tsx:61 | no |  |
| src/helpers/env.ts:29, compose.yaml:23, tests/preload.ts:34 | TZ | src/pages/history.tsx:181 |  |  |
| src/services/user.ts:16, mise.toml:5, compose.yaml:16, .devcontainer/devcontainer.json:51 | JWT_SECRET | src/services/user.ts:16 |  | secret; falls back to crypto.randomUUID() at startup |
| src/index.tsx:76 | PORT | src/index.tsx:76, src/index.tsx:86 | 3000 |  |
| Dockerfile:93, .devcontainer/Dockerfile:69, package.json:19 | NODE_ENV | src/index.tsx:65, src/helpers/printVersions.ts:8 |  |  |
| src/db/db.ts:53 | DB_PATH | src/db/db.ts:53 | ./data/mydb.sqlite |  |
| src/converters/ffmpeg.ts:898, compose.yaml:20 | FFMPEG_ARGS | src/converters/ffmpeg.ts:898 |  |  |
| src/converters/ffmpeg.ts:903, mise.toml:6 | FFMPEG_OUTPUT_ARGS | src/converters/ffmpeg.ts:903 |  |  |
| entrypoint.sh:4, compose.yaml:12 | PUID | entrypoint.sh:4, entrypoint.sh:10, entrypoint.sh:20, entrypoint.sh:29 |  |  |
| entrypoint.sh:4, compose.yaml:13 | PGID | entrypoint.sh:4, entrypoint.sh:20, entrypoint.sh:25 |  |  |
| entrypoint.sh:11, compose.yaml:14 | UMASK | entrypoint.sh:11, entrypoint.sh:21 |  |  |
| Dockerfile:92, .devcontainer/Dockerfile:70 | QTWEBENGINE_CHROMIUM_FLAGS |  |  | read by Calibre QtWebEngine child processes |
| tests/preload.ts:11 | CONVERTX_TEST_ROOT | tests/converters/main.test.ts:12, tests/db/db.test.ts:6, tests/pages/helpers/app.ts:8 |  |  |

## 14. Commands the project declares

| kind | unit | interface | inside | root | argv | source | grade | declared_in | has | what | runner | scope | configured_in | before | needs | in_daodan | note | shell | also_in | surface | port | port_in | whole_system |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| tests | convertx-frontend |  |  | . | bun, run, test | ci | dichiarato | .github/workflows/run-bun-test.yml:33 | run: bun run test | Runs the unit, Happy DOM client and in-process Elysia page tests in CI. | bun test | unit | bunfig.toml:1 | `[{"root": ".", "argv": ["bun", "install"], "declared_in": ".github/workflows/run-bun-test.yml:30"}]` | `{"tools": [{"name": "bun", "at": ".github/workflows/run-bun-test.yml:25"}]}` | not measured |  |  |  |  |  |  |  |
| tests | convertx-frontend |  |  | . | bun, test | project | dichiarato | package.json:28 | "test": "bun test" | Runs the 48 non-integration unit, converter-mock, database, Eden, Happy DOM client and page route tests. | bun test | unit | bunfig.toml:1 | `[{"root": ".", "argv": ["bun", "install", "--frozen-lockfile"], "declared_in": "Dockerfile:4"}]` | `{"env": [{"name": "CONVERTX_TEST_ROOT", "at": "tests/preload.ts:11"}], "tools": [{"name": "bun", "at": ".bun-version:1"}]}` | not measured | bunfig.toml:2 preloads tests/preload.ts (setting temporary DB_PATH and CONVERTX_TEST_ROOT) and ignores **/integration/** (bunfig.toml:5). |  |  |  |  |  |  |
| tests | convertx-frontend |  |  | . | docker, run, --rm, -v, ./tests:/app/tests, -v, ./src:/app/src, -v, ./package.json:/app/package.json, convertx:test, bun, test, tests/integration | ci | dichiarato | .github/workflows/docker-publish.yml:91 | bun test tests/integration | Runs the real CLI converter and production version integration tests inside the convertx:test Docker image on linux/amd64 in CI. | bun test | integration |  |  | `{"tools": [{"name": "docker", "at": ".github/workflows/docker-publish.yml:79"}]}` | not measured |  |  |  |  |  |  |  |
| tests | convertx-frontend |  |  | . | bun, run, test:integration:build, &&, bun, run, test:integration:run | project | dichiarato | package.json:29 | "test:integration": | Builds the Docker test stage image and runs the converter integration tests inside it. | bun test | integration |  |  | `{"tools": [{"name": "bun", "at": ".bun-version:1"}, {"name": "docker", "at": "package.json:30"}]}` | not measured |  | yes |  |  |  |  |  |
| tests | convertx-frontend |  |  | . | docker, run, --rm, -t, -v, ./tests:/app/tests, -v, ./src:/app/src, -v, ./package.json:/app/package.json, convertx:test, bun, test, tests/integration | project | dichiarato | package.json:31 | "test:integration:run": | Runs tests/integration (all-formats converter matrix and printVersions check) inside the convertx:test container. | bun test | integration |  | `[{"root": ".", "argv": ["docker", "build", "--target", "test", "-t", "convertx:test", "."], "declared_in": "package.json:30"}]` | `{"tools": [{"name": "docker", "at": "package.json:31"}]}` | not measured |  |  |  |  |  |  |  |
| prepares | convertx-frontend |  |  | . | bun, install | ci | dichiarato | .github/workflows/run-bun-test.yml:30 | run: bun install | Installs JavaScript and TypeScript dependencies in CI. |  |  |  |  | `{"files": [{"name": "package.json", "at": "package.json:1"}, {"name": "bun.lock", "at": "bun.lock:1"}], "tools": [{"name": "bun", "at": ".github/workflows/run-bun-test.yml:25"}]}` | not measured |  |  | .github/workflows/check-lint.yml:30, .github/workflows/autofix.yml:24 |  |  |  |  |
| prepares | convertx-frontend |  |  | . | bun, install, --frozen-lockfile | project | dichiarato | Dockerfile:4 | RUN bun install --frozen-lockfile | Installs locked dependencies from bun.lock during Docker image build. |  |  |  |  | `{"files": [{"name": "package.json", "at": "Dockerfile:3"}, {"name": "bun.lock", "at": "Dockerfile:3"}], "tools": [{"name": "bun", "at": "Dockerfile:1"}]}` | not measured |  |  |  |  |  |  |  |
| prepares | convertx-frontend |  |  | . | bun, install | project | dichiarato | .devcontainer/devcontainer.json:47 | "postCreateCommand": "bun install" | Installs project dependencies after creating the devcontainer or cloning locally. |  |  |  |  | `{"files": [{"name": "package.json", "at": "package.json:1"}], "tools": [{"name": "bun", "at": ".devcontainer/Dockerfile:48"}]}` | not measured |  |  | README.md:153 |  |  |  |  |
| prepares | convertx-frontend |  |  | . | bun, run, build:client | project | dichiarato | package.json:7 | "predev": "bun run build:client" | Pre-bundles public/script.ts, public/results.ts and public/history.ts before dev or hot server start. |  |  |  |  | `{"tools": [{"name": "bun", "at": ".bun-version:1"}]}` | not measured |  |  | package.json:10 |  |  |  |  |
| prepares | convertx-frontend |  |  | . | chmod, +x, /entrypoint.sh | project | dichiarato | Dockerfile:88 | RUN chmod +x /entrypoint.sh | Marks the container entrypoint script executable. |  |  |  |  |  | not measured |  |  |  |  |  |  |  |
| builds | convertx-frontend |  |  | . | bun, x, @tailwindcss/cli, -i, ./src/main.css, -o, ./public/generated.css | project | dichiarato | package.json:16 | "build:css": | Compiles Tailwind CSS into public/generated.css. |  |  |  |  | `{"files": [{"name": "src/main.css", "at": "package.json:16"}], "tools": [{"name": "bun", "at": ".bun-version:1"}]}` | not measured |  |  |  |  |  |  |  |
| builds | convertx-frontend |  |  | . | bun, build, public/script.ts, public/results.ts, public/history.ts, --outdir, public/, --target, browser, --minify, --format, iife | project | dichiarato | package.json:17 | "build:client": | Bundles the three TypeScript client scripts into minified browser IIFE files in public/. |  |  |  |  | `{"tools": [{"name": "bun", "at": ".bun-version:1"}]}` | not measured |  |  |  |  |  |  |  |
| builds | convertx-frontend |  |  | . | tsc | project | dichiarato | package.json:18 | "build:js": "tsc" | Compiles TypeScript sources into dist/ using tsconfig.json. |  |  | tsconfig.json:1 |  |  | not measured |  |  |  |  |  |  |  |
| builds | convertx-frontend |  |  | . | bun, run, build:css, &&, bun, run, build:client, &&, bun, run, build:js | project | dichiarato | package.json:21 | "build": | Builds CSS, browser scripts and TypeScript compilation output. |  |  |  |  | `{"tools": [{"name": "bun", "at": ".bun-version:1"}]}` | not measured |  | yes |  |  |  |  |  |
| builds | convertx-frontend |  |  | . | bun, run, build:css, &&, bun, run, build:client, &&, bun, build, --compile, --minify, --sourcemap, --bytecode, --format=esm, --define, process.env.NODE_ENV="production", src/index.tsx, --outfile, dist/convertx | project | dichiarato | package.json:19 | "build:bin": | Builds CSS, client bundles and a standalone compiled production binary dist/convertx. |  |  |  |  | `{"tools": [{"name": "bun", "at": ".bun-version:1"}]}` | not measured |  | yes |  |  |  |  |  |
| builds | convertx-frontend |  |  | . | bun, run, build:bin | project | dichiarato | Dockerfile:7 | RUN bun run build:bin | Builds the standalone production binary inside the Docker base stage. |  |  |  | `[{"root": ".", "argv": ["bun", "install", "--frozen-lockfile"], "declared_in": "Dockerfile:4"}]` | `{"tools": [{"name": "bun", "at": "Dockerfile:1"}]}` | not measured |  |  |  |  |  |  |  |
| builds | convertx-frontend |  |  | . | docker, compose, build | project | dichiarato | package.json:20 | "build:docker": "docker compose build" | Builds the ConvertX container image via Docker Compose. |  |  |  |  | `{"files": [{"name": "compose.yaml", "at": "compose.yaml:3"}, {"name": "Dockerfile", "at": "Dockerfile:1"}], "tools": [{"name": "docker", "at": "package.json:20"}]}` | not measured |  |  |  |  |  |  |  |
| builds | convertx-frontend |  |  | . | docker, build, --target, test, -t, convertx:test, . | project | dichiarato | package.json:30 | "test:integration:build": | Builds the Docker test stage image containing Bun and all 21 CLI converter binaries. |  |  |  |  | `{"files": [{"name": "Dockerfile", "at": "Dockerfile:98"}], "tools": [{"name": "docker", "at": "package.json:30"}]}` | not measured |  |  |  |  |  |  |  |
| builds | convertx-frontend |  |  | . | docker, build, . | convention | dichiarato | Dockerfile:1 | FROM oven/bun:1.4.5-slim AS base | Builds the default release Docker image of ConvertX. |  |  |  |  | `{"tools": [{"name": "docker", "at": "Dockerfile:1"}]}` | not measured |  |  |  |  |  |  |  |
| starts | convertx-frontend | Web app |  | . | run-p, build:client --watch, dev:server | project | dichiarato | package.json:8 | "dev": | Starts the client script watcher and the Elysia server with file watching in parallel. |  |  |  | `[{"root": ".", "argv": ["bun", "install", "--frozen-lockfile"], "declared_in": "Dockerfile:4"}, {"root": ".", "argv": ["bun", "run", "build:client"], "declared_in": "package.json:7"}]` | `{"tools": [{"name": "bun", "at": ".bun-version:1"}]}` | not measured |  |  |  | web | 3000 | src/index.tsx:76 |  |
| starts | convertx-frontend | Web app | package.json | . | bun, run, --watch, src/index.tsx | project | dichiarato | package.json:9 | "dev:server": | Starts the Elysia server in watch mode. |  |  |  |  | `{"tools": [{"name": "bun", "at": ".bun-version:1"}]}` | not measured |  |  |  | web | 3000 | src/index.tsx:76 |  |
| starts | convertx-frontend | Web app |  | . | run-p, build:client --watch, hot:server | project | dichiarato | package.json:11 | "hot": | Starts the client script watcher and the Elysia server with Bun hot reload in parallel. |  |  |  | `[{"root": ".", "argv": ["bun", "install", "--frozen-lockfile"], "declared_in": "Dockerfile:4"}, {"root": ".", "argv": ["bun", "run", "build:client"], "declared_in": "package.json:10"}]` | `{"tools": [{"name": "bun", "at": ".bun-version:1"}]}` | not measured |  |  |  | web | 3000 | src/index.tsx:76 |  |
| starts | convertx-frontend | Web app | package.json | . | bun, run, --hot, src/index.tsx | project | dichiarato | package.json:12 | "hot:server": | Starts the Elysia server in Bun hot-reload mode. |  |  |  |  | `{"tools": [{"name": "bun", "at": ".bun-version:1"}]}` | not measured |  |  |  | web | 3000 | src/index.tsx:76 |  |
| starts | convertx-frontend | Web app |  | . | bun, run, src/index.tsx | project | dichiarato | package.json:63 | "start": "bun run src/index.tsx" | Starts the Elysia server directly with Bun. |  |  |  |  | `{"tools": [{"name": "bun", "at": ".bun-version:1"}]}` | not measured |  |  |  | web | 3000 | src/index.tsx:76 |  |
| starts | convertx-frontend | Web app |  | . | bun, run, dev | project | dichiarato | .devcontainer/Dockerfile:72 | CMD ["bun", "run", "dev"] | Starts the development server and client watcher inside the devcontainer or locally. |  |  |  |  | `{"tools": [{"name": "bun", "at": ".devcontainer/Dockerfile:48"}]}` | not measured |  |  | README.md:154 | web | 3000 | .devcontainer/Dockerfile:71 |  |
| starts | convertx-frontend | Web app |  | . | /entrypoint.sh, /app/convertx | project | dichiarato | Dockerfile:94 | ENTRYPOINT [ "/entrypoint.sh" ] | Starts the compiled ConvertX binary inside the release container after configuring UID/GID and umask. |  |  |  |  | `{"env": [{"name": "PUID", "at": "entrypoint.sh:4"}, {"name": "PGID", "at": "entrypoint.sh:4"}, {"name": "UMASK", "at": "entrypoint.sh:11"}]}` | not measured |  |  |  | web | 3000 | Dockerfile:90 |  |
| starts |  | Web app |  | . | docker, compose, up | convention | dichiarato | compose.yaml:3 | services: | Builds and starts the whole ConvertX system (server, embedded SQLite volume and all 21 CLI converter binaries) via Docker Compose. |  |  |  |  | `{"tools": [{"name": "docker", "at": "compose.yaml:3"}]}` | not measured |  |  |  | web | 3000 | compose.yaml:26 | yes |

## 15. Commands proposed where the project declares none

| kind | unit | interface | root | argv | source | grade | what | why | surface | port | port_in | before | needs | rests_on | in_daodan |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| debug | convertx-frontend | Web app | . | bun, --inspect, src/index.tsx | proposal | proposto | Starts the ConvertX server with Bun's built-in inspector attached. | No debug configuration is declared in the repository; bun --inspect is Bun's documented WebKit Inspector flag applied to the server entry point. | web | 3000 | src/index.tsx:76 | `[{"root": ".", "argv": ["bun", "install", "--frozen-lockfile"], "declared_in": "Dockerfile:4"}, {"root": ".", "argv": ["bun", "run", "build:client"], "declared_in": "package.json:7"}]` | `{"tools": [{"name": "bun", "at": ".bun-version:1"}]}` | src/index.tsx:76, package.json:63, .bun-version:1 | not measured |

## 16. Environment variables and credentials

| name | what | secret | units | used_for | read_in | required | feature | default_in | set_in |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| JWT_SECRET | Secret key used by @elysiajs/jwt to sign and verify the auth session cookie; falls back to randomUUID(). | yes | convertx-frontend | starts, debug | src/services/user.ts:16 | no | persistent auth sessions across server restarts | src/services/user.ts:16 | `[{"where": "script", "at": "mise.toml:5", "how": "literal"}, {"where": "compose", "at": "compose.yaml:16", "how": "literal"}, {"where": "dockerfile", "at": ".devcontainer/devcontainer.json:51", "how": "literal"}, {"where": "docs", "at": "README.md:73", "how": "literal"}]` |
| PORT | TCP port the Elysia HTTP server listens on (default 3000). | no | convertx-frontend | starts, debug | src/index.tsx:76, src/index.tsx:86 | no |  | src/index.tsx:76 |  |
| NODE_ENV | Switches on-the-fly dev Tailwind CSS route (non-production) and startup CLI tool version logging (production). | no | convertx-frontend | starts, builds, tests | src/index.tsx:65, src/helpers/printVersions.ts:8 | no |  |  | `[{"where": "dockerfile", "at": "Dockerfile:93", "how": "literal"}, {"where": "dockerfile", "at": ".devcontainer/Dockerfile:69", "how": "literal"}, {"where": "script", "at": "package.json:19", "how": "literal"}, {"where": "script", "at": "tests/integration/printVersions.test.ts:18", "how": "literal"}]` |
| DB_PATH | Filesystem path to the SQLite database file (default ./data/mydb.sqlite). | no | convertx-frontend | starts, tests, debug | src/db/db.ts:53 | no |  | src/db/db.ts:53 | `[{"where": "script", "at": "tests/preload.ts:10", "how": "reference"}]` |
| ACCOUNT_REGISTRATION | Enables GET/POST /register after initial setup (default false). | no | convertx-frontend | starts | src/helpers/env.ts:2 | no | allowing additional users to register after the first account | src/helpers/env.ts:2 | `[{"where": "compose", "at": "compose.yaml:15", "how": "literal"}]` |
| HTTP_ALLOWED | Disables the Secure flag on auth and jobId cookies when set to true (default false). | no | convertx-frontend | starts | src/helpers/env.ts:4 | no | sending session cookies over plain HTTP | src/helpers/env.ts:4 | `[{"where": "compose", "at": "compose.yaml:17", "how": "literal"}]` |
| ALLOW_UNAUTHENTICATED | Issues an automatic anonymous JWT session on GET / instead of redirecting to /login (default false). | no | convertx-frontend | starts | src/helpers/env.ts:7 | no | anonymous file conversion without login | src/helpers/env.ts:7 | `[{"where": "compose", "at": "compose.yaml:18", "how": "literal"}]` |
| AUTO_DELETE_EVERY_N_HOURS | Interval and retention age in hours for clearJobs cleanup; 0 disables it (default 24). | no | convertx-frontend | starts | src/helpers/env.ts:9 | no | automatic deletion of expired conversion jobs and files | src/helpers/env.ts:11 | `[{"where": "compose", "at": "compose.yaml:19", "how": "literal"}]` |
| HIDE_HISTORY | Hides the History tab and redirects /history to / when set to true (default false). | no | convertx-frontend | starts | src/helpers/env.ts:13 | no | hiding the History link and /history route | src/helpers/env.ts:13 |  |
| BRANDING | Custom brand title shown in the navigation bar (default ConvertX, max 26 characters). | no | convertx-frontend | starts | src/helpers/env.ts:15 | no |  | src/helpers/env.ts:15 |  |
| WEBROOT | Base URL prefix applied to all Elysia routes, redirects and client script calls (default empty). | no | convertx-frontend | starts | src/helpers/env.ts:17 | no | hosting under a URL subpath prefix | src/helpers/env.ts:17 |  |
| LANGUAGE | BCP 47 locale tag used to format timestamps on the History page (default en). | no | convertx-frontend | starts | src/helpers/env.ts:19 | no |  | src/helpers/env.ts:19 |  |
| MAX_CONVERT_PROCESS | Maximum number of files converted in parallel per job; 0 means unlimited (default 0). | no | convertx-frontend | starts | src/helpers/env.ts:22 | no | capping concurrent conversion subprocesses | src/helpers/env.ts:24 |  |
| UNAUTHENTICATED_USER_SHARING | Assigns user id 0 to all anonymous users when ALLOW_UNAUTHENTICATED is true (default false). | no | convertx-frontend | starts | src/helpers/env.ts:27 | no | shared history across all unauthenticated sessions | src/helpers/env.ts:27 |  |
| TZ | IANA timezone name used by Date.prototype.toLocaleTimeString on /history. | no | convertx-frontend | starts, tests | src/helpers/env.ts:29 | no | custom timezone for History timestamps | src/helpers/env.ts:29 | `[{"where": "compose", "at": "compose.yaml:23", "how": "literal"}, {"where": "script", "at": "tests/preload.ts:34", "how": "literal"}]` |
| FFMPEG_ARGS | Whitespace-split flags prepended before -i when spawning ffmpeg. | no | convertx-frontend | starts, tests | src/converters/ffmpeg.ts:898 | no | extra FFmpeg input flags (e.g. hardware acceleration) | src/converters/ffmpeg.ts:902 |  |
| FFMPEG_OUTPUT_ARGS | Whitespace-split flags inserted after -i <input> when spawning ffmpeg. | no | convertx-frontend | starts, tests | src/converters/ffmpeg.ts:903 | no | extra FFmpeg output flags (e.g. preset or thread count) | src/converters/ffmpeg.ts:907 | `[{"where": "script", "at": "mise.toml:6", "how": "literal"}]` |
| PUID | Numeric UID for entrypoint.sh to own /app/data and drop privileges via gosu (default 0/root). | no |  | starts | entrypoint.sh:4, entrypoint.sh:10 | no | running the container app as a non-root user ID | entrypoint.sh:10 | `[{"where": "compose", "at": "compose.yaml:12", "how": "literal"}]` |
| PGID | Numeric GID used by entrypoint.sh when PUID is set (defaults to PUID). | no |  | starts | entrypoint.sh:4, entrypoint.sh:20 | no | running the container app as a custom group ID | entrypoint.sh:20 | `[{"where": "compose", "at": "compose.yaml:13", "how": "literal"}]` |
| UMASK | Umask applied by entrypoint.sh before execing the server (defaults to 002 when PUID is set). | no |  | starts | entrypoint.sh:11, entrypoint.sh:21 | no | custom file creation mask in the container | entrypoint.sh:21 | `[{"where": "compose", "at": "compose.yaml:14", "how": "literal"}]` |
| QTWEBENGINE_CHROMIUM_FLAGS | Passes --no-sandbox to Chromium inside Calibre ebook-convert. | no |  | starts | Dockerfile:92 | no | Calibre QtWebEngine conversions inside containers | Dockerfile:92 | `[{"where": "dockerfile", "at": "Dockerfile:92", "how": "literal"}, {"where": "dockerfile", "at": ".devcontainer/Dockerfile:70", "how": "literal"}]` |
| CONVERTX_TEST_ROOT | Temporary test workspace path set by tests/preload.ts to guard tests against touching ./data. | no | convertx-frontend | tests | tests/db/db.test.ts:6, tests/converters/main.test.ts:12, tests/pages/helpers/app.ts:8 | yes |  | tests/preload.ts:11 | `[{"where": "script", "at": "tests/preload.ts:11", "how": "reference"}]` |
| DOCKERHUB_USERNAME | Docker Hub account name used when publishing images and updating repository description. | no |  | release | .github/workflows/docker-publish.yml:169, .github/workflows/dockerhub-description.yml:25 | yes |  | .github/workflows/docker-publish.yml:14 | `[{"where": "ci", "at": ".github/workflows/docker-publish.yml:14", "how": "literal"}, {"where": "ci", "at": ".github/workflows/dockerhub-description.yml:7", "how": "literal"}]` |
| DOCKERHUB_TOKEN | Docker Hub access token secret for publishing multi-arch images and README description. | yes |  | release | .github/workflows/docker-publish.yml:170, .github/workflows/dockerhub-description.yml:26 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/docker-publish.yml:170", "how": "secret"}, {"where": "ci", "at": ".github/workflows/dockerhub-description.yml:26", "how": "secret"}]` |
| GITHUB_TOKEN | GitHub Actions token used to push images and delete tags on ghcr.io. | yes |  | release | .github/workflows/docker-publish.yml:75, .github/workflows/docker-publish.yml:164, .github/workflows/remove-docker-tag.yml:21 | yes |  |  | `[{"where": "ci", "at": ".github/workflows/docker-publish.yml:75", "how": "secret"}, {"where": "ci", "at": ".github/workflows/docker-publish.yml:164", "how": "secret"}, {"where": "ci", "at": ".github/workflows/remove-docker-tag.yml:21", "how": "secret"}]` |

## 17. Logins

| unit | interface | method | has | what | at | checked_at | account | needed_for |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| convertx-frontend | Web app | form | "/login" | Email and password form login issuing an HTTP-only JWT auth cookie; on a fresh instance anyone creates the first account at /setup (POST /register), or ALLOW_UNAUTHENTICATED=true bypasses login with an anonymous session. | src/pages/user.tsx:361 | src/pages/user.tsx:370 | `{"from": "registration", "env": [], "at": "src/pages/user.tsx:284", "documented_in": "README.md:87"}` | File upload and format discovery, Staged file removal, File conversion, Conversion progress polling, Converted file and archive download, Conversion history viewing, Supported converters listing, Job deletion, Account profile update, Sign-out |
| convertx-frontend | Web app | form | "/login" | Unit page tests walk through first-run setup and insert isolated test accounts directly into the temporary SQLite database. | src/pages/user.tsx:361 | src/pages/user.tsx:370 | `{"from": "fixture", "env": [], "at": "tests/pages/helpers/app.ts:121"}` | tests of convertx-frontend |

## 18. Gaps

### Of the system map

| what | why |
| --- | --- |
| Top-level documentation, screenshots and linter/formatter/editor configs (README.md, CHANGELOG.md, LICENSE, SECURITY.md, images/, biome.json, eslint.config.ts, knip.json, postcss.config.js, prettier.config.js, tsconfig.json, tsconfig.eslint.json, mise.toml, .bun-version, .vscode/, .gitignore) | Documentation, binary screenshots and development/build tooling configuration owned by the root ConvertX node rather than runtime components. |
| Dead redirect target /results in src/pages/download.tsx:26, src/pages/download.tsx:54 and src/pages/deleteJob.tsx:24 | When a requested job is missing or not owned by the user, those handlers redirect to ${WEBROOT}/results, which is not a registered route (only /results/:jobId and /history exist). |
| Cookie name mismatch between jobId (src/pages/root.tsx:124) and job_id (src/pages/results.tsx:157,208) | GET / sets the cookie named jobId, whereas GET /results/:jobId and POST /progress/:jobId attempt to clear a cookie named job_id. |
| Deleting a job row does not cascade-delete its file_names rows (src/db/db.ts:22, src/pages/deleteJob.tsx:38, src/index.tsx:117) | file_names declares FOREIGN KEY (job_id) REFERENCES jobs(id) without ON DELETE CASCADE and PRAGMA foreign_keys is not enabled; DELETE FROM jobs leaves orphaned file_names rows. |
| Unauthenticated POST /conversions route (src/pages/chooseConverter.tsx:6) | Unlike upload, convert, results, history, download and delete routes, POST /conversions omits { auth: true } and is publicly reachable. |

### Of the graph

| what | class |
| --- | --- |
| Every route can be mounted under a runtime WEBROOT prefix (src/index.tsx:36) propagated to client scripts via <meta name='webroot'> (src/components/base.tsx:16) | prefix_elsewhere |
| public/script.js, public/results.js, public/history.js and public/generated.css are gitignored build artifacts generated by bun run build:client and bun run build:css (package.json:16-17); src/pages/root.tsx:267 loads relative 'script.js' without WEBROOT prefix | generated_asset |
| POST /logoff (src/pages/user.tsx:408), GET /converters (src/pages/listConverters.tsx:10) and GET /healthcheck (src/pages/healthcheck.tsx:6) have no UI callers in the repository (only tests call them; Header links to GET /logoff) | no_caller_in_repository |
| src/pages/download.tsx:26, src/pages/download.tsx:54 and src/pages/deleteJob.tsx:24 redirect to ${WEBROOT}/results, which is not a registered route | dead_redirect |
| src/pages/results.tsx:157 and src/pages/results.tsx:208 read and remove cookie job_id while src/pages/root.tsx:124 sets cookie jobId | cookie_name_mismatch |
| POST /conversions (src/pages/chooseConverter.tsx:7) omits auth: true and is publicly accessible without a session | note |
| Converters are dispatched dynamically by string key via properties[converterName]?.converter in src/converters/main.ts:246 and 21 of 22 spawn external OS binaries via child_process.execFile | dynamic_dispatch |
| src/eden.ts composes a second Elysia instance solely to export type App for @elysiajs/eden client inference (public/script.ts:29, public/results.ts:11, public/history.ts:15); the runtime server in src/index.tsx registers the same route plugins plus staticPlugin and dev /generated.css | type_only_bridge |
| src/pages/user.tsx:50, src/pages/user.tsx:117 and src/pages/user.tsx:250 omit the form action attribute, posting back to their own page URLs (/login, /account, /register) | indirect_call |
| src/helpers/printVersions.ts runs 17 child_process.exec version probes asynchronously on production startup (plus readFile on /etc/os-release); only pandoc is listed individually in external_calls while the remaining 16 are referenced in externals.used_by | not_enumerated |
| 48 non-integration test files under tests/ are summarized by harness in entry_points.test rather than enumerating each individual test file | not_enumerated |
| Running the full conversion pipeline and tests/integration requires the 21 external CLI converter binaries installed in Dockerfile (Debian APT, pipx markitdown, VTracer tarball) | needs_live_service |
| mise.toml:5, compose.yaml:16 and .devcontainer/devcontainer.json:51 contain literal example JWT_SECRET values (not copied) | secret_in_source |

### Of the commands

| unit | what | why | class |
| --- | --- | --- | --- |
| convertx-frontend | Web app has no real-browser end-to-end UI test suite | tests/client/*.test.ts run client scripts in Happy DOM with mocked fetch/XHR and tests/pages/*.test.ts invoke Elysia app.handle in-process | no_ui_tests |
| convertx-frontend | format, format:eslint, format:prettier, lint, lint:tsc, lint:knip, lint:eslint, lint:prettier, lint:xss, test:integration:update (package.json:13-32) and CI release/maintenance workflows (check-lint.yml, autofix.yml, docker-publish.yml merge/push, dockerhub-description.yml, remove-docker-tag.yml, conventional-label.yml) | Linting, formatting, snapshot updating, PR labeling and image publishing commands are outside the five command kinds | other_kind |
| convertx-frontend | Literal example JWT_SECRET value at mise.toml:5 | Hard-coded JWT_SECRET literal in local mise configuration; value was not copied | secret_in_source |
| convertx-frontend | Literal example JWT_SECRET value at compose.yaml:16 | Hard-coded JWT_SECRET literal in development compose configuration; value was not copied | secret_in_source |
| convertx-frontend | Literal example JWT_SECRET value at .devcontainer/devcontainer.json:51 | Hard-coded JWT_SECRET literal in devcontainer containerEnv; value was not copied | secret_in_source |
| convertx-frontend | Literal test fixture passwords in tests/pages/helpers/app.ts:121, tests/pages/user.test.ts and tests/services/user.test.ts | In-memory/temp-SQLite test helpers and tests define literal test passwords; values were not read or copied | secret_in_source |
| convertx-frontend | Local .env file variables | Bun loads a local .env automatically at startup (noted in tests/preload.ts:13), but no .env or .env.example file is tracked in the repository | not_established |
