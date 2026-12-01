# Cross-tool verification of cryptographic protocols with bounded iterative behavior

This repository is the reproduction package of the paper *A Cross-Tool Formal Verification Methodology for Cryptographic Protocols with Bounded Iterative Behavior Using ProVerif and Tamarin Prover* by Takehiko Mieno. It holds the generator `cimc`, the models, the run scripts and the records of every experimental series of the paper. Fifteen checks verify these records and recompute the reported counts without a prover.

## Contents

| Directory | Content |
| --- | --- |
| [`cimc/`](cimc/) | Generator of ProVerif and Tamarin models from a Common Iterative Model (CIM), versions 0.1.0 to 0.1.4 with their tests |
| [`cim/`](cim/) | CIM sources of the two signers and the specifications of the twelve KUDOS schedules |
| [`models/`](models/) | Sixteen generated signer models, the hand-written Tamarin theories and the kit that derives and runs their variants |
| [`runs/`](runs/) | Records of the series G, P1 to P5, L, M, X0, X1, X2 and K |
| [`validation/`](validation/) | Plan, scripts, inputs and records of the validation series V1 to V7 |
| [`exporter/`](exporter/) | Probes, patches and build recipes of the Tamarin-to-ProVerif exporter study |
| [`scheduler/`](scheduler/) | Executable checks of the two scheduler lemmas |
| [`diagnosis/`](diagnosis/) | Decision tree 1.1 of the diagnosis procedure |
| [`corpus/`](corpus/) | Sources and hashes of the public theory corpus and the subset of the evaluation data of Morio et al. |
| [`env/`](env/) | Environment records of the hosts and the pinned container image |
| [`registry/`](registry/) | Inventory of the files of the repository with SHA-256 hashes, table of normalized files and index of the series |
| [`scripts/`](scripts/) | Checks and recomputations that need Python only |
| [`docs/`](docs/) | Map from the paper to the records, guide to the prover runs and third-party notices |

## Check the records without a prover

The checks need Python 3.11 or later and no further package. Run them from the root of the repository.

```bash
bash scripts/check_all.sh
```

The variable `PYTHON` selects the interpreter, for example `PYTHON=python3.12 bash scripts/check_all.sh`. The script runs the following commands in turn and stops at the first failure.

```bash
python3 -B scripts/verify_evidence.py
python3 -B scripts/recompute_paper_numbers.py
python3 -B scripts/recompute_validation_numbers.py --check validation/expected_counts.tsv
python3 -B scripts/count_comparisons.py --check validation/expected_comparisons.tsv
python3 -B scheduler/lemma2/check_premises.py
python3 -B scripts/check_model_hashes.py
python3 -B scripts/check_kudos_models.py
python3 -B corpus/recompute_morio.py
python3 -B exporter/index_regression.py
python3 -B validation/linear_followup/check_instrumentation.py
python3 -B validation/V2-random/public_derivation_followup/rerun_validation_binary/compare_runs.py --no-write
python3 -B validation/common/compare_runs.py validation/V1-families/reveal_followup --no-write
python3 -B validation/common/compare_runs.py validation/V1-families/public_derivation_followup --no-write
python3 -B validation/monotonic_rerun/compare_rerun.py --no-write
python3 -B validation/linear_followup/gsverif_probe/check_probe.py
```

| Command | Result on an unchanged copy |
| --- | --- |
| `verify_evidence.py` | Every file except the inventory itself matches the inventory, every internal hash list matches the original hashes, and the records of the series are consistent |
| `recompute_paper_numbers.py` | 127 counts of the series G to K, M, L and of Lemma 1 equal the values of the paper |
| `recompute_validation_numbers.py` | 530 counts of the series V1 to V4 and V7 equal the stored table |
| `count_comparisons.py` | 98 counts equal the stored table. They cover the comparisons of two models that Corollary 1 covers in the planned series and in three follow-ups, the agreement per ProVerif encoding and the acceptance without a reveal in the random models |
| `check_premises.py` | The 426 inputs of the model sets and of the follow-ups on the leak satisfy five premises of Lemma 2. They hold 424 leak points, at most one per input, and 342 responders. Each leak point has no condition, releases a fresh name of its thread and carries the identity of the thread in a reveal event whose symbol no step or responder uses, and each responder checks a table under the identity that its input binds |
| `check_model_hashes.py` | 19 derived theory variants and 8 corpus theories carry the hashes of the screening records |
| `check_kudos_models.py` | 24 regenerated KUDOS model inputs are byte-identical to the archived inputs |
| `recompute_morio.py` | The 41 rows of the corpus subset follow from the evaluation data |
| `index_regression.py` | The index of the 540 exporter stages follows from the stage files |
| `check_instrumentation.py` | The 212 instrumented files of the linear follow-up satisfy the syntactic premises of the linearity axiom |
| `compare_runs.py` | The two runs of the public-derivation follow-up of the random models return the same answer in all 10,768 records and the same number of steps in all 5,384 Tamarin results |
| `compare_runs.py` of `validation/common/` | The two runs of the reveal follow-up and of the public-derivation follow-up of series V1 return the same answer in all 64 and in all 92 records and the same number of steps in all 32 and in all 48 Tamarin results |
| `compare_rerun.py` | The rerun under the monotonic runner returns all 9,119 verdicts and all 4,733 numbers of steps of the first run, and seven time limits of Tamarin end with a verdict |
| `check_probe.py` | The tables of the probe with GSVerif agree with its logs. GSVerif translates the control and stops on all four inputs of LMS(1,1) |

## Regenerate the models

The generator needs Python only. The following commands run its unit tests, check the hashes of the sixteen signer models, regenerate the 1,728 model files of the validation series and run the checks of the two scheduler lemmas.

```bash
(cd cimc/v0.1.2 && python3 -B tests/test_correspondence_guards.py && python3 -B tests/test_hygiene.py && python3 -B tests/test_al.py)
(cd models/generated && sha256sum -c --quiet SHA256SUMS)
python3 -B validation/common/regen_check.py --cimc cimc/v0.1.2 \
    validation/V1-families/sets validation/V2-random/sets validation/V2-boundary/sets/controls \
    validation/V4-mutation/sets/LMOTS__control validation/V4-mutation/sets/LMS_S2__control
python3 -B scheduler/lemma1/run_checks.py
bash scheduler/lemma2/run_checks.sh
```

The regeneration reports 216 sets and 1,728 identical model files. The same command with `--cimc cimc/v0.1.4` reports the same numbers, because version 0.1.4 changes the name of the correspondence hypothesis in the reports and no model file. The two scheduler checks report 21 passing tests and four suites without an unexpected result. The README of each directory lists further commands.

## The label "Theorem 1" in archived reports

The side-condition reports and the comments of the generator versions 0.1.0 to 0.1.3 call the cross-tool correspondence "Theorem 1". This label is wrong. The statement is Hypothesis 1 of the paper, and it is unproved. Two lemmas of the paper relate abstract schedulers for two of its four parts, each under its premises and one of them only for one thread without responders, tables and leaks. The adequacy of these schedulers for the semantics of ProVerif and Tamarin and the two other parts have no proof. Read every "Theorem 1" in an archived report, grade table or comment as "Hypothesis 1".

The line of the condition `Bound(e)` cites "Theorem 1(e)", and version 0.1.4 prints "Hypothesis 1(e)" there. Hypothesis 1 of the paper has the four parts (a) to (d) and no part (e). The citation denotes the consequence that the paper states directly after the hypothesis. By part (a) and Proposition 1(ii), the unrolled encoding with bound n has the traces of the standard system T whenever the longest chain of updates has at most n steps.

The archive keeps the label, because the recorded hashes cover the bytes of these files. Version 0.1.4 of the generator prints "Hypothesis 1" and writes the same model files up to the line that names the version, as the regeneration above confirms. The [notes on the generator](cimc/README.md) list the differences between the versions. The following command lists the affected reports.

```bash
git grep -l "Theorem 1" -- '*_checks.txt'
```

## Words of the paper and words of the archive

The paper calls the order of the trace sets of the four Tamarin variants the inclusion order, because the variants with one clone and with one rollback lie on two branches, and the paper claims no inclusion between them. The scripts and the archived records say "inclusion chain". The paper calls the twelve family members of V1 and the 200 random models of V2 the planned series, where summaries of the archive say "planned aggregate". The paper counts conclusive records where the archive counts verdicts. The archive keeps its words, because the recorded hashes cover the bytes of the records. The proofs of the paper and its detailed report of every series are in its Supplementary Materials, Text S2 and Text S3.

## Rerun the provers

The runs of the paper used ProVerif 2.05, Tamarin 1.12.0 and Maude 3.5.1. The [reproduction guide](docs/REPRODUCTION.md) states the tools, the limits and one command per series. The [evidence map](docs/PAPER_MAPPING.md) relates each series, table and claim of the paper to its records and names the records that this repository lacks.

## Integrity of the files

The inventory [`registry/repository-files.tsv`](registry/repository-files.tsv) lists the size and the SHA-256 hash of every file of the repository except the inventory itself. Model files, inputs and verdict records keep the bytes of the runs. The published bytes of 651 other files differ from the bytes of the runs. In 623 logs and environment records, placeholders replace host names and local paths. Eight files carry notes, headings or messages in English translation, and 20 scripts carry revised comments or default paths for the layout of this repository. The table [`registry/normalized-files.tsv`](registry/normalized-files.tsv) states the original and the published hash of each such file, and the [registry notes](registry/README.md) explain how the checks use both.

Tool outputs and third-party sources keep their wording, including the first-person plural in ProVerif messages and in license texts.

## Sources and licenses

The signer models abstract LM-OTS, LMS and HSS of [RFC 8554](https://www.rfc-editor.org/rfc/rfc8554). The exporter study starts from a [pinned commit of the development branch of Tamarin](https://github.com/tamarin-prover/tamarin-prover/tree/c293106913ccf7bb41f49b0dc555a8074e8ea88c) and from the [artifact of Morio, Ivanov and Künnemann](https://doi.org/10.5281/zenodo.21827126). The [third-party notices](docs/THIRD_PARTY_NOTICES.md) name the sources, their licenses and the modified files. The [MIT License](LICENSE) covers the author's original files.

## Citation and contact

[`CITATION.cff`](CITATION.cff) identifies the repository. Please cite the paper if these results contribute to other work. The paper names the release `v1.0`, which Zenodo archives under the DOI [10.5281/zenodo.24711388](https://doi.org/10.5281/zenodo.24711388). The page [`docs/RELEASES.md`](docs/RELEASES.md) relates the releases of the repository to the versions of the paper and to their archives.

Takehiko Mieno, EPSON AVASYS Corporation, Ueda, Nagano, Japan, `mieno.takehiko2@exc.epson.co.jp`
