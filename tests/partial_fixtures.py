"""Shared whole/partial source reading fixtures for snapshot regression tests and W1/W2 reader benchmarks."""
from __future__ import annotations

XMLTEST_FULL = """#include <cstdio>
int helper(int v) { return v; }
int main() {
    int a = helper(1);






    int b = helper(2);
    return a + b;
}
"""

XMLTEST = """#include <cstdio>
int helper(int v) { return v; }
int main() {
    int a = helper(1);
    printf( "Error opening test file.\\n"
            "Is your working directory right?\\n"
    #if defined( _MSC_VER )
            "In Visual Studio set the working directory\\n"
    #endif
          );
    int b = helper(2);
    return a + b;
}
"""

# Per language: (filename, full_source, broken_source, symbol_name, before_line, error_line, after_line, unresolved_reason).
# Line numbers start at 1 and match both full and broken variants explicitly without line-slicing.
PAIRS: dict[str, tuple[str, str, str, str, int, int, int, str | None]] = {
    "c": (
        "main.c",
        XMLTEST_FULL.replace("<cstdio>", "<stdio.h>"),
        XMLTEST.replace("<cstdio>", "<stdio.h>"),
        "helper", 4, 5, 11, None,
    ),
    "cpp": (
        "main.cpp",
        XMLTEST_FULL,
        XMLTEST,
        # Free C++ functions have no lexical binding; a translation unit can add overloads.
        "helper", 4, 5, 11, "included-name-undeclared",
    ),
    "csharp": (
        "A.cs",
        "class A {\n    int Ok() { return 1; }\n    void Run() {\n        int a = Ok();\n"
        "        int b = (1 + 2);\n        int c = Ok();\n    }\n}\n",
        "class A {\n    int Ok() { return 1; }\n    void Run() {\n        int a = Ok();\n"
        "        int b = (1 + );\n        int c = Ok();\n    }\n}\n",
        "Ok", 4, 5, 6, None,
    ),
    "go": (
        "main.go",
        "package main\n\nfunc ok() int { return 1 }\n\nfunc main() {\n\ta := ok()\n\tb := (1 + 2)\n"
        "\tc := ok()\n\t_ = a + b + c\n}\n",
        "package main\n\nfunc ok() int { return 1 }\n\nfunc main() {\n\ta := ok()\n\tb := (1 + )\n"
        "\tc := ok()\n\t_ = a + b + c\n}\n",
        "ok", 6, 7, 8, None,
    ),
    "java": (
        "A.java",
        "class A {\n    int ok() { return 1; }\n    void run() {\n        int a = ok();\n"
        "        int b = (1 + 2);\n        int c = ok();\n    }\n}\n",
        "class A {\n    int ok() { return 1; }\n    void run() {\n        int a = ok();\n"
        "        int b = (1 + );\n        int c = ok();\n    }\n}\n",
        "ok", 4, 5, 6, None,
    ),
    "javascript": (
        "a.js",
        "function ok() { return 1; }\nconst a = ok();\nconst broken = (1 + 2);\nconst b = ok();\n",
        "function ok() { return 1; }\nconst a = ok();\nconst broken = (1 + );\nconst b = ok();\n",
        "ok", 2, 3, 4, None,
    ),
    "kotlin": (
        "A.kt",
        "fun ok(): Int = 1\nfun run() {\n    val a = ok()\n    val b = (1 + 2)\n    val c = ok()\n}\n",
        "fun ok(): Int = 1\nfun run() {\n    val a = ok()\n    val b = (1 + )\n    val c = ok()\n}\n",
        "ok", 3, 4, 5, None,
    ),
    "rust": (
        "main.rs",
        "fn ok() -> i32 { 1 }\nfn main() {\n    let a = ok();\n    let b = (1 + 2);\n    let c = ok();\n}\n",
        "fn ok() -> i32 { 1 }\nfn main() {\n    let a = ok();\n    let b = (1 + );\n    let c = ok();\n}\n",
        "ok", 3, 4, 5, None,
    ),
    "typescript": (
        "a.ts",
        "function ok(): number { return 1; }\nconst a = ok();\nconst broken: number = (1 + 2);\nconst b = ok();\n",
        "function ok(): number { return 1; }\nconst a = ok();\nconst broken: number = (1 + );\nconst b = ok();\n",
        "ok", 2, 3, 4, None,
    ),
}

# Backwards-compatible projection for partial-reading regression tests:
# language -> (filename, broken_source, before_line, error_line, after_line)
BROKEN: dict[str, tuple[str, str, int, int, int]] = {
    lang: (path, broken, before, error, after)
    for lang, (path, _full, broken, _name, before, error, after, _reason) in PAIRS.items()
}
