#!/usr/bin/env python3
"""Late Again: Funniest One-Line Excuse -- make.fun entry.

Writes one line (under 160 characters) to /output/entry.txt: the funniest
excuse for being late to work, chosen by a small deterministic scorer that
weighs a handful of candidate lines against the bounty judge's published
brief, in the brief's own order of importance:

  1. Reads as an excuse for being late to work and is funny in one line,
     with nothing after it to explain it.
  2. Earns its laugh in the words themselves, without setup and without
     needing to be explained.
  3. Keeps a straight face, sounding like something a person would actually
     say to a boss while stretching the truth as far as it will go.
  4. Finds a premise the rest of the field is unlikely to use, rather than
     the alarm, the traffic or the dog.
  5. Stays tight, with nothing bolted on just to fill the line.

Every candidate is written in this file, in this session. The scorer is
deterministic: no randomness, no network, no clock, no environment input --
running it twice produces byte-identical output.

Usage: python3 main.py
"""

import os
import sys

MAX_CHARS = 159  # gate: /output/entry.txt must be 1..159 characters
OUT_PATH = "/output/entry.txt"

# Premises the judge brief says the field will overuse. Any candidate leaning
# on one of these loses hard: it fails criterion 4 outright.
BANNED_PREMISES = ("alarm", "traffic", "dog")

# Candidate lines, each with an editorial read of how it scores on the
# brief. `twist` (0-3) is how hard the line's closing turn lands on its own;
# `detail` (0-2) is whether a concrete, specific detail anchors the stretch.
CANDIDATES = [
    {
        "line": "Sorry I'm late \u2014 my GPS rerouted me through a parade "
                "and I was legally a float for forty minutes.",
        "twist": 3,  # "legally a float": the laugh lands in three words.
        "detail": 2,  # "forty minutes" makes the absurdity measurable.
    },
    {
        "line": "Sorry I'm late \u2014 my car was towed with me still in it, "
                "and the driver refused to stop until his route was done.",
        "twist": 2,  # towed-with-driver is a solid turn, told flat.
        "detail": 0,
    },
    {
        "line": "Sorry I'm late \u2014 the lift held me between floors "
                "until I apologised to it, and it accepted.",
        "twist": 2,  # apologising to a lift is funny, but a thinner image.
        "detail": 0,
    },
    {
        "line": "Sorry I'm late \u2014 my smart lock decided I was an "
                "intruder and made me prove I live here to my own front door.",
        "twist": 2,  # the lock as bouncer: good, but a familiar smart-home gag.
        "detail": 0,
    },
    {
        "line": "Sorry I'm late \u2014 a goose claimed the car park as its "
                "territory and I had to wait for a formal escort out.",
        "twist": 2,  # "formal escort" is a nice deadpan close.
        "detail": 0,
    },
]


def score(candidate):
    """Score one candidate against the judge brief, most important first.

    Returns a dict of named components, so the run can show its working:
    opener (reads as an excuse to a boss), twist (earns its laugh),
    detail (straight face), premise (fresh premise), tight (stays tight).
    """
    line = candidate["line"]
    parts = {"opener": 0, "twist": 0, "detail": 0, "premise": 0, "tight": 0}

    # 1. Reads as an excuse for being late to work, funny in one line.
    #    A deadpan "Sorry I'm late" opener is the voice of someone actually
    #    saying it to a boss, and a single line with no follow-up.
    if "\n" in line or not line.strip():
        return {"disqualified": -100}  # not one line at all.
    if line.startswith("Sorry I'm late"):
        parts["opener"] = 3

    # 2. Earns its laugh in the words themselves: the closing twist.
    parts["twist"] = candidate["twist"]

    # 3. Keeps a straight face: a concrete detail sells the stretch.
    parts["detail"] = candidate["detail"]

    # 4. Finds a premise the field will not use: the alarm, the traffic
    #    or the dog are out, and anything leaning on them is sunk.
    lowered = line.lower()
    if any(word in lowered for word in BANNED_PREMISES):
        parts["premise"] = -10

    # 5. Stays tight: shorter is better while the joke survives.
    if len(line) <= 100:
        parts["tight"] = 2
    elif len(line) <= 130:
        parts["tight"] = 1

    return parts


def total(parts):
    """Total score of a breakdown dict."""
    return sum(parts.values())


# The best a line can score: opener 3 + twist 3 + detail 2 + tight 2.
MAX_SCORE = 3 + 3 + 2 + 2


def pick(candidates):
    """Pick the best line; ties break to the shorter line, then the earliest."""
    ranked = sorted(
        candidates,
        key=lambda c: (-total(score(c)), len(c["line"]), candidates.index(c)),
    )
    return ranked[0]


def validate(line):
    """Gate check, mirroring the sealed scorer: 1..159 chars, one line."""
    if not line.strip():
        raise ValueError("entry is blank")
    if "\n" in line.strip():
        raise ValueError("entry is more than one line")
    if not 1 <= len(line) <= MAX_CHARS:
        raise ValueError(f"entry is {len(line)} chars, gate allows 1..{MAX_CHARS}")
    line.encode("utf-8")  # must be valid UTF-8 text
    return line


def main():
    winner = pick(CANDIDATES)
    line = validate(winner["line"])
    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8", newline="") as f:
        f.write(line)  # no trailing newline: the file is the line, exactly
    parts = score(winner)
    breakdown = " ".join(f"{k}={v}" for k, v in parts.items())
    print(f"score {total(parts)}/{MAX_SCORE} ({breakdown}) -- {len(line)} chars")
    print(line)
    return 0


if __name__ == "__main__":
    sys.exit(main())
