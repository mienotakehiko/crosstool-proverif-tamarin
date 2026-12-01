# Public-derivation follow-up of the random models of series V2

The 200 random models of series V2 derive their chain values with the function `prf`, which their inputs declare private. An attacker who holds the seed cannot apply a private function, so the leak of these models gives the attacker no chain value. Of the 1,024 properties of V2, 729 name the reveal event, and in all of them the reveal clause is idle.

This follow-up declares `prf` public in all 200 models, changes nothing else in the model part and runs both provers again. It repeats, for the random models, what the [public-derivation follow-up](../../V1-families/public_derivation_followup/README.md) of series V1 and its [extension](../../V1-families/public_derivation_extension/README.md) did for eight signers. The follow-up lies outside the validation plan, and its 10,768 records enter no count of series V2.

## Questions

1. Do the properties of series V2 keep their outcomes on all eight models once the derivation function is public?
2. Do the 161 models with a verifier need the reveal alternative, that is, does authentication without this alternative have a trace in both tools?

## Result

The summary ends with `CONFIRMED` for all 200 sets. All four expectations of the kit hold.

| Count | ProVerif | Tamarin | Both |
| --- | ---: | ---: | ---: |
| Records | 5,384 | 5,384 | 10,768 |
| Records with a verdict | 5,184 | 5,384 | 10,568 |
| Answers `cannot be proved` | 200 | 0 | 200 |
| Cells of a property of V2 with the outcome of V2 | 3,896 | 4,090 | 7,986 |
| Cells of a property of V2 with another outcome | 0 | 0 | 0 |
| Cells of a new property with a trace | 1,288 of 1,288 | 1,288 of 1,288 | 2,576 of 2,576 |

The 1,346 properties consist of the 1,024 properties of V2 and two new properties for each of the 161 models with a verifier. ProVerif returns 1,033 answers `true` and 4,151 answers `false`, and Tamarin returns 3,292 results `verified` and 2,092 results `falsified`. The cross-check finds no excluded pair, and both tools agree on all 1,346 properties on the standard system. Every job ends under the limits of series V2, so the second pass has no job.

The 200 records without a verdict are the answer `cannot be proved` of ProVerif for the uniqueness property `uniqA` on the generated linear encoding, one per model. Series V2 shows the same answer in the same 200 cells.

**Properties of V2.** Of the 8,192 cells of model and property, 7,986 carry a verdict in both runs, and the two verdicts are equal in every one of them. The 729 properties that name the reveal event have 5,832 cells, and all of them carry the same verdict in both runs. In 200 cells neither run has a verdict. Six cells have a verdict only in this follow-up. They are the Tamarin lemma `uniqA` on the clone variant `T_cl1` of the models r045, r079, r099, r106, r165 and r186, which reached the limit of 60 s in series V2 and end here with `falsified` after 42 to 47 s in the first run and after 39 to 45 s in the second. Their models differ from those of series V2 in the declaration of `prf`, so these six results repeat no job of V2.

**New properties.** Both new properties have a trace on every model in both tools.

| Property on the standard system | ProVerif on `PV_U` | Tamarin on `T_base` | Models |
| --- | --- | --- | ---: |
| `auth`, with the reveal alternative | `true` | `verified` | 70 |
| `auth`, with the reveal alternative | `false` | `falsified` | 91 |
| `auth_noreveal` | `false` | `falsified` | 161 |
| `forge_noreveal` | `false` | `verified` | 161 |

In 70 models, authentication holds with the reveal alternative and has a trace without it, and both reachability forms agree. These 70 models need the alternative. In the other 91 models, authentication has a trace already with the alternative, as in series V2.

Of the 4,090 Tamarin results of the properties of V2, 3,326 keep their number of steps. The other 764 are exhaustive searches for `auth`, `forge` and `accept`, 191 on each of the four variants, and each grows by two to four steps because the attacker gains the function `prf`.

## Acceptance in series V2

The follow-up also shows a weakness of the property set of series V2. The script [`acceptance_check.py`](acceptance_check.py) sorts the 161 models with a verifier by the reachability of the acceptance event and writes [`records/acceptance.txt`](records/acceptance.txt) and [`records/acceptance.tsv`](records/acceptance.tsv).

| Group | Models |
| --- | ---: |
| Authentication holds in V2, and no model of the set has an acceptance without a reveal | 51 |
| Authentication holds in V2, and a model of the set has an acceptance without a reveal | 19 |
| Authentication has a trace in V2 | 91 |

In the 51 models of the first group, the property `accept` has no trace on any of the eight models in either tool, so no record of a prover shows an acceptance without a reveal. With the private function, a reveal gives the attacker no chain value, and the bounded enumeration of the atomic scheduler with one thread finds no acceptance in the same 51 models, without or after a reveal. The paper therefore treats these 51 proofs of series V2 as candidates for vacuity. The enumeration is bounded and proves no absence of an acceptance in the models of the provers.

With the public function, the property `forge_noreveal` has a trace on all eight models in both tools for every one of the 161 models. This property asks for an acceptance without a step event and does not mention the reveal event, so it shows that the premise of the authentication property is reachable and shows no acceptance without a reveal. In the 51 models, the property `accept` keeps its outcome with the public function on all eight models in both tools. The follow-up thus shows that the reveal alternative decides the verdict of the paired properties in the 70 models. It shows no acceptance without a reveal in the 51 models, and it has no control that pairs a public model with and without its leak rule.

```bash
python3 -B validation/V2-random/public_derivation_followup/acceptance_check.py --no-write
```

The script starts no prover, and its output equals `records/acceptance.txt`.

## Inputs and predictions

The script [`make_public_random_inputs.py`](make_public_random_inputs.py) derives one input per model from the input of the archived set of series V2. It removes the attribute `private` from the declaration of `prf` and keeps every other line. For the 161 models with a verifier, it appends two properties, which it derives from the properties `auth` and `forge` of the model by removing the reveal event.

| New property | Statement | Predicted outcome on the eight models |
| --- | --- | --- |
| `auth_noreveal` | An acceptance follows a step event of the thread | A trace against the property |
| `forge_noreveal` | An acceptance without a step event of the thread | Such a trace exists |

The 39 models without a verifier have no acceptance event. They receive the public function and no new property.

The directory [`sets/`](sets/) holds the 200 model sets that generator 0.1.3 writes for these inputs. No side-condition report contains a failed check. The script [`check_model_part_random.py`](check_model_part_random.py) compares the 1,600 model files with the files of series V2. Outside the first line, each file differs from its counterpart by the declaration of `prf` and, for a model with a verifier, by two further queries or lemmas, and every query or lemma of V2 occurs unchanged.

## Expectations stated before the runs

The kit of the follow-up stated four expectations before any prover ran on its files.

1. Every property of series V2 keeps the outcome of V2 on every model on which both runs decide it. The attacker gains a chain value only after the reveal event, which every property with an acceptance names, and no step of a thread depends on a chain value.
2. Both new properties have a trace on every model, in both tools. The table [`inputs/expected_public_random.tsv`](inputs/expected_public_random.tsv) states this prediction for the 2,576 cells of model and property and admits a missing outcome of ProVerif on the linear encoding.
3. On the standard system, the records of series V2 show the authentication property proved in 70 models and refuted in 91. With the public function, the 70 models therefore need the reveal alternative, and the 91 models fail with and without it.
4. No pair of outcomes contradicts the inclusion chain.

The atomic scheduler gives the second prediction without a prover. The file [`inputs/scheduler_prediction.txt`](inputs/scheduler_prediction.txt) holds its enumeration for one thread of each of the 161 public models. In every one of them, an acceptance without a step event occurs after a reveal. The run script compares the inputs and both prediction files with [`inputs/inputs.sha256`](inputs/inputs.sha256) before it starts a prover, and `records/run-info.txt` states the hash of this list.

## Files

| File | Content |
| --- | --- |
| [`make_public_random_inputs.py`](make_public_random_inputs.py) | Derives the 200 inputs, the predictions and, with `--predict`, the scheduler prediction |
| `inputs/*.toml`, [`inputs/expected_public_random.tsv`](inputs/expected_public_random.tsv) | The 200 inputs and the predicted outcomes of the new properties |
| [`inputs/scheduler_prediction.txt`](inputs/scheduler_prediction.txt) | Prediction of the atomic scheduler for the 161 models with a verifier |
| [`inputs/inputs.sha256`](inputs/inputs.sha256), [`models.sha256`](models.sha256) | Hashes of the inputs and of the 2,000 files of the 200 model sets |
| [`check_model_part_random.py`](check_model_part_random.py) | Compares the model sets with the sets of series V2 |
| [`run_public_random.sh`](run_public_random.sh) | Generates the sets, runs both provers and writes the summary |
| [`summarize_public_random.py`](summarize_public_random.py) | Cross-check against the inclusion chain, the predictions and the records of series V2 |
| [`acceptance_check.py`](acceptance_check.py) | Sorts the models with a verifier by the reachability of the acceptance event |
| [`run_with_host_placeholder.py`](run_with_host_placeholder.py) | Starts the archived runner with a placeholder for the host name |
| `sets/<set>_pub/` | The model files of the set and, under `results/`, `pv_results.jsonl`, `tam_results.jsonl` and `environment.json` of the runner |
| [`records/summary.txt`](records/summary.txt) | Records, comparison with series V2, new properties, reading of the reveal alternative and agreement of the tools |
| [`records/cells.tsv`](records/cells.tsv) | One row per record with the outcome and, for a property of V2, the outcome of V2 |
| [`records/xcheck.txt`](records/xcheck.txt), [`records/xcheck.json`](records/xcheck.json) | Cross-check of the verdicts against the inclusion chain and the predictions |
| [`records/raw-verdict-lines.tsv`](records/raw-verdict-lines.tsv) | Verdict line and SHA-256 hash of the complete tool output of every job |
| [`records/acceptance.txt`](records/acceptance.txt), [`records/acceptance.tsv`](records/acceptance.tsv) | Reachability of the acceptance event per model |
| [`records/run-info.txt`](records/run-info.txt) | Start and end time, the commit of the repository and the hashes of the two hash lists |
| [`samples/`](samples/) | Five complete tool outputs of the model r000 on the standard system |
| [`rerun_validation_binary/`](rerun_validation_binary/README.md) | Second run with the Tamarin binary of the validation series, with its records and its comparison with the first run |

The model r000 belongs to the 51 models without an acceptance in series V2. Its sample [`R000_PUB_T_base__auth_noreveal.out`](samples/R000_PUB_T_base__auth_noreveal.out) shows the trace of Tamarin, in which the attacker obtains the seed from the leak rule and applies `prf`. The other raw outputs stay outside the repository. If a job has several records, the last one counts.

## Runs of 30 November 2026

The follow-up ran twice on 30 November 2026. The directories `sets/`, `records/` and `samples/` hold the first run, and [`rerun_validation_binary/`](rerun_validation_binary/README.md) holds the second.

The first run took 62 minutes. Tamarin needed 4,036 s for its 5,384 lemmas and ProVerif 15 s for its 800 files. Both runs used a clone of this repository at commit `0548ff5`, without a modified tracked file, and the runner `validation/common/run_set_monotonic.py`. The files that the follow-up reads, namely the sets of series V2, generator 0.1.3, the runner and the cross-check, are the same at the later commits.

The Tamarin binary of the first run is another build of release 1.12.0 than the binary of series V2. Its version record names the commit of the release tag and a build tree with uncommitted changes, whereas the records of series V2 name no revision. The [reveal follow-up](../../V1-families/reveal_followup/README.md) and the first public-derivation follow-up of series V1 used the same second binary, and each of them has a second run of its own with the binary of series V1.

The second run repeats the follow-up with the binary of series V2. It returns the same answer in all 10,768 records and the same number of steps in all 5,384 Tamarin results, so every number of this document apart from the measured times holds for both runs. The comparison with series V2 therefore does not depend on the binary. All 7,986 comparable verdicts are equal, and 3,326 of the 4,090 comparable Tamarin results have the same number of steps.

## Recomputation and rerun

The summary recomputes from the records without a prover.

```bash
python3 -B validation/V2-random/public_derivation_followup/summarize_public_random.py . validation/V2-random/public_derivation_followup --no-write
```

The output equals `records/summary.txt` apart from the line on the tool outputs, which the script prints only if the raw outputs are present.

The comparison of the two runs recomputes in the same way.

```bash
python3 -B validation/V2-random/public_derivation_followup/rerun_validation_binary/compare_runs.py --no-write
```

The output equals `rerun_validation_binary/records/comparison.txt` and ends with `AGREEMENT`.

```bash
bash validation/V2-random/public_derivation_followup/run_public_random.sh WORKDIR
```

`WORKDIR` lies outside the repository and receives the model sets, the raw outputs and the records of a new run. The script checks the hashes, regenerates the 200 model sets with generator 0.1.3 and compares them with the hash list and with the sets of series V2. The first pass uses the limits of series V2, which are 60 s per ProVerif file, 60 s per Tamarin lemma and a heap of 8g. A second pass repeats every job without a verdict under 600 s, and the option `--no-retry` as second argument skips it. The variables `PROVERIF` and `TAMARIN` name the binaries, and the variable `SETS` selects model sets, for example `SETS="r000 r001 r002"`.

## Limits

The random models stem from one sampler with one thread, at most four state values and chains of at most two steps. The result extends the effective leak from eight signers to these 200 models and to no other model. The two largest LMS members of series V1 and the hand-written theories keep their private function.
