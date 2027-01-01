"""The checker's pass over the project scip-python indexed (`python.py`), after it: what Pyright, over the same
environment, says of each member a file of the project reads (`x.y`), asked by its language server's hover at the
member's name. One JSON line each, `[path, line (1-based), column (UTF-16), kind, said]`: kind `Any` or `Unknown`
(the checker types the member so: only execution knows the value) or `bound` (the checker binds a declaration,
`said` its kind and name: `method format`), none when the hover says nothing. Standard library only; no project
code runs.

    python python_unbound.py <node> <pyright's langserver.index.js> <project folder> <its Python or -> > unbound.jsonl
"""
from __future__ import annotations

import ast
from contextlib import contextmanager
import json
import os
import re
import signal
import subprocess
import sys
from pathlib import Path

PROJECT_FILES = {"python": "*.py"}
SKIP = {".git", "node_modules", "__pycache__", ".venv", "venv", "site-packages"}  # folders that hold no project code
SAID = re.compile(r"^\((\w[\w ]*)\) (?:def )?([\w.]+)(?:\((?:.|\n)*\))?(?:: (.+))?")  # `(kind) name: type`, `(kind) def name(...)`


def kind(hover: str | None) -> tuple[str, str] | None:
    """`(kind, said)` of a hover's text at a member's name, None when it says nothing."""
    text = (hover or "").strip().removeprefix("```python").strip().split("\n```")[0]
    found = SAID.match(text)
    if not found:
        return None
    typed = (found.group(3) or "").strip()
    return (typed, "") if typed in ("Any", "Unknown") else ("bound", f"{found.group(1)} {found.group(2)}")


def members(source: str) -> list[tuple[int, int]]:
    """`(line, UTF-16 column)` of the name of each member the code reads, as written right after its dot, in
    order."""
    lines, found = source.split("\n"), set()
    for node in ast.walk(ast.parse(source)):
        if not isinstance(node, ast.Attribute) or node.end_lineno is None:
            continue
        data = lines[node.end_lineno - 1].encode("utf-8")
        begin = node.end_col_offset - len(node.attr.encode("utf-8"))
        if begin < 1 or data[begin:node.end_col_offset].decode("utf-8", "replace") != node.attr:
            continue
        found.add((node.end_lineno, len(data[:begin].decode("utf-8", "replace").encode("utf-16-le")) // 2))
    return sorted(found)


@contextmanager
def _deadline():
    """One timeout per window, even while the server sends unrelated notifications."""
    if not hasattr(signal, "alarm"):
        yield
        return
    signal.alarm(120)
    try:
        yield
    finally:
        signal.alarm(0)


class Server:
    """Pyright's language server over stdio, answering its configuration with `settings`."""

    def __init__(self, command: list[str], root: Path, settings: dict):
        self.process = subprocess.Popen(command, cwd=root, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                        stderr=subprocess.DEVNULL)
        self.settings, self.counter = settings, 0
        try:
            self.request("initialize", [{"processId": os.getpid(), "rootUri": root.as_uri(), "capabilities": {},
                                         "workspaceFolders": [{"uri": root.as_uri(), "name": root.name}]}])
            self.tell("initialized", {})
            self.tell("workspace/didChangeConfiguration", {"settings": settings})
        except BaseException:
            self.close()
            raise

    def _send(self, message: dict) -> None:
        body = json.dumps({"jsonrpc": "2.0", **message}).encode("utf-8")
        self.process.stdin.write(b"Content-Length: %d\r\n\r\n" % len(body) + body)
        self.process.stdin.flush()

    def _receive(self) -> dict:
        length = 0
        while True:
            header = self.process.stdout.readline()
            if not header:
                raise EOFError("the language server ended")
            header = header.decode("ascii").strip()
            if not header:
                break
            if header.lower().startswith("content-length:"):
                length = int(header.split(":", 1)[1])
        data = self.process.stdout.read(length)
        return json.loads(data)

    @_deadline()
    def tell(self, method: str, params: dict) -> None:
        self._send({"method": method, "params": params})

    @_deadline()
    def request(self, method: str, params: list[dict]) -> list:
        """Pipeline a bounded window of requests. The server may answer them in any order."""
        first = self.counter + 1
        for item in params:
            self.counter += 1
            self._send({"id": self.counter, "method": method, "params": item})
        results = {}
        while len(results) < len(params):
            message = self._receive()
            if "method" in message and "id" in message:  # the server's own request: its configuration, or none
                items = (message.get("params") or {}).get("items") or []
                result = [self.settings.get(item.get("section")) for item in items] \
                    if message["method"] == "workspace/configuration" else None
                self._send({"id": message["id"], "result": result})
            elif isinstance(ident := message.get("id"), int) and first <= ident <= self.counter:
                results[ident] = message.get("result")
        return [results[i] for i in range(first, self.counter + 1)]

    def close(self) -> None:
        self.process.kill()
        self.process.wait()
        self.process.stdin.close()
        self.process.stdout.close()


def _timeout(*_args):
    raise TimeoutError("Pyright did not answer the checker in time")


def main(node: str, langserver: str, folder: str, python: str) -> None:
    root = Path(folder).resolve()
    settings = {"python": {"pythonPath": python} if python != "-" else {}, "python.analysis": {}}
    server = Server([node, langserver, "--stdio"], root, settings)
    try:
        seen_dirs: set[tuple[int, int]] = set()
        for directory, names, files in os.walk(root, followlinks=True):  # the run's mirror links its folders
            try:
                stat_info = os.stat(directory)
            except OSError:
                names[:] = []
                continue
            dir_key = (stat_info.st_dev, stat_info.st_ino)
            if dir_key in seen_dirs:
                names[:] = []
                continue
            seen_dirs.add(dir_key)
            names[:] = sorted(name for name in names if name not in SKIP and not name.startswith("."))
            for name in sorted(files):
                if not name.endswith(".py"):
                    continue
                path = Path(directory) / name
                try:
                    source = path.read_text(encoding="utf-8")
                    sites = list(members(source))
                except (OSError, UnicodeError, SyntaxError, ValueError):
                    continue  # a file Python does not read: the snapshot says why
                if not sites:
                    continue
                uri, rel = path.as_uri(), path.relative_to(root).as_posix()
                server.tell("textDocument/didOpen", {"textDocument": {"uri": uri, "languageId": "python",
                                                                      "version": 1, "text": source}})
                lines = []
                for offset in range(0, len(sites), 16):
                    group = sites[offset:offset + 16]
                    requests = [{"textDocument": {"uri": uri}, "position": {"line": line - 1, "character": column}}
                                for line, column in group]
                    for (line, column), answer in zip(group, server.request("textDocument/hover", requests)):
                        contents = (answer or {}).get("contents") or {}
                        found = kind(contents.get("value") if isinstance(contents, dict) else str(contents))
                        if found:
                            lines.append(json.dumps([rel, line, column, *found]))
                server.tell("textDocument/didClose", {"textDocument": {"uri": uri}})
                if lines:
                    sys.stdout.write("\n".join(lines) + "\n")
                    sys.stdout.flush()  # a pass stopped at its limit keeps the files it ended
    finally:
        server.close()


if __name__ == "__main__":
    # The standalone checker runs in the Linux container. A stalled transport leaves the SCIP index
    # usable and is reported as checker_not_run by the enclosing script.
    signal.signal(signal.SIGALRM, _timeout)
    main(*sys.argv[1:5])
