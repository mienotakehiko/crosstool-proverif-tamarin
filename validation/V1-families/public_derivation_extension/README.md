# Extension of the public-derivation follow-up of series V1

This follow-up repeats the [public-derivation follow-up](../public_derivation_followup/README.md) of series V1 on six further signers. The first follow-up declared the derivation function `prf` public in LM-OTS(2,1) and LMS(1,2) and showed with both provers that unforgeability then needs its reveal alternative. With the six members of this directory, eight of the ten signer members of series V1 have a run with an effective leak. The two largest LMS members, LMS(2,2) and LMS(3,1), stay outside, because series V1 reached its resource limits on them already with the private function. The follow-up lies outside the validation plan, and its 264 records enter none of the counts of series V1.

## Question

The LM-OTS and LMS families of series V1 derive the starting values of their chains with the function `prf`, which their inputs declare private. An attacker who holds the seed cannot apply a private function, so a revealed seed yields no chain value there. The follow-up declares `prf` public, changes nothing else in the model part and asks two questions for each member.

1. Do the properties of series V1 keep their outcomes on all eight models?
2. Does unforgeability hold with the reveal alternative and fail without it?

## Result

All six members answer both questions with yes, and the summary ends with `CONFIRMED` for each of them.

| Member | Set | Records with a verdict | Properties agreed on `T` | Outcomes of V1 kept | Tamarin time |
| --- | --- | ---: | ---: | ---: | ---: |
| LM-OTS(1,1) | `lmots_w1m1_pub` | 40 of 40 | 5 of 5 | 24 of 24 | 7 s |
| LMS(1,1) | `lms_h1w1_pub` | 51 of 52 | 6 of 7 | 35 of 35 | 120 s |
| LM-OTS(3,1) | `lmots_w3m1_pub` | 38 of 40 | 5 of 5 | 22 of 22 | 56 s |
| LM-OTS(4,1) | `lmots_w4m1_pub` | 38 of 40 | 5 of 5 | 22 of 22 | 265 s |
| LMS(2,1) | `lms_h2w1_pub` | 51 of 52 | 6 of 7 | 35 of 35 | 12,311 s |
| LM-OTS(2,2) | `lmots_w2m2_pub` | 38 of 40 | 5 of 5 | 22 of 22 | 2,412 s |
| Total | | 256 of 264 | 32 of 34 | 160 of 160 | 15,171 s |

The seventh property of each LMS member, `LS4`, has no ProVerif query. The last column sums the recorded seconds of the last record of every Tamarin lemma. ProVerif needs 14.0 s for all 24 files.

| Property on the standard system | ProVerif on `PV_U` | Tamarin on `T_base` | Outcome |
| --- | --- | --- | --- |
| `LS1_unforge` and `LS1`, with the reveal alternative | `true` | `verified` | No trace against the property |
| `forge` and `LS3_forge`, with the reveal alternative | `true` | `falsified` | No such trace |
| `LS1_unforge_noreveal` and `LS1_noreveal` | `false` | `falsified` | A trace against the property |
| `forge_noreveal` and `LS3_forge_noreveal` | `false` | `verified` | Such a trace exists |

The table holds for all six members. The two new properties of each member have a trace in all 96 cells of model and property.

The eight records without a verdict are the answer `cannot be proved` of ProVerif on the generated linear encoding. They concern `LS4_pure` of the two LMS members and `LS1_unforge` and `forge` of LM-OTS(3,1), LM-OTS(4,1) and LM-OTS(2,2). The predictions admit this answer, and series V1 shows it in the same eight cells. No outcome contradicts its prediction, and the cross-check finds no excluded pair.

Of the 88 Tamarin results of the properties of V1, 58 keep their number of steps. The other 30 are proofs of unforgeability and of its reachability form on models on which the property holds. They grow because the attacker gains the function `prf`, for example from 729 to 985 steps for LM-OTS(4,1) on the standard system and from 152 to 1,599 steps for LMS(2,1) on the clone variant `T_cl1`.

Together with the first follow-up, 356 records exist for eight members. Of these, 343 carry a verdict, and the 13 others are the answer `cannot be proved` of ProVerif on the linear encoding. The new properties have a trace in all 128 cells, and the properties of V1 keep their outcome in all 215 comparable cells.

With a public derivation function, the unforgeability of these eight signers therefore needs its reveal alternative. LMS(2,2), LMS(3,1) and the hand-written theories have no run with a public derivation function. The 200 random models have one in the [follow-up of series V2](../../V2-random/public_derivation_followup/README.md) of 30 November 2026.

## Inputs and predictions

The script [`make_public_inputs.py`](make_public_inputs.py) derives one input per member from the input of the archived set of series V1. It removes the attribute `private` from the declaration of `prf`, keeps every other line and appends two properties, which it derives from two properties of the member by removing the reveal event.

| Family | New property | Statement | Predicted outcome on the eight models |
| --- | --- | --- | --- |
| LM-OTS | `LS1_unforge_noreveal` | An acceptance follows a signing event | A trace against the property |
| LM-OTS | `forge_noreveal` | An acceptance without a signing event | Such a trace exists |
| LMS | `LS1_noreveal` | An acceptance follows a signing event | A trace against the property |
| LMS | `LS3_forge_noreveal` | An acceptance without a signing event | Such a trace exists |

As a test of the derivation, the script first derives the two inputs of the first follow-up in the same way and requires that they equal the archived inputs byte for byte and that their predictions equal the archived table.

The table [`inputs/expected_public.tsv`](inputs/expected_public.tsv) states the predictions per model in the notation of series V1. The properties of V1 keep the predictions of V1, because every use of a revealed seed comes with the reveal event, which these properties name. The new properties have a trace on every model. The leak outputs the seed, the attacker applies the public function to it and forges a signature without a signing step, so the trace involves no state reuse. Like the predictions of V1, the table admits a missing outcome of ProVerif on the linear encoding.

The atomic scheduler gives the same prediction without a prover. The file [`inputs/scheduler_prediction.txt`](inputs/scheduler_prediction.txt) holds the output of `scheduler/lemma2/predict_reveal.py` for the six inputs of V1 and the six inputs of this follow-up. With the private function, the enumeration finds no acceptance without its signing event. With the public function, it finds an acceptance that follows a reveal and no signing event.

The directory [`sets/`](sets/) holds the six model sets that generator 0.1.3 writes for these inputs. No side-condition report contains a failed check. The script [`check_model_part.py`](check_model_part.py) compares the 48 model files with the files of series V1. Outside the first line, each file differs from its counterpart by the declaration of `prf` and by two further queries or lemmas, and every query or lemma of V1 occurs unchanged. A difference between a verdict of this follow-up and a verdict of V1 on a property of V1 can therefore only stem from the declaration.

## Files

| File | Content |
| --- | --- |
| [`make_public_inputs.py`](make_public_inputs.py) | Derives the six inputs and the predictions |
| `inputs/*.toml`, [`inputs/expected_public.tsv`](inputs/expected_public.tsv) | The six inputs and the predicted outcomes of the 264 records |
| [`inputs/scheduler_prediction.txt`](inputs/scheduler_prediction.txt) | Prediction of the atomic scheduler |
| [`inputs/inputs.sha256`](inputs/inputs.sha256), [`models.sha256`](models.sha256) | Hashes of the inputs and of the files of the six model sets |
| [`check_model_part.py`](check_model_part.py) | Compares the model sets with the sets of series V1 |
| [`run_public_extension.sh`](run_public_extension.sh) | Regenerates the sets, runs both provers and writes the summary |
| [`summarize_public_extension.py`](summarize_public_extension.py) | Cross-check against the inclusion chain, the predictions and the records of series V1 |
| [`run_with_host_placeholder.py`](run_with_host_placeholder.py) | Starts the archived runner with a placeholder for the host name |
| `sets/<set>/` | The model files of the set and, under `results/`, `pv_results.jsonl`, `tam_results.jsonl` and `environment.json` of the runner |
| [`records/summary.txt`](records/summary.txt) | Outcome of every property on every model, the comparison with series V1 and the conclusion per member |
| [`records/xcheck.txt`](records/xcheck.txt), [`records/xcheck.json`](records/xcheck.json) | Cross-check of the verdicts against the inclusion chain and the predictions |
| [`records/raw-verdict-lines.tsv`](records/raw-verdict-lines.tsv) | Verdict line and SHA-256 hash of the complete tool output of every job |
| [`records/run-info.txt`](records/run-info.txt) | Start and end time of each call, the members, the commit of the repository and the hashes of the two hash lists |

The raw outputs stay outside the repository. If a job has several records, the last one counts.

## Recomputation and rerun

The summary recomputes from the records without a prover.

```bash
python3 -B validation/V1-families/public_derivation_extension/summarize_public_extension.py . validation/V1-families/public_derivation_extension --no-write
```

The output equals `records/summary.txt` apart from the line on the tool outputs, which the script prints only if the raw outputs are present.

```bash
bash validation/V1-families/public_derivation_extension/run_public_extension.sh WORKDIR --no-retry
bash validation/V1-families/public_derivation_extension/run_public_extension.sh WORKDIR
```

`WORKDIR` lies outside the repository and receives the model sets, the raw outputs and the records of a new run. The script checks the hashes, regenerates the six model sets with generator 0.1.3 and compares them with the archived sets and with the sets of series V1. The first call uses the first limits of series V1, which are 600 s per ProVerif file, 300 s per Tamarin lemma and a heap of 16g. The second call skips every job with a verdict and repeats the others under the second limits of 3,600 s and 7,200 s. One call without `--no-retry` does both passes in a row.

The variables `PROVERIF` and `TAMARIN` name the binaries. The variable `MEMBERS` selects members, for example `MEMBERS="lmots_w1m1 lms_h1w1"`, and defaults to all six. Every call resumes where the last call stopped. The runs use the runner `validation/common/run_set_monotonic.py` with its monotonic clock, start the provers with relative paths and write `host-redacted` in place of the host name.

## Reading of the summary

For each member, the summary states one of four lines. `CONFIRMED` means that both tools decide unforgeability and its reachability form on the standard system, with and without the reveal alternative and with the predicted outcomes, that no verdict contradicts a prediction or the inclusion chain, and that every comparable outcome of a property of V1 equals the outcome of V1. `INCOMPLETE` names the verdicts that this conclusion still needs. `NOT CONFIRMED` names a contradiction, which is then a discrepancy to diagnose. `NOT RUN` marks a member without records. The last line states the same for the six members together.

The comparison with V1 counts the cells in which both runs hold an outcome. Proof sizes may differ from V1, because the attacker gains the function `prf`, and the summary reports how many Tamarin results keep their number of steps.

## Provenance

The runs took place on 28 November 2026 under Windows Subsystem for Linux 2 with ProVerif 2.05, Tamarin 1.12.0 and Maude 3.5.1, on commit `69cd2b32f09c53014cd4b4f3d5eac776ceed62f2` of this repository without a modified tracked file. The version record of the Tamarin binary equals the record of the validation series and names no revision, whereas the first runs of the two earlier follow-ups used another build of release 1.12.0. The first call ran from 03:13 to 04:45 UTC under the first limits and left ten Tamarin lemmas at the limit of 300 s. The second call ran from 11:11 to 14:39 UTC and decided all ten under the limit of 7,200 s. The file `environment.json` of each set states the limits of the last call, and every record states its own limit.

| Member and theory | Lemmas of the second call | Seconds |
| --- | --- | --- |
| LMS(2,1), `T_cl1` | `exec`, `LS1_noreveal`, `LS3_forge_noreveal` | 573.98, 2,425.83, 2,517.98 |
| LMS(2,1), `T_rb1` | `exec`, `LS1_noreveal`, `LS3_forge_noreveal` | 1,155.32, 2,224.73, 2,197.25 |
| LM-OTS(2,2), `T_cl1` | `LS1_unforge`, `forge`, `LS1_unforge_noreveal`, `forge_noreveal` | 330.16, 330.71, 372.29, 377.99 |

The result files of the six sets therefore hold 274 lines for 264 jobs, and the ten superseded lines record the time limit.

The runs used a kit outside the repository (`public_derivation_extension_kit.zip`, SHA-256 `bb8ffe07f85eea78070ecb351f1675ef7ac799beceab1793042c7c6695fe736e`). The scripts of this directory differ from the kit in two points. The kit took the repository as an argument and had to lie outside it, and its summary script always printed the line on the tool outputs. The files under `records/` and `sets/` keep the bytes of the runs.

The kit fixed the predictions of `inputs/expected_public.tsv` before any prover ran on its files. The list `inputs/inputs.sha256` covers this table, and `records/run-info.txt` records the hash of the list at the start of each call.
