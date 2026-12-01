# Evidence map

This map relates every experimental series of the paper to its records in this repository and to the command that recomputes its counts. The paper identifies each series by a letter, and this map uses the same letters. Table and figure numbers can change between revisions of the paper, so the map names the subject of each table. The paper reports every series in detail in Text S3 of its Supplementary Materials and describes this repository in Text S4.

## Series G to K

| Series | Content and size | Records | Recomputation |
| --- | --- | --- | --- |
| G | Generated LM-OTS and LMS signers in both tools, 28 ProVerif queries and 32 Tamarin lemmas | [`runs/G/proverif/pv_results.jsonl`](../runs/G/proverif/pv_results.jsonl) for the first ProVerif run. [`LMOTS__control`](../validation/V4-mutation/sets/LMOTS__control/) and [`LMS_S2__control`](../validation/V4-mutation/sets/LMS_S2__control/) for the rerun of both tools with generator 0.1.2 | `scripts/recompute_paper_numbers.py`, `scripts/recompute_validation_numbers.py` |
| P1 to P3 | Tamarin screening of the signer, HSS and chain theories under search variants, 81, 102 and 24 jobs | [`runs/P1/`](../runs/P1/), [`runs/P2/`](../runs/P2/), [`runs/P3/`](../runs/P3/), cumulative record [`runs/screening/records.jsonl`](../runs/screening/records.jsonl) | `scripts/recompute_paper_numbers.py`, `scripts/check_model_hashes.py` |
| P4 | Public corpus on the standard and the cyclic build, 88 jobs | [`runs/P4/`](../runs/P4/), [`corpus/corpus.tsv`](../corpus/corpus.tsv) | `scripts/recompute_paper_numbers.py`, `scripts/check_model_hashes.py` |
| P5 | Fivefold repetition of the conclusive jobs, 225 jobs and 1,125 trials | [`runs/P5/`](../runs/P5/) | `scripts/recompute_paper_numbers.py` |
| L | Heap limits for the searches that exhaust 56 GiB, 9 runs at 8 to 32 GiB and 7 runs at 96 GiB | [`runs/L/ladder/`](../runs/L/ladder/), [`runs/L/heap96/`](../runs/L/heap96/), [`env/ec2-96g/`](../env/ec2-96g/) | `scripts/recompute_paper_numbers.py` |
| M | Mutation of generated ProVerif encodings, 20 mutants and 2 controls | [`runs/M/`](../runs/M/) | `scripts/recompute_paper_numbers.py`, `scripts/verify_evidence.py` |
| X0 | Translation of hand-written theories, 40 pairs of model and lemma | [`runs/X0/`](../runs/X0/) | `scripts/recompute_paper_numbers.py` |
| X1 | Exporter regression on three builds, 60 pairs of model and lemma and 540 stages | [`runs/X1/`](../runs/X1/), [`exporter/`](../exporter/) | `exporter/index_regression.py`, `scripts/recompute_paper_numbers.py` |
| X2 | Exporter applications to LMS and HSS, 10 pairs of model and lemma and 20 exports | [`runs/X2/`](../runs/X2/) | `scripts/recompute_paper_numbers.py` |
| K | Finite KUDOS schedules, 12 schedules, 24 model inputs and 49 lemma comparisons | [`runs/K/`](../runs/K/), [`cim/kudos/`](../cim/kudos/) | `scripts/check_kudos_models.py`, `scripts/recompute_paper_numbers.py` |
| Chain model | Summary of the seven properties of the chain theory `C1_E1g` in native Tamarin | [`runs/chain/native-closeout/native_results.json`](../runs/chain/native-closeout/native_results.json) | `scripts/recompute_paper_numbers.py` |
| Corpus | Eight public theories and 41 rows of the evaluation data of Morio et al. | [`corpus/`](../corpus/) | `corpus/recompute_morio.py` |

## Validation series V1 to V7

| Series | Content and size | Records | Recomputation |
| --- | --- | --- | --- |
| V1 | Three parameterized families in both tools, 12 members and 372 records | [`validation/V1-families/`](../validation/V1-families/) | `scripts/recompute_validation_numbers.py` |
| V2 | 200 random CIMs with 1,024 properties and 8,192 records, 12 boundary probes and 4 pair-shaped probes | [`validation/V2-random/`](../validation/V2-random/), [`validation/V2-boundary/`](../validation/V2-boundary/) | `scripts/recompute_validation_numbers.py` |
| V3 | 41 sealed labels for the decision tree | [`validation/V3-diagnosis/`](../validation/V3-diagnosis/), [`validation/plan/labels.sha256`](../validation/plan/labels.sha256) | `scripts/recompute_validation_numbers.py` |
| V4 | Held-out mutation, 30 mutants and 2 controls with 972 records, and 94 input mutants | [`validation/V4-mutation/`](../validation/V4-mutation/) | `scripts/recompute_validation_numbers.py` |
| V5 | Bounded enumeration of the two schedulers of Lemma 2, 225 enumerations | [`scheduler/lemma2/`](../scheduler/lemma2/) | `bash scheduler/lemma2/run_checks.sh` |
| V6 | Exporter at the upstream head of Tamarin (commit `03215cd03e7c`), 2 models and 2 corrected exports, reported upstream as [issue 996](https://github.com/tamarin-prover/tamarin-prover/issues/996), the benchmark of the translation artifact with 566 pairs of theory and lemma under the builds B0 and B2, and the follow-up on the build B3 with 5 pairs of the benchmark and the 60 pairs of the regression set of X1 | [`validation/V6-exporter/`](../validation/V6-exporter/) | inspection of the stored outputs, `python3 -B validation/V6-exporter/benchmark/summarize_benchmark.py` and `python3 -B validation/V6-exporter/b3_followup/summarize_b3.py` |
| V7 | Fourfold time limit, 10 jobs | [`validation/V7-time-limit/`](../validation/V7-time-limit/) | `scripts/recompute_validation_numbers.py` |

## Generator, lemmas and diagnosis

| Subject of the paper | Records | Check |
| --- | --- | --- |
| Generator and its side-condition checks | [`cimc/`](../cimc/) with 9 guard tests, 13 hygiene tests, 5 literal tests and 37 assertions on the Achievement Levels | unit tests in [`cimc/README.md`](../cimc/README.md) |
| Third counterexample (literal in the shape of a numeral) | [`cimc/v0.1.3/`](../cimc/v0.1.3/), probe `b13_numeral_literal_pair` in [`validation/V2-boundary/`](../validation/V2-boundary/) | `validation/V2-boundary/run_boundary.py` |
| Lemma 1 (restricted scheduler) | [`scheduler/lemma1/`](../scheduler/lemma1/) with 21 stored passes | `scheduler/lemma1/run_checks.py` |
| Lemma 2 (unrolled scheduler) | [`scheduler/lemma2/`](../scheduler/lemma2/) | `scheduler/lemma2/run_checks.sh` |
| Two premises of Lemma 2 on responders and on leak points, checked on the 426 inputs of the model sets and of the follow-ups on the leak | [`scheduler/lemma2/check_premises.py`](../scheduler/lemma2/check_premises.py) | `python3 -B scheduler/lemma2/check_premises.py` |
| Comparisons that Corollary 1 covers in the planned series and in the follow-ups on the leak, agreement per ProVerif encoding, acceptance without a reveal in the random models and execution witness of the signers with a public derivation function | [`validation/expected_comparisons.tsv`](../validation/expected_comparisons.tsv) | `python3 -B scripts/count_comparisons.py --check validation/expected_comparisons.tsv` |
| Decision tree 1.1 | [`diagnosis/v1.1/diagnose.py`](../diagnosis/v1.1/diagnose.py), SHA-256 `d45347db969b78a5209adb13dbee3cc00b7d6047ec0c60a14d40be7cfc0de8e6` | `scripts/verify_evidence.py` |
| Reveal alternative of the signers | [`scheduler/lemma2/predict_reveal.py`](../scheduler/lemma2/predict_reveal.py) | command in [`scheduler/README.md`](../scheduler/README.md) |
| Reveal alternative in the one-time password family, prover runs | [`validation/V1-families/reveal_followup/`](../validation/V1-families/reveal_followup/) | `python3 -B validation/V1-families/reveal_followup/summarize_reveal.py --no-write` |
| Second run of that follow-up with the Tamarin binary of the validation series, and the comparison of the two runs | [`validation/V1-families/reveal_followup/rerun_validation_binary/`](../validation/V1-families/reveal_followup/rerun_validation_binary/) | `python3 -B validation/common/compare_runs.py validation/V1-families/reveal_followup --no-write` |
| Reveal alternative of two signers with a public derivation function, prover runs | [`validation/V1-families/public_derivation_followup/`](../validation/V1-families/public_derivation_followup/) | `python3 -B validation/V1-families/public_derivation_followup/summarize_public.py --no-write` |
| Second run of that follow-up with the Tamarin binary of the validation series, and the comparison of the two runs | [`validation/V1-families/public_derivation_followup/rerun_validation_binary/`](../validation/V1-families/public_derivation_followup/rerun_validation_binary/) | `python3 -B validation/common/compare_runs.py validation/V1-families/public_derivation_followup --no-write` |
| Reveal alternative of six further signers with a public derivation function, prover runs | [`validation/V1-families/public_derivation_extension/`](../validation/V1-families/public_derivation_extension/) | `python3 -B validation/V1-families/public_derivation_extension/summarize_public_extension.py . validation/V1-families/public_derivation_extension --no-write` |
| Linear ProVerif encoding with the option `[induction]` and with stamps and one axiom, ProVerif runs on the 212 model sets of V1 and V2 | [`validation/linear_followup/`](../validation/linear_followup/) | `python3 -B validation/linear_followup/summarize_linear.py . validation/linear_followup --no-write` |
| Statement of the linearity axiom as a ProVerif query, on the linear and on the replicated encoding of the 212 model sets | [`validation/linear_followup/linearity_probe/`](../validation/linear_followup/linearity_probe/) | `python3 -B validation/linear_followup/linearity_probe/summarize_probe.py validation/linear_followup/linearity_probe --no-write` |
| Probe with GSVerif on the generated linear file of LMS(1,1) and on three variants of it | [`validation/linear_followup/gsverif_probe/`](../validation/linear_followup/gsverif_probe/) | `python3 -B validation/linear_followup/gsverif_probe/check_probe.py` |
| Reveal alternative of the 200 random CIMs with a public derivation function, prover runs | [`validation/V2-random/public_derivation_followup/`](../validation/V2-random/public_derivation_followup/) | `python3 -B validation/V2-random/public_derivation_followup/summarize_public_random.py . validation/V2-random/public_derivation_followup --no-write` |
| Second run of that follow-up with the Tamarin binary of the validation series, and the comparison of the two runs | [`validation/V2-random/public_derivation_followup/rerun_validation_binary/`](../validation/V2-random/public_derivation_followup/rerun_validation_binary/) | `python3 -B validation/V2-random/public_derivation_followup/rerun_validation_binary/compare_runs.py --no-write` |
| Authentication properties of series V2 that hold without a reachable acceptance | [`validation/V2-random/public_derivation_followup/records/acceptance.txt`](../validation/V2-random/public_derivation_followup/records/acceptance.txt) | `python3 -B validation/V2-random/public_derivation_followup/acceptance_check.py --no-write` |
| Rerun of the 9,404 records of the wall-clock runner in V1, V2 and V4 under the monotonic runner, and the seven time limits that end with a verdict | [`validation/monotonic_rerun/`](../validation/monotonic_rerun/) | `python3 -B validation/monotonic_rerun/compare_rerun.py --no-write` |

## Counting rules

A record is one ProVerif query or one Tamarin lemma on one model. If a job has several records, the last one counts.

The screening counts of P1 to P4 take the last attempt of each of the 295 jobs from the cumulative record. P5 counts five trials for each of 225 conclusive jobs and compares every trial with the first run of its job. The ladder of series L holds nine new trials, and its three reference points at 56 GiB come from the records of P2.

Series X0 joins the 15 reruns after the renaming fix to the original records by theory and lemma. Of the 40 pairs, ProVerif answers `true` for 9, `false` for 1 and `cannot be proved` for 26, and 4 runs reach the time limit. The 24 translated runs that ended at a resource limit have no matched direct result, so the repository assigns no proportion to them ([`correspondence_24.tsv`](../runs/X0/resource-limited/correspondence_24.tsv)).

Series X1 compares the same 60 pairs on the three builds B0, B1 and B2. The 540 stages cover native Tamarin, export and ProVerif for each pair and build. The probes that preceded the regression form separate cohorts ([`state_comparisons.tsv`](../runs/X1/historical-probes/state_comparisons.tsv)).

Series K compares 49 lemmas in the original stage and 12 lemmas in a separate diagnostic stage. The 24 model inputs belong to 12 schedules with one ProVerif and one Tamarin input each.

The counts of the validation series follow from [`validation/common/xcheck.py`](../validation/common/xcheck.py), which counts the excluded verdict pairs and the agreement on the standard system. The Achievement Levels come from the program `al_assign` of generator 0.1.2 with decision tree 1.1. The counts of V1 and V2 refer to the renamed inputs that the [validation notes](../validation/README.md) describe.

The paper also counts the comparisons that Corollary 1 covers. For every property of a model set, [`scripts/count_comparisons.py`](../scripts/count_comparisons.py) enumerates the ordered pairs of two different models in which every trace of the second model is a trace of the first, with the placement of `xcheck.py`. The planned series hold 28,816 such pairs, of which 26,912 carry a verdict on both models, and 18,139 and 16,949 of them join a ProVerif model and a Tamarin model. No pair is excluded. The pairs share models and properties, so their number counts no independent trials. The same script counts 1,067 properties that the unrolled encoding alone decides together with Tamarin and 845 that the linear encoding alone decides.

The reveal follow-up, the public-derivation follow-up and its extension hold 64, 92 and 264 records of their own, the linear follow-up holds 3,201, the probe of the linearity statement holds 636, and the public-derivation follow-up of the random models holds 10,768 in each of its two runs. These records enter none of the counts of the validation series.

The paper states two sums over the follow-ups with a public derivation function. The 87 and 256 verdicts of the eight signers and the 10,568 verdicts of the 200 random models give 10,911 verdicts on 208 model sets. The 11, 32 and 1,346 properties on which both tools agree on the standard system give 1,389. The three summary commands of the table above print these terms, and the second run on the random models repeats the 10,568 verdicts and enters no sum.

The second runs of three follow-ups and the rerun under the monotonic runner repeat jobs of earlier runs. Their 64, 92, 10,768 and 9,404 records enter no count of the paper apart from the statements on these repetitions. The counts of the series V1, V2 and V4 keep the records of the first run, including its seven time limits of Tamarin, which the rerun turns into verdicts.

## Records that this repository lacks

| Subject | Missing record | Available instead |
| --- | --- | --- |
| Series G, first run | Tamarin outputs of the 32 lemmas | Rerun of both tools in the two control sets of V4 |
| Series L | CloudTrail export with the management events of the 96 GiB host, which contains account and network identifiers | Event times, instance type and the hash of the export in [`env/ec2-96g/instance-type.md`](../env/ec2-96g/instance-type.md) |
| Series X1 | Binaries of the three exporter builds | Recorded hashes, build logs, patches and recipes |
| Series V1 to V4 | Complete tool outputs of the runs | One record per query or lemma with the verdict line, the exit status and the hash of the model |
| Pair-shaped probes of V2 | Complete tool outputs | [`raw-verdict-lines.tsv`](../validation/V2-boundary/sets/pair/raw-verdict-lines.tsv) with the verdict line and the hash of each output |
| Reveal follow-up of V1 | Complete tool outputs | [`raw-verdict-lines.tsv`](../validation/V1-families/reveal_followup/records/raw-verdict-lines.tsv) with the verdict line and the hash of each output |
| Public-derivation follow-up of V1 | Complete tool outputs | [`raw-verdict-lines.tsv`](../validation/V1-families/public_derivation_followup/records/raw-verdict-lines.tsv) with the verdict line and the hash of each output |
| Extension of the public-derivation follow-up of V1 | Complete tool outputs | [`raw-verdict-lines.tsv`](../validation/V1-families/public_derivation_extension/records/raw-verdict-lines.tsv) with the verdict line and the hash of each output |
| Linear follow-up of V1 and V2 | Complete ProVerif outputs of 633 of the 636 files | [`raw-verdict-lines.tsv`](../validation/linear_followup/records/raw-verdict-lines.tsv) with the result line and the hash of each output, and the three complete outputs of LMS(1,2) under [`samples/`](../validation/linear_followup/samples/) |
| Probe of the linearity statement | Complete ProVerif outputs of 633 of the 636 files | [`raw-verdict-lines.tsv`](../validation/linear_followup/linearity_probe/records/raw-verdict-lines.tsv) with the result line, the hash and the derivation counts of each output, and the three complete outputs of LMS(1,2) under [`samples/`](../validation/linear_followup/linearity_probe/samples/) |
| Public-derivation follow-up of V2 | Complete tool outputs of 6,179 of the 6,184 output files | [`raw-verdict-lines.tsv`](../validation/V2-random/public_derivation_followup/records/raw-verdict-lines.tsv) with the verdict line and the hash of each output, and five complete outputs of the model r000 under [`samples/`](../validation/V2-random/public_derivation_followup/samples/) |
| Second run of the public-derivation follow-up of V2 | Complete tool outputs of the 6,184 output files, and the launcher that selected the binary | [`raw-verdict-lines.tsv`](../validation/V2-random/public_derivation_followup/rerun_validation_binary/records/raw-verdict-lines.tsv) with the verdict line and the hash of each output, and [`run-settings.json`](../validation/V2-random/public_derivation_followup/rerun_validation_binary/records/run-settings.json) with the hashes of the runner, the kit archive and the binaries |
| Second runs of the reveal follow-up and of the public-derivation follow-up of V1 | Complete tool outputs, and the launcher that prepared the scratch clone | The files `raw-verdict-lines.tsv` under [`reveal_followup/rerun_validation_binary/records/`](../validation/V1-families/reveal_followup/rerun_validation_binary/records/) and [`public_derivation_followup/rerun_validation_binary/records/`](../validation/V1-families/public_derivation_followup/rerun_validation_binary/records/) with the verdict line and the hash of each output |
| Rerun under the monotonic runner | Complete tool outputs of the 9,404 jobs, the launcher and its list of first records | [`raw-result-lines.tsv`](../validation/monotonic_rerun/records/raw-result-lines.tsv) with the result line and the hash of each output |
| Probe with GSVerif | The binary of GSVerif and a record of the address of its sources, which the notes of the probe state from a later inspection of the clone | The commit of the sources, the build log and the hash of the binary in [`validation/linear_followup/gsverif_probe/records/`](../validation/linear_followup/gsverif_probe/records/) |
| Benchmark comparison of V6 | Exported ProVerif files and tool outputs of the 1,132 jobs, and the container images | One row per job with the outcome, the error message, the time and the memory, and the hashes of the binaries of both images |
| Follow-up of V6 on the build B3 | The binary of B3, the container images and the exports of the ordinary runs of the five pairs | The build log, the hashes of the patched source and of the binary, the exports of the parser pass and the complete stage files of the regression |
| Series V3 | Items for five of the eight causes | 41 items for three causes |

The reports and grade tables of the generator versions 0.1.0 to 0.1.3, which produced every generated model of the paper, call Hypothesis 1 of the paper "Theorem 1", its name in an early draft. Version 0.1.4 prints "Hypothesis 1", and [`cimc/README.md`](../cimc/README.md) explains the name and the difference. The file names of two search heuristics differ from their job identifiers. The archived outputs of P3 and P5 use `rank-lower-s` and `rank-upper-s` for the heuristics `s` and `S`, because some file systems ignore case. The records keep the original spelling.
