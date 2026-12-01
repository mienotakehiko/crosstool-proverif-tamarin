# Second run of the public-derivation follow-up of series V1 with the Tamarin binary of the validation series

The [public-derivation follow-up](../README.md) of LM-OTS(2,1) and LMS(1,2) ran first with a Tamarin binary that differs from the binary of series V1. Both binaries report release 1.12.0. The version record of the binary of the first run names commit `82780bbaf3328a45f624ddb41e51bf75425f851c` of the release tag and a build tree with uncommitted changes, and the version record of the binary of series V1 names no revision.

This directory holds a second, complete run of the follow-up with the binary of the validation series. The second run returns the answers of the first run in every record and changes no number of the follow-up.

## Result

The script [`compare_runs.py`](../../../common/compare_runs.py) compares the two runs record by record and ends with `AGREEMENT`. Its output is [`records/comparison.txt`](records/comparison.txt).

| Item | First run | Second run | Agreement |
| --- | --- | --- | --- |
| Version record of Tamarin 1.12.0 | Revision `82780bb` with uncommitted changes, compiled on 2026-03-07 | No revision, compiled on 2026-03-08, as in series V1 | Differs by design |
| Generated files | 22 | 22 | 22 byte-identical |
| ProVerif records | 44 | 44 | 44 with the same answer |
| Tamarin records | 48 | 48 | 48 with the same result, quantifier, number of steps and result line |
| Records with a verdict | 87 | 87 | The same 87 |
| Tamarin lemmas that need the second limit | 3 | 2 | Same result and same number of steps in all three |
| Sum of the Tamarin lemma seconds | 3,182.4 | 2,364.5 | Measured values |
| Sum of the ProVerif file seconds | 1.9 | 1.2 | Measured values |
| Duration of the run | 68 min 6 s | 49 min 55 s | Measured values |

Every record carries the same model hash and the same exit code in both runs. The summary of the second run, [`records/summary.txt`](records/summary.txt), equals the summary of the first run in every line except the line with the date of the run.

## One lemma at the first limit

The two passes of the run script allow 300 s and then 7,200 s per Tamarin lemma. Three lemmas of LMS(1,2) reach the first limit in the first run, and two of them reach it again in the second run. The third lemma ends below the first limit in the second run.

| Lemma | First run | Second run |
| --- | --- | --- |
| `LS1_noreveal` on `LMS_H1W2_PUB_T_cl1` | Limit of 300 s, then `falsified`, 10 steps, 541.13 s | Limit of 300 s, then `falsified`, 10 steps, 405.43 s |
| `LS3_forge_noreveal` on `LMS_H1W2_PUB_T_cl1` | Limit of 300 s, then `verified`, 10 steps, 555.29 s | Limit of 300 s, then `verified`, 10 steps, 413.60 s |
| `LS3_forge_noreveal` on `LMS_H1W2_PUB_T_rb1` | Limit of 300 s, then `verified`, 10 steps, 325.55 s | `verified`, 10 steps, 244.37 s |

The final records of all three lemmas agree in the result and in the number of steps. A job whose search time lies near a limit can therefore end on either side of this limit, and only its final record counts in both runs.

## Comparison with series V1 on one binary

The environment record of each set of the second run carries the Tamarin version record of the member of series V1 from which the set derives, and the ProVerif version record is the same in series V1 and in both runs. The comparison of the follow-up with series V1 therefore no longer crosses two binaries.

## Start of the run

The run of 30 November 2026 lasted from 08:08:14 to 08:58:09 UTC. It used the run script of the parent directory without a change. This script writes its records into the clone that runs it, so the run took place in a scratch clone of this repository at commit `c33bc41` without a modified tracked file, and this directory holds the files that the scratch clone received. The file [`records/run-info.txt`](records/run-info.txt) states the commit and the hashes of the two hash lists, which equal the values of the first run.

A launcher outside this repository prepared the scratch clone, selected the three binaries by their SHA-256 hashes and stated its expectation before the run. The file [`records/predictions.txt`](records/predictions.txt) holds this expectation, and [`records/run-settings.json`](records/run-settings.json) holds the commit of the clone and the three hashes. The launcher names local paths and stays outside the repository. The ProVerif hash equals the hash in [`current-proverif.sha256`](../../../V6-exporter/proverif-check/current-proverif.sha256).

The identification of the binary does not rest on the launcher. The runner writes the version output of both provers into `results/environment.json` of every set, and `compare_runs.py` compares these records with the records of series V1.

## Files

| File | Content |
| --- | --- |
| `sets/<set>/` | The eleven files of the set as the second run left them and, under `results/`, `pv_results.jsonl`, `tam_results.jsonl` and `environment.json` of the runner |
| [`records/comparison.txt`](records/comparison.txt) | Output of `compare_runs.py` |
| [`records/summary.txt`](records/summary.txt) | Summary of the second run, in the format of the first run |
| [`records/xcheck.txt`](records/xcheck.txt), [`records/xcheck.json`](records/xcheck.json) | Cross-check of the verdicts of the second run against the inclusion chain and the predictions |
| [`records/raw-verdict-lines.tsv`](records/raw-verdict-lines.tsv) | Verdict line and SHA-256 hash of the complete tool output of every job of the second run |
| [`records/run-info.txt`](records/run-info.txt) | Start and end time, the commit of the scratch clone and the hashes of the two hash lists |
| [`records/predictions.txt`](records/predictions.txt), [`records/run-settings.json`](records/run-settings.json) | Expectation and settings that the launcher wrote before the run |

The raw outputs of the second run stay outside the repository. The inputs, the predictions and the scripts of the follow-up lie in the [parent directory](../README.md).

## Recomputation

The command starts no prover and prints `records/comparison.txt`.

```bash
python3 -B validation/common/compare_runs.py validation/V1-families/public_derivation_followup --no-write
```

## Limits

The agreement covers the 48 Tamarin lemmas of these two model sets under the limits of series V1. It supports no statement on the two binaries for other inputs.
