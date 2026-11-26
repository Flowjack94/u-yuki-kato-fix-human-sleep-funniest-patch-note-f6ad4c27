"""Patch note entry: the funniest fix for human sleep.

The note is built from labelled sections in a fixed order, checked
against the entry gate, and delivered to the output directory the
grader provides. Nothing is written anywhere else.
"""

import os

# Labelled sections of the patch note, in delivery order.
SECTIONS = {
    "header": "Patch 2.4.1: ",
    "subject": "fixed human sleep — ",
    "sleep": "humans now fall asleep in 8 minutes instead of 47, ",
    "buffer": "dream buffer increased, ",
    "raid": "and the 3 a.m. fridge raid has been nerfed.",
}
ORDER = ("header", "subject", "sleep", "buffer", "raid")

# The competition gate for the entry file.
GATE = {"min_chars": 1, "max_chars": 160}
FORBIDDEN = ("\u200b", "\ufeff", "\u00ad")


def section_text(name):
    """Return one labelled section of the note."""
    if name not in SECTIONS:
        raise KeyError(f"unknown patch-note section: {name!r}")
    return SECTIONS[name]


def assemble_note():
    """Join the labelled sections in delivery order into the note."""
    pieces = [section_text(name) for name in ORDER]
    note = "".join(pieces)
    if not note:
        raise ValueError("patch note assembled empty")
    return note


def _check_length(note, problems):
    if not GATE["min_chars"] <= len(note) <= GATE["max_chars"]:
        problems.append(
            f"length {len(note)} outside gate "
            f"{GATE['min_chars']}-{GATE['max_chars']}"
        )


def _check_single_line(note, problems):
    if "\n" in note or "\r" in note:
        problems.append("note spans more than one line")
    if note != note.strip():
        problems.append("note has leading or trailing whitespace")


def _check_visible(note, problems):
    if any(ord(ch) < 32 for ch in note):
        problems.append("note contains a control character")
    hidden = [ch for ch in note if ch in FORBIDDEN]
    if hidden:
        problems.append(f"note contains invisible characters: {hidden!r}")


def validate_note(note):
    """Check the note against the gate; raise listing every problem."""
    problems = []
    for check in (_check_length, _check_single_line, _check_visible):
        check(note, problems)
    if problems:
        raise ValueError("entry gate failed: " + "; ".join(problems))
    return note


def deliver(note):
    """Write the note to the grader's output directory only.

    The file is written as UTF-8 bytes and read back as bytes, so the
    delivered entry is verified byte for byte, not just as text.
    """
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    expected = note.encode("utf-8")
    with open(path, "wb") as handle:
        handle.write(expected)
    with open(path, "rb") as handle:
        delivered = handle.read()
    if delivered != expected:
        raise ValueError("read-back mismatch: entry.txt bytes differ")
    return path


def run():
    note = validate_note(assemble_note())
    deliver(note)


if __name__ == "__main__":
    run()
