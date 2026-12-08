# Il Kiri di Daodan su Linux come root (B1)

Il 7 dicembre 2026 il proprietario ha deciso che il motore dei container di Daodan è sempre e solo il suo Kiri, su ogni
sistema. Oggi gira solo su Windows, in una distribuzione WSL 2 sua; altrove ogni passo che esegue il codice del progetto
è una lacuna (`container.NO_KIRI_HERE`). Questo benchmark misura B1 del piano, prima che il percorso Linux entri nel
codice.

**Domanda.** Daodan può avviare il suo Kiri 0.3.0 pinnato su un host Linux come root, in namespace suoi, con le stesse
proprietà di isolamento della strada Windows, e non lasciare nulla dietro di sé?

## Regola di decisione (scritta prima della misura)

1. La sonda passa solo se ognuna delle misure M1-M9 dà `pass` in due corse separate, ognuna in una VM Sandbox nuova,
   con gli stessi parametri. Una misura `fail`, `error` o `skipped` in una delle due basta a non passare.
2. Dal piano, testuale: «il percorso Linux entra solo se `RealEngineSmokeTest` (`tests/test_codebase_map_container.py:1994`,
   `:2010`, `:2041`) e il test di namespace generalizzato passano in due corse separate. Altrimenti resta una lacuna con
   la causa che nomina `daemon.log`.» I numeri di riga sono quelli del piano; nel file di oggi la classe comincia alla
   riga 1967. La sonda viene prima di quei test: senza il suo passaggio il codice non si scrive; scritto il codice, vale
   anche questa regola.
3. Le aggiunte della critica al piano, ognuna una condizione in più:
   - **cgroup (punto 2).** Il demone crea cgroup figli con i controller `memory`, `pids` e `cpu`, e un container ha in
     effetto i limiti chiesti (M7). Il codice segue la variante di `--cgroup` che passa; se passa solo `leaf`, il codice
     mette il demone in una foglia del suo cgroup; se non passa nessuna, resta una lacuna.
   - **/dev (punto 3).** Nessun devtmpfs: il `/dev` del motore è un tmpfs con i soli dispositivi elencati sotto, e
     nessun dispositivo a blocchi è visibile (M6).
   - **Home (punto 4).** La radice del motore e le cartelle sopra sono di root e non scrivibili da gruppo o altri (M9);
     altrimenti lacuna.
   - **AppArmor e SELinux (punto 5).** La corsa vale solo per lo stato che M1 registra. Un host con AppArmor attivo
     (Ubuntu 24.04) o SELinux enforcing (Fedora), se questa sonda non l'ha misurato, resta una lacuna con la causa.
   - **util-linux (punto 6).** `unshare` dell'host conosce `--root` e `--kill-child`, `nsenter` conosce `--root` (M1);
     un host senza resta una lacuna. Prima di ogni ingresso il pid registrato ha lo stesso tempo di avvio e la stessa
     riga di comando del lancio (M4-M8).
   - **Avanzi (punto 7).** Dopo SIGKILL non resta sull'host nessun processo, namespace, mount o cgroup di kiri o di
     daodan (M8).
4. Ogni misura che non passa resta, nel codice, una lacuna la cui causa nomina la misura fallita e `daemon.log`.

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
- **Sequenza di avvio (B1).**
  1. Radice: l'Alpine estratto con `tarfile.extractall(filter="tar")`, i file di Kiri (`KIRI_FILES`) in `usr/bin` di
     root con modo 0755, `INSTALL_PASTA` eseguito con `unshare --mount --fork --root=<radice>`.
  2. Avvio: `unshare --mount --pid --cgroup --uts --ipc --fork --kill-child --propagation private --root=<radice>`; dentro,
     prima di `DAEMON` (invariato): proc, sysfs, cgroup2, un tmpfs su `/dev` e un tmpfs su `/run`.
  3. Ingresso: `nsenter --target <pid> --mount --root=<radice> /usr/bin/env -i HOME=/root /usr/bin/docker -H SOCKET`.
- **`/dev` del motore.** Un tmpfs con solo `null`, `zero`, `full`, `random`, `urandom`, `tty`, `pts` (devpts proprio,
  `newinstance`) con `ptmx`, `net/tun`, più `shm` e i collegamenti `fd`, `stdin`, `stdout`, `stderr`. I dispositivi
  sono creati con `mknod` dentro la radice, con i numeri fissi del kernel: dopo `--root` il `/dev` dell'host non si
  vede, quindi un bind mount non è possibile senza lasciare un mount sull'host.
- **`--cgroup`.** Il cgroup in cui parte il lanciatore è sempre `daodan-kiri-probe`, figlio della radice dei cgroup
  dell'host, che fa le veci dello scope di sessione da cui un utente lancia `sudo daodan`.
  - `plan`: la sequenza del piano così com'è; il demone sta nella radice del suo namespace cgroup, accanto al lanciatore.
  - `leaf` (predefinito): la correzione della critica; dentro il namespace il primo processo si sposta nella foglia
    `daemon`, il lanciatore torna nel suo cgroup di partenza, e la radice del namespace abilita `memory`, `pids` e `cpu`
    per i figli.
- **Forme d'ingresso.** M4 prova la forma del piano (`--root=<radice>` sul pid di `unshare`) e la radice del processo
  stesso (`--root` senza valore sul primo processo del namespace). `nsenter` apre la cartella di `--root=<radice>` prima
  di entrare nel namespace, quindi da lì i mount fatti dentro (`/run` con il socket) potrebbero non vedersi; il codice
  usa la forma che passa.
- **Immagine dei container.** `PROXY_IMAGE` di `container.py`, presa dal motore e nominata per digest con `pin`.

## Misure

Ogni misura registra i comandi, i codici d'uscita, l'output utile (tagliato a pochi KB) e `pass`, `fail`, `error` o
`skipped`. Nessuna ferma le altre: una misura che non passa rende `skipped`, con la causa, quelle che ne dipendono.
`daemon.log` torna intero, tagliato a 64 KB.

1. **M1, kernel.** `uname -r`; cgroup v2 su `/sys/fs/cgroup` e il suo `cgroup.controllers`; nf_tables (`nft -j list
   ruleset`); overlay in `/proc/filesystems`; tun (`/dev/net/tun` o `tun` in `/proc/misc`); veth (una coppia creata in un namespace di rete usa e
   getta); namespace utente; lo stato di AppArmor e SELinux; versione di util-linux e se `unshare` e `nsenter` conoscono
   `--root` e `--kill-child`. Passa con cgroup2, i controller `memory`, `pids` e `cpu`, nf_tables, overlay, tun, veth,
   `unshare --root`, `unshare --kill-child` e `nsenter --root`.
2. **M2, radice.** Alpine e l'rpm di Kiri scaricati e verificati per sha256, la radice costruita come sopra. Passa
   quando `/usr/bin/kiri`, `kiri-init`, `docker` e `pasta` esistono nella radice. Registra se apk risolve i nomi con il
   `resolv.conf` della base e, se no, che cosa è servito (una copia di quello dell'host, tolta subito dopo).
3. **M3, avvio.** Il demone avviato come sopra, nel cgroup del lanciatore; registra il pid di `unshare` e del primo
   processo del namespace, con tempo di avvio e riga di comando. Passa quando il socket risponde (`docker version`,
   `Server.Os` uguale a `linux`) entro 90 s.
4. **M4, ingresso.** `docker version` con le due forme d'ingresso. Passa quando i componenti del server comprendono
   `Kiri` ≥ 0.3.0 (`KIRI_ISOLATED`) con almeno una forma; registra quale.
5. **M5, un container.** `pin` di `PROXY_IMAGE`, poi `docker run --rm --network none` che stampa una parola. Passa
   quando la parola torna. Registra se il pull riesce senza un `resolv.conf` scritto da Daodan e che cosa è servito.
6. **M6, isolamento.** Il test di Windows (`test_own_engine_leaves_the_network_wsl_shares_as_it_was`) portato al
   namespace dell'host. Passa quando, tra prima dell'avvio e dopo le prove: ruleset nft, link, rotte, forwarding, mount
   e albero dei cgroup dell'host sono uguali, salvo il cgroup del demone; `nft monitor` sull'host non vede eventi; il
   demone ha un namespace di rete suo; `table ip kiri` esiste nel suo namespace (`NETNS`) e non sull'host; la rete fatta
   da `internal_network` (`INTERNAL_NETWORK`, `NO_HOST_ON_BRIDGE`) nasce senza lacuna e un container su di essa non
   raggiunge il gateway, un ascoltatore sull'host, un IP pubblico né il DNS, e i due ascoltatori non sentono nulla;
   nessun dispositivo a blocchi nel `/dev` del motore.
7. **M7, cgroup.** Un container con `--memory 64m --pids-limit 32 --cpus 0.5`. Passa quando dentro il container
   `memory.max`, `pids.max` e `cpu.max` sono quelli chiesti e sotto il cgroup del demone c'è un cgroup creato da Kiri con
   i controller `memory`, `pids` e `cpu` e quegli stessi valori.
8. **M8, pulizia.** SIGKILL del pid di `unshare` registrato, dopo il controllo di tempo di avvio e riga di comando. Passa
   quando non resta nessun processo kiri o pasta, nessun processo nei namespace di rete e di mount del demone, nessun
   processo nei cgroup del demone, i cgroup rimasti si tolgono con `rmdir` (ciò che farebbe lo `stop` del lanciatore),
   non resta nessun cgroup di nome kiri o daodan, `nft monitor` non ha visto eventi e l'host è di nuovo uguale a prima
   dell'avvio.
9. **M9, proprietà della home.** Proprietario e modo della radice, delle cartelle sopra e dei binari di Kiri. Passa
   quando tutto è di root e nulla è scrivibile da gruppo o altri.

## Comando

```sh
modal run benchmarks/kiri-everywhere/modal_probe.py --out benchmarks/kiri-everywhere/results/<file>.json
modal run benchmarks/kiri-everywhere/modal_probe.py --cgroup plan --out benchmarks/kiri-everywhere/results/<file>.json
```

Il punto d'ingresso locale crea la sandbox, le passa la sonda e scrive il JSON che torna: data, id della sandbox,
kernel, versioni e misure. La sonda gira solo nella sandbox, come root, e rifiuta di partire altrove. Da una sessione
cloud, dietro il proxy dell'ambiente, serve `pip install 'modal[api-proxy-support]'`. Ogni corsa costa una VM.

## Risultati

Nessuna corsa ancora.
