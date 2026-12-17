#!/usr/bin/env python3
"""The Cold Email Subject Line Formula — in-window rebuild.

Gate, as PREP.md records it: the program writes
/output/entry.txt as UTF-8 text of 1-280 characters
and under 40 words in total. The entry must present
one reusable fill-in subject-line formula plus one
filled example that a busy stranger would actually
open. Formula and example share the same small word
budget, so the example has to prove the formula
without spending words on explanation.

Judge criteria, in priority order:

  C1  Practicality. A busy stranger must see a reason
      to open in one glance: low effort on their side,
      a clear payoff for opening.
  C2  Specificity. A named company and a concrete
      number beat any vague promise; specificity is
      what proves the sender did homework.
  C3  Reusability. Bracketed slots another sender can
      fill for a different prospect without rewriting
      the underlying idea.

Candidate adjudication:

  * Quick-question draft — "[Name], quick question
    about [company]?" It is reusable (C3 passes), but
    it promises nothing at all, so a busy stranger
    has no reason to open it (C1 and C2 both fail).
  * Revenue-boast draft — "I can double your revenue
    in 30 days!!" It sounds bold, yet it is an
    unbelievable stock claim rather than a fill-in
    formula: no slots to reuse (C3 fails) and no
    credible, specific evidence behind the number
    (C2 fails), while the double exclamation reads
    as spam to a busy reader (C1 weakens).
  * Metric-plus-fix draft — "[Name] — [their metric]
    + [specific fix] in [timeframe]?" filled with a
    named prospect, her company, a 31% cart drop and
    a 2-line checkout fix this week. The metric
    proves homework and the tiny fix promises low
    effort (C1 and C2 pass together), and every slot
    swaps cleanly for the next prospect (C3 passes).

Winning revision: the metric-plus-fix draft, refined
from a vague "improve sales with marketing help"
example to Maya, Acme, a 31% cart drop and a 2-line
fix. First-glance recognition — "that saves me work"
— beats mere correctness, and only this draft gives
a stranger that glance, so its text is preserved
verbatim at 137 characters and 24 words.

Rebuild structure: the gate caps, the four slot names
and the example anchors are named constants; one
validate() helper checks gate, slot balance and
specificity; main() runs it before writing and again
on the decoded read-back. The write is atomic (temp
file, fsync, os.replace) with 0644 file and 0755
directory permissions, then an exact byte comparison.
"""

import os
import tempfile

# ---------------------------------------------------------------------------
# Gate constants (PREP.md: 1-280 chars AND under 40 words, one line)
# ---------------------------------------------------------------------------
MIN_CHARS = 1
MAX_CHARS = 280
WORD_LIMIT_EXCLUSIVE = 40
EXPECTED_CHAR_COUNT = 137
EXPECTED_WORD_COUNT = 24

# Formula structure: exactly four fill-in slots, in this order
EXPECTED_SLOT_COUNT = 4
SLOT_NAMES = (
    "[Name]",
    "[their metric]",
    "[specific fix]",
    "[timeframe]",
)
FORMULA_PREFIX = "Formula: "
EXAMPLE_SEPARATOR = " Example: "

# Example anchors: person, company, metric, tiny fix, timeframe
EXAMPLE_TOKENS = (
    "Maya",
    "Acme's 31% cart drop",
    "2-line checkout fix",
    "this week",
)
METRIC_TOKEN = "31%"
EXPECTED_QUESTION_COUNT = 2

ENTRY = "Formula: [Name] — [their metric] + [specific fix] in [timeframe]? Example: Maya — Acme's 31% cart drop + a 2-line checkout fix this week?"


def _split_formula_and_example(text):
    """Split the entry into its formula half and example half."""
    formula, separator, example = text.partition(EXAMPLE_SEPARATOR)
    assert separator == EXAMPLE_SEPARATOR, text
    assert formula and example, text
    return formula, example


def _check_gate_caps(text):
    """Assert length, word budget, single-line shape and encoding."""
    assert MIN_CHARS <= len(text) <= MAX_CHARS, len(text)
    assert len(text) == EXPECTED_CHAR_COUNT, len(text)
    word_total = len(text.split())
    assert word_total < WORD_LIMIT_EXCLUSIVE, word_total
    assert word_total == EXPECTED_WORD_COUNT, word_total
    assert "\n" not in text and "\r" not in text
    assert text.strip() == text and text.strip()
    assert text.encode("utf-8").decode("utf-8") == text


def _check_formula_slots(formula):
    """Assert four balanced bracket slots in the required order (C3)."""
    assert formula.startswith(FORMULA_PREFIX), formula
    assert formula.count("[") == EXPECTED_SLOT_COUNT, formula
    assert formula.count("]") == EXPECTED_SLOT_COUNT, formula
    positions = []
    for slot in SLOT_NAMES:
        assert slot in formula, slot
        positions.append(formula.index(slot))
    assert positions == sorted(positions), positions
    assert formula.endswith("?"), formula


def _check_example_specificity(example, full_text):
    """Assert the filled example carries every concrete anchor (C2)."""
    for token in EXAMPLE_TOKENS:
        assert token in full_text, token
    # The concrete metric must live in the example, not the formula,
    # so the formula stays reusable while the example stays specific.
    assert METRIC_TOKEN in example, example
    assert example.endswith("?"), example


def validate(text):
    """Enforce the gate and criteria contract on *text*.

    Called on the in-memory entry before the write and
    on the decoded read-back afterwards; both must pass.
    """
    _check_gate_caps(text)
    formula, example = _split_formula_and_example(text)
    _check_formula_slots(formula)
    _check_example_specificity(example, text)

    # C1 open-me lock: exactly two questions (formula + example),
    # a concrete percentage metric, and no spam punctuation.
    assert text.count("?") == EXPECTED_QUESTION_COUNT, text
    assert "!" not in text
    assert METRIC_TOKEN in example

    # Low-effort payoff lock (C1+C3): the example must mirror
    # the formula's plus-structure — metric first, then the
    # small fix joined by " + " — and keep the fix visibly
    # tiny ("2-line") with a near timeframe ("this week"),
    # so a busy stranger reads "small ask, clear gain" in
    # one glance. A fix without the plus-join, or a vague
    # timeframe, would break the formula the example proves.
    assert " + a 2-line checkout fix" in example, example
    assert example.index(METRIC_TOKEN) < example.index("2-line")
    assert example.index("2-line") < example.index("this week")
    return text


def _resolve_output_dir():
    """Use /output when provided by the scorer, else ./output."""
    return "/output" if os.path.isdir("/output") else "output"


def _chmod_quietly(path, mode):
    """Apply a permission mode best-effort, ignoring failures."""
    try:
        os.chmod(path, mode)
    except OSError:
        pass


def write_entry_atomically(text):
    """Persist *text* as entry.txt with an atomic verified write.

    Bytes are written to a temp file in the output
    directory, flushed, fsynced and chmodded 0644,
    then os.replace moves them onto entry.txt; the
    directory is chmodded 0755. The result is read
    back as bytes, compared exactly against the
    expected UTF-8, decoded, and validated again.
    """
    out_dir = _resolve_output_dir()
    os.makedirs(out_dir, exist_ok=True)
    _chmod_quietly(out_dir, 0o755)

    final_path = os.path.join(out_dir, "entry.txt")
    expected_bytes = text.encode("utf-8")

    fd, tmp_path = tempfile.mkstemp(
        dir=out_dir, prefix=".entry-", suffix=".tmp"
    )
    try:
        with os.fdopen(fd, "wb") as handle:
            handle.write(expected_bytes)
            handle.flush()
            os.fsync(handle.fileno())
        _chmod_quietly(tmp_path, 0o644)
        os.replace(tmp_path, final_path)
    except BaseException:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise
    _chmod_quietly(final_path, 0o644)

    with open(final_path, "rb") as handle:
        landed_bytes = handle.read()
    assert landed_bytes == expected_bytes, landed_bytes
    validate(landed_bytes.decode("utf-8"))
    return final_path


def main():
    """Validate the formula entry, write it, and report."""
    validate(ENTRY)
    written_path = write_entry_atomically(ENTRY)
    print(
        f"wrote {written_path} "
        f"({len(ENTRY)} chars, {len(ENTRY.split())} words)"
    )


if __name__ == "__main__":
    main()
