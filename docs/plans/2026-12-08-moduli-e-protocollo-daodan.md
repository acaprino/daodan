# Definizione dei Moduli, Protocollo `.daodan` e Risanamento del Corpus (238 casi) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Stabilire una definizione unica e verificabile di modulo, non-modulo e tipo di modulo in Daodan, formalizzare un protocollo normativo di generazione e verifica (`.daodan`, JSON di riferimento, prompt e logica di pipeline) e risolvere tutti i difetti P0–P3 riscontrati nei 238 `.daodan` di esempio.

**Architecture:** Un solo modulo Python canonico (`daodan/core/module_taxonomy.py`) e una sola specifica normativa (`docs/specs/2026-12-08-moduli-e-protocollo-daodan.md`) definiscono confini dei moduli, tassonomia ortogonale (`category`, `kind`, `surfaces`, `runnable`), tipi di arco normalizzati e regole di verifica a 4 livelli (L1–L4). Tutti i produttori e consumatori — `boxes/runnable.py`, `boxes/commands.py`, `visual.py`, `project_rows.py`, `app_view.py`, `plugins/codebase-map/`, `tests/references/project_files.py`, `real_references.py`, `verify_corpus.py` — importano le stesse costanti e regole, eliminando duplicazioni e contraddizioni; infine i 238 casi in `examples/` vengono risanati e rigenerati deterministicamente senza eseguire codice dei progetti analizzati.

**Tech Stack:** Python 3.12+ (stdlib `sqlite3`, `json`, `re`, `posixpath`, `urllib`), SQLite 3.38+ (`STRICT` tables, `project_schema.sql`), `pytest`, GitHub Actions (`.github/verify.json`), Modal (`tests/modal_pytest.py`), GitHub REST/GraphQL API (sola lettura per L4).

**Spec:** [audit_daodan_examples.md](file:///C:/Users/alfio/.gemini/antigravity/brain/9fecbbd2-ec99-487e-a77e-56a13f0f1725/audit_daodan_examples.md) (baseline di evidenza sui 238 casi) e `docs/specs/2026-12-08-moduli-e-protocollo-daodan.md` (creata nel Task 1 come contratto normativo definitivo, collegato da `docs/specs/architettura.md`).

## Global Constraints

Copied verbatim from `AGENTS.md` and `docs/specs/architettura.md`:

- **Regola invalicabile (`AGENTS.md`):** Il codice del progetto analizzato gira solo nel container di Daodan, mai sull'host: build, build script, macro, generatori, plugin, configurazioni che sono codice, installazioni con script e test. Non ha eccezioni, nemmeno temporanee.
- **Nothing is compiled on this machine (`AGENTS.md`):** Never compile, build, lint or run a test that needs a build on this machine. Everything is compiled, linted and tested by GitHub Actions (push to `develop`, `gh run watch`, `gh run view --log-failed`) or on Modal (`modal run tests/modal_pytest.py --args "<test> -q"`). Write the code and the tests, do not run builds/compilers locally, and verify via CI / Modal.
- **Minimalismo e niente overfitting (`AGENTS.md`):** Usa il modello più piccolo che rappresenta il requisito; un caso visto su un solo progetto non riceve codice, tabelle o passi propri.
- **Verify su develop minimo (`AGENTS.md`):** Un controllo nuovo entra in `.github/verify.json` solo se è veloce ed economico su Linux (test Python puri in `tests/references/` e `tests/test_module_taxonomy.py`). I test che chiedono strumenti reali o container restano su Modal.
- **Markdown documentation (`AGENTS.md`):** Do not add, run, or require automated checks of the repository's Markdown documentation, including its formatting, links, contents, and consistency with code. Review documentation changes by reading them.
- **Formato `.daodan` (`docs/specs/architettura.md`):** Fino al primo rilascio `user_version = 1` resta unica versione; nessuna migrazione, `project_schema.sql` è l'unico DDL. Tutti i 24 `node_model.SPECIES` restano chiusi; i nodi di tecnologia nel grafo sono solo `framework` e `tool` sotto `group:technologies`, mai `library` né `service`.
- **Git (`AGENTS.md`):** Solo due rami (`main`, `develop`); lavoro su `develop` o ramo breve da `develop` poi eliminato; nessuna modifica manuale di versione o tag.

## Review Focus

Cinque classi di input / modalità di fallimento implicite nella specifica che più facilmente rompono Daodan o i `.daodan`, ciascuna bloccata da un test dedicato nel task proprietario:

1. **Stessa cartella con manifest dello stesso ecosistema vs ecosistemi diversi** (`jhipster-sample`: `package.json` + `angular.json` a `.` devono fondersi in una sola unità; `bookstack`: `composer.json` + `package.json` a `.` restano due unità con chiave distinta `(root, ecosystem)` senza collisioni) → test `test_same_root_module_identity_and_merging` (Task 1, Task 4).
2. **Nomi di modulo duplicati in cartelle diverse referenziati per nome nudo** (`codex-monitor` `.` vs `src-tauri`, `polar` `server` vs `clients`): un `module_edge`, `used_by` o `commands.json` che nomina un modulo ambiguo deve fallire il check anziché produrre archi errati o self-loop → test `test_ambiguous_duplicate_module_name_is_rejected_not_miswired` (Task 4, Task 5).
3. **Percorsi con spazi e simboli annidati** (`MonitorControl/View Controllers/Preferences/MainPrefsViewController.swift:12`, `pkg/Foo.cs::Outer.Inner.Method`): il parser dei luoghi deve conservarli come nodi `file` e prove valide senza scartarli silenziosamente → test `test_place_parser_handles_spaces_and_nested_symbols` (Task 4, Task 5).
4. **Troncamento GraphQL sui blob > 512 KB in L4** (`subtitleedit/src/ui/Features/Main/MainViewModel.cs` 1,58 MB, `bakerydemo/bakerydemo/base/fixtures/bakerydemo.json` 592 KB): il verificatore L4 deve rilevare `len(text.encode()) < byteSize` e ricorrere al fetch raw del commit esatto, evitando falsi positivi di righe fuori file → test `test_l4_verifier_falls_back_to_raw_on_truncated_graphql_blob` (Task 5).
5. **App multipiattaforma e libreria con script CLI accessorio** (`bsky.app` con `surfaces=["android", "ios", "web"]`; `@blueprintjs/core` `category="module"`, `kind="library"`, `runnable=False` pur dichiarando script binari ausiliari): devono attraversare `module_taxonomy` → `runnable` v9 → `project_files` → `project_rows.to_envelope()` → `app_view.view()` senza perdere campi o forzare un tipo falso → test `test_multi_surface_and_library_with_aux_cli_round_trip` (Task 2, Task 3).

---

## File Structure

| File | Azione | Responsabilità unica |
| --- | --- | --- |
| `daodan/core/module_taxonomy.py` | Create | Unica fonte di verità Python per `CATEGORIES`, `MODULE_KINDS`, `SUPPORT_KINDS`, `RUNNABLE_KINDS`, `MODULE_EDGE_KINDS`, `unit_key()`, validazione e normalizzazione classificazione moduli |
| `docs/specs/2026-12-08-moduli-e-protocollo-daodan.md` | Create | Specifica normativa e protocollo operativo unico: definizione modulo/non-modulo/tipi, regole di confine, protocollo di generazione (JSON → `.daodan`), verifica L1–L4, linee guida per prompt/box/agenti |
| `docs/specs/architettura.md` | Modify | Allinea «La mappa», «Proprietà», «Le tecnologie come nodi», «Come si sa che cosa lanciare» e «File di progetto» al protocollo normativo |
| `docs/modules/04-module-discovery.md`, `docs/modules/README.md` | Modify | Collega `module_taxonomy.py` e documenta distinzione unità di build vs modulo prodotto vs unità di supporto |
| `daodan/core/boxes/runnable.py` | Modify | Aggiorna box `runnable` a v9 sullo schema ortogonale (`category`, `kind`, `surfaces`, `runnable`, `description`) importato da `module_taxonomy.py` e prompt allineato al protocollo |
| `daodan/core/boxes/commands.py`, `daodan/core/boxes/README.md` | Modify | Allinea disambiguazione unità (`unit_key`), prompt e documentazione alla nuova tassonomia |
| `plugins/codebase-map/skills/map/references/modules.md`, `plugins/codebase-map/roles/system-mapper.md` | Modify | Allinea regole di moduli, flussi, radice di sistema e nomi al protocollo unico |
| `daodan/core/visual.py`, `daodan/core/project_rows.py`, `daodan/core/app_view.py` | Modify | Propaga `module_category`, `module_kind`, `surfaces`, `runnable` in `daodan/visual@1`; rende i flussi di sistema nei `.daodan` navigabili in `app_view.flow()` |
| `daodan/data/registry-additions.json`, `daodan/data/service-registry.json` | Modify | Corregge `category` dei registri/servizi ospitati (`docker-hub`, `crates-io`, `nuget`, `renovate`, `buildkite`, `depot`, ecc.) da `tool` a `service` |
| `tests/references/reference.py`, `tests/references/real_references.py` | Modify | Supporto spazi nei `PLACE`, controlli su `category`/`kind`/`surfaces`/`runnable`, `MODULE_EDGE_KINDS`, zero righe vuote, coerenza cross-file `system`↔`graph`↔`commands` |
| `tests/references/project_files.py` | Modify | Fix di tutti gli 8 difetti P0 (chiavi univoche, file radice `.` assegnati, rotte statiche, spazi nei path, `system_map.key`, titolo, alias tecnologie, `step_transitions`, supporto sorgente alberi GitHub read-only) |
| `tests/references/verify_corpus.py` | Create | Verificatore ufficiale read-only a 4 livelli (L1 SQLite, L2 coerenza/app_view, L3 completezza/manifest, L4 veridicità GitHub GraphQL + raw >512 KB) |
| `tests/test_module_taxonomy.py`, `tests/test_box_runnable.py`, `tests/test_codebase_map_project_rows.py`, `tests/references/test_*.py`, `.github/verify.json` | Create / Modify | Suite TDD mirata (fast tests in `verify.json`, test core su Modal) |
| `benchmarks/box-context/selection.py` | Modify | Aggiorna confronto tipi contro la nuova tassonomia per misura `runnable` v9 |
| `examples/<case>/{graph,commands,system,expected}.json`, `examples/<case>/<case>.daodan`, `docs/real-cases/*.md` | Modify | Risanamento completo in 4 lane e rigenerazione deterministica di tutti i 238 progetti |

---

### Task 1: Specifica normativa, protocollo unico e `daodan/core/module_taxonomy.py`

**Files:**
- Create: `daodan/core/module_taxonomy.py`
- Create: `docs/specs/2026-12-08-moduli-e-protocollo-daodan.md`
- Modify: `docs/specs/architettura.md` (sezioni «La mappa», «Proprietà», «Come si sa che cosa lanciare», «File di progetto»)
- Modify: `docs/modules/04-module-discovery.md`, `docs/modules/README.md`
- Create: `tests/test_module_taxonomy.py`
- Modify: `.github/verify.json` (aggiungere `tests/test_module_taxonomy.py` al job `linux`)

**Interfaces:**
- Consumes: `daodan.core.registry_build.SURFACES`
- Produces:
  - `CATEGORIES: tuple[str, ...] = ("module", "support")`
  - `MODULE_KINDS: tuple[str, ...] = ("app", "service", "worker", "cli", "library", "plugin")`
  - `SUPPORT_KINDS: tuple[str, ...] = ("workspace", "config", "tooling", "test", "benchmark", "example", "docs")`
  - `RUNNABLE_KINDS: frozenset[str] = frozenset({"app", "service", "worker", "cli"})`
  - `MODULE_EDGE_KINDS: tuple[str, ...] = ("dependency", "dev-dependency", "build-dependency", "workspace-member", "project-reference", "http", "rpc", "ipc", "message", "database", "shared-storage", "assets", "codegen", "embeds", "launches", "tests", "config", "docs")`
  - `validate_module_classification(record: dict) -> list[str]`
  - `expected_runnable(category: str, kind: str) -> bool`
  - `unit_key(name: str | None, root: str, tool: str | None, *, all_units: Sequence[dict]) -> str`
  - `same_ecosystem(tool_a: str | None, tool_b: str | None) -> bool`

- [ ] **Step 1: Write the failing test in `tests/test_module_taxonomy.py`**

```python
from daodan.core import module_taxonomy as mt

def test_valid_and_invalid_classifications():
    assert mt.validate_module_classification({"category": "module", "kind": "app", "surfaces": ["android", "ios", "web"], "runnable": True}) == []
    assert mt.validate_module_classification({"category": "module", "kind": "library", "surfaces": [], "runnable": False}) == []
    assert mt.validate_module_classification({"category": "support", "kind": "workspace", "surfaces": [], "runnable": False}) == []
    assert mt.validate_module_classification({"category": "module", "kind": "engine", "surfaces": [], "runnable": True})  # engine removed
    assert mt.validate_module_classification({"category": "module", "kind": "app", "surfaces": [], "runnable": True})  # app requires >=1 surface
    assert mt.validate_module_classification({"category": "support", "kind": "docs", "surfaces": ["web"], "runnable": False})  # support has no surfaces
    assert mt.validate_module_classification({"category": "support", "kind": "workspace", "surfaces": [], "runnable": True})  # support never runnable

def test_same_root_module_identity_and_merging():
    # Review Focus #1: same-ecosystem dual manifest vs multi-ecosystem same root
    assert mt.same_ecosystem("npm", "angular") is True
    assert mt.same_ecosystem("composer", "npm") is False
    units = [
        {"name": "bookstack", "root": ".", "tool": "composer"},
        {"name": None, "root": ".", "tool": "npm"},
        {"name": "codex-monitor", "root": ".", "tool": "npm"},
        {"name": "codex-monitor", "root": "src-tauri", "tool": "cargo"},
    ]
    assert mt.unit_key("codex-monitor", ".", "npm", all_units=units) == "codex-monitor@."
    assert mt.unit_key("codex-monitor", "src-tauri", "cargo", all_units=units) == "codex-monitor@src-tauri"
    assert mt.unit_key(None, ".", "npm", all_units=units) == ".@npm"
```

- [ ] **Step 2: Implement `daodan/core/module_taxonomy.py`**

Definire le costanti chiuse (`CATEGORIES`, `MODULE_KINDS`, `SUPPORT_KINDS`, `RUNNABLE_KINDS`, `MODULE_EDGE_KINDS`), il mapping ecosistemi (`_ECOSYSTEM_FAMILY` coerente con `daodan/core/build_units.py:_family`), `expected_runnable(category, kind)`, `validate_module_classification(record)` e `unit_key(name, root, tool, *, all_units)` in modo che:
- un `name` univoco nel progetto restituisca `name`;
- nomi duplicati in cartelle diverse restituiscano `f"{name}@{root}"`;
- più unità nella stessa cartella con ecosistemi diversi includano `@<tool>` se necessario a garantire univocità globale.
Nessuna dipendenza esterna (solo stdlib + `registry_build.SURFACES`).

- [ ] **Step 3: Write the normative spec & protocol `docs/specs/2026-12-08-moduli-e-protocollo-daodan.md` and update `architettura.md` / `docs/modules/`**

Sezioni obbligatorie del documento normativo:
1. **Che cosa È e NON È una build unit / modulo** (manifest obbligatorio, eccezione esplicita Dockerfile standalone, regola fusione manifest stesso ecosistema vs `(root, ecosystem)`, elenco esplicito non-moduli: cartelle sciolte, intermedie Gradle vuote, vendored, template/fixture, sottocartelle CMake/Meson senza artefatto).
2. **Tassonomia ortogonale (`category`, `kind`, `surfaces`, `runnable`)** con tabella decisionale per tutti i 10 casi di confine verificati sul corpus (siti `docs` puri vs con API/flussi prodotto, `workspace` orchestratore vs radice con codice, libreria con CLI accessoria vs CLI primaria, bundle frontend statico, plugin prodotto vs lint interno, repo-esempio vs `examples/`, app multi-superficie, `engine` confluito in `service`/`worker`).
3. **Tipi di arco normalizzati tra moduli (`MODULE_EDGE_KINDS`)** e regole per nodi esterni (`service-registry.json` `category` e `species`).
4. **Protocollo di generazione** (JSON sorgenti → `.daodan` → pagine `docs/real-cases/`, invarianti di mappatura 1:1 con `visual.py` e `project_rows.py`, zero drop silenziosi).
5. **Protocollo di verifica a 4 livelli (L1–L4)** e gate di accettazione.
6. **Guida per prompt, black box e agenti** (regola «un solo padrone del vocabolario»: ogni prompt legge `module_taxonomy.py`, mai elenchi duplicati).

Aggiornare i rimandi in `docs/specs/architettura.md`, `docs/modules/04-module-discovery.md` e `docs/modules/README.md`. Aggiungere `tests/test_module_taxonomy.py` a `.github/verify.json`.

- [ ] **Step 4: Commit and verify via CI**

```bash
git add daodan/core/module_taxonomy.py docs/specs/2026-12-08-moduli-e-protocollo-daodan.md docs/specs/architettura.md docs/modules/04-module-discovery.md docs/modules/README.md tests/test_module_taxonomy.py .github/verify.json
git commit -m "spec(modules): canonical module taxonomy, non-module boundary, and .daodan protocol"
git push origin develop
gh run watch
```
Expected: Verify `linux` job PASS including `tests/test_module_taxonomy.py`.

---

### Task 2: Allineare black box (`runnable` v9, `commands`), prompt e ruoli plugin al protocollo

**Files:**
- Modify: `daodan/core/boxes/runnable.py`
- Modify: `daodan/core/boxes/commands.py`
- Modify: `daodan/core/boxes/README.md`
- Modify: `plugins/codebase-map/skills/map/references/modules.md`
- Modify: `plugins/codebase-map/roles/system-mapper.md`
- Modify: `benchmarks/box-context/selection.py`
- Modify: `tests/test_box_runnable.py`

**Interfaces:**
- Consumes: `daodan.core.module_taxonomy.{CATEGORIES, MODULE_KINDS, SUPPORT_KINDS, RUNNABLE_KINDS, validate_module_classification}`
- Produces:
  - `runnable.VERSION = 9`
  - `runnable.OUTPUT` schema per modulo: `{"unit": str, "category": "module"|"support"|null, "kind": str|null, "surfaces": list[str], "runnable": bool, "description": str|null}`
  - `runnable.SAID = ("category", "kind", "surfaces", "runnable", "description")`
  - `runnable.check(given, output, project=None) -> tuple[dict, list[dict]]` (mantiene la regola «il codice non decide al posto del modello», ma segnala come gap `box_module_inconsistent` eventuali contraddizioni di schema come `support` + `runnable=True` o `app` con `surfaces=[]` senza inventare valori)

- [ ] **Step 1: Write failing tests in `tests/test_box_runnable.py`**

Aggiornare `verdict()` in `tests/test_box_runnable.py` allo schema v9 e aggiungere `test_multi_surface_and_library_with_aux_cli_round_trip` (parte box, Review Focus #5):
- `bsky.app` restituisce `category="module", kind="app", surfaces=["android", "ios", "web"], runnable=True` → passa `check()` con 0 gap e resta in `runnable.units()`.
- `@blueprintjs/core` (libreria React con script binari) restituisce `category="module", kind="library", surfaces=[], runnable=False` → passa `check()` con 0 gap ed esce da `runnable.units()`.
- `workspace` con `runnable=False, surfaces=[]` → passa `check()` ed esce da `runnable.units()`.
- `kind="engine"` viene scartato dallo schema (`box_item_malformed`).

- [ ] **Step 2: Update `daodan/core/boxes/runnable.py` (v9), `commands.py`, `benchmarks/box-context/selection.py` e documentazione prompt/plugin**

- In `runnable.py`: importare `CATEGORIES`, `MODULE_KINDS`, `SUPPORT_KINDS` da `module_taxonomy.py`; rimuovere le tuple duplicate `KINDS`, `SUPPORT`, `TYPES`; aggiornare `_schema()`, `SYSTEM` (includendo le regole di confine del protocollo §2.2 senza superare il budget token di v8), `SAID` e `VERSION = 9`.
- In `commands.py`: aggiornare `SYSTEM` affinché i comandi di un `workspace` siano marcati `whole_system` o `targets` (mai come avvio proprio del workspace) e referenzino il protocollo.
- In `selection.py`: aggiornare `_types()` per confrontare `(category, kind, sorted(surfaces))` con `examples/<case>/graph.json`.
- Aggiornare `daodan/core/boxes/README.md`, `plugins/codebase-map/skills/map/references/modules.md` e `plugins/codebase-map/roles/system-mapper.md` (inclusa la regola di una sola radice interna di sistema in `system-mapper.md`).

- [ ] **Step 3: Commit and verify via Modal**

```bash
git add daodan/core/boxes/runnable.py daodan/core/boxes/commands.py daodan/core/boxes/README.md plugins/codebase-map/skills/map/references/modules.md plugins/codebase-map/roles/system-mapper.md benchmarks/box-context/selection.py tests/test_box_runnable.py
git commit -m "feat(boxes): align runnable v9, commands prompt, and plugin docs to module taxonomy"
modal run tests/modal_pytest.py --args "tests/test_box_runnable.py tests/test_boxes.py -q"
```
Expected: All tests PASS on Modal.

---

### Task 3: Propagare la classificazione dei moduli in `visual.py`, `project_rows.py` e `app_view.py`

**Files:**
- Modify: `daodan/core/visual.py` (`build_envelope`: leggere opzionalmente `runnable.recorded(manifest)` per allegare `module_category`, `module_kind`, `surfaces`, `runnable` ai nodi modulo)
- Modify: `daodan/core/project_rows.py` (`DESCRIPTIVE`, `from_envelope`, `to_envelope`: preservare `module_category`, `module_kind`, `surfaces`, `runnable` nei nodi `modulo` in andata e ritorno da `.daodan`)
- Modify: `daodan/core/app_view.py` (`_node`, `_top`, `view`: esporre `module_category`, `module_kind`, `surfaces`, `runnable` sui nodi modulo)
- Modify: `tests/test_codebase_map_project_rows.py`

**Interfaces:**
- Consumes: `daodan.core.module_taxonomy.{CATEGORIES, MODULE_KINDS, SUPPORT_KINDS}`, `daodan.core.boxes.runnable.recorded`
- Produces:
  - Campi opzionali su entità `daodan/visual@1` di specie `modulo`: `module_category`, `module_kind`, `surfaces`, `runnable` (letti sia da `attributes_json` di `.daodan` sia da `runnable-box.json` in corsa live)
  - Stessi campi preservati nei nodi restituiti da `app_view.view()`

- [ ] **Step 1: Write failing round-trip test in `tests/test_codebase_map_project_rows.py`**

Aggiungere `test_multi_surface_and_library_with_aux_cli_round_trip` (Review Focus #5):
- Creare un `.daodan` con un modulo `app` (`surfaces=["android", "ios", "web"]`, `runnable=True`), un modulo `library` (`surfaces=[]`, `runnable=False`) e un'unità `support`/`workspace` (`surfaces=[]`, `runnable=False`).
- Verificare che `project_rows.to_envelope(db)` e `app_view.view(env)` conservino esattamente `module_category`, `module_kind`, `surfaces` e `runnable` su tutti e tre i nodi senza alterare `species == "modulo"`.
- Verificare inoltre `from_envelope()` → `project_file.create()` → `to_envelope()` (round-trip completo senza perdita).

- [ ] **Step 2: Implement propagation in `visual.py`, `project_rows.py`, and `app_view.py`**

- `project_rows.py`: estendere `DESCRIPTIVE` (o copia attributi modulo) per conservare `category`/`module_category`, `kind`/`module_kind`, `surfaces`, `runnable` in `from_envelope` e ricostruirli in `to_envelope` leggendo sia i nomi nuovi (`category`, `kind`, `surfaces`, `runnable`) sia `type` legacy dove presente.
- `visual.py`: se `runnable.recorded(manifest)` ha `state == "ran"`, allegare `module_category`, `module_kind`, `surfaces`, `runnable` ai corrispondenti nodi modulo nell'envelope.
- `app_view.py`: copiare i quattro campi (quando presenti sull'entità) nel dizionario restituito da `_node()`.

- [ ] **Step 3: Commit and verify via Modal**

```bash
git add daodan/core/visual.py daodan/core/project_rows.py daodan/core/app_view.py tests/test_codebase_map_project_rows.py
git commit -m "feat(project-file): propagate module category, kind, surfaces, and runnable through .daodan and app_view"
modal run tests/modal_pytest.py --args "tests/test_codebase_map_project_rows.py tests/test_codebase_map_project_file.py tests/test_codebase_map_app.py -q"
```
Expected: All tests PASS on Modal.

---

### Task 4: Risolvere tutti gli 8 difetti P0 di `tests/references/project_files.py` e parser dei luoghi

**Files:**
- Modify: `tests/references/real_references.py` (`parse_place(place: str)` in sostituzione di `PLACE` senza spazi)
- Modify: `tests/references/project_files.py`
- Modify: `tests/references/test_project_files.py`

**Interfaces:**
- Consumes: `daodan.core.module_taxonomy.{unit_key, validate_module_classification}`, `daodan.core.system_map.key`
- Produces:
  - `real_references.parse_place(place: str) -> tuple[str, int | None, str | None] | None` (gestisce spazi nei percorsi, `:line` finale e `::Symbol` con punti; rifiuta stringhe vuote, URL `://`, wildcard `*`)
  - `project_files.rows_of(source, system, graph, commands, folders=frozenset(), *, files=frozenset(), confirmed=False, strict=False) -> list[dict]`
  - `project_files.write_from_tree(case: str, blobs: Iterable[str], committed_at: str, path: Path | None = None) -> Path` (rigenerazione deterministica da albero GitHub cached senza checkout locale e senza eseguire codice)
  - `project_files.TECH_ALIASES: dict[str, str]` (`{"github-actions": "github.actions", "tailwindcss": "tailwind", "junit4": "junit", "junit5": "junit"}`)

- [ ] **Step 1: Write failing tests in `tests/references/test_project_files.py`**

Aggiungere test dedicati per ogni bug P0 e Review Focus:
1. `test_ambiguous_duplicate_module_name_is_rejected_not_miswired` (Review Focus #2): due moduli chiamati `codex-monitor` (`.` e `src-tauri`); un `module_edge` con `from="codex-monitor", to="codex-monitor"` solleva `ValueError` in `strict=True` (niente self-loop silenzioso), mentre riferimenti qualificati (`codex-monitor@.` → `codex-monitor@src-tauri`) generano l'arco esatto tra i due moduli distinti.
2. `test_same_root_module_identity_and_merging` (Review Focus #1): due moduli a `.` di ecosistemi diversi (`composer` e `npm`) producono due nodi `modulo` distinti senza sovrascrittura.
3. `test_root_dot_module_owns_its_files_in_app_view`: in un progetto multimodulo con un modulo a `.` e un modulo a `apps/web`, i file sotto `.` fuori da `apps/web/` hanno arco `member` verso il modulo radice e `app_view.view(to_envelope(db))["unassigned"]["count"] == 0`.
4. `test_place_parser_handles_spaces_and_nested_symbols` (Review Focus #3): `MonitorControl/View Controllers/Main.swift:12` e `src/A.cs::Outer.Inner.Run` diventano nodi `file` e prove valide.
5. `test_static_routes_and_tech_aliases_and_no_framework_externals`: rotte con `static` e senza `handler` creano archi `route` verso il file/cartella statica; `github-actions` e `tailwindcss` risolvono nei nodi `technology:github.actions` e `technology:tailwind`; `system.json` con `inside`/`on` diversi per maiuscole/accenti risolve via `system_map.key()`.
6. `test_step_transitions_connects_precondition_reads_and_parallel_entries`: un flusso con `legge` iniziale di stato preesistente + passi `chiama` + `scrive` ha 0 passi isolati quando semanticamente connessi nella variante.

- [ ] **Step 2: Implement all 8 fixes in `real_references.py` and `project_files.py`**

1. Sostituire `PLACE.fullmatch` con `parse_place(text)` (split da destra su `::` per simbolo, poi `:digits` per riga, rifiutando URL/wildcard/vuoto e consentendo spazi interni nei nomi di file).
2. Indicizzare i moduli con `unit_key()` (`module:<unit_key>`), mappando `by_root[root]`, `by_unit_key[ukey]` e `by_unique_name[name]` (solo se `name_counts[name] == 1`). Su `strict=True`, ogni riferimento non risolto o ambiguo in `module_edges`, `externals.used_by`, `external_calls`, `stores`, `system.members` solleva `ValueError` anziché cadere in silenzio.
3. Assegnare al modulo `root == "."` (se unico a `.`, o per estensione/manifest quando coesistono più moduli a `.`) le directory/file di primo livello che non rientrano nella `root` di nessun sottomodulo, tramite `member` edge.
4. Per `graph["routes"]`: se manca `handler` ma esiste `static`, usare `rows.place(route["static"], folders)` come `target`; se manca `caller` ma esiste `handler`/`static`, emettere un attributo o arco dall'entrypoint senza perdere la rotta.
5. Usare `system_map.key()` per tutte le lookup di `inside`, `on`, `entries`, `effects`, `arrows` in `_system()`.
6. Risolvere `TECH_ALIASES` in `_resolve_tech()`; rifiutare in `_graph()` la creazione di nodi `external:*` quando il `catalog_id` ha categoria `framework` o `library`.
7. Migliorare `step_transitions`: mantenere la regola di causalità `ends[i] == start` e collegare i `legge` iniziali (senza `scrive` precedente sullo stesso nodo) al passo successivo che consuma quel nodo (`arrow["to"] == next_arrow["from"]`), oltre a collegare le frecce consecutive sullo stesso attore/nodo di ingresso.
8. Aggiungere `write_from_tree(case, blobs, committed_at, path=None)` che ricava `folders` da `blobs` e usa `committed_at` senza richiedere checkout git su disco.

- [ ] **Step 3: Commit and verify via CI**

```bash
git add tests/references/real_references.py tests/references/project_files.py tests/references/test_project_files.py
git commit -m "fix(references): eliminate silent drops, duplicate-module collisions, and unassigned root files in project_files"
git push origin develop
gh run watch
```
Expected: Verify `linux` job PASS (`tests/references/test_project_files.py` and all reference tests green).

---

### Task 5: Verificatore ufficiale a 4 livelli (`tests/references/verify_corpus.py`) e rafforzamento checker

**Files:**
- Modify: `tests/references/reference.py` (usare `parse_place` per spazi, controllare righe vuote su `proof.at` / `arrow.cite`, controllare singola radice interna o `title` esplicito)
- Modify: `tests/references/real_references.py` (validare `category`, `kind`, `surfaces`, `runnable` tramite `module_taxonomy.validate_module_classification`; validare `module_edges.kind in MODULE_EDGE_KINDS`; verificare assenza di `unit` ambigui in `commands.json`; verificare assenza di `framework`/`library` in `externals`; verificare che `support` non abbia comandi `starts` propri non-`whole_system`)
- Create: `tests/references/verify_corpus.py`
- Create: `tests/references/test_verify_corpus.py`
- Modify: `.github/verify.json` (aggiungere `tests/references/test_verify_corpus.py`)

**Interfaces:**
- Consumes: `module_taxonomy`, `project_file`, `project_rows`, `app_view`, `reference`, `real_references`, `project_files`, `service_registry`
- Produces:
  - `verify_corpus.check_l1_sqlite(case: str) -> list[str]` (apertura, `project_file.check`, vincoli schema/provenance/status/grade, sincronizzazione `.daodan` ↔ `project_files.rows_of`)
  - `verify_corpus.check_l2_coherence(case: str) -> list[str]` (cross-file `source`/`system`/`graph`/`commands`/`expected`, zero drop in `project_files(..., strict=True)`, `store:*` parity, `externals` parity, `species` vs `service-registry.json`, `project.name`, `app_view.view()` unassigned == 0, `app_view.flow()`)
  - `verify_corpus.check_l3_completeness(case: str, blobs: set[str], trees: set[str]) -> list[str]` (`manifest` è un blob e non `tree`, manifest reali scoperti vs gap dichiarati, tecnologie alias risolte)
  - `verify_corpus.check_l4_veracity(case: str, fetcher: BlobFetcher) -> list[str]` (verifica righe, non-vuote, `has` ±3 righe, simboli, route literals; con fallback raw automatico quando `byteSize > len(text.encode())`)
  - CLI: `python tests/references/verify_corpus.py [--cases C1,C2 | --all] [--layers 1,2,3,4] [--cache DIR] [--json OUT]`

- [ ] **Step 1: Write failing tests in `tests/references/test_verify_corpus.py`**

Includere:
- `test_l2_catches_store_mismatch_framework_external_and_duplicate_module_collision` (con fixture in `tmp_path`).
- `test_l3_catches_directory_as_manifest_and_uncovered_root_cargo_toml`.
- `test_l4_verifier_falls_back_to_raw_on_truncated_graphql_blob` (Review Focus #4: mock `BlobFetcher` che restituisce testo troncato con `byteSize=1_581_062` via GraphQL e testo completo via raw; verifica che la riga `27800` passi senza falso positivo).
- `test_place_parser_handles_spaces_and_nested_symbols` esteso ai checker `reference.py` e `real_references.py` (Review Focus #3).

- [ ] **Step 2: Implement checker upgrades and `tests/references/verify_corpus.py`**

- Aggiornare `reference.py` e `real_references.py` mantenendo una flag o fase di transizione pulita (i test sui 238 casi esistenti in `test_real_references.py` passano solo dopo il risanamento nei Task 8–10, oppure `real_references.py` espone `strict_shape(case)` durante la migrazione e diventa default al termine del Task 10: **scelta decisa**: `real_references.py` valida il nuovo schema in modo stretto solo quando il caso dichiara `"schema": "daodan/real-graph-expected/v2"` oppure tramite `verify_corpus.py`, così `develop` resta verde a ogni commit intermedio fino al cutover del Task 11!).
- Implementare `verify_corpus.py` (sola lettura, mai esegue codice del progetto analizzato, usa `gh auth token` + cache disco opzionale per L4).

- [ ] **Step 3: Commit and verify via CI**

```bash
git add tests/references/reference.py tests/references/real_references.py tests/references/verify_corpus.py tests/references/test_verify_corpus.py tests/references/test_real_references.py .github/verify.json
git commit -m "feat(references): add 4-layer corpus verifier (L1-L4) and strict taxonomy/coherence checks"
git push origin develop
gh run watch
```
Expected: Verify `linux` job PASS including `tests/references/test_verify_corpus.py`.

---

### Task 6: Risolvere la visibilità dei flussi dei `.daodan` in `app_view` (95,5% passi non abbinati)

**Files:**
- Modify: `daodan/core/project_rows.py` (`to_envelope`: propagare le relazioni dei flussi di sistema e le loro corrispondenze `member` verso i file/moduli realizzanti)
- Modify: `daodan/core/app_view.py` (`flow`, `_index_step_edges`, `_match_step_edge`: sollevare un nodo astratto/logico di `system.json` al gruppo/modulo che detiene i suoi `member`, oppure restituire la vista di sistema `system_levels` quando il flusso è di livello sistema)
- Modify: `tests/test_codebase_map_project_rows.py`
- Modify: `tests/references/test_project_files.py`

**Interfaces:**
- Consumes: `project_rows.to_envelope(db)`, `daodan.core.system_levels`
- Produces:
  - `app_view.flow(envelope, ref, groups=(), symbols_of=None, profile=None)`: per un flusso i cui estremi sono nodi di mappa di sistema collegati via `member` a file/moduli visibili (o nodi esterni visibili), solleva gli estremi al nodo visibile e abbina l'arco tramite il sito/prova, portando il tasso di match su un `.daodan` di esempio dal 3,2% a ≥90% sui passi tra nodi visibili e dando una `edge_reason` accurata solo dove un estremo è davvero astratto/fuori vista (es. `attore`).

- [ ] **Step 1: Write failing test in `tests/references/test_project_files.py`**

`test_flow_steps_match_view_edges_when_system_nodes_realize_modules_or_externals`:
- Su `SYSTEM` + `GRAPH` di test (`Orders` con `members: ["app.py::buy"]`, `Stripe` esterno, flusso `Purchase` con arco `Orders -> Stripe`), verificare che `app_view.flow(project_rows.to_envelope(db), "flow:Purchase")` risolva lo step `Orders -> Stripe` su un `edge` non-nullo (non `"estremo fuori dalla vista"`).

- [ ] **Step 2: Implement system-node lifting in `app_view.py` / `project_rows.py`**

In `app_view.py`, costruire il mapping di lifting per nodi `system` (`node:*`) che hanno un unico `owner` modulo/gruppo tra i loro `member` (e mantenere `external:*` diretto); includere in `_view_relations` gli archi dei passi di flusso dichiarati sul `.daodan` quando `edge_key` non è nascosto dal filtro `step:` (evitando la doppia esclusione attuale a `project_rows.py:532` per archi di flusso di sistema).

- [ ] **Step 3: Commit and verify via Modal & CI**

```bash
git add daodan/core/project_rows.py daodan/core/app_view.py tests/test_codebase_map_project_rows.py tests/references/test_project_files.py
git commit -m "fix(app-view): lift system-map flow steps to realizing modules and match edges in opened .daodan files"
git push origin develop
gh run watch
modal run tests/modal_pytest.py --args "tests/test_codebase_map_project_rows.py tests/test_codebase_map_app.py -q"
```
Expected: CI Verify PASS and Modal tests PASS.

---

### Task 7: Allineare `service-registry.json` per servizi/registri ospitati classificati come `tool`

**Files:**
- Modify: `daodan/data/registry-additions.json`
- Modify: `daodan/data/service-registry.json` (rigenerato tramite `registry_build.py` su Modal)
- Modify: `tests/test_codebase_map_service_registry.py`

**Interfaces:**
- Consumes: `daodan/core/registry_build.py` (`check`, `build`)
- Produces:
  - Voci ospitate usate come esterni nel corpus (`docker-hub`, `crates-io`, `nuget`, `renovate`, `buildkite`, `depot`, ecc. verificate una per una — escludendo strumenti puramente locali come `docker` CLI o `npm` CLI) portano `"category": "service"` in `registry-additions.json` e `service-registry.json`.

- [ ] **Step 1: Audit and list the exact hosted-service IDs among the 252 `tool`-categorized externals**

Estrarre i distinti `catalog_id` tra i 252 nodi esterni con `category == "tool"` (sono ~25 ID unici), separando:
- servizi/registri/SaaS ospitati (`docker-hub`, `crates-io`, `nuget`, `buildkite`, `depot`, `renovate`, `codecov`, …) → passano a `category: "service"` in `registry-additions.json`;
- strumenti locali (`docker`, `docker-compose`, `npm`, `lancedb` embedded, …) → restano `tool` nel catalogo e vengono spostati dai `graph.json["externals"]` ai `technologies` dei moduli nel Task 8.

- [ ] **Step 2: Update `registry-additions.json`, rebuild `service-registry.json` on Modal, and run registry tests**

```bash
modal run tests/modal_pytest.py --args "tests/test_codebase_map_service_registry.py -q"
```
Expected: `registry_build.check` and `test_the_built_file_is_what_its_additions_make_of_it` PASS.

- [ ] **Step 3: Commit**

```bash
git add daodan/data/registry-additions.json daodan/data/service-registry.json tests/test_codebase_map_service_registry.py
git commit -m "fix(registry): categorize hosted registries and SaaS CI services as service instead of tool"
```

---

### Task 8: Risanamento `examples/*/graph.json` e `commands.json` (4 lane da ~60 casi)

**Files:**
- Modify: `examples/<case>/graph.json` (238 casi)
- Modify: `examples/<case>/commands.json` (casi con unità ambigue o `starts` impropri su unità di supporto)

**Interfaces:**
- Consumes: `daodan/core/module_taxonomy.py`, `tests/references/verify_corpus.py`, `docs/specs/2026-12-08-moduli-e-protocollo-daodan.md`
- Produces:
  - Tutti i 238 `graph.json` su schema canonico con `category`, `kind`, `surfaces`, `runnable`, `description` su ogni unità
  - 0 collisioni `(name, root)` (`jhipster-sample` fonde `package.json` + `angular.json` in un solo modulo con `manifests: ["package.json", "angular.json"]`)
  - 0 `module_edges.kind` fuori da `MODULE_EDGE_KINDS` (dettagli in `via`)
  - 0 framework/librerie/tool locali in `externals` (tutti i 22 + tool locali corretti)
  - 0 `manifest` che sono cartelle (`polar`)
  - 0 cartelle sciolte senza manifest tra i moduli (i 25 casi rivalutati secondo §2.2 del protocollo: o hanno manifest/Dockerfile reale o escono da `modules`)
  - 6 Cargo workspace radice (`alacritty`, `axum`, `czkawka`, `ratatui-lib`, `spotify-player`, `yazi`) e gli altri manifest reali non coperti allineati alla stessa regola del protocollo
  - 0 alias tecnologia non risolti (`github-actions` → `github.actions`, `tailwindcss` → `tailwind`, `junit4`/`junit5` → `junit`)
  - 0 `external_calls` con `to` multiplo in stringa (`bookstack`) o interno (`bluesky-social-app`), 0 wildcard in `module_edges` (`navidrome`)
  - 0 `unit` ambigui nei 10 casi con nomi duplicati in `commands.json` (394 voci qualificate con `unit_key`) e 0 comandi `starts` di orchestrazione workspace attribuiti come avvio proprio del workspace (spostati a `whole_system: true` o `targets: [...]`)

- [ ] **Step 1: Lane 1 (casi 1–60: `actual` … `fiber-go-template`) — migrare e verificare con `verify_corpus.py --layers 1,2,3`**
- [ ] **Step 2: Lane 2 (casi 61–120: `files-winui` … `linkding`) — migrare e verificare con `verify_corpus.py --layers 1,2,3`**
- [ ] **Step 3: Lane 3 (casi 121–180: `linkwarden` … `ratatui-lib`) — migrare e verificare con `verify_corpus.py --layers 1,2,3`**
- [ ] **Step 4: Lane 4 (casi 181–238: `react-email` … `zustand`) — migrare e verificare con `verify_corpus.py --layers 1,2,3`**
- [ ] **Step 5: Commit per lane e push su `develop` dopo ogni lane per controllo Verify**

```bash
git add examples/
git commit -m "fix(references): normalize modules, edges, externals, and commands (lane N of 4)"
git push origin develop
gh run watch
```
Expected: `verify_corpus.py --layers 2,3` riporta 0 errori sulle lane completate; CI Verify verde.

---

### Task 9: Risanamento `examples/*/system.json` (titoli, store, esterni, species, righe vuote)

**Files:**
- Modify: `examples/<case>/system.json` (casi impattati: 28 multi-root, 43 store mismatch, 64 external mismatch, 259 species mismatch, 11 empty-line citations, 2 `.env` template)

**Interfaces:**
- Consumes: `examples/<case>/graph.json` (già risanato in Task 8), `daodan/data/service-registry.json`, `tests/references/verify_corpus.py`
- Produces:
  - 28 casi multi-root dotati di un solo nodo interno radice rappresentante l'intero sistema (corregge `project.name` in `ratatui-lib`, `sqlmodel`, `radix-themes`, `zustand`, `react-email`, `typer`, ecc.)
  - 367 riferimenti `store:*` in 43 casi allineati 1:1 alle chiavi di `graph.json["stores"]`
  - 64 discrepanze sugli esterni tra `system.json` e `graph.json` riconciliate
  - 259 `species` allineate al `type` di `service-registry.json` (o documentate se eccezione motivata nel protocollo)
  - 16 + 3 citazioni su riga vuota spostate alla riga esatta non vuota contenente `has` (verificate contro GitHub)

- [ ] **Step 1: Fix the 28 multi-root `system.json` files**
- [ ] **Step 2: Fix the 43 `store:*` mismatch cases (367 broken links) and 64 external mismatch cases**
- [ ] **Step 3: Align the 259 `species` vs `service-registry.json` types and fix the 19 empty-line citations**
- [ ] **Step 4: Run `verify_corpus.py --all --layers 2,4` on modified cases and commit**

```bash
git add examples/*/system.json
git commit -m "fix(references): align system roots, stores, externals, species, and exact line citations"
git push origin develop
gh run watch
```
Expected: 0 `project.name` sbagliati, 0 `store:*` orfani, 0 righe vuote citate, Verify verde.

---

### Task 10: Riconciliazione `examples/*/expected.json` (60 casi) e cutover validazione stretta

**Files:**
- Modify: `examples/<case>/expected.json` (41 file senza `units` + 19 con `units` in disaccordo con `graph.json`)
- Modify: `tests/references/real_references.py` (rendere obbligatorio il nuovo schema di classificazione moduli per tutti i 238 casi)

**Interfaces:**
- Consumes: `examples/<case>/graph.json`, `docs/specs/2026-12-08-moduli-e-protocollo-daodan.md`
- Produces:
  - Tutti i 238 `expected.json` coerenti con `graph.json` sulle unità di build secondo le regole del protocollo
  - `real_references.shape()` e `commands_shape()` in modalità stretta su tutti i 238 casi

- [ ] **Step 1: Upgrade the 41 `expected.json` files lacking `units` to the full pre-map schema**
- [ ] **Step 2: Reconcile the 19 `expected.json` vs `graph.json` unit disagreements** (`axum`, `bank-of-anthos`, `btop`, `cjson`, `flameshot`, `flutter-wonderous`, `geolibre`, `hono`, `htop`, `ionic-conference`, `klaxon`, `locust`, `mitmproxy`, `postgrest`, `tinyxml2`, `transmission`, `wikipedia-ios`, `yaak`, `zlib`)
- [ ] **Step 3: Switch `real_references.py` to enforce the canonical taxonomy unconditionally and commit**

```bash
git add examples/*/expected.json tests/references/real_references.py
git commit -m "fix(references): reconcile expected.json units across 60 cases and enforce strict module schema"
git push origin develop
gh run watch
```
Expected: Verify `linux` job PASS con validazione stretta su tutti i 238 casi.

---

### Task 11: Rigenerazione deterministica dei 238 `.daodan`, `docs/real-cases/*.md` e `COMMANDS.md`

**Files:**
- Modify: `examples/<case>/<case>.daodan` (tutti i 238 file)
- Modify: `docs/real-cases/<case>.md` (238 pagine) e `docs/real-cases/README.md`
- Modify: `docs/real-cases/COMMANDS.md`

**Interfaces:**
- Consumes: `tests/references/project_files.py` (`write_from_tree` in modalità `strict=True`), `tests/references/case_pages.py`, `tests/references/real_references.py` (`registry`)
- Produces:
  - 238 `.daodan` rigenerati con 0 drop silenziosi, 0 file `unassigned`, 0 collisioni, `project.name` corretti, `category`/`kind`/`surfaces`/`runnable` salvati
  - Pagine `docs/real-cases/*.md` e `COMMANDS.md` allineate 1:1 ai JSON

- [ ] **Step 1: Regenerate all 238 `.daodan` files with `project_files.py --strict --from-cache <gh_cache>`**

Expected: Exit code 0; 238/238 `.daodan` scritti; 0 warning di drop.

- [ ] **Step 2: Regenerate `docs/real-cases/*.md`, `docs/real-cases/README.md`, and `docs/real-cases/COMMANDS.md`**

```bash
python tests/references/case_pages.py
python tests/references/real_references.py registry
```
Expected: `238 pages in docs/real-cases` e `docs/real-cases/COMMANDS.md` rigenerati.

- [ ] **Step 3: Commit in logical batches (JSON pages + `.daodan`)**

```bash
git add examples/*/*.daodan docs/real-cases/
git commit -m "build(references): regenerate all 238 .daodan files and case pages under canonical protocol"
```

---

### Task 12: Cancello finale di verifica L1–L4, CI Verify e benchmark `runnable` v9 su Modal

**Files:**
- Modify: `benchmarks/box-context/README.md` (registrare esito misura `runnable` v9 vs v8 sui 13 casi, se eseguita su Modal con consenso del proprietario)

**Interfaces:**
- Consumes: `tests/references/verify_corpus.py`, `.github/verify.json`, `tests/modal_pytest.py`, `benchmarks/box-context/selection.py`
- Produces:
  - Report di verifica L1–L4 con **0 errori** su tutti i 238 `.daodan`
  - CI Verify verde su `develop`
  - Suite test mirata (e opzionalmente misura `runnable` v9) verde su Modal

- [ ] **Step 1: Run full 4-layer read-only corpus verification**

```bash
python tests/references/verify_corpus.py --all --layers 1,2,3,4
```
Expected:
- L1 SQLite/schema/sync: 0 errori (238/238)
- L2 coerenza/drop/`app_view`: 0 drop, 0 moduli duplicati/self-loop, 0 `store:*` mancanti, 0 framework tra gli `externals`, 0 file radice `unassigned`, passi flusso abbinati
- L3 completezza/manifest: 0 manifest directory, 0 manifest scoperti senza regola/gap
- L4 veridicità GitHub (28.858+ blob, fallback raw >512 KB): 0 percorsi mancanti, 0 righe fuori file, 0 righe vuote, 0 simboli mancanti, 0 `has` mancanti

- [ ] **Step 2: Push to `develop` and verify GitHub Actions Verify**

```bash
git push origin develop
gh run watch
```
Expected: Job `linux` e `windows` entrambi verdi.

- [ ] **Step 3: Run targeted Modal pytest suite (+ optional `runnable` v9 benchmark gate)**

```bash
modal run tests/modal_pytest.py --args "tests/test_module_taxonomy.py tests/test_box_runnable.py tests/test_boxes.py tests/test_codebase_map_project_file.py tests/test_codebase_map_project_rows.py tests/test_codebase_map_service_registry.py tests/references/ -q"
```
Expected: 0 failed, 0 error.

---

## Self-Review

1. **Spec coverage:** Ogni classe di difetti emersa in `audit_daodan_examples.md` (P0 #1–#4, P1 #5–#10, P2 #11–#15, P3 #16–#17), la definizione canonica di modulo/non-modulo/tipi, il protocollo di generazione/verifica e l'allineamento di prompt/box/plugin sono mappati uno a uno nei Task 1–12.
2. **Step scan:** Ogni step indica file esatti, firme, comportamenti e comando di verifica remoto/read-only (rispettando il divieto assoluto di build/test locali di `AGENTS.md` e il divieto di controlli automatici sulla documentazione Markdown). Nessun placeholder vago.
3. **Type consistency:** Le costanti e funzioni introdotte nel Task 1 (`CATEGORIES`, `MODULE_KINDS`, `SUPPORT_KINDS`, `RUNNABLE_KINDS`, `MODULE_EDGE_KINDS`, `validate_module_classification`, `expected_runnable`, `unit_key`, `same_ecosystem`) sono usate con nomi e firme identiche nei Task 2, 3, 4, 5, 8 e 10.
4. **Review Focus:** Tutte e 5 le classi di fallimento in `## Review Focus` hanno un test esplicito nominato nei Task 1, 2, 3, 4 e 5.
5. **Proportion:** Nessun corpo implementativo trascritto dove firma e test determinano già il codice; il piano contiene solo le decisioni vincolanti.
