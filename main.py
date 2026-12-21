#!/usr/bin/env python3
"""Oversleeping excuse v3: the pillow did the muffling.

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

Round evidence this version is built on:
    * v1 (a cat sat on the alarm and muffled it) scored
      832/5432, score 610767 — top 15%. A physical cause
      that defeated the alarm is the winning family.
    * v2 ("The alarm rang in my dream too, so dream-me
      hit snooze for both of us.") scored 2259/6120,
      score 459437. Dream incorporation is clearly the
      weaker mechanism, so v3 abandons it and returns
      to v1's physical family with a fresh detail.

Mechanism families adjudicated against the five
criteria and the r1/r2 evidence:

    A. Physical muffling by bedding (WINNER). A pillow
       slides over the phone in the night, so the alarm
       sounds into memory foam instead of into the room. This is
       v1's proven family (a physical thing defeated
       the alarm) without v1's crowded cat. It lands
       in one breath (criteria 2 and 5), the detail is
       specific and modern — memory foam is literally
       engineered to absorb, so "screaming into" it is
       both the cause and the joke (criteria 3 and 4),
       and sleeping with a phone loose in the bed is
       universally believable (criterion 4).

    B. Physical displacement into a soft container
       (alarm clock falls into the laundry basket and
       yells at the socks). Runner-up: same winning
       family, funny payoff. Rejected because it needs
       a standalone alarm clock, which fewer sleepers
       use than a phone alarm, and the socks payoff is
       a second image competing with the muffling
       image instead of being the same image
       (criteria 2, 4 and 5 slightly weaker than A).

    C. Human interference (a roommate hears the alarm,
       mistakes it for his own, and turns it off).
       Rejected: it needs a second person and a motive
       explained before the payoff can land, which
       costs words and breaks the half-asleep mutter
       (criteria 2, 4 and 5), and roommate-blame is a
       well-worn excuse shape (criterion 3).

    D. Worn sensory blocking (noise-cancelling earbuds
       left in overnight). Rejected on believability:
       a phone alarm usually plays through connected
       earbuds, so the cause chain has a hole a judge
       can poke in one second (criterion 4 fails),
       however modern the detail sounds (criterion 3).

    E. Dream incorporation (v2's mechanism). Rejected
       by direct evidence: r2 dropped from 832/5432 to
       2259/6120. Whatever its cleverness on paper,
       this field rewards a physical cause over a
       mental one (criterion 1 as the judges apply it).

    F. Stock device failure (dead phone, dead battery,
       PM set instead of AM, power cut resetting the
       clock). Rejected outright: criterion 3 names
       dead-phone lines as the thing to avoid, and
       each of these is the first excuse every entrant
       thinks of.

Why A beats the field: it is the only family that
keeps v1's evidence-backed physical cause, replaces
the crowded cat with a detail nobody else in this
field is likely to phrase the same way, and makes
the cause and the punchline the same words — an
alarm screaming into memory foam is why he slept
through it and why it is funny, with nothing left
over to explain.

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

ENTRY = 'My pillow slid over my phone, so my alarm spent an hour screaming into memory foam.'


def validate(text):
    """Check *text* against the gate and the comp's own design locks."""
    assert MIN_CHARS <= len(text) <= MAX_CHARS, len(text)
    assert "\n" not in text and "\r" not in text
    assert text.strip() == text and text.strip()
    assert text.encode(TEXT_ENCODING).decode(TEXT_ENCODING) == text
    # Criterion 4: one muttered breath, physical cause first.
    # Revision lock (v3): "slid over", not "fell on" — a pillow
    # slides across a loose phone as the sleeper moves; it does
    # not drop on it from above. The cause has to sound like
    # something that happened in the bed, half asleep.
    assert text.startswith("My pillow slid over my phone")
    # Criterion 2: the muffling payoff closes the line.
    assert text.endswith("screaming into memory foam.")
    # Kit adjudication lock (v3 final pass): the alarm is the
    # sufferer — "my alarm spent an hour screaming" personifies
    # it as the victim of the pillow, which is the laugh beat.
    # "screamed for an hour" would flatten it into a report;
    # lock the personified phrasing so a later edit cannot
    # quietly trade the payoff for a plainer verb.
    assert "my alarm spent an hour screaming" in text
    # Criterion 3: none of the rejected families leak back in —
    # no dream (v2), no cat (v1, crowded), no dead device.
    assert "dream" not in text and "cat" not in text
    assert "dead" not in text and "battery" not in text
    # Exactly one comma: the physical cause, then the payoff;
    # a third beat would need a second breath (criterion 4).
    assert text.count(",") == 1
    # "memory foam" named once, never explained (criterion 5).
    assert text.count("memory foam") == 1
    # Revision lock (v3): tightened to 16 words — "my alarm"
    # keeps ownership with the sleeper, and no apology prefix
    # is spent delaying the setup (criterion 5).
    assert len(text.split()) <= 16, len(text.split())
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
