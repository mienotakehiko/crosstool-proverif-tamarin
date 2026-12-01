#!/usr/bin/env python3
"""Check two premises of Lemma 2 on the inputs of the generated model sets.

    python3 -B scheduler/lemma2/check_premises.py

Lemma 2 of the paper relates the unrolled scheduler and the atomic scheduler.
Two of its premises are no side conditions of the generator.

  R  Every responder with a table check binds the identity of the checked
     thread, which is the first fresh name of the thread, at a pair position
     of its input pattern.
  L  The leak points of one thread carry pairwise different reveal events.

The script reads the inputs of the model sets of Section 9.2 of the paper
(the twelve family members of V1, the 200 random models of V2, the two
control probes and the two signers of series G) and of the follow-ups on the
leak (two OTP members, eight signers and 200 random models with a public
derivation function). It prints one line per group and a total, and it ends
with status 1 if an input violates a premise or if a group has an unexpected
number of inputs. It needs Python 3.11 or later and starts no prover.
"""
import glob
import os
import re
import sys
import tomllib

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))

GROUPS = (
    ("V1 families", 12, ("validation/V1-families/sets/*/cim.toml",)),
    ("V2 random models", 200, ("validation/V2-random/sets/*/cim.toml",)),
    ("V2 control probes", 2, ("validation/V2-boundary/sets/controls/*/cim.toml",)),
    ("series G signers", 2, ("cim/signers/*.toml",)),
    ("reveal follow-up, OTP", 2, ("validation/V1-families/reveal_followup/inputs/*.toml",)),
    ("public derivation, signers", 8, ("validation/V1-families/public_derivation_followup/inputs/*.toml",
                                       "validation/V1-families/public_derivation_extension/inputs/*.toml")),
    ("public derivation, random models", 200, ("validation/V2-random/public_derivation_followup/inputs/*.toml",)),
)


def split_arguments(text):
    """Split the arguments of one call at the commas outside parentheses."""
    parts, depth, current = [], 0, ""
    for char in text:
        if char == "(":
            depth += 1
        elif char == ")":
            depth -= 1
        if char == "," and depth == 0:
            parts.append(current.strip())
            current = ""
        else:
            current += char
    if current.strip():
        parts.append(current.strip())
    return parts


def pair_positions(term):
    """Return the components that a pattern reaches through tuples only."""
    term = term.strip()
    match = re.fullmatch(r"tup\((.*)\)", term, re.S)
    if not match:
        return [term]
    found = []
    for part in split_arguments(match.group(1)):
        found.extend(pair_positions(part))
    return found


def scan(path):
    with open(path, "rb") as handle:
        data = tomllib.load(handle)
    thread = data.get("thread", {})
    fresh = thread.get("fresh", [])
    identity = fresh[0] if fresh else None
    events = [leak.get("event") for leak in thread.get("leak", [])]
    responders = data.get("responder", [])
    checked = [r for r in responders if r.get("check")]
    unbound = [r.get("name") for r in checked if identity not in pair_positions(r.get("input", ""))]
    return dict(leaks=len(events), equal_events=len(set(events)) != len(events), responders=len(responders),
                checked=len(checked), unbound=unbound)


def main():
    total, failed = dict(inputs=0, responders=0, checked=0, max_leaks=0), False
    for name, expected, patterns in GROUPS:
        paths = sorted(path for pattern in patterns for path in glob.glob(os.path.join(ROOT, pattern)))
        rows = [scan(path) for path in paths]
        equal = sum(r["equal_events"] for r in rows)
        unbound = sum(len(r["unbound"]) for r in rows)
        leaks = max((r["leaks"] for r in rows), default=0)
        responders, checked = sum(r["responders"] for r in rows), sum(r["checked"] for r in rows)
        print(f"{name}: {len(rows)} inputs, at most {leaks} leak point(s) per input, {equal} input(s) with equal reveal "
              f"events, {responders} responder(s), {checked} with a table check, {unbound} without the identity at a pair position")
        failed = failed or len(rows) != expected or equal > 0 or unbound > 0
        total["inputs"] += len(rows)
        total["responders"] += responders
        total["checked"] += checked
        total["max_leaks"] = max(total["max_leaks"], leaks)
    print(f"Premises of Lemma 2: {total['inputs']} inputs, at most {total['max_leaks']} leak point(s) per input, "
          f"{total['responders']} responders, {total['checked']} with a table check, "
          + ("a premise FAILS" if failed else "both premises hold on every input"))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
