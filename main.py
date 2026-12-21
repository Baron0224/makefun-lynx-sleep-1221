#!/usr/bin/env python3
"""Oversleeping excuse: the cat argued her case.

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

Candidate adjudication against the five criteria:
    * Buffering draft: "I was not asleep, I was buffering
      — the dream had a loading screen." A tech metaphor
      the field will crowd (criterion 3).
    * Union draft: "I set three alarms. They formed a
      union and voted to let me sleep." Two sentences
      where one muttered line is wanted (criteria 4/5).
    * Cat draft, the winner: one breath, three beats —
      alarm, cat, surrender. The cat sitting on the alarm
      is the believable detail, and "she made some good
      points" turns a pet into a negotiator the sleeper
      lost to (criteria 2, 3, 4).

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

ENTRY = 'The alarm rang, the cat sat on it, and honestly she made some good points.'


def validate(text):
    """Check *text* against the gate and the comp's own design locks."""
    assert MIN_CHARS <= len(text) <= MAX_CHARS, len(text)
    assert "\n" not in text and "\r" not in text
    assert text.strip() == text and text.strip()
    assert text.encode(TEXT_ENCODING).decode(TEXT_ENCODING) == text
    # Criterion 4: one muttered breath, cause chain in order.
    assert text.startswith("The alarm rang, the cat sat on it")
    # Criterion 2: surrender beat closes the line.
    assert text.endswith("she made some good points.")
    # Criterion 3: no stock dead-phone/broken-alarm wording.
    assert "phone" not in text and "battery" not in text
    assert len(text.split()) <= 18, len(text.split())
    # Revision lock (in-window): culprit and device named once each;
    # repeating either would pad the mutter (criterion 5).
    assert text.count("cat") == 1 and text.count("alarm") == 1
    # Second revision: exactly two commas — alarm, cat, surrender;
    # a third beat would need a second breath (criterion 4).
    assert text.count(",") == 2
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
