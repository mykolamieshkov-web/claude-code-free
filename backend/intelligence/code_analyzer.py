import ast
from pathlib import Path
from backend.intelligence.repository_scanner import scan_repository

def analyze_python_code(root):
    root = Path(root).resolve()
    scan = scan_repository(root)
    symbols, errors = [], []
    files = [p for p in scan.files if Path(p).suffix.lower() in {".py", ".pyi"}]
    for relative in files:
        try:
            tree = ast.parse((root / relative).read_text(encoding="utf-8"), filename=relative)
        except (OSError, UnicodeError, SyntaxError) as exc:
            errors.append({"file": relative, "error": str(exc)})
            continue
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                symbols.append({"file": relative, "kind": "class", "name": node.name, "line": node.lineno})
                for item in node.body:
                    if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                        symbols.append({"file": relative, "kind": "method", "class": node.name, "name": item.name, "line": item.lineno, "async": isinstance(item, ast.AsyncFunctionDef)})
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                if not any(isinstance(parent, ast.ClassDef) and node in parent.body for parent in ast.walk(tree)):
                    symbols.append({"file": relative, "kind": "function", "name": node.name, "line": node.lineno, "async": isinstance(node, ast.AsyncFunctionDef)})
    symbols.sort(key=lambda x: (x["file"], x["line"], x["kind"], x["name"]))
    return {"root": str(root), "python_file_count": len(files), "symbol_count": len(symbols), "symbols": symbols, "parse_errors": errors}
