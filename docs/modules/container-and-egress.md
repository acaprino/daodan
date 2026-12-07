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
| [`daodan/core/container_runner.py`](../../daodan/core/container_runner.py) | Shared command launcher for Step 4 (`find_modules`) and Step 5 (`find_entry_points`) model sources | In `daodan/core/` |
| [`daodan/core/preparation.py`](../../daodan/core/preparation.py), `node_preparation.py`, `docker_build.py` | Per-analysis toolchain install (`mise`), package-manager restores with lifecycle scripts disabled, shared Node volume reuse, and BuildKit Dockerfile build-stage reproduction (`keep_root`) | In `daodan/core/` |
| [`daodan/core/egress.py`](../../daodan/core/egress.py), `network_guard.py` | Loads canonical registries (`package-managers.json`) into `egress_proxy.EgressPolicy`, persists per-project `network_answers` in `.daodan`, manages session answers (`egress-session.json`), preflight checks (`egress.preflight`), and GUI-only approval flow | In `daodan/core/` |
| [`daodan/core/secret_mask.py`](../../daodan/core/secret_mask.py) | Runs Secretlint (`14.0.1`) over every text/prompt leaving the machine or sent to an LLM (`app.py`, `mcp_server.py`) | In `daodan/core/` |
| [`daodan/data/package-managers.json`](../../daodan/data/package-managers.json) | Canonical package-registry allowlist (and language toolchain download hosts) | Data catalog |

## Guarantees

1. Never executes or falls back to the host:
   - Project code is started only with `create`, `cp` and `start`, never with a host path mounted (`run -v`) or an `exec` on one; the other engine verbs Daodan uses (`pull`, `inspect`, `logs`, `kill`, `commit`, `rm`, `network`, `volume`, `version`) manage its own containers, images and volumes.
   - On Windows, Daodan always uses its own pinned Kiri (`0.3.0`) inside an isolated WSL 2 distribution and dedicated network namespace (bridged via `pasta`), never the user's Docker/Podman/Kiri.
   - On Linux/macOS, Daodan uses the user's `docker` (falling back to `podman`) as found.
   - Without an available engine (or when `DAODAN_CONTAINER=off`), `container.Gap` is returned immediately with cause and remedy, never a host fallback.
2. Copies only the perimeter into disposable volumes, with zero host mounts (`copy_perimeter`):
   - Copies only perimeter files and Git-tracked files (dot-directories included, out-of-tree symlinks dropped as `link_outside`, forbidden files dropped as `file_withheld`, except a plain, Git-tracked `.env`) via `tar` over `cp -`.
   - The analyzed repository on disk is never mounted or modified; outputs come back via `cp <container>:<path> -` into Daodan's store.
   - Preparation passes only two named volumes (`/work` and `/daodan/state`) to execution, then removes them by recorded name (`daodan-(work|state)-<12 hex>`) and leaves no image layers behind; a run that must keep its root filesystem (`keep_root`: Dockerfile stages, the app and its tests) also commits a `daodan-prepared-<12 hex>` image, recorded and removed by name.
   - Runs with `--security-opt no-new-privileges` (except the BuildKit sidecar, `BUILDKIT_FLAGS`), explicit limits (by default 600 s, 1800 s for the preparation, 2 GiB of memory with no extra swap, 1024 PIDs), and zero inherited host environment variables.
3. Routes all outbound traffic through a default-deny egress firewall (`egress.py` + [`egress_proxy.py`](../specs/egress-proxy.md)):
   - Every container phase (preparation, lifecycle scripts, execution, and CI service pod) sits on an internal network whose sole exit is `egress_proxy`. Three exceptions: service images are pulled by the engine on its own network before any project code runs; the phase that reads `.env` values runs with `--network none`; on an engine older than Docker 28.0 or Kiri 0.3.0 (Podman, for example) the host's listeners stay reachable through the gateway, and the run says so with the gap `gateway_open`.
   - **Allowed without asking:** canonical registries from `daodan/data/package-managers.json` and hosts previously approved (`always`) by the current user in the project's `.daodan` file (`network_answers`).
   - **Blacklisted (`block`):** refused with `403 Forbidden` and no DNS resolution, with a notification only: at once under MCP and CLI, as soon as the App's refusal reaches the proxy in the App.
   - **Any other host** (including project-declared hosts, `git+` URLs, or tool downloads):
     - In the App (`DAODAN_ANSWERS=app`), the proxy holds the `CONNECT` request, before any TLS (`DAODAN_ASK`), while the request appears in the App's Requests drawer (with the address when the host is a literal IP, and a local-network warning), without counting wait time against the command timeout. The user chooses *Always for this project*, *Once for this analysis*, *No*, or *Block always*.
     - Under MCP or CLI, the proxy refuses immediately (`approval_required` gap): agents can never self-approve network access.
     - On a `.daodan` file received from another author, saved network answers are not applied automatically until the current user confirms them in the App.
   - For full proxy forwarding rules (port 443 public-IP-only anti-DNS-rebinding, strict `apt` path allowlist, container wire protocol), see [`docs/specs/egress-proxy.md`](../specs/egress-proxy.md).
4. Runs CI services in a shared pod network (`start_pod`, `start_services`): service containers declared by CI (e.g. Postgres, Redis) and the test/app container join a shared pod network namespace (`--network container:<pod>`) on the internal network, so tests reach services on `localhost` or service name while external traffic stays behind the proxy.
5. Masks secrets across container outputs and LLM prompts (`dotenv_values`, `masker`, `secret_mask.py`):
   - Git-tracked `.env` files are copied into the container (matching CI checkouts), read only inside a `--network none` Daodan container, and masked as `[<file>:<name>]` across logs, JSON outputs, and gap messages; any artifact (such as an index) still containing raw secret bytes is discarded (`output_withheld`) rather than patched. Example files (`.env.example`, `.env.sample`, `.env.template`, `.env.dist`) stay unmasked unless a value also appears in a real `.env`. A value shorter than 4 characters is masked only as a whole word (gap `mask_partial`); boolean words and numbers of up to 5 digits are never masked.
   - Every text or prompt sent to an LLM passes through Secretlint (`secret_mask.py`).
6. Appends one row per container phase to `container-runs.jsonl`: `{phase, engine, image, command, network, limits, volumes, flags, started_at, outputs, log, exit_code, outcome, duration_seconds}`, with `copy` (the perimeter and its `sha256`) on the prepare and execute rows.
7. Says what the network could not do as gaps: `approval_required`, `host_denied`, and `proxy_connections_full` when the proxy closed connections beyond its limit (`MAX_CONNECTIONS = 256`).
