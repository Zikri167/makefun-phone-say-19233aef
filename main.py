#!/usr/bin/env python3
"""Emit the phone-say competition line into the sandbox output folder.

The program is deliberately tiny and offline: it assembles one fixed
sentence, sanity-checks it against the contest's text rules, and drops
it into ``entry.txt`` under whichever output directory the runner
advertised through the environment.
"""

import os
import sys
import unicodedata
from pathlib import Path

# The line is kept as separate beats so the phrasing stays readable in
# source form; joining them with single spaces reproduces the entry.
BEATS = (
    "At 2 a.m. you typed her name,",
    "deleted it, typed it again.",
    "I saved the draft.",
    "Cowardice autosaves.",
)

ENV_KEYS = ("OUTPUT_DIR", "MAKEFUN_OUTPUT_DIR")
DEFAULT_OUTPUT = "/output"
MIN_LEN = 1
MAX_LEN = 200


def compose_line() -> str:
    """Join the stored beats into the single entry line."""
    return " ".join(BEATS)


def locate_output_dir() -> Path:
    """Return the first non-empty output hint from the environment."""
    for key in ENV_KEYS:
        value = os.environ.get(key, "").strip()
        if value:
            return Path(value)
    return Path(DEFAULT_OUTPUT)


def check_line(line: str) -> list[str]:
    """Collect every rule violation found in the candidate line."""
    issues: list[str] = []

    if line.strip() == "":
        issues.append("line is blank or whitespace only")
        return issues

    if line != line.strip():
        issues.append("line starts or ends with whitespace")

    if not MIN_LEN <= len(line) <= MAX_LEN:
        issues.append(f"line length {len(line)} outside {MIN_LEN}-{MAX_LEN}")

    for pos, char in enumerate(line):
        if unicodedata.category(char) == "Cc":
            issues.append(f"control character at position {pos}: U+{ord(char):04X}")

    try:
        payload = line.encode("utf-8")
    except UnicodeEncodeError as err:
        issues.append(f"line is not encodable as UTF-8: {err}")
    else:
        if payload.decode("utf-8") != line:
            issues.append("line does not survive a UTF-8 round-trip")

    return issues


def emit(line: str, folder: Path) -> Path:
    """Write the line atomically, then read it back to prove it landed intact.

    The bytes go to a sibling temp file first and are swapped into place
    with os.replace, so a crash mid-write can never leave a truncated
    entry.txt behind. The read-back comparison guards against silent
    short writes on odd sandbox filesystems.
    """
    folder.mkdir(parents=True, exist_ok=True)
    destination = folder / "entry.txt"
    payload = line.encode("utf-8")
    staging = folder / ".entry.txt.tmp"
    staging.write_bytes(payload)
    os.replace(staging, destination)
    if destination.read_bytes() != payload:
        raise OSError(f"read-back mismatch after writing {destination}")
    return destination


def run() -> int:
    line = compose_line()
    problems = check_line(line)
    if problems:
        for problem in problems:
            print(f"invalid entry: {problem}", file=sys.stderr)
        return 1
    emit(line, locate_output_dir())
    return 0


if __name__ == "__main__":
    sys.exit(run())
