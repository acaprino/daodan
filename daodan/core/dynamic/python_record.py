"""Exact recorder of the calls a Python run executes, on sys.monitoring (Python 3.12+): the recorder of the
dynamic step's Python observer (`dynamic/python.py`), which carries this file into the container. Standard
library only, and no import of Daodan's: it is loaded by its path, in the project's own interpreter.

    python python_record.py site <dir>
    PYTHONPATH=<dir> DYN_ROOT=<project root> DYN_OUT=<out>-%p.json python -m pytest

`site` writes <dir>/sitecustomize.py, which loads this file and then the sitecustomize it shadows. Loaded this
way the recorder starts before any project code, in every interpreter that inherits the environment
(subprocesses included), and changes neither the project nor its environment. `-X` has no option that loads a
module; a pytest plugin would start later and only under pytest.

Two events. CALL gives the code object, the instruction offset and the object called; PY_START a Python
function that starts, counted only when its caller's current instruction is not a call: a property, a dunder
such as __lt__, __enter__ or __hash__, a descriptor's __get__. A site is an instruction in a file under DYN_ROOT.
`co_positions` gives each instruction the span of its expression (start and end line, UTF-8 columns), so two
calls on one line are two sites; the offset alone does not say where on the line. On exit each site is placed
with `ast` at the name token of the call whose span it is and written to DYN_OUT as `{"exact": true, "python",
"stats", "sites"}`, each site `{file, line, column, name, role, end, callees}`, lines from 0, columns in bytes
(the shape of javascript_record.js beside it). "role" says how the site is reached: "call",
"decorator" (applying what a decorator call returned), "WITH_EXIT" (a with block's exit, a call instruction on
the context expression in CPython 3.12-3.13), the instruction's name for an implicit call (LOAD_ATTR,
COMPARE_OP, BEFORE_WITH...), or the syntax node when no call node has the span (ClassDef for __build_class__,
GeneratorExp). A callee is its definition (file, line, qualified name) for project code, else its module with
the package and version; C functions carry "native": true; a function made by functools.wraps carries "wraps",
the function it wraps; a mock carries "mock": true.

With DYN_INTERVAL_DIR the recorder also keeps the sites of an interval: on SIGUSR2 it writes those since the last
one to `interval-<seq>-<pid>.json` (`seq` from the folder's `seq` file, the driver's, `app.cjs`) and starts the next.
Python runs a signal's handler in the main thread only between two instructions, and a toolkit's loop (Qt, wx, Tk)
can wait in C for as long as nothing happens on the window: the signal's wakeup pipe (`signal.set_wakeup_fd`) wakes a
thread of the recorder, which writes the interval at once; the handler, when it runs later, finds it written. A loop
that sets its own pipe (asyncio, PyGObject's) runs the handler itself. A signal that comes during a write (the
driver gave up waiting and marks again) is answered by the one writing once it is done: the handler never waits
for the lock, which its own thread may hold.

CPU and memory: the recorder counts none and sizes nothing; it runs in the project's process, within the limits its
launcher gives the run (`dynamic/python.py`, `dynamic/app.py`), which also says a process killed for memory.

Not recorded: a function called back by a C function (sorted's key, a class's __init__ under the class call:
the site keeps the C callee or the class), attribute access that runs no Python code (__slots__, instance and
module attributes), a generator's steps after its call, imports, code without a file (doctests, exec of a
string), processes started with -I or -E or without this environment, and anything after os._exit.
"""
from __future__ import annotations

import os
import sys

VERSION = "4"  # of the sites and protocol events this file writes: part of the observed edges' resolver
TOOL_IDS = (4, 3, 5)
CALLS = {"CALL", "CALL_KW", "CALL_FUNCTION_EX", "LOAD_SUPER_ATTR"}  # CALL reports their callee
NOT_CALLS = {"IMPORT_NAME", "IMPORT_FROM", "CALL_INTRINSIC_1", "CALL_INTRINSIC_2"}
STEPS = 0x20 | 0x80 | 0x200  # CO_GENERATOR, CO_COROUTINE, CO_ASYNC_GENERATOR: a start is a first step
SQL_METHODS = ("execute", "executemany", "executescript")  # PEP 249 DB-API 2.0 execution methods
MAX_PROTOCOL = 4096
_VALUE_WORDS = frozenset({"LIKE", "ILIKE", "GLOB", "REGEXP", "IS"})
_LIST_WORDS = frozenset({"VALUES", "IN"})
_TABLE_WORDS = frozenset({"FROM", "JOIN", "INTO", "UPDATE", "TABLE", "VIEW", "WITH", "SELECT", "AS", "ON", "SET"})
_SKIP_SQL_WORDS = frozenset({
    "BEGIN", "COMMIT", "END", "ROLLBACK", "SAVEPOINT", "RELEASE", "PRAGMA",
    "SET", "SHOW", "DEALLOCATE", "DISCARD", "LISTEN", "UNLISTEN", "NOTIFY", "CHECKPOINT",
})
_TEST_DIRS = frozenset({"test", "tests", "testing"})
_TEST_SUFFIXES = ("_test.py", "_test.go", "_test.rs", "test.java", "tests.java")
_SKIP_PARTS = frozenset({"__pycache__", "node_modules", "target", "build", "dist"})
_COMPILED_SUFFIXES = (".pyc", ".pyo", ".pyd", ".so", ".dll", ".dylib", ".class")
_SYSTEM_PREFIXES = ("/proc/", "/sys/", "/dev/", "/etc/", "/usr/", "/lib/", "/var/tmp/", "/tmp/")


def is_test_path(rel: str) -> bool:
    parts = rel.replace("\\", "/").split("/")
    name = parts[-1].lower()
    return (
        any(part.lower() in _TEST_DIRS for part in parts[:-1])
        or name.startswith("test_")
        or name.endswith(_TEST_SUFFIXES)
        or ".test." in name
        or ".spec." in name
    )


def _dollar_tag(text: str, start: int) -> str | None:
    """Return the PostgreSQL `$tag$` delimiter starting at `start`, or None when not a dollar-quote."""
    if text[start] != "$":
        return None
    end = start + 1
    size = len(text)
    if end < size and text[end] == "$":
        return "$$"
    if end >= size or not (text[end].isalpha() or text[end] == "_"):
        return None
    while end < size and (text[end].isalnum() or text[end] == "_"):
        end += 1
    return text[start:end + 1] if end < size and text[end] == "$" else None


def mask_sql(raw: str) -> str:
    """Strip comments and literal values from a runtime SQL string without regular expressions."""
    if not raw:
        return ""
    text = raw[:8192]
    size = len(text)
    out: list[str] = []
    idx = 0
    first_word = ""
    prev_word = ""
    after_op = False
    list_depth = 0
    has_alpha = False
    while idx < size:
        ch = text[idx]
        nxt = text[idx + 1] if idx + 1 < size else ""
        if ch.isspace():
            if out and out[-1] != " ":
                out.append(" ")
            idx += 1
            continue
        if ch == "-" and nxt == "-":
            nl = text.find("\n", idx + 2)
            idx = size if nl < 0 else nl + 1
            if out and out[-1] != " ":
                out.append(" ")
            continue
        if ch == "/" and nxt == "*":
            end = text.find("*/", idx + 2)
            idx = size if end < 0 else end + 2
            if out and out[-1] != " ":
                out.append(" ")
            continue
        if ch == "'":
            is_e_string = False
            if out and out[-1] in ("E", "e", "N", "n", "X", "x", "B", "b"):
                if len(out) == 1 or not (out[-2].isalnum() or out[-2] == "_"):
                    is_e_string = out[-1] in ("E", "e")
                    out.pop()
            idx += 1
            while idx < size:
                if text[idx] == "\\":
                    if idx + 1 < size and text[idx + 1] == "'":
                        if not is_e_string and prev_word == "ESCAPE" and not (idx + 2 < size and text[idx + 2] == "'"):
                            idx += 1
                            continue
                    idx += 2
                    continue
                if text[idx] == "'":
                    if idx + 1 < size and text[idx + 1] == "'":
                        idx += 2
                        continue
                    idx += 1
                    break
                idx += 1
            out.append("''")
            after_op = False
            prev_word = ""
            continue
        if ch == "$":
            tag = _dollar_tag(text, idx)
            if tag is not None:
                close = text.find(tag, idx + len(tag))
                idx = size if close < 0 else close + len(tag)
                out.append("''")
                after_op = False
                prev_word = ""
                continue
        if ch == '"':
            end = idx + 1
            while end < size:
                if text[end] == "\\":
                    end += 2
                    continue
                if text[end] == '"':
                    if end + 1 < size and text[end + 1] == '"':
                        end += 2
                        continue
                    break
                end += 1
            look = end + 1
            while look < size and text[look].isspace():
                look += 1
            followed_by_dot = look < size and text[look] == "."
            preceded_by_dot = bool(out and (out[-1] == "." or (len(out) >= 2 and out[-1] == " " and out[-2] == ".")))
            as_value = (not preceded_by_dot) and (not followed_by_dot) and (
                after_op or (list_depth > 0 and prev_word not in _TABLE_WORDS)
            )
            if as_value:
                out.append("''")
            else:
                out.append(text[idx:min(end + 1, size)])
                if any(c.isalpha() for c in text[idx + 1:min(end, size)]):
                    has_alpha = True
            idx = min(end + 1, size)
            after_op = False
            prev_word = ""
            continue
        if ch in ("`", "["):
            closing = "`" if ch == "`" else "]"
            end = text.find(closing, idx + 1)
            end = size - 1 if end < 0 else end
            out.append(text[idx:end + 1])
            if any(c.isalpha() for c in text[idx + 1:end]):
                has_alpha = True
            idx = end + 1
            after_op = False
            prev_word = ""
            continue
        if ch.isdigit():
            end = idx + 1
            if ch == "0" and end < size and text[end] in ("x", "X"):
                end += 1
                while end < size and (text[end].isdigit() or text[end].lower() in "abcdef"):
                    end += 1
            else:
                while end < size and (text[end].isdigit() or text[end] == "."):
                    end += 1
            out.append("0")
            idx = end
            after_op = False
            prev_word = ""
            continue
        if ch.isalpha() or ch == "_":
            end = idx + 1
            while end < size and (text[end].isalnum() or text[end] in ("_", "$")):
                end += 1
            word = text[idx:end]
            upper = word.upper()
            if not first_word:
                first_word = upper
                if first_word in _SKIP_SQL_WORDS:
                    return ""
            out.append(word)
            has_alpha = True
            prev_word = upper
            after_op = upper in _VALUE_WORDS
            idx = end
            continue
        if ch == "%" and idx + 1 < size:
            if nxt == "%":
                out.append("%")
                idx += 2
                after_op = False
                prev_word = ""
                continue
            if nxt == "s" and (idx + 2 >= size or not (text[idx + 2].isalnum() or text[idx + 2] in ("_", "$"))):
                if idx == 0 or not (text[idx - 1].isalnum() or text[idx - 1] in ("_", "$", ")", '"', "'", "`", "]")):
                    out.append("?")
                    idx += 2
                    after_op = False
                    prev_word = ""
                    continue
            if nxt == "(":
                end = text.find(")s", idx + 2)
                if end > idx + 2 and "\n" not in text[idx + 2:end] and (
                    end + 2 >= size or not (text[end + 2].isalnum() or text[end + 2] in ("_", "$"))
                ):
                    out.append("?")
                    idx = end + 2
                    after_op = False
                    prev_word = ""
                    continue
        if ch == "(":
            if prev_word in _LIST_WORDS or list_depth > 0:
                list_depth += 1
            out.append(ch)
            if prev_word not in _LIST_WORDS:
                after_op = False
            idx += 1
            continue
        if ch == ")":
            if list_depth > 0:
                list_depth -= 1
            out.append(ch)
            after_op = False
            prev_word = ""
            idx += 1
            continue
        if ch in ("=", "<", ">", "!"):
            end = idx + 1
            while end < size and text[end] in ("=", "<", ">"):
                end += 1
            op = text[idx:end]
            out.append(op)
            after_op = op in ("=", "==", "!=", "<>", "<", ">", "<=", ">=")
            prev_word = ""
            idx = end
            continue
        out.append(ch)
        if ch != ",":
            after_op = False
        prev_word = ""
        idx += 1
    masked = "".join(out).strip()
    return masked if has_alpha and len(masked) <= 4096 else ""


def _raw_attr(obj, name: str):
    try:
        return object.__getattribute__(obj, name)
    except Exception:
        return None


def is_db_target(obj) -> bool:
    """Whether `obj` structurally implements PEP 249 DB-API 2.0 Cursor or Connection execution."""
    if obj is None or isinstance(obj, type):
        return False
    mod_name = type(obj).__module__ or ""
    if mod_name.startswith(("unittest.mock", "pytest_mock")):
        return False
    for candidate in (obj, _raw_attr(obj, "cursor")):
        if candidate is None or isinstance(candidate, type):
            continue
        cand_mod = type(candidate).__module__ or ""
        if cand_mod.startswith(("unittest.mock", "pytest_mock")):
            continue
        cls = type(candidate)
        if callable(getattr(cls, "execute", None)) and (
            (callable(getattr(cls, "fetchall", None)) and callable(getattr(cls, "fetchone", None)))
            or (callable(getattr(cls, "commit", None)) and callable(getattr(cls, "rollback", None)))
        ):
            return True
    return False
# The installed files and their distribution, read once per process: an interval's write (SIGUSR2) answers within the
# driver's wait (`app.cjs`, 2 s a press), and walking a Qt binding's thousands of files took longer (measured).
# shortcut: a distribution installed while the process runs is not seen; read again if one ever has to be.
PACKAGES: dict = {}
SITE = '''# Written by python_record.py site: loads the recorder, then the sitecustomize this file shadows.
import importlib.machinery
import importlib.util
import os
import sys


def _load(name, spec):
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)


_load("daodan_dynamic_record", importlib.util.spec_from_file_location("daodan_dynamic_record", {recorder!r}))
_shadowed = importlib.machinery.PathFinder.find_spec(
    "sitecustomize", [p for p in sys.path if os.path.abspath(p or os.curdir) != {folder!r}])
if _shadowed is not None:
    _load("sitecustomize", _shadowed)
'''


def install(root: str, out: str) -> None:
    import atexit
    import functools
    import tempfile
    import threading
    import types

    monitoring = sys.monitoring
    tool = next((i for i in TOOL_IDS if monitoring.get_tool(i) is None), None)
    if tool is None:
        return
    monitoring.use_tool_id(tool, "daodan-dynamic-record")
    events = monitoring.events
    DISABLE = monitoring.DISABLE
    prefix = os.path.normcase(os.path.abspath(root)) + os.sep
    skip = [os.path.normcase(os.path.abspath(p)) + os.sep for p in {sys.prefix, sys.base_prefix}]
    skip.append(os.path.normcase(os.path.abspath(__file__)))
    # A checkout under /tmp still owns its data. Exclude scratch directories *inside* the checkout.
    temp_prefix = os.path.normcase(os.path.abspath(tempfile.gettempdir())) + os.sep
    excluded_dirs = tuple(d for d in (*_SYSTEM_PREFIXES, temp_prefix) if d.startswith(prefix) and d != prefix)
    write_flags = (
        getattr(os, "O_WRONLY", 1)
        | getattr(os, "O_RDWR", 2)
        | getattr(os, "O_CREAT", 64)
        | getattr(os, "O_TRUNC", 512)
        | getattr(os, "O_APPEND", 1024)
    )
    owned: dict = {}            # code -> path from the root, or None
    keys: dict = {}             # callee key -> index
    callees: list = []          # index -> (key, module of a Python function)
    calls: dict = {}            # (code, offset) -> set of callee indexes
    implicit: dict = {}         # (code, offset) -> set of callee indexes
    protocol: set = set()       # ("sql", rel, line, masked) | ("file", rel, line, link, target)
    interval_dir = os.environ.get("DYN_INTERVAL_DIR") or None
    interval_calls: dict = {}
    interval_implicit: dict = {}
    interval_protocol: set = set()
    writing = [False]
    hook_local = threading.local()
    places = Places(os.path.abspath(root))
    counts = {"calls": 0, "starts": 0, "errors": 0}
    getframe = sys._getframe
    Function, Method, Builtin = types.FunctionType, types.MethodType, types.BuiltinFunctionType
    descriptors = (types.MethodDescriptorType, types.WrapperDescriptorType, types.ClassMethodDescriptorType)
    opnames: dict = {}          # code -> {offset: opname}
    instructions_cache: dict = {}

    def inside(name):
        """The path of a file from the root, None outside the project."""
        if not name or name.startswith("<"):
            return None
        path = os.path.abspath(name)
        folded = os.path.normcase(path)
        if not folded.startswith(prefix) or any(folded.startswith(p) for p in skip) \
                or "site-packages" in folded or "dist-packages" in folded:
            return None
        return path[len(prefix):].replace(os.sep, "/")

    def relative(code):
        rel = owned.get(code, False)
        if rel is False:
            rel = owned[code] = inside(code.co_filename)
        return rel

    def reaches_project(key) -> bool:
        while key is not None:
            tag = key[0]
            if tag == "code":
                if relative(key[1]) is not None:
                    return True
                key = key[2]
            elif tag == "partial":
                key = key[1]
            elif tag == "instance":
                key = key[3] if len(key) > 3 else None
            else:
                return False
        return False

    def single_project_target(values, owner, depth):
        found = []
        seen = set()
        for val in values:
            if callable(val) and val is not owner and not isinstance(val, type):
                sub = key_of(val, depth + 1)
                if reaches_project(sub) and sub not in seen:
                    seen.add(sub)
                    found.append(sub)
                    if len(found) > 1:
                        return None
        return found[0] if len(found) == 1 else None

    def closure_cells(cells):
        for cell in cells or ():
            try:
                yield cell.cell_contents
            except ValueError:
                continue

    def instance_values(obj, cls):
        try:
            mapping = object.__getattribute__(obj, "__dict__")
        except AttributeError:
            mapping = None
        if isinstance(mapping, dict):
            yield from mapping.values()
        for base in getattr(cls, "__mro__", ()):
            slots = base.__dict__.get("__slots__", ())
            for slot in (slots,) if isinstance(slots, str) else slots:
                if slot not in ("__dict__", "__weakref__"):
                    try:
                        yield object.__getattribute__(obj, slot)
                    except AttributeError:
                        continue

    def key_of(fn, depth=0):
        kind = type(fn)
        if kind is Function:
            wrapped = fn.__dict__.get("__wrapped__")
            inner = key_of(wrapped, depth + 1) if wrapped is not None and wrapped is not fn and depth < 8 else None
            if inner is None and depth < 8 and relative(fn.__code__) is None and fn.__closure__:
                inner = single_project_target(closure_cells(fn.__closure__), fn, depth)
            return ("code", fn.__code__, inner)
        if kind is Method:
            return key_of(fn.__func__, depth)
        if kind is Builtin:
            owner = fn.__self__
            module = fn.__module__
            if module is None and owner is not None and not isinstance(owner, types.ModuleType):
                module = type(owner).__module__
            return ("c", module, fn.__qualname__)
        if isinstance(fn, type):
            return ("class", fn)
        if kind is functools.partial:
            return ("partial", key_of(fn.func, depth + 1) if depth < 8 else None)
        if kind in descriptors:
            return ("c", fn.__objclass__.__module__, fn.__qualname__)
        if kind is types.MethodWrapperType:
            return ("c", type(fn.__self__).__module__, fn.__qualname__)
        mod_name = kind.__module__ or ""
        if mod_name.startswith(("unittest.mock", "pytest_mock")):
            return ("instance", kind.__module__, kind.__qualname__, None)
        inner = None
        if depth < 8:
            was_busy = getattr(hook_local, "busy", False)
            hook_local.busy = True
            try:
                wrapped = getattr(fn, "__wrapped__", None)
            except Exception:
                wrapped = None
            finally:
                hook_local.busy = was_busy
            if callable(wrapped) and wrapped is not fn and not isinstance(wrapped, type):
                inner = key_of(wrapped, depth + 1)
            elif inside(getattr(sys.modules.get(mod_name), "__file__", None)) is None:
                inner = single_project_target(instance_values(fn, kind), fn, depth)
        return ("instance", kind.__module__, kind.__qualname__, inner)

    interval_lock = None
    if interval_dir:
        import threading as _threading
        interval_lock = _threading.Lock()

    def add(table, site, key, fn, mirror=None):
        index = keys.get(key)
        if index is None:
            index = keys[key] = len(callees)
            callees.append((key, getattr(fn, "__module__", None) if type(fn) in (Function, Method) else None))
        seen = table.get(site)
        if seen is None:
            table[site] = {index}
        else:
            seen.add(index)
        if mirror is not None:
            if interval_lock is not None:
                with interval_lock:
                    mseen = mirror.get(site)
                    if mseen is None:
                        mirror[site] = {index}
                    else:
                        mseen.add(index)
            else:
                mseen = mirror.get(site)
                if mseen is None:
                    mirror[site] = {index}
                else:
                    mseen.add(index)

    def project_caller(frame):
        depth = 0
        while frame is not None and depth < 64:
            rel = relative(frame.f_code)
            if rel is not None and not is_test_path(rel):
                return rel, frame.f_lineno
            frame = frame.f_back
            depth += 1
        return None

    def add_protocol(event: tuple) -> None:
        if len(protocol) < MAX_PROTOCOL:
            protocol.add(event)
        if interval_dir:
            if interval_lock is not None:
                with interval_lock:
                    if len(interval_protocol) < MAX_PROTOCOL:
                        interval_protocol.add(event)
            elif len(interval_protocol) < MAX_PROTOCOL:
                interval_protocol.add(event)

    def record_sql(place, raw_sql) -> None:
        if place is None or not isinstance(raw_sql, (str, bytes)):
            return
        text = raw_sql.decode("utf-8", "ignore") if isinstance(raw_sql, bytes) else raw_sql
        masked = mask_sql(text)
        if masked:
            add_protocol(("sql", place[0], place[1], masked))

    def first_arg_value(caller_frame, call_offset: int):
        code_obj = caller_frame.f_code
        seq = instructions_cache.get(code_obj)
        if seq is None:
            import dis
            seq = instructions_cache[code_obj] = [
                ins for ins in dis.get_instructions(code_obj)
                if ins.opname not in ("CACHE", "NOP", "EXTENDED_ARG", "PRECALL")
            ]
        at = -1
        for idx, ins in enumerate(seq):
            if ins.offset == call_offset:
                at = idx
                break
        if at <= 0:
            return None
        load_attr_idx = -1
        for back in range(at - 1, max(-1, at - 12), -1):
            ins = seq[back]
            if ins.opname in ("LOAD_ATTR", "LOAD_METHOD") and ins.argval in SQL_METHODS:
                load_attr_idx = back
                break
        if load_attr_idx < 0 or load_attr_idx + 1 >= at:
            return None
        first_idx = load_attr_idx + 1
        if seq[first_idx].opname == "PUSH_NULL" and load_attr_idx + 2 < at:
            first_idx = load_attr_idx + 2
        first_ins = seq[first_idx]
        next_idx = first_idx + 1
        if next_idx < at and seq[next_idx].opname in (
            "BINARY_OP", "FORMAT_VALUE", "BUILD_STRING", "CALL", "CALL_KW", "LOAD_ATTR", "BINARY_SUBSCR",
        ):
            return None
        op = first_ins.opname
        if op in ("LOAD_FAST", "LOAD_FAST_CHECK", "LOAD_DEREF", "LOAD_FAST_BORROW"):
            return caller_frame.f_locals.get(first_ins.argval)
        if op == "LOAD_FAST_LOAD_FAST" and isinstance(first_ins.argval, tuple) and first_ins.argval:
            return caller_frame.f_locals.get(first_ins.argval[0])
        if op == "LOAD_CONST":
            return first_ins.argval
        if op == "LOAD_GLOBAL":
            return caller_frame.f_globals.get(first_ins.argval)
        return None

    def on_audit(event: str, args: tuple) -> None:
        if event != "open" or writing[0] or getattr(hook_local, "busy", False):
            return
        hook_local.busy = True
        try:
            path_arg = args[0] if args else None
            if not isinstance(path_arg, (str, bytes, os.PathLike)):
                return
            raw_path = os.fsdecode(path_arg)
            if not raw_path or raw_path.startswith("<"):
                return
            abs_target = os.path.abspath(raw_path)
            if os.path.normcase(abs_target).startswith(excluded_dirs):
                return
            rel_target = inside(abs_target)
            if rel_target is None or rel_target.endswith(_COMPILED_SUFFIXES) or is_test_path(rel_target):
                return
            parts = rel_target.split("/")
            if any(part.startswith(".") or part in _SKIP_PARTS for part in parts):
                return
            frame = getframe(1)
            caller_place = None
            depth = 0
            while frame is not None and depth < 64:
                fname = frame.f_code.co_filename or ""
                if fname == __file__ or "importlib" in fname:
                    return
                rel_caller = relative(frame.f_code)
                if rel_caller is not None and not is_test_path(rel_caller):
                    caller_place = (rel_caller, frame.f_lineno)
                    break
                frame = frame.f_back
                depth += 1
            if caller_place is None:
                return
            mode_arg = args[1] if len(args) > 1 else None
            flags_arg = args[2] if len(args) > 2 else 0
            is_write = (
                (isinstance(mode_arg, str) and any(ch in mode_arg for ch in ("w", "a", "x", "+")))
                or (isinstance(flags_arg, int) and bool(flags_arg & write_flags))
            )
            add_protocol(("file", caller_place[0], caller_place[1], "scrive" if is_write else "legge", rel_target))
        except Exception:
            counts["errors"] += 1
        finally:
            hook_local.busy = False

    def on_call(code, offset, fn, arg0):
        if getattr(hook_local, "busy", False):
            return None
        try:
            rel_code = relative(code)
            if type(fn) not in (Function, Method):
                fn_name = getattr(fn, "__name__", None)
                if fn_name in SQL_METHODS:
                    if type(fn) is Builtin and isinstance(arg0, (str, bytes)) and is_db_target(getattr(fn, "__self__", None)):
                        caller = getframe(1)
                        place = (
                            (rel_code, caller.f_lineno)
                            if (rel_code is not None and not is_test_path(rel_code))
                            else project_caller(caller.f_back)
                        )
                        record_sql(place, arg0)
                    elif type(fn) in descriptors and is_db_target(arg0):
                        caller = getframe(1)
                        raw_sql = first_arg_value(caller, offset)
                        place = (
                            (rel_code, caller.f_lineno)
                            if (rel_code is not None and not is_test_path(rel_code))
                            else project_caller(caller.f_back)
                        )
                        record_sql(place, raw_sql)
                elif rel_code is None:
                    return DISABLE
            elif rel_code is None:
                return DISABLE
            if rel_code is None:
                return None
            counts["calls"] += 1
            add(calls, (code, offset), key_of(fn), fn, interval_calls if interval_dir else None)
        except Exception:
            counts["errors"] += 1
        return None

    def on_start(code, offset):
        try:
            if offset == 0 and code.co_name in SQL_METHODS and code.co_argcount >= 2:
                frame = getframe(1)
                varnames = code.co_varnames
                if is_db_target(frame.f_locals.get(varnames[0])):
                    raw_sql = frame.f_locals.get(varnames[1])
                    place = project_caller(frame.f_back)
                    rel_self = relative(code)
                    if place is None and rel_self is not None and not is_test_path(rel_self):
                        place = (rel_self, frame.f_lineno)
                    record_sql(place, raw_sql)
            if code.co_flags & STEPS:
                return None
            caller = getframe(1).f_back
            if caller is None or relative(caller.f_code) is None:
                return None
            names = opnames.get(caller.f_code)
            if names is None:
                import dis
                names = opnames[caller.f_code] = {i.offset: i.opname for i in dis.get_instructions(caller.f_code)}
            name = names.get(caller.f_lasti)
            if name in CALLS or name in NOT_CALLS:
                return None
            counts["starts"] += 1
            add(implicit, (caller.f_code, caller.f_lasti), ("code", code, None), None,
                interval_implicit if interval_dir else None)
        except Exception:
            counts["errors"] += 1
        return None

    pipe_fds = [None, None]

    def close_wakeup():
        if pipe_fds[1] is not None:
            try:
                import signal as _sig
                prev = _sig.set_wakeup_fd(-1)
                if prev != pipe_fds[1] and prev >= 0:
                    _sig.set_wakeup_fd(prev, warn_on_full_buffer=False)
            except (OSError, ValueError):
                pass
        for idx in (0, 1):
            fd = pipe_fds[idx]
            pipe_fds[idx] = None
            if fd is not None:
                try:
                    os.close(fd)
                except OSError:
                    pass

    def flush():
        monitoring.set_events(tool, 0)
        writing[0] = True
        try:
            if out:
                write(out.replace("%p", str(os.getpid())), root, inside, relative, callees, calls, implicit, counts,
                      places=places, protocol=protocol)
        finally:
            close_wakeup()
            writing[0] = False
            monitoring.free_tool_id(tool)

    if interval_dir:
        import signal
        import threading
        if hasattr(signal, "SIGUSR2") and threading.current_thread() is threading.main_thread():
            local_seq = [0]
            answering = threading.Lock()  # the wakeup thread and the handler: one interval at a time
            written = [None]  # the last `seq` answered: the other of the two finds it written
            pending = [False]  # a signal came while the other held the lock: its holder answers once more

            def answer_all(blocking):
                """Answer until no signal is pending. The handler does not wait (`blocking` false): it runs in the
                main thread, which may be the one writing, when a signal comes during the write."""
                pending[0] = True
                while pending[0]:
                    if not answering.acquire(blocking):
                        return  # the holder sees `pending` once it is done
                    try:
                        pending[0] = False
                        answer()
                    finally:
                        answering.release()

            def on_signal(_signum, _frame):
                answer_all(False)

            def answer():
                monitoring.set_events(tool, 0)
                writing[0] = True
                try:
                    try:
                        with open(os.path.join(interval_dir, "seq"), encoding="utf-8") as stream:
                            seq = stream.read().strip()
                    except OSError:
                        seq = ""
                    if seq and seq == written[0]:
                        return
                    if not seq:
                        seq = str(local_seq[0])
                        local_seq[0] += 1
                    with interval_lock:
                        snap_calls = {key: set(value) for key, value in interval_calls.items()}
                        snap_implicit = {key: set(value) for key, value in interval_implicit.items()}
                        snap_protocol = set(interval_protocol)
                        interval_calls.clear()
                        interval_implicit.clear()
                        interval_protocol.clear()
                    dest = os.path.join(interval_dir, f"interval-{seq}-{os.getpid()}.json")
                    tmp = f"{dest}.tmp"
                    write(tmp, root, inside, relative, callees, snap_calls, snap_implicit, counts,
                          places=places, extra={"interval": seq, "pid": os.getpid()}, protocol=snap_protocol)
                    os.replace(tmp, dest)
                    written[0] = seq
                except Exception:
                    counts["errors"] += 1
                finally:
                    writing[0] = False
                    monitoring.set_events(tool, events.CALL | events.PY_START)

            def start_interval_channel():
                signal.signal(signal.SIGUSR2, on_signal)
                try:
                    os.makedirs(interval_dir, exist_ok=True)
                    with open(os.path.join(interval_dir, f"ready-{os.getpid()}"), "w", encoding="utf-8") as stream:
                        stream.write(str(os.getpid()))
                except OSError:
                    pass
                try:
                    wake, wakes = os.pipe()
                    os.set_blocking(wakes, False)
                    signal.set_wakeup_fd(wakes, warn_on_full_buffer=False)
                    pipe_fds[0], pipe_fds[1] = wake, wakes
                except (OSError, ValueError):
                    wake = None

                def woken(read_fd):
                    while True:
                        try:
                            said = os.read(read_fd, 512)
                        except OSError:
                            return
                        if not said:
                            return
                        if signal.SIGUSR2 in said:  # the pipe holds the numbers of the signals received
                            answer_all(True)

                if wake is not None:
                    threading.Thread(target=woken, args=(wake,), name="daodan-record-interval", daemon=True).start()

            def after_fork():
                nonlocal answering, interval_lock
                close_wakeup()
                answering = threading.Lock()
                interval_lock = threading.Lock()
                written[0] = None
                pending[0] = False
                interval_calls.clear()
                interval_implicit.clear()
                interval_protocol.clear()
                start_interval_channel()

            start_interval_channel()
            if hasattr(os, "register_at_fork"):
                os.register_at_fork(after_in_child=after_fork)

    sys.addaudithook(on_audit)
    monitoring.register_callback(tool, events.CALL, on_call)
    monitoring.register_callback(tool, events.PY_START, on_start)
    monitoring.set_events(tool, events.CALL | events.PY_START)
    atexit.register(flush)


class Places:
    """Each project file's syntax: nodes by span, decorators, definitions."""

    def __init__(self, root: str):
        self.root = root
        self.files: dict = {}

    def file(self, rel: str):
        if rel not in self.files:
            import ast
            import collections
            spans, decorators, definitions, text = collections.defaultdict(list), {}, [], []
            try:
                with open(os.path.join(self.root, rel), encoding="utf-8") as stream:
                    source = stream.read()
                text = source.split("\n")
                tree = ast.parse(source)
            except (OSError, SyntaxError, ValueError):
                tree = None
            for node in ast.walk(tree) if tree else ():
                if getattr(node, "end_col_offset", None) is None:
                    continue
                spans[(node.lineno, node.col_offset, node.end_lineno, node.end_col_offset)].append(node)
                # An attribute on a later line than its value moves the instruction's start to the name.
                member = node.func if isinstance(node, ast.Call) else node
                if isinstance(member, ast.Attribute) and member.end_lineno != node.lineno:
                    spans[(member.end_lineno, member.end_col_offset - len(member.attr), node.end_lineno,
                           node.end_col_offset)].append(node)
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    for decorator in node.decorator_list:
                        decorators[(decorator.lineno, decorator.col_offset, decorator.end_lineno,
                                    decorator.end_col_offset)] = decorator
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda,
                                     ast.GeneratorExp)):
                    definitions.append(node)
            self.files[rel] = (spans, decorators, definitions, text)
        return self.files[rel]

    def definition(self, rel: str, name: str, first: int):
        """(line, column) of the definition `name` whose first line, decorators included, is `first`."""
        import ast
        for node in self.file(rel)[2]:
            start = min([node.lineno] + [d.lineno for d in getattr(node, "decorator_list", ())])
            found = (getattr(node, "name", None) == name if hasattr(node, "name") else
                     name == "<lambda>" if isinstance(node, ast.Lambda) else name == "<genexpr>")
            if found and start == first:
                return node.lineno, node.col_offset
        return first, 0


def token(node) -> tuple:
    """(line, byte column, name) of the name that a call or a member access names."""
    import ast
    func = node.func if isinstance(node, ast.Call) else node
    if isinstance(func, ast.Name):
        return func.lineno, func.col_offset, func.id
    if isinstance(func, ast.Attribute):
        return func.end_lineno, func.end_col_offset - len(func.attr.encode("utf-8")), func.attr
    return node.lineno, node.col_offset, ""


def _serialize_protocol(protocol) -> list[dict]:
    items: list[dict] = []
    for entry in sorted(protocol or ()):
        if entry[0] == "sql":
            items.append({"kind": "sql", "file": entry[1], "line": entry[2], "sql": entry[3]})
        elif entry[0] == "file":
            items.append({"kind": "file", "file": entry[1], "line": entry[2], "link": entry[3], "target": entry[4]})
    return items


def write(path, root, inside, relative, callees, calls, implicit, counts, *, places=None, extra=None, protocol=None) -> None:
    import ast
    import dis
    import importlib.metadata
    import json
    import sysconfig

    places = places or Places(os.path.abspath(root))
    stdlib = {os.path.normcase(os.path.abspath(sysconfig.get_paths()[k])) + os.sep for k in ("stdlib", "platstdlib")}
    version = "%d.%d.%d" % sys.version_info[:3]
    packages = PACKAGES

    def package_of(file):
        if not packages:
            packages[None] = None
            for dist in importlib.metadata.distributions():
                said = (dist.metadata["Name"], dist.version)  # one parse of METADATA per distribution, not per file
                for item in dist.files or ():
                    packages[os.path.normcase(os.path.abspath(dist.locate_file(item)))] = said
        return packages.get(os.path.normcase(os.path.abspath(file)))

    def where(module, file=None) -> dict:
        if file and not file.startswith("<"):
            folded = os.path.normcase(os.path.abspath(file))
            if any(folded.startswith(p) for p in stdlib) and "site-packages" not in folded:
                return {"kind": "runtime", "module": module, "version": version}
            found = package_of(file)
            if found:
                return {"kind": "package", "module": module, "package": found[0], "version": found[1]}
            return {"kind": "other", "module": module or file}
        if file and file.startswith("<frozen "):
            return {"kind": "runtime", "module": module or file[8:-1], "version": version}
        top = (module or "").split(".")[0]
        if top == "builtins" or top in sys.stdlib_module_names:
            return {"kind": "runtime", "module": module, "version": version}
        loaded = sys.modules.get(module or "") or sys.modules.get(top)
        if getattr(loaded, "__file__", None):
            return where(module, loaded.__file__)
        return {"kind": "other", "module": module}

    def module_of(file):
        for name, module in list(sys.modules.items()):
            if getattr(module, "__file__", None) and os.path.abspath(module.__file__) == os.path.abspath(file):
                return name
        return None

    def describe(key, module=None) -> dict:
        kind = key[0]
        if kind == "code":
            code = key[1]
            rel = relative(code)
            if rel is not None:
                line, column = places.definition(rel, code.co_name, code.co_firstlineno)
                out = {"kind": "project", "file": rel, "name": code.co_qualname, "line": line - 1,
                       "column": column, "type": "function"}
            else:
                # The module of the code's file: functools.wraps copies __module__ from the wrapped function.
                out = {**where(module_of(code.co_filename) or module, code.co_filename), "name": code.co_qualname,
                       "line": code.co_firstlineno - 1, "type": "function"}
            out["native"] = False
            if key[2] is not None:
                out["wraps"] = describe(key[2])
            return out
        if kind == "class":
            cls = key[1]
            loaded = sys.modules.get(cls.__module__)
            file = getattr(loaded, "__file__", None)
            first = cls.__dict__.get("__firstlineno__")
            if first and not file:  # a module imported under another name: the file of one of its methods
                file = next((getattr(getattr(v, "__func__", v), "__code__", None).co_filename
                             for v in cls.__dict__.values()
                             if getattr(getattr(v, "__func__", v), "__code__", None) is not None), None)
            rel = inside(file)
            if rel is not None and not first and sys.version_info < (3, 13):
                # Python 3.12 has no type.__firstlineno__. inspect locates the qualified class in its module.
                import inspect
                try:
                    first = inspect.findsource(cls)[1] + 1
                except (OSError, TypeError, SyntaxError):
                    pass  # a dynamically created class may have no source definition
            if rel is not None and first:
                line, column = places.definition(rel, cls.__name__, first)
                return {"kind": "project", "file": rel, "name": cls.__qualname__, "line": line - 1,
                        "column": column, "type": "class", "native": False}
            return {**where(cls.__module__, file if first else None), "name": cls.__qualname__, "type": "class",
                    "native": not first}
        if kind == "c":
            return {**where(key[1]), "name": key[2], "type": "builtin", "native": True}
        if kind == "partial":
            out = {**where("functools"), "name": "partial", "type": "instance", "native": True}
            if key[1] is not None:
                out["wraps"] = describe(key[1])
            return out
        out = {**where(key[1]), "name": key[2], "type": "instance", "native": False}
        if (key[1] or "").startswith(("unittest.mock", "pytest_mock")):
            out["mock"] = True
        elif len(key) > 3 and key[3] is not None:
            out["wraps"] = describe(key[3])
        return out

    described = [describe(key, module) for key, module in callees]
    merged: dict = {}
    unplaced = {"no-position": 0, "no-node": 0}
    for table, implicit_table in ((calls, False), (implicit, True)):
        by_code: dict = {}
        for code, offset in table:
            by_code.setdefault(code, []).append(offset)
        for code, offsets in by_code.items():
            rel = relative(code)
            positions = list(code.co_positions())
            instructions = list(dis.get_instructions(code))
            before = {}
            previous = []
            for instruction in instructions:
                before[instruction.offset] = (instruction, previous[-1] if previous else None,
                                              # a with block's exit: __exit__(None, None, None)
                                              instruction.opname == "CALL" and instruction.arg == 2 and
                                              [(p.opname, p.argval) for p in previous[-3:]] ==
                                              [("LOAD_CONST", None)] * 3)
                if instruction.opname not in ("EXTENDED_ARG", "NOP", "CACHE"):
                    previous.append(instruction)
            spans, decorators = places.file(rel)[:2]
            for offset in offsets:
                span = positions[offset // 2] if offset // 2 < len(positions) else (None,) * 4
                if span[0] is None or span[2] is None:
                    unplaced["no-position"] += 1
                    continue
                key = (span[0], span[2], span[1], span[3])
                instruction, prior, exit_call = before.get(offset, (None, None, False))
                op = instruction.opname if instruction else ""
                nodes = spans.get(key, [])
                role = "call"
                node = None
                decorator = decorators.get(key)
                if implicit_table:
                    role = op
                    node = next((n for n in nodes if isinstance(n, ast.Attribute)), None)
                elif exit_call:
                    role = "WITH_EXIT"
                elif op == "LOAD_SUPER_ATTR":
                    # super() is called by the instruction that loads super().name: its span is the attribute's.
                    member = next((n for n in nodes if isinstance(n, ast.Attribute)), None)
                    node = member.value if member is not None and isinstance(member.value, ast.Call) else None
                elif decorator is not None and not isinstance(decorator, ast.Call):
                    node = decorator  # a bare decorator: its application is the call of its name
                elif decorator is not None and op == "CALL" and instruction.arg == 0 and prior is not None \
                        and prior.opname in ("MAKE_FUNCTION", "SET_FUNCTION_ATTRIBUTE", "CALL", "CALL_KW"):
                    role = "decorator"  # the application of what the decorator's call returned
                else:
                    node = next((n for n in nodes if isinstance(n, ast.Call)), None)
                    if node is None:
                        unplaced["no-node"] += 1
                        role = type(nodes[0]).__name__ if nodes else "unplaced"
                line, column, name = token(node) if node is not None else (key[0], key[1], "")
                site = (rel, line - 1, column, name, role)
                entry = merged.setdefault(site, {"end": list(key), "callees": set()})
                entry["callees"].update(table[(code, offset)])
    sites = [{"file": rel, "line": line, "column": column, "name": name, "role": role, "end": entry["end"],
              "callees": [described[i] for i in sorted(entry["callees"])]}
             for (rel, line, column, name, role), entry in sorted(merged.items(), key=lambda item: str(item[0]))]
    protocol_items = _serialize_protocol(protocol)
    stats = {"sites": len(sites), "callees": len(described), **counts, **unplaced}
    payload = {
        "exact": True, "python": version, "stats": stats, "sites": sites,
        **({"protocol_events": protocol_items} if protocol_items else {}),
        **(extra or {}),
    }
    with open(path, "w", encoding="utf-8") as stream:
        json.dump(payload, stream)


def write_site(folder: str) -> None:
    folder = os.path.abspath(folder)
    os.makedirs(folder, exist_ok=True)
    with open(os.path.join(folder, "sitecustomize.py"), "w", encoding="utf-8", newline="\n") as stream:
        stream.write(SITE.format(recorder=os.path.abspath(__file__), folder=folder))


if __name__ == "__main__":
    if sys.argv[1:2] == ["site"] and len(sys.argv) == 3:
        write_site(sys.argv[2])
    else:
        sys.exit("usage: python_record.py site <dir>")
elif (os.environ.get("DYN_OUT") or os.environ.get("DYN_INTERVAL_DIR")) and os.environ.get("DYN_ROOT") and hasattr(sys, "monitoring"):
    install(os.environ["DYN_ROOT"], os.environ.get("DYN_OUT") or "")
