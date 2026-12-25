from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from backend.core.config import Settings
from backend.intelligence.repository_scanner import scan_repository
from backend.intelligence.repository_intelligence import (
    build_repository_intelligence,
    render_intelligence_summary,
)

MAX_FILE_CHARS = 12_000


@dataclass(frozen=True)
class RepositoryContext:
    root: Path
    question: str
    files: tuple[tuple[str, str], ...]
    tree: tuple[str, ...]
    omitted_files: int

    def render(self, max_chars: int | None = None) -> str:
        limit = max_chars or Settings.from_env().max_context_chars

        chunks = [
            f"Repository root: {self.root}",
            "Repository files:",
            *[f"- {name}" for name in self.tree[:300]],
            "",
            "Relevant file contents:",
        ]

        used = 0

        for name, content in self.files:
            chunk = f"\n--- FILE: {name} ---\n{content}\n"

            if used + len(chunk) > limit:
                break

            chunks.append(chunk)
            used += len(chunk)

        return "\n".join(chunks)


def _score(path: str, question_terms: set[str]) -> int:
    parts = set(
        path.lower()
        .replace("/", " ")
        .replace(".", " ")
        .replace("_", " ")
        .split()
    )
    return len(parts & question_terms)


def build_context(root: Path, question: str) -> RepositoryContext:
    root = root.resolve()
    scan = scan_repository(root)

    terms = {
        word.lower().strip(".,:;!?()[]{}")
        for word in question.split()
        if len(word) > 2
    }

    candidates = sorted(
        scan.files,
        key=lambda p: (_score(p, terms), p.count("/"), p),
        reverse=True,
    )

    selected: list[tuple[str, str]] = []
    omitted = 0

    for relative in candidates:
        path = root / relative

        try:
            if path.stat().st_size > MAX_FILE_CHARS * 2:
                omitted += 1
                continue

            content = path.read_text(encoding="utf-8")

        except (OSError, UnicodeError):
            omitted += 1
            continue

        if "\x00" in content:
            omitted += 1
            continue

        selected.append((relative, content[:MAX_FILE_CHARS]))

        if sum(len(text) for _, text in selected) >= Settings.from_env().max_context_chars:
            break

    intelligence = build_repository_intelligence(root)

    selected.append(
        (
            "REPOSITORY INTELLIGENCE",
            render_intelligence_summary(
                intelligence,
                max_chars=12_000,
            ),
        )
    )

    return RepositoryContext(
        root,
        question,
        tuple(selected),
        scan.files,
        omitted,
    )