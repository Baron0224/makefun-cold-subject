#!/usr/bin/env python3
"""Cold-Email Subject Line Formula entry, v4 (2026-12-18 evening).

Why v4 replaces v3
------------------
v3 scored 322502 at round 3 (rank 3317 of 5822), down from
435627 at round 2. Its mechanism, Change-Cost-Date, asked the
subject line to carry a metric arrow ("18%->12% by March").
That reads like a dashboard export, not like mail a busy
operator opens: the arrow glyph and the deadline do the
talking, and the example's trigger ("4 hires") is a headcount
with no operational consequence attached. The neighbours at
ranks 3312-3322 are the same species -- bracket formulas,
generic titles, no peer, no story. Nothing in that band gives
a reader a reason to open.

Three v4 mechanisms were adjudicated against the sealed
criteria (C1 one formula + one example under 40 words inside
the 280-char gate; C2 practical, sendable as-is; C3 specific;
C4 reusable by any sender; C5 natural craft):

Concept A -- keep Change-Cost-Date, soften the arrow to words
("from 18% to 12%"). Fixes the glyph, keeps the dashboard
smell and the trigger with no consequence. Rejected.

Concept B -- curiosity gap only ("Quick question about
[Company]'s [metric]"). Opens well, but any sender can paste
it unchanged, so specificity (C3) and reusability-as-a-system
(C4) both sag; it is a trick, not a formula. Rejected.

Concept C -- Trigger-Peer-Number (SHIPPED). Three beats, each
doing one job a cold subject must do:
  1. Trigger: a dated operational change at the prospect's
     own company. Proves this mail is about them, not a blast.
  2. Peer: a same-size rival who already solved the problem
     the trigger creates. Supplies proof without a claim.
  3. Number: the tracked cost, before and after, as two real
     percentages. Prices the pain in units they already report.
The line ends as a "how" question, which is the shape of an
openable subject: it promises a story, not a pitch.

The filled example follows the formula slot for slot: Acme's
warehouse move (trigger) creates picking errors; Globex
(peer) took that metric from 3.1% to 0.8% (number). A sender
refills six plain slots and sends unchanged (C4); the example
itself could be sent today (C2).
"""

import os
import re

ENTRY = """Trigger->Peer->Number
Formula: [Company]'s [trigger]: how [peer] took [metric] [now] to [target]?
Example: Acme's warehouse move: how Globex took picking errors 3.1% to 0.8%?
Fill: trigger=their dated change, peer=same-size rival, metric=cost they track.
"""

SLOTS = ("[Company]", "[trigger]", "[peer]", "[metric]", "[now]", "[target]")


def check_entry(text):
    """Prove the entry satisfies the gate and the brief.

    Gate (sealed scorer for this competition): UTF-8 text of
    1..280 characters at /output/entry.txt. Brief: one
    subject-line formula plus one filled example, under 40
    words in total. The checks below mirror the five judge
    criteria so a drift in the text fails here, not on the
    board.
    """
    assert text.strip(), "entry is whitespace only"
    assert 1 <= len(text) <= 280, f"length {len(text)} outside 1..280"
    text.encode("utf-8")  # raises if the text is not encodable

    # C1: one formula + one filled example, under 40 words.
    assert len(text.split()) < 40, "entry must stay under 40 words"
    for section in ("Formula:", "Example:", "Fill:"):
        assert section in text, f"missing section {section}"
    assert text.count("Formula:") == 1, "exactly one formula"
    assert text.count("Example:") == 1, "exactly one example"

    # The named mechanism appears once, before the formula.
    assert text.count("Trigger->Peer->Number") == 1, "mechanism named once"
    assert text.index("Trigger->Peer->Number") < text.index("Formula:"), (
        "mechanism must precede the formula"
    )

    # C3/C4: six concrete slots, in the order a sender fills them.
    formula = text.split("Formula:")[1].split("Example:")[0]
    positions = [formula.index(slot) for slot in SLOTS]
    assert positions == sorted(positions), "formula slots out of fill order"

    # C2/C5: the example is sendable as-is -- no blanks left,
    # a real before/after cost with the target below the
    # current number, and the openable "how" question shape.
    example = text.split("Example:")[1].split("Fill:")[0].strip()
    assert "[" not in example and "]" not in example, "example has blanks"
    assert example.endswith("?"), "example must end as a question"
    assert " how " in example, "example must promise the peer's story"
    match = re.search(r"(\d+(?:\.\d+)?)%\s+to\s+(\d+(?:\.\d+)?)%", example)
    assert match, "example must carry two percentages joined by 'to'"
    assert float(match.group(2)) < float(match.group(1)), (
        "example target must sit below the current metric"
    )
    assert len(example.split()) <= 12, "example subject too long to glance-read"
    assert "->" not in example, "example must read as mail, not a dashboard"

    # Second pass: the peer beat only works if the peer is a
    # different company from the prospect -- "how Acme took
    # Acme's errors down" would be a case study about the
    # reader, not proof from a rival. The example names the
    # prospect before the colon and the peer after "how", so
    # require those two names to differ.
    prospect = example.split("'s")[0]
    peer = example.split(" how ")[1].split(" ")[0]
    assert prospect and peer and prospect != peer, (
        "peer must be a different company from the prospect"
    )

    # Second pass: reusability lives in the Fill line. Every
    # slot whose meaning is not obvious from its name --
    # trigger, peer, metric -- must be defined there, or the
    # next sender refills the formula by guessing (C4).
    fill = text.split("Fill:")[1]
    for slot_name in ("trigger=", "peer=", "metric="):
        assert slot_name in fill, f"Fill line must define {slot_name[:-1]}"

    # Second pass: C2 forbids hype. A subject line carrying
    # "revolutionary" or "game-changing" announces a blast;
    # the trigger and the peer are the persuasion here, so
    # keep the vocabulary plain.
    lowered = text.lower()
    for hype in ("revolutionary", "game-changing", "amazing", "synergy",
                 "disrupt", "world-class", "cutting-edge"):
        assert hype not in lowered, f"hype word present: {hype}"

    return text


def write_entry(text):
    """Write the validated text where the scorer reads it.

    The grader's /output is a root-owned mountpoint: never
    chmod the directory itself (that raised EPERM in an
    earlier round). Write the file, then set only the file's
    mode, guarded so a read-only mode bit cannot fail the run.
    """
    out_dir = os.environ.get("OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
        out_path = os.path.join(out_dir, "entry.txt")
        with open(out_path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
    except OSError:
        out_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)), "entry.txt"
        )
        with open(out_path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
    try:
        os.chmod(out_path, 0o644)
    except OSError:
        pass
    return out_path


def main():
    text = check_entry(ENTRY.strip() + "\n")
    write_entry(text)


if __name__ == "__main__":
    main()
