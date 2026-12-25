#!/bin/bash
# Repository Intelligence Stage 2
# Запуск: source ./install_repository_intelligence.sh

_install_repository_intelligence() {
    if [[ ! -f "backend/agent/context_manager.py" ||
          ! -f "backend/intelligence/dependency_analyzer.py" ||
          ! -f "backend/intelligence/repository_scanner.py" ]]; then
        echo "ERROR: Запусти установщик из корня проекта."
        return 1
    fi

    if ! command -v python3 >/dev/null 2>&1; then
        echo "ERROR: python3 не найден."
        return 1
    fi

    python3 - <<'PYCODE'
import ast
import shutil
from pathlib import Path
from datetime import datetime

root = Path.cwd()
intel = root / "backend/intelligence"
context_path = root / "backend/agent/context_manager.py"

context = context_path.read_text(encoding="utf-8")

# Не допускаем повторную интеграцию.
if "build_repository_intelligence" in context:
    raise SystemExit(
        "STOP: Repository Intelligence уже подключён к context_manager.py."
    )

# Проверяем структуру существующего context_manager.py.
anchors = [
    "from backend.intelligence.repository_scanner import scan_repository",
    "    omitted_files: int",
    '            "Relevant file contents:",',
    "    return RepositoryContext(",
    "        omitted,\n    )",
]

for anchor in anchors:
    if anchor not in context:
        raise SystemExit(
            f"STOP: Не найден ожидаемый фрагмент context_manager.py: {anchor!r}"
        )

modules = {
    "architecture_analyzer.py": r'''
from pathlib import Path
from backend.intelligence.repository_scanner import scan_repository

ENTRY_NAMES = {
    "main.py", "__main__.py", "app.py", "cli.py",
    "manage.py", "wsgi.py", "asgi.py", "server.py",
    "index.js", "index.ts", "index.jsx", "index.tsx",
    "main.js", "main.ts",
}

CONFIG_NAMES = {
    "pyproject.toml", "package.json", "Cargo.toml",
    "go.mod", "requirements.txt", "Pipfile",
    "Dockerfile", "docker-compose.yml",
    "Makefile", "tsconfig.json",
}

def analyze_architecture(root):
    root = Path(root).resolve()
    scan = scan_repository(root)
    files = list(scan.files)
    layers = {}

    for name in files:
        parts = Path(name).parts
        key = parts[0] if len(parts) > 1 else "(root)"
        layers[key] = layers.get(key, 0) + 1

    return {
        "root": str(root),
        "entrypoints": sorted(
            p for p in files if Path(p).name.lower() in ENTRY_NAMES
        ),
        "configuration_files": sorted(
            p for p in files
            if Path(p).name in CONFIG_NAMES
            or Path(p).name.lower().startswith(".env.example")
        ),
        "top_level_layers": dict(sorted(layers.items())),
        "file_count": len(files),
        "directory_count": len(scan.directories),
        "note": "Heuristic inventory based on filenames and directory layout.",
    }
''',

    "code_analyzer.py": r'''
import ast
from pathlib import Path
from backend.intelligence.repository_scanner import scan_repository

def analyze_python_code(root):
    root = Path(root).resolve()
    scan = scan_repository(root)
    symbols = []
    errors = []

    files = [
        p for p in scan.files
        if Path(p).suffix.lower() in {".py", ".pyi"}
    ]

    for relative in files:
        try:
            source = (root / relative).read_text(encoding="utf-8")
            tree = ast.parse(source, filename=relative)
        except (OSError, UnicodeError, SyntaxError) as exc:
            errors.append({"file": relative, "error": str(exc)})
            continue

        for node in tree.body:
            if isinstance(node, ast.ClassDef):
                symbols.append({
                    "file": relative,
                    "kind": "class",
                    "name": node.name,
                    "line": node.lineno,
                })

                for item in node.body:
                    if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        symbols.append({
                            "file": relative,
                            "kind": "method",
                            "class": node.name,
                            "name": item.name,
                            "line": item.lineno,
                            "async": isinstance(item, ast.AsyncFunctionDef),
                        })

            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                symbols.append({
                    "file": relative,
                    "kind": "function",
                    "name": node.name,
                    "line": node.lineno,
                    "async": isinstance(node, ast.AsyncFunctionDef),
                })

    symbols.sort(
        key=lambda item: (
            item["file"], item["line"], item["kind"], item["name"]
        )
    )

    return {
        "root": str(root),
        "python_file_count": len(files),
        "symbol_count": len(symbols),
        "symbols": symbols,
        "parse_errors": errors,
    }
''',

    "impact_analyzer.py": r'''
from collections import deque

def analyze_change_impact(graph, target):
    target = str(target).replace("\\", "/").removeprefix("./")

    module_map = {}

    for item in graph.get("modules", []):
        if not isinstance(item, dict):
            continue

        name = (
            item.get("module")
            or item.get("name")
            or item.get("module_name")
        )
        path = (
            item.get("path")
            or item.get("file")
            or item.get("relative_path")
        )

        if name:
            module_map[
                str(path or str(name).replace(".", "/") + ".py")
            ] = str(name)

    target_module = module_map.get(
        target,
        target[:-3].replace("/", ".")
        if target.endswith(".py") else target,
    )

    reverse = {}

    for edge in graph.get("dependencies", []):
        if isinstance(edge, dict):
            source = edge.get("source")
            dependency = edge.get("target")
        elif isinstance(edge, (list, tuple)) and len(edge) >= 2:
            source, dependency = edge[0], edge[1]
        else:
            continue

        if source and dependency:
            reverse.setdefault(str(dependency), set()).add(str(source))

    direct = sorted(reverse.get(target_module, set()))
    seen = set(direct)
    queue = deque(direct)

    while queue:
        current = queue.popleft()

        for dependent in reverse.get(current, set()):
            if dependent != target_module and dependent not in seen:
                seen.add(dependent)
                queue.append(dependent)

    return {
        "target": target,
        "resolved_module": target_module,
        "direct_dependents": direct,
        "transitive_dependents": sorted(seen - set(direct)),
        "affected_modules": sorted(seen),
        "impact_count": len(seen),
        "note": "Static dependency graph only; runtime and dynamic imports may be absent.",
    }
''',

    "repository_intelligence.py": r'''
from pathlib import Path

from backend.intelligence.repository_scanner import scan_repository
from backend.intelligence.dependency_analyzer import analyze_python_dependencies
from backend.intelligence.architecture_analyzer import analyze_architecture
from backend.intelligence.code_analyzer import analyze_python_code


def build_repository_intelligence(root):
    root = Path(root).resolve()
    scan = scan_repository(root)

    return {
        "root": str(root),
        "repository": scan.to_dict(),
        "dependencies": analyze_python_dependencies(root),
        "architecture": analyze_architecture(root),
        "code": analyze_python_code(root),
    }


def render_intelligence_summary(data, max_chars=12000):
    repo = data.get("repository", {})
    deps = data.get("dependencies", {})
    arch = data.get("architecture", {})
    code = data.get("code", {})

    lines = [
        "REPOSITORY INTELLIGENCE (static/read-only)",
        f"Files: {repo.get('file_count', 0)}; directories: {repo.get('directory_count', 0)}",
        f"Python modules: {deps.get('module_count', 0)}; dependency edges: {deps.get('edge_count', 0)}",
        f"External import roots: {len(deps.get('external_import_roots', []))}",
        f"Unresolved imports: {len(deps.get('unresolved_imports', []))}",
        f"Dependency parse errors: {len(deps.get('parse_errors', []))}",
        f"Python symbols: {code.get('symbol_count', 0)}",
        f"Symbol parse errors: {len(code.get('parse_errors', []))}",
        "Entrypoints: " + (
            ", ".join(arch.get("entrypoints", [])[:25]) or "not detected"
        ),
        "Configuration: " + (
            ", ".join(arch.get("configuration_files", [])[:25])
            or "not detected"
        ),
        "Top-level layers:",
    ]

    lines.extend(
        f"- {name}: {count} files"
        for name, count in arch.get("top_level_layers", {}).items()
    )

    lines.append("Dependency edges:")

    for edge in deps.get("dependencies", [])[:80]:
        if isinstance(edge, dict):
            lines.append(
                f"- {edge.get('source', '?')} -> {edge.get('target', '?')}"
            )

    lines.append("Python symbols:")

    for item in code.get("symbols", [])[:100]:
        lines.append(
            f"- {item['kind']} {item['name']} "
            f"({item['file']}:{item['line']})"
        )

    return "\n".join(lines)[:max_chars]
'''
}

# Подготавливаем интеграцию в памяти, не меняя исходный файл.
context = context.replace(
    "from backend.intelligence.repository_scanner import scan_repository",
    "from backend.intelligence.repository_scanner import scan_repository\n"
    "from backend.intelligence.repository_intelligence import "
    "build_repository_intelligence, render_intelligence_summary",
    1,
)

context = context.replace(
    "    omitted_files: int\n",
    "    omitted_files: int\n    intelligence: dict\n",
    1,
)

context = context.replace(
    '            "Relevant file contents:",',
    '            "Repository intelligence:",\n'
    '            render_intelligence_summary(self.intelligence, '
    'max_chars=min(limit // 3, 12000)),\n'
    '            "",\n'
    '            "Relevant file contents:",',
    1,
)

context = context.replace(
    "    return RepositoryContext(\n",
    "    intelligence = build_repository_intelligence(root)\n"
    "    return RepositoryContext(\n",
    1,
)

context = context.replace(
    "        omitted,\n    )",
    "        omitted,\n        intelligence,\n    )",
    1,
)

# Проверяем синтаксис всех файлов до записи.
for filename, source in modules.items():
    try:
        ast.parse(source, filename=filename)
    except SyntaxError as exc:
        raise SystemExit(
            f"STOP: Ошибка Python в {filename}: {exc}"
        ) from exc

try:
    ast.parse(context, filename="context_manager.py")
except SyntaxError as exc:
    raise SystemExit(
        f"STOP: Ошибка интеграции context_manager.py: {exc}"
    ) from exc

# Резервная копия исходного context_manager.py.
backup = root / (
    ".intelligence-stage2-backup-"
    + datetime.now().strftime("%Y%m%d-%H%M%S")
)
backup.mkdir(parents=True, exist_ok=False)
shutil.copy2(context_path, backup / "context_manager.py")

# Записываем новые модули и интеграцию.
intel.mkdir(parents=True, exist_ok=True)

for filename, source in modules.items():
    (intel / filename).write_text(
        source.strip() + "\n",
        encoding="utf-8",
    )

context_path.write_text(context, encoding="utf-8")

print("Repository Intelligence Stage 2 installed.")
print(f"Backup: {backup}")
PYCODE

    local status=$?

    if [[ $status -ne 0 ]]; then
        echo "ERROR: Repository Intelligence installation failed."
        return "$status"
    fi

    return 0
}

_install_repository_intelligence
_install_status=$?
unset -f _install_repository_intelligence

if [[ $_install_status -ne 0 ]]; then
    return "$_install_status" 2>/dev/null || exit "$_install_status"
fi

unset _install_status