# Rerun of the records of the wall-clock runner under the monotonic runner

The runner [`run_set.py`](../common/run_set.py) wrote the records of seven members of series V1, of the 200 random models and six boundary probes of series V2 and of the 32 sets of series V4. It waits for each prover with a monotonic timer and takes the recorded duration from the wall clock, which moved during these runs, so 105 of its 9,404 records carry a negative duration ([clock](../README.md#clock)). This directory holds a rerun of all 9,404 jobs with [`run_set_monotonic.py`](../common/run_set_monotonic.py), which differs from the first runner in the clock of the duration only. The rerun lies outside the validation plan, and its records enter none of the counts of the series.

## Result

The rerun returns every verdict of the first run and every number of proof steps. Its expectation that every status stays failed in seven records, in which a time limit of Tamarin became a verdict.

| Series | Sets | Records | Same status | Same number of Tamarin steps | Time limits with a verdict in the rerun |
| --- | ---: | ---: | --- | --- | ---: |
| V1, five LM-OTS members and two OTP members | 7 | 192 | 192 of 192 | 100 of 100 | 0 |
| V2, random models | 200 | 8,192 | 8,186 of 8,192 | 4,090 of 4,090 | 6 |
| V2, boundary probes `fixed` and `pair` | 6 | 48 | 48 of 48 | 24 of 24 | 0 |
| V4 | 32 | 972 | 971 of 972 | 519 of 519 | 1 |
| Total | 245 | 9,404 | 9,397 of 9,404 | 4,733 of 4,733 | 7 |

1. All 9,119 verdicts of the first run return, and the 278 answers "cannot be proved" of ProVerif return as well. The first run has no other status than these and seven time limits of Tamarin.
2. All 4,733 Tamarin results of the first run keep their number of steps.
3. Every job keeps the hash of its model file, its time limit and its heap limit.
4. No record of the rerun carries a negative duration. The 105 records with a negative duration in the first run, between −2.17 s and −0.06 s, take between 0.16 s and 2.47 s in the rerun.
5. The rerun has 9,126 verdicts and no time limit.

## The seven records without the expected status

The launcher of the rerun stated its expectation before the run, in [`records/prediction.txt`](records/prediction.txt). It expected the same final status for every job and the same number of steps wherever the first run recorded one. The second part holds. The first part fails in the following seven jobs, each of which reached its time limit in the first run.

| Job | Limits | First run | Rerun | Peak of the sampled resident memory |
| --- | --- | --- | --- | --- |
| `uniqA` on `R045_T_cl1` | 60 s, 8g | Time limit | `falsified`, 10 steps, 39.61 s | 1,328 MiB and 1,868 MiB |
| `uniqA` on `R079_T_cl1` | 60 s, 8g | Time limit | `falsified`, 10 steps, 41.27 s | 1,320 MiB and 1,812 MiB |
| `uniqA` on `R099_T_cl1` | 60 s, 8g | Time limit | `falsified`, 10 steps, 41.37 s | 1,403 MiB and 1,749 MiB |
| `uniqA` on `R106_T_cl1` | 60 s, 8g | Time limit | `falsified`, 10 steps, 39.87 s | 1,399 MiB and 1,973 MiB |
| `uniqA` on `R165_T_cl1` | 60 s, 8g | Time limit | `falsified`, 10 steps, 38.82 s | 1,684 MiB and 1,757 MiB |
| `uniqA` on `R186_T_cl1` | 60 s, 8g | Time limit | `falsified`, 10 steps, 39.47 s | 1,793 MiB and 1,945 MiB |
| `LS3_forge` on `LMS_S2_T_omega` of the mutant `LMS_S2__check_shorten__tam` | 3,600 s, 56g | Time limit | `verified`, 9 steps, 1,412.13 s | 46,412 MiB and 49,312 MiB |

These seven are all time limits of Tamarin among the 9,404 records. The six lemmas of series V2 are the six time limits that the paper reports for this series, and the [public-derivation follow-up](../V2-random/public_derivation_followup/README.md) falsifies the same lemma in ten steps on its variants of the six models.

The seven verdicts change no conclusion of the series.

1. They add no excluded pair. The cross-check finds no excluded pair in series V1 and in the random models, 29 in the six boundary probes and 39 in series V4, in the first run and in the rerun, and the pairs are the same.
2. The score of series V4 stays at 12 detected mutants of 26. The lemma `LS3_forge` is an existence lemma, and its verdict `verified` equals the verdict of the control. The mutant `LMS_S2__check_shorten__tam` counts as detected in both runs because of two excluded pairs. The number of its outcomes that differ from the control falls from three to two.
3. No verdict concerns the standard system `T`, so the agreement of the two tools on `T` stays as it is.

**Cause.** The records name no cause. In each of the seven jobs, the peak of the sampled resident memory at the limit of the first run lies below the peak that the complete search reaches in the rerun, which fits a search that had not come as far when its limit ended it. The rerun did not control the load of the host, and the two runs took place on different days. A time limit therefore describes one run of a job and not the job. The counts of the series keep the records of the first run.

## What the rerun does not show

The rerun runs every job once, under the last limits of its record. It does not repeat the first pass of a job that received a second pass with larger limits. It gives no speed comparison, and it does not make the durations of the first run reliable. The LMS members of series V1 and the two control probes of series V2 used the monotonic runner from the start and take no part in the rerun.

## Units

The launcher ran the jobs in 508 units. Each of the 245 sets has one unit for ProVerif and one for the Tamarin jobs that share the limits of the set. A job that ended under larger limits in the first run has a unit of its own, which gives 18 further units, six in series V1 and twelve in series V4. The name of a unit states the tool, the time limit in seconds and the heap limit, for example `TM-60-8g`.

The environment record of every unit names the monotonic runner by its hash and the host by its placeholder. Its field `limits` holds the options of the runner call, including defaults for the tool that the unit does not run. The fields `timeout_s` and `heap_cap` of each record state the limits of the job. The environment records date from 30 November 2026, 09:46:10 to 16:24:58 UTC. The version records of ProVerif 2.05 and of Tamarin 1.12.0 equal those of the series in every set that has an environment record there. The four pair-shaped probes have none.

## Files

| File | Content |
| --- | --- |
| [`compare_rerun.py`](compare_rerun.py) | Compares the rerun with the series record by record, cross-checks both against the inclusion chain and scores the mutants of series V4 |
| `units/<series>/<set>/<unit>/` | `environment.json` of the runner and `pv_results.jsonl` or `tam_results.jsonl` of the unit |
| [`records/summary.txt`](records/summary.txt) | Output of `compare_rerun.py` |
| [`records/comparison.tsv`](records/comparison.tsv) | One row per job with the model hash, the limits and the status, the number of steps, the duration and the exit code in both runs |
| [`records/changes.tsv`](records/changes.tsv) | The seven jobs whose status differs |
| [`records/raw-result-lines.tsv`](records/raw-result-lines.tsv) | Result line and SHA-256 hash of the complete tool output of every job of the rerun |
| [`records/units.tsv`](records/units.tsv) | Tool, number of records, exit code of the runner and date of every unit |
| [`records/prediction.txt`](records/prediction.txt) | Expectation that the launcher stated before the run |
| [`records/versions.json`](records/versions.json) | SHA-256 hashes of the three binaries and of the runner, and the hash of the list of first records that the launcher used |

The raw outputs of the rerun name local paths and stay outside the repository, like the launcher and its list of first records. `compare_rerun.py` reads the first records from the series directories instead of this list.

## Recomputation

The command starts no prover and prints `records/summary.txt`.

```bash
python3 -B validation/monotonic_rerun/compare_rerun.py --no-write
```

A new run of one unit uses the runner with the limits of the unit. The option `--out` names a directory outside the repository.

```bash
python3 -B validation/common/run_set_monotonic.py validation/V2-random/sets/r045 --out WORKDIR \
  --skip-proverif --tm-timeout 60 --heap 8g
```
