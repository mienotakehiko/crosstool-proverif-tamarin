#!/usr/bin/env python3
"""Compare the public model sets of the random models with the sets of series V2.

    python3 -B check_model_part_random.py REPOSITORY SETS [SET ...]

REPOSITORY is a clone of the reproduction package, and SETS holds the model
sets <set>_pub of the follow-up. Without further arguments, the script checks
all 200 sets. For each of the eight model files of a set, it compares the
file with its counterpart of series V2 after the removal of the first line,
which names the generator and the input, and after the replacement of the
model name. It requires three points.

  1. The model part differs by the declaration of prf alone, which loses
     the attribute "private".
  2. Every query or lemma of series V2 occurs unchanged and in the same order.
  3. The file holds two further queries or lemmas, auth_noreveal and
     forge_noreveal, if the model has a verifier, and none otherwise.

A difference between a verdict of the follow-up and a verdict of series V2 on
a property of V2 can then only stem from the declaration of prf.
"""
import glob
import os
import re
import sys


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
    v2_sets = os.path.join(repository, "validation", "V2-random", "sets")
    members = sys.argv[3:] or sorted(os.listdir(v2_sets))
    problems = []
    count = with_new = 0
    for member in members:
        old_name = member.upper()
        new_name = old_name + "_PUB"
        new_dir = os.path.join(sets, member + "_pub")
        files = sorted(glob.glob(os.path.join(new_dir, "*.pv")) + glob.glob(os.path.join(new_dir, "*.spthy")))
        if len(files) != 8:
            problems.append(f"{member}_pub: {len(files)} model files instead of 8")
        extras = set()
        for new in files:
            base = os.path.basename(new)
            old = os.path.join(v2_sets, member, base.replace("_PUB", ""))
            count += 1
            if not os.path.exists(old):
                problems.append(f"{base}: series V2 has no counterpart")
                continue
            new_model, new_props = split(new, new_name, "MODEL")
            old_model, old_props = split(old, old_name, "MODEL")
            if old_model.count(" [private]") != 1 or "private" in new_model:
                problems.append(f"{base}: unexpected declaration of a private function")
            elif old_model.replace(" [private]", "") != new_model:
                problems.append(f"{base}: the model part differs beyond the declaration of prf")
            if not old_props or new_props[:len(old_props)] != old_props:
                problems.append(f"{base}: a property of series V2 is missing or changed")
            extra = tuple(property_name(item) for item in new_props[len(old_props):])
            extras.add(extra)
            has_verifier = any(property_name(item) == "auth" for item in old_props)
            if extra != (("auth_noreveal", "forge_noreveal") if has_verifier else ()):
                problems.append(f"{base}: unexpected further properties {list(extra)}")
        with_new += extras == {("auth_noreveal", "forge_noreveal")}
    for line in problems[:30]:
        print("DIFFERENT " + line)
    if len(problems) > 30:
        print(f"... and {len(problems) - 30} further differences")
    print(f"{count} model files compared with series V2, {len(problems)} differences beyond the "
          f"declaration of prf and the new properties; {with_new} of {len(members)} sets hold the two new properties")
    sys.exit(1 if problems or count != 8 * len(members) else 0)


if __name__ == "__main__":
    main()
