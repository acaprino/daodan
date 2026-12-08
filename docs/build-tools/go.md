# Go

Toolchain e build system integrato di Go (`go.mod` / `go.work`): in Daodan è coperto **end-to-end**, dal modello pacchetti (`go list`) all'indicizzazione SCIP (incluso cgo e stage Dockerfile), fino a test strumentati via AST e avvio processi.

## Scheda rapida

| Campo | Valore |
| --- | --- |
| **Livello di supporto** | **5/5 — End-to-end completo** |
| **Capacità** | Lettura ✅ · Modello container ✅ · Comandi box ⚠️ (`FOUND` starts) · Restore ✅ · Indice S6 ✅ (Go + cgo) · Runtime/Test S7 ✅ |
| **Sito ufficiale** | [go.dev](https://go.dev/) |
| **Versione fissata** | Go `1.27.3`, `scip-go` `v0.2.9`, `dynamic-record-go@1` (minimi superiori o pin esatti installati via `mise`) |
| **File trigger** | `go.mod`, `go.work` (filtrato da Step 3 `build-tools.json`: `"golang": ["go"]`) |

## Dove entra nella pipeline (e perché)

| Passo | Dove gira | Perché Daodan lo usa | Cosa produce |
| --- | --- | --- | --- |
| **3 · `recognize_stack`** | Host (`stack-analyser`) | Riconosce `golang` e abilita la sorgente pre-mappa `go` | Instradamento Step 4 |
| **4 · `find_modules`** | Host (`build_units`) + Container (`go`) | Risolve workspace, moduli annidati, pacchetti, file ignorati, cgo, `replace`, `GOPROXY` e pacchetti `main` | `units` (`go-module`), `workspace`, `toolchains`, `starts` (`go run`) |
| **6 · `link_calls`** | Container (`indexers/go.py`, `clang.py`) | Indicizza Go con `scip-go` (anche su max 8 combinazioni GOOS/GOARCH/tags e stage Dockerfile) e i file C di cgo con Bear + `scip-clang` | `scip-go-*.scip`, `scip-clang` per cgo |
| **7 · `run_and_observe`** | Container (`dynamic/go.py`, `runner.py`) | Strumenta i sorgenti con `go_record.go` ed esegue `go test -vet=off ./...`; avvia i `main` con `go run` | `calls.tsv` → archi runtime (`dynamic-record-go`), avvii live |

## Comandi eseguiti da Daodan

- **Step 4 — Pre-mappa** (`GOFLAGS=-mod=readonly GOTOOLCHAIN=local CGO_ENABLED=1`, + `GOWORK=off` per modalità standalone):
  ```sh
  go env -json GOPROXY
  go work edit -json
  go mod edit -json
  go list -m -json
  go list -e -json ./...      # fase prepare
  ```
- **Restore / Prepare** (per ogni `go.mod`, anche annidato):
  ```sh
  go mod download
  ```
- **Step 6 — Indicizzazione Go e cgo** (`GOPROXY=off GOTOOLCHAIN=local`):
  ```sh
  scip-go --output=$OUT/index-<n>.scip ./...
  bear --force-wrapper --output <out> -- env CGO_ENABLED=1 GOPROXY=off GOTOOLCHAIN=local go build -work <packages...>
  ```
- **Step 7 — Test osservati e avvio** (`GOPROXY=off`):
  ```sh
  daodan-go-record /work $OUT/table.json <roots...> && go test -vet=off ./...
  go run .    # oppure: go run ./<dir>
  ```

## File nel codice di Daodan

- [`daodan/core/build_units.py`](../../daodan/core/build_units.py) (`_go_mod`, `_go_work`) e [`daodan/core/premap/go.py`](../../daodan/core/premap/go.py): lettura statica e modello container `go`.
- [`daodan/core/preparation.py`](../../daodan/core/preparation.py) e [`daodan/core/container_runner.py`](../../daodan/core/container_runner.py): `NEEDS["go"]`, `RESTORES["go"]`, `MINIMUMS["go"]`, `TOOLS["go"]`.
- [`daodan/core/indexers/go.py`](../../daodan/core/indexers/go.py) e [`indexers/clang_run.py`](../../daodan/core/indexers/clang_run.py): indicizzatore `scip-go` (con fallback Dockerfile) e build cgo sotto Bear.
- [`daodan/core/dynamic/go.py`](../../daodan/core/dynamic/go.py), [`go_record.go`](../../daodan/core/dynamic/go_record.go), [`dynamic/runner.py`](../../daodan/core/dynamic/runner.py): strumentazione AST e runner `family="go"`.

## Limiti, sicurezza e gap noti

1. **Sola lettura e zero download silenziosi**: `-mod=readonly`, `GOTOOLCHAIN=local` e `GOTELEMETRY=off` impediscono riscritture di `go.mod` o download automatici; i minimi già soddisfatti da `1.27.3` usano il Go incluso senza `mise`.
2. **cgo e chiamate Go↔C**: `scip-go` non indicizza direttamente `import "C"` (cgo viene indicizzato lato C da `scip-clang`) e gli archi Go↔C restano `not-joined`.
3. **Limiti `go_record.go`**: non registra chiamate a stdlib/moduli esterni, `defer`, goroutine, `init`, callback C, file con `//line` o `import "C"`.
4. **Rete**: host canonici `proxy.golang.org`, `sum.golang.org`, `go.dev`, `dl.google.com`; download di toolchain via `mise` o moduli su GitHub richiedono approvazione egress.

## Test e prove su Modal

- Test: [`tests/test_codebase_map_indexers_go.py`](../../tests/test_codebase_map_indexers_go.py), [`tests/test_codebase_map_dynamic_go.py`](../../tests/test_codebase_map_dynamic_go.py), [`tests/test_real_compiled_build_tools.py`](../../tests/test_real_compiled_build_tools.py).
- Prova reale ([REPORT.md §2](../../benchmarks/tool-coverage/REPORT.md#2-compilazione)): `google/uuid` — 4/4 comandi pre-mappa passati e `go test -vet=off ./...` verde con il Go incluso.
