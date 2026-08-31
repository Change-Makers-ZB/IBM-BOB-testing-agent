"""StandardLibraryRegistry — standard library module definitions per language."""

from __future__ import annotations


class StandardLibraryRegistry:
    """Registry of standard library modules per language."""

    _PYTHON_STDLIB = frozenset({
        "os", "sys", "math", "json", "time", "datetime", "typing", "collections",
        "functools", "itertools", "pathlib", "re", "sub_process", "subprocess",
        "urllib", "http", "asyncio", "hashlib", "uuid", "abc", "dataclasses",
        "enum", "copy", "io", "logging", "random", "string", "struct", "threading",
        "inspect", "importlib", "traceback", "warnings", "tempfile", "shutil",
    })

    _JS_TS_STDLIB = frozenset({
        "fs", "path", "http", "https", "os", "crypto", "url", "stream", "events",
        "util", "buffer", "child_process", "querystring", "zlib", "assert", "net",
    })

    _JAVA_STDLIB_PREFIXES = ("java.", "javax.", "jdk.", "sun.", "org.w3c.", "org.xml.")

    _CSHARP_STDLIB_PREFIXES = ("System", "Microsoft.CSharp", "Windows")

    _GO_STDLIB = frozenset({
        "fmt", "os", "io", "math", "net", "http", "sync", "time", "bytes", "errors",
        "encoding", "json", "strings", "strconv", "reflect", "path", "filepath",
        "context", "log", "sort", "bufio", "regexp", "testing", "flag", "database/sql",
    })

    _CPP_STDLIB = frozenset({
        "iostream", "vector", "string", "map", "set", "unordered_map", "unordered_set",
        "memory", "algorithm", "utility", "cmath", "cstdio", "cstdlib", "cstring",
        "fstream", "sstream", "thread", "mutex", "future", "chrono", "exception",
    })

    @classmethod
    def is_stdlib(cls, language: str, module_name: str) -> bool:
        lang = language.lower()
        mod = module_name.strip()

        if lang == "python":
            first_part = mod.split(".")[0]
            return first_part in cls._PYTHON_STDLIB
        elif lang in ("javascript", "typescript"):
            return mod in cls._JS_TS_STDLIB or mod.startswith("node:")
        elif lang == "java":
            return any(mod.startswith(p) for p in cls._JAVA_STDLIB_PREFIXES)
        elif lang == "c#":
            return any(mod.startswith(p) for p in cls._CSHARP_STDLIB_PREFIXES)
        elif lang == "go":
            return mod in cls._GO_STDLIB or "/" not in mod
        elif lang == "c++":
            clean_mod = mod.strip("<>\"")
            return clean_mod in cls._CPP_STDLIB
        return False
