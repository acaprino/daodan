# Riconoscimento dello stack e lettura dei manifest

## Contesto

Nel disegno del 21 novembre il riconoscimento delle lingue spettava a go-enry. Daodan scartava dal risultato di Stack Analyser le tecnologie riconosciute soltanto dall'estensione. Il 27 novembre `list_files` ha assunto il rilevamento dei linguaggi e `recognize_stack` è diventato un ingresso di `find_modules`. Il filtro ha così impedito la lettura di manifest già inventariati. Su 37 casi con un manifest Python, sei hanno saltato il lettore e due hanno perso un comando dichiarato. [Spec del 21 novembre](https://github.com/acaprino/daodan/blob/96d4dc12c/docs/specs/2026-11-21-stack-dal-fork.md#L81) · [Misura](../../benchmarks/box-context/README.md)

## Decisione del 6 dicembre 2026

Stack Analyser riconosce le tecnologie. Quando comunica un'estensione e una cartella, Daodan associa il risultato a un file corrispondente dell'inventario in quella cartella. Il file deve rientrare nel perimetro di analisi e la classificazione del suo contenuto deve essere compatibile con l'estensione. Il percorso permette di attribuire la tecnologia al modulo che lo contiene.

La presenza di un manifest nell'inventario basta a giustificare la lettura delle dichiarazioni che contiene. Per il packaging Python, `python-build` legge i manifest supportati anche quando nel risultato dello stack manca `python`. Il classificatore riceve i nomi degli avvii dichiarati e la pre-mappa ne conserva la provenienza. Lo stack continua a selezionare gli strumenti elencati in `build-tools.json`.
