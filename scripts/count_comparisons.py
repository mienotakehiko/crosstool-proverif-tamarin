#!/usr/bin/env python3
"""Count the comparisons that Corollary 1 covers, with the layers that the paper reports beside them.

    python3 -B scripts/count_comparisons.py --check validation/expected_comparisons.tsv

The script prints one line "key<TAB>value" for every count. With --check it
compares the counts with a stored table and ends with status 1 if a value
differs. With --out it writes the table. It starts no prover.

Comparisons. For every property of a model set, the script takes the
placement of the eight models from validation/common/xcheck.py, with T<=n
equal to T where the side condition Bound holds, and enumerates the ordered
pairs (X, Y) of two different models in which every trace of Y is a trace of
X. It leaves out the variants on which the formula names the misuse event. A
comparison is conclusive if both models carry a verdict, and it is an excluded
pair if X carries the outcome "no such trace" and Y the outcome "such a
trace". Two models that the order equates count in both directions. The keys
with "cross" count the pairs that join a ProVerif model and a Tamarin model.
The comparisons share models and properties, so their number counts no
independent trials.

Routes. The agreement on the standard system T counts a property if ProVerif
decides it on the linear or on the unrolled encoding. The keys ROUTE count
the properties that each encoding alone decides together with Tamarin.

Acceptance. For the random models with a verifier, the keys ACCEPT sort the
models whose authentication property holds by the outcome of the property
"accept", which asks for an acceptance without a reveal, in series V2 and in
the follow-up with a public derivation function. The keys EXEC count the
signers of that follow-up whose execution property has a witness on all eight
models.
"""
import argparse
import collections
import csv
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, os.path.join(ROOT, "validation", "common"))
import xcheck  # noqa: E402

FACTS = collections.OrderedDict()
KEYS = ("sets", "records", "conclusive", "properties", "decided_on_T", "agree_on_T", "pairs", "pairs_conclusive",
        "pairs_excluded", "cross_pairs", "cross_pairs_conclusive", "cross_pairs_excluded")


def fact(key, value):
    FACTS[key] = str(value)


def set_dirs(*parts):
    root = os.path.join(ROOT, "validation", *parts)
    return [os.path.join(root, name) for name in sorted(os.listdir(root))
            if os.path.isdir(os.path.join(root, name, "results"))]


def by_property(setdir):
    """Return the order of the systems and the records of every property of one model set."""
    lemmas, records = xcheck.load(setdir)
    edges = set(xcheck.ORDER)
    if xcheck.bound_holds(setdir):
        edges.add(("T", "Tle"))
    leq = xcheck.closure(edges)
    table = collections.defaultdict(list)
    for record in records:
        record["tool"], record["lo"], record["hi"], record["short"] = xcheck.placement(record["model"])
        table[record["prop"]].append(record)
    return lemmas, leq, records, table


def count(dirs):
    c = collections.Counter()
    for setdir in dirs:
        lemmas, leq, records, table = by_property(setdir)
        c["sets"] += 1
        c["records"] += len(records)
        c["conclusive"] += sum(r["outcome"] != "N" for r in records)
        c["properties"] += len(table)
        for prop, group in table.items():
            special = {v for v, (_, misuse) in lemmas.get(prop, {}).items() if misuse}
            usable = [r for r in group if r["short"] not in special]
            base = {r["outcome"] for r in group if r["short"] == "base" and r["outcome"] != "N"}
            routes = {}
            for route, shorts in (("any", ("U", "lin")), ("unrolled", ("U",)), ("linear", ("lin",))):
                routes[route] = {r["outcome"] for r in group
                                 if r["tool"] == "PV" and r["short"].rstrip("0123456789") in shorts and r["lo"] is not None
                                 and r["outcome"] != "N" and (r["lo"], "T") in leq and ("T", r["hi"]) in leq}
            if routes["any"] and base:
                c["decided_on_T"] += 1
                c["agree_on_T"] += routes["any"] == base
            for route in ("unrolled", "linear"):
                if routes[route] and base:
                    c[route + "_decided"] += 1
                    c[route + "_agree"] += routes[route] == base
            for a in usable:
                for b in usable:
                    if a is b or a["lo"] is None or (b["hi"], a["lo"]) not in leq:
                        continue
                    kinds = ["pairs"] + (["cross_pairs"] if a["tool"] != b["tool"] else [])
                    for kind in kinds:
                        c[kind] += 1
                        if a["outcome"] != "N" and b["outcome"] != "N":
                            c[kind + "_conclusive"] += 1
                            c[kind + "_excluded"] += a["outcome"] == "H" and b["outcome"] == "W"
    return c


def outcomes(setdir, prop):
    _, records = xcheck.load(setdir)
    return [r["outcome"] for r in records if r["prop"] == prop]


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--check")
    parser.add_argument("--out")
    args = parser.parse_args()
    series = collections.OrderedDict()
    series["V1"] = count(set_dirs("V1-families", "sets"))
    series["V2"] = count(set_dirs("V2-random", "sets"))
    series["planned"] = series["V1"] + series["V2"]
    series["reveal_otp"] = count(set_dirs("V1-families", "reveal_followup", "sets"))
    series["public_signers"] = (count(set_dirs("V1-families", "public_derivation_followup", "sets"))
                                + count(set_dirs("V1-families", "public_derivation_extension", "sets")))
    series["public_random"] = count(set_dirs("V2-random", "public_derivation_followup", "sets"))
    series["public"] = series["public_signers"] + series["public_random"]
    for name, c in series.items():
        for key in KEYS:
            fact(f"CMP.{name}.{key}", c[key])
    planned = series["planned"]
    fact("ROUTE.planned.unrolled_decided", planned["unrolled_decided"])
    fact("ROUTE.planned.unrolled_agree", planned["unrolled_agree"])
    fact("ROUTE.planned.linear_decided", planned["linear_decided"])
    fact("ROUTE.planned.linear_agree", planned["linear_agree"])
    fact("ROUTE.planned.linear_open", planned["decided_on_T"] - planned["linear_decided"])
    # acceptance without a reveal in the random models whose authentication property holds
    followup = os.path.join(ROOT, "validation", "V2-random", "public_derivation_followup")
    rows = list(csv.DictReader(open(os.path.join(followup, "records", "acceptance.tsv"), encoding="utf-8"), delimiter="\t"))
    holds = [r for r in rows if r["authentication on T in V2"] == "holds"]
    accept = collections.Counter()
    for row in rows:
        v2 = outcomes(os.path.join(ROOT, "validation", "V2-random", "sets", row["set"]), "accept")
        pub = outcomes(os.path.join(followup, "sets", row["set"] + "_pub"), "accept")
        new = outcomes(os.path.join(followup, "sets", row["set"] + "_pub"), "forge_noreveal")
        accept["verifier_models"] += 1
        accept["acceptance_without_step_on_all_models_public"] += len(new) == 8 and set(new) == {"W"}
        if row["authentication on T in V2"] != "holds":
            continue
        none_v2 = len(v2) == 8 and set(v2) == {"H"}
        none_pub = len(pub) == 8 and set(pub) == {"H"}
        accept["auth_holds.no_acceptance_without_reveal_private"] += none_v2
        accept["auth_holds.no_acceptance_without_reveal_public"] += none_pub
        accept["auth_holds.no_acceptance_without_reveal_both"] += none_v2 and none_pub
        accept["auth_holds.acceptance_without_reveal_both"] += "W" in v2 and "W" in pub
    fact("ACCEPT.random.verifier_models", accept["verifier_models"])
    fact("ACCEPT.random.auth_holds", len(holds))
    for key in ("auth_holds.no_acceptance_without_reveal_private", "auth_holds.no_acceptance_without_reveal_public",
                "auth_holds.no_acceptance_without_reveal_both", "auth_holds.acceptance_without_reveal_both",
                "acceptance_without_step_on_all_models_public"):
        fact("ACCEPT.random." + key, accept[key])
    # execution witness of the signers with a public derivation function
    signers = (set_dirs("V1-families", "public_derivation_followup", "sets")
               + set_dirs("V1-families", "public_derivation_extension", "sets"))
    witness = 0
    for setdir in signers:
        cells = outcomes(setdir, "exec") + outcomes(setdir, "exec_accept")
        witness += len(cells) == 8 and set(cells) == {"W"}
    fact("EXEC.public_signers.sets", len(signers))
    fact("EXEC.public_signers.witness_on_all_models", witness)
    text = "".join(f"{key}\t{value}\n" for key, value in FACTS.items())
    if args.out:
        with open(args.out, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(text)
    elif not args.check:
        sys.stdout.write(text)
    if args.check:
        stored = dict(line.rstrip("\n").split("\t", 1) for line in open(args.check, encoding="utf-8") if line.strip())
        differing = [key for key in stored if FACTS.get(key) != stored[key]]
        for key in differing:
            print(f"DIFFERS\t{key}\tstored {stored[key]}\trecomputed {FACTS.get(key)}")
        print(f"{len(stored)} stored counts of comparisons, {len(differing)} differing.")
        sys.exit(1 if differing else 0)


if __name__ == "__main__":
    main()
