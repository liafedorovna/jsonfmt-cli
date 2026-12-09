"""Command line entry point for the jsonfmt tool."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .core import DEFAULT_INDENT, JsonFmtError, format_file, format_text

EXIT_OK = 0
EXIT_DIRTY = 1
EXIT_ERROR = 2


def build_parser():
    parser = argparse.ArgumentParser(
        prog="jsonfmt",
        description="Pretty-print JSON files and optionally sort object keys.",
    )
    parser.add_argument("paths", nargs="+", metavar="FILE", help="JSON file to format")
    parser.add_argument("--sort", action="store_true", help="sort object keys alphabetically")
    parser.add_argument(
        "--indent",
        type=int,
        default=DEFAULT_INDENT,
        metavar="N",
        help="indent width in spaces (default: 2)",
    )
    parser.add_argument(
        "--in-place",
        action="store_true",
        help="rewrite each file, keeping a .bak copy",
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="exit 1 when a file is not already formatted",
    )
    return parser


def check_file(path, args):
    """Return EXIT_OK when ``path`` is already formatted, EXIT_DIRTY otherwise."""
    target = Path(path)
    try:
        original = target.read_text(encoding="utf-8")
    except OSError as exc:
        raise JsonFmtError(f"{target}: cannot read file: {exc.strerror}") from exc
    formatted = format_text(
        original,
        sort_keys=args.sort,
        indent=args.indent,
        source=path,
    )
    if original == formatted:
        return EXIT_OK
    print(f"{path}: would be reformatted", file=sys.stderr)
    return EXIT_DIRTY


def run(args):
    """Apply the parsed arguments to every path and return an exit code."""
    status = EXIT_OK
    for path in args.paths:
        try:
            if args.check:
                status = max(status, check_file(path, args))
                continue
            formatted, backup = format_file(
                path,
                sort_keys=args.sort,
                indent=args.indent,
                in_place=args.in_place,
            )
            if backup is None:
                sys.stdout.write(formatted)
            else:
                print(f"formatted {path} (backup: {backup.name})")
        except JsonFmtError as exc:
            print(f"jsonfmt: {exc}", file=sys.stderr)
            status = EXIT_ERROR
    return status


def main(argv=None):
    args = build_parser().parse_args(argv)
    return run(args)


if __name__ == "__main__":
    raise SystemExit(main())
