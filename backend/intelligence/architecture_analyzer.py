from pathlib import Path
from backend.intelligence.repository_scanner import scan_repository

ENTRY_NAMES = {"main.py", "__main__.py", "app.py", "cli.py", "manage.py", "wsgi.py", "asgi.py", "server.py", "index.js", "index.ts", "index.jsx", "index.tsx", "main.js", "main.ts"}
CONFIG_NAMES = {"pyproject.toml", "package.json", "Cargo.toml", "go.mod", "requirements.txt", "Pipfile", "Dockerfile", "docker-compose.yml", "Makefile", "tsconfig.json"}

def analyze_architecture(root):
    root = Path(root).resolve()
    scan = scan_repository(root)
    files = list(scan.files)
    layers = {}
    for name in files:
        parts = Path(name).parts
        layer = parts[0] if len(parts) > 1 else "(root)"
        layers[layer] = layers.get(layer, 0) + 1
    return {"root": str(root), "entrypoints": sorted(p for p in files if Path(p).name.lower() in ENTRY_NAMES), "configuration_files": sorted(p for p in files if Path(p).name in CONFIG_NAMES or Path(p).name.lower().startswith(".env.example")), "top_level_layers": dict(sorted(layers.items())), "file_count": len(files), "directory_count": len(scan.directories), "note": "Heuristic inventory based on filenames and directory layout."}
