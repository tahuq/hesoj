#!/usr/bin/env python3
"""hesoj: Checks a shell script for a shell shebang, for `set -e`, and for old backtick command substitution.

Usage: python3 main.py [--json] [--quiet] [--max N] FILE [FILE ...]
Exit status: 0 nothing found, 1 findings, 2 a file could not be read.
MIT License. See LICENSE.
"""
import argparse
import json
import os
import sys

import re

SHELLS = ("sh", "bash", "zsh", "dash", "ksh")


def check(text, base="."):
    """Return (line, message) for a missing shebang, no errexit, and backticks."""
    lines = text.splitlines()
    out = []
    if not lines or not lines[0].startswith("#!"):
        out.append((1, "no shebang line"))
    elif not any(s in lines[0] for s in SHELLS):
        out.append((1, f"shebang '{lines[0]}' does not name a shell"))
    body = [(n, ln.strip()) for n, ln in enumerate(lines, 1) if ln.strip() and not ln.strip().startswith("#")]
    if not any(re.match(r"set\s+-[a-z]*e", s) or re.match(r"set\s+-o\s+errexit", s) for _, s in body):
        out.append((1, "no 'set -e' (errexit) in the script"))
    for n, s in body:
        if "`" in s:
            out.append((n, "backtick command substitution; use $(...)"))
    return out



def main(argv=None):
    ap = argparse.ArgumentParser(prog="hesoj", description="Checks a shell script for a shell shebang, for `set -e`, and for old backtick command substitution.")
    ap.add_argument("files", nargs="+", help="files to check ('-' reads standard input)")
    ap.add_argument("--json", action="store_true", help="print one JSON object per finding")
    ap.add_argument("--quiet", action="store_true", help="print nothing; only set the exit status")
    ap.add_argument("--max", type=int, default=0, metavar="N", help="stop after N findings (0 = no limit)")
    args = ap.parse_args(argv)
    total = 0
    for path in args.files:
        try:
            text = sys.stdin.read() if path == "-" else open(path, encoding="utf-8").read()
        except (OSError, UnicodeDecodeError) as e:
            print(f"hesoj: {path}: {e}", file=sys.stderr)
            return 2
        base = "." if path == "-" else os.path.dirname(path) or "."
        for line, message in sorted(check(text, base)):
            total += 1
            if not args.quiet:
                if args.json:
                    print(json.dumps({"file": path, "line": line, "message": message}))
                else:
                    print(f"{path}:{line}: {message}")
            if args.max and total >= args.max:
                return 1
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main())
