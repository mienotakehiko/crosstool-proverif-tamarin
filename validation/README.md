# Validation series V1 to V7

This directory holds the plan, the scripts, the inputs and the records of the validation series of the paper. ProVerif 2.05 and Tamarin 1.12.0 produced every verdict. The commands on this page compare records and start no prover, and the [reproduction guide](../docs/REPRODUCTION.md) shows the prover runs.

| Directory | Series | Content |
| --- | --- | --- |
| [`plan/`](plan/) | all | Rules of the plan and hash lists of the inputs, the generator, the mutants and the labels |
| [`common/`](common/) | all | Runner of one model set, cross-check of verdict pairs and regeneration check |
| [`V1-families/`](V1-families/) | V1 | 12 members of the LM-OTS, LMS and one-time password families with their predictions |
| [`V1-families/reveal_followup/`](V1-families/reveal_followup/) | follow-up of V1 | Two members of the one-time password family with and without the reveal alternative ([notes](V1-families/reveal_followup/README.md)) |
| [`V1-families/reveal_followup/rerun_validation_binary/`](V1-families/reveal_followup/rerun_validation_binary/) | follow-up of V1 | Second run of that follow-up with the Tamarin binary of the validation series ([notes](V1-families/reveal_followup/rerun_validation_binary/README.md)) |
| [`V1-families/public_derivation_followup/`](V1-families/public_derivation_followup/) | follow-up of V1 | LM-OTS(2,1) and LMS(1,2) with a public derivation function, with and without the reveal alternative ([notes](V1-families/public_derivation_followup/README.md)) |
| [`V1-families/public_derivation_followup/rerun_validation_binary/`](V1-families/public_derivation_followup/rerun_validation_binary/) | follow-up of V1 | Second run of that follow-up with the Tamarin binary of the validation series ([notes](V1-families/public_derivation_followup/rerun_validation_binary/README.md)) |
| [`V1-families/public_derivation_extension/`](V1-families/public_derivation_extension/) | follow-up of V1 | Six further LM-OTS and LMS members with a public derivation function, with and without the reveal alternative ([notes](V1-families/public_derivation_extension/README.md)) |
| [`V2-random/`](V2-random/) | V2 | 200 random CIMs from the seed 20261116 |
| [`V2-random/public_derivation_followup/`](V2-random/public_derivation_followup/) | follow-up of V2 | The 200 random CIMs with a public derivation function, with and without the reveal alternative ([notes](V2-random/public_derivation_followup/README.md)) |
| [`V2-random/public_derivation_followup/rerun_validation_binary/`](V2-random/public_derivation_followup/rerun_validation_binary/) | follow-up of V2 | Second run of that follow-up with the Tamarin binary of the validation series ([notes](V2-random/public_derivation_followup/rerun_validation_binary/README.md)) |
| [`V2-boundary/`](V2-boundary/) | V2 | 12 boundary probes and 4 pair-shaped probes ([notes](V2-boundary/README.md)) |
| [`linear_followup/`](linear_followup/) | follow-up of V1 and V2 | Three variants of the linear ProVerif encoding of all 212 model sets, which are the generated file, the option `[induction]` and stamps with one axiom ([notes](linear_followup/README.md)) |
| [`linear_followup/linearity_probe/`](linear_followup/linearity_probe/) | follow-up of V1 and V2 | The statement of that axiom as the only query of the linear and of the replicated encoding of all 212 model sets ([notes](linear_followup/linearity_probe/README.md)) |
| [`linear_followup/gsverif_probe/`](linear_followup/gsverif_probe/) | follow-up of V1 | Probe with GSVerif on the generated linear file of LMS(1,1) and on three variants of it ([notes](linear_followup/gsverif_probe/README.md)) |
| [`V3-diagnosis/`](V3-diagnosis/) | V3 | 41 sealed labels and the predictions of decision tree 1.1 |
| [`V4-mutation/`](V4-mutation/) | V4 | 30 mutants and 2 controls of the two signers, and 94 input mutants |
| [`V6-exporter/`](V6-exporter/) | V6 | Two exporter probes on the upstream head of Tamarin, and the benchmark of the translation artifact under the exporter builds B0 and B2 ([notes](V6-exporter/benchmark/README.md)), and the follow-up on the build B3 ([notes](V6-exporter/b3_followup/README.md)) |
| [`V7-time-limit/`](V7-time-limit/) | V7 | Ten screening jobs with a fourfold time limit |
| [`monotonic_rerun/`](monotonic_rerun/) | rerun of V1, V2 and V4 | Rerun of the 9,404 records of the wall-clock runner under the monotonic runner ([notes](monotonic_rerun/README.md)) |

Series V5 is the bounded enumeration of the schedulers of Lemma 2 in [`scheduler/lemma2/`](../scheduler/lemma2/).

## Model sets and records

A model set is one directory with the eight generated models, the side-condition report, the manifest, the input `cim.toml` and the directory `results/`. The file `results/pv_results.jsonl` holds one record per ProVerif query, `results/tam_results.jsonl` holds one record per Tamarin lemma, and `results/environment.json` states the host, the limits, the tool versions and the hash of the runner. If a job has several records, the last one counts.

The side-condition reports of the model sets carry the heading "side conditions of Theorem 1". This label of the generator versions 0.1.0 to 0.1.3 is wrong. It denotes Hypothesis 1 of the paper, which has no proof beyond two lemmas on abstract schedulers ([notice](../README.md#the-label-theorem-1-in-archived-reports)).

The script [`common/xcheck.py`](common/xcheck.py) reads the records of a set. It reports every excluded pair, that is, a property that holds on one model and has a trace on a second model whose traces all belong to the first. It also counts the properties on which both tools agree on the standard system T.

## Recompute the counts

```bash
python3 -B scripts/recompute_validation_numbers.py --check validation/expected_counts.tsv
python3 -B validation/common/regen_check.py --cimc cimc/v0.1.2 \
    validation/V1-families/sets validation/V2-random/sets validation/V2-boundary/sets/controls \
    validation/V4-mutation/sets/LMOTS__control validation/V4-mutation/sets/LMS_S2__control
(cd validation/plan && sha256sum -c --quiet inputs.sha256 inputs_renamed.sha256 mutations.sha256 labels.sha256)
```

The first command recomputes 530 counts of the series V1 to V4 and V7, including the Achievement Levels, and compares them with [`expected_counts.tsv`](expected_counts.tsv). The command `python3 -B scripts/count_comparisons.py --check validation/expected_comparisons.tsv` recounts the comparisons of two models that Corollary 1 of the paper covers, the agreement per ProVerif encoding and the acceptance without a reveal in the random models, and compares these 98 counts with [`expected_comparisons.tsv`](expected_comparisons.tsv). The second command regenerates the 1,728 model files of the 216 model sets without a failed side condition and compares them with the archived files. Generator 0.1.3 regenerates the same files, because the comparison skips the line that names the version. The third command checks the 449 entries of the four hash lists of the plan.

## Results by series

| Series | Records | Result |
| --- | --- | --- |
| V1 | 372 records on 50 properties, 322 with a verdict | No excluded pair. Both tools agree on all 43 properties that both decide on T. The verdicts confirm 346 of 372 predicted cells and contradict none |
| V1, reveal follow-up | 64 records on 8 properties, all with a verdict | No excluded pair. Both tools agree on all 8 properties on T. The authentication property of the one-time password family holds with the reveal alternative and has a trace without it. The [follow-up notes](V1-families/reveal_followup/README.md) report the runs |
| V1, second run of the reveal follow-up | 64 records, all with a verdict | The Tamarin binary of the validation series returns the answer of the first run in all 64 records and the same number of steps in all 32 Tamarin results |
| V1, public-derivation follow-up | 92 records on 12 properties, 87 with a verdict | No excluded pair. Both tools agree on all 11 properties that both decide on T. With a public derivation function, the unforgeability of the two signers holds with the reveal alternative and has a trace without it. The [follow-up notes](V1-families/public_derivation_followup/README.md) report the runs |
| V1, second run of the public-derivation follow-up | 92 records, 87 with a verdict | The Tamarin binary of the validation series returns the answer of the first run in all 92 records and the same number of steps in all 48 Tamarin results |
| V1, extension of the public-derivation follow-up | 264 records on 34 properties, 256 with a verdict | No excluded pair. Both tools agree on all 32 properties that both decide on T. With a public derivation function, the unforgeability of six further signers holds with the reveal alternative and has a trace without it. The [extension notes](V1-families/public_derivation_extension/README.md) report the runs |
| V1 and V2, linear follow-up | 3,201 ProVerif records on 1,067 properties in three variants of the linear encoding | The generated file repeats the 845 verdicts and the 218 answers "cannot be proved" of the series. The option `[induction]` decides none of the 218 open properties. With stamps on the state channel and one axiom, ProVerif decides all 1,067 properties with the outcomes of Tamarin on T. ProVerif assumes the axiom, and a manual argument supports it. The [follow-up notes](linear_followup/README.md) report the runs |
| V1 and V2, probe of the linearity statement | 636 ProVerif records, one query per file | ProVerif answers "cannot be proved" for the statement of the axiom on all 212 instrumented linear files, without and with the option `[induction]`, and refutes it with a trace on all 212 replicated control files. ProVerif therefore does not prove the axiom that the linear follow-up assumes. The [probe notes](linear_followup/linearity_probe/README.md) report the runs |
| V1, probe with GSVerif | One control and four inputs from the linear file of LMS(1,1) | GSVerif translates the control and stops on all four inputs at a query without an output file, at a temporal variable and at a conjunction of events as a premise |
| V2, random | 8,192 records on 1,024 properties, 7,986 with a verdict | No excluded pair. Both tools agree on all 1,024 properties on T |
| V2, public-derivation follow-up | 10,768 records on 1,346 properties, 10,568 with a verdict | No excluded pair. Both tools agree on all 1,346 properties on T. Every property of V2 keeps its outcome in all 7,986 cells that both runs decide. With a public derivation function, authentication needs its reveal alternative in 70 of the 161 models with a verifier and has a trace with and without it in the other 91. In 51 of the 70 models, no record of a prover shows an acceptance without a reveal, in series V2 and in the follow-up alike, so the paper treats these proofs as candidates for vacuity. A [second run](V2-random/public_derivation_followup/rerun_validation_binary/README.md) with the Tamarin binary of the validation series returns the same answer in all 10,768 records. The [follow-up notes](V2-random/public_derivation_followup/README.md) report the runs |
| V2, boundary | 12 probes | Generator 0.1.2 refuses all ten probes outside its fragment. The [boundary notes](V2-boundary/README.md) report the prover runs |
| V3 | 41 items | Decision tree 1.1 assigns the labeled cause to all 41 items, which cover three of the eight causes |
| V4 | 972 records in 32 sets, and 94 input mutants | The comparison detects 12 of 26 encoding mutants and none of 4 property mutants. No verdict changes for the other mutants. The generator refuses 87 of 94 input mutants |
| V6 | 2 models | Both exports of the upstream exporter admit a witness of the forbidden event that native Tamarin excludes, and one correction per export removes it |
| V6, benchmark | 566 pairs of theory and lemma under 2 builds | B0 and B2 return a definitive outcome for the same 308 pairs, and the outcomes are equal. Five pairs of one theory change from a time limit or from no result to a syntax error of ProVerif, which the first patch causes. The [benchmark notes](V6-exporter/benchmark/README.md) report the comparison |
| V6, build B3 | 5 pairs of the YubiKey theory and the 60 pairs of the regression set of X1 | ProVerif reports the syntax error of the B2 export at line 99, character 36. Build B3 omits the type after an equality pattern of an input. ProVerif parses its five exports, each of the five pairs has its outcome class of B0, and all 60 pairs of the regression set agree with native Tamarin. The rows of B2 and the patch determine the exports of the other 561 pairs of the benchmark, which need no run under B3. The [follow-up notes](V6-exporter/b3_followup/README.md) report the runs |
| V7 | 10 jobs | All ten jobs reach the fourfold time limit of 14,400 s without a verdict |
| V1, V2 and V4, rerun under the monotonic runner | 9,404 records in 245 sets, 9,126 with a verdict | All 9,119 verdicts and all 4,733 numbers of steps of the first run return. Seven time limits of Tamarin end with a verdict, without a new excluded pair and without a change of the score of V4 |

The two unchanged controls of V4, `LMOTS__control` and `LMS_S2__control`, are the rerun of series G with generator 0.1.2. They hold 28 ProVerif and 32 Tamarin verdicts on the two signers.

The seven input mutants that the generator accepts all come from the operator `literal_numeral`. This result led to the literal check of generator 0.1.3.

## Scripts of the series

| Script | Purpose |
| --- | --- |
| `common/run_family.sh`, `common/run_set.py` | Compile the inputs of a directory, run both provers on each model set and record every verdict |
| `common/run_set_monotonic.py` | The same runner with a monotonic clock, which the LMS family, the two control probes, the later follow-ups and the rerun of the other records used |
| `V1-families/make_family.py` | Write the 12 family inputs and their predictions |
| `V1-families/summarize_e1.py` | Summarize times, proof steps and memory per family member |
| `V2-random/gen_small_cims.py` | Write the 200 random inputs from the seed and verify them against the manifest |
| `linear_followup/make_variants.py`, `linear_followup/summarize_linear.py` | Derive the two variants of every linear encoding and compare the records of the follow-up with the records of V1 and V2 |
| `linear_followup/linearity_probe/make_probe.py`, `linear_followup/linearity_probe/summarize_probe.py` | Derive the three query files of every model set and count the outcomes and the displayed derivations of the probe |
| `V2-random/public_derivation_followup/summarize_public_random.py`, `V2-random/public_derivation_followup/acceptance_check.py` | Compare the records of the follow-up on the random models with the records of V2, and sort the models by the reachability of the acceptance event |
| `V2-random/public_derivation_followup/rerun_validation_binary/compare_runs.py` | Compare the two runs of the follow-up on the random models record by record and their environment records with the records of V2 |
| `common/compare_runs.py` | Compare the two runs of the reveal follow-up or of the public-derivation follow-up of series V1 record by record and their environment records with the records of V1 |
| `monotonic_rerun/compare_rerun.py` | Compare the rerun under the monotonic runner with the records of the series, cross-check both runs and score the mutants of V4 |
| `linear_followup/check_instrumentation.py` | Check the syntactic premises of the linearity axiom on the 212 instrumented files |
| `linear_followup/gsverif_probe/check_probe.py` | Check the inputs and the tables of the probe with GSVerif against its logs |
| `V2-boundary/run_boundary.py` | Compile the probes and, on request, run both provers on them |
| `V3-diagnosis/build_labels.py`, `predict.py`, `score_diagnosis.py` | Build the labels, collect the predictions and score them |
| `V3-diagnosis/make_resource_runs.py`, `e7_items.py` | Prepare runs under chosen resource limits and derive items from the reruns of V7 |
| `V4-mutation/mutate.py`, `mutate_cim.py`, `score.py` | Write the mutants of the models and of the inputs and score the mutants |
| `V6-exporter/compare_runs.py` | Compare two result tables of the translated route |
| `V6-exporter/benchmark/summarize_benchmark.py` | Recompute the counts of the benchmark comparison from its records |
| `V6-exporter/b3_followup/summarize_b3.py` | Recompute the counts of the follow-up on the build B3 from its records |
| `V7-time-limit/select_jobs.py` | Select the ten jobs by the fixed rule |

Each script states its usage at its head. The directory names of the series carry the letter V, and the scripts keep the option names `--e1` and `--e4` and the job prefix `E7x4_` of the runs.

The following commands regenerate the original inputs and the labels of V3 in a temporary directory. The label step read the five LM-OTS sets and the 32 sets of V4.

```bash
work=$(mktemp -d)
python3 -B validation/V1-families/make_family.py "$work/family"
diff -r "$work/family" validation/V1-families/inputs/fixed
python3 -B validation/V2-random/gen_small_cims.py "$work/random" --verify validation/V2-random/manifest_20261116.tsv
mkdir "$work/lmots" && cp -r validation/V1-families/sets/lmots_* "$work/lmots/"
python3 -B validation/V3-diagnosis/build_labels.py --out "$work/labels.tsv" --e1 "$work/lmots" \
    --expected validation/V1-families/inputs/fixed/expected_e1.tsv --e4 validation/V4-mutation/sets
diff "$work/labels.tsv" validation/V3-diagnosis/labels.tsv
```

## Deviations from the plan

The [plan notes](plan/README.md) state the rules of the plan and the content of its hash lists. Two deviations occurred.

The plan assumed generator 0.1.0. Generator 0.1.2 reserves the identifiers `s0`, `c` and `x` and refuses an input pattern that consists of one constant. It therefore refused 7 of the 12 inputs of V1, which [`V1-families/refused_by_0.1.2.txt`](V1-families/refused_by_0.1.2.txt) lists, and both control probes of V2, and 161 of the 200 random inputs contain `x`. The runs use renamed inputs. The LMS family renames `s0` to `sibling0`, the one-time password family renames `c` to `rel_count`, the random models rename `x` to `recv_value`, and the two control probes use the pair-shaped input `tup('ctl', ...)`. The predictions and the seed stay unchanged. Each series keeps the original inputs under `inputs/fixed/` and the inputs of the runs under `inputs/renamed/`.

No run produced items for five of the eight causes of V3. The directory [`V3-diagnosis/resource-runs/`](V3-diagnosis/resource-runs/) holds the run under a heap limit of 64 MB that was to produce items for the cause TM-res. All eight of its jobs ended with a verdict, so the run yields no item.

## Clock

The runner `common/run_set.py` takes durations from the wall clock. The clock of the host moved during the runs, so the durations of these records are approximate. A negative duration appears in 104 records of V1, V2 and V4 and in one record of the pair-shaped probes. Both runners wait for a prover with `process.wait(timeout=...)`, which follows the monotonic clock of the system. The movement of the wall clock therefore changes the recorded durations and neither the limits nor the verdicts. The runner `common/run_set_monotonic.py` differs from `run_set.py` only in the clock of the durations.

The directory [`monotonic_rerun/`](monotonic_rerun/README.md) holds a rerun of all 9,404 records of `run_set.py` under the monotonic runner and the last limits of each job. Every verdict and every number of steps of the first run returns, and no duration of the rerun is negative. Seven jobs that reached the time limit of Tamarin in the first run end with a verdict in the rerun. A time limit therefore describes one run of a job, and the counts of the series keep the records of the first run.
