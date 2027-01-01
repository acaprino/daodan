# Comparing two lists of modules by meaning

You compare lists of the modules of one software project by meaning. People who did not talk to each other wrote them. You do not know who
wrote which, and it does not matter.

Each page (`<name>.md`) holds one pair of lists. One of the two can come back in more than one page: judge each pair by itself, and give the
same verdict to the same question. Do not open `key.json`, `lists/` or `results/`. When two sentences leave you in doubt about what a module
covers, you may read the source of the project. Never run it.

A module is one responsibility of the software with all the code that carries it out, wherever that code is. Each list has top modules
(`A1`, `B1`) and, indented, the parts inside some of them (`A1.1`).

Give every entry of both lists, top module or part, one verdict about the other list of the same page:

- `same`: one entry of the other list, at the top or indented, is the same responsibility. A person of the project would say it is one module
  under two names, though one sentence says a little more or less.
- `parts`: no single entry is the same, but two or more entries of the other list together make it up, and each is a part of it.
- `inside`: it is only a part of a bigger entry of the other list, and no entry there is that part itself.
- `none`: the other list does not have it, or only touches it.

Compare what the modules do, never the likeness of the names. When two verdicts fit, take the first in the order above only if you would
defend it before the person who maintains the project.

Beside each page write `<name>.verdict.json`, with one object for every entry of both lists. `with` holds the entries of the other list that
the verdict rests on, and is empty for `none`:

```json
{"verdicts": [{"id": "A1", "verdict": "same", "with": ["B3"]}, {"id": "B1", "verdict": "inside", "with": ["A4"]}]}
```

Judge by reading, never with a program that compares words. `measure.py keep <folder>` refuses a file that misses an entry or names one that
is not there.
