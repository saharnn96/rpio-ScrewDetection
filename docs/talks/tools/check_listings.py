"""Check that every code listing is an excerpt of its implementation source.

By default, use the bundled TC source snapshot and verify its SHA-256 manifest.
Use --source-root for another snapshot or --revision in a TC checkout.

Each `lstlisting` must be preceded by a comment naming its source file,
relative to the repository root:

    % listing: examples/turtlebot-maplek/properties.dsrv
    \\begin{lstlisting}
    ...
    \\end{lstlisting}

A line that is `...` on its own marks an elision. Between elisions, the
listing's lines must appear verbatim (up to trailing whitespace) and
consecutively in the source, ignoring blank lines in both; the excerpts must
appear in the source in the listing's order. A listing may not contain the
words of a design preview ("proposed", "preview", "not executable").
"""

import argparse
import hashlib
import json
import pathlib
import re
import sys
import subprocess

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DEFAULT_DECK = HERE.parent / "screw-detection-v4/tc-v4-frames.tex"
SOURCE_COMMENT = re.compile(r"^\s*%\s*listing:\s*(\S+)\s*$")
BEGIN = re.compile(r"^\s*\\begin\{lstlisting\}(\[[^\]]*\])?\s*$")
END = re.compile(r"^(.*?)\\end\{lstlisting\}")
ELISION = "..."
FORBIDDEN = re.compile(r"\b(?:proposed|preview|not executable)\b", re.IGNORECASE)


def listings(deck):
    """Yield (deck line number, source path or None, listing lines)."""
    lines = deck.read_text().splitlines()
    source = None
    i = 0
    while i < len(lines):
        comment = SOURCE_COMMENT.match(lines[i])
        if comment:
            source = comment.group(1)
        elif BEGIN.match(lines[i]):
            start = i + 1
            body = []
            i += 1
            while i < len(lines):
                end = END.match(lines[i])
                if end:
                    if end.group(1).strip():
                        body.append(end.group(1))
                    break
                body.append(lines[i])
                i += 1
            else:
                raise ValueError(f"{deck.name}:{start}: unterminated lstlisting")
            yield start, source, body
            source = None
        i += 1


def segments(body):
    """Split a listing into runs of non-blank lines separated by elisions."""
    runs, run = [], []
    for line in body:
        if line.strip() == ELISION:
            if run:
                runs.append(run)
            run = []
        elif line.strip():
            run.append(line.rstrip())
    if run:
        runs.append(run)
    return runs


def find_run(source_lines, run, start):
    """Index after the first match of `run` at or after `start`, or None."""
    for i in range(start, len(source_lines) - len(run) + 1):
        if source_lines[i:i + len(run)] == run:
            return i + len(run)
    return None


def check(deck, revision=None, source_root=None):
    errors = []
    count = 0
    for line, source, body in listings(deck):
        count += 1
        where = f"{deck.name}:{line}"
        if source is None:
            errors.append(f"{where}: listing has no '% listing: <path>' comment")
            continue
        path = (source_root or ROOT) / source
        if source_root:
            manifest = json.loads((source_root / "manifest.json").read_text())
            expected = manifest["files"].get(source)
            if not path.is_file() or expected is None:
                errors.append(f"{where}: source is absent from frozen snapshot: {source}")
                continue
            if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
                errors.append(f"{where}: frozen source SHA-256 differs: {source}")
                continue
            source_text = path.read_text()
        elif revision:
            result = subprocess.run(["git", "show", f"{revision}:{source}"], cwd=ROOT,
                                    capture_output=True, text=True)
            if result.returncode:
                errors.append(f"{where}: source does not exist at {revision}: {source}")
                continue
            source_text = result.stdout
        elif path.is_file():
            source_text = path.read_text()
        else:
            errors.append(f"{where}: source does not exist: {source}")
            continue
        for text in body:
            if FORBIDDEN.search(text):
                errors.append(f"{where}: preview wording in listing: {text.strip()!r}")
        source_lines = [l.rstrip() for l in source_text.splitlines() if l.strip()]
        position = 0
        for run in segments(body):
            found = find_run(source_lines, run, position)
            if found is None:
                errors.append(f"{where}: not a consecutive excerpt of {source}, in order:\n    "
                              + "\n    ".join(run))
                break
            position = found
        else:
            print(f"ok: {where} <- {source} ({sum(map(len, segments(body)))} lines)")
    return count, errors


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("deck", nargs="?", type=pathlib.Path, default=DEFAULT_DECK)
    source = parser.add_mutually_exclusive_group()
    source.add_argument("--revision", help="Check against an immutable Git source revision")
    source.add_argument("--source-root", type=pathlib.Path,
                        help="Check against a bundled source snapshot and its SHA-256 manifest")
    args = parser.parse_args(argv)
    if args.source_root is None and args.revision is None:
        args.source_root = DEFAULT_DECK.parent / "sources/listing-snapshot"
    count, errors = check(args.deck.resolve(), args.revision,
                          args.source_root.resolve() if args.source_root else None)
    if count == 0:
        errors.append(f"{args.deck}: no listings found")
    for error in errors:
        print(f"error: {error}", file=sys.stderr)
    if errors:
        return 1
    print(f"{count} listings checked against their sources")
    return 0


if __name__ == "__main__":
    sys.exit(main())
