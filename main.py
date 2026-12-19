#!/usr/bin/env python3
"""Cold-Email Subject Line Formula entry, v5 (2026-12-19 morning).

Debrief: what three scored rounds actually say
-----------------------------------------------
v2 (Maya/Acme, a named person opening on a metric and its
fix) scored 435627 at round 2, rank 2471 of 5307.
v3 (Change-Cost-Date, a metric arrow with a deadline) scored
322502 at round 3, rank 3317 of 5822.
v4 (Trigger-Peer-Number, Acme/Globex) scored 370293 at
round 4, rank 2996 of 6086.

The ordering is v2 > v4 > v3, and it carries one clear
lesson: the person-anchored opener beat both later shapes.
v3's dashboard arrow was the weakest of the three -- glyphs
and deadlines do not read like mail. v4 recovered part of
the loss by adding peer proof, but it kept a prospect-first
syntax ("Acme's warehouse move: how Globex took...") and
leaned on Acme and Globex, the two most textbook fake
company names there are. That is specificity theatre: the
slots look filled while telling the reader nothing that
feels researched.

Criteria (the sealed five, as carried since v4)
-------------------------------------------------
C1 one formula + one example under 40 words inside the
   280-char gate;
C2 practical, sendable as-is;
C3 specific;
C4 reusable by any sender;
C5 natural craft.

Adjudication for v5
-------------------
Candidate A -- keep v4 and swap only the company names.
Rejected: it preserves the prospect-first syntax that
already scored 370293, and the trigger's consequence stays
vague. New paint on a judged shape is not a new mechanism.

Candidate B -- curiosity-gap "quick question". Rejected:
any sender can paste it unchanged, so specificity and
reusability both sag. It is a trick, not a formula, and it
spends the subject line without proving any homework.

Candidate C -- revert to v2's Maya/Acme text verbatim.
Rejected: that re-enters a text the board has already
judged, and it brings back the Acme fake-name weakness
that v5 exists to fix.

Shipped -- Trigger->Peer->Number, reordered around the
person. v5 restores the named-person opener that made v2
the strongest round while keeping v4's peer proof. The
formula now reads "[Name] -- [peer] cut [metric] [now] to
[target] after [trigger]?": a person first, then a rival's
result in a metric the reader already tracks, and the
trigger moved to the end as the relevance clause ("after
its Leeds depot move") instead of a scene-setting prefix.
Priya, Brennan and Leeds read as real homework rather than
placeholder names, which is what specificity asks for; the
example can be sent exactly as written; and the Fill line
defines the trigger as a change on both sides, so the next
sender refills all six slots without guessing what kind of
change counts.
"""

import os
import re
import tempfile

ENTRY = """Trigger->Peer->Number
Formula: [Name] — [peer] cut [metric] [now] to [target] after [trigger]?
Example: Priya — Brennan cut picking errors 3.1% to 0.8% after its Leeds depot move?
Fill: trigger=change on both sides, peer=same-size rival, metric=cost they track."""

SLOTS = ("[Name]", "[peer]", "[metric]", "[now]", "[target]", "[trigger]")

HYPE_WORDS = (
    "revolutionary",
    "game-changing",
    "amazing",
    "synergy",
    "disrupt",
    "world-class",
    "cutting-edge",
)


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
        assert text.count(section) == 1, f"exactly one {section}"

    # The named mechanism appears once, before the formula.
    assert text.count("Trigger->Peer->Number") == 1, "mechanism named once"
    assert text.index("Trigger->Peer->Number") < text.index("Formula:"), (
        "mechanism must precede the formula"
    )

    # C4: six concrete slots, in the order a sender fills them.
    formula = text.split("Formula:")[1].split("Example:")[0]
    positions = [formula.index(slot) for slot in SLOTS]
    assert positions == sorted(positions), "formula slots out of fill order"

    # C2/C3/C5: the example is sendable as-is -- no blanks
    # left, the peer's cut stated in plain mail language, a
    # real before/after cost with the target below the
    # current number, and the openable question shape.
    example_line = [
        line for line in text.splitlines() if line.startswith("Example:")
    ]
    assert len(example_line) == 1, "exactly one example line"
    example = text.split("Example:")[1].split("Fill:")[0].strip()
    assert "[" not in example and "]" not in example, "example has blanks"
    assert example.endswith("?"), "example must end as a question"
    assert " cut " in example, "example must state the peer's cut"
    match = re.search(r"(\d+(?:\.\d+)?)%\s+to\s+(\d+(?:\.\d+)?)%", example)
    assert match, "example must carry two percentages joined by 'to'"
    assert float(match.group(2)) < float(match.group(1)), (
        "example target must sit below the current metric"
    )
    assert (match.group(1), match.group(2)) == ("3.1", "0.8"), (
        "example percentages must stay 3.1 to 0.8"
    )
    assert len(example.split()) <= 14, "example subject too long to glance-read"
    assert "->" not in example_line[0], (
        "example must read as mail, not a dashboard"
    )

    # Second pass: the peer beat only works if the peer is
    # someone other than the named prospect -- "Priya --
    # Priya cut..." would be a note about the reader, not
    # proof from a rival. The example names the prospect
    # before the dash and the peer right after it, so
    # require those two names to differ.
    assert " — " in example, "example must open person, then peer"
    prospect = example.split(" — ")[0].strip()
    peer = example.split(" — ")[1].split()[0]
    assert prospect and peer and prospect != peer, (
        "peer must differ from the named prospect"
    )
    assert (prospect, peer) == ("Priya", "Brennan"), (
        "example must keep Priya as prospect and Brennan as peer"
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
    # the person, the peer and the trigger are the
    # persuasion here, so keep the vocabulary plain.
    lowered = text.lower()
    for hype in HYPE_WORDS:
        assert hype not in lowered, f"hype word present: {hype}"

    # Third-pass hardening (added after a full local
    # run): the Fill definitions are the mechanism, so
    # lock their exact wording - "change on both sides"
    # is what stops a sender picking a trigger only the
    # peer felt, and "same-size rival" is what stops a
    # giant's result being quoted at a small prospect.
    # The example's trigger must stay a place the
    # prospect can picture, and the whole entry keeps
    # its shipped word count so no slot creeps longer.
    assert "trigger=change on both sides" in fill, fill
    assert "peer=same-size rival" in fill, fill
    assert "metric=cost they track" in fill, fill
    assert "Leeds depot move" in example, example
    assert len(text.split()) == 37, len(text.split())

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
