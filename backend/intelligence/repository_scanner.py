from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

IGNORED_DIRS = {
    ".git", ".venv", "venv", "__pycache__", "node_modules",
    ".next", ".nuxt", "dist", "build", ".idea", ".vscode",
    ".pytest_cache", ".mypy_cache", ".ruff_cache",
}
TEXT_SUFFIXES = {
    ".py", ".pyi", ".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs",
    ".json", ".md", ".mdx", ".toml", ".yaml", ".yml", ".ini",
    ".cfg", ".sh", ".bash", ".zsh", ".html", ".css", ".scss",
    ".sql", ".rs", ".go", ".java", ".kt", ".swift", ".c", ".h",
    ".cpp", ".hpp", ".cs", ".rb", ".php", ".vue", ".svelte",
}
MAX_FILES = 5000


@dataclass(frozen=True)
class RepositoryScan:
    root: str
    files: tuple[str, ...]
    directories: tuple[str, ...]
    skipped_files: int

    def to_dict(self) -> dict:
        return {
            "root": self.root,
            "file_count": len(self.files),
            "directory_count": len(self.directories),
            "skipped_files": self.skipped_files,
            "directories": list(self.directories),
            "files": list(self.files),
        }


def scan_repository(root: Path) -> RepositoryScan:
    root = root.resolve()
    if not root.is_dir():
        raise NotADirectoryError(root)

    files: list[str] = []
    directories: list[str] = []
    skipped = 0

    for current, dirnames, filenames in __import__("os").walk(root):
        current_path = Path(current)
        dirnames[:] = sorted(
            d for d in dirnames
            if d not in IGNORED_DIRS and not (current_path / d).is_symlink()
        )
        if current_path != root:
            directories.append(current_path.relative_to(root).as_posix())

        for filename in sorted(filenames):
            path = current_path / filename
            if path.is_symlink() or path.suffix.lower() not in TEXT_SUFFIXES:
                skipped += 1
                continue
            if len(files) >= MAX_FILES:
                skipped += 1
                continue
            files.append(path.relative_to(root).as_posix())

    return RepositoryScan(
        str(root), tuple(files), tuple(directories), skipped
    )
