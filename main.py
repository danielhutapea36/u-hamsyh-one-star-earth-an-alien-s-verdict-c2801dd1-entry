#!/usr/bin/env python3
"""One-Star Earth: An Alien's Verdict — make.fun entry generator.

Writes a single short text — a one-star review of planet Earth as filed
by a disappointed alien tourist — to $MAKEFUN_OUTPUT_DIR/entry.txt
(default /output).

Deterministic, standard library only, no network, no randomness, no clock.
The text is a fixed literal; this program only validates it against the
entry gate (RULES.txt: UTF-8 text, 1-250 characters, not only whitespace,
at most two sentences) and writes it out, then reads the file back and
verifies the bytes it wrote.
"""

import os
import sys

TEXT = (
    "The sky leaks without warning, and the locals' answer is a tiny "
    "portable roof that inverts in the first breeze and costs extra at "
    "the gift shop. "
    "One star: I arrived dry and left soaked, holding the receipt."
)

MAX_CHARS = 250
MAX_SENTENCES = 2


def count_sentences(text):
    """Count sentence terminators (. ! ?) outside of decimal numbers."""
    count = 0
    for i, ch in enumerate(text):
        if ch in ".!?":
            # A '.' between two digits is a decimal point, not a terminator.
            if ch == "." and 0 < i < len(text) - 1:
                if text[i - 1].isdigit() and text[i + 1].isdigit():
                    continue
            count += 1
    return count


def validate(text):
    """Check the text against the entry gate; return a list of failures."""
    failures = []
    if not text:
        failures.append("text is empty")
    if text != text.strip():
        failures.append("leading or trailing whitespace")
    if not any(ch.isalpha() for ch in text):
        failures.append("no letter in text")
    if len(text) > MAX_CHARS:
        failures.append(
            "text is %d characters, over the %d limit" % (len(text), MAX_CHARS)
        )
    if len(text) < 1:
        failures.append("text is shorter than 1 character")
    if any(ord(ch) < 0x20 and ch not in "\t\n\r" for ch in text):
        failures.append("control character in text")
    if "  " in text:
        failures.append("double space in text")
    if text and text[-1] not in ".!?":
        failures.append("text does not end with a sentence terminator")
    sentences = count_sentences(text)
    if sentences > MAX_SENTENCES:
        failures.append(
            "%d sentences, over the %d limit" % (sentences, MAX_SENTENCES)
        )
    if sentences < 1:
        failures.append("no sentence terminator found")
    return failures


def main():
    failures = validate(TEXT)
    if failures:
        for failure in failures:
            print("gate failure: %s" % failure, file=sys.stderr)
        return 1

    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(output_dir, exist_ok=True)
    path = os.path.join(output_dir, "entry.txt")

    data = TEXT.encode("utf-8")
    with open(path, "wb") as handle:
        handle.write(data)

    # Read back and verify the bytes we wrote.
    with open(path, "rb") as handle:
        written = handle.read()
    if written != data:
        print("verification failure: bytes on disk differ", file=sys.stderr)
        return 1
    if written.decode("utf-8") != TEXT:
        print("verification failure: text round-trip differs", file=sys.stderr)
        return 1

    print("wrote %s (%d characters, %d bytes)" % (path, len(TEXT), len(data)))
    print(TEXT)
    return 0


if __name__ == "__main__":
    sys.exit(main())
