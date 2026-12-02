# Modulo autonomo del proxy di uscita (`egress_proxy.py`)

Contratto e uso autonomo di [`daodan/core/egress_proxy.py`](../../daodan/core/egress_proxy.py), separato dalla persistenza e dalle regole di progetto di Daodan ([architettura](architettura.md#servizi-comuni)).

## Vincoli del modulo

- **Zero dipendenze esterne e zero import da Daodan:** usa solo la libreria standard di Python ($\ge 3.12$), copiabile o importabile in altri progetti senza il resto del repository.
- **Zero espressioni regolari e sorgente auto-contenuto:** nessuna chiamata a `re.*` e nessun `from __future__`, così l'intero file può essere compresso con `zlib` e passato a `python -c` dentro container minimali privi del pacchetto chiamante (`script_source()`, `container_exec_command()`), restando ben sotto il limite `CreateProcessW` di 32.767 caratteri su Windows.
- **Nessuna whitelist predefinita:** `EgressPolicy`, `decide_host`, `select_allowed_hosts`, `EgressProxy` e il CLI `main()` hanno `allowed=()` e `canonical=()` per impostazione predefinita. Chi usa il modulo fornisce la propria lista di host all'inizializzazione o all'avvio.
- **Concorrenza senza limiti `FD_SETSIZE`:** `EgressProxy` serializza le scritture di log (`_emit_lock`), limita le connessioni concorrenti con `BoundedSemaphore(max_connections)` anche in modalità standalone/in-process e usa `selectors.DefaultSelector` in `relay()` e `hold()` (nessun limite a 1.024 descrittori su POSIX).
- **Strumenti pronti valutati (`T3.A`):** Smokescreen v1.0.1 (apre porte diverse da 443 sugli host ammessi, inoltra HTTP in chiaro su qualunque percorso e non sospende le connessioni in attesa di approvazione), Squid (nessuna eccezione `apt` per percorso senza helper esterni), mitmproxy (intercettazione TLS non necessaria), OpenSnitch (richiede `CAP_NET_ADMIN`, NFQUEUE ed eBPF nel kernel e filtra pacchetti IP dopo il DNS).

## Regole di inoltro

1. **Tunnel TLS (`CONNECT <host>:443`):** ammesso solo verso gli host in `allowed` (o autorizzati tramite `DAODAN_ASK`) sulla sola porta `443`. Il proxy risolve `host`, scarta qualunque indirizzo non pubblico (`is_public_ip`: blocca loopback, RFC 1918, link-local, CGNAT, multicast, riservati, IPv4-mapped IPv6 e NAT64 `64:ff9b::/96`) e tenta in sequenza gli IP pubblici restituiti (`connect_public`, con fallback IPv6 -> IPv4), impedendo DNS rebinding verso la rete locale.
2. **Archivi `apt` in chiaro (`GET`/`HEAD http://<host>/<percorso>`):** ammesso sulla sola porta `80` unicamente per gli host dichiarati con prefisso `http://<host>` (rifiutando sempre IP letterali privati, link-local o CGNAT; il loopback `127.0.0.1`/`::1` è ammesso solo per archivi locali di test se `allow_loopback_archives=True`) e per percorsi sicuri sotto `/.../dists/...` o `/.../pool/...` (`is_apt_archive_path`: rifiuta caratteri di controllo/NUL, spazi, query, fragment, `;`, `\`, segmenti `.`/`..` e codifiche `%2e`, `%2f`, `%5c`, `%00`, `%3b`). Valida i nomi header come token RFC 9110 (bloccando `obs-fold` e caratteri di controllo) e inoltra una sola richiesta per connessione (`Connection: close`, header hop-by-hop rimossi).
3. **Rifiuti senza risoluzione DNS:** ogni altro metodo, porta, percorso o host riceve `HTTP/1.1 403 Forbidden` senza che il proxy risolva il nome rifiutato, evitando canali di esfiltrazione DNS dal container.

## Protocollo tra chiamante e container

| Canale | Formato | Funzione nel modulo |
| --- | --- | --- |
| Avvio (`stdout`) | `ready <porta>` | Emesso ad apertura del socket di ascolto |
| Rifiuto (`stdout`) | `@@daodan-refused {"host": "...", "port": "..."}` | `parse_events(log, MARK_REFUSED)` |
| Attesa approvazione (`stdout`) | `@@daodan-asked {"host": "...", "port": "443"}` | `parse_events(log, MARK_ASKED)` |
| Client disconnesso in attesa (`stdout`) | `@@daodan-gone {"host": "...", "port": "443"}` | `parse_events(log, MARK_GONE)` |
| Limite thread raggiunto (`stdout`) | `@@daodan-full` | `count_full(log)` (`MAX_CONNECTIONS = 256`) |
| Risposta interattiva (`DAODAN_ASK`) | File `<DAODAN_ASK>/<sha256(host)>` con testo `allow` o `deny` | `answer_filename(host)`, `write_answer_tar(...)` |

Quando `DAODAN_ASK` punta a una cartella nel container del proxy, una `CONNECT :443` verso un host non presente in `allowed` non viene rifiutata subito: resta aperta in attesa finché compare il file di risposta corrispondente (copiabile in qualsiasi motore container tramite `docker cp - <container>:/` dello stream prodotto da `write_answer_tar`) oppure finché il client chiude il socket (`@@daodan-gone`).

## Uso

### Da riga di comando o container

```python
from daodan.core import egress_proxy

# Argomenti per `docker create ... <immagine-python>` con whitelist esplicita del chiamante:
cmd = egress_proxy.container_exec_command(
    port=egress_proxy.DEFAULT_PORT,
    allowed=("registry.npmjs.org", "pypi.org", "http://deb.debian.org"),
)
env = egress_proxy.proxy_environment(f"http://proxy:{egress_proxy.DEFAULT_PORT}", local=("localhost",))
```

Avvio diretto come script (senza argomenti oltre alla porta la whitelist è vuota):

```sh
python daodan/core/egress_proxy.py 3128 registry.npmjs.org http://deb.debian.org
```

### Come libreria Python (policy e server in-process)

```python
from daodan.core.egress_proxy import EgressPolicy, EgressProxy

policy = EgressPolicy(canonical=("pypi.org",))
allowed = policy.select_allowed(("pypi.org", "example.com"), always=("git.example.com",))

with EgressProxy(allowed=allowed, bind="127.0.0.1") as proxy:
    print(proxy.port)  # porta effimera assegnata dal sistema
```

## Verifica

- Isolamento del modulo (zero import `daodan`, zero regex, whitelist predefinita vuota, round-trip tar `DAODAN_ASK`, guardie IP e percorsi `apt`): [`tests/test_egress_proxy.py`](../../tests/test_egress_proxy.py).
- Integrazione con Daodan e sonde container su Modal: [`tests/test_codebase_map_egress.py`](../../tests/test_codebase_map_egress.py) e [`tests/test_codebase_map_container.py`](../../tests/test_codebase_map_container.py).
