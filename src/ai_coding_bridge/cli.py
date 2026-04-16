"""CLI entry point for ai-coding-migrate."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from ai_coding_bridge.converter import Converter
from ai_coding_bridge.readers import READERS
from ai_coding_bridge.writers import WRITERS


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ai-coding-migrate",
        description="Migrate AI coding tool configurations between tools.",
    )
    subparsers = parser.add_subparsers(dest="command")

    # migrate
    migrate = subparsers.add_parser(
        "migrate",
        help="Migrate config from one tool to another.",
    )
    migrate.add_argument(
        "--from", dest="source", required=True,
        choices=sorted(READERS),
        help="Source tool to read from.",
    )
    migrate.add_argument(
        "--to", dest="target", required=True,
        choices=sorted(WRITERS),
        help="Target tool to write to.",
    )
    migrate.add_argument(
        "--project", default=".",
        help="Project directory to read from (default: current dir).",
    )
    migrate.add_argument(
        "--output",
        help="Output directory (default: same as --project).",
    )
    migrate.add_argument(
        "--dry-run", action="store_true",
        help="Show what would be created without writing.",
    )
    migrate.add_argument(
        "--include-claude-memory",
        action="store_true",
        help=(
            "When source is claude, also merge Claude memory files "
            "(global/project-local/auto-memory) into migrated instructions."
        ),
    )

    # list
    subparsers.add_parser(
        "list",
        help="List supported tools.",
    )

    return parser


def _cmd_migrate(args: argparse.Namespace) -> int:
    project_path = Path(args.project).resolve()
    output_path = Path(args.output).resolve() if args.output else None

    if not project_path.is_dir():
        print(f"Error: project directory not found: {project_path}", file=sys.stderr)
        return 1

    converter = Converter(
        source=args.source,
        target=args.target,
        project_path=project_path,
        output_path=output_path,
        include_claude_memory=args.include_claude_memory,
    )

    if args.dry_run:
        paths = converter.dry_run()
        print(f"Would create {len(paths)} file(s):")
        for p in paths:
            print(f"  {p}")
    else:
        paths = converter.convert()
        print(f"Created {len(paths)} file(s):")
        for p in paths:
            print(f"  {p}")

    return 0


def _cmd_list() -> int:
    print("Supported source tools (readers):")
    for name in sorted(READERS):
        print(f"  - {name}")
    print()
    print("Supported target tools (writers):")
    for name in sorted(WRITERS):
        print(f"  - {name}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    if args.command == "migrate":
        return _cmd_migrate(args)
    elif args.command == "list":
        return _cmd_list()
    else:
        parser.print_help()
        return 1


if __name__ == "__main__":
    sys.exit(main())
