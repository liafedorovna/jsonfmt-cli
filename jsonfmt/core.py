"""Formatting helpers shared by the jsonfmt command line interface."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

DEFAULT_INDENT = 2
BACKUP_SUFFIX = ".bak"


class JsonFmtError(Exception):
    """Raised when a document cannot be read, parsed, or rewritten."""


def render(document, *, sort_keys=False, indent=DEFAULT_INDENT):
    """Return ``document`` as pretty-printed JSON ending with one newline."""
    if indent < 0:
        raise JsonFmtError("indent must be zero or greater")
    return json.dumps(
        document,
        sort_keys=sort_keys,
        indent=indent,
        ensure_ascii=False,
    ) + "\n"


def parse_text(text, *, source="<string>"):
    """Parse JSON text, converting decoder failures into :class:`JsonFmtError`."""
    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        raise JsonFmtError(
            f"{source}: invalid JSON at line {exc.lineno} column {exc.colno}"
        ) from exc


def read_document(path):
    """Read and parse the JSON file at ``path``."""
    target = Path(path)
    try:
        text = target.read_text(encoding="utf-8")
    except OSError as exc:
        raise JsonFmtError(f"{target}: cannot read file: {exc.strerror}") from exc
    return parse_text(text, source=str(target))


def format_text(text, *, sort_keys=False, indent=DEFAULT_INDENT, source="<string>"):
    """Format raw JSON ``text`` and return the rewritten document string."""
    document = parse_text(text, source=source)
    return render(document, sort_keys=sort_keys, indent=indent)


def backup_path(path, suffix=BACKUP_SUFFIX):
    """Return the backup location used before overwriting ``path``."""
    target = Path(path)
    return target.with_name(target.name + suffix)


def write_with_backup(path, text, *, suffix=BACKUP_SUFFIX):
    """Copy ``path`` to its backup location, then write ``text`` over it."""
    target = Path(path)
    backup = backup_path(target, suffix)
    try:
        shutil.copyfile(target, backup)
    except OSError as exc:
        raise JsonFmtError(f"{target}: cannot create backup: {exc.strerror}") from exc
    try:
        target.write_text(text, encoding="utf-8")
    except OSError as exc:
        raise JsonFmtError(f"{target}: cannot write file: {exc.strerror}") from exc
    return backup


def format_file(
    path,
    *,
    sort_keys=False,
    indent=DEFAULT_INDENT,
    in_place=False,
    suffix=BACKUP_SUFFIX,
):
    """Format one JSON file and return ``(formatted_text, backup_or_none)``."""
    document = read_document(path)
    formatted = render(document, sort_keys=sort_keys, indent=indent)
    backup = None
    if in_place:
        backup = write_with_backup(path, formatted, suffix=suffix)
    return formatted, backup
