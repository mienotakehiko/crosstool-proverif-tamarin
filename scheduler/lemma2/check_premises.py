#!/usr/bin/env python3
"""Check five premises of Lemma 2 on the inputs of the generated model sets.

    python3 -B scheduler/lemma2/check_premises.py [--facts]

Lemma 2 of the paper relates the unrolled scheduler and the atomic scheduler.
Five of its premises are no side conditions of the generator.

  R  Every responder with a table check binds the identity of the checked
     thread, which is the first fresh name of the thread, at a pair position
     of its input pattern.
  L  The leak points of one thread carry pairwise different reveal events.
  A  A leak point has an event and an output and no further entry, so it
     carries no condition, and its output is a fresh name of the thread.
  I  The reveal event of a leak point carries the identity of the thread.
  X  No step and no responder emits an event with the symbol of a reveal
     event.

The script reads the inputs of the model sets of Section 9.2 of the paper
(the twelve family members of V1, the 200 random models of V2, the two
control probes and the two signers of series G) and of the follow-ups on the
leak (two OTP members, eight signers and 200 random models with a public
derivation function). It prints one line per group and a total, and it ends
with status 1 if an input violates a premise or if a group has an unexpected
number of inputs. With the option --facts, it prints the counts as lines of
a name, a tab and a value. It needs Python 3.11 or later and starts no
prover.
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


def symbol(event):
    """Return the event symbol of an event term."""
    return event.split("(", 1)[0].strip()


def event_arguments(event):
    """Return the top-level arguments of an event term."""
    match = re.fullmatch(r"\s*[A-Za-z_][A-Za-z0-9_]*\((.*)\)\s*", event, re.S)
    return split_arguments(match.group(1)) if match else []


def scan(path):
    with open(path, "rb") as handle:
        data = tomllib.load(handle)
    thread = data.get("thread", {})
    fresh = thread.get("fresh", [])
    identity = fresh[0] if fresh else None
    leaks = thread.get("leak", [])
    events = [leak.get("event") for leak in leaks]
    responders = data.get("responder", [])
    checked = [r for r in responders if r.get("check")]
    unbound = [r.get("name") for r in checked if identity not in pair_positions(r.get("input", ""))]
    others = {symbol(event) for block in thread.get("step", []) + responders for event in block.get("events", [])}
    plain = sum(set(leak) == {"event", "output"} and leak["output"] in fresh for leak in leaks)
    identified = sum(identity in event_arguments(event or "") for event in events)
    exclusive = sum(symbol(event or "") not in others for event in events)
    return dict(leaks=len(events), equal_events=len(set(events)) != len(events), responders=len(responders),
                checked=len(checked), unbound=unbound, plain=plain, identified=identified, exclusive=exclusive)


def main():
    facts = "--facts" in sys.argv[1:]
    total = dict(inputs=0, responders=0, checked=0, max_leaks=0, leaks=0, without_leak=0, violations=0)
    for name, expected, patterns in GROUPS:
        paths = sorted(path for pattern in patterns for path in glob.glob(os.path.join(ROOT, pattern)))
        rows = [scan(path) for path in paths]
        equal = sum(r["equal_events"] for r in rows)
        unbound = sum(len(r["unbound"]) for r in rows)
        most = max((r["leaks"] for r in rows), default=0)
        leaks = sum(r["leaks"] for r in rows)
        plain, identified, exclusive = (sum(r[key] for r in rows) for key in ("plain", "identified", "exclusive"))
        responders, checked = sum(r["responders"] for r in rows), sum(r["checked"] for r in rows)
        if not facts:
            print(f"{name}: {len(rows)} inputs, {leaks} leak point(s), at most {most} per input, {equal} input(s) with "
                  f"equal reveal events, {plain} without a condition and with a fresh name as output, {identified} with "
                  f"the identity in the reveal event, {exclusive} with a reveal symbol that no step or responder uses, "
                  f"{responders} responder(s), {checked} with a table check, {unbound} without the identity at a pair "
                  f"position")
        total["violations"] += (equal + unbound + (leaks - plain) + (leaks - identified) + (leaks - exclusive)
                                + (len(rows) != expected))
        total["inputs"] += len(rows)
        total["responders"] += responders
        total["checked"] += checked
        total["leaks"] += leaks
        total["without_leak"] += sum(r["leaks"] == 0 for r in rows)
        total["max_leaks"] = max(total["max_leaks"], most)
    failed = total["violations"] > 0
    if facts:
        for key, value in (("inputs", total["inputs"]), ("leak_points", total["leaks"]),
                           ("inputs_without_leak_point", total["without_leak"]),
                           ("max_leak_points", total["max_leaks"]), ("responders", total["responders"]),
                           ("responders_with_check", total["checked"]), ("premises", 5),
                           ("premise_failures", total["violations"])):
            print(f"L2P.{key}\t{value}")
    else:
        print(f"Premises of Lemma 2: {total['inputs']} inputs, {total['leaks']} leak points, at most "
              f"{total['max_leaks']} per input, {total['responders']} responders, {total['checked']} with a table check, "
              + ("a premise FAILS" if failed else "all five premises hold on every input"))
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
