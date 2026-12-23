# Roadmap della revisione del corpus

[← Roadmap di Daodan](../roadmap.md) · [Corpus di riferimento](../reference/reference-corpus.md) · [Elenco dei casi](../real-cases/README.md)

Revisione dei 238 progetti di [`examples/`](../../examples/), ricostruiti dai sorgenti originali al commit di `source.json`.
Un progetto è chiuso quando un secondo revisore ha ricontrollato il primo passaggio, il file `.daodan` è rigenerato, i quattro
livelli di verifica passano e la scansione delle credenziali censite non segnala valori esposti. La verifica è statica e
le lacune documentano i punti che restano aperti.

**Chiusi 238 di 238** · in corso 0 · da iniziare 0 · terzo passaggio fatto su 238 · aggiornato il 23/12/2026 alle 12:33, ora italiana

Per riprendere il lavoro in un’altra sessione: [guida](revisione-corpus/RIPRENDI.md).

Dopo la chiusura ogni progetto riceve un terzo passaggio, sui punti deboli che una verifica a campione ha trovato: archivi, flussi, lacune e variabili.

## Chiusi

In tutto 63469 voci aggiunte, 16950 corrette e 4240 rimosse. Una voce sostituita con una più precisa conta
come una rimossa e una aggiunta. Le coppie di numeri sono prima → dopo. Le lacune possono aumentare: una mancanza prima taciuta ora è dichiarata.

| Progetto | Aggiunte | Corrette | Rimosse | Flussi | Comandi | Deploy | Lacune | Chiuso |
|---|--:|--:|--:|--:|--:|--:|--:|---|
| [whisper-webui](../../examples/whisper-webui/) | 126 | 47 | 13 | 20 → 25 | 28 → 41 | 2 → 4 | 28 → 34 | 23/12 12:33 |
| [radicale](../../examples/radicale/) | 51 | 20 | 0 | 23 → 24 | 38 → 38 | 2 → 2 | 11 → 12 | 23/12 12:33 |
| [linkding](../../examples/linkding/) | 81 | 46 | 1 | 26 → 28 | 81 → 81 | 12 → 12 | 23 → 25 | 23/12 12:33 |
| [lazydocker](../../examples/lazydocker/) | 369 | 46 | 8 | 5 → 56 | 10 → 48 | 1 → 2 | 5 → 19 | 23/12 12:33 |
| [lapce](../../examples/lapce/) | 192 | 88 | 12 | 22 → 32 | 52 → 89 | 1 → 2 | 18 → 18 | 23/12 12:33 |
| [huginn](../../examples/huginn/) | 487 | 29 | 1 | 21 → 22 | 72 → 74 | 4 → 5 | 23 → 23 | 23/12 12:33 |
| [harlequin](../../examples/harlequin/) | 296 | 56 | 18 | 20 → 50 | 30 → 66 | 3 → 3 | 20 → 21 | 23/12 12:33 |
| [flutter-wonderous](../../examples/flutter-wonderous/) | 113 | 40 | 23 | 16 → 29 | 16 → 26 | 2 → 2 | 31 → 41 | 23/12 12:33 |
| [wallabag](../../examples/wallabag/) | 287 | 98 | 22 | 106 → 138 | 67 → 99 | 2 → 4 | 47 → 40 | 23/12 12:32 |
| [umami](../../examples/umami/) | 361 | 105 | 19 | 104 → 145 | 77 → 85 | 3 → 3 | 46 → 44 | 23/12 12:32 |
| [rn-template-obytes](../../examples/rn-template-obytes/) | 147 | 76 | 23 | 18 → 30 | 46 → 55 | 1 → 3 | 17 → 29 | 23/12 12:32 |
| [fyne-lib](../../examples/fyne-lib/) | 371 | 34 | 6 | 4 → 48 | 15 → 39 | 0 → 0 | 4 → 19 | 23/12 12:32 |
| [anything-llm](../../examples/anything-llm/) | 859 | 296 | 36 | 18 → 122 | 55 → 92 | 3 → 13 | 30 → 38 | 23/12 12:32 |
| [uptime-kuma](../../examples/uptime-kuma/) | 690 | 169 | 17 | 23 → 52 | 58 → 96 | 11 → 17 | 13 → 18 | 23/12 12:31 |
| [saaskit-deno](../../examples/saaskit-deno/) | 9 | 5 | 1 | 25 → 26 | 18 → 18 | 1 → 1 | 24 → 26 | 23/12 12:31 |
| [react-email](../../examples/react-email/) | 578 | 83 | 24 | 7 → 33 | 52 → 130 | 3 → 5 | 3 → 21 | 23/12 12:31 |
| [qbitwebui](../../examples/qbitwebui/) | 101 | 61 | 7 | 30 → 45 | 30 → 35 | 3 → 3 | 18 → 22 | 23/12 12:31 |
| [python-semver](../../examples/python-semver/) | 10 | 8 | 0 | 13 → 13 | 26 → 27 | 2 → 2 | 26 → 26 | 23/12 12:31 |
| [polar](../../examples/polar/) | 2013 | 531 | 66 | 83 → 194 | 234 → 311 | 20 → 35 | 78 → 87 | 23/12 12:31 |
| [geolibre](../../examples/geolibre/) | 1271 | 326 | 290 | 29 → 77 | 149 → 209 | 21 → 33 | 54 → 61 | 23/12 12:31 |
| [fluent-m3u8](../../examples/fluent-m3u8/) | 85 | 38 | 21 | 13 → 21 | 16 → 29 | 4 → 4 | 25 → 32 | 23/12 12:31 |
| [files-winui](../../examples/files-winui/) | 466 | 74 | 12 | 6 → 95 | 25 → 46 | 2 → 3 | 9 → 19 | 23/12 12:31 |
| [auth0-go](../../examples/auth0-go/) | 2 | 14 | 0 | 18 → 18 | 38 → 38 | 0 → 0 | 33 → 35 | 23/12 12:31 |
| [alacritty](../../examples/alacritty/) | 31 | 4 | 0 | 16 → 16 | 40 → 43 | 1 → 1 | 22 → 22 | 23/12 12:31 |
| [koel](../../examples/koel/) | 479 | 76 | 9 | 91 → 91 | 41 → 74 | 1 → 2 | 54 → 57 | 23/12 12:30 |
| [hexpm](../../examples/hexpm/) | 552 | 137 | 9 | 91 → 134 | 42 → 46 | 1 → 1 | 37 → 40 | 23/12 12:30 |
| [heroui](../../examples/heroui/) | 125 | 80 | 16 | 25 → 43 | 53 → 67 | 2 → 6 | 32 → 36 | 23/12 12:30 |
| [devtoys](../../examples/devtoys/) | 132 | 68 | 17 | 19 → 38 | 40 → 61 | 0 → 1 | 19 → 28 | 23/12 12:30 |
| [chakra-ui](../../examples/chakra-ui/) | 74 | 44 | 19 | 28 → 28 | 95 → 121 | 3 → 4 | 52 → 61 | 23/12 12:30 |
| [auto-dark-mode](../../examples/auto-dark-mode/) | 89 | 74 | 13 | 19 → 50 | 29 → 37 | 0 → 0 | 32 → 34 | 23/12 12:30 |
| [wikipedia-ios](../../examples/wikipedia-ios/) | 658 | 71 | 15 | 5 → 78 | 31 → 74 | 6 → 11 | 5 → 13 | 23/12 12:29 |
| [solid-hackernews](../../examples/solid-hackernews/) | 24 | 29 | 12 | 8 → 8 | 6 → 7 | 0 → 1 | 23 → 23 | 23/12 12:29 |
| [icecubesapp](../../examples/icecubesapp/) | 326 | 73 | 22 | 22 → 66 | 34 → 50 | 0 → 0 | 25 → 21 | 23/12 12:29 |
| [cjson](../../examples/cjson/) | 187 | 65 | 45 | 20 → 32 | 29 → 41 | 0 → 0 | 18 → 19 | 23/12 12:29 |
| [antennapod](../../examples/antennapod/) | 301 | 93 | 18 | 17 → 53 | 53 → 65 | 0 → 1 | 15 → 19 | 23/12 12:28 |
| [yaak](../../examples/yaak/) | 1088 | 239 | 34 | 24 → 96 | 185 → 228 | 14 → 17 | 40 → 41 | 23/12 12:26 |
| [mattermost-mobile](../../examples/mattermost-mobile/) | 675 | 270 | 62 | 91 → 139 | 104 → 152 | 5 → 14 | 59 → 70 | 23/12 12:26 |
| [otel-demo](../../examples/otel-demo/) | 302 | 323 | 24 | 36 → 46 | 153 → 224 | 3 → 8 | 71 → 74 | 23/12 12:24 |
| [kotaemon](../../examples/kotaemon/) | 588 | 42 | 11 | 4 → 46 | 18 → 81 | 2 → 5 | 6 → 24 | 23/12 12:24 |
| [clash-verge-rev](../../examples/clash-verge-rev/) | 581 | 124 | 16 | 8 → 49 | 37 → 63 | 7 → 14 | 13 → 20 | 23/12 12:24 |
| [wger](../../examples/wger/) | 103 | 48 | 0 | 86 → 89 | 52 → 52 | 3 → 3 | 50 → 52 | 23/12 12:21 |
| [netnewswire](../../examples/netnewswire/) | 265 | 103 | 43 | 22 → 51 | 34 → 45 | 0 → 5 | 17 → 28 | 23/12 12:21 |
| [mealie](../../examples/mealie/) | 379 | 107 | 14 | 126 → 152 | 71 → 108 | 5 → 10 | 39 → 46 | 23/12 12:21 |
| [halloy](../../examples/halloy/) | 27 | 2 | 0 | 23 → 23 | 38 → 38 | 6 → 6 | 16 → 17 | 23/12 12:21 |
| [eshop](../../examples/eshop/) | 26 | 12 | 3 | 39 → 40 | 62 → 64 | 2 → 2 | 76 → 77 | 23/12 12:21 |
| [bruno](../../examples/bruno/) | 1169 | 137 | 14 | 10 → 33 | 94 → 207 | 0 → 6 | 16 → 22 | 23/12 12:21 |
| [yazi](../../examples/yazi/) | 270 | 319 | 38 | 14 → 56 | 40 → 58 | 7 → 11 | 38 → 43 | 23/12 12:15 |
| [vaultwarden](../../examples/vaultwarden/) | 289 | 331 | 16 | 26 → 63 | 30 → 75 | 1 → 4 | 26 → 24 | 23/12 12:14 |
| [vaadin-crm](../../examples/vaadin-crm/) | 81 | 33 | 5 | 12 → 14 | 9 → 11 | 0 → 0 | 11 → 18 | 23/12 12:14 |
| [typer](../../examples/typer/) | 485 | 21 | 4 | 3 → 46 | 10 → 33 | 3 → 3 | 3 → 18 | 23/12 12:14 |
| [tududi](../../examples/tududi/) | 1163 | 296 | 18 | 40 → 78 | 53 → 77 | 2 → 10 | 29 → 29 | 23/12 12:14 |
| [tiny-rdm](../../examples/tiny-rdm/) | 210 | 65 | 19 | 29 → 57 | 28 → 46 | 6 → 6 | 29 → 30 | 23/12 12:14 |
| [teslamate](../../examples/teslamate/) | 316 | 112 | 20 | 18 → 34 | 60 → 69 | 3 → 4 | 30 → 34 | 23/12 12:14 |
| [tailwind-merge](../../examples/tailwind-merge/) | 321 | 128 | 8 | 4 → 24 | 30 → 71 | 5 → 8 | 2 → 16 | 23/12 12:14 |
| [symfony-demo](../../examples/symfony-demo/) | 64 | 62 | 17 | 30 → 32 | 20 → 20 | 0 → 0 | 57 → 49 | 23/12 12:14 |
| [robot-shop](../../examples/robot-shop/) | 125 | 81 | 29 | 27 → 43 | 54 → 72 | 10 → 16 | 67 → 68 | 23/12 12:14 |
| [rich](../../examples/rich/) | 170 | 56 | 16 | 24 → 45 | 25 → 58 | 0 → 1 | 26 → 26 | 23/12 12:14 |
| [reflex-llm-examples](../../examples/reflex-llm-examples/) | 80 | 96 | 14 | 21 → 24 | 48 → 65 | 0 → 2 | 52 → 59 | 23/12 12:14 |
| [quarkus-super-heroes](../../examples/quarkus-super-heroes/) | 544 | 141 | 27 | 47 → 59 | 176 → 218 | 54 → 58 | 45 → 43 | 23/12 12:14 |
| [pot-desktop](../../examples/pot-desktop/) | 450 | 47 | 38 | 12 → 50 | 21 → 52 | 10 → 13 | 6 → 19 | 23/12 12:14 |
| [postal](../../examples/postal/) | 435 | 69 | 21 | 25 → 47 | 40 → 40 | 3 → 4 | 27 → 28 | 23/12 12:14 |
| [pocket-id](../../examples/pocket-id/) | 488 | 111 | 30 | 32 → 60 | 51 → 73 | 6 → 9 | 27 → 30 | 23/12 12:14 |
| [plausible](../../examples/plausible/) | 377 | 151 | 27 | 131 → 147 | 101 → 135 | 4 → 6 | 49 → 46 | 23/12 12:14 |
| [petclinic-microservices](../../examples/petclinic-microservices/) | 124 | 54 | 38 | 27 → 31 | 61 → 68 | 8 → 10 | 59 → 64 | 23/12 12:14 |
| [paperless-ngx](../../examples/paperless-ngx/) | 624 | 213 | 26 | 91 → 129 | 89 → 126 | 2 → 7 | 45 → 35 | 23/12 12:14 |
| [pake](../../examples/pake/) | 320 | 78 | 19 | 22 → 48 | 40 → 74 | 6 → 10 | 21 → 22 | 23/12 12:14 |
| [opengym](../../examples/opengym/) | 769 | 236 | 50 | 34 → 100 | 85 → 143 | 4 → 14 | 46 → 52 | 23/12 12:14 |
| [opengist](../../examples/opengist/) | 165 | 76 | 13 | 89 → 96 | 60 → 74 | 3 → 5 | 46 → 45 | 23/12 12:14 |
| [openbudgeteer](../../examples/openbudgeteer/) | 60 | 83 | 18 | 67 → 70 | 31 → 35 | 5 → 5 | 46 → 44 | 23/12 12:14 |
| [notepad-next](../../examples/notepad-next/) | 125 | 51 | 11 | 20 → 51 | 26 → 45 | 6 → 11 | 26 → 33 | 23/12 12:14 |
| [nestjs-boilerplate](../../examples/nestjs-boilerplate/) | 65 | 20 | 3 | 44 → 48 | 79 → 93 | 1 → 1 | 52 → 53 | 23/12 12:13 |
| [navidrome](../../examples/navidrome/) | 997 | 157 | 21 | 29 → 111 | 87 → 152 | 2 → 6 | 24 → 34 | 23/12 12:13 |
| [microbin](../../examples/microbin/) | 62 | 87 | 6 | 26 → 31 | 13 → 18 | 2 → 2 | 22 → 33 | 23/12 12:13 |
| [memos](../../examples/memos/) | 445 | 87 | 22 | 51 → 126 | 34 → 70 | 3 → 8 | 45 → 47 | 23/12 12:13 |
| [mantine](../../examples/mantine/) | 321 | 134 | 69 | 10 → 35 | 61 → 79 | 15 → 22 | 4 → 22 | 23/12 12:13 |
| [locust](../../examples/locust/) | 359 | 57 | 22 | 21 → 43 | 61 → 139 | 3 → 11 | 14 → 18 | 23/12 12:13 |
| [localsend](../../examples/localsend/) | 201 | 37 | 28 | 54 → 74 | 102 → 137 | 17 → 20 | 66 → 68 | 23/12 12:13 |
| [lobsters](../../examples/lobsters/) | 228 | 83 | 14 | 97 → 126 | 34 → 63 | 1 → 6 | 46 → 46 | 23/12 12:13 |
| [lldap](../../examples/lldap/) | 166 | 36 | 0 | 63 → 63 | 77 → 77 | 4 → 4 | 48 → 48 | 23/12 12:13 |
| [lively](../../examples/lively/) | 339 | 134 | 13 | 8 → 53 | 16 → 49 | 0 → 0 | 19 → 28 | 23/12 12:13 |
| [litestar-fullstack](../../examples/litestar-fullstack/) | 405 | 132 | 30 | 24 → 56 | 75 → 98 | 4 → 8 | 22 → 29 | 23/12 12:13 |
| [linkwarden](../../examples/linkwarden/) | 782 | 110 | 17 | 19 → 43 | 95 → 108 | 5 → 7 | 40 → 41 | 23/12 12:13 |
| [koa](../../examples/koa/) | 134 | 26 | 3 | 4 → 19 | 6 → 12 | 1 → 1 | 4 → 12 | 23/12 12:13 |
| [kdash](../../examples/kdash/) | 319 | 94 | 9 | 27 → 48 | 33 → 93 | 5 → 19 | 11 → 12 | 23/12 12:13 |
| [karakeep](../../examples/karakeep/) | 1244 | 279 | 29 | 19 → 88 | 115 → 158 | 10 → 16 | 47 → 52 | 23/12 12:13 |
| [jhipster-sample](../../examples/jhipster-sample/) | 235 | 50 | 18 | 51 → 67 | 71 → 83 | 0 → 0 | 46 → 43 | 23/12 12:13 |
| [jellyfin-ios](../../examples/jellyfin-ios/) | 73 | 22 | 14 | 38 → 41 | 22 → 27 | 1 → 2 | 45 → 46 | 23/12 12:13 |
| [jellyfin](../../examples/jellyfin/) | 249 | 212 | 23 | 91 → 138 | 63 → 68 | 2 → 5 | 42 → 53 | 23/12 12:13 |
| [jasontaylor-cleanarchitecture](../../examples/jasontaylor-cleanarchitecture/) | 97 | 72 | 31 | 40 → 41 | 56 → 66 | 1 → 1 | 75 → 67 | 23/12 12:13 |
| [iced-lib](../../examples/iced-lib/) | 328 | 192 | 11 | 4 → 46 | 27 → 67 | 1 → 1 | 5 → 20 | 23/12 12:13 |
| [voting-app](../../examples/voting-app/) | 16 | 2 | 3 | 16 → 16 | 27 → 30 | 0 → 5 | 51 → 51 | 23/12 12:12 |
| [hexapod-simulator](../../examples/hexapod-simulator/) | 4 | 4 | 0 | 11 → 11 | 9 → 9 | 0 → 0 | 24 → 26 | 23/12 12:12 |
| [graphiql](../../examples/graphiql/) | 273 | 185 | 20 | 21 → 67 | 148 → 158 | 5 → 7 | 54 → 69 | 23/12 12:12 |
| [gotify](../../examples/gotify/) | 212 | 92 | 22 | 23 → 40 | 41 → 48 | 1 → 3 | 23 → 17 | 23/12 12:12 |
| [gorm](../../examples/gorm/) | 305 | 52 | 17 | 6 → 43 | 15 → 23 | 0 → 1 | 9 → 17 | 23/12 12:12 |
| [glances](../../examples/glances/) | 459 | 106 | 22 | 22 → 49 | 58 → 104 | 3 → 4 | 11 → 12 | 23/12 12:12 |
| [git-tui](../../examples/git-tui/) | 1 | 7 | 0 | 6 → 6 | 12 → 12 | 2 → 2 | 8 → 8 | 23/12 12:12 |
| [gh-dash](../../examples/gh-dash/) | 301 | 31 | 9 | 6 → 35 | 37 → 43 | 1 → 2 | 8 → 17 | 23/12 12:12 |
| [frogmouth](../../examples/frogmouth/) | 78 | 42 | 9 | 19 → 28 | 12 → 20 | 0 → 0 | 17 → 17 | 23/12 12:12 |
| [flameshot](../../examples/flameshot/) | 141 | 49 | 16 | 17 → 24 | 37 → 98 | 2 → 3 | 26 → 30 | 23/12 12:12 |
| [fiber-go-template](../../examples/fiber-go-template/) | 48 | 70 | 8 | 21 → 24 | 25 → 29 | 0 → 0 | 40 → 47 | 23/12 12:12 |
| [fastify-demo](../../examples/fastify-demo/) | 78 | 55 | 16 | 18 → 32 | 20 → 20 | 0 → 0 | 22 → 23 | 23/12 12:12 |
| [express](../../examples/express/) | 141 | 53 | 35 | 18 → 43 | 39 → 42 | 1 → 1 | 18 → 25 | 23/12 12:12 |
| [eshop-support](../../examples/eshop-support/) | 133 | 92 | 11 | 23 → 25 | 36 → 39 | 0 → 0 | 24 → 34 | 23/12 12:12 |
| [elk](../../examples/elk/) | 120 | 47 | 13 | 44 → 104 | 37 → 49 | 1 → 6 | 51 → 58 | 23/12 12:12 |
| [elia](../../examples/elia/) | 48 | 14 | 6 | 16 → 22 | 8 → 17 | 0 → 0 | 22 → 25 | 23/12 12:12 |
| [supersonic](../../examples/supersonic/) | 18 | 6 | 1 | 24 → 24 | 55 → 56 | 1 → 1 | 22 → 23 | 23/12 12:11 |
| [spring-boot-admin](../../examples/spring-boot-admin/) | 85 | 9 | 1 | 20 → 20 | 67 → 67 | 10 → 10 | 13 → 13 | 23/12 12:11 |
| [screentogif](../../examples/screentogif/) | 54 | 28 | 10 | 21 → 24 | 13 → 23 | 0 → 0 | 27 → 29 | 23/12 12:11 |
| [requests](../../examples/requests/) | 98 | 6 | 3 | 3 → 8 | 9 → 43 | 3 → 3 | 3 → 3 | 23/12 12:11 |
| [pdfsam](../../examples/pdfsam/) | 41 | 3 | 11 | 20 → 20 | 40 → 40 | 1 → 1 | 25 → 26 | 23/12 12:11 |
| [openfga](../../examples/openfga/) | 234 | 8 | 1 | 26 → 27 | 38 → 38 | 4 → 4 | 22 → 22 | 23/12 12:11 |
| [nowinandroid](../../examples/nowinandroid/) | 16 | 38 | 0 | 23 → 23 | 37 → 37 | 2 → 2 | 27 → 28 | 23/12 12:11 |
| [ionic-react-conference](../../examples/ionic-react-conference/) | 11 | 3 | 0 | 4 → 6 | 23 → 23 | 0 → 0 | 7 → 9 | 23/12 12:11 |
| [got](../../examples/got/) | 285 | 4 | 3 | 19 → 21 | 8 → 9 | 1 → 1 | 17 → 15 | 23/12 12:11 |
| [gin](../../examples/gin/) | 26 | 4 | 2 | 17 → 17 | 7 → 8 | 1 → 1 | 22 → 21 | 23/12 12:11 |
| [full-stack-fastapi](../../examples/full-stack-fastapi/) | 27 | 13 | 1 | 45 → 45 | 53 → 53 | 2 → 2 | 51 → 51 | 23/12 12:11 |
| [ecopaste](../../examples/ecopaste/) | 127 | 2 | 4 | 8 → 8 | 22 → 24 | 8 → 5 | 8 → 8 | 23/12 12:11 |
| [clap](../../examples/clap/) | 80 | 7 | 2 | 16 → 16 | 42 → 43 | 1 → 2 | 27 → 27 | 23/12 12:11 |
| [biff](../../examples/biff/) | 3 | 4 | 0 | 21 → 21 | 39 → 39 | 3 → 3 | 28 → 28 | 23/12 12:11 |
| [axum](../../examples/axum/) | 423 | 6 | 70 | 9 → 10 | 81 → 82 | 1 → 1 | 12 → 11 | 23/12 12:11 |
| [sveltekit-realworld](../../examples/sveltekit-realworld/) | 3 | 8 | 0 | 22 → 22 | 5 → 5 | 0 → 0 | 26 → 28 | 23/12 12:10 |
| [spring-petclinic](../../examples/spring-petclinic/) | 26 | 4 | 2 | 21 → 21 | 34 → 35 | 1 → 1 | 46 → 47 | 23/12 12:10 |
| [simplenote-electron](../../examples/simplenote-electron/) | 44 | 0 | 0 | 24 → 26 | 42 → 48 | 1 → 1 | 20 → 20 | 23/12 12:10 |
| [ripgrep](../../examples/ripgrep/) | 38 | 3 | 1 | 9 → 9 | 36 → 57 | 5 → 5 | 9 → 9 | 23/12 12:10 |
| [owncast](../../examples/owncast/) | 287 | 111 | 33 | 123 → 150 | 115 → 149 | 0 → 9 | 55 → 51 | 23/12 12:10 |
| [next-subscriptions](../../examples/next-subscriptions/) | 11 | 4 | 1 | 41 → 41 | 19 → 21 | 1 → 1 | 46 → 47 | 23/12 12:10 |
| [netbox](../../examples/netbox/) | 534 | 117 | 20 | 80 → 133 | 66 → 121 | 2 → 5 | 46 → 39 | 23/12 12:10 |
| [kuvasz](../../examples/kuvasz/) | 605 | 185 | 20 | 61 → 70 | 58 → 83 | 4 → 11 | 53 → 53 | 23/12 12:10 |
| [kotlinconf](../../examples/kotlinconf/) | 17 | 2 | 0 | 34 → 36 | 24 → 24 | 1 → 1 | 66 → 66 | 23/12 12:10 |
| [klaxon](../../examples/klaxon/) | 6 | 4 | 1 | 12 → 12 | 17 → 19 | 2 → 2 | 25 → 26 | 23/12 12:10 |
| [jjui](../../examples/jjui/) | 21 | 5 | 0 | 19 → 19 | 27 → 31 | 1 → 1 | 19 → 20 | 23/12 12:10 |
| [epic-stack](../../examples/epic-stack/) | 37 | 7 | 1 | 46 → 46 | 48 → 49 | 4 → 4 | 64 → 65 | 23/12 12:10 |
| [convertx](../../examples/convertx/) | 37 | 17 | 0 | 21 → 21 | 30 → 32 | 1 → 3 | 25 → 26 | 23/12 12:10 |
| [android-architecture](../../examples/android-architecture/) | 9 | 3 | 0 | 16 → 16 | 10 → 10 | 0 → 0 | 19 → 21 | 23/12 12:10 |
| [gin-vue-admin](../../examples/gin-vue-admin/) | 77 | 8 | 2 | 67 → 67 | 64 → 66 | 7 → 7 | 47 → 46 | 23/12 12:09 |
| [eartrumpet](../../examples/eartrumpet/) | 255 | 35 | 11 | 6 → 46 | 12 → 33 | 1 → 3 | 7 → 21 | 23/12 12:09 |
| [dokploy](../../examples/dokploy/) | 1097 | 265 | 226 | 18 → 102 | 93 → 129 | 12 → 22 | 29 → 38 | 23/12 12:09 |
| [docuseal](../../examples/docuseal/) | 285 | 71 | 14 | 72 → 94 | 36 → 40 | 1 → 1 | 48 → 56 | 23/12 12:09 |
| [ctfd](../../examples/ctfd/) | 685 | 182 | 30 | 56 → 74 | 44 → 61 | 1 → 2 | 49 → 40 | 23/12 12:09 |
| [bookstack](../../examples/bookstack/) | 421 | 145 | 52 | 86 → 115 | 57 → 82 | 0 → 0 | 49 → 52 | 23/12 12:09 |
| [betterdiscord-installer](../../examples/betterdiscord-installer/) | 59 | 51 | 17 | 13 → 18 | 33 → 40 | 1 → 1 | 20 → 16 | 23/12 12:09 |
| [beekeeper-studio](../../examples/beekeeper-studio/) | 571 | 148 | 39 | 13 → 47 | 88 → 128 | 12 → 17 | 17 → 26 | 23/12 12:09 |
| [bank-of-anthos](../../examples/bank-of-anthos/) | 345 | 96 | 53 | 26 → 41 | 69 → 141 | 9 → 50 | 50 → 47 | 23/12 12:08 |
| [ardalis-cleanarchitecture](../../examples/ardalis-cleanarchitecture/) | 136 | 156 | 20 | 52 → 56 | 61 → 96 | 3 → 4 | 52 → 59 | 23/12 12:08 |
| [apache-answer](../../examples/apache-answer/) | 573 | 95 | 31 | 23 → 81 | 43 → 41 | 5 → 7 | 16 → 20 | 23/12 12:08 |
| [actual](../../examples/actual/) | 316 | 157 | 35 | 99 → 139 | 169 → 214 | 16 → 25 | 68 → 78 | 23/12 12:08 |
| [sqlmodel](../../examples/sqlmodel/) | 147 | 8 | 3 | 4 → 8 | 15 → 29 | 3 → 3 | 2 → 4 | 23/12 12:07 |
| [reflex-chat](../../examples/reflex-chat/) | 4 | 2 | 0 | 5 → 5 | 7 → 7 | 0 → 0 | 18 → 19 | 23/12 12:07 |
| [radix-themes](../../examples/radix-themes/) | 28 | 4 | 3 | 3 → 6 | 20 → 31 | 1 → 2 | 3 → 3 | 23/12 12:07 |
| [pywebview-lib](../../examples/pywebview-lib/) | 44 | 3 | 0 | 13 → 14 | 25 → 25 | 2 → 2 | 17 → 17 | 23/12 12:07 |
| [neovide](../../examples/neovide/) | 94 | 1 | 2 | 3 → 7 | 21 → 27 | 10 → 12 | 4 → 3 | 23/12 12:07 |
| [listmonk](../../examples/listmonk/) | 69 | 8 | 1 | 28 → 28 | 44 → 52 | 12 → 12 | 30 → 30 | 23/12 12:07 |
| [gitui](../../examples/gitui/) | 96 | 3 | 2 | 3 → 6 | 26 → 54 | 1 → 11 | 5 → 6 | 23/12 12:07 |
| [flower](../../examples/flower/) | 60 | 11 | 0 | 27 → 27 | 17 → 40 | 2 → 2 | 12 → 13 | 23/12 12:07 |
| [electron-fiddle](../../examples/electron-fiddle/) | 299 | 6 | 5 | 4 → 9 | 17 → 41 | 2 → 4 | 7 → 5 | 23/12 12:07 |
| [documenso](../../examples/documenso/) | 648 | 138 | 20 | 95 → 126 | 107 → 135 | 11 → 23 | 63 → 69 | 23/12 12:07 |
| [youtube-downloader](../../examples/youtube-downloader/) | 14 | 0 | 1 | 16 → 16 | 10 → 11 | 2 → 2 | 16 → 16 | 23/12 12:06 |
| [nicegui-fastapi-template](../../examples/nicegui-fastapi-template/) | 14 | 9 | 0 | 9 → 10 | 6 → 6 | 0 → 0 | 4 → 5 | 23/12 12:06 |
| [mremoteng](../../examples/mremoteng/) | 329 | 54 | 19 | 13 → 41 | 27 → 53 | 1 → 6 | 21 → 32 | 23/12 12:06 |
| [lazygit](../../examples/lazygit/) | 604 | 42 | 8 | 3 → 106 | 27 → 87 | 1 → 4 | 4 → 19 | 23/12 12:06 |
| [hoppscotch](../../examples/hoppscotch/) | 862 | 271 | 72 | 52 → 72 | 177 → 227 | 4 → 12 | 87 → 94 | 23/12 12:06 |
| [clsx](../../examples/clsx/) | 3 | 6 | 1 | 6 → 6 | 6 → 6 | 0 → 0 | 6 → 7 | 23/12 12:06 |
| [caprine](../../examples/caprine/) | 6 | 4 | 1 | 23 → 23 | 21 → 24 | 1 → 1 | 27 → 28 | 23/12 12:06 |
| [ratatui-lib](../../examples/ratatui-lib/) | 656 | 132 | 15 | 3 → 34 | 13 → 118 | 1 → 1 | 3 → 22 | 23/12 12:05 |
| [mediamtx](../../examples/mediamtx/) | 254 | 28 | 9 | 25 → 26 | 30 → 74 | 3 → 9 | 16 → 16 | 23/12 12:05 |
| [chi](../../examples/chi/) | 7 | 1 | 0 | 16 → 16 | 22 → 24 | 0 → 0 | 30 → 31 | 23/12 12:05 |
| [bottom](../../examples/bottom/) | 39 | 3 | 1 | 11 → 11 | 36 → 37 | 8 → 9 | 15 → 14 | 23/12 12:05 |
| [bootzooka](../../examples/bootzooka/) | 60 | 6 | 0 | 22 → 22 | 36 → 36 | 1 → 1 | 29 → 30 | 23/12 12:05 |
| [beszel](../../examples/beszel/) | 264 | 73 | 25 | 32 → 50 | 63 → 97 | 3 → 16 | 24 → 27 | 23/12 12:05 |
| [bakerydemo](../../examples/bakerydemo/) | 1 | 17 | 0 | 30 → 30 | 41 → 41 | 0 → 0 | 47 → 48 | 23/12 12:05 |
| [asynqmon](../../examples/asynqmon/) | 7 | 3 | 2 | 23 → 24 | 36 → 37 | 2 → 2 | 22 → 22 | 23/12 12:05 |
| [primer-react](../../examples/primer-react/) | 429 | 82 | 17 | 6 → 37 | 68 → 100 | 8 → 8 | 5 → 31 | 23/12 12:04 |
| [ilspy](../../examples/ilspy/) | 510 | 79 | 18 | 8 → 65 | 61 → 109 | 3 → 3 | 8 → 18 | 23/12 12:04 |
| [htop](../../examples/htop/) | 185 | 67 | 14 | 14 → 41 | 37 → 74 | 2 → 2 | 14 → 15 | 23/12 12:04 |
| [bluesky-social-app](../../examples/bluesky-social-app/) | 614 | 127 | 38 | 25 → 83 | 91 → 135 | 7 → 14 | 47 → 57 | 23/12 12:04 |
| [atuin](../../examples/atuin/) | 392 | 85 | 20 | 68 → 75 | 90 → 126 | 6 → 15 | 43 → 46 | 23/12 12:04 |
| [tilt-example-microservices](../../examples/tilt-example-microservices/) | 29 | 32 | 15 | 6 → 9 | 20 → 18 | 0 → 0 | 19 → 19 | 23/12 12:02 |
| [streamlit-llm-examples](../../examples/streamlit-llm-examples/) | 26 | 26 | 10 | 10 → 12 | 8 → 9 | 0 → 0 | 21 → 25 | 23/12 12:02 |
| [spotify-player](../../examples/spotify-player/) | 180 | 62 | 14 | 16 → 36 | 34 → 49 | 3 → 4 | 22 → 19 | 23/12 12:02 |
| [semver](../../examples/semver/) | 31 | 27 | 15 | 12 → 19 | 14 → 18 | 0 → 0 | 24 → 18 | 23/12 12:02 |
| [nx-examples](../../examples/nx-examples/) | 78 | 60 | 21 | 11 → 14 | 40 → 43 | 3 → 3 | 18 → 33 | 23/12 12:02 |
| [normcap](../../examples/normcap/) | 396 | 37 | 10 | 4 → 31 | 15 → 86 | 5 → 10 | 4 → 17 | 23/12 12:02 |
| [lipgloss-lib](../../examples/lipgloss-lib/) | 241 | 24 | 8 | 3 → 24 | 6 → 47 | 1 → 1 | 3 → 21 | 23/12 12:02 |
| [gpg-tui](../../examples/gpg-tui/) | 316 | 34 | 8 | 3 → 40 | 18 → 59 | 3 → 4 | 5 → 8 | 23/12 12:02 |
| [zlib](../../examples/zlib/) | 217 | 70 | 12 | 24 → 40 | 55 → 110 | 0 → 0 | 33 → 44 | 23/12 12:01 |
| [winui-gallery](../../examples/winui-gallery/) | 251 | 39 | 8 | 4 → 42 | 20 → 43 | 1 → 6 | 4 → 21 | 23/12 12:01 |
| [posting](../../examples/posting/) | 533 | 53 | 19 | 18 → 59 | 41 → 67 | 2 → 2 | 26 → 27 | 23/12 12:01 |
| [ctk-theme-builder](../../examples/ctk-theme-builder/) | 90 | 55 | 8 | 26 → 47 | 27 → 45 | 2 → 2 | 23 → 25 | 23/12 12:01 |
| [javapoet](../../examples/javapoet/) | 19 | 19 | 8 | 7 → 16 | 6 → 4 | 2 → 2 | 17 → 17 | 23/12 12:00 |
| [ionic-conference](../../examples/ionic-conference/) | 65 | 41 | 8 | 22 → 27 | 26 → 29 | 0 → 0 | 29 → 38 | 23/12 12:00 |
| [indicatif](../../examples/indicatif/) | 139 | 24 | 1 | 3 → 26 | 5 → 28 | 0 → 0 | 4 → 15 | 23/12 12:00 |
| [echo](../../examples/echo/) | 127 | 31 | 6 | 11 → 38 | 17 → 23 | 0 → 0 | 18 → 20 | 23/12 12:00 |
| [btop](../../examples/btop/) | 148 | 59 | 15 | 11 → 31 | 22 → 76 | 0 → 0 | 18 → 21 | 23/12 12:00 |
| [zls](../../examples/zls/) | 132 | 33 | 22 | 15 → 29 | 17 → 28 | 1 → 2 | 19 → 15 | 23/12 11:59 |
| [mitmproxy](../../examples/mitmproxy/) | 538 | 119 | 28 | 11 → 51 | 33 → 86 | 2 → 17 | 25 → 36 | 23/12 11:59 |
| [healthchecks](../../examples/healthchecks/) | 200 | 70 | 7 | 115 → 123 | 38 → 55 | 1 → 1 | 39 → 39 | 23/12 11:59 |
| [zustand](../../examples/zustand/) | 242 | 45 | 18 | 7 → 42 | 25 → 44 | 3 → 3 | 6 → 15 | 23/12 11:57 |
| [ora](../../examples/ora/) | 19 | 21 | 3 | 10 → 17 | 4 → 7 | 0 → 0 | 14 → 15 | 23/12 11:57 |
| [leptos-start-axum](../../examples/leptos-start-axum/) | 21 | 20 | 8 | 10 → 12 | 13 → 13 | 0 → 0 | 18 → 21 | 23/12 11:57 |
| [k9s](../../examples/k9s/) | 597 | 45 | 7 | 5 → 72 | 12 → 48 | 1 → 3 | 6 → 22 | 23/12 11:57 |
| [fastapi-forge](../../examples/fastapi-forge/) | 65 | 37 | 22 | 12 → 15 | 24 → 27 | 1 → 1 | 26 → 24 | 23/12 11:57 |
| [customtkinter-lib](../../examples/customtkinter-lib/) | 216 | 27 | 27 | 9 → 32 | 11 → 47 | 1 → 1 | 9 → 11 | 23/12 11:57 |
| [bubbletea-lib](../../examples/bubbletea-lib/) | 174 | 27 | 17 | 8 → 31 | 14 → 32 | 1 → 2 | 10 → 20 | 23/12 11:57 |
| [astro-paper](../../examples/astro-paper/) | 60 | 33 | 8 | 24 → 31 | 14 → 16 | 0 → 0 | 40 → 42 | 23/12 11:57 |
| [dex](../../examples/dex/) | 786 | 71 | 15 | 28 → 40 | 53 → 97 | 1 → 5 | 26 → 27 | 23/12 11:56 |
| [subtitleedit](../../examples/subtitleedit/) | 852 | 59 | 10 | 7 → 94 | 25 → 97 | 4 → 4 | 4 → 25 | 23/12 11:55 |
| [streamlit-uber-pickups](../../examples/streamlit-uber-pickups/) | 8 | 13 | 6 | 3 → 4 | 6 → 4 | 0 → 0 | 16 → 17 | 23/12 11:55 |
| [gum](../../examples/gum/) | 317 | 27 | 11 | 4 → 28 | 10 → 57 | 1 → 2 | 5 → 14 | 23/12 11:55 |
| [fd](../../examples/fd/) | 158 | 29 | 2 | 3 → 20 | 12 → 34 | 1 → 5 | 4 → 15 | 23/12 11:55 |
| [superfile](../../examples/superfile/) | 426 | 35 | 3 | 2 → 63 | 18 → 65 | 0 → 2 | 3 → 20 | 23/12 11:54 |
| [pyfa](../../examples/pyfa/) | 287 | 56 | 15 | 8 → 55 | 18 → 42 | 2 → 2 | 4 → 12 | 23/12 11:54 |
| [mall](../../examples/mall/) | 168 | 59 | 9 | 73 → 120 | 36 → 48 | 0 → 0 | 56 → 66 | 23/12 11:54 |
| [ink-lib](../../examples/ink-lib/) | 253 | 32 | 4 | 6 → 21 | 8 → 15 | 0 → 0 | 5 → 11 | 23/12 11:54 |
| [codex-monitor](../../examples/codex-monitor/) | 482 | 330 | 281 | 31 → 58 | 40 → 56 | 1 → 2 | 17 → 29 | 23/12 11:54 |
| [responsively-app](../../examples/responsively-app/) | 435 | 50 | 15 | 3 → 75 | 30 → 51 | 2 → 4 | 5 → 14 | 23/12 11:50 |
| [qwik-city-movies](../../examples/qwik-city-movies/) | 18 | 27 | 9 | 12 → 16 | 12 → 13 | 1 → 2 | 29 → 30 | 23/12 11:50 |
| [postgrest](../../examples/postgrest/) | 289 | 109 | 15 | 24 → 39 | 50 → 105 | 11 → 17 | 18 → 18 | 23/12 11:50 |
| [monitorcontrol](../../examples/monitorcontrol/) | 85 | 44 | 6 | 16 → 27 | 5 → 7 | 0 → 0 | 19 → 20 | 23/12 11:50 |
| [microblog](../../examples/microblog/) | 18 | 59 | 13 | 46 → 47 | 18 → 18 | 0 → 0 | 48 → 43 | 23/12 11:50 |
| [ladle](../../examples/ladle/) | 262 | 126 | 12 | 8 → 29 | 102 → 114 | 4 → 6 | 5 → 22 | 23/12 11:50 |
| [ice-macos](../../examples/ice-macos/) | 81 | 24 | 9 | 15 → 24 | 5 → 6 | 0 → 0 | 18 → 26 | 23/12 11:50 |
| [czkawka](../../examples/czkawka/) | 394 | 62 | 24 | 22 → 75 | 63 → 169 | 8 → 8 | 22 → 34 | 23/12 11:50 |
| [bandwhich](../../examples/bandwhich/) | 65 | 39 | 16 | 9 → 17 | 23 → 39 | 3 → 3 | 12 → 11 | 23/12 11:50 |
| [sharex](../../examples/sharex/) | 588 | 98 | 29 | 8 → 71 | 15 → 22 | 2 → 2 | 10 → 18 | 23/12 11:49 |
| [flow-launcher](../../examples/flow-launcher/) | 539 | 86 | 38 | 9 → 61 | 41 → 67 | 15 → 19 | 8 → 27 | 23/12 11:49 |
| [transmission](../../examples/transmission/) | 422 | 124 | 37 | 25 → 55 | 44 → 155 | 1 → 1 | 30 → 38 | 23/12 11:48 |
| [tqdm](../../examples/tqdm/) | 336 | 32 | 11 | 5 → 37 | 20 → 75 | 7 → 14 | 4 → 22 | 23/12 11:48 |
| [peopleinspace](../../examples/peopleinspace/) | 63 | 48 | 3 | 21 → 23 | 44 → 54 | 2 → 2 | 62 → 70 | 23/12 11:48 |
| [hono](../../examples/hono/) | 396 | 80 | 24 | 21 → 43 | 57 → 87 | 5 → 8 | 32 → 31 | 23/12 11:48 |
| [blueprint](../../examples/blueprint/) | 208 | 106 | 28 | 21 → 48 | 122 → 183 | 4 → 4 | 39 → 50 | 23/12 11:48 |
| [workbench-gtk](../../examples/workbench-gtk/) | 195 | 77 | 9 | 23 → 45 | 34 → 61 | 1 → 2 | 26 → 32 | 23/12 11:47 |
| [tinyxml2](../../examples/tinyxml2/) | 55 | 46 | 21 | 12 → 19 | 34 → 40 | 0 → 1 | 19 → 16 | 23/12 11:46 |
| [seal-android](../../examples/seal-android/) | 93 | 45 | 13 | 22 → 40 | 11 → 11 | 1 → 0 | 13 → 19 | 23/12 11:46 |
| [gui-for-singbox](../../examples/gui-for-singbox/) | 325 | 35 | 13 | 6 → 55 | 15 → 23 | 2 → 3 | 8 → 20 | 23/12 11:46 |
| [glow](../../examples/glow/) | 219 | 42 | 7 | 6 → 32 | 13 → 36 | 1 → 1 | 5 → 12 | 23/12 11:46 |
| [dialect](../../examples/dialect/) | 99 | 46 | 10 | 23 → 48 | 17 → 23 | 0 → 0 | 14 → 16 | 23/12 11:46 |
| [chalk](../../examples/chalk/) | 27 | 28 | 6 | 7 → 10 | 3 → 7 | 0 → 0 | 14 → 16 | 23/12 11:45 |

## In corso

Nessuno.

## Da iniziare

Nessuno.
