#!/usr/bin/env python3
"""Write the 3 A.M. cat text to /output/entry.txt."""

import os
import stat
import tempfile

TEXT = (
    "i licked your eyelid twice and you didn't wake up, "
    "so legally the house is mine now. rent is due friday."
)
MAX_CHARS = 120
OUTPUT_MODE = 0o644


def validate(text):
    cleaned = text.strip()
    if not cleaned:
        raise ValueError("entry must not be empty")
    if "\n" in cleaned or "\r" in cleaned:
        raise ValueError("entry must be exactly one line")
    if len(cleaned) > MAX_CHARS:
        raise ValueError(f"entry is {len(cleaned)} chars, max is {MAX_CHARS}")
    cleaned.encode("utf-8")  # fail early if it cannot be written as UTF-8
    return cleaned


def output_path():
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    return os.path.join(out_dir, "entry.txt")


def write_atomically(path, text):
    directory = os.path.dirname(os.path.abspath(path))
    fd, tmp_path = tempfile.mkstemp(dir=directory, prefix=".entry-", suffix=".tmp")
    try:
        # mkstemp creates 0600; the grader needs a world-readable file.
        os.fchmod(fd, OUTPUT_MODE)
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text + "\n")
            fh.flush()
            os.fsync(fh.fileno())
        os.replace(tmp_path, path)
        os.chmod(path, OUTPUT_MODE)
    except BaseException:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)
        raise
    mode = stat.S_IMODE(os.stat(path).st_mode)
    if mode != OUTPUT_MODE:
        raise RuntimeError(f"unexpected output mode {oct(mode)}")


def main():
    write_atomically(output_path(), validate(TEXT))


if __name__ == "__main__":
    main()
