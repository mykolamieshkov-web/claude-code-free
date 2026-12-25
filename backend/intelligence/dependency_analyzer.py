from __future__ import annotations

import ast
import json
import os
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable


DEFAULT_EXCLUDED_DIRS = {
    ".git", ".hg", ".svn", ".venv", "venv", "__pycache__",
    "node_modules", "dist", "build", ".mypy_cache", ".pytest_cache",
    ".ruff_cache", ".tox", ".idea", ".vscode",
}


@dataclass(frozen=True)
class ImportRecord:
    source: str
    target: str
    line: int
    kind: str  # "import" or "from"
    level: int = 0


@dataclass(frozen=True)
class ModuleRecord:
    module: str
    path: str
    is_package: bool


class PythonDependencyAnalyzer:
    """Read-only Python import analyzer. Uses AST; never imports or executes project code."""

    def __init__(
        self,
        root: str | Path,
        *,
        excluded_dirs: Iterable[str] = DEFAULT_EXCLUDED_DIRS,
        max_files: int = 10_000,
    ) -> None:
        self.root = Path(root).expanduser().resolve()
        self.excluded_dirs = set(excluded_dirs)
        self.max_files = max_files

    def analyze(self) -> dict:
        if not self.root.exists():
            raise FileNotFoundError(f"Repository path does not exist: {self.root}")
        if not self.root.is_dir():
            raise NotADirectoryError(f"Repository path is not a directory: {self.root}")

        python_files = self._discover_python_files()
        modules = self._build_module_map(python_files)
        module_names = set(modules)
        edges: set[tuple[str, str]] = set()
        imports: list[ImportRecord] = []
        unresolved: list[dict] = []
        parse_errors: list[dict] = []
        external: set[str] = set()

        for path in python_files:
            source_module = self._module_name(path)
            try:
                source_text = path.read_text(encoding="utf-8")
                tree = ast.parse(source_text, filename=str(path))
            except (UnicodeDecodeError, OSError, SyntaxError) as exc:
                parse_errors.append({
                    "path": self._relative(path),
                    "error": f"{type(exc).__name__}: {exc}",
                })
                continue

            for node in ast.walk(tree):
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        target = alias.name
                        imports.append(ImportRecord(
                            source=source_module, target=target,
                            line=node.lineno, kind="import",
                        ))
                        resolved = self._resolve_absolute(target, module_names)
                        if resolved:
                            edges.add((source_module, resolved))
                        else:
                            external.add(target.split(".", 1)[0])

                elif isinstance(node, ast.ImportFrom):
                    target = self._resolve_from(
                        source_module, path, node.module, node.level, modules
                    )
                    raw_target = "." * node.level + (node.module or "")
                    imports.append(ImportRecord(
                        source=source_module, target=raw_target,
                        line=node.lineno, kind="from", level=node.level,
                    ))

                    if target:
                        resolved = self._resolve_absolute(target, module_names)
                        if resolved:
                            edges.add((source_module, resolved))
                        else:
                            # A from-import may reference a package submodule.
                            matched = self._resolve_from_names(
                                target, [a.name for a in node.names], module_names
                            )
                            if matched:
                                edges.update((source_module, item) for item in matched)
                            else:
                                external.add(target.split(".", 1)[0])
                    elif node.level:
                        unresolved.append({
                            "source": source_module,
                            "import": raw_target,
                            "line": node.lineno,
                            "reason": "relative import could not be resolved",
                        })
                    elif node.module:
                        unresolved.append({
                            "source": source_module,
                            "import": raw_target,
                            "line": node.lineno,
                            "reason": "not found among repository Python modules; may be external",
                        })
                        external.add(node.module.split(".", 1)[0])

        adjacency: dict[str, set[str]] = {name: set() for name in module_names}
        for source, target in edges:
            if source in adjacency:
                adjacency[source].add(target)

        reverse: dict[str, set[str]] = {name: set() for name in module_names}
        for source, targets in adjacency.items():
            for target in targets:
                reverse.setdefault(target, set()).add(source)

        return {
            "root": str(self.root),
            "module_count": len(modules),
            "edge_count": len(edges),
            "modules": [
                asdict(record) for _, record in sorted(modules.items())
            ],
            "dependencies": [
                {"source": source, "target": target}
                for source, target in sorted(edges)
            ],
            "adjacency": {
                name: sorted(targets) for name, targets in sorted(adjacency.items())
            },
            "dependents": {
                name: sorted(reverse.get(name, set()))
                for name in sorted(module_names)
            },
            "external_import_roots": sorted(external),
            "unresolved_imports": unresolved,
            "parse_errors": parse_errors,
            "skipped_python_files": max(0, self._count_python_candidates() - len(python_files)),
        }

    def to_json(self, *, indent: int = 2) -> str:
        return json.dumps(self.analyze(), ensure_ascii=False, indent=indent)

    def _discover_python_files(self) -> list[Path]:
        found: list[Path] = []
        for current, dirs, files in os.walk(self.root, followlinks=False):
            current_path = Path(current)
            dirs[:] = sorted(
                d for d in dirs
                if d not in self.excluded_dirs
                and not (current_path / d).is_symlink()
            )
            for filename in sorted(files):
                path = current_path / filename
                if filename.endswith(".py") and not path.is_symlink():
                    found.append(path)
                    if len(found) >= self.max_files:
                        return found
        return found

    def _count_python_candidates(self) -> int:
        count = 0
        for current, dirs, files in os.walk(self.root, followlinks=False):
            current_path = Path(current)
            dirs[:] = [
                d for d in dirs
                if d not in self.excluded_dirs and not (current_path / d).is_symlink()
            ]
            count += sum(
                1 for name in files
                if name.endswith(".py") and not (current_path / name).is_symlink()
            )
        return count

    def _build_module_map(self, files: list[Path]) -> dict[str, ModuleRecord]:
        result: dict[str, ModuleRecord] = {}
        for path in files:
            name = self._module_name(path)
            result[name] = ModuleRecord(
                module=name,
                path=self._relative(path),
                is_package=path.name == "__init__.py",
            )
        return result

    def _module_name(self, path: Path) -> str:
        relative = path.relative_to(self.root)
        parts = list(relative.parts)
        if parts[-1] == "__init__.py":
            parts = parts[:-1]
        else:
            parts[-1] = Path(parts[-1]).stem
        return ".".join(parts) if parts else self.root.name

    def _resolve_from(
        self,
        source_module: str,
        source_path: Path,
        module: str | None,
        level: int,
        modules: dict[str, ModuleRecord],
    ) -> str | None:
        if level == 0:
            return module
        package_parts = source_module.split(".")
        if source_path.name != "__init__.py":
            package_parts = package_parts[:-1]
        remove_count = max(level - 1, 0)
        if remove_count:
            package_parts = package_parts[: max(0, len(package_parts) - remove_count)]
        if module:
            package_parts.extend(module.split("."))
        return ".".join(package_parts) or None

    @staticmethod
    def _resolve_absolute(target: str, module_names: set[str]) -> str | None:
        candidate = target
        while candidate:
            if candidate in module_names:
                return candidate
            candidate = candidate.rpartition(".")[0]
        return None

    @staticmethod
    def _resolve_from_names(
        base: str, imported_names: list[str], module_names: set[str]
    ) -> set[str]:
        resolved: set[str] = set()
        for name in imported_names:
            candidate = f"{base}.{name}" if base else name
            match = PythonDependencyAnalyzer._resolve_absolute(candidate, module_names)
            if match:
                resolved.add(match)
        return resolved

    def _relative(self, path: Path) -> str:
        return path.relative_to(self.root).as_posix()


def analyze_python_dependencies(root: str | Path) -> dict:
    """Convenience API for callers that need the report as a Python dictionary."""
    return PythonDependencyAnalyzer(root).analyze()


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(
        description="Build a read-only dependency graph from Python imports."
    )
    parser.add_argument("path", nargs="?", default=".", help="Repository root")
    parser.add_argument("--output", "-o", help="Write JSON report to this path")
    parser.add_argument("--max-files", type=int, default=10_000)
    args = parser.parse_args()

    report = PythonDependencyAnalyzer(args.path, max_files=args.max_files).analyze()
    rendered = json.dumps(report, ensure_ascii=False, indent=2)
    if args.output:
        Path(args.output).write_text(rendered + "\n", encoding="utf-8")
        print(f"Dependency report written to {args.output}")
    else:
        print(rendered)
