"""ImportResolver — resolves module import paths across supported languages."""

from __future__ import annotations

import os
from typing import Any


class ImportResolver:
    """Resolves raw import strings to target module paths and file IDs."""

    def resolve_import(
        self,
        *,
        source_relative_path: str,
        import_statement: str,
        language: str,
        all_relative_paths: set[str],
    ) -> tuple[str | None, str]:
        """Resolve an import statement to a target relative path and strategy name.

        Returns (target_relative_path, strategy_name).
        """
        lang = language.lower()
        clean_imp = import_statement.strip()

        if lang == "python":
            return self._resolve_python(source_relative_path, clean_imp, all_relative_paths)
        elif lang in ("javascript", "typescript"):
            return self._resolve_js_ts(source_relative_path, clean_imp, all_relative_paths)
        elif lang == "java":
            return self._resolve_java(source_relative_path, clean_imp, all_relative_paths)
        elif lang == "c#":
            return self._resolve_csharp(source_relative_path, clean_imp, all_relative_paths)
        elif lang == "go":
            return self._resolve_go(source_relative_path, clean_imp, all_relative_paths)
        elif lang == "c++":
            return self._resolve_cpp(source_relative_path, clean_imp, all_relative_paths)
        else:
            return None, "UNKNOWN"

    def _resolve_python(
        self, src_path: str, import_str: str, all_paths: set[str]
    ) -> tuple[str | None, str]:
        # Handle "from services.payment import PaymentService" or "import services.payment"
        cleaned = import_str.replace("from ", "").replace("import ", "").strip()
        mod_part = cleaned.split()[0]

        possible_paths = [
            mod_part.replace(".", "/") + ".py",
            mod_part.replace(".", "/") + "/__init__.py",
            mod_part.split(".")[0] + ".py",
            os.path.join(mod_part.split(".")[0], "__init__.py").replace("\\", "/"),
        ]

        for cand in possible_paths:
            for path in all_paths:
                if path.endswith(cand):
                    return path, "RELATIVE_OR_ABSOLUTE_PATH"

        return None, "STANDARD_LIBRARY_OR_EXTERNAL"

    def _resolve_js_ts(
        self, src_path: str, import_str: str, all_paths: set[str]
    ) -> tuple[str | None, str]:
        # Handle relative imports e.g. "./utils" or "../components/Button"
        if "./" in import_str or "../" in import_str:
            dir_name = os.path.dirname(src_path)
            raw_path = import_str.split("from")[-1].strip(" '\";")
            joined = os.path.normpath(os.path.join(dir_name, raw_path)).replace("\\", "/")

            for ext in ("", ".ts", ".tsx", ".js", ".jsx", "/index.ts", "/index.js"):
                candidate = joined + ext
                if candidate in all_paths:
                    return candidate, "RELATIVE_PATH"

        # Handle tsconfig path aliases e.g. "@/components/ast/..."
        if "@/" in import_str:
            clean_alias = import_str.split("@/")[-1].split("'")[0].split('"')[0]
            for path in all_paths:
                if clean_alias in path:
                    return path, "PROJECT_ALIAS"

        return None, "EXTERNAL_PACKAGE"

    def _resolve_java(
        self, src_path: str, import_str: str, all_paths: set[str]
    ) -> tuple[str | None, str]:
        clean_pkg = import_str.replace("import ", "").rstrip(";")
        java_path = clean_pkg.replace(".", "/") + ".java"

        for path in all_paths:
            if path.endswith(java_path):
                return path, "PACKAGE_LOOKUP"

        return None, "STANDARD_LIBRARY_OR_EXTERNAL"

    def _resolve_csharp(
        self, src_path: str, import_str: str, all_paths: set[str]
    ) -> tuple[str | None, str]:
        clean_ns = import_str.replace("using ", "").rstrip(";")
        for path in all_paths:
            if clean_ns.lower() in path.lower():
                return path, "NAMESPACE_LOOKUP"

        return None, "STANDARD_LIBRARY_OR_EXTERNAL"

    def _resolve_go(
        self, src_path: str, import_str: str, all_paths: set[str]
    ) -> tuple[str | None, str]:
        clean_pkg = import_str.strip('"')
        for path in all_paths:
            if clean_pkg in path:
                return path, "PACKAGE_LOOKUP"

        return None, "STANDARD_LIBRARY_OR_EXTERNAL"

    def _resolve_cpp(
        self, src_path: str, import_str: str, all_paths: set[str]
    ) -> tuple[str | None, str]:
        clean_inc = import_str.strip('<>"#include ')
        for path in all_paths:
            if path.endswith(clean_inc):
                return path, "RELATIVE_PATH"

        return None, "STANDARD_LIBRARY_OR_EXTERNAL"
