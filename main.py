#!/usr/bin/env python3
"""The Funniest Gym Excuse.

Writes one funny one-line excuse for skipping the gym today, to
entry.txt in the output directory.

Standard library only. Deterministic: no network, no clock, no randomness.
The entry line is a fixed constant below.
"""

import argparse
import sys
import unicodedata
from pathlib import Path

ENTRY = (
    "My Fitbit just awarded me a trophy for my nap, so I'm skipping "
    "the gym today rather than hurt its feelings."
)

MAX_CHARS = 200


def validate(text: str) -> None:
    """Gate: exactly one line, 1-200 chars, non-blank, no control/format
    characters, valid UTF-8-encodable text.

    Raises ValueError with a clear reason on any failure.
    """
    if not isinstance(text, str):
        raise ValueError("entry must be a string")
    if text == "":
        raise ValueError("entry is empty")
    if text.strip() == "":
        raise ValueError("entry is only whitespace")
    if "\n" in text or "\r" in text:
        raise ValueError("entry must be exactly one line (no newline characters)")
    if len(text) > MAX_CHARS:
        raise ValueError(
            f"entry is {len(text)} characters, over the {MAX_CHARS} limit"
        )
    # Valid UTF-8: must encode cleanly.
    try:
        text.encode("utf-8")
    except UnicodeEncodeError as exc:
        raise ValueError(f"entry is not valid UTF-8-encodable text: {exc}") from exc
    for ch in text:
        category = unicodedata.category(ch)
        # Cc (control), Cf (format), Cs (surrogate), Zl/Zp (line/paragraph
        # separators) are not allowed in a clean one-line entry.
        if category in ("Cc", "Cf", "Cs", "Zl", "Zp"):
            raise ValueError(
                f"entry contains a forbidden character U+{ord(ch):04X} "
                f"(category {category})"
            )


def output_path(output_dir: str) -> Path:
    return Path(output_dir) / "entry.txt"


def write_entry(output_dir: str) -> Path:
    """Validate, write (no trailing newline), then read back and verify
    the file's bytes equal exactly what was intended."""
    validate(ENTRY)
    data = ENTRY.encode("utf-8")
    path = output_path(output_dir)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    # Read-back verification: fail loudly on any mismatch.
    actual = path.read_bytes()
    if actual != data:
        raise RuntimeError(
            f"read-back verification failed for {path}: "
            f"wrote {len(data)} bytes, read back {len(actual)} bytes"
        )
    return path


def verify_only(output_dir: str) -> int:
    """Check an already-written entry.txt against the intended entry."""
    path = output_path(output_dir)
    if not path.is_file():
        print(f"FAIL: {path} does not exist", file=sys.stderr)
        return 1
    actual = path.read_bytes()
    try:
        text = actual.decode("utf-8")
    except UnicodeDecodeError as exc:
        print(f"FAIL: {path} is not valid UTF-8: {exc}", file=sys.stderr)
        return 1
    try:
        validate(text)
    except ValueError as exc:
        print(f"FAIL: {path} failed validation: {exc}", file=sys.stderr)
        return 1
    if actual != ENTRY.encode("utf-8"):
        print(
            f"FAIL: {path} does not match the intended entry "
            f"({len(actual)} bytes vs {len(ENTRY.encode('utf-8'))} expected)",
            file=sys.stderr,
        )
        return 1
    print(f"OK: {path} matches the intended entry ({len(actual)} bytes, no trailing newline)")
    return 0


def self_test() -> int:
    """Negative cases (all must be rejected) plus positive determinism checks."""
    failures = []

    def expect_reject(name: str, text: str) -> None:
        try:
            validate(text)
        except ValueError:
            print(f"  PASS (rejected): {name}")
            return
        failures.append(name)
        print(f"  FAIL (accepted, should reject): {name}")

    def expect_accept(name: str, text: str) -> None:
        try:
            validate(text)
        except ValueError as exc:
            failures.append(name)
            print(f"  FAIL (rejected, should accept): {name}: {exc}")
            return
        print(f"  PASS (accepted): {name}")

    print("Self-test: negative cases (must all be rejected)")
    expect_reject("empty line", "")
    expect_reject("only whitespace", "   \t  ")
    expect_reject("over 200 chars", "x" * 201)
    expect_reject("two lines", "first line\nsecond line")
    expect_reject("carriage return", "first line\rsecond line")
    expect_reject("control character (tab)", "hello\tworld")
    expect_reject("control character (bell)", "hello\x07world")
    expect_reject("control character (NUL)", "hello\x00world")
    expect_reject("format character (zero-width space)", "hello\u200bworld")
    expect_reject("trailing newline", "hello\n")

    print("Self-test: positive cases (must all be accepted)")
    expect_accept("the entry itself", ENTRY)
    expect_accept("exactly 200 chars", "y" * 200)
    expect_accept("single character", "!")
    expect_accept("unicode text", "caf\u00e9 \u2014 done by Monday.")

    print("Self-test: determinism checks")
    # The constant is stable and its length is well within the limit.
    if len(ENTRY) > MAX_CHARS:
        failures.append("entry over limit")
        print(f"  FAIL: entry is {len(ENTRY)} chars, over {MAX_CHARS}")
    else:
        print(f"  PASS: entry is {len(ENTRY)} chars, {len(ENTRY.encode('utf-8'))} bytes")
    if ENTRY.encode("utf-8").decode("utf-8") != ENTRY:
        failures.append("entry round-trip")
        print("  FAIL: entry does not round-trip through UTF-8")
    else:
        print("  PASS: entry round-trips through UTF-8")
    if ENTRY != ENTRY.strip() or "\n" in ENTRY:
        failures.append("entry has stray whitespace/newline")
        print("  FAIL: entry has stray whitespace or a newline")
    else:
        print("  PASS: entry is a single clean line")

    if failures:
        print(f"Self-test FAILED: {len(failures)} failure(s): {', '.join(failures)}")
        return 1
    print("Self-test PASSED: all negative cases rejected, all positive checks passed")
    return 0


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="run validation self-tests and exit",
    )
    parser.add_argument(
        "--verify-only",
        action="store_true",
        help="verify an already-written entry.txt against the intended entry",
    )
    args = parser.parse_args(argv)

    if args.self_test:
        return self_test()

    import os

    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")

    if args.verify_only:
        return verify_only(output_dir)

    try:
        path = write_entry(output_dir)
    except (ValueError, RuntimeError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    print(
        f"Wrote {path} ({len(ENTRY)} chars, "
        f"{len(ENTRY.encode('utf-8'))} bytes, no trailing newline)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
