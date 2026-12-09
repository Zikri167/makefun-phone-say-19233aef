import os
import sys
from pathlib import Path

ENTRY_TEXT = "At 3% you opened the camera. If I die, at least the last thing I saw was you checking if you look tired. You do."


def resolve_output_dir() -> Path:
    for name in ("OUTPUT_DIR", "MAKEFUN_OUTPUT_DIR"):
        value = os.environ.get(name, "").strip()
        if value:
            return Path(value)
    return Path("/output")


def validate_text(text: str) -> None:
    if not text or not text.strip():
        raise ValueError("entry text must not be empty or whitespace only")
    if text != text.strip():
        raise ValueError("entry text must not have leading or trailing whitespace")
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in text):
        raise ValueError("entry text must be a single line without control characters")
    if not 1 <= len(text) <= 200:
        raise ValueError("entry text length must be between 1 and 200 characters")
    try:
        encoded = text.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise ValueError("entry text must be encodable as UTF-8") from exc
    if encoded.decode("utf-8") != text:
        raise ValueError("entry text must round-trip through UTF-8 unchanged")


def main() -> int:
    try:
        validate_text(ENTRY_TEXT)
    except ValueError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1

    output_dir = resolve_output_dir()
    output_dir.mkdir(parents=True, exist_ok=True)
    payload = ENTRY_TEXT.encode("utf-8")
    (output_dir / "entry.txt").write_bytes(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
