import type { AnalyserJson } from '../types/index.js';

export function cleanNestedSnapshot(pl: AnalyserJson): AnalyserJson {
  pl.id = '';
  pl.inComponent = '';

  for (const child of pl.childs) cleanNestedSnapshot(child);
  for (const edge of pl.edges) edge.target = '';

  return pl;
}

/** A Cargo.lock of this many crates, each of which needs all the others: far more links than packages. */
export function wovenCargo(count: number): string {
  const names = Array.from({ length: count }, (_, i) => `part-${i}`);
  return names
    .map((name) => {
      const needs = names.filter((other) => other !== name).map((other) => ` "${other}",\n`);
      return `[[package]]
name = "${name}"
version = "1.0.0"
source = "registry+https://github.com/rust-lang/crates.io-index"
dependencies = [
${needs.join('')}]
`;
    })
    .join('\n');
}
