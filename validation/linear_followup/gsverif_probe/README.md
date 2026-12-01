# Probe with GSVerif on the generated linear file of LMS(1,1)

The [follow-up on the linear encoding](../README.md) instruments the state channel with stamps and assumes one axiom, which only a hand proof justifies. GSVerif performs a related transformation of memory cells and has a published soundness proof for it. This probe asks whether GSVerif accepts a generated linear file. It lies outside the validation plan, and its records enter none of the counts of the paper.

## Result

GSVerif translates a small control. On the generated file of LMS(1,1) and on three variants of it, GSVerif stops with a diagnostic on a query and writes no output file. No input yields a transformed file, so the probe leaves two questions open, namely whether GSVerif recognizes the state channel as a cell and whether its transformation lets ProVerif prove the uniqueness property.

| Input | Change against the preceding input | ProVerif 2.05 alone | GSVerif |
| --- | --- | --- | --- |
| `control.pv` | A secrecy query on a private name | `true` | Writes an output file, on which ProVerif returns `true` again |
| `a_asis.pv` | The generated file `LMS_H1W1_PV_lin.pv` of series V1 | `false`, `cannot be proved`, `true`, `true` | Exit code 2. `Syntax error` in line 19, characters 24 to 26 |
| `b_noprecise.pv` | Without the three options `[precise]` | The same four answers | The same diagnostic |
| `c_notime.pv` | Uniqueness query on values, without temporal variables | `false`, `cannot be proved`, `true`, `true` | Exit code 2. `The left hand side of ==> should be a fact.` in line 15, characters 3 to 74 |
| `d_cell.pv` | Option `[cell]` on the state channel | Not run | The same diagnostic |

The four answers of ProVerif concern the queries `exec`, `LS4_pure`, `LS1` and `LS3_forge` in this order. The answer `cannot be proved` belongs to `LS4_pure`, the uniqueness property that the generated linear file leaves open and that the follow-up decides with its axiom.

**First diagnostic.** Line 19 of the generated file states the uniqueness query with temporal variables.

```
query I:bitstring, q:bitstring, a1:bitstring, a2:bitstring, i:time, j:time;
  event(Sign(I, q, a1))@i && event(Sign(I, q, a2))@j ==> i = j.
```

Characters 24 to 26 are the first annotation `@i`, which attaches a temporal variable to an event. The three options `[precise]` stand in the lines 30 and 39, behind this position, so the diagnostic says nothing about them, and their removal changes nothing.

**Second diagnostic.** The variant `c_notime.pv` replaces the query by `event(Sign(I, q, a1)) && event(Sign(I, q, a2)) ==> a1 = a2`, which is weaker, because it cannot tell two signatures of one value apart. GSVerif then reports no syntax error and rejects the query `exec` in line 15, whose premise is a conjunction of two events. The generated file has the same line 15, and GSVerif reports the syntax error of line 19 for it, so the check of the premise follows the syntax check.

```
query I:bitstring, q:bitstring, a:bitstring;
  event(Sign(I, q, a)) && event(Accept(I, q, a)) ==> event(RevealSeed(I)).
```

Both forms are common in the generated files. All 848 ProVerif files of the series V1 and V2 contain a query whose premise is a conjunction of events, and 828 of them use temporal variables. Every generated file therefore contains a form that this version of GSVerif rejected in the probe, and a use of GSVerif behind the generator needs a change of the queries first.

## What the probe does not show

The probe concerns one model set, one version of GSVerif and four inputs. It does not show how GSVerif treats a file whose queries it accepts. The generated step offers its cases in parallel after the input on the state channel, so several outputs on this channel follow one input in the text. Whether the cell conditions of GSVerif admit this shape remains untested. The probe makes no statement on Lemma 3 of the paper either.

## Tools

| Tool | Record |
| --- | --- |
| GSVerif | Commit `bb524bccc868bdce4bc9538110041112119795ea` of its sources, built on 30 November 2026 with exit code 0 ([`records/build.log`](records/build.log)). The binary has the SHA-256 hash `ea8113ae6e282bf232543a89a6cc9fcda38bbfccd0eceef4a3415500c54413a1` |
| OCaml | The log names the compilers `/usr/bin/ocamlc.opt` and `/usr/bin/ocamlopt.opt` and states no version of them. The file [`records/ocaml-version.txt`](records/ocaml-version.txt) holds the version of the OCaml toplevel on the search path, 4.14.1 |
| ProVerif | 2.05, with the SHA-256 hash of [`current-proverif.sha256`](../../V6-exporter/proverif-check/current-proverif.sha256) |

The records state the commit of the GSVerif sources and not the address from which the run obtained them. The author inspected the clone after the run. Its remote `origin` and the entry `clone: from` of its reflog name `https://gitlab.inria.fr/chevalvi/gsverif.git`, the repository that the site of GSVerif names for its code, and its `HEAD` is the recorded commit. This repository holds no record of that inspection. Each command had a limit of 600 s, and every command ended on its own with exit code 0 or 2 ([`records/stages.tsv`](records/stages.tsv)). The record of the run names no expected outcome. Its field `prediction` reads that the acceptance and the results after the transformation are open ([`records/provenance.json`](records/provenance.json)).

## Files

| File | Content |
| --- | --- |
| [`check_probe.py`](check_probe.py) | Checks the inputs, the stage table and the result lines against the logs and counts the two query forms in the generated files |
| `inputs/<case>.pv` | The five inputs. `a_asis.pv` is a copy of the generated file |
| `inputs/<case>.diff` | Difference of each variant against the preceding input |
| `logs/<case>/gs.log` | Output of GSVerif |
| `logs/<case>/pv_direct.log` | Output of ProVerif on the input, for the control and the first three inputs |
| `logs/control/out.pv`, `logs/control/pv_out.pv.log` | Output file of GSVerif for the control and the output of ProVerif on it |
| [`records/stages.tsv`](records/stages.tsv) | Exit code of each stage and the number of result lines or output files |
| [`records/result-lines.tsv`](records/result-lines.tsv) | The 14 result lines of ProVerif |
| [`records/provenance.json`](records/provenance.json) | Hashes of the generated file and of the two binaries, the limit and the statement before the run |
| `records/build.log`, `records/build.exit`, `records/gsverif.sha256`, `records/source-commit.txt` | Build of GSVerif |
| [`records/proverif-version.txt`](records/proverif-version.txt), [`records/ocaml-version.txt`](records/ocaml-version.txt) | Version outputs |

The build log names local paths, which a placeholder replaces, and its two headings appear in English translation. The table [`registry/normalized-files.tsv`](../../../registry/normalized-files.tsv) lists the hash of the original log.

## Inputs from the generated file

The following commands derive the three variants. `S` names the generated file.

```bash
S=validation/V1-families/sets/lms_h1w1/LMS_H1W1_PV_lin.pv
sed 's/ \[precise\]//g' $S > b_noprecise.pv
Q='  event(Sign(I, q, a1)) \&\& event(Sign(I, q, a2)) ==> a1 = a2.'
sed -e 's/ \[precise\]//g' -e '18s/, i:time, j:time;/;/' -e "19s/.*/$Q/" $S > c_notime.pv
sed 's/new st: channel;/new st: channel [cell];/' c_notime.pv > d_cell.pv
```

## Recomputation

The command starts no tool. It derives the three variants again, compares them with the inputs and compares the tables with the logs.

```bash
python3 -B validation/linear_followup/gsverif_probe/check_probe.py
```

A new run needs GSVerif and ProVerif. GSVerif takes the input file and the option `-o` with the name of the output file. The first two commands repeat the control, and the third repeats the second diagnostic and writes no file.

```bash
gsverif -o out.pv validation/linear_followup/gsverif_probe/inputs/control.pv
proverif out.pv
gsverif -o c_out.pv validation/linear_followup/gsverif_probe/inputs/c_notime.pv
```
