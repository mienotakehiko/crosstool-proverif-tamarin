#!/usr/bin/env python3
"""Compare the model sets of the extension with the archived sets of series V1.

    python3 -B check_model_part.py REPOSITORY SETSDIR [MEMBER ...]

The extension declares the function prf public and appends two properties.
For each model file under SETSDIR/<member>_pub/, the script removes the first
line, which names the generator version and the input file, renames the model
and separates the queries or lemmas from the rest. It then requires three
facts.

  1. The model part equals the model part of the file of series V1 once the
     attribute [private] is removed from the single declaration of prf there.
  2. Every query or lemma of the file of series V1 occurs unchanged, in the
     same order.
  3. The file holds exactly two further queries or lemmas, whose names end
     with _noreveal.

A difference between a verdict of the extension and a verdict of series V1 on
a property of V1 can therefore only stem from the declaration of prf. The
script starts no prover. Without a list of members it checks all six.
"""
import glob
import os
import re
import sys

MEMBERS = ("lmots_w1m1", "lms_h1w1", "lmots_w3m1", "lmots_w4m1", "lms_h2w1", "lmots_w2m2")


def split(path, name, common):
    """Return the model part and the list of queries or lemmas of one file."""
    with open(path, encoding="utf-8") as handle:
        text = handle.read().replace(name, common)
    text = "\n".join(text.split("\n")[1:])
    if path.endswith(".spthy"):
        pattern = r"\nlemma .*?(?=\nlemma |\nend\n)"
    else:
        pattern = r"\(\* \w+ \*\)\nquery.*?\.\n\n"
    properties = [item.strip() for item in re.findall(pattern, text, flags=re.S)]
    return re.sub(pattern, "", text, flags=re.S), properties


def property_name(item):
    match = re.match(r"lemma (\w+)|\(\* (\w+) \*\)", item)
    return match.group(1) or match.group(2)


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    repository, sets = sys.argv[1], sys.argv[2]
    members = sys.argv[3:] or MEMBERS
    v1_sets = os.path.join(repository, "validation", "V1-families", "sets")
    problems = []
    count = 0
    for member in members:
        if member not in MEMBERS:
            sys.exit(f"unknown member {member}")
        old_name = member.upper()
        new_name = old_name + "_PUB"
        new_dir = os.path.join(sets, member + "_pub")
        files = sorted(glob.glob(os.path.join(new_dir, "*.pv")) + glob.glob(os.path.join(new_dir, "*.spthy")))
        if len(files) != 8:
            problems.append(f"{member}_pub: {len(files)} model files instead of 8")
        for new in files:
            base = os.path.basename(new)
            old = os.path.join(v1_sets, member, base.replace("_PUB", ""))
            count += 1
            if not os.path.exists(old):
                problems.append(f"{base}: series V1 has no counterpart")
                continue
            new_model, new_props = split(new, new_name, "MODEL")
            old_model, old_props = split(old, old_name, "MODEL")
            if old_model.count(" [private]") != 1 or "private" in new_model:
                problems.append(f"{base}: unexpected declaration of a private function")
            elif old_model.replace(" [private]", "") != new_model:
                problems.append(f"{base}: the model part differs beyond the declaration of prf")
            if not old_props or new_props[:len(old_props)] != old_props:
                problems.append(f"{base}: a property of series V1 is missing or changed")
            extra = [property_name(item) for item in new_props[len(old_props):]]
            if len(extra) != 2 or not all(name.endswith("_noreveal") for name in extra):
                problems.append(f"{base}: unexpected further properties {extra}")
    for line in problems:
        print("DIFFERENT " + line)
    print(f"{count} model files compared with series V1, {len(problems)} differences beyond the "
          "declaration of prf and the two new properties")
    sys.exit(1 if problems or count != 8 * len(members) else 0)


if __name__ == "__main__":
    main()
