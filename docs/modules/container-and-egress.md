# Cross-cutting module · Container isolation, egress firewall & secret protection

> **Role:** Enforces Daodan's inviolable safety rule: analyzed project code runs only inside an isolated container behind a default-deny egress proxy, never on the host.  
> **Guide:** [How Daodan Works](../how-daodan-works.md#container-isolation-firewall-and-post-pipeline-use) · **Module index:** [`docs/modules/README.md`](README.md) · **Standalone proxy spec:** [`docs/specs/egress-proxy.md`](../specs/egress-proxy.md)

## Responsibility

Provide one shared, auditable execution boundary (`container.run_in_container`) for every pipeline step that runs project code (Steps 4, 5, 6, and 7): a disposable copy without host mounts, pinned toolchain and dependency preparation, a default-deny outbound proxy with interactive user approval, CI pod services, and secret masking across container outputs and LLM prompts.

## Source modules & data catalogs

| File | Role | Status |
|---|---|---|
| [`daodan/core/egress_proxy.py`](../specs/egress-proxy.md) | Zero-dependency, zero-regex HTTP/HTTPS outbound firewall proxy (`EgressPolicy`, `EgressProxy`, `is_public_ip`, `is_apt_archive_path`, `DAODAN_ASK` hold protocol) | Standalone module (zero imports from `daodan.core`, zero default whitelist) |
| [`daodan/core/container.py`](../../daodan/core/container.py) | Container lifecycle (`run_in_container`, `copy_perimeter`, `start_proxy`, `start_pod`, `start_services`, `dotenv_values`, `masker`), Windows Kiri WSL 2 engine (`KIRI_VERSION = "0.3.0"`), Linux/macOS Docker/Podman driver | In `daodan/core/` |
| [`daodan/secrets/`](../../daodan/secrets/README.md) | The single standalone module for secret and environment file classification (`secret-files.json`, Linguist `Dotenv` via `daodan.formats`, `ENV_PATTERNS` = `.env`, `.env.*`, `*.env`, `classify`, `is_forbidden`, `is_env_file`, `is_env_example`, `is_secret_for_model`, `filter_env_paths`, `find_env_shell`, local entropy for suspect names, optional `content_scanner` hook for Secretlint). Used by both `daodan.core` and `daodan.ui` | Standalone module (zero imports from `daodan.core`) |
| [`daodan/core/container_runner.py`](../../daodan/core/container_runner.py) | Shared command launcher for Step 4 (`find_modules`) and Step 5 (`find_entry_points`) model sources | In `daodan/core/` |
| [`daodan/core/preparation.py`](../../daodan/core/preparation.py), `node_preparation.py`, `docker_build.py` | Toolchain install in a run's setup (`mise`, `preparation.toolchains`), package-manager restores (Node's without lifecycle scripts, which `preparation.rebuild` runs after, behind the proxy), Node restore volumes shared within one analysis (`node_preparation`), and a Dockerfile's build stage reproduced in the preparation by BuildKit's rules (`docker_build.run`, `keep_root`) | In `daodan/core/` |
| [`daodan/core/egress.py`](../../daodan/core/egress.py), `network_guard.py` | Loads canonical registries (`package-managers.json`) into `egress_proxy.EgressPolicy`, persists per-project `network_answers` in `.daodan`, manages session answers (`egress-session.json`), preflight checks (`egress.preflight`), and GUI-only approval flow; `network_guard.is_non_public_ip` says whether a requested address is in the user's own network | In `daodan/core/` |
| [`daodan/core/secret_mask.py`](../../daodan/core/secret_mask.py) | Runs Secretlint (`14.0.1`) over every text/prompt leaving the machine or sent to an LLM (`app.py`, `mcp_server.py`) | In `daodan/core/` |
| [`daodan/data/package-managers.json`](../../daodan/data/package-managers.json) | Canonical package-registry allowlist (and language toolchain download hosts) | Data catalog |

## Guarantees

1. Never executes or falls back to the host:
   - A container that runs project code is made with `create`, filled with `cp` and started with `start`: no host path is mounted (`-v` names only the run's volumes) and nothing is run in it with `exec`. The other engine verbs Daodan uses (`version`, `info`, `pull`, `load`, `inspect`, `logs`, `kill`, `commit`, `rm`, `network`, `volume`, `run` for its own port probe `reached`, and on Podman `healthcheck run` for a service's health check) manage its own containers, images, networks and volumes.
   - On Windows, Daodan always uses its own pinned Kiri (`0.3.0`) inside an isolated WSL 2 distribution and dedicated network namespace (bridged via `pasta`), never the user's Docker/Podman/Kiri.
   - On Linux/macOS, project execution requires an engine with isolated internal bridges. Docker Engine 28 or later implements this mode. An engine without it produces a `gateway_open` gap before project commands run.
   - Without an available engine (or when `DAODAN_CONTAINER=off`), `container.Gap` is returned immediately with cause and remedy, never a host fallback.
2. Copies only the perimeter into the disposable container (into its two volumes when the run has a preparation), with zero host mounts (`copy_perimeter`):
   - Copies only perimeter files and Git-tracked files (dot-directories included, out-of-tree symlinks dropped as `link_outside`, forbidden files dropped as `file_withheld`, except a plain environment file Git tracks) via `tar` over `cp -`.
   - The analyzed repository on disk is never mounted or modified; outputs come back via `cp <container>:<path> -` into Daodan's store.
   - Preparation passes two named volumes (`/work` and `/daodan/state`) to execution. A run with `keep_root` (a Dockerfile's build stage, `docker_build.run`) also commits the preparation's container as the image `daodan-prepared-<12 hex>`, on the run registry before it exists and removed by name as the volumes are. The run registry retains any failed resource removals for the next sweep. Artifact transfers have their own deadline and byte budget.
   - The engine starts each phase with an explicit capability profile, memory/swap/PID/time limits (the defaults are the parameters of `container.run_once`; swap is set equal to memory, so none is added), and no inherited host environment variables. Ordinary phases set `no-new-privileges`. The rootless BuildKit worker keeps the capabilities required by its user namespace.
3. Routes all outbound traffic through a default-deny egress firewall (`egress.py` + [`egress_proxy.py`](../specs/egress-proxy.md)):
   - Every container phase (preparation, lifecycle scripts, execution, and CI service pod) sits on an internal network whose sole exit is `egress_proxy`. Images are outside it: the engine pulls them on its own network, a service's by digest before any project code runs (`pin`), BuildKit's before a build (`BUILDKIT_IMAGE`).
   - **Allowed without asking:** canonical registries from `daodan/data/package-managers.json` and hosts previously approved (`always`) by the current user in the project's `.daodan` file (`network_answers`).
   - **Blacklisted (`block`):** refused with `403 Forbidden` and no DNS resolution, never asked, and reported as a `host_denied` gap: at once under MCP and CLI; in the App, as soon as the refusal that `Asked` copies in reaches the proxy.
   - **Any other host** (including project-declared hosts, `git+` URLs, or tool downloads):
     - In the App (`DAODAN_ANSWERS=app`), the proxy holds the `CONNECT` request, before any TLS (`DAODAN_ASK`), while the request appears in the App's Requests drawer (with the address when the host is a literal IP, and a local-network warning), without counting wait time against the command timeout. The user gives one of the four answers of `egress.REPLIES`: `always` (this project), `once` (this analysis), `no` (this analysis), or `block` (this project).
     - Under MCP or CLI, the proxy refuses immediately (`approval_required` gap). Agents can never self-approve network access.
     - Imported project files open separately from the active checkout. Their saved approvals need local confirmation before use.
   - For full proxy forwarding rules (port 443 public-IP-only anti-DNS-rebinding, strict `apt` path allowlist, container wire protocol), see [`docs/specs/egress-proxy.md`](../specs/egress-proxy.md).
4. Runs CI services in a shared pod network (`start_pod`, `start_services`): service containers declared by CI (e.g. Postgres, Redis) and the test/app container join a shared pod network namespace (`--network container:<pod>`) on the internal network, so tests reach services on `localhost` or service name while external traffic stays behind the proxy.
5. Masks secrets across container outputs and LLM prompts (`dotenv_values`, `masker`, `secret_mask.py`):
   - Git-tracked environment files (`daodan.secrets.is_env_file`: `.env`, `.env.*`, `*.env`) are copied into the container (matching CI checkouts). Their values are replaced by placeholders before the commands of a `run_commands` run (`named`); any other run reads the files as the checkout holds them.
   - Daodan reads these files only inside a `--network none` container of its own. Their values are masked as `[<file>:<name>]` across logs, JSON outputs, and gap messages. Any artifact (such as an index) still containing raw secret bytes is discarded (`output_withheld`) rather than patched.
   - Example files (`daodan.secrets.is_env_example`: `.env.example`, `.env.local.sample`, `template.env`, `TEMPLATE.config.env`) stay unmasked unless a value also appears in a real environment file.
   - A service gets a value in place of its `${NAME}` only in the run that starts it (`filled`), never on record.
   - A value shorter than 4 characters is masked only as a whole word, and a boolean word or a number of up to 5 digits is never masked (`UNMASKED`). The gap `mask_partial` names those variables.
   - Every text or prompt sent to an LLM passes through Secretlint (`secret_mask.py`).
6. Appends one row per phase to `container-runs.jsonl` (`container.phase`): `{phase, engine, image, command, network, limits, volumes, flags, started_at, outputs, log, exit_code, outcome, duration_seconds}`, with `copy` (what `copy_perimeter` returned, its `sha256` included) on the prepare and execute rows. Services, CI steps and image builds have rows of their own (`phase`: `service`, `ci_step`, `image_build`).
7. Says what the network could not do as gaps: `approval_required`, `host_denied`, and `proxy_connections_full` when the proxy closed connections beyond its limit (`egress_proxy.MAX_CONNECTIONS`).
