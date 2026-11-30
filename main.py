#!/usr/bin/env python3
"""One funny gym excuse, printed to a file.

This program writes a single one-line excuse for skipping the gym
to ``entry.txt`` inside the output directory.

It uses only the standard library, touches no network, reads no
clock and rolls no dice, so every run produces the same bytes.
The excuse itself is a fixed string defined below.
"""

import argparse
import os
import sys
import unicodedata
from pathlib import Path

ENTRY = (
    "My Fitbit just awarded me a trophy for my nap, so I'm skipping "
    "the gym today rather than hurt its feelings."
)

CHAR_LIMIT = 200
FORBIDDEN_CATEGORIES = frozenset({"Cc", "Cf", "Cs", "Zl", "Zp"})


def _is_forbidden(ch: str) -> bool:
    """True when a character belongs to a category banned from the line."""
    return unicodedata.category(ch) in FORBIDDEN_CATEGORIES


def _check_shape(candidate: str) -> None:
    """Reject text that is not one clean, non-blank line of bounded length."""
    if "\n" in candidate or "\r" in candidate:
        raise ValueError("the excuse must fit on exactly one line")
    if candidate == "":
        raise ValueError("the excuse is empty")
    if candidate.strip() == "":
        raise ValueError("the excuse is blank (whitespace only)")
    if len(candidate) > CHAR_LIMIT:
        raise ValueError(
            f"the excuse runs {len(candidate)} characters, "
            f"past the {CHAR_LIMIT}-character ceiling"
        )


def _check_encoding(candidate: str) -> None:
    """Reject text that cannot round-trip through UTF-8 cleanly."""
    try:
        candidate.encode("utf-8")
    except UnicodeEncodeError as problem:
        raise ValueError(
            f"the excuse is not encodable as UTF-8: {problem}"
        ) from problem


def _check_characters(candidate: str) -> None:
    """Reject control, format, surrogate and separator characters."""
    for ch in candidate:
        if _is_forbidden(ch):
            raise ValueError(
                f"the excuse holds a banned character U+{ord(ch):04X} "
                f"from category {unicodedata.category(ch)}"
            )


def check_entry(candidate: str) -> None:
    """Accept one clean line of 1-200 characters; raise ValueError otherwise.

    The candidate runs through the stages in order — shape, then
    encoding, then a per-character sweep — and the first stage to
    object reports the problem.
    """
    if not isinstance(candidate, str):
        raise ValueError("the excuse must be text, not another type")
    for stage in (_check_shape, _check_encoding, _check_characters):
        stage(candidate)


def _entry_bytes() -> bytes:
    """The excuse as the exact bytes the output file must hold."""
    return ENTRY.encode("utf-8")


def entry_path(directory: str) -> Path:
    """Where the excuse lands for a given output directory."""
    return Path(directory) / "entry.txt"


def _read_back_matches(path: Path, expected: bytes) -> bool:
    """True when the file on disk holds exactly the expected bytes."""
    return path.read_bytes() == expected


def publish_entry(directory: str) -> Path:
    """Check the excuse, write it with no trailing newline, confirm it.

    The file is read back after writing; any mismatch raises loudly
    instead of leaving a wrong file behind.
    """
    check_entry(ENTRY)
    payload = _entry_bytes()
    target = entry_path(directory)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(payload)
    if not _read_back_matches(target, payload):
        seen = target.read_bytes()
        raise RuntimeError(
            f"read-back mismatch for {target}: "
            f"sent {len(payload)} bytes but found {len(seen)}"
        )
    return target


def check_written(directory: str) -> int:
    """Confirm an existing entry.txt matches the intended excuse.

    Returns 0 on a match, 1 with a plain-language FAIL line otherwise.
    """
    target = entry_path(directory)
    if not target.is_file():
        print(f"FAIL: no file at {target}", file=sys.stderr)
        return 1
    raw = target.read_bytes()
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as problem:
        print(f"FAIL: {target} is not valid UTF-8: {problem}", file=sys.stderr)
        return 1
    try:
        check_entry(text)
    except ValueError as problem:
        print(f"FAIL: {target} fails the checks: {problem}", file=sys.stderr)
        return 1
    expected = _entry_bytes()
    if raw != expected:
        print(
            f"FAIL: {target} differs from the intended excuse "
            f"({len(raw)} bytes on disk, {len(expected)} expected)",
            file=sys.stderr,
        )
        return 1
    print(f"OK: {target} holds the intended excuse ({len(raw)} bytes, no trailing newline)")
    return 0


# Cases the self-test drives through check_entry. Each pair is a label
# for the report plus a sample that must be rejected or accepted.
REJECT_CASES = [
    ("blank string", ""),
    ("spaces and a tab only", "   \t  "),
    ("201 characters", "x" * 201),
    ("a newline in the middle", "first line\nsecond line"),
    ("a carriage return in the middle", "first line\rsecond line"),
    ("a tab inside", "hello\tworld"),
    ("a bell character inside", "hello\x07world"),
    ("a NUL inside", "hello\x00world"),
    ("a zero-width space inside", "hello\u200bworld"),
    ("a trailing newline", "hello\n"),
]

ACCEPT_CASES = [
    ("the excuse itself", ENTRY),
    ("a line of exactly 200 characters", "y" * 200),
    ("one punctuation mark", "!"),
    ("accented and dashed text", "caf\u00e9 \u2014 done by Monday."),
]


def _run_table(cases, should_pass: bool, failures: list) -> None:
    """Drive one case table through check_entry and record the outcome.

    ``should_pass`` says whether the samples are meant to be accepted;
    anything else is a failure, collected in ``failures`` by label.
    """
    for label, sample in cases:
        try:
            check_entry(sample)
            accepted = True
        except ValueError as problem:
            accepted = False
            reason = problem
        if accepted == should_pass:
            verb = "accepted" if accepted else "rejected"
            print(f"  PASS ({verb}): {label}")
        elif accepted:
            failures.append(label)
            print(f"  FAIL (accepted, should reject): {label}")
        else:
            failures.append(label)
            print(f"  FAIL (rejected, should accept): {label}: {reason}")


def run_self_tests() -> int:
    """Run the reject/accept tables plus the determinism spot-checks."""
    failures = []

    print("Self-test: samples that must be rejected")
    _run_table(REJECT_CASES, should_pass=False, failures=failures)

    print("Self-test: samples that must be accepted")
    _run_table(ACCEPT_CASES, should_pass=True, failures=failures)

    print("Self-test: determinism spot-checks")
    payload = _entry_bytes()
    if len(ENTRY) > CHAR_LIMIT:
        failures.append("excuse over the limit")
        print(f"  FAIL: excuse is {len(ENTRY)} chars, past {CHAR_LIMIT}")
    else:
        print(f"  PASS: excuse is {len(ENTRY)} chars, {len(payload)} bytes")
    if payload.decode("utf-8") != ENTRY:
        failures.append("excuse UTF-8 round-trip")
        print("  FAIL: excuse does not survive a UTF-8 round-trip")
    else:
        print("  PASS: excuse survives a UTF-8 round-trip")
    if ENTRY != ENTRY.strip() or "\n" in ENTRY:
        failures.append("excuse has stray whitespace or a newline")
        print("  FAIL: excuse has stray whitespace or a newline")
    else:
        print("  PASS: excuse is one clean line, no stray whitespace")

    if failures:
        print(
            f"Self-test FAILED: {len(failures)} failure(s): "
            f"{', '.join(failures)}"
        )
        return 1
    print("Self-test PASSED: every reject case refused, every accept case kept")
    return 0


def _build_parser() -> argparse.ArgumentParser:
    """The command-line parser: self-test, verify-only, or write."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="run the validation self-tests, then exit",
    )
    parser.add_argument(
        "--verify-only",
        action="store_true",
        help="check an existing entry.txt instead of writing one",
    )
    return parser


def _output_directory() -> str:
    """The output directory, from the environment or its default."""
    return os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")


def main(argv=None) -> int:
    """Parse the flags and dispatch to the matching mode."""
    args = _build_parser().parse_args(argv)

    if args.self_test:
        return run_self_tests()

    directory = _output_directory()

    if args.verify_only:
        return check_written(directory)

    try:
        target = publish_entry(directory)
    except (ValueError, RuntimeError, OSError) as problem:
        print(f"ERROR: {problem}", file=sys.stderr)
        return 1
    print(
        f"Wrote {target} ({len(ENTRY)} chars, "
        f"{len(_entry_bytes())} bytes, no trailing newline)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
