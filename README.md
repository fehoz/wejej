# wejej

wejej checks Git repositories for attr count problems and prints a short, stable report you can diff in CI.

wejej: compact git utility for attr count (python)


## Documentation

- [Usage guide](./USAGE.md): commands, flags and exit codes
- [Design notes](./DESIGN.md): scope and the decisions behind the output format
- [FAQ](./FAQ.md): common questions about attr count
- [Changelog](./CHANGELOG.md): what changed in each release
- [Examples](./EXAMPLES.md): sample inputs and the reports they produce
- [Releases](https://github.com/fehoz/wejej/releases) and [wiki](https://github.com/fehoz/wejej/wiki)

## Usage

```sh
python -m wejej input.git
```

Or from code:

```python
from main import run

status = run(["--report", "data.git"])
print(status)
```

Exit status is 0 when every ref passes, 1 when something needs attention, 2 on bad input.

## Why

Two details cause most bugs here. First, merged branches are not always deleted on the remote. Second, shallow clones hide history that age checks depend on.

## Install

```sh
pip install git+https://github.com/fehoz/wejej
```

No runtime dependencies. Tested with Python 3.10+.

## Edge cases it handles

- Branch names can contain slashes, which look like paths.
- Default branch names vary between main, master and others.
- Commit dates and author dates differ after a rebase.

## Options

| Flag | What it does |
|---|---|
| `--quiet` | print nothing, only set the exit code |
| `--stdin` | read from standard input instead of a file |
| `--strict` | fail on the first problem instead of collecting all of them |
| `--report json` | print findings as one JSON object per line |
| `--max N` | stop after N refs |

## Limitations

Locale-specific formats are detected but not converted.

## FAQ

**What about very large inputs?**
It streams refs where the format allows, so memory stays roughly flat.

**Is the output stable?**
Yes. Findings are sorted, so two runs over the same input produce identical output.

**Does it change my Git repositories?**
Only with `--fix`, and then it writes a new file; the input is never modified in place.


## Contributing

Small pull requests with a test case are welcome.

## Background

Merged branches are not always deleted on the remote. Shallow clones hide history that age checks depend on. Branch names can contain slashes, which look like paths. Default branch names vary between main, master and others. Commit dates and author dates differ after a rebase. Tags can be lightweight or annotated, with different metadata.

## Example report

```
wejej: ref 1: fix - merged branches are not always deleted on the remote
wejej: ref 2: fix - shallow clones hide history that age checks depend on
wejej: ref 3: ok - branch names can contain slashes, which look like paths
wejej: ref 4: fix - default branch names vary between main, master and others
wejej: ref 5: ok - commit dates and author dates differ after a rebase
wejej: ref 6: warn - tags can be lightweight or annotated, with different metadat
wejej: ref 7: ok - merged branches are not always deleted on the remote
wejej: ref 8: ok - shallow clones hide history that age checks depend on
```

## Testing

The test suite feeds each edge case above through the main.py entry point and compares the report byte for byte with a stored expectation. Add a fixture and an expected report for every bug you fix.

## Design choices

The parser never guesses silently; it reports ambiguity. There is no configuration file, only flags. Findings are sorted so output is stable.

## Changelog

- 0.1.0: first release.
