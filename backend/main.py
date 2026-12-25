from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from backend.agent.context_manager import build_context
from backend.agent.orchestrator import ask_repository
from backend.intelligence.repository_scanner import scan_repository


def main() -> int:
    parser = argparse.ArgumentParser(prog="claude-free")
    sub = parser.add_subparsers(dest="command", required=True)

    scan = sub.add_parser("scan", help="Inspect repository structure (read-only)")
    scan.add_argument("path", nargs="?", default=".")

    ask = sub.add_parser("ask", help="Ask a question about the current repository")
    ask.add_argument("question")
    ask.add_argument("--path", default=".")
    ask.add_argument("--model", default=None)

    args = parser.parse_args()
    repo = Path(getattr(args, "path", ".")).expanduser().resolve()

    if args.command == "scan":
        result = scan_repository(repo)
        print(json.dumps(result.to_dict(), indent=2, ensure_ascii=False))
        return 0

    if args.command == "ask":
        context = build_context(repo, args.question)
        if not context.files:
            print("No readable source files found in the repository.", file=sys.stderr)
            return 2
        answer = ask_repository(args.question, context, model=args.model)
        print(answer)
        return 0

    return 2


if __name__ == "__main__":
    raise SystemExit(main())
