"""Static, fail-closed dependency gate for the seven Genesis modules."""
import ast
import graphlib
from pathlib import Path


ALLOWED = {
    "contracts": set(),
    "domain": {"contracts"},
    "ports": {"contracts"},
    "runtime": {"contracts", "domain", "ports"},
    "drivers": {"contracts", "ports"},
    "interfaces": {"contracts", "ports"},
    "bootstrap": {"contracts", "ports", "runtime", "drivers", "interfaces"},
    "__init__": set(),
    "__main__": {"bootstrap"},
}
STDLIB = {
    "contracts": {"dataclasses", "re"},
    "domain": {"dataclasses"},
    "ports": {"typing"},
    "runtime": {"collections.abc"},
    "drivers": {"hashlib", "pathlib", "sqlite3"},
    "interfaces": {"argparse", "json", "pathlib", "sys"},
    "bootstrap": {"collections.abc", "contextlib", "pathlib", "sqlite3"},
    "__init__": set(),
    "__main__": set(),
}
ROLES = tuple(name for name in ALLOWED if not name.startswith("__"))


def check_source(role: str, source: str) -> set[str]:
    if role not in ALLOWED:
        raise ValueError(f"unknown module {role}")
    targets = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.Name) and node.id in {"__import__", "exec", "eval"}:
            raise ValueError(f"{role}:{node.lineno}: dynamic loader")
        if isinstance(node, ast.Attribute) and node.attr in {"__import__", "import_module"}:
            raise ValueError(f"{role}:{node.lineno}: dynamic loader")
        if isinstance(node, ast.Import):
            imports = [item.name for item in node.names]
        elif isinstance(node, ast.ImportFrom):
            if node.level > 1 or any(item.name == "*" for item in node.names):
                raise ValueError(f"{role}:{node.lineno}: unbounded import")
            base = node.module or ""
            if node.level:
                base = "lyomenos" + ("." + base if base else "")
            imports = ([f"lyomenos.{item.name}" for item in node.names]
                       if base == "lyomenos" else [base])
        else:
            continue
        for name in imports:
            if name in STDLIB[role]:
                continue
            dep = name.removeprefix("lyomenos.")
            if not name.startswith("lyomenos.") or dep not in ALLOWED[role]:
                raise ValueError(f"{role}:{node.lineno}: forbidden import {name}")
            targets.add(dep)
    return targets


def audit(root: Path) -> dict[str, set[str]]:
    if root.is_symlink() or not root.is_dir():
        raise ValueError("missing or linked package")
    entries = [p for p in root.iterdir() if p.name != "__pycache__"]
    if any(p.is_symlink() or not p.is_file() for p in entries):
        raise ValueError("package contains unclassified or linked code")
    if {p.name for p in entries} != {name + ".py" for name in ALLOWED}:
        raise ValueError("missing or unclassified module")
    graph = {p.stem: check_source(p.stem, p.read_text(encoding="utf-8")) for p in entries}
    if any(ROLES.index(dst) >= ROLES.index(src) for src in ROLES for dst in ALLOWED[src]):
        raise ValueError("policy is not strictly lower triangular")
    tuple(graphlib.TopologicalSorter(graph).static_order())
    return graph


if __name__ == "__main__":
    deps = audit(Path(__file__).resolve().parents[1] / "lyomenos")
    print("row uses column:", *ROLES)
    for role in ROLES:
        print(role, *(int(other in deps[role]) for other in ROLES))
    print("checked role edges:", sum(len(deps[role]) for role in ROLES))
