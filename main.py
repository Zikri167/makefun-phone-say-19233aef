"""Write the phone-say entry text to the output directory."""

import os
import sys
from pathlib import Path

ENTRY_TEXT = "I'm at 2%, you're at 100% confidence you'll find a charger. One of us is dying, the other is in denial."


def resolve_output_dir() -> Path:
    """Pick the output directory from the environment, with a fallback."""
    raw = os.environ.get("OUTPUT_DIR") or os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    return Path(raw)


def validate_text(text: str) -> str | None:
    """Return an error message when the text is unusable, else None."""
    if not text or not text.strip():
        return "entry text is empty"
    if text != text.strip():
        return "entry text has leading or trailing whitespace"
    if not 1 <= len(text) <= 200:
        return f"entry text length {len(text)} is outside 1-200"
    for index, ch in enumerate(text):
        code = ord(ch)
        if code < 32 or 127 <= code <= 159:
            return f"entry text has control character U+{code:04X} at position {index}"
    try:
        round_tripped = text.encode("utf-8").decode("utf-8")
    except UnicodeError as exc:
        return f"entry text fails UTF-8 round-trip: {exc}"
    if round_tripped != text:
        return "entry text changed during UTF-8 round-trip"
    return None


def write_entry(output_dir: Path, text: str) -> Path:
    """Write the entry text as entry.txt inside output_dir."""
    output_dir.mkdir(parents=True, exist_ok=True)
    target = output_dir / "entry.txt"
    target.write_text(text, encoding="utf-8")
    return target


def main() -> int:
    """Validate the embedded text, then write it out."""
    problem = validate_text(ENTRY_TEXT)
    if problem is not None:
        print(f"error: {problem}", file=sys.stderr)
        return 1
    write_entry(resolve_output_dir(), ENTRY_TEXT)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
