# Il Kiri di Daodan su Linux come root (B1)

Il 7 dicembre 2026 il proprietario ha deciso che il motore dei container di Daodan è sempre e solo il suo Kiri, su ogni
sistema. Oggi gira solo su Windows, in una distribuzione WSL 2 sua; altrove ogni passo che esegue il codice del progetto
è una lacuna (`container.NO_KIRI_HERE`). Questo benchmark misura B1 del piano, prima che il percorso Linux entri nel
codice.

**Domanda.** Daodan può avviare il suo Kiri 0.3.0 pinnato su un host Linux come root, in namespace suoi, con le stesse
proprietà di isolamento della strada Windows, e non lasciare nulla dietro di sé?

## Regola di decisione (scritta prima della misura)

1. Ogni coppia di `--cgroup` (`leaf`, `plan`) e `--root-mode` (`pivot`, `chroot`) è un insieme di parametri a sé e si
   corre due volte, ognuna in una VM Sandbox nuova. Una coppia passa solo se ognuna delle misure M1-M9 dà `pass` in
   entrambe le sue corse; una misura `fail`, `error` o `skipped` in una delle due basta a non passare. La sonda passa se
   passa almeno una coppia.
2. Dal piano, testuale: «il percorso Linux entra solo se `RealEngineSmokeTest` (`tests/test_codebase_map_container.py:1994`,
   `:2010`, `:2041`) e il test di namespace generalizzato passano in due corse separate. Altrimenti resta una lacuna con
   la causa che nomina `daemon.log`.» I numeri di riga sono quelli del piano; nel file di oggi la classe comincia alla
   riga 1967. La sonda viene prima di quei test: senza il suo passaggio il codice non si scrive; scritto il codice, vale
   anche questa regola.
3. Le aggiunte della critica al piano, ognuna una condizione in più:
   - **cgroup (punto 2).** Il demone crea cgroup figli con i controller `memory`, `pids` e `cpu`, e un container ha in
     effetto i limiti chiesti (M7). Se passano entrambe le varianti, il codice segue `plan`, la sequenza del piano senza
     passi in più; se passa solo `leaf`, il codice mette il demone in una foglia del suo cgroup; se non passa nessuna,
     resta una lacuna.
   - **/dev (punto 3).** Nessun devtmpfs: il `/dev` del motore è un tmpfs con i soli dispositivi elencati sotto, e
     nessun dispositivo a blocchi è visibile (M6).
   - **File dell'host (proprietà 6).** Il namespace di mount del motore non contiene mount fuori dalla sua radice (M6).
     `unshare --root` fa un `chroot`: il namespace resta una copia di quello dell'host, e il demone, root con le sue
     capability, può uscire dalla radice o creare un dispositivo. Con la sequenza del piano (`--root-mode chroot`)
     questa condizione è attesa `fail`: la sonda la misura (i mount fuori dalla radice, `CapEff` del demone) perché il
     risultato lo dica. Può passare solo con `pivot_root` e lo smontaggio della vecchia radice (`--root-mode pivot`),
     un passo che il piano non ha: se passa solo `pivot`, il codice segue `pivot` e il piano si corregge su quel punto.
   - **Home (punto 4).** La radice del motore e le cartelle sopra sono di root e non scrivibili da gruppo o altri (M9);
     altrimenti lacuna. La sonda misura la home di un login di root; il caso di `sudo -E`, che tiene l'`XDG_CACHE_HOME`
     o il `DAODAN_SHARED_DIR` di un utente, è un controllo: lo stesso esame deve segnalare la home che `engine_home` dà
     sotto la cartella di un utente. Il codice fa quell'esame a ogni avvio.
   - **AppArmor e SELinux (punto 5).** La corsa vale solo per lo stato che M1 registra. Un host con AppArmor attivo
     (Ubuntu 24.04) o SELinux enforcing (Fedora), se questa sonda non l'ha misurato, resta una lacuna con la causa.
   - **util-linux (punto 6).** `unshare` dell'host conosce `--root` e `--kill-child`, `nsenter` conosce `--root` (M1);
     un host senza resta una lacuna. Prima di ogni ingresso della sonda il pid registrato ha lo stesso tempo di avvio e
     la stessa riga di comando del lancio (M3-M8); i tre ingressi di `internal_network` (da `container.cli`) stanno tra
     due di questi controlli, prima e dopo.
   - **Avanzi (punto 7).** Dopo SIGKILL non resta sull'host nessun processo, namespace, mount o cgroup di kiri o di
     daodan (M8).
4. L'host è uguale a prima anche nelle impostazioni dei bridge valide per tutto l'host (`/proc/sys/net/bridge`, che
   compaiono con br_netfilter). I moduli del kernel caricati durante la corsa si registrano e non bastano a non
   passare: il kernel dell'host li carica per chiunque crei un bridge o una tabella, e restano.
5. Ogni misura che non passa resta, nel codice, una lacuna la cui causa nomina la misura fallita e `daemon.log`.

## Parametri

- **Host.** Una VM Sandbox di Modal (`runtime="vm"`, o `experimental_options={"vm_runtime": True}` nei client più
  vecchi, come `tests/modal_engine_pytest.py`), come root, 4 CPU e 8 GiB. Il kernel è quello della VM e M1 lo registra.
  Gli strumenti dell'host (util-linux, iproute2, nftables) sono quelli della Debian di `debian_slim`, al posto di quelli
  di una distribuzione del desktop.
- **Pin.** Kiri 0.3.0 (l'rpm completo, che porta la CLI docker) e l'Alpine minirootfs, pinnati dagli sha256 di
  `daodan/core/container.py` (`KIRI_PACKAGES`, `ALPINE`), scaricati e verificati dalle funzioni di Daodan (`download`,
  `kiri_files`, `rpm_extract`). La sonda importa `daodan.core.container` nella sandbox: nessun pin è copiato a mano.
- **Home.** `engine_home()` di Daodan come root (`/root/.cache/daodan/engines/kiri/0.3.0`); la radice del motore è la
  cartella `root/` lì dentro.
- **`--root-mode` (aggiunto l'8 dicembre 2026, dopo la prima corsa e prima di ogni corsa con `pivot`).** La prima
  corsa (`chroot-leaf-1.json`) ha fermato M3: pasta, che si chiude in un suo namespace di mount, rimonta `/`, e sotto
  il `chroot` di `unshare --root` `/` non è un punto di mount (`Failed to remount /: Invalid argument`).
  - `chroot`: la sequenza del piano, come sotto.
  - `pivot` (predefinito): `unshare` senza `--root`; dentro, la `sh` e util-linux dell'host montano la radice su se
    stessa, ne fanno `/` con `pivot_root` ed eseguono la `sh` della radice, che smonta la vecchia radice (`umount -l`)
    e ne toglie la cartella; poi lo stesso script di `chroot`. Il motore non ha più nel suo namespace nessun mount
    dell'host.
- **Sequenza di avvio (B1).**
  1. Radice: l'Alpine estratto con il filtro `tar` della libreria standard, che rifiuta percorsi e collegamenti
     insicuri, rimettendo il modo del membro che il filtro toglierebbe (`/tmp` 1777, come in `ensure_distro`); i file
     di Kiri (`KIRI_FILES`) in `usr/bin` di root con modo 0755; `INSTALL_PASTA` eseguito con `unshare --mount --fork
     --root=<radice>`.
  2. Avvio: `unshare --mount --pid --cgroup --uts --ipc --fork --kill-child --propagation private --root=<radice>`
     (con `pivot` senza `--root`, e prima il passo di `pivot_root`); dentro, prima di `DAEMON` (invariato): proc,
     sysfs, cgroup2, un tmpfs su `/dev` e un tmpfs su `/run`.
  3. Ingresso: `nsenter --target <pid> --mount --root=<radice> /usr/bin/env -i HOME=/root /usr/bin/docker -H SOCKET`
     (con `pivot`, `--root` senza valore: `pivot_root` ha portato la radice del lanciatore sulla cartella).
- **`/dev` del motore.** Un tmpfs con solo `null`, `zero`, `full`, `random`, `urandom`, `tty`, `pts` (devpts proprio,
  `newinstance`) con `ptmx`, `net/tun`, più `shm` e i collegamenti `fd`, `stdin`, `stdout`, `stderr`. I dispositivi
  sono creati con `mknod` dentro la radice, con i numeri fissi del kernel: dopo `--root` il `/dev` dell'host non si
  vede, quindi un bind mount non è possibile senza lasciare un mount sull'host.
- **`--cgroup`.** Il cgroup in cui parte il lanciatore è sempre `daodan-kiri-probe`, figlio della radice dei cgroup
  dell'host, che fa le veci dello scope di sessione da cui un utente lancia `sudo daodan`. Se la radice non abilita
  `cpu`, `memory` e `pids` per i figli, la sonda li abilita prima della fotografia dell'host e lo registra in M3.
  - `plan`: la sequenza del piano così com'è; il demone sta nella radice del suo namespace cgroup, accanto al lanciatore.
  - `leaf` (predefinito): la correzione della critica; dentro il namespace il primo processo si sposta nella foglia
    `daemon`, il lanciatore torna nel suo cgroup di partenza, e la radice del namespace abilita `memory`, `pids` e `cpu`
    per i figli.
- **Forme d'ingresso.** M4 prova la forma del piano (`--root=<radice>` sul pid di `unshare`, `--root` senza valore con
  `pivot`) e la radice del processo
  stesso (`--root` senza valore sul primo processo del namespace). `nsenter` apre la cartella di `--root=<radice>` prima
  di entrare nel namespace, quindi da lì i mount fatti dentro (`/run` con il socket) potrebbero non vedersi; il codice
  usa la forma che passa.
- **Immagine dei container.** `PROXY_IMAGE` di `container.py`, presa dal motore e nominata per digest con `pin`.

## Misure

Ogni misura registra i comandi, i codici d'uscita, l'output utile (tagliato a pochi KB) e `pass`, `fail`, `error` o
`skipped`. Nessuna ferma le altre: una misura che non passa rende `skipped`, con la causa, quelle che ne dipendono.
`daemon.log` torna intero, tagliato a 64 KB.

1. **M1, kernel.** `uname -r`; cgroup v2 su `/sys/fs/cgroup` e il suo `cgroup.controllers`; nf_tables (`nft -j list
   ruleset`); overlay in `/proc/filesystems`; tun (`/dev/net/tun` o `tun` in `/proc/misc`); veth (una coppia creata
   in un namespace di rete usa e getta); namespace utente; lo stato di AppArmor e SELinux; versione di util-linux e se `unshare` e `nsenter` conoscono
   `--root` e `--kill-child`. Passa con cgroup2, i controller `memory`, `pids` e `cpu`, nf_tables, overlay, tun, veth,
   `unshare --root`, `unshare --kill-child` e `nsenter --root`.
2. **M2, radice.** Alpine e l'rpm di Kiri scaricati e verificati per sha256, la radice costruita come sopra. Passa
   quando `/usr/bin/kiri`, `kiri-init`, `docker` e `pasta` esistono nella radice. Registra i modi di `tmp` e `var/tmp`,
   la prima riga d'errore di apk e se apk risolve i nomi con il `resolv.conf` della base; se no, e solo se l'errore
   nomina un download o un nome non risolto, che cosa è servito (una copia di quello dell'host, tolta subito dopo).
3. **M3, avvio.** Il demone avviato come sopra, nel cgroup del lanciatore; registra il pid di `unshare` e del primo
   processo del namespace, con tempo di avvio e riga di comando. Passa quando il socket risponde (`docker version`,
   `Server.Os` uguale a `linux`) entro 90 s.
4. **M4, ingresso.** `docker version` con le due forme d'ingresso. Passa quando i componenti del server comprendono
   `Kiri` ≥ 0.3.0 (`KIRI_ISOLATED`) con almeno una forma; registra quale.
5. **M5, un container.** `pin` di `PROXY_IMAGE`, poi `docker run --rm --network none` che stampa una parola, le sue
   interfacce con i loro flag e le sue rotte IPv4 e IPv6. Passa quando tornano la parola, `lo` è la sola interfaccia
   accesa (`IFF_UP`) e ogni rotta passa da `lo`. Corretto dopo `pivot-leaf-1`, che chiedeva «solo `lo`» fra le
   interfacce: Kiri esegue i container nella sua VM, il cui kernel crea in ogni namespace di rete i dispositivi di
   ripiego dei tunnel (`gre0`, `sit0`, `tunl0`...), spenti e senza rotte; quel criterio misurava il kernel, non la rete. Registra se il pull riesce senza un `resolv.conf` scritto
   da Daodan e che cosa è servito.
6. **M6, isolamento.** Il test di Windows (`test_own_engine_leaves_the_network_wsl_shares_as_it_was`) portato al
   namespace dell'host. Passa quando tutto questo vale:
   - ruleset nft (senza contatori, `nft -s`), link, rotte, forwarding, impostazioni dei bridge, mount e albero dei
     cgroup dell'host sono uguali a prima dell'avvio, salvo il cgroup del demone, sia mentre la rete interna esiste con
     un container sopra sia dopo le prove;
   - `nft monitor` sull'host gira ancora e non vede eventi;
   - il demone ha un namespace di rete suo; `table ip kiri` esiste nel suo namespace (`NETNS`) e non sull'host;
   - il namespace di mount del motore, letto dal lanciatore, non ha mount fuori dalla radice (si registra `CapEff`);
     con `pivot`, il suo `/` è la cartella della radice e della vecchia radice non resta nulla;
   - la rete fatta da `internal_network` (`INTERNAL_NETWORK`, `NO_HOST_ON_BRIDGE`) nasce senza lacuna;
   - un container senza privilegi su quella rete non raggiunge: ogni porta TCP in ascolto nel namespace del motore
     (i router di Kiri, un ascoltatore della sonda), né al gateway né agli indirizzi del namespace; un ascoltatore
     dell'host a ogni indirizzo dell'host; un IP pubblico; il DNS; e i due ascoltatori non sentono nulla da lui;
   - i controlli positivi rispondono: dal namespace del motore stesso l'IP pubblico è raggiungibile, e un container sul
     bridge predefinito del motore raggiunge l'IP pubblico e il DNS. Si registra anche se l'ascoltatore dell'host si
     raggiunge dal namespace del motore: se no (pasta copia l'indirizzo dell'host), la prova dell'host dal container
     non aggiunge nulla;
   - nessun dispositivo a blocchi nel `/dev` del motore.
7. **M7, cgroup.** Un container con `--memory 64m --pids-limit 32 --cpus 0.5`. Passa quando dentro il container
   `memory.max`, `pids.max` e `cpu.max` sono quelli chiesti e sotto il cgroup del demone c'è un cgroup creato da Kiri con
   i controller `memory`, `pids` e `cpu` e quegli stessi valori.
8. **M8, pulizia.** SIGKILL del pid di `unshare` registrato, dopo il controllo di tempo di avvio e riga di comando. Passa
   quando non resta nessun processo kiri o pasta, nessun processo nei namespace di rete e di mount del demone, nessun
   processo nei cgroup del demone, i cgroup rimasti si tolgono con `rmdir` (ciò che farebbe lo `stop` del lanciatore),
   non resta nessun cgroup di nome kiri o daodan, `nft monitor` gira ancora e non ha visto eventi e l'host è di nuovo
   uguale a prima dell'avvio.
9. **M9, proprietà della home.** Proprietario e modo della radice, delle cartelle sopra e dei binari di Kiri. Passa
   quando tutto è di root e nulla è scrivibile da gruppo o altri, e quando lo stesso esame segnala la home che
   `engine_home` dà con l'`XDG_CACHE_HOME` di un utente (uid 1000), come con `sudo -E`.

## Comando

```sh
modal run benchmarks/kiri-everywhere/modal_probe.py --out benchmarks/kiri-everywhere/results/<file>.json
modal run benchmarks/kiri-everywhere/modal_probe.py --cgroup plan --out benchmarks/kiri-everywhere/results/<file>.json
modal run benchmarks/kiri-everywhere/modal_probe.py --root-mode chroot --out benchmarks/kiri-everywhere/results/<file>.json
```

Il punto d'ingresso locale crea la sandbox, le passa la sonda e scrive il JSON che torna: data, id della sandbox,
kernel, versioni e misure. La sonda gira solo nella sandbox, come root, e rifiuta di partire altrove: oltre alla
variabile che il punto d'ingresso imposta, il file deve stare dove lo mette solo l'immagine (`/repo/kiri_probe.py`).
Da una sessione cloud, dietro il proxy dell'ambiente, serve `pip install 'modal[api-proxy-support]'`. Ogni corsa costa una VM.

## Risultati

I file in `results/` si chiamano `<root-mode>-<cgroup>-<corsa>.json`.

| Corsa | Data | M1 | M2 | M3 | M4 | M5 | M6 | M7 | M8 | M9 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `chroot-leaf-1` | 2026-12-08 | pass | pass | fail | skipped | skipped | skipped | skipped | fail | pass |
| `pivot-leaf-1` | 2026-12-08 | pass | pass | pass | pass | fail | skipped | skipped | pass | pass |
| `pivot-leaf-2` | 2026-12-08 | pass | pass | pass | pass | pass | pass | pass | pass | pass |
| `pivot-plan-1` | 2026-12-08 | pass | pass | pass | pass | pass | pass | fail | pass | pass |
| `pivot-leaf-3` | 2026-12-08 | pass | pass | pass | pass | pass | pass | pass | pass | pass |

- **`chroot-leaf-1`.** Kernel Linux 7.3.4 x86_64, Debian 12, util-linux 2.38.1, nessun AppArmor o SELinux; passt
  2026.05.26-r0, CLI docker 29.9.2. M3: `DAEMON` esce con 4 (`daodan: no network namespace of its own for the
  engine`) perché pasta non rimonta `/` sotto il `chroot` (`daemon.log`: `Failed to remount /: Invalid argument`;
  `Couldn't get any nameserver address` è solo un avviso, la radice non ha `resolv.conf`). M8 non passa perché il
  lanciatore era già uscito: non c'era nulla da uccidere. La coppia `chroot`/`leaf` non passa.
- **`pivot-leaf-1`.** Con `pivot_root` il demone risponde in 0,7 s e Kiri 0.3.0 (API 1.47) si raggiunge con entrambe
  le forme d'ingresso. M5 non passa con il criterio di allora («solo `lo`»): il container mostra anche i dispositivi di
  ripiego dei tunnel del kernel della VM di Kiri (`gre0`, `sit0`, `tunl0`...). Il criterio è stato corretto dopo questa
  corsa (vedi M5); la corsa resta e non conta fra le due che la regola chiede.
- **`pivot-leaf-2`, `pivot-leaf-3`.** Tutte le misure passano in entrambe: la coppia `pivot`/`leaf` passa, quindi la
  sonda passa. In M6 il `/` del namespace di mount è la cartella della radice e non resta nessun mount dell'host;
  `table ip kiri` e `ip6 kiri` stanno solo nel namespace del demone; host invariato e `nft monitor` muto; nessun
  dispositivo a blocchi nel `/dev` del motore. In M7 Kiri crea i cgroup dei container sotto la foglia del suo
  lanciatore con i limiti chiesti.
- **`pivot-plan-1`.** M7 non passa: senza la foglia il demone sta nella radice del suo namespace cgroup e il container
  vede `0::/` senza limiti. È quanto la critica (punto 2) prevedeva: la coppia `pivot`/`plan` non passa e non serve una
  seconda corsa.

**Esito.** Per la regola, il percorso Linux come root può entrare nel codice con `--root-mode pivot` e `--cgroup leaf`:
due passi che il piano non aveva, `pivot_root` con lo smontaggio della vecchia radice e la foglia `daemon` del cgroup.
Implementato in `daodan/core/kiri_linux.py` (con `tests/modal_engine_pytest.py` passato a Kiri) e verificato secondo il
punto 2 della regola (`RealEngineSmokeTest` e `test_own_engine_leaves_the_host_network_as_it_was` su due VM Sandbox Modal
separate, l'8 dicembre 2026):

- Corsa 1 (`ap-twBJHmjD7Fo3nHPQ94Lxpj`): 5 passati, 2 saltati (WSL Windows), 0 falliti in 15,01 s.
- Corsa 2 (`ap-eJFy8K9bTpCRptZjGVL7Rb`): 5 passati, 2 saltati (WSL Windows), 0 falliti in 14,63 s.

**Che cosa la sonda ha trovato e il codice deve fare.**
- **DNS.** In tutte le corse il pull riesce solo dopo aver copiato il `resolv.conf` dell'host nella radice: pasta legge
  i nameserver dal `/etc/resolv.conf` della sua radice e, senza, Kiri non risolve i nomi (`Couldn't get any nameserver
  address`, poi `failed to lookup address information`). Su Windows quel file lo scrive WSL; su Linux lo deve dare
  Daodan a ogni avvio.

**Che cosa la sonda non misura (lacune aperte).**
- **Capability del demone.** Il demone ha tutte le capability (`CapEff 000001ffffffffff`) e nessun controllo dei
  dispositivi del cgroup: senza mount dell'host nel suo namespace, potrebbe comunque creare con `mknod` il dispositivo
  di un disco dell'host e montarlo. Nessuna misura lo prova; lo dicono `CapEff` e l'assenza di un programma BPF dei
  dispositivi. Finché una misura non mostra che quel `mknod` fallisce, la proprietà 6 («file dell'host») è vera per i
  mount, non per i dispositivi.
- **Altri host.** Una sola VM (kernel 7.3.4, Debian 12, util-linux 2.38.1, senza AppArmor né SELinux): per il punto 5
  della regola un host con AppArmor attivo o SELinux enforcing resta una lacuna.
