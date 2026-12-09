"""jsonfmt pretty-prints JSON files and can sort object keys in place."""

from .core import JsonFmtError, format_file, format_text

__all__ = ["JsonFmtError", "format_file", "format_text"]
__version__ = "0.1.0"
