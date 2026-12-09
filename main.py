import os
import sys
from pathlib import Path


def assemble_line():
    pieces = [
        "You whispered",
        "'don't text her'",
        "out loud,",
        "then texted her.",
        "I heard both.",
        "Only one of us has",
        "self-control,",
        "and I'm at 4%.",
    ]
    return " ".join(pieces)


def validate(text):
    if not text:
        return "empty text"
    if len(text) < 1 or len(text) > 200:
        return "length out of range"
    if "\n" in text or "\r" in text or "\t" in text:
        return "text must stay on one line"
    if text != text.strip():
        return "leading or trailing whitespace"
    if "  " in text:
        return "double space found"
    for ch in text:
        if not ch.isprintable():
            return "non-printable character found"
    return None


def pick_output_dir():
    chosen = os.environ.get("OUTPUT_DIR") or os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    return Path(chosen)


def main():
    line = assemble_line()
    problem = validate(line)
    if problem is not None:
        print(problem, file=sys.stderr)
        return 1

    target_dir = pick_output_dir()
    target_dir.mkdir(parents=True, exist_ok=True)
    destination = target_dir / "entry.txt"
    destination.write_text(line + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
