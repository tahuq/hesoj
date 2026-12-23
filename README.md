# hesoj

hesoj is a Python tool that checks shell scripts for a missing shebang or errexit and prints a short report you can diff in CI.

Checks a shell script for a shell shebang, for `set -e`, and for old backtick command substitution.

## Install

```sh
git clone https://github.com/tahuq/hesoj
cd hesoj
```

It needs Python 3.10 or newer and nothing else: the whole tool is `main.py`.

## Usage

```sh
python3 main.py sample.sh
```

Pass several files at once, or `-` to read standard input. From your own code:

```python
from main import check

with open("sample.sh", encoding="utf-8") as f:
    for line, message in check(f.read()):
        print(line, message)
```

## What it checks

- A first line that is not a shebang, or a shebang that does not name a shell.
- No `set -e` (or `set -o errexit`) anywhere in the script.
- Backtick command substitution, which nests badly; `$(...)` is suggested instead.

## Options

| Option | Effect |
|---|---|
| `--json` | print one JSON object per finding |
| `--quiet` | print nothing; only set the exit status |
| `--max N` | stop after N findings |

## Example

Running it on the `sample.sh` file in this repository prints:

```text
sample.sh:1: no 'set -e' (errexit) in the script
sample.sh:1: no shebang line
sample.sh:3: backtick command substitution; use $(...)
```

## Exit status

`0` when nothing is found, `1` when there are findings, `2` when a file cannot be read.

## Use in CI

Run `python3 main.py <files>` as a build step. The job fails when hesoj finds a missing shebang or errexit in your shell scripts, and the log shows each file and line. Add `--json` if another tool reads the output.

## Design

- Findings are sorted by line, so two runs over the same input print the same report.
- Findings go to standard output and errors to standard error.
- No network access, no configuration file and no dependencies; flags only.

## FAQ

**Does it change my files?**
No. hesoj only reads its input and never writes to it.

**Can it check many files at once?**
Yes. Pass them all on the command line; the exit status covers the whole run.

## Background

Without a shebang the script runs in whatever shell the caller happens to use. Without errexit a failed command is ignored and the script keeps going with bad state. Backticks need escaping to nest, while $( ) nests cleanly. POSIX sh, bash and zsh differ in small ways, so the shebang decides which rules apply.

## Limitations

It reads scripts as text and does not run a shell parser.

## License

MIT. See [LICENSE](LICENSE).
