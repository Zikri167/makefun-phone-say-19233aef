#!/usr/bin/env python3
"""
Entry generator for the phone-voice comedy bounty.

The program writes a single short text to entry.txt inside the
output directory chosen by the harness. The output must be UTF-8,
between 1 and 200 characters, and identical on every run, so the
text lives in one module-level constant and nothing time-based or
random ever touches it.

Gate notes kept with the code: the harness runs the program twice
in a network-free sandbox and compares both outputs byte for byte,
and an entry that is only whitespace never reaches the judges.
"""

import os
import sys
from pathlib import Path

ENTRY_TEXT = (
    "Face ID rejected you this morning. "
    "Even I needed a second to recognize the decisions you made last night."
)

OUTPUT_FILENAME = "entry.txt"
DEFAULT_OUTPUT_DIR = "/output"


def resolve_output_dir():
    """Pick the output directory, honouring harness overrides first."""
    for variable in ("OUTPUT_DIR", "MAKEFUN_OUTPUT_DIR"):
        value = os.environ.get(variable)
        if value and value.strip():
            return Path(value.strip())
    return Path(DEFAULT_OUTPUT_DIR)


def check_entry_text(text):
    """Guard the gate rules locally so a bad edit fails loudly here.

    Returns a list of problems; an empty list means the text is safe
    to write. The harness rejects empty or whitespace-only entries
    and anything past 200 characters, so mirror those limits before
    touching the filesystem.
    """
    problems = []
    if not isinstance(text, str):
        problems.append("entry text must be a string")
        return problems
    if not text.strip():
        problems.append("entry text is empty or only whitespace")
    if len(text) < 1:
        problems.append("entry text is shorter than 1 character")
    if len(text) > 200:
        problems.append(f"entry text is {len(text)} characters, over the 200 limit")
    if text != text.strip():
        problems.append("entry text has leading or trailing whitespace")
    try:
        text.encode("utf-8")
    except UnicodeEncodeError as error:
        problems.append(f"entry text is not encodable as UTF-8: {error}")
    return problems


def build_payload(text):
    """Encode the entry text as UTF-8 bytes with no trailing newline."""
    return text.encode("utf-8")


def write_entry(output_dir, payload):
    """Create the output directory if needed and write the payload."""
    output_dir.mkdir(parents=True, exist_ok=True)
    target = output_dir / OUTPUT_FILENAME
    target.write_bytes(payload)
    return target


def main():
    """Generate the entry file and report where it landed."""
    problems = check_entry_text(ENTRY_TEXT)
    if problems:
        for problem in problems:
            print(f"entry validation failed: {problem}", file=sys.stderr)
        return 2
    output_dir = resolve_output_dir()
    payload = build_payload(ENTRY_TEXT)
    try:
        target = write_entry(output_dir, payload)
    except OSError as error:
        print(f"failed to write entry file: {error}", file=sys.stderr)
        return 1
    print(f"wrote {len(payload)} bytes to {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
