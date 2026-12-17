#!/usr/bin/env python3
"""The Cold Email Subject Line Formula (prep v1).

Gate: program writes /output/entry.txt, UTF-8, 1-280
chars and under 40 words total: one reusable fill-in
subject-line formula plus one filled example that a busy
stranger would open.

Judge criteria, in order:
1. Practicality: a busy stranger sees a reason to open
   in one glance; low effort, clear payoff.
2. Specificity: a named company and a concrete number
   beat any vague promise.
3. Reusability: bracketed slots another sender can fill
   for a different prospect without rewriting the idea.

Candidates judged against the criteria:
- DRAFT A: "[Name], quick question about [company]?"
  Reusable (3) but it promises nothing, so a busy
  stranger has no reason to open (1, 2).
- DRAFT B: "I can double your revenue in 30 days!!"
  Sounds bold, but it is an unbelievable stock claim,
  not a fill-in formula at all (2, 3).
- DRAFT C: "[Name] - [their metric] + [specific fix]
  in [timeframe]?" filled with a named prospect, her
  company, a 31% drop and a 2-line fix this week. The
  metric proves homework, the tiny fix promises low
  effort (1, 2), and every slot swaps cleanly (3).

WINNER (137 chars, 24 words): DRAFT C, revised from a
vague "improve sales" example to Maya, Acme, a 31% cart
drop and a 2-line fix. First-glance recognition - "that
saves me work" - beats mere correctness, and only C
gives a stranger that glance.
"""
import os

ENTRY = "Formula: [Name] — [their metric] + [specific fix] in [timeframe]? Example: Maya — Acme's 31% cart drop + a 2-line checkout fix this week?"


def main():
    assert 1 <= len(ENTRY) <= 280, len(ENTRY)
    assert len(ENTRY.split()) < 40, len(ENTRY.split())
    assert "\n" not in ENTRY and "\r" not in ENTRY
    assert ENTRY.strip() == ENTRY and ENTRY.strip()
    assert ENTRY.encode("utf-8").decode("utf-8") == ENTRY
    # One formula plus one example, slots in brackets (criteria 2, 3):
    assert ENTRY.startswith("Formula: ")
    assert " Example: " in ENTRY
    formula = ENTRY.split(" Example: ")[0]
    assert formula.count("[") == formula.count("]") == 4
    for slot in ("[Name]", "[their metric]", "[specific fix]", "[timeframe]"):
        assert slot in formula, slot
    # Example specificity (criterion 2): person, company, number, tiny fix.
    for token in ("Maya", "Acme's 31% cart drop", "2-line checkout fix",
                  "this week"):
        assert token in ENTRY, token
    assert ENTRY.endswith("?")
    # Open-me lock (criterion 1): exactly two questions (formula +
    # example), a concrete % metric, and no spam punctuation.
    assert ENTRY.count("?") == 2 and "!" not in ENTRY
    assert "31%" in ENTRY.split(" Example: ")[1]
    out_dir = "/output" if os.path.isdir("/output") else "output"
    os.makedirs(out_dir, exist_ok=True)
    try:
        os.chmod(out_dir, 0o755)
    except OSError:
        pass
    path = os.path.join(out_dir, "entry.txt")
    tmp_path = path + ".tmp"
    with open(tmp_path, "w", encoding="utf-8") as f:
        f.write(ENTRY)
    try:
        os.chmod(tmp_path, 0o644)
    except OSError:
        pass
    os.replace(tmp_path, path)
    try:
        os.chmod(path, 0o644)
    except OSError:
        pass
    with open(path, "rb") as f:
        landed = f.read()
    assert landed == ENTRY.encode("utf-8"), landed
    print(f"wrote {path} ({len(ENTRY)} chars)")


if __name__ == "__main__":
    main()
