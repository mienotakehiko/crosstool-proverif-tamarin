#!/usr/bin/env python3
"""Cross-check and summarize the extension of the public-derivation follow-up of series V1.

    python3 -B summarize_public_extension.py REPOSITORY WORKDIR [--no-write]

REPOSITORY is a clone of the reproduction package and WORKDIR the working
directory of run_public_extension.sh. The script reads the records under
WORKDIR/sets/<set>/results/, applies the cross-check of the validation series
(validation/common/xcheck.py of the repository) with the predictions of
inputs/expected_public.tsv and compares the properties of series V1 with the
records of series V1. It writes four files under WORKDIR/records/, which are
summary.txt, xcheck.txt, xcheck.json and raw-verdict-lines.tsv. The last file
holds the verdict line and the SHA-256 hash of the complete output of every
job. With --no-write it prints the summary and writes no file. The script
starts no prover. For the records of this repository, the call is

    python3 -B validation/V1-families/public_derivation_extension/summarize_public_extension.py . validation/V1-families/public_derivation_extension --no-write

The repository holds no raw outputs, so this call omits the line on the tool
outputs and otherwise prints records/summary.txt.

For each member, the summary states one of four lines.

  CONFIRMED      both tools decide the unforgeability property and its
                 reachability form, with and without the reveal alternative,
                 on the standard system, the property with the alternative
                 holds, the property without it has a trace, no verdict
                 contradicts a prediction or the inclusion chain, and every
                 comparable outcome of a property of series V1 equals the
                 outcome of series V1
  INCOMPLETE     a verdict that the first line needs is missing
  NOT CONFIRMED  a verdict contradicts a prediction, the inclusion chain or
                 an outcome of series V1
  NOT RUN        the member has no records

The last line of the summary states the same for the six members together.
The exit status is 0 if every member is confirmed, 1 if a verdict is missing
and no contradiction occurs, and 3 if a contradiction occurs.
"""
import argparse
import hashlib
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
MEMBERS = ("lmots_w1m1", "lms_h1w1", "lmots_w3m1", "lmots_w4m1", "lms_h2w1", "lmots_w2m2")
LABEL = {"lmots_w1m1": "LM-OTS(1,1)", "lms_h1w1": "LMS(1,1)", "lmots_w3m1": "LM-OTS(3,1)",
         "lmots_w4m1": "LM-OTS(4,1)", "lms_h2w1": "LMS(2,1)", "lmots_w2m2": "LM-OTS(2,2)"}
# Properties per family: those of series V1 first, then the two new ones.
PROPERTIES = {
    "lmots": ("exec_accept", "LS1_unforge", "forge", "LS1_unforge_noreveal", "forge_noreveal"),
    "lms": ("exec", "LS4_pure", "LS4", "LS1", "LS3_forge", "LS1_noreveal", "LS3_forge_noreveal"),
}
COLUMNS = ("U", "Urb", "lin", "rep", "base", "rb1", "cl1", "omega")
# Outcomes that the conclusion needs on the standard system T: Tamarin on the
# base theory and ProVerif on the unrolled encoding, whose traces are those of T
# because the update bound holds.
NEEDED = {
    "lmots": {"LS1_unforge": "H", "forge": "H", "LS1_unforge_noreveal": "W", "forge_noreveal": "W"},
    "lms": {"LS1": "H", "LS3_forge": "H", "LS1_noreveal": "W", "LS3_forge_noreveal": "W"},
}


def sha256(path):
    with open(path, "rb") as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def column(short):
    """Column of a model in the tables: the unrolled encodings drop their depth."""
    return re.sub(r"\d+$", "", short) if short.startswith("U") else short


def outcomes(xcheck, setdir):
    """Map (property, column) to (outcome, raw verdict, proof steps, seconds) with the last record of each job."""
    table = {}
    _, records = xcheck.load(setdir)
    extra = {}
    for record in xcheck.last_records(os.path.join(setdir, "results", "tam_results.jsonl"), "lemma"):
        extra[(record["model"], record["lemma"])] = (record.get("steps"), record.get("seconds"))
    for record in records:
        short = column(xcheck.placement(record["model"])[3])
        steps, seconds = extra.get((record["model"], record["prop"]), (None, None))
        table[(record["prop"], short)] = (record["outcome"], record["raw"], steps, seconds)
    return table


def tool_lines(setdir):
    path = os.path.join(setdir, "results", "environment.json")
    if not os.path.exists(path):
        return ["environment record: missing"]
    with open(path, encoding="utf-8") as handle:
        env = json.load(handle)
    tamarin = env.get("tamarin", "")
    maude = re.search(r"Maude version ([\d.]+)", tamarin)
    return [
        f"last call of {env.get('date_utc')} on {env.get('system')}, {env.get('processors')} processors",
        f"ProVerif: {env.get('proverif', '').split(' | ')[0].split('. ')[0]}",
        f"Tamarin: {tamarin.split(',')[0]}" + (f", Maude {maude.group(1)}" if maude else ""),
        f"limits of the last call: {json.dumps(env.get('limits'))}",
        f"runner hash: {env.get('script_sha256')}",
    ]


def raw_lines(xcheck, name, setdir):
    """Rows of raw-verdict-lines.tsv for one set, and the jobs whose record differs from the output."""
    rows, differing = [], []
    out = os.path.join(setdir, "results", "out")
    last_pv = {(r["model"], r["query"]): r["verdict"]
               for r in xcheck.last_records(os.path.join(setdir, "results", "pv_results.jsonl"), "query")}
    last_tm = {(r["model"], r["lemma"]): r["verdict"]
               for r in xcheck.last_records(os.path.join(setdir, "results", "tam_results.jsonl"), "lemma")}
    for path in sorted(p for p in os.listdir(setdir) if p.endswith(".pv")):
        model = path[:-3]
        source = os.path.join(out, model + ".pvout")
        if not os.path.exists(source):
            continue
        with open(os.path.join(setdir, path), encoding="utf-8") as handle:
            names = re.findall(r"^\(\* (\w+) \*\)\nquery", handle.read(), re.M)
        with open(source, errors="replace") as handle:
            text = handle.read()
        found = re.findall(r"^(RESULT .* (is true|is false|cannot be proved)\.)$", text, re.M)
        digest = sha256(source)
        for index, (line, result) in enumerate(found):
            prop = names[index] if index < len(names) else f"q{index}"
            verdict = {"is true": "true", "is false": "false", "cannot be proved": "cannot"}[result]
            rows.append((name, "PV", model, prop, verdict, f"sets/{name}/results/out/{model}.pvout", digest, line))
            if last_pv.get((model, prop)) != verdict:
                differing.append(f"{model} {prop}")
    for path in sorted(p for p in os.listdir(setdir) if p.endswith(".spthy")):
        model = path[:-6]
        with open(os.path.join(setdir, path), encoding="utf-8") as handle:
            lemmas = re.findall(r"^lemma ([A-Za-z0-9_]+)", handle.read(), re.M)
        for lemma in lemmas:
            source = os.path.join(out, f"{model}__{lemma}.out")
            if not os.path.exists(source):
                continue
            with open(source, errors="replace") as handle:
                text = handle.read()
            match = re.search(rf"^\s*{re.escape(lemma)} \((all-traces|exists-trace)\): (.*)$", text, re.M)
            line = match.group(0).strip() if match else ""
            verdict = ("verified" if match and match.group(2).startswith("verified") else
                       "falsified" if match and match.group(2).startswith("falsified") else "none")
            rows.append((name, "TM", model, lemma, verdict, f"sets/{name}/results/out/{model}__{lemma}.out",
                         sha256(source), line))
            recorded = last_tm.get((model, lemma))
            if (recorded if recorded in ("verified", "falsified") else "none") != verdict:
                differing.append(f"{model} {lemma}")
    return rows, differing


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("repository")
    parser.add_argument("workdir")
    parser.add_argument("--no-write", action="store_true")
    args = parser.parse_args()
    common = os.path.join(args.repository, "validation", "common")
    v1_sets = os.path.join(args.repository, "validation", "V1-families", "sets")
    sys.path.insert(0, common)
    import xcheck  # the cross-check of the validation series

    expected_path = os.path.join(HERE, "inputs", "expected_public.tsv")
    expected = xcheck.read_expected(expected_path)
    out = ["Extension of the public-derivation follow-up of series V1: six further signers with a public derivation function",
           "Outcomes: H = no such trace, W = such a trace exists, N = no outcome, - = no query or lemma", ""]

    total = dict(records=0, conclusive=0, pairs=0, unexpected=0, unresolved=0, agree=0, differ=0, properties=0)
    v1_equal = v1_compared = steps_equal = steps_compared = 0
    status_of, run_dirs, raw_rows, raw_differing = {}, [], [], []
    seconds = dict(pv=0.0, tm=0.0)
    first = True
    for member in MEMBERS:
        name = member + "_pub"
        family = member.split("_")[0]
        setdir = os.path.join(args.workdir, "sets", name)
        results = os.path.join(setdir, "results")
        if not (os.path.exists(os.path.join(results, "pv_results.jsonl"))
                and os.path.exists(os.path.join(results, "tam_results.jsonl"))):
            out += [f"== {name} ({LABEL[member]})", "   NOT RUN: no records", ""]
            status_of[member] = "NOT RUN"
            continue
        if first:
            out[2:2] = tool_lines(setdir) + [""]
            first = False
        run_dirs.append(setdir)
        report = xcheck.check_set(setdir, expected)
        table = outcomes(xcheck, setdir)
        out.append(f"== {name} ({LABEL[member]})")
        out.append("   " + "property".ljust(22) + "".join(c.ljust(7) for c in COLUMNS))
        for prop in PROPERTIES[family]:
            out.append("   " + prop.ljust(22)
                       + "".join(table.get((prop, c), ("-",))[0].ljust(7) for c in COLUMNS))
        out.append(f"   records with a verdict: {report['conclusive']} of {report['records']}")
        out.append(f"   excluded pairs: {len(report['excluded_pairs'])}, outcomes against the prediction: "
                   f"{len(report['unexpected'])}, predicted outcomes without a verdict: {len(report['unresolved'])}")
        out.append(f"   properties on which both tools decide and agree on T: {report['both_tools_agree_on_T']} of "
                   f"{report['properties']} (they differ on {report['both_tools_differ_on_T']})")
        for item in report["excluded_pairs"]:
            out.append(f"   EXCLUDED PAIR {item['property']}: holds on {item['holds_on']}, trace on {item['trace_on']}")
        for item in report["unexpected"]:
            out.append(f"   AGAINST THE PREDICTION {item['property']} on {item['model']}: "
                       f"{item['outcome']} (predicted {item['expected']})")
        for item in report["unresolved"]:
            out.append(f"   NO VERDICT {item['property']} on {item['model']} (predicted {item['expected']})")
        total["records"] += report["records"]
        total["conclusive"] += report["conclusive"]
        total["pairs"] += len(report["excluded_pairs"])
        total["unexpected"] += len(report["unexpected"])
        total["unresolved"] += len(report["unresolved"])
        total["agree"] += report["both_tools_agree_on_T"]
        total["differ"] += report["both_tools_differ_on_T"]
        total["properties"] += report["properties"]
        needed_missing, needed_wrong = [], []
        for prop, wanted in NEEDED[family].items():
            for col in ("base", "U"):
                got = table.get((prop, col), ("N",))[0]
                if got == "N":
                    needed_missing.append(f"{prop} on {col}")
                elif got != wanted:
                    needed_wrong.append(f"{prop} on {col}: {got}")
        # The properties of series V1 against the last records of series V1.
        old = outcomes(xcheck, os.path.join(v1_sets, member))
        different = []
        for prop in (p for p in PROPERTIES[family] if not p.endswith("_noreveal")):
            for col in COLUMNS:
                new_cell, old_cell = table.get((prop, col)), old.get((prop, col))
                if not new_cell or not old_cell or "N" in (new_cell[0], old_cell[0]):
                    continue
                v1_compared += 1
                v1_equal += new_cell[0] == old_cell[0]
                if new_cell[0] != old_cell[0]:
                    different.append(f"   DIFFERENT FROM V1 {prop} on {col}: {new_cell[0]} here, {old_cell[0]} in V1")
                if new_cell[2] is not None and old_cell[2] is not None:
                    steps_compared += 1
                    steps_equal += new_cell[2] == old_cell[2]
        out += different
        rows, differing = raw_lines(xcheck, name, setdir)
        raw_rows += rows
        raw_differing += differing
        out += [f"   RECORD DIFFERS FROM OUTPUT {item}" for item in differing]
        for file, key, kind in (("pv_results.jsonl", "query", "pv"), ("tam_results.jsonl", "lemma", "tm")):
            seen = {}
            for record in xcheck.last_records(os.path.join(results, file), key):
                seen[record["model"] if kind == "pv" else (record["model"], record[key])] = record.get("seconds", 0)
            seconds[kind] += sum(seen.values())
        if (report["excluded_pairs"] or report["unexpected"] or report["both_tools_differ_on_T"]
                or needed_wrong or different or differing):
            status_of[member] = "NOT CONFIRMED"
            out.append("   NOT CONFIRMED: " + "; ".join(needed_wrong or ["see the lines in capital letters above"]))
        elif needed_missing:
            status_of[member] = "INCOMPLETE"
            out.append("   INCOMPLETE: no verdict for " + "; ".join(needed_missing))
        else:
            status_of[member] = "CONFIRMED"
            out.append("   CONFIRMED")
        out.append("")

    out.append("== total")
    out.append(f"   members with records: {len(run_dirs)} of {len(MEMBERS)}")
    out.append(f"   records with a verdict: {total['conclusive']} of {total['records']}")
    out.append(f"   excluded pairs: {total['pairs']}, outcomes against the prediction: {total['unexpected']}, "
               f"predicted outcomes without a verdict: {total['unresolved']}")
    out.append(f"   properties on which both tools decide and agree on T: {total['agree']} of {total['properties']} "
               f"(they differ on {total['differ']})")
    out.append(f"   properties of series V1 against the records of series V1: {v1_equal} of {v1_compared} "
               f"comparable outcomes equal, {steps_equal} of {steps_compared} Tamarin results with the same number of steps")
    if raw_rows:
        out.append(f"   tool outputs read for raw-verdict-lines.tsv: {len(raw_rows)} verdict lines, "
                   f"{len(raw_differing)} of them differ from the records")
    out.append(f"   time of the last records: ProVerif {seconds['pv']:.1f} s, Tamarin {seconds['tm']:.1f} s")

    names = lambda wanted: ", ".join(LABEL[m] for m in MEMBERS if status_of[m] == wanted)
    count = lambda wanted: sum(1 for m in MEMBERS if status_of[m] == wanted)
    if count("NOT CONFIRMED"):
        verdict = "NOT CONFIRMED for " + names("NOT CONFIRMED") + ": see the lines in capital letters above"
        status = 3
    elif count("CONFIRMED") == len(MEMBERS):
        verdict = ("CONFIRMED for all six members: on the standard system, both tools prove the unforgeability "
                   "property with the reveal alternative and find a trace against the property without it, "
                   "and every comparable outcome of a property of series V1 equals the outcome of series V1")
        status = 0
    else:
        parts = [f"confirmed for {count('CONFIRMED')} of {len(MEMBERS)} members"
                 + (f" ({names('CONFIRMED')})" if count("CONFIRMED") else "")]
        if count("INCOMPLETE"):
            parts.append("verdicts missing for " + names("INCOMPLETE"))
        if count("NOT RUN"):
            parts.append("not run: " + names("NOT RUN"))
        verdict = "INCOMPLETE: " + "; ".join(parts) + "; no contradiction among the verdicts at hand"
        status = 1
    out += ["", verdict]
    text = "\n".join(out) + "\n"
    print(text, end="")

    if not args.no_write:
        records = os.path.join(args.workdir, "records")
        os.makedirs(records, exist_ok=True)
        if run_dirs:
            done = subprocess.run([sys.executable, "-B", os.path.join(common, "xcheck.py"), *run_dirs,
                                   "--expected", expected_path, "--json", os.path.join(records, "xcheck.json")],
                                  capture_output=True, text=True)
            with open(os.path.join(records, "xcheck.txt"), "w", encoding="utf-8") as handle:
                handle.write(done.stdout)
        with open(os.path.join(records, "summary.txt"), "w", encoding="utf-8") as handle:
            handle.write(text)
        if raw_rows:
            header = ("set", "tool", "model", "property", "verdict", "source_path_in_work_directory",
                      "source_sha256", "result_line")
            with open(os.path.join(records, "raw-verdict-lines.tsv"), "w", encoding="utf-8") as handle:
                handle.write("\n".join("\t".join(row) for row in [header] + raw_rows) + "\n")
    sys.exit(status)


if __name__ == "__main__":
    main()
