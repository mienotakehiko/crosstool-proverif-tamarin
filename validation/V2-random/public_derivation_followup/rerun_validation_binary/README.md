# Second run of the public-derivation follow-up with the Tamarin binary of the validation series

The [public-derivation follow-up](../README.md) of the random models ran first with a Tamarin binary that differs from the binary of series V2. Both binaries report release 1.12.0. The version record of the binary of the first run names commit `82780bbaf3328a45f624ddb41e51bf75425f851c` of the release tag and a build tree with uncommitted changes, and the version record of the binary of series V2 names no revision. The comparison of the first run with series V2 therefore crossed two binaries of one release.

This directory holds a second, complete run of the follow-up with the binary of the validation series. The second run returns the answers of the first run in every record and changes no number of the follow-up.

## Result

The script [`compare_runs.py`](compare_runs.py) compares the two runs record by record and ends with `AGREEMENT`. Its output is [`records/comparison.txt`](records/comparison.txt).

| Item | First run | Second run | Agreement |
| --- | --- | --- | --- |
| Version record of Tamarin 1.12.0 | Revision `82780bb` with uncommitted changes, compiled on 2026-03-07 | No revision, compiled on 2026-03-08, as in series V2 | Differs by design |
| Generated files | 2,000 | 2,000 | 2,000 byte-identical |
| ProVerif records | 5,384 | 5,384 | 5,384 with the same answer |
| Tamarin records | 5,384 | 5,384 | 5,384 with the same result, quantifier and number of steps |
| Records with a verdict | 10,568 | 10,568 | The same 10,568 |
| Sum of the Tamarin lemma seconds | 4,036.0 | 3,811.3 | Measured values |
| Sum of the ProVerif file seconds | 15.1 | 14.8 | Measured values |
| Duration of the run | 62 min 29 s | 61 min 52 s | Measured values |

Every record carries the same model hash, the same limits and the same exit code in both runs, and no job has several records. The records of the two runs differ in the measured seconds and in the memory fields of the Tamarin records and in no other field. The summary of the second run, [`records/summary.txt`](records/summary.txt), equals the summary of the first run in every line except the line with the two sums of seconds.

## Comparison with series V2 on one binary

The environment record of each of the 200 sets of the second run carries the Tamarin version record of the same set of series V2, and the ProVerif version record is the same in series V2 and in both runs. The comparison of the follow-up with series V2 therefore no longer depends on the binary.

1. All 7,986 cells of model and property that carry a verdict in series V2 and in the follow-up carry the same verdict. No cell differs, and 200 cells have no verdict in either run.
2. Of the 4,090 Tamarin results of the properties of V2, 3,326 keep their number of steps. The other 764 show the same larger number in both runs of the follow-up. Their growth by two to four steps therefore stems from the public function and not from the binary.
3. Six cells have a verdict only in the follow-up. They are the lemma `uniqA` on the clone variant `T_cl1` of six models.

| Model of the follow-up | Series V2 | First run | Second run |
| --- | --- | --- | --- |
| `R045_PUB_T_cl1` | Limit of 60 s | `falsified`, 10 steps, 42.41 s | `falsified`, 10 steps, 41.82 s |
| `R079_PUB_T_cl1` | Limit of 60 s | `falsified`, 10 steps, 44.39 s | `falsified`, 10 steps, 40.40 s |
| `R099_PUB_T_cl1` | Limit of 60 s | `falsified`, 10 steps, 44.35 s | `falsified`, 10 steps, 39.74 s |
| `R106_PUB_T_cl1` | Limit of 60 s | `falsified`, 10 steps, 43.09 s | `falsified`, 10 steps, 44.49 s |
| `R165_PUB_T_cl1` | Limit of 60 s | `falsified`, 10 steps, 45.34 s | `falsified`, 10 steps, 40.06 s |
| `R186_PUB_T_cl1` | Limit of 60 s | `falsified`, 10 steps, 46.24 s | `falsified`, 10 steps, 41.33 s |

The six models differ from their counterparts of series V2 in the declaration of `prf`, so these results repeat no job of V2. The binary of series V2 falsifies all six lemmas of the follow-up within the limit of 60 s.

## Start of the run

The run of 30 November 2026 lasted from 05:00:53 to 06:02:45 UTC. It used the kit of the first run without a change, on a clone of this repository at commit `0548ff5` without a modified tracked file. The file [`records/run-info.txt`](records/run-info.txt) states the commit and the hashes of the two hash lists, which equal the values of the first run.

A launcher outside this repository prepared the run. It selected the Tamarin binary by its version record, compared the hash of the kit archive, unpacked a fresh copy of the kit and started the run script of the kit with the variables `PROVERIF` and `TAMARIN` and with the directory of Maude first on the `PATH`. It wrote [`records/run-settings.json`](records/run-settings.json) with the SHA-256 hashes of the runner, the kit archive and the binaries of Tamarin, Maude and ProVerif. The launcher names local paths and stays outside the repository. The ProVerif hash equals the hash in [`current-proverif.sha256`](../../../V6-exporter/proverif-check/current-proverif.sha256).

The identification of the binary does not rest on the launcher. The runner writes the version output of both provers into `results/environment.json` of every set, and `compare_runs.py` compares these records with the records of series V2.

## Files

| File | Content |
| --- | --- |
| [`compare_runs.py`](compare_runs.py) | Compares the generated files, the records and the environment records of the two runs and of series V2 |
| `sets/<set>_pub/` | The ten generated files of the set as the second run wrote them and, under `results/`, `pv_results.jsonl`, `tam_results.jsonl` and `environment.json` of the runner |
| [`records/comparison.txt`](records/comparison.txt) | Output of `compare_runs.py` |
| [`records/summary.txt`](records/summary.txt), [`records/cells.tsv`](records/cells.tsv) | Summary and cells of the second run, in the format of the first run |
| [`records/xcheck.txt`](records/xcheck.txt), [`records/xcheck.json`](records/xcheck.json) | Cross-check of the verdicts of the second run against the inclusion chain and the predictions |
| [`records/raw-verdict-lines.tsv`](records/raw-verdict-lines.tsv) | Verdict line and SHA-256 hash of the complete tool output of every job of the second run |
| [`records/run-info.txt`](records/run-info.txt) | Start and end time, the commit of the repository and the hashes of the two hash lists |
| [`records/run-settings.json`](records/run-settings.json) | Hashes of the runner, the kit archive and the three binaries, written by the launcher |

The raw outputs of the second run stay outside the repository. The inputs, the predictions and the scripts of the follow-up lie in the [parent directory](../README.md).

## Recomputation

Both commands start no prover.

```bash
python3 -B validation/V2-random/public_derivation_followup/rerun_validation_binary/compare_runs.py --no-write
python3 -B validation/V2-random/public_derivation_followup/summarize_public_random.py . validation/V2-random/public_derivation_followup/rerun_validation_binary --no-write
```

The first command prints `records/comparison.txt`. The second command prints the summary of the second run, which equals `records/summary.txt` apart from the line on the tool outputs.

A further run with a chosen binary uses the run script of the parent directory and the variables `PROVERIF` and `TAMARIN`.

```bash
PROVERIF=/path/to/proverif TAMARIN=/path/to/tamarin-prover \
  bash validation/V2-random/public_derivation_followup/run_public_random.sh WORKDIR
```

## Limits

The agreement covers the 5,384 Tamarin lemmas of these 200 model sets under the limits of series V2. It supports no statement on the two binaries for other inputs. The [reveal follow-up](../../../V1-families/reveal_followup/README.md) and the first [public-derivation follow-up](../../../V1-families/public_derivation_followup/README.md) of series V1 used the binary of the first run as well, and each of them has a second run of its own in its directory `rerun_validation_binary/`.
