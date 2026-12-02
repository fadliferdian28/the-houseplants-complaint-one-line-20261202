#!/usr/bin/env python3
"""Copy the houseplant's one-line complaint to the make.fun output directory."""

import hashlib
import os
import sys

EXPECTED_SHA256 = "e66b888a6b78ba94e22e592d1ed3768bab1ca1e9c0f0545f9e158c8e169f1996"
MAX_CHARS = 140
MAX_WORDS = 20


def fail(message):
    sys.stderr.write("main.py: " + message + "\n")
    raise SystemExit(1)


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.txt")
    with open(source, "rb") as handle:
        data = handle.read()

    digest = hashlib.sha256(data).hexdigest()
    if digest != EXPECTED_SHA256:
        fail("entry.txt sha256 mismatch: " + digest)

    if data.startswith(b"\xef\xbb\xbf"):
        fail("entry.txt must not start with a byte-order mark")
    text = data.decode("utf-8")
    if not text.endswith("\n") or text.endswith("\n\n"):
        fail("entry.txt must end with exactly one newline")
    body = text[:-1]
    if "\n" in body or "\r" in body:
        fail("entry.txt must be a single line")
    if not body.strip():
        fail("entry.txt is blank")
    if not 1 <= len(body) <= MAX_CHARS:
        fail("entry.txt must be 1-%d characters" % MAX_CHARS)
    if len(body.split()) > MAX_WORDS:
        fail("entry.txt must be at most %d words" % MAX_WORDS)

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    target = os.path.join(out_dir, "entry.txt")
    with open(target, "wb") as handle:
        handle.write(data)

    with open(target, "rb") as handle:
        written = handle.read()
    if written != data:
        fail("read-back mismatch at " + target)
    if hashlib.sha256(written).hexdigest() != EXPECTED_SHA256:
        fail("read-back sha256 mismatch at " + target)


if __name__ == "__main__":
    main()
