#!/usr/bin/env python3
"""Oversleeping excuse v2: dream-me handled it.

Competition shape (sealed RULES gate):
    * The scorer runs this program and reads /output/entry.txt.
    * That file must be UTF-8 text of 1 to 140 characters,
      not only white space.
    * The entry is one short line: the funniest excuse
      for sleeping through your alarm.

How the judge ranks excuses, most important first:
    1. An excuse for sleeping through an alarm, and funny.
    2. Bigger laugh: setup and payoff land fast.
    3. Fresh and specific, not a stock dead-phone line.
    4. Sounds muttered half asleep, with a believable
       detail that makes the lie funnier.
    5. Wastes no words.

Why v2 changes mechanism (round 1 verdict: 832/5432,
score 610767 — the cat-on-the-alarm line placed top-15%,
but cat-and-alarm is a crowded corner of this field,
so v2 swaps only for a clearly more specific mechanism):
    * Alarm incorporation is the believable detail: a
      real alarm ringing inside a dream is a known,
      recognisable experience, so the excuse sounds
      muttered and true (criteria 3 and 4).
    * "Dream-me hit snooze for both of us" splits the
      sleeper into two people and closes in one beat —
      setup and payoff inside 15 words (criteria 2 and 5).
    * Rejected mechanisms: alarm-as-fire-truck dream
      (funny, but the payoff wanders), across-the-room
      negotiation (a second scene to explain, criterion
      5), cat sequel (same crowded mechanism as v1).

The validate() helper re-checks the gate and the design
locks before writing and again on the bytes read back.
"""

import os

# --- Gate constants (sealed RULES) ---
MIN_CHARS = 1
MAX_CHARS = 140

# --- Filesystem constants ---
OUTPUT_DIR_CANDIDATES = ("/output", "output")
ENTRY_FILENAME = "entry.txt"
TMP_SUFFIX = ".tmp"
FILE_MODE = 0o644
DIR_MODE = 0o755
TEXT_ENCODING = "utf-8"

ENTRY = 'The alarm rang in my dream too, so dream-me hit snooze for both of us.'


def validate(text):
    """Check *text* against the gate and the comp's own design locks."""
    assert MIN_CHARS <= len(text) <= MAX_CHARS, len(text)
    assert "\n" not in text and "\r" not in text
    assert text.strip() == text and text.strip()
    assert text.encode(TEXT_ENCODING).decode(TEXT_ENCODING) == text
    # Criterion 4: one muttered breath, cause chain in order.
    assert text.startswith("The alarm rang in my dream too")
    # Criterion 2: the dream-me payoff closes the line.
    assert text.endswith("dream-me hit snooze for both of us.")
    # Criterion 3: no stock dead-phone/broken-alarm wording.
    assert "phone" not in text and "battery" not in text
    # Revision lock (v2): exactly one comma — alarm inside
    # the dream, then the payoff; a third beat would need
    # a second breath (criterion 4).
    assert text.count(",") == 1
    # Second revision: "dream" appears in the setup and
    # inside "dream-me" only — the split-self payoff is
    # named once, never explained (criterion 5).
    assert text.count("dream") == 2
    assert len(text.split()) <= 15, len(text.split())
    return text


def resolve_output_dir():
    """Return the scorer's /output when present, else ./output."""
    for candidate in OUTPUT_DIR_CANDIDATES:
        if os.path.isdir(candidate):
            return candidate
    return OUTPUT_DIR_CANDIDATES[-1]


def write_entry_atomically(directory, text):
    """Write *text* via a temp file, fix modes, then rename."""
    os.makedirs(directory, exist_ok=True)
    try:
        os.chmod(directory, DIR_MODE)
    except OSError:
        pass
    destination = os.path.join(directory, ENTRY_FILENAME)
    staging = destination + TMP_SUFFIX
    with open(staging, "w", encoding=TEXT_ENCODING) as handle:
        handle.write(text)
    try:
        os.chmod(staging, FILE_MODE)
    except OSError:
        pass
    os.replace(staging, destination)
    try:
        os.chmod(destination, FILE_MODE)
    except OSError:
        pass
    return destination


def read_back_and_revalidate(path, expected_text):
    """Read the landed bytes and prove they match the entry."""
    with open(path, "rb") as handle:
        landed_bytes = handle.read()
    assert landed_bytes == expected_text.encode(TEXT_ENCODING), landed_bytes
    validate(landed_bytes.decode(TEXT_ENCODING))
    return landed_bytes


def main():
    checked = validate(ENTRY)
    directory = resolve_output_dir()
    path = write_entry_atomically(directory, checked)
    read_back_and_revalidate(path, checked)
    print(f"wrote {path} ({len(checked)} chars)")


if __name__ == "__main__":
    main()
