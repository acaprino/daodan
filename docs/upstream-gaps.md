# Strumenti ufficiali: buchi a monte e cosa ne fa Daodan

Due note del 16 novembre 2026 su occorrenze che un indicizzatore SCIP non scrive, con lo stato a monte del 9 dicembre e i [testi pronti per contribuire](#contributo). In una Daodan dichiara il buco, nell'altra costruisce l'indicizzatore dal fork del proprietario che porta la correzione. Dal 9 dicembre il registro ha anche una riga per Noir, lo scanner di rotte, che non è un indicizzatore SCIP ma è uno strumento ufficiale con un difetto misurato. Le versioni in uso sono in [`codebase-map-linguaggi.md`](plugins/codebase-map-linguaggi.md).

## Registro dei fork e dei buchi

Una riga per ogni differenza fra lo strumento ufficiale e quello che Daodan usa. Si ricontrolla a ogni rilascio dello strumento e comunque una volta al mese; chi controlla aggiorna la data.

| Strumento | Che cosa manca | Che cosa fa Daodan | A monte | Ultimo controllo | Si toglie quando |
| --- | --- | --- | --- | --- | --- |
| Specfy stack-analyser | Le dipendenze dichiarate non coprono gli import delle librerie GUI Python, fra cui Tkinter della libreria standard | Il fork legge gli import dall’albero sintattico e indica file e riga. Verificato su IDLE, CustomTkinter e Fluent-M3U8 | [Release del fork 1.27.6-daodan.10](https://github.com/acaprino/stack-analyzer-daodan/releases/tag/v1.27.6-daodan.10) | 11 dicembre 2026 | Un rilascio a monte riconosce questi import anche senza manifest e ne indica la posizione |
| [scip-clang v0.4.1](#scip-clang) | I simboli dichiarati in un blocco `extern "C"` | Buco dichiarato (`EXTERN_C` in `daodan/core/indexers/clang.py`) | Issue [#544](https://github.com/sourcegraph/scip-clang/issues/544), PR [#548](https://github.com/sourcegraph/scip-clang/pull/548) di un terzo: aperta, nostro commento del 9 dicembre | 9 dicembre 2026: non unita, assente da v0.4.3 | Un rilascio contiene la #548 |
| scip-clang v0.4.1 | Il genere dei simboli: `SymbolInformation.kind` è sempre 0 | Buco aggirato: il genere si legge dal suffisso del descrittore SCIP (`code_graph.node_kind`) e un tipo definito solo in file C è un valore (`classify` in `daodan/core/indexers/clang.py`, `T2.B.20`). Un `typedef` C++ usato in un cast resta chiamabile | Nessuna issue e nessuna PR (ricerche «kind SymbolInformation», «symbol kind», «UnspecifiedKind»); nostra issue non ancora aperta | 9 dicembre 2026: su `main` né `indexer/Indexer.cc` né `SymbolFormatter.cc` scrivono il `kind`; l'ultimo rilascio è v0.4.3 | Un rilascio scrive il `kind`: si legge quello |
| [scip-dotnet 0.2.16](#scip-dotnet) | I nomi con argomenti di tipo | Fork del proprietario: ramo `daodan-0.2.16` di `acaprino/scip-dotnet`, commit `35d118a0e6d3` (`COMMIT` in `daodan/core/indexers/csharp.py`) | PR [#138](https://github.com/sourcegraph/scip-dotnet/pull/138) di un terzo: aperta, nostro commento del 9 dicembre | 9 dicembre 2026: non unita, nessuna revisione; su `main` mancano `VisitGenericName` e `CandidateSymbols` | Un rilascio contiene la #138 e la #140 |
| [scip-dotnet 0.2.16](#scip-dotnet) | I gruppi di metodi passati come `Delegate` | Lo stesso commit del fork | PR [#140](https://github.com/sourcegraph/scip-dotnet/pull/140) del proprietario, dal ramo `method-group-candidate` di `acaprino/scip-dotnet`, aperta il 9 dicembre | 9 dicembre 2026: aperta, nessuna revisione | Come sopra |
| [Noir 1.5.0](#noir) | Il prefisso di un router di Express montato con `app.use("/api", apiRouter)`, quando le rotte le registra una funzione di un altro file che riceve il router come argomento: 312 rotte di `anything-llm` senza `/api` | Niente: la rotta resta con il percorso di Noir. Nessuna patch e nessuna lacuna nel prodotto (il perché è nella nota) | Nessuna issue nostra. Su `main`, dopo v1.5.0, correzioni vicine non rilasciate (fra le altre PR [#3587](https://github.com/owasp-noir/noir/pull/3587) e [#3612](https://github.com/owasp-noir/noir/pull/3612)): non provato se coprono questo caso | 9 dicembre 2026: v1.5.0 (2 novembre) è l'ultimo rilascio | Un rilascio di Noir dà il prefisso su `anything-llm`; se dopo quel rilascio manca ancora, si apre la issue a monte |
| Renovate 44.239.1 | Il pnpm di un `pnpm-lock.yaml` senza `packageManager`: l'estrazione (`--dry-run=extract`) ricava dal formato del lockfile il vincolo di npm e di Yarn (`extractedConstraints`, `extract/post/locked-versions.ts`), quello di pnpm solo quando Renovate riscrive un lockfile (`getConstraintFromLockFile`, `extract/pnpm.ts`) | Tabella scritta a mano, una riga (`PNPM_LOCKS` in `daodan/core/preparation/`: formato 6 → pnpm 8, default di corepack per quel restore); misura in `benchmarks/pnpm-version` | Nessuna issue nostra, e le esistenti non sono state cercate: da proporre che l'estrazione riporti `extractedConstraints.pnpm` | 9 dicembre 2026: letto il sorgente al tag 44.239.1 | L'estrazione di un rilascio riporta il vincolo di pnpm dal lockfile: Daodan lo legge da lì e toglie `PNPM_LOCKS` |
| Next.js < 16.5.0 | Il numero dei processi della build segue `os.cpus()`, le CPU della macchina, e non quelle date al passo (`experimental.cpus` in `dist/server/config-shared.js`): 19 processi in 10 GB per il sito di chakra-ui, chiusi dal kernel | Regola per versione dell'esperto Node (`VERSION_RULES` in `daodan/core/preparation/node.py`): per un modulo con `next` in quell'intervallo il passo imposta `CIRCLE_NODE_TOTAL` alle CPU date più una, la variabile che lo stesso file legge prima di `os.cpus()` | Corretto a monte: dalla 16.5.0 Next.js conta `os.availableParallelism()`. Nessuna issue nostra | 11 dicembre 2026: letti i pacchetti pubblicati 14.0.0, 15.0.0, 16.0.0, 16.4.6 (`os.cpus()`), 16.5.0 e 16.5.1 (`availableParallelism`) | Mai: l'intervallo è chiuso e vale per i progetti fermi a quelle versioni. Si ricontrolla che una major nuova non torni a `os.cpus()` |

**Come si controlla.** Si legge lo stato delle PR e le note dell'ultimo rilascio. Per sapere se una correzione è nel codice senza fidarsi delle note: per scip-clang `LinkageSpecDecl` non è più nell'elenco dei casi non trattati di `indexer/SymbolFormatter.cc`; per scip-dotnet `ScipDotnet/ScipCSharpSyntaxWalker.cs` ha `VisitGenericName` e legge `CandidateSymbols`. Per Noir si rifà la corsa di `anything-llm` (sotto) con il rilascio nuovo e si contano le rotte che cominciano con `/api`.

**Come si passa al rilascio ufficiale.** scip-clang: si porta la versione in `clang.py` al rilascio con la correzione e si toglie `EXTERN_C` con il suo test. scip-dotnet: si portano `VERSION`, `COMMIT` e l'indirizzo e l'hash di `SOURCE` in `csharp.py` al rilascio ufficiale (`sourcegraph/scip-dotnet`), e il ramo del fork si cancella; se il rilascio contiene una sola delle due correzioni, il fork riparte da quel rilascio con l'altra sola. In entrambi i casi la prova è la misura su Modal che sta in questa nota (tinyxml2, eShop): gli stessi numeri senza la correzione nostra.

## Regole per versione: come si mantengono

Quando nasce un esperto o un launcher, o cambia lo strumento che lancia, prima di tutto si misura nel Kiri reale che cosa lo strumento vede: le CPU date al passo o quelle della macchina, la memoria del container o quella della macchina. La prova per Python e Node è `test_real_kiri_says_a_test_the_kernel_killed_at_the_memory_the_person_set` (`tests/test_codebase_map_dynamic_app.py`), e i numeri stanno in [`benchmarks/module-runtime`](../benchmarks/module-runtime/README.md) («Che cosa vede ogni strumento»). Il risultato si scrive nel file dell'esperto; uno strumento che conta la macchina riceve il suo parametro con una regola per versione, o una riga del registro come buco.

Una regola per versione di un esperto (`VERSION_RULES` nello specialista, AGENTS.md «Regole per versione degli esperti») ha una riga nel registro sopra. Quando esce un rilascio dello strumento, e comunque una volta al mese:

1. Si leggono le note del rilascio e, nel pacchetto pubblicato, il file che la riga nomina: il comportamento è quello della riga o è cambiato?
2. Se un rilascio lo corregge, l'intervallo della regola si chiude a quel rilascio (`<16.5.0`); se una versione nuova ci ricade, si aggiunge una riga con il suo intervallo.
3. Se il parametro che la regola imposta cambia nome o significato in un intervallo, la riga si divide: mai un parametro che la versione non legge.
4. Si rifà la misura che il benchmark della riga dichiara, su Modal, e si scrive il risultato lì.
5. Si aggiorna la data di «Ultimo controllo». Una regola si toglie solo quando il registro lo dice.

<a id="scip-clang"></a>

## scip-clang: i nomi dichiarati in `extern "C"`

**Verifica delle fonti:** 16 novembre 2026, scip-clang v0.4.1; occorrenze misurate su Modal (`tests/modal_pytest.py`).

- In C++ scip-clang v0.4.1 non scrive occorrenze per ciò che è dichiarato in un blocco `extern "C"`: le funzioni della libreria C (`printf`, `fopen`, `strlen`: glibc le dichiara in `__BEGIN_DECLS`) e il C del progetto. `SymbolFormatter::getContextSymbol` non tratta `LinkageSpecDecl` ("Pending: LinkageSpecDecl") e restituisce `nullopt`. Su tinyxml2 sono 91 chiamate.
- Upstream: issue [#544](https://github.com/sourcegraph/scip-clang/issues/544), correzione nella PR [#548](https://github.com/sourcegraph/scip-clang/pull/548) (aperta). Il cambiamento è di quattro righe: un `LinkageSpecDecl` è un contesto trasparente.
- Daodan non compila una scip-clang con la patch, perché costerebbe troppo a ogni utente: l'LLVM 21.1.8 di Bazel pesa 2,02 GB e servono circa 20 GB di disco e da 40 a 70 minuti su 8 core. Il buco resta dichiarato (`daodan/core/indexers/clang.py`, `EXTERN_C`). Quando esce un rilascio con #548, va adottato quello.
- Ricontrollato il 9 dicembre 2026. La issue #544 (10 settembre) è aperta e non ha commenti di persone; la PR #548 (12 ottobre, di un terzo, un commit) è aperta, senza revisioni né revisori. Su `main` al commit `f348afe` (7 dicembre) `getContextSymbol` elenca ancora `LinkageSpecDecl` fra i casi non trattati, e il ramo della PR si fonde in `main` senza conflitti (`git merge-tree`, nessuna build). L'ultimo rilascio è v0.4.3 (24 novembre), e le sue note non nominano la correzione. Niente da adottare. I manutentori uniscono altre PR in queste settimane (l'ultima il 7 dicembre).

<a id="scip-dotnet"></a>

## scip-dotnet: i nomi con argomenti di tipo e i gruppi di metodi

**Verifica delle fonti:** 16 novembre 2026. scip-dotnet 0.2.16 (tag `v0.2.16`, commit `fadd98aeb`) e il ramo `main`, dove `ScipCSharpSyntaxWalker.cs` è identico; Roslyn 5.3.0, quella di scip-dotnet 0.2.16. Le risposte di Roslyn e le occorrenze sono misurate su Modal (`tests/modal_pytest.py`), eShop al commit `913acea`. Nessuna issue di scip-dotnet tratta i due casi (ricerca del 16 novembre: "generic", "GenericName", "method group", "CandidateSymbols"). Il 9 dicembre 2026 la pagina dei rilasci di scip-dotnet su GitHub mostra come ultimo la v0.2.14, e nessuna nota di rilascio tocca i due casi; su `main` al commit `70ef63e` (30 novembre) la patch di Daodan si applica senza modifiche (`git apply --check`) e Roslyn è la 5.6.0, su cui i due casi non sono rimisurati.

**A monte, dal 28 novembre:** la PR [#138](https://github.com/sourcegraph/scip-dotnet/pull/138) di un terzo (aperta, un commit, nessuna revisione) aggiunge `VisitGenericName` e riporta un metodo costruito o ridotto alla sua definizione (`ReducedFrom`, `OriginalDefinition`). Copre il primo caso e un difetto che la patch di Daodan non tocca: `MethodDisambiguator` confronta il simbolo con i membri del suo tipo, un metodo costruito non ne eguaglia nessuno, e la chiamata riceve il simbolo del primo overload. Non legge i candidati: i gruppi di metodi passati come `Delegate` restano senza occorrenza.

### In breve

- `ScipCSharpSyntaxWalker` scrive un'occorrenza per ogni `IdentifierNameSyntax` e legge solo `GetSymbolInfo(node).Symbol`. Restano senza occorrenza i nomi con argomenti di tipo (`GenericNameSyntax`: `new List<Order>()`, `AddSingleton<A, B>()`) e i gruppi di metodi convertiti in `System.Delegate` (`app.MapGet("/items", GetItems)`), dove Roslyn non dà un simbolo ma il metodo come unico candidato.
- Su eShop i riferimenti di C# con risposta passano dall'84,7% al 92,1%: dei 966 nomi con argomenti di tipo senza occorrenza ne restano 55, degli altri 997 ne restano 911.
- Daodan costruisce scip-dotnet dal sorgente del fork del proprietario, che è il rilascio più la correzione (ramo `daodan-0.2.16` di `acaprino/scip-dotnet`, `daodan/core/indexers/csharp.py`), finché scip-dotnet non la integra. I testi per contribuire a monte sono [qui sotto](#contributo).

<a id="noir"></a>

## Noir: il prefisso di montaggio di Express

**Misura:** 9 dicembre 2026, Noir 1.5.0 nel container di Daodan su Modal, `anything-llm` al commit `593c0943` (`benchmarks/route-sources/README.md`, dati in `results/express.json`; la corsa si rifà dal commit `c2b1c175`).

- `server/index.js` crea `apiRouter`, lo monta con `app.use("/api", apiRouter)` e lo passa a una funzione per file (`systemEndpoints(apiRouter)`, e le altre). In `server/endpoints/system.js` la funzione è `function systemEndpoints(app)`, esportata per nome (`module.exports = { systemEndpoints }`), e registra le rotte sul parametro: `app.get("/ping", …)`.
- Noir 1.5.0 trova queste rotte e Daodan le lega alla stessa funzione che dava il lettore degli alberi, ma il percorso è senza `/api` su 312 rotte. Non è misurato se questo impedisce di unire la rotta alla chiamata del client che usa il percorso vero.
- Visto su un solo progetto. Su Hono (`documenso`) la stessa misura non dice quale dei due percorsi sia giusto per Noir.
- A monte, letto il 9 dicembre: l'ultimo rilascio è v1.5.0 (2 novembre). Dopo quella data `main` ha più correzioni sui prefissi di Express, fra cui «carry a mount prefix through an aggregator factory that hands on the router» (PR #3587, issue #3575) e «mark unread router mount prefixes as unresolved» (PR #3612). La prima segue un router passato a una funzione; dal codice letto pare risolvere solo l'export predefinito, e qui l'export è per nome. Nessuna prova fatta con un Noir costruito da `main`.
- Nessuna patch locale: Noir è un binario di Crystal scaricato dal rilascio, e una patch chiederebbe di compilarlo per ogni utente, a un costo non misurato; il caso è di un solo progetto («niente overfitting»). Nessuna lacuna nel prodotto: l'uscita di 1.5.0 non distingue un prefisso perso da un percorso senza prefisso. Con la PR #3612 un rilascio futuro potrebbe marcarlo, e allora Daodan lo legge.

<a id="contributo"></a>

### Contribuire a monte

Stato al 9 dicembre 2026: il proprietario ha pubblicato i commenti 1 e 3; la PR del punto 2 è pronta sul ramo `method-group-candidate` del fork `acaprino/scip-dotnet` e la apre il proprietario, perché la sessione che l'ha preparata non può scrivere sui repository di `sourcegraph`. Una PR con soli nomi generici duplicherebbe la #138: il contributo utile è sostenerla con la misura e proporre la parte che le manca.

**1. Commento sulla PR [sourcegraph/scip-dotnet#138](https://github.com/sourcegraph/scip-dotnet/pull/138)**

> We run scip-dotnet 0.2.16 with a local patch that adds the same `VisitGenericName`, so here is a measurement in support of this PR. On dotnet/eShop (commit 913acea), 966 names written with type arguments have no occurrence with 0.2.16 (`new List<Order>()`, `services.AddSingleton<IFoo, Foo>()`, `typeof(Handler<,>)`); with the override, plus a single-candidate fallback, 911 of them get one. With the whole patch, C# references that resolve go from 84.7% to 92.1% on that repository.
>
> One case this PR does not cover: a method group converted to `System.Delegate` (`app.MapGet("/items", GetItems)`) has no `SymbolInfo.Symbol`, only the method as its single candidate. I am opening a small separate PR for it; the same helper would serve `VisitGenericName` for a generic method group.

**2. PR su `sourcegraph/scip-dotnet`: i gruppi di metodi**

Title: `Index method groups converted to System.Delegate`

> A method group converted to `System.Delegate` through its natural type, the way ASP.NET Core minimal APIs take handlers (`app.MapGet("/items", GetItems)`), gets no occurrence: `SemanticModel.GetSymbolInfo` returns no `Symbol`, but `CandidateReason.OverloadResolutionFailure` with the method as the only candidate, although the code compiles. `VisitIdentifierName` passes `GetSymbolInfo(node).Symbol`, and `ScipDocumentIndexer.VisitOccurrence` drops a null symbol.
>
> This PR takes the bound symbol or, where binding picks none and names exactly one candidate, that candidate. Roslyn's IDE takes a candidate too (`SymbolInfoExtensions.GetAnySymbol`: `info.Symbol ?? info.CandidateSymbols.FirstOrDefault()`); taking it only when it is the only one leaves an ambiguous name without an occurrence.
>
> Measured on dotnet/eShop (commit 913acea) with scip-dotnet 0.2.16 and Roslyn 5.3.0: 86 names gain an occurrence, most of them minimal-API handlers such as `CatalogApi.GetAllItemsV1` and `OrdersApi.CancelOrderAsync`. Not re-measured on the Roslyn 5.6.0 that `main` uses now.
>
> Independent of #138 (names with type arguments); the helper takes a `SimpleNameSyntax` so that `VisitGenericName` can use it too.
>
> The snapshot input has a new case in `Expressions.cs`; the expected outputs are regenerated with `SCIP_UPDATE_SNAPSHOTS=true dotnet test` for net8.0, net9.0 and net10.0.

```diff
--- a/ScipDotnet/ScipCSharpSyntaxWalker.cs
+++ b/ScipDotnet/ScipCSharpSyntaxWalker.cs
@@ -22,12 +22,21 @@ public class ScipCSharpSyntaxWalker : CSharpSyntaxWalker
     {
         if (!node.IsVar)
         {
-            _scipDocumentIndexer.VisitOccurrence(_semanticModel.GetSymbolInfo(node).Symbol, node.GetLocation(), false);
+            _scipDocumentIndexer.VisitOccurrence(Referenced(node), node.GetLocation(), false);
         }
 
         base.VisitIdentifierName(node);
     }
 
+    // The symbol a name binds to or, where binding picks none and names exactly one candidate, that candidate:
+    // a method group converted to `System.Delegate` (`app.MapGet("/items", GetItems)`) has no symbol, and its
+    // method as the only candidate (CandidateReason.OverloadResolutionFailure), although the code compiles.
+    private ISymbol? Referenced(SimpleNameSyntax node)
+    {
+        var info = _semanticModel.GetSymbolInfo(node);
+        return info.Symbol ?? (info.CandidateSymbols.Length == 1 ? info.CandidateSymbols[0] : null);
+    }
+
     public override void VisitClassDeclaration(ClassDeclarationSyntax node)
     {
         _scipDocumentIndexer.VisitOccurrence(_semanticModel.GetDeclaredSymbol(node), node.Identifier.GetLocation(), true);
--- a/snapshots/input/syntax/Main/Expressions.cs
+++ b/snapshots/input/syntax/Main/Expressions.cs
@@ -337,4 +337,18 @@ public class Expressions
         var a = s is int.MaxValue;
         var d = s is nameof(a);
     }
+
+    void MethodGroupAsDelegate()
+    {
+        TakeDelegate(MethodGroupTarget);
+    }
+
+    void TakeDelegate(Delegate handler)
+    {
+    }
+
+    int MethodGroupTarget(int page)
+    {
+        return page;
+    }
 }
```

Provato nella CI del fork, non su questa macchina. Gli output attesi di `Expressions.cs` sono rigenerati per net8.0, net9.0 e net10.0: il gruppo di metodi riceve il riferimento a `Main/Expressions#MethodGroupTarget().`. Il controllo del formato passa. Resta rosso un solo test, `Snapshot("snapshots/input/syntax")` su `Packages.cs` e `Packages.vb` (mancano i riferimenti a DiffPlex), e fallisce allo stesso modo sul `main` non modificato (`70ef63e`), su tre sistemi e tre framework: è un guasto già a monte, non della correzione.

**3. Commento sulla PR [sourcegraph/scip-clang#548](https://github.com/sourcegraph/scip-clang/pull/548)** (o sulla issue #544)

> We hit #544 in a downstream tool that indexes C++ with scip-clang: on leethomason/tinyxml2, 91 call sites of functions declared inside `extern "C"` get no occurrence with v0.4.1 (the C library functions that glibc declares in `__BEGIN_DECLS`: `printf`, `fopen`, `strlen`). On `main` at f348afe (2026-12-07) `getContextSymbol` still lists `LinkageSpecDecl` among the unhandled contexts, and this branch still merges into `main` without conflicts. Is anything blocking a review?

### La correzione nel fork

La correzione con cui Daodan costruisce scip-dotnet sta nel fork del proprietario, non in una patch dentro Daodan (regola del proprietario, 10 dicembre 2026, `AGENTS.md`): ramo `daodan-0.2.16` di `acaprino/scip-dotnet`, commit `35d118a0e6d3` sopra il commit del rilascio 0.2.16 (`fadd98aeb`), un solo file cambiato (`ScipDotnet/ScipCSharpSyntaxWalker.cs`), i due casi insieme. A monte corrisponde alla PR #138 più la PR del punto 2. `csharp.py` prende l'archivio di quel commit, fissato per sha256 (`COMMIT`, `SOURCE`): il ramo resta finché Daodan lo usa.
