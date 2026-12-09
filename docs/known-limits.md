# Daodan: limiti conosciuti e compromessi accettati

> **Documento non normativo.** Raccoglie casi conosciuti in cui tecnicamente si potrebbe fare di più (soprattutto in ambito hardening/sicurezza), ma che per scelta esplicita del proprietario **non** vogliamo risolvere ora perché sproporzionati rispetto allo scopo reale di Daodan. Serve a mantenere storico e tracciamento; le voci rientrano in lavoro attivo solo davanti a un caso concreto.  
> **Inventario tecnico completo:** [Container & Egress](architecture/services/container-and-egress.md#isolation-gaps-and-limits) · [Secrets & Masking](architecture/services/secrets-and-masking.md#known-secret-holes) · **Backlog differito:** [backlog.md](backlog.md)

## Regola di confine

La **regola invalicabile** resta attiva senza eccezioni: nessun codice o binario del progetto analizzato gira sull'host ([`AGENTS.md`](../AGENTS.md)). Qui stanno solo i limiti di hardening secondario **dentro** o **attorno** al perimetro già isolato (container Kiri dedicato, zero bind mount host, `.env` sostituiti a rete spenta, firewall di uscita default-deny).

## Casi conosciuti accettati

| Data | Area | Limite conosciuto | Cosa si potrebbe fare di più | Perché resta accettato | Riferimento |
|---|---|---|---|---|---|
| 2026-12-09 | Egress proxy (TLS) | Il proxy inoltra i tunnel `CONNECT :443` verso i registry canonici (`package-managers.json`, es. `registry.npmjs.org`, `pypi.org`) senza ispezionare il traffico HTTP: in linea teorica una dipendenza malevola potrebbe fare `PUT`/`POST` verso un registry consentito | Intercettazione TLS (MITM con CA interna nel container) oppure mirror/proxy read-only gestito da Daodan | Daodan non è un ambiente ad alta sicurezza governativa; nel container non entrano file host né `.env` reali e il MITM TLS rompe il certificate pinning e aggiunge complessità sproporzionata (già scartato in `T3.A`) | [egress_proxy.py](../daodan/core/egress_proxy.py), [container-and-egress.md](architecture/services/container-and-egress.md#standalone-egress-proxy-egress_proxypy) |
| 2026-12-09 | Egress proxy (`apt`) | Su porta 80 `fetch_archive()` blocca metodi diversi da `GET`/`HEAD` e path fuori da `/dists/` e `/pool/`, ma inoltra in chiaro gli header client non hop-by-hop (`User-Agent`, `X-*`, ecc.) | Sostituire la blacklist `HOP_BY_HOP_HEADERS` con una whitelist stretta di header `apt` (`If-Modified-Since`, `Range`, `If-Range`, `Cache-Control`, `Accept`) | Canale di esfiltrazione a bassissima priorità rispetto al profilo di rischio reale di Daodan; intervento piccolo (~15 min) se mai servisse | [egress_proxy.py](../daodan/core/egress_proxy.py) |
| 2026-12-09 | Container & Egress (hardening secondario) | Restano aperti hardening di profondità: BuildKit unconfined (`T3.B.24`), utente di default `root` sulle fasi non-split, pull immagini fuori dal proxy, restore non-Node con build logic, DNS/UDP/gateway non misurati in container, log/pause approvazione senza cap, approvazioni in file utente locale, endpoint LLM fuori egress policy, alcuni tool senza pin SHA-256, volumi anonimi `VOLUME` | Elenco puntuale con fix minimo in [container-and-egress.md](architecture/services/container-and-egress.md#isolation-gaps-and-limits) | L'isolamento attuale supera già il necessario per un tool di analisi codice; si chiude solo ciò che viola l'isolamento host o emerge da un problema reale | [container-and-egress.md](architecture/services/container-and-egress.md#isolation-gaps-and-limits) |

## Chiusi perché toccavano il confine host

| Data | Caso | Chiusura |
|---|---|---|
| 2026-12-09 | Motori CLI (`claude`, `codex`, `command`, stdio `mcp`) risolti con `shutil.which` e `cwd` di default sul progetto | Risoluzione solo da path assoluto o voci assolute di `PATH` (`tree_scope.program`), `cwd` temporanea vuota di default in `engines._CommandLine` e in `boxes.run`, test con binari piantati in `tests/test_codebase_map_host_programs.py` |
