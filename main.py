#!/usr/bin/env python3
"""Copy the fridge's 3am text to the output directory, after validating it.

Standard library only. Works from any working directory, with the
repository mounted read-only: the only file written is the output
copy, which is flushed to disk and then checked byte for byte
against the source. Validation rejects anything that is not a
single non-blank line of at most 160 characters with no links and
no NUL or other control characters besides tab, and says exactly
which rule failed.
"""

import os
import sys

MAX_CHARS = 160


def check(line):
    """Return an error message if line breaks a rule, else None."""
    if not line:
        return "entry.txt is blank"
    if "\n" in line or "\r" in line:
        return "entry.txt must be a single line"
    if len(line) > MAX_CHARS:
        return "entry.txt is %d characters; the limit is %d" % (
            len(line),
            MAX_CHARS,
        )
    for ch in line:
        code = ord(ch)
        if (code < 0x20 and ch != "\t") or code == 0x7F:
            return "entry.txt contains a control character (U+%04X)" % code
    lowered = line.lower()
    if "http://" in lowered or "https://" in lowered or "www." in lowered:
        return "entry.txt must not contain links"
    return None


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.txt")

    try:
        with open(source, "rb") as fh:
            raw = fh.read()
    except OSError as exc:
        raise SystemExit("error: cannot read entry.txt: %s" % exc)
    if not raw:
        raise SystemExit("error: entry.txt is empty")

    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise SystemExit("error: entry.txt is not valid UTF-8 (%s)" % exc)

    problem = check(text.strip())
    if problem is not None:
        raise SystemExit("error: " + problem)
    line = text.strip()

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    dest = os.path.join(out_dir, "entry.txt")
    with open(dest, "wb") as fh:
        fh.write(raw)
        fh.flush()
        os.fsync(fh.fileno())

    # Verify the copy matches the source byte for byte.
    with open(dest, "rb") as fh:
        copied = fh.read()
    if copied != raw:
        raise SystemExit("error: output entry.txt does not match the source")

    print("wrote %s (%d characters)" % (dest, len(line)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
