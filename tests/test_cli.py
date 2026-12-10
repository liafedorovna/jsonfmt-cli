import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from jsonfmt.cli import EXIT_DIRTY, EXIT_ERROR, EXIT_OK, build_parser, main


class ParserTests(unittest.TestCase):
    def test_defaults(self):
        args = build_parser().parse_args(["config.json"])
        self.assertEqual(args.paths, ["config.json"])
        self.assertEqual(args.indent, 2)
        self.assertFalse(args.sort)
        self.assertFalse(args.in_place)
        self.assertFalse(args.check)

    def test_flags(self):
        args = build_parser().parse_args(
            ["a.json", "b.json", "--sort", "--in-place", "--indent", "4"]
        )
        self.assertTrue(args.sort)
        self.assertTrue(args.in_place)
        self.assertEqual(args.indent, 4)


class RunTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)

    def write(self, name, text):
        target = self.dir / name
        target.write_text(text, encoding="utf-8")
        return target

    def call(self, argv):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            status = main(argv)
        return status, out.getvalue(), err.getvalue()

    def test_prints_formatted_document(self):
        target = self.write("config.json", '{"b":2,"a":1}')
        status, out, err = self.call([str(target), "--sort"])
        self.assertEqual(status, EXIT_OK)
        self.assertIn('"a": 1', out)
        self.assertEqual(err, "")
        self.assertEqual(target.read_text(encoding="utf-8"), '{"b":2,"a":1}')

    def test_in_place_writes_backup(self):
        target = self.write("config.json", '{"b":2,"a":1}')
        status, out, err = self.call([str(target), "--sort", "--in-place"])
        self.assertEqual(status, EXIT_OK)
        self.assertIn("backup: config.json.bak", out)
        self.assertTrue((self.dir / "config.json.bak").exists())

    def test_check_reports_dirty_file(self):
        target = self.write("config.json", '{"a":1}')
        status, out, err = self.call([str(target), "--check"])
        self.assertEqual(status, EXIT_DIRTY)
        self.assertIn("would be reformatted", err)

    def test_invalid_json_exits_two(self):
        target = self.write("broken.json", "{")
        status, out, err = self.call([str(target)])
        self.assertEqual(status, EXIT_ERROR)
        self.assertIn("invalid JSON", err)


if __name__ == "__main__":
    unittest.main()
