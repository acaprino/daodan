# Le priorità della corsa completa

Fonte: la corsa `48579102463` a `117b77a4` (10 dicembre 2026), 234 progetti misurati, 51 con un'app pronta. La classifica originale (30 classi, P0–P2) non è stata salvata; questa è rifatta l'11 dicembre dai JSON della corsa, contando per ogni lacuna i progetti in cui compare e quelli in cui è il primo ostacolo nell'ordine preparazione → build → test → avvio. Fra la corsa e `develop` ci sono 86 commit: ogni classe dice se un commit successivo l'ha già corretta. I numeri si rimisurano con una corsa completa a `develop`.

## Già corrette dopo la corsa

| Classe | Progetti | Commit |
|---|---|---|
| File lasciati fuori dalla copia per il nome (`secrets.rs`, `credentials.ts`, `*.pem`, `.npmrc`) | 65 | `89a0a521` |
| Xvfb non installato nelle app Electron: archivi Ubuntu chiusi | 7 | `75cca8d0` |
| mise senza permesso di esecuzione (Java), Node `24.x` contro `node@24`, proxy negli script npm/yarn/turbo | — | `266e7026` |
| Citazioni dei comandi del modello, gateway giù | 91 / 77 | `d610d02d` |
| Avvio fermato da un test senza lacuna | 18 | `13fbb8ac` |
| Librerie di sistema di un avvio desktop Python | 1 | `6e421450` |

## P1, aperte, nell'ordine di lavoro

| # | Classe | Progetti | Lato | Fonte ufficiale da usare |
|---|---|---|---|---|
| 1 | Immagine costruita da un Dockerfile che nessuno costruisce (né Compose né CI): Daodan prende la sua cartella come contesto e nessun argomento, e la build fallisce su un `COPY` fuori dal contesto o su un `ARG` vuoto (`rust:-alpine`, `PLEASE_PROVIDE_GO_VERSION`) | 25 (40 build) | Daodan | Il contesto e gli argomenti si leggono solo da chi costruisce: Compose, un comando `docker` della CI, `docker/build-push-action`. Altrimenti si legge il Dockerfile con BuildKit prima della build, e un `COPY` che il contesto non ha è una lacuna con la causa, non una build. |
| 2 | Pacchetti di sistema di una build (`gpg-error.pc`, `dbus-1.pc`, `webkit2gtk-4.1.pc`): la build di Rust/Tauri si ferma su pkg-config | 10 | Daodan | Gli stessi indici `Contents` di Ubuntu della tabella delle librerie: il file `.pc` dà il pacchetto `-dev`. |
| 3 | Host rifiutati alla porta 80: CRL e OCSP di DigiCert/Symantec (firme NuGet), archivi Ubuntu nelle corse Node | 31 | da verificare | — |
| 4 | Toolchain: due versioni dello stesso strumento nella stessa corsa (Go `1.19.3` contro `1.25.0`), un tag d'immagine letto come versione (`go alpine`) | 9 + 3 | Daodan | `go.mod` (`go`, `toolchain`) letto da Go; mise. |
| 5 | Membro di un workspace non installato («no workspace above names this folder») | 8 | Daodan | Il gestore del workspace (pnpm, yarn, npm). |
| 6 | Porta: immagine senza `EXPOSE`, avvio senza porta dichiarata | 15 + 15 | da verificare | — |
| 7 | Programmi a riga di comando e TUI avviati come server: escono con 0 o chiedono un terminale (`fd`, `glow`, `gum`, `yazi`, esempi di ratatui) | 11 | Daodan | — (regola di decisione da scrivere prima) |
| 8 | Test dichiarati non risolti, test che chiedono il runner dell'immagine | 13 + 11 | da verificare | — |
| 9 | `bun` senza versione esatta nella pre-mappa | 5 | Daodan | mise, la versione di `packageManager`. |

## P2: del progetto o della piattaforma

- Nessun avvio (33): librerie (`chalk`, `express`, `gin`, `requests`), app macOS, iOS, Android o Windows. È corretto.
- Test del progetto che falliscono (25 come primo ostacolo), lockfile rotti o non aggiornati (`--frozen-lockfile`, `--locked`), avvisi trattati come errori (NuGet `NU1902`), app Windows su Linux (`NETSDK1100`).
- Errori del modello (112 progetti): timeout del provider (42), connessione fallita (28), limite di output (27). Con `openrouter-sonnet` non si presentano (corse `48852140626`, `48853784847`).
