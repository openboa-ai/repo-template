"""Reusable self-teaching AST architecture & Python contract fitness template.

Copy into `tests/unit/test_architecture.py`, adjust `SRC_ROOT` / `LAYER_RANK`, and wire
into `pytest` so architectural invariants fail closed with exact remediation recipes.
"""

from __future__ import annotations

import ast
import io
import pathlib
import re
import tokenize

REPO_ROOT = pathlib.Path(__file__).resolve().parents[2]
SRC_ROOT = REPO_ROOT / "src"
MAX_SRC_MODULE_LINES = 550
# Scoped Exception Protocol: record genuinely cohesive deep modules here with rationale
# (relative POSIX path -> reason) rather than fracturing them into shallow pass-through shards.
DEEP_MODULE_EXCEPTIONS: dict[str, str] = {}
PURE_CORE_DIRS: frozenset[str] = frozenset({"foundation", "domain", "core"})
_SUPPRESSION_RE = re.compile(
    r"#\s*(?:type\s*:\s*ignore|noqa|flake8\s*:\s*noqa|ruff\s*:\s*(?:noqa|disable)|"
    r"mypy\s*:\s*(?:ignore-errors|disable-error-code|allow-|disallow-[a-z-]*\s*=\s*false|"
    r"check-untyped-defs\s*=\s*false))\b",
    re.IGNORECASE,
)
_BANNED_CLOCK_ENV_CHAINS: frozenset[tuple[str, ...]] = frozenset(
    {
        ("datetime", "now"),
        ("datetime", "today"),
        ("datetime", "utcnow"),
        ("datetime", "datetime", "now"),
        ("datetime", "datetime", "today"),
        ("datetime", "datetime", "utcnow"),
        ("datetime", "date", "today"),
        ("date", "today"),
        ("time", "time"),
        ("time", "time_ns"),
        ("time", "monotonic"),
        ("time", "monotonic_ns"),
        ("time", "perf_counter"),
        ("os", "environ"),
        ("os", "environb"),
        ("os", "getenv"),
        ("os", "getenvb"),
    }
)
_MUTABLE_CTOR_NAMES: frozenset[str] = frozenset({"dict", "list", "set"})


def _iter_py_files(root: pathlib.Path) -> list[pathlib.Path]:
    if not root.is_dir():
        return []
    return sorted(p for p in root.rglob("*.py") if "__pycache__" not in p.parts)


def _rel(path: pathlib.Path) -> str:
    try:
        return path.relative_to(REPO_ROOT).as_posix()
    except ValueError:
        return path.as_posix()


def _attr_chain(node: ast.AST) -> tuple[str, ...]:
    if isinstance(node, ast.Name):
        return (node.id,)
    if isinstance(node, ast.Attribute):
        parent = _attr_chain(node.value)
        return (*parent, node.attr) if parent else ()
    return ()


def check_module_size(root: pathlib.Path) -> list[str]:
    """Return violations for production modules exceeding `MAX_SRC_MODULE_LINES` without exception."""
    violations: list[str] = []
    for py_file in _iter_py_files(root):
        rel_path = _rel(py_file)
        if rel_path in DEEP_MODULE_EXCEPTIONS:
            continue
        line_count = len(py_file.read_text(encoding="utf-8").splitlines())
        if line_count > MAX_SRC_MODULE_LINES:
            violations.append(
                f"{rel_path}:1: [Principle #1] module has {line_count} lines "
                f"(max {MAX_SRC_MODULE_LINES}) -> HOW TO FIX: Split distinct responsibilities into "
                "cohesive sibling modules, or—if this is one indivisible deep module—record a "
                "scoped rationale in DEEP_MODULE_EXCEPTIONS (never slice into shallow wrappers)."
            )
    return violations


def check_any_and_suppressions(root: pathlib.Path) -> list[str]:
    """Forbid `typing.Any` (import or attribute) and lint/type suppression comments."""
    violations: list[str] = []
    for py_file in _iter_py_files(root):
        text = py_file.read_text(encoding="utf-8")
        violations.extend(
            f"{_rel(py_file)}:{tok.start[0]}: [Principle #1] lint/type suppression "
            "comment -> HOW TO FIX: Fix the root typing or lint defect instead."
            for tok in tokenize.generate_tokens(io.StringIO(text).readline)
            if tok.type == tokenize.COMMENT and _SUPPRESSION_RE.search(tok.string)
        )
        tree = ast.parse(text, filename=str(py_file))
        typing_aliases = _collect_typing_aliases(tree)
        for node in ast.walk(tree):
            if (
                isinstance(node, ast.ImportFrom)
                and node.module in {"typing", "typing_extensions"}
                and any(alias.name == "Any" for alias in node.names)
            ):
                violations.append(
                    f"{_rel(py_file)}:{node.lineno}: [Principle #1] disallowed Any import "
                    "-> HOW TO FIX: Use `object`, TypedDict/dataclass, or explicit union."
                )
            elif (
                isinstance(node, ast.Attribute)
                and node.attr == "Any"
                and isinstance(node.value, ast.Name)
                and node.value.id in typing_aliases
            ):
                violations.append(
                    f"{_rel(py_file)}:{node.lineno}: [Principle #1] disallowed "
                    f"`{node.value.id}.Any` -> HOW TO FIX: Use `object` or typed union."
                )
    return violations


def _collect_typing_aliases(tree: ast.AST) -> set[str]:
    aliases: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name in {"typing", "typing_extensions"}:
                    aliases.add(alias.asname or alias.name)
    return aliases


def check_float_money_fields(root: pathlib.Path) -> list[str]:
    """Ensure every `*_micros` / `*_cents` / `*_bps` variable, attribute, or arg is `int`."""
    violations: list[str] = []
    for py_file in _iter_py_files(root):
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        for node in ast.walk(tree):
            if isinstance(node, ast.AnnAssign):
                name = _ann_target_name(node.target)
                ann = ast.unparse(node.annotation)
                if name and name.endswith(("_micros", "_cents", "_bps")) and "float" in ann:
                    violations.append(
                        f"{_rel(py_file)}:{node.lineno}: [Principle #5] float money field "
                        f"'{name}: {ann}' -> HOW TO FIX: Use exact integer `int` units."
                    )
            elif isinstance(node, ast.arg) and node.annotation is not None:
                ann = ast.unparse(node.annotation)
                if node.arg.endswith(("_micros", "_cents", "_bps")) and "float" in ann:
                    violations.append(
                        f"{_rel(py_file)}:{node.lineno}: [Principle #5] float money arg "
                        f"'{node.arg}: {ann}' -> HOW TO FIX: Use exact integer `int` units."
                    )
    return violations


def _ann_target_name(target: ast.AST) -> str:
    if isinstance(target, ast.Name):
        return target.id
    if isinstance(target, ast.Attribute):
        return target.attr
    return ""


def _collect_suppress_aliases(tree: ast.AST) -> set[str]:
    names: set[str] = {"suppress"}
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module == "contextlib":
            for alias in node.names:
                if alias.name == "suppress":
                    names.add(alias.asname or alias.name)
    return names


def _broad_exc_name(arg: ast.AST) -> str | None:
    chain = _attr_chain(arg)
    if chain and chain[-1] in {"Exception", "BaseException"}:
        return ".".join(chain)
    return None


def check_broad_suppress(root: pathlib.Path) -> list[str]:
    """Forbid `contextlib.suppress(Exception | BaseException)` via attribute or alias."""
    violations: list[str] = []
    for py_file in _iter_py_files(root):
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        suppress_names = _collect_suppress_aliases(tree)
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            is_suppress = (
                isinstance(node.func, ast.Attribute) and node.func.attr == "suppress"
            ) or (isinstance(node.func, ast.Name) and node.func.id in suppress_names)
            if not is_suppress:
                continue
            for arg in node.args:
                exc_name = _broad_exc_name(arg)
                if exc_name is not None:
                    violations.append(
                        f"{_rel(py_file)}:{node.lineno}: [Principle #5] broad "
                        f"`suppress({exc_name})` -> HOW TO FIX: Suppress narrow typed errors."
                    )
    return violations


def check_mutable_module_globals(root: pathlib.Path) -> list[str]:
    """Ban mutable module-level global lists, sets, dicts, and comprehensions in `src/`."""
    violations: list[str] = []
    for py_file in _iter_py_files(root):
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        for stmt in tree.body:
            if isinstance(stmt, ast.AnnAssign) and isinstance(stmt.target, ast.Name):
                if _is_mutable_initializer(stmt.value):
                    violations.append(
                        f"{_rel(py_file)}:{stmt.lineno}: [Principle #3] mutable global "
                        f"'{stmt.target.id}' -> HOW TO FIX: Use `tuple`, `frozenset`, "
                        "`MappingProxyType`, or instance state."
                    )
            elif isinstance(stmt, ast.Assign) and _is_mutable_initializer(stmt.value):
                violations.extend(
                    f"{_rel(py_file)}:{stmt.lineno}: [Principle #3] mutable global "
                    f"'{tgt.id}' -> HOW TO FIX: Use `tuple`, `frozenset`, "
                    "`MappingProxyType`, or instance state."
                    for tgt in stmt.targets
                    if isinstance(tgt, ast.Name)
                )
    return violations


def _is_mutable_initializer(value: ast.AST | None) -> bool:
    if isinstance(
        value,
        (ast.List, ast.Set, ast.Dict, ast.ListComp, ast.SetComp, ast.DictComp),
    ):
        return True
    return (
        isinstance(value, ast.Call)
        and isinstance(value.func, ast.Name)
        and value.func.id in _MUTABLE_CTOR_NAMES
    )


def check_pure_core_clock_and_env(root: pathlib.Path) -> list[str]:
    """Ban direct wall-clock and `os.environ` reads (including dotted/aliased) in pure cores."""
    violations: list[str] = []
    for py_file in _iter_py_files(root):
        rel_dirs = py_file.relative_to(root).parts[:-1]
        if py_file.name == "clock.py" or not (set(rel_dirs) & PURE_CORE_DIRS):
            continue
        tree = ast.parse(py_file.read_text(encoding="utf-8"), filename=str(py_file))
        mod_aliases, direct_banned = _collect_clock_env_imports(tree)
        for node in ast.walk(tree):
            if isinstance(node, ast.Attribute):
                chain = _attr_chain(node)
                if len(chain) >= 2:
                    resolved = (mod_aliases.get(chain[0], chain[0]), *chain[1:])
                    if resolved in _BANNED_CLOCK_ENV_CHAINS:
                        violations.append(
                            f"{_rel(py_file)}:{node.lineno}: [Principle #3] direct "
                            f"`{'.'.join(resolved)}` in pure core -> HOW TO FIX: Inject "
                            "`Clock` or config explicitly."
                        )
            elif isinstance(node, ast.Name) and node.id in direct_banned:
                violations.append(
                    f"{_rel(py_file)}:{node.lineno}: [Principle #3] direct "
                    f"`{direct_banned[node.id]}` in pure core -> HOW TO FIX: Inject "
                    "`Clock` or config explicitly."
                )
    return violations


def _collect_clock_env_imports(tree: ast.AST) -> tuple[dict[str, str], dict[str, str]]:
    mod_aliases: dict[str, str] = {}
    direct_banned: dict[str, str] = {}
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name in {"os", "time", "datetime"}:
                    mod_aliases[alias.asname or alias.name] = alias.name
        elif isinstance(node, ast.ImportFrom) and node.module in {"os", "time", "datetime"}:
            for alias in node.names:
                if (node.module, alias.name) in _BANNED_CLOCK_ENV_CHAINS:
                    direct_banned[alias.asname or alias.name] = f"{node.module}.{alias.name}"
                elif alias.name in {"datetime", "date"}:
                    mod_aliases[alias.asname or alias.name] = alias.name
    return mod_aliases, direct_banned


def extract_package_imports(tree: ast.AST, root_package: str) -> list[tuple[int, str]]:
    """Extract normalized module targets under `root_package`, failing closed on relatives."""
    found: list[tuple[int, str]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            found.extend(
                (node.lineno, alias.name)
                for alias in node.names
                if alias.name == root_package or alias.name.startswith(f"{root_package}.")
            )
        elif isinstance(node, ast.ImportFrom):
            if node.level > 0:
                found.append((node.lineno, f"<relative:{node.level}:{node.module or ''}>"))
            elif node.module == root_package:
                found.extend((node.lineno, f"{root_package}.{alias.name}") for alias in node.names)
            elif node.module and node.module.startswith(f"{root_package}."):
                found.append((node.lineno, node.module))
    return found


def test_cohesive_module_size_ceiling() -> None:
    """Enforce `<= 550` LOC per production Python module."""
    assert check_module_size(SRC_ROOT) == []


def test_zero_any_and_zero_lint_suppressions() -> None:
    """Forbid `typing.Any` and inline lint/type suppressions."""
    assert check_any_and_suppressions(SRC_ROOT) == []


def test_zero_float_money_fields() -> None:
    """Ensure every monetary field and parameter uses exact `int`."""
    assert check_float_money_fields(SRC_ROOT) == []


def test_zero_broad_contextlib_suppress() -> None:
    """Forbid broad `suppress(Exception | BaseException)`."""
    assert check_broad_suppress(SRC_ROOT) == []


def test_zero_mutable_module_globals_in_src() -> None:
    """Ban mutable module-level globals in `src/`."""
    assert check_mutable_module_globals(SRC_ROOT) == []


def test_pure_core_no_direct_wall_clock_or_env() -> None:
    """Ban direct wall-clock and `os.environ` reads inside pure domain packages."""
    assert check_pure_core_clock_and_env(SRC_ROOT) == []
