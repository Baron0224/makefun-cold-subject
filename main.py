#!/usr/bin/env python3
"""Cold-Email Subject Line Formula entry, FINAL (2026-12-19).

Debrief: five scored rounds, one lesson
----------------------------------------
r2 (a concrete worked example: "Maya -- Acme's 31% cart
drop + a 2-line checkout fix this week?") scored 435627,
rank 2471 of 5307 -- the best result this entry has had.
r3 (abstract Change-Cost-Date template) scored 322502.
r4 (Trigger-Peer-Number) scored 370293. r5
(Trigger->Peer->Number again, Priya/Brennan) scored
330612, rank 3394 of 6435 -- worse than r4.

Trigger-peer-number has now been tried three times and
sits in a generic ~330k band; r5's board neighbours are
almost all formula-description titles in that same band.
The one breakout was a concrete worked subject line: a
named prospect, a quantified pain on the prospect's own
funnel, and a concrete small fix. This final revision
changes mechanism, not wording.

Criteria (the sealed five, most important first)
-------------------------------------------------
C1 one reusable fill-in formula + one filled example,
   under 40 words total, inside the 280-char gate;
C2 practical: the example is one a busy stranger would
   open, clear at a glance, no spam gimmicks;
C3 specific: the formula asks for concrete details and
   the example shows real specifics, not generic claims;
C4 reusable: slots obvious and few, refills for another
   recipient, offer and sender without rewriting;
C5 craft: natural compact wording, readable placeholder
   marks, example follows the formula exactly.

Adjudication for the final
--------------------------
Candidate A -- Your leak, smallest fix: the prospect's
own quantified loss at a named step, plus one micro-fix
sized in minutes. SHIPPED. It is the only candidate in
the mechanism family with positive evidence (r2), and it
repairs r2's two weaknesses: the loss is anchored to a
named step on the prospect's own page instead of a stat
no sender could know about a fake company, and the fix
is sized in install minutes instead of "2-line ... this
week". Six obvious slots, the example mirrors the
formula slot for slot, and the Fill line defines the
three non-obvious slots.

Candidate B -- teardown of the prospect's own public
artifact ("your pricing page hides..."). Rejected: "I
looked at your page" is now a standard spam opener, and
with no quantified cost the stranger has less reason to
open; once a number is added it collapses into A.

Candidate C -- reply-bait number question ("is checkout
completion still 69% since March?"). Rejected: the
number is the sender's guess posed as a quiz -- if it is
wrong the mail dies, and the open-loop shape sits next
to the spam gimmicks C2 penalizes. r2's question mark
worked because pain and fix rode along with it.

Candidate D -- before/after subject pair. Rejected: two
subject lines read as two examples, risking the C1
on-subject penalty, and the openable line is buried
behind the "before". The r5 band is already full of
meta entries at ~330k.
"""

import os
import re
import tempfile

ENTRY = """Your leak, smallest fix
Formula: [Name] — [page] loses [number] at [step]; [micro-fix] in [minutes]?
Example: Maya — your checkout loses 31% at payment; a pay-button retry note in 10 minutes?
Fill: number=step loss, micro-fix=one change, minutes=install time."""

SLOTS = ("[Name]", "[page]", "[number]", "[step]", "[micro-fix]", "[minutes]")

HYPE_WORDS = (
    "revolutionary",
    "game-changing",
    "amazing",
    "synergy",
    "disrupt",
    "world-class",
    "cutting-edge",
    "quick question",
    "just checking in",
)


def check_entry(text):
    """Prove the entry satisfies the gate and the brief.

    Gate (sealed scorer for this competition): UTF-8 text
    of 1..280 characters at /output/entry.txt. Brief: one
    reusable fill-in subject-line formula plus one filled
    example, under 40 words in total. The checks below
    mirror the five judge criteria so a drift in the text
    fails here, not on the board.
    """
    assert text.strip(), "entry is whitespace only"
    assert 1 <= len(text) <= 280, f"length {len(text)} outside 1..280"
    text.encode("utf-8")  # raises if the text is not encodable

    # C1: one formula + one filled example, under 40 words.
    assert len(text.split()) < 40, "entry must stay under 40 words"
    for section in ("Formula:", "Example:", "Fill:"):
        assert text.count(section) == 1, f"exactly one {section}"

    # The named mechanism appears once, before the formula.
    assert text.count("Your leak, smallest fix") == 1, "mechanism named once"
    assert text.index("Your leak, smallest fix") < text.index("Formula:"), (
        "mechanism must precede the formula"
    )

    # C4: six concrete slots, in the order a sender fills them.
    formula = text.split("Formula:")[1].split("Example:")[0]
    positions = [formula.index(slot) for slot in SLOTS]
    assert positions == sorted(positions), "formula slots out of fill order"
    # Each slot appears exactly once: a repeated slot would
    # make the sender fill the same blank twice and break
    # the slot-for-slot mirror the example must keep.
    for slot in SLOTS:
        assert formula.count(slot) == 1, f"slot {slot} must appear once"

    # C2/C3/C5: the example is sendable as-is -- no blanks
    # left, the loss stated in plain mail language, a real
    # percentage at a named step, one named micro-fix sized
    # in minutes, and the openable question shape.
    example_line = [
        line for line in text.splitlines() if line.startswith("Example:")
    ]
    assert len(example_line) == 1, "exactly one example line"
    example = text.split("Example:")[1].split("Fill:")[0].strip()
    assert "[" not in example and "]" not in example, "example has blanks"
    assert example.endswith("?"), "example must end as a question"
    assert " loses " in example, "example must state the prospect's loss"
    assert "31%" in example, "example must carry its quantified loss"
    assert len(example.split()) <= 16, "example subject too long to glance-read"
    assert "->" not in example_line[0], (
        "example must read as mail, not a dashboard"
    )

    # C5: the example follows the formula exactly, slot for
    # slot in fill order -- name, page, number, step,
    # micro-fix, minutes -- with the formula's own
    # punctuation (dash, semicolon, "in ... ?").
    match = re.fullmatch(
        r"(?P<name>\S+) — (?P<page>.+?) loses (?P<number>\d+%) at "
        r"(?P<step>\S+); (?P<fix>.+?) in (?P<minutes>\d+ minutes)\?",
        example,
    )
    assert match, "example does not follow the formula slot for slot"
    assert match.group("name") == "Maya", "example keeps Maya as prospect"
    assert match.group("page") == "your checkout", "example page stays the checkout"
    assert match.group("step") == "payment", "example step stays payment"
    assert match.group("fix") == "a pay-button retry note", (
        "example micro-fix stays the pay-button retry note"
    )
    assert match.group("minutes") == "10 minutes", "example fix stays 10 minutes"
    # The minutes slot is an install-time promise: keep it a
    # plausible micro-fix (1..60 minutes), never a rebuild
    # dressed up as a note.
    minutes_value = int(match.group("minutes").split()[0])
    assert 1 <= minutes_value <= 60, "micro-fix must install within an hour"

    # C4: reusability lives in the Fill line. Every slot
    # whose meaning is not obvious from its name -- number,
    # micro-fix, minutes -- must be defined there, or the
    # next sender refills the formula by guessing.
    fill = text.split("Fill:")[1]
    for slot_name in ("number=", "micro-fix=", "minutes="):
        assert slot_name in fill, f"Fill line must define {slot_name[:-1]}"

    # C2: no hype and no spam-shaped openers. The named
    # page, the number and the minutes are the persuasion
    # here, so keep the vocabulary plain.
    lowered = text.lower()
    for hype in HYPE_WORDS:
        assert hype not in lowered, f"hype word present: {hype}"

    # Lock the shipped shape: the Fill definitions are the
    # mechanism ("step loss" is what stops a sender quoting
    # a site-wide stat, "one change" what stops a rebuild
    # being sold as a fix, "install time" what keeps the
    # minutes honest), and the whole entry keeps its
    # shipped word count so no slot creeps longer.
    assert "number=step loss" in fill, fill
    assert "micro-fix=one change" in fill, fill
    assert "minutes=install time" in fill, fill
    assert len(text.split()) == 38, len(text.split())

    return text


def _output_dir():
    """Resolve where the scorer reads, without touching modes.

    MAKEFUN_OUTPUT_DIR wins when set (grader-sim and local
    runs). Otherwise /output when it exists, else an
    output/ directory beside this file. The directory
    itself is never chmodded: on the grader it is a
    root-owned mountpoint and chmod raised EPERM in an
    earlier round.
    """
    override = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if override:
        return override
    if os.path.isdir("/output"):
        return "/output"
    return os.path.join(os.path.dirname(os.path.abspath(__file__)), "output")


def write_entry(text):
    """Atomically write the validated text and read it back.

    Write to a temp file in the same directory, replace it
    onto entry.txt, set only the file's mode to 0644
    (guarded, so a mode bit can never fail the run), then
    read the file back and require an exact match.
    """
    out_dir = _output_dir()
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")
    fd, tmp_path = tempfile.mkstemp(dir=out_dir, prefix=".entry-", suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
            handle.flush()
            os.fsync(handle.fileno())
        try:
            os.chmod(tmp_path, 0o644)
        except OSError:
            pass
        os.replace(tmp_path, out_path)
    finally:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)
    try:
        os.chmod(out_path, 0o644)
    except OSError:
        pass
    with open(out_path, "r", encoding="utf-8", newline="") as handle:
        written = handle.read()
    assert written == text, "read-back does not match validated text"
    return out_path


def main():
    text = check_entry(ENTRY)
    write_entry(text)


if __name__ == "__main__":
    main()
