# Changelog

One section per release, newest first: `## <version>` and what changed for whoever uses the app. The section of the
version the files hold is the release's notes on GitHub; the pull request into main is refused without it.

## 0.0.2

- Integrated Vago and Mukade CLI engines with MCP tool filtering and desktop bundling, plus live plan preview and progress graph in Analysis.
- Containerized scip-python and stylesheet analyzers via SandboxSession, upgraded Kiri to 0.3.2, and hardened protocol, secret handling, and host program resolution.
- Updated the viewer to Imago 0.0.5 and Sigrid 0.0.26, using Sigrid ResponseStream for engine answers and built-in Italian shell and UI words.

## 0.0.1

- The numbering starts again from 0.0.1: the earlier releases were withdrawn and their downloads are gone.
- The App has five views: Panoramica (the run at a glance: figures, how the relations are proved, the groups most relations
  go through, the flows, where the code is, languages and technologies), Analisi, Grafo, Codice (the files as a tree, the
  source of the one chosen read at the line an evidence, a symbol or a step of a flow names, and its outline) and Motore.
- Grafo: a small map of the whole graph, the perimeter and the face of the nodes behind one button, and every evidence,
  proof and flow a way to its line in Codice.
- Motore: the question and its answer are a conversation, with the operations the answer took and ready questions to start from.
- Mappa: the search, the natures and the view of the nodes on one row, with the face of the nodes and the small map in «Vista»;
  on a phone the whole map is in sight from the start, under two rows of controls.
- A flow chosen on Panoramica opens on Grafo with its details; Codice walks its steps one by one, even two at the same line,
  and offers only the files the run read. A file left out of the reading says why.
- Motore keeps every question of the run in view, and forgets them when another run is chosen.
- One name for each thing (relazioni, cartelle, informazioni mancanti) and one colour for each proof, on Panoramica as in the graph.
- The interface stands on Imago 0.0.3 and Sigrid 0.0.24; in Codice the source fills its pane and scrolls by itself.
