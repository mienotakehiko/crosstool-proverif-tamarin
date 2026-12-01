# Follow-up on the linear encoding of the series V1 and V2

This follow-up tests whether ProVerif decides the properties that the generated linear encoding `PV-R_lin` leaves open once the input files receive proof support. The generator gives Tamarin the attribute `[use_induction]` and gives ProVerif the option `[precise]` and neither a lemma nor an axiom nor an inductive query (rule M12 of the paper). In V1 and V2 together, ProVerif returns a verdict on the generated linear files for 845 properties and the answer "cannot be proved" for 218. The follow-up lies outside the validation plan, and its 3,201 records enter none of the counts of the series.

## Result

ProVerif 2.05 ran on three files for each of the 212 model sets, which are the twelve family members of V1 and the 200 random models of V2, with 1,067 properties in total. The limits are those of the first runs of the series, 600 s per file for V1 and 60 s per file for V2.

| Variant of the linear file | true | false | cannot be proved | time limit | equal to Tamarin on `T` |
| --- | ---: | ---: | ---: | ---: | --- |
| `lin`, the generated file (control) | 201 | 644 | 218 | 4 | 845 of 845 |
| `linind`, option `[induction]` on every query | 201 | 643 | 215 | 8 | 844 of 844 |
| `linax`, stamps, reception event and axiom | 422 | 645 | 0 | 0 | 1,067 of 1,067 |

The control repeats every archived verdict and every archived answer "cannot be proved". Its file of LMS(3,1) reaches the limit of 600 s, as it reached 3,600 s in V1.

The option `[induction]` decides none of the 218 open properties. Its only effect on the outcomes is that the file of LMS(2,2) reaches the limit, so that ProVerif answers none of its four queries. Three of them have the answer "cannot be proved" in the control, and the fourth, `exec`, has the verdict "false" there.

With stamps and the axiom, ProVerif decides all 1,067 properties. The 845 verdicts stay, the 218 open properties receive the verdict "true", and the four properties of LMS(3,1) receive three proofs and one trace. All 1,067 outcomes equal the Tamarin outcomes on the standard system `T` and the ProVerif outcomes on the unrolled encoding. The verification summary of all 212 outputs lists the axiom under "Associated axiom(s)".

The 218 open properties are 18 of V1 and 200 of V2. In V1 they are `LS1_unforge` and `forge` of four LM-OTS members, `LS4_pure` of four LMS members, `LS1` and `LS3_forge` of LMS(1,2) and LMS(2,2), and `NoReplay_pure` of OTP(2) and OTP(3). In V2 they are one uniqueness property per random model. All 218 hold on `T`.

| Member of V1 | `lin` | `linind` | `linax` |
| --- | ---: | ---: | ---: |
| LMS(2,2) | 263.70 s | limit of 600 s | 41.73 s |
| LMS(3,1) | limit of 600 s | limit of 600 s | 334.35 s |
| OTP(3) | 3.48 s | 7.36 s | 0.64 s |

Every other file of V1 and every file of V2 ends within one second. The sums of the file times are 872.9 s, 1,213.5 s and 381.8 s for the three variants.

## The three files of each model set

| Suffix | Content |
| --- | --- |
| `lin` | The archived file of the series, byte for byte. It is the control. |
| `linind` | The archived file with the option `[induction]` on every query. |
| `linax` | An instrumented file with stamps on the state channel, an event at the reception of a state value and one axiom. |

The instrumented file changes the thread in three places.

```
out(st, v)             becomes   new stamp_out: bitstring; out(st, (stamp_out, v))
in(st, x) [precise];   becomes   in(st, (stamp_in, x)) [precise];
                                 new stamp_use: bitstring; event StampUse(stamp_in, stamp_use);
declarations           gain      event StampUse(bitstring, bitstring).
                                 axiom s:bitstring, u1:bitstring, u2:bitstring;
                                   event(StampUse(s, u1)) && event(StampUse(s, u2)) ==> u1 = u2.
```

The axiom states that one stamp reaches at most one execution of the state input. ProVerif assumes an axiom and does not prove it, so its validity needs an argument on the process. The channel `st` is a private name of its thread and never leaves the thread. Every output on `st` carries a stamp that the process creates immediately before this one output, and no replication stands between the creation of a stamp and its output. The semantics of the applied pi calculus hands one output to at most one input. At most one execution of the input therefore receives a given stamp, and this execution creates exactly one name `stamp_use`. The stamps travel on the private channel only and guard no step, so the instrumented process emits the events of the archived process in the same order, apart from the new event `StampUse`.

## Premises of the axiom and their check

The paper states this argument as a lemma (Lemma 3 in its section on ProVerif) and proves it by hand on the operational semantics of ProVerif processes in Text S2 of its Supplementary Materials. The lemma says that every trace of the instrumented process contains at most one event `StampUse` for each stamp, and that the instrumented process and the generated process have the same traces apart from the events `StampUse`. The proof has four syntactic premises.

| Premise | Statement |
| --- | --- |
| P1 | One restriction binds the name `st`, and every other occurrence of `st` is the channel of an input or of an output |
| P2 | Every output on `st` has the form `new stamp_out: bitstring; out(st, (stamp_out, V))`, and `stamp_out` occurs nowhere else |
| P3 | The only input on `st` has the form `in(st, (stamp_in: bitstring, x: bitstring)) [precise]; new stamp_use: bitstring; event StampUse(stamp_in, stamp_use);`, and `stamp_in` and `stamp_use` occur nowhere else |
| P4 | The event `StampUse` occurs nowhere else in the process |

The script [`check_instrumentation.py`](check_instrumentation.py) checks P1 to P4 on all 212 instrumented files, which contain 1,098 outputs on a state channel. It checks three further points. Each file declares exactly one axiom, the expected one, and no lemma, no restriction and no secrecy assumption (P5). The removal of the instrumentation returns the generated file byte for byte (P6). The generated file equals the archived file of series V1 or V2 (P7).

```bash
python3 -B validation/linear_followup/check_instrumentation.py
```

The last line of the output reads `P1 to P7 hold on all 212 instrumented files.` On eight deliberately broken copies of one file, which leak the channel, forward a stamp, replicate an output, reuse a stamp, add an axiom, add a secrecy assumption, change a guard or add a second event, the script reports the violated premise.

The script checks the shape of the files and proves no semantic statement. The lemma is a hand proof about the published semantics. No proof assistant has checked it, and it does not cover the implementation of ProVerif. A [probe with GSVerif](gsverif_probe/README.md), whose own transformation has a published soundness proof, stops at the queries of the generated file of LMS(1,1) and writes no transformed file. ProVerif does not prove the statement of the axiom itself. The [probe](linearity_probe/README.md) of 30 November 2026 poses the statement as the only query of the 212 instrumented files, and ProVerif answers `cannot be proved` on every file, without and with the option `[induction]`. The instrumentation corresponds to the events that GSVerif (Cheval, Cortier and Turuani, CSF 2018) adds for communications on a private channel that the attacker never learns, where one event joins a stamp of the output and a stamp of the input. The follow-up does not run GSVerif.

## Expectations stated before the runs

The kit of the follow-up stated three expectations before any prover ran on its files.

1. The control repeats the 845 verdicts and the 218 answers "cannot be proved" of the archive, and the four cells of LMS(3,1) reach the limit of 600 s.
2. The option `[induction]` changes no outcome.
3. With stamps and the axiom, the 845 verdicts stay, and the 218 open properties receive the verdict "true".

The first and the third expectation hold. The second holds for 1,063 properties and fails for the four properties of LMS(2,2), whose file reaches the time limit under the option.

## Files

| File | Content |
| --- | --- |
| [`make_variants.py`](make_variants.py) | Derives the two variants of each of the 212 archived files `*_PV_lin.pv` |
| [`run_linear.sh`](run_linear.sh) | Derives the files, lets ProVerif parse four samples, runs ProVerif on 636 files and writes the summary |
| [`summarize_linear.py`](summarize_linear.py) | Compares the records with the archived records of ProVerif and Tamarin |
| [`check_instrumentation.py`](check_instrumentation.py) | Checks the syntactic premises of the axiom on the 212 instrumented files |
| [`run_with_host_placeholder.py`](run_with_host_placeholder.py) | Starts the archived runner with a placeholder for the host name |
| [`variants.sha256`](variants.sha256), [`variants.tsv`](variants.tsv) | Hashes of the 636 files, and the numbers of queries and state outputs per set |
| `sets/<set>/` | The three files of the set and, under `results/`, `pv_results.jsonl` and `environment.json` of the runner. The follow-up starts no Tamarin run, so the sets hold no Tamarin records |
| [`records/summary.txt`](records/summary.txt) | Outcomes per variant, transitions from the archived outcomes and the three checks |
| [`records/cells.tsv`](records/cells.tsv) | One row per property with the archived outcomes of ProVerif and Tamarin and the three new outcomes |
| [`records/raw-verdict-lines.tsv`](records/raw-verdict-lines.tsv) | Result line and SHA-256 hash of the complete ProVerif output of every query, and whether the output lists the axiom |
| [`records/run-info.txt`](records/run-info.txt) | Start and end time, the commit of the repository and the hash of `variants.sha256` |
| `samples/` | The complete ProVerif outputs of the three files of LMS(1,2) |
| [`linearity_probe/`](linearity_probe/) | Probe of 30 November 2026, which poses the statement of the axiom as a query ([notes](linearity_probe/README.md)) |
| [`gsverif_probe/`](gsverif_probe/) | Probe of 30 November 2026 with GSVerif on the generated linear file of LMS(1,1) ([notes](gsverif_probe/README.md)) |

The raw outputs of the other 633 files stay outside the repository. If a file has several records, the last one counts.

## Recomputation and rerun

The summary recomputes from the records without a prover.

```bash
python3 -B validation/linear_followup/summarize_linear.py . validation/linear_followup --no-write
```

The output equals `records/summary.txt`. The script `make_variants.py` regenerates the 636 files from the archived linear files, and `scripts/verify_evidence.py` checks the files of this directory against `variants.sha256`.

```bash
bash validation/linear_followup/run_linear.sh WORKDIR
```

`WORKDIR` lies outside the repository and receives the derived files, the raw outputs and the records of a new run. The variable `PROVERIF` names the binary. The script needs ProVerif 2.05 and no Tamarin.

## Provenance

The runs took place on 28 November 2026 between 01:48 and 02:28 UTC under Windows Subsystem for Linux 2, with ProVerif 2.05 and the runner `validation/common/run_set_monotonic.py`, on commit `69cd2b32f09c53014cd4b4f3d5eac776ceed62f2` of this repository without a modified tracked file. They used a kit outside the repository (`linear_followup_kit.zip`, SHA-256 `d362bcdf0a746633baadfa071c727e51df17e389cb39c9be2cd6e0d6a4f8a84e`). The script `check_instrumentation.py` was written after the runs and reads the files alone. The other scripts of this directory differ from the kit in four points. The comment at the head of `make_variants.py` states the argument for the axiom more precisely than the kit, and the code of this script is unchanged. The kit took the repository as an argument and had to lie outside it, it kept the records of a set under `results/<set>/` and not under `sets/<set>/results/`, and its summary script had no option `--no-write` and wrote no table of result lines. The table `records/raw-verdict-lines.tsv` therefore stems from a later pass of `summarize_linear.py` over the raw outputs of the runs, and its paths follow the layout of this directory. The files `summary.txt`, `cells.tsv` and `run-info.txt` and the records under `sets/` keep the bytes of the runs.
