#!/usr/bin/env python3
"""OpenRouter dashboard entrypoint for Claude Code."""

import argparse
import sys

from dashboard_ui.installer import install
from dashboard_ui.render import render


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--statusline", action="store_true")
    args = parser.parse_args()

    if args.statusline:
        render(sys.stdin.read())
    else:
        install()


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)