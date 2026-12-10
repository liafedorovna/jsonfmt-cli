import json
import tempfile
import unittest
from pathlib import Path

from jsonfmt.core import (
    JsonFmtError,
    backup_path,
    format_file,
    format_text,
    parse_text,
    render,
)


class RenderTests(unittest.TestCase):
    def test_sorted_keys_and_indent(self):
        text = render({"b": 1, "a": [1, 2]}, sort_keys=True)
        self.assertEqual(text, '{\n  "a": [\n    1,\n    2\n  ],\n  "b": 1\n}\n')

    def test_indent_zero_keeps_one_key_per_line(self):
        self.assertEqual(render({"a": 1}, indent=0), '{\n"a": 1\n}\n')

    def test_negative_indent_rejected(self):
        with self.assertRaises(JsonFmtError):
            render({}, indent=-1)


class ParseTests(unittest.TestCase):
    def test_error_names_source_and_position(self):
        with self.assertRaises(JsonFmtError) as ctx:
            parse_text("{", source="config.json")
        message = str(ctx.exception)
        self.assertIn("config.json", message)
        self.assertIn("line 1", message)

    def test_format_text_round_trip(self):
        text = format_text('{"b":2,"a":1}', sort_keys=True)
        self.assertEqual(json.loads(text), {"a": 1, "b": 2})


class FileTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)

    def test_format_file_without_write(self):
        target = self.dir / "config.json"
        target.write_text('{"b":2,"a":1}', encoding="utf-8")
        formatted, backup = format_file(target, sort_keys=True)
        self.assertIsNone(backup)
        self.assertIn('"a": 1', formatted)
        self.assertEqual(target.read_text(encoding="utf-8"), '{"b":2,"a":1}')

    def test_in_place_keeps_backup(self):
        target = self.dir / "config.json"
        target.write_text('{"b":2,"a":1}', encoding="utf-8")
        formatted, backup = format_file(target, sort_keys=True, in_place=True)
        self.assertEqual(backup, backup_path(target))
        self.assertTrue(backup.exists())
        self.assertEqual(backup.read_text(encoding="utf-8"), '{"b":2,"a":1}')
        self.assertEqual(target.read_text(encoding="utf-8"), formatted)

    def test_missing_file_raises(self):
        with self.assertRaises(JsonFmtError):
            format_file(self.dir / "absent.json")


if __name__ == "__main__":
    unittest.main()
