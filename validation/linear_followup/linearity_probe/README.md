# Probe of the linearity statement as a ProVerif query

The [linear follow-up](../README.md) adds stamps and an event `StampUse` to the linear ProVerif encoding and assumes one axiom, which states that two events `StampUse` with the same stamp carry the same name. ProVerif assumes an axiom and does not prove it. The paper proves the axiom by hand on the process semantics (Lemma 3).

This probe asks whether ProVerif proves the statement itself. It runs ProVerif 2.05 on three files for each of the 212 model sets of the series V1 and V2, each with the linearity statement as its only query. The probe lies outside the validation plan, and its 636 records enter no count of the planned series.

```
query s:bitstring, u1:bitstring, u2:bitstring;
  event(StampUse(s, u1)) && event(StampUse(s, u2)) ==> u1 = u2.
```

| Suffix | File | Purpose |
| --- | --- | --- |
| `linq` | The instrumented linear encoding without the axiom | Does ProVerif prove the statement? |
| `linqind` | The same file with the option `[induction]` on the query | Does the inductive option help? |
| `repq` | The replicated encoding with the same instrumentation, where one stamp serves a replicated output | Control. The statement is false here |

## Result

ProVerif proves the statement on no linear file. Every file has an outcome, every call of ProVerif ends with exit code 0, and no file reaches its time limit.

| Variant | Series | true | false | cannot be proved |
| --- | --- | ---: | ---: | ---: |
| `linq` | V1 | 0 | 0 | 12 |
| `linq` | V2 | 0 | 0 | 200 |
| `linqind` | V1 | 0 | 0 | 12 |
| `linqind` | V2 | 0 | 0 | 200 |
| `repq` | V1 | 0 | 12 | 0 |
| `repq` | V2 | 0 | 200 | 0 |

On all 424 linear files, ProVerif answers `cannot be proved` and prints `Could not find a trace corresponding to this derivation.` On all 212 control files, it answers `false` and prints `A trace has been found.`

The raw outputs show why ProVerif stops. For the 212 files of each linear variant, ProVerif displays 773 derivations of the two events, two to four per file. In every one of them, two copies of the replicated state input receive the same stamped message and emit two events `StampUse` with the same stamp and different names. The Horn clauses turn an output on the private channel into a fact that any number of inputs may use, so the derivation exists, and no execution of the process realizes it, so ProVerif reconstructs no trace. This is the abstraction that leaves the 218 properties of the generated linear files open, now for the stamps.

The control shows that the query has content. In the replicated encoding, the process creates one stamp and replicates the output that sends it, so two executions of the state input do receive the same stamp, and ProVerif finds this trace on every file.

The statement is therefore false on the replicated encoding, and ProVerif does not derive it on the linear encoding. The axiom of the linear follow-up rests on the hand proof of the paper and on the syntactic premises that [`check_instrumentation.py`](../check_instrumentation.py) checks. The probe does not prove the axiom.

## Expectations stated before the runs

The kit of the probe stated three expectations before any prover ran on its files. All three hold on every file.

1. `linq`. ProVerif answers `cannot be proved` on all 212 files.
2. `linqind`. ProVerif answers `cannot be proved` on all 212 files. The missing fact is the single reception of one output and no inductive invariant.
3. `repq`. ProVerif answers `false` on all 212 files and reports a trace.

The kit also stated what a deviation would have meant. An answer `true` for a linear file would have allowed the axiom to become a lemma that ProVerif proves. An answer `false` for a linear file would have contradicted the hand proof.

## Limits

The probe covers ProVerif 2.05, the plain query and the query with the option `[induction]`. It tests no other formulation of the statement, for example an injective correspondence between a reception and an output, and it does not run GSVerif. The control instruments the replicated encoding for this probe only, and no other record of the package uses these control files.

## Files

| File | Content |
| --- | --- |
| [`make_probe.py`](make_probe.py) | Derives the 636 probe files from the archived linear and replicated encodings |
| [`run_probe.sh`](run_probe.sh) | Derives the files, lets ProVerif parse five samples, runs ProVerif on 636 files and writes the summary |
| [`summarize_probe.py`](summarize_probe.py) | Counts the outcomes per variant, compares them with the three expectations and counts the displayed derivations |
| [`probe.sha256`](probe.sha256), [`probe.tsv`](probe.tsv) | Hashes of the 636 probe files, and one row per model set with the number of state outputs |
| `sets/<set>/` | The three probe files of the set and, under `results/`, `pv_results.jsonl` and `environment.json` of the runner |
| [`records/summary.txt`](records/summary.txt) | Outcomes per variant and series, the three expectations, the time and the displayed derivations |
| [`records/cells.tsv`](records/cells.tsv) | Outcome and seconds of the three files of every model set |
| [`records/raw-verdict-lines.tsv`](records/raw-verdict-lines.tsv) | Result line, SHA-256 hash, trace flag and derivation counts of the complete output of every file |
| [`records/run-info.txt`](records/run-info.txt) | Start and end time, the commit of the repository, the hash of the hash list and the version line of ProVerif |
| [`samples/`](samples/) | The three complete outputs of ProVerif for LMS(1,2) |

The linear probe files have the processes of the files `*_PV_linax.pv` of the linear follow-up, and `make_probe.py` verifies this equality. The control instruments the archived file `*_PV_rep.pv` in the same way, with one difference.

```
!out(st, v)   becomes   new stamp_out: bitstring; !out(st, (stamp_out, v))
```

The other 633 raw outputs stay outside the repository. The table `raw-verdict-lines.tsv` holds their hashes and the counts that the summary reports.

## Run of 30 November 2026

The recorded run took 28 seconds for the 636 files. It used a clone of this repository at commit `0548ff5`, without a modified tracked file. The files that the probe reads, namely the model sets of the series V1 and V2, the files of the linear follow-up and the runner, are the same at the later commits, and `make_probe.py` derives the same 636 files from them. The first four sections of `records/summary.txt` equal the summary that the kit wrote at the end of this run. Section 5 stems from a later reading of the returned raw outputs with the script of this directory.

## Recomputation and rerun

The summary recomputes from the records without a prover.

```bash
python3 -B validation/linear_followup/linearity_probe/summarize_probe.py validation/linear_followup/linearity_probe --no-write
```

The output equals `records/summary.txt`. A rerun needs ProVerif 2.05 and no Tamarin.

```bash
bash validation/linear_followup/linearity_probe/run_probe.sh WORKDIR
```

`WORKDIR` lies outside the repository and receives the probe files, the raw outputs and the records of the new run. The limits are those of the series, 600 s per file for V1 and 60 s per file for V2. The variable `PROVERIF` names the binary. The runner `validation/common/run_set_monotonic.py` uses a monotonic clock, starts ProVerif with relative paths and writes `host-redacted` in place of the host name.
