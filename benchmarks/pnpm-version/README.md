# Quale pnpm chiede un progetto

Misura statica nata da [`ui-flows-auth`](../ui-flows-auth/README.md): `umami` e `solid-hackernews` non partivano perché
il pnpm che corepack dà non era quello del progetto. Il restore è `corepack pnpm install`, e corepack legge solo
`packageManager` e `devEngines.packageManager`: senza, dà il pnpm più recente.

**Domanda.** Fra i progetti di `examples/` con un `pnpm-lock.yaml` nella radice, quanti dichiarano il loro pnpm dove
corepack non lo legge?

## Parametri

Per progetto, dal `package.json` e dal `pnpm-lock.yaml` della radice al commit di `source.json`, letti come dati da
`raw.githubusercontent.com` (nulla di un progetto è eseguito): `packageManager`, `engines.pnpm`,
`devEngines.packageManager`, `lockfileVersion` (`preparation.pnpm_lock_version`). Il caso è il primo che vale:

- `named`: `packageManager` c'è, corepack lo legge;
- `engines`: solo `engines.pnpm`;
- `old_lockfile`: nulla di dichiarato e un lockfile che il pnpm più recente non legge (formato diverso da 9);
- `default`: nulla di dichiarato e un lockfile che legge.

Non misurati: i lockfile fuori dalla radice, e se un intervallo di `engines.pnpm` accetta il pnpm più recente.

## Regola di decisione (scritta prima della misura, 9 dicembre 2026)

- **A.** Una versione esatta in `engines.pnpm` senza `packageManager` in almeno 2 progetti: Daodan la passa a corepack.
- **B.** `old_lockfile` in almeno 2 progetti: Daodan sceglie il pnpm dal formato del lockfile.
- Sotto soglia il caso resta una lacuna con la causa.

## Comando

```sh
python benchmarks/pnpm-version/count.py
```

Scrive [`results.json`](results.json).

## Risultato (9 dicembre 2026)

238 progetti, 30 con `pnpm-lock.yaml` nella radice.

| Caso | Progetti |
| --- | --- |
| `named` | 23 |
| `default` | 3: `astro-paper`, `bluesky-social-app` (`devEngines.packageManager`, che corepack legge), `pot-desktop` |
| `old_lockfile` | 3: `next-subscriptions`, `qwik-city-movies`, `solid-hackernews` (tutti `lockfileVersion` 6.0) |
| `engines` | 1: `umami` (`12.3.4`) |

- **A non entra per questa misura:** un solo progetto. È entrata lo stesso il 10 dicembre 2026, con la specifica
  [`module-preparation-and-start`](../../docs/specs/module-preparation-and-start.md#2-preparation): una versione esatta in `engines.pnpm`
  viene prima del formato del lockfile. Non misurato: che `umami` superi `ERR_PNPM_UNSUPPORTED_ENGINE`.
- **B entra:** tre progetti. Dove i lockfile delle cartelle pnpm senza `packageManager` sono tutti di formato 6, il
  restore rende pnpm 8 il default di corepack (`corepack install -g pnpm@8`; `PNPM_LOCKS` in
  `daodan/core/preparation/`). Il pnpm di una cartella lo decide una sola funzione, `node_runtime.pnpm`: per le
  cartelle del runner, ognuna con il suo, e per il default degli altri ripristini. La tabella è scritta a mano, una riga: perché, e quando si toglie, è nel registro di
  [`docs/upstream-gaps.md`](../../docs/upstream-gaps.md).

## Misura su Modal (10 dicembre 2026, a `cd59197`)

*Regola, scritta prima:* la tabella resta se il progetto misurato supera il restore con il pnpm che essa sceglie.

- `solid-hackernews` (run `48496538301` di `modal.yml`, «measure»): prima `restore_failed`
  (`ERR_PNPM_BROKEN_LOCKFILE`), `app_not_started` e 0 pressioni; ora nessuna delle due lacune, ogni fase esce con 0 e
  l'app è esplorata (17 pressioni, 15 `navigated`). **La tabella resta.**
- Che cosa ha esplorato: quasi solo file di `public/` (immagini, `index.css`, `sw.js`, `robots.txt`), non le schermate.
  Lo script è `serve public -l 3000 -s & rollup -w -c`; la causa non è verificata (ipotesi: `serve` risponde prima che
  rollup scriva la pagina, il filo «come Daodan capisce che l'app è partita»). Un progetto: resta una lacuna.
- Non misurati: `next-subscriptions` e `qwik-city-movies`, che non sono fra i casi di `ui-flows-auth`.
- Test: `tests/test_codebase_map_preparation.py`, 55 passati (run `48496534921`, «tests»).
