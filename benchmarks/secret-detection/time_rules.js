// The time of each entry of Secretlint's pattern rule alone, on every file of the corpus, in the pinned Secretlint's
// own engine: run by its executable as Bun (`BUN_BE_BUN=1 secretlint run time_rules.js ENTRIES OUT PROJECT...`).
// An entry runs on a file only when the file holds one of its keywords, as Secretlint 14.1.0 reads them (per file,
// ASCII case folded); one without keywords runs on every file. A file with a NUL byte is skipped, as Secretlint skips
// a binary file. An entry that took more than `LIMIT` ms on one file runs on no other: rule 16 has decided it.
// Writes, for each entry, its time in all, the files it ran on, its matches, and its slowest file with that time.
import { readFileSync, writeFileSync } from "node:fs";
import { execFileSync } from "node:child_process";

const LIMIT = 1000;
const [entriesPath, outPath, ...projects] = process.argv.slice(2);
const rules = JSON.parse(readFileSync(entriesPath, "utf8")).map((entry) => {
  const source = entry.patterns[0];
  const end = source.lastIndexOf("/");
  return { name: entry.name, expression: new RegExp(source.slice(1, end), "ug" + source.slice(end + 1)),
           keywords: (entry.keywords ?? []).map((word) => word.toLowerCase()),
           ms: 0, files: 0, matches: 0, slowest: 0, slowestFile: null };
});
for (const project of projects) {
  const listed = execFileSync("git", ["-C", project, "ls-files", "-z"], { maxBuffer: 1 << 30 }).toString();
  for (const name of listed.split("\0").filter(Boolean)) {
    let bytes;
    try { bytes = readFileSync(`${project}/${name}`); } catch { continue; }  // a folder, a link that leads nowhere
    if (bytes.includes(0)) continue;
    const text = bytes.toString("utf8");
    const lower = text.toLowerCase();
    for (const rule of rules) {
      if (rule.slowest > LIMIT) continue;
      if (rule.keywords.length && !rule.keywords.some((word) => lower.includes(word))) continue;
      const start = performance.now();
      rule.expression.lastIndex = 0;
      for (const _match of text.matchAll(rule.expression)) rule.matches++;
      const spent = performance.now() - start;
      rule.ms += spent;
      rule.files++;
      if (spent > rule.slowest) { rule.slowest = spent; rule.slowestFile = `${project}/${name}`; }
    }
  }
}
writeFileSync(outPath, JSON.stringify(rules.map(({ expression, keywords, ...rule }) => (
  { ...rule, ms: Math.round(rule.ms), slowest: Math.round(rule.slowest) })), null, 1) + "\n");
