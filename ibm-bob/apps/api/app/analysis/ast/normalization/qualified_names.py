"""
Qualified name builder — deterministic, language-specific strategies.

Each function takes context and returns a canonical qualified name string.
These names are stable across re-parses of the same source at the same version.
"""

from __future__ import annotations

import posixpath


def build_python_qname(
    *,
    file_relative_path: str,
    class_chain: list[str],
    name: str,
) -> str:
    """Build a Python qualified name.

    Strategy: module.ClassName.method_name
    Module is derived from the file path (slashes → dots, .py stripped).

    Example:
        backend/models/user.py + ["User"] + "get_id" → backend.models.user.User.get_id
    """
    # Convert path separators and strip extension
    module = file_relative_path.replace("\\", "/")
    if module.endswith((".py", ".pyw", ".pyi")):
        module = module.rsplit(".", 1)[0]
    module = module.replace("/", ".")
    parts = [module] + class_chain + [name]
    return ".".join(p for p in parts if p)


def build_javascript_qname(
    *,
    class_chain: list[str],
    name: str,
) -> str:
    """Build a JavaScript/JSX qualified name.

    Strategy: ClassName.methodName (no module path since JS has no standard module system).
    """
    parts = class_chain + [name]
    return ".".join(p for p in parts if p)


def build_typescript_qname(
    *,
    namespace_chain: list[str],
    class_chain: list[str],
    name: str,
) -> str:
    """Build a TypeScript qualified name.

    Strategy: Namespace.ClassName.methodName
    """
    parts = namespace_chain + class_chain + [name]
    return ".".join(p for p in parts if p)


def build_java_qname(
    *,
    package: str | None,
    class_chain: list[str],
    name: str,
) -> str:
    """Build a Java qualified name.

    Strategy: com.example.ClassName.methodName
    """
    parts = []
    if package:
        parts.append(package)
    parts.extend(class_chain)
    parts.append(name)
    return ".".join(p for p in parts if p)


def build_csharp_qname(
    *,
    namespace: str | None,
    class_chain: list[str],
    name: str,
) -> str:
    """Build a C# qualified name.

    Strategy: Namespace.ClassName.MethodName
    """
    parts = []
    if namespace:
        parts.append(namespace)
    parts.extend(class_chain)
    parts.append(name)
    return ".".join(p for p in parts if p)


def build_go_qname(
    *,
    package: str | None,
    receiver_type: str | None,
    name: str,
) -> str:
    """Build a Go qualified name.

    Strategy: packageName.ReceiverType.FunctionName (if method)
              packageName.FunctionName (if function)
    """
    parts = []
    if package:
        parts.append(package)
    if receiver_type:
        parts.append(receiver_type)
    parts.append(name)
    return ".".join(p for p in parts if p)


def build_cpp_qname(
    *,
    namespace_chain: list[str],
    class_chain: list[str],
    name: str,
) -> str:
    """Build a C++ qualified name.

    Strategy: ns::ClassName::methodName
    """
    parts = namespace_chain + class_chain + [name]
    return "::".join(p for p in parts if p)


def build_generic_qname(
    *,
    context_chain: list[str],
    name: str,
    separator: str = ".",
) -> str:
    """Fallback: join context parts with separator."""
    parts = context_chain + [name]
    return separator.join(p for p in parts if p)
