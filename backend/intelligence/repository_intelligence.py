from pathlib import Path
from backend.intelligence.repository_scanner import scan_repository
from backend.intelligence.dependency_analyzer import analyze_python_dependencies
from backend.intelligence.architecture_analyzer import analyze_architecture
from backend.intelligence.code_analyzer import analyze_python_code

def build_repository_intelligence(root):
    root = Path(root).resolve()
    scan = scan_repository(root)
    return {"root": str(root), "repository": scan.to_dict(), "dependencies": analyze_python_dependencies(root), "architecture": analyze_architecture(root), "code": analyze_python_code(root)}

def render_intelligence_summary(data, max_chars=12000):
    repo, deps = data.get("repository", {}), data.get("dependencies", {})
    arch, code = data.get("architecture", {}), data.get("code", {})
    lines = ["REPOSITORY INTELLIGENCE (static/read-only)", f"Files: {repo.get('file_count', 0)}; directories: {repo.get('directory_count', 0)}", f"Python modules: {deps.get('module_count', 0)}; dependency edges: {deps.get('edge_count', 0)}", f"External import roots: {len(deps.get('external_import_roots', []))}", f"Unresolved imports: {len(deps.get('unresolved_imports', []))}; dependency parse errors: {len(deps.get('parse_errors', []))}", f"Python symbols: {code.get('symbol_count', 0)}; symbol parse errors: {len(code.get('parse_errors', []))}", "Entrypoints: " + (", ".join(arch.get("entrypoints", [])[:25]) or "not detected"), "Configuration: " + (", ".join(arch.get("configuration_files", [])[:25]) or "not detected"), "Top-level layers:"]
    lines.extend(f"- {name}: {count} files" for name, count in arch.get("top_level_layers", {}).items())
    lines.append("Dependency edges:")
    for edge in deps.get("dependencies", [])[:80]:
        if isinstance(edge, dict):
            lines.append(f"- {edge.get('source', '?')} -> {edge.get('target', '?')}")
    lines.append("Python symbols:")
    for item in code.get("symbols", [])[:100]:
        lines.append(f"- {item['kind']} {item['name']} ({item['file']}:{item['line']})")
    return "\n".join(lines)[:max_chars]
