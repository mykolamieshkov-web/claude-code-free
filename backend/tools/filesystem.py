from pathlib import Path


def read_text_file(root: Path, relative_path: str) -> str:
    """Read a text file only when it resolves inside the selected root."""
    root = root.resolve()
    target = (root / relative_path).resolve()
    if target != root and root not in target.parents:
        raise PermissionError("Path escapes the selected repository.")
    if target.is_symlink() or not target.is_file():
        raise FileNotFoundError(relative_path)
    return target.read_text(encoding="utf-8")
