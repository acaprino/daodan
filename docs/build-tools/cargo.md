# Cargo (Rust)

Build tool e package manager ufficiale di Rust (`Cargo.toml` / `Cargo.lock`): in Daodan è coperto **end-to-end**, dal modello workspace (`cargo metadata`) all'indicizzazione semantica (`rust-analyzer scip`), fino a test osservati sotto Callgrind e avvio binari.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **5/5 — End-to-end completo** |
| **Capacità** | Lettura ✅ · Modello container ✅ · Comandi box ⚠️ (`FOUND` starts/builds) · Restore ✅ · Indice S6 ✅ · Runtime/Test S7 ✅ |
| **Sito ufficiale** | [doc.rust-lang.org/cargo](https://doc.rust-lang.org/cargo/) · [rust-lang.org](https://www.rust-lang.org/) |
| **Versione fissata** | Rust/Cargo `1.99.1`, `rust-analyzer` `2026-11-09`, Valgrind `3.22.0` (toolchain pin da `rust-toolchain*` via `mise`) |
| **File trigger** | `Cargo.toml`, `Cargo.lock`, `rust-toolchain`, `rust-toolchain.toml` (filtrato da Step 3 `build-tools.json`: `"cargo": ["cargo"]`) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **3 · `recognize_stack`** | Host (`stack-analyser`) | Riconosce `cargo`/`rust` e abilita la sorgente pre-mappa `cargo` | Instradamento Step 4 |
| **4 · `find_modules`** | Host (`build_units`) + Container (`cargo`) | Estrae crate, workspace, target, feature, edition, build script, grafo dipendenze, registry, `builds` e `starts` binari | `units` (`cargo-crate`), `workspace`, `package_graphs`, `toolchains`, `builds`, `starts` |
| **6 · `link_calls`** | Container (`indexers/rust.py`) | Scarica i crate, esegue `cargo check` (build script e proc-macro) e indicizza tutte le chiamate con `rust-analyzer scip` | `index.scip` + `.cfg.json` + archi semantici |
| **7 · `run_and_observe`** | Container (`dynamic/rust.py`, `runner.py`) | Esegue `cargo test` sotto Callgrind per osservare chiamate reali; compila e avvia i binari `cargo run --bin` (anche Tauri) | Archi runtime (`dynamic-callgrind-rust`), avvii live |

## Comandi eseguiti da Daodan

- **Step 4 — Pre-mappa** (`CARGO_TERM_COLOR=never RUSTUP_TOOLCHAIN=1.99.1 RUSTUP_AUTO_INSTALL=0`):
  ```sh
  cargo metadata --format-version 1 --locked      # fase prepare (se fallisce: fallback --no-deps + model_partial)
  cargo metadata --format-version 1 --no-deps     # fase execute
  ```
- **Restore / Prepare**:
  ```sh
  if [ -f Cargo.lock ]; then cargo fetch --locked; else cargo fetch; fi
  ```
- **Step 6 — Indicizzazione SCIP** (`CARGO_NET_OFFLINE=true`, `RUSTC_WRAPPER=/daodan/state/in/rust-analyzer`, `RA_RUSTC_WRAPPER=1`):
  ```sh
  cargo check --quiet --workspace --message-format=json --all-features --keep-going --all-targets
  rust-analyzer scip . --output $OUT/index-<n>.scip --config-path $OUT/config.json
  ```
- **Step 7 — Test osservati e avvio** (`CARGO_NET_OFFLINE=true`, `CARGO_TARGET_X86_64_UNKNOWN_LINUX_GNU_RUNNER="valgrind -q --tool=callgrind ..."`):
  ```sh
  cargo test --workspace --no-fail-fast
  cargo build && cargo run --bin <name>
  ```

## File nel codice di Daodan

- [`daodan/core/build_units.py`](../../daodan/core/build_units.py) (`_cargo`) e [`daodan/core/premap/cargo.py`](../../daodan/core/premap/cargo.py): lettura statica di `Cargo.toml` e modello `cargo metadata`.
- [`daodan/core/preparation.py`](../../daodan/core/preparation.py) e [`daodan/core/container_runner.py`](../../daodan/core/container_runner.py): `NEEDS["rust"]`, `RESTORES["cargo"]`, `TOOLS["cargo"]`.
- [`daodan/core/indexers/rust.py`](../../daodan/core/indexers/rust.py): indicizzatore `scip-rust` (`cargo check` + `rust-analyzer scip`).
- [`daodan/core/dynamic/rust.py`](../../daodan/core/dynamic/rust.py), [`callgrind.py`](../../daodan/core/dynamic/callgrind.py), [`dynamic/runner.py`](../../daodan/core/dynamic/runner.py): osservatore test Callgrind e runner app (`family="cargo"`).

## Limiti, sicurezza e gap noti

1. **Build script e proc-macro solo nel container**: Step 4 (`cargo metadata`) non esegue `build.rs` ed emette gap `not_executed`; Step 6 li esegue offline nel container (8 GB RAM).
2. **Lockfile assente o non aggiornato**: `--locked` non riscrive `Cargo.lock` e ripiega su `--no-deps` (`model_partial`, senza `package_graphs`).
3. **Limiti Callgrind**: non osserva doctest, chiamate inlined, closure chiamate dalla stdlib o dentro argomenti di macro (`assert_eq!(f(x), y)`); su gVisor KVM Valgrind va in `SEGV_ACCERR` (richiede il Kiri di Daodan, runc, o una VM Sandbox di Modal).
4. **Rete**: registry canonici `index.crates.io`, `static.crates.io`, `static.rust-lang.org`, `sh.rustup.rs`; dipendenze git/private richiedono approvazione egress.

## Test e prove su Modal

- Test: [`tests/test_cargo_resolution.py`](../../tests/test_cargo_resolution.py), [`tests/test_codebase_map_indexers_rust.py`](../../tests/test_codebase_map_indexers_rust.py), [`tests/test_codebase_map_dynamic_rust.py`](../../tests/test_codebase_map_dynamic_rust.py), [`tests/test_real_compiled_build_tools.py`](../../tests/test_real_compiled_build_tools.py).
- Prova reale ([REPORT.md §2](../../benchmarks/tool-coverage/REPORT.md#2-compilazione)): `BurntSushi/byteorder` — recupero con `cargo metadata --no-deps` senza lockfile e **802/802 test** passati nell'osservatore Rust.
