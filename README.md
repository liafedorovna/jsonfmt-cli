# jsonfmt-cli

Format a JSON file in place, sort its keys, and keep the previous copy beside it.

```console
$ jsonfmt config.json --sort --in-place
formatted config.json (backup: config.json.bak)
```

## Why this exists

JSON configs written by hand drift: keys move around between edits, indentation
changes per editor, and diffs fill up with noise. `jsonfmt` normalizes one or
more files with a single command and refuses to touch anything it cannot parse.

## Install

The tool needs Python 3.9 or newer and nothing outside the standard library.

```console
git clone https://github.com/liafedorovna/jsonfmt-cli
cd jsonfmt-cli
python -m pip install --user .
```

Without installing, run it straight from the checkout:

```console
python -m jsonfmt config.json --sort
```

## Usage

```
jsonfmt [FILE ...] [--sort] [--indent N] [--in-place] [--check]
```

| Flag | Meaning |
| --- | --- |
| `--sort` | write object keys in alphabetical order |
| `--indent N` | spaces per level; `0` keeps one key per line |
| `--in-place` | rewrite the file and leave `<name>.bak` behind |
| `--check` | print nothing, exit `1` if a file would change |

Without `--in-place` the formatted document goes to standard output, so it can
be piped or diffed:

```console
$ jsonfmt rpc-endpoints.json --sort | head -n 3
{
  "endpoints": [
    {
```

## Exit codes

`0` success, `1` a file needs reformatting under `--check`, `2` unreadable or
invalid JSON. The error line names the file and the failing line and column.

## How it works

`jsonfmt/core.py` loads the file with `json.loads`, renders it with
`json.dumps(..., indent=N, sort_keys=...)`, and appends a trailing newline so
diffs stay clean. With `--in-place` the original bytes are copied to
`<name>.bak` before the rewrite; if that copy fails the file is left alone.

## Project layout

```
jsonfmt/core.py   parsing, rendering, backup handling
jsonfmt/cli.py    argument parsing and exit codes
tests/            unittest coverage for both modules
```

## Development

```console
python -m unittest discover -s tests -v
```

## Limitations

Duplicate keys collapse to the last value, array order is never changed, and
the backup suffix is fixed at `.bak`.
