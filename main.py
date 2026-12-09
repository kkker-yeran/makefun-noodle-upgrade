"""Write the noodle-upgrade bounty entry to /output/entry.txt.

The entry text is fixed data (user-confirmed). This revision adds:
- validation of the entry before writing (non-empty, sane length),
- an atomic write (temp file + os.replace) so a crash never leaves a
  half-written entry, with an explicit chmod 0644 on the final file so
  the grader can read it regardless of the temp file's umask,
- a read-back check that the written file matches exactly,
- clear error reporting with a non-zero exit on failure.
"""

import os
import sys
import tempfile

OUTPUT_DIR = "/output"
OUTPUT_PATH = os.path.join(OUTPUT_DIR, "entry.txt")
ENTRY = "Crack an egg in, add a spoonful of peanut butter and chili crisp — instant ramen becomes a $15 noodle-shop bowl for 50 cents."

# A one-line entry should be non-empty and well under a kilobyte.
MIN_LENGTH = 1
MAX_LENGTH = 1000


def validate_entry(text: str) -> None:
    """Raise ValueError if the entry is not fit to submit."""
    if not isinstance(text, str):
        raise ValueError("entry must be a string")
    if len(text) < MIN_LENGTH:
        raise ValueError("entry is empty")
    if len(text) > MAX_LENGTH:
        raise ValueError(f"entry too long: {len(text)} chars (max {MAX_LENGTH})")
    if text != text.strip():
        raise ValueError("entry has leading or trailing whitespace")


def write_entry_atomic(path: str, text: str) -> None:
    """Write text to path atomically, then make it world-readable (0644)."""
    directory = os.path.dirname(path)
    fd, tmp_path = tempfile.mkstemp(dir=directory, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp_path, path)
        # mkstemp creates 0600 files; the grader runs as another user,
        # so the final file must be world-readable.
        os.chmod(path, 0o644)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


def verify_written(path: str, expected: str) -> None:
    """Read the file back and confirm it matches the entry exactly."""
    with open(path, "r", encoding="utf-8") as f:
        actual = f.read()
    if actual != expected:
        raise ValueError(
            f"written file differs from entry: got {actual!r}, expected {expected!r}"
        )


def main() -> int:
    try:
        validate_entry(ENTRY)
        os.makedirs(OUTPUT_DIR, exist_ok=True)
        write_entry_atomic(OUTPUT_PATH, ENTRY)
        verify_written(OUTPUT_PATH, ENTRY)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    print(f"wrote {OUTPUT_PATH} ({len(ENTRY)} chars)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
