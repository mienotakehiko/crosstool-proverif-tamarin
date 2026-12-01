# Generator cimc

The generator `cimc` compiles one Common Iterative Model into eight models and checks the side conditions of the correspondence hypothesis on its own output. It needs Python 3.11 or later and no further package.

| Output file | Model |
| --- | --- |
| `*_PV_U<n>.pv` | ProVerif, state unrolled n times |
| `*_PV_Urb<n>.pv` | ProVerif, unrolled with one rollback on request |
| `*_PV_lin.pv` | ProVerif, private state channel with one output per step |
| `*_PV_rep.pv` | ProVerif, private state channel with a replicated output per step |
| `*_T_base.spthy` | Tamarin, linear state fact |
| `*_T_cl1.spthy` | Tamarin, with the rule Clone and one permitted misuse |
| `*_T_rb1.spthy` | Tamarin, with snapshots, the rule Rollback and one permitted misuse |
| `*_T_omega.spthy` | Tamarin, persistent state fact |
| `*_checks.txt` | Side conditions with the results OK, FAIL or BY-CONSTRUCTION |
| `*_manifest.json` | SHA-256 hashes of the input and of every output |

## Versions

| Version | Role in the paper |
| --- | --- |
| [`v0.1.0/`](v0.1.0/) | Generator of the first run of series G and of the sixteen models in [`models/generated/`](../models/generated/) |
| [`v0.1.1/`](v0.1.1/) | Adds the guard tests of the correspondence and decision tree 1.1 |
| [`v0.1.2/`](v0.1.2/) | Refuses reserved identifiers, unbound terms and input patterns of one constant. All models of the validation series come from this version |
| [`v0.1.3/`](v0.1.3/) | Refuses a string literal in the shape of a numeral, such as `'n1'`. Only `validation.py`, `__init__.py` and `__main__.py` differ from version 0.1.2 |
| [`v0.1.4/`](v0.1.4/) | Prints the name "Hypothesis 1" in place of "Theorem 1". No run of the paper uses this version. It regenerates the 1,728 model files of the validation series identically apart from the line that names the version |

The back ends print the numeral `k` as the ProVerif constant `n<k>` and as the Tamarin constant `'n<k>'`. A string literal `'n1'` therefore denotes the numeral 1 in the Tamarin output and a different constant in the ProVerif output. Version 0.1.2 accepts such an input, and the probe `b13_numeral_literal_pair` of [series V2](../validation/V2-boundary/) shows the resulting disagreement of the two tools. Version 0.1.3 reports the literal under `Hygiene` and writes no model.

The reports and comments of the versions 0.1.0 to 0.1.3 call the correspondence hypothesis of the paper "Theorem 1", its name in an early draft. The name is wrong. Two lemmas of the paper prove two of the four parts of the hypothesis for abstract schedulers, the rest has no proof, and the statement in the paper is the authoritative one. The line of the condition `Bound(e)` cites a part (e) in every version, and the [notice on the label](../README.md#the-label-theorem-1-in-archived-reports) explains this citation. The archived reports of these versions keep the name, because the recorded hashes cover their bytes. Version 0.1.4 prints "Hypothesis 1". It differs from version 0.1.3 in this name, in its version string, in one comment of `core.py` and in `tests/regress_al.py`, which maps the old name of the stored reports to the new one. The following command confirms that version 0.1.4 writes the model files of the validation series.

```bash
python3 -B validation/common/regen_check.py --cimc cimc/v0.1.4 \
    validation/V1-families/sets validation/V2-random/sets validation/V2-boundary/sets/controls \
    validation/V4-mutation/sets/LMOTS__control validation/V4-mutation/sets/LMS_S2__control
```

The command runs from the top of the repository and reports 216 sets and 1,728 model files that are identical up to the version line.

The comments of the generator sources cite parts of the paper by their numbers in an early draft, in every version. The Achievement Level is the subject of Section 5.4 of the paper and the diagnosis of disagreements that of Section 5.5, where the comments say Section 5.5 and Section 5.6. The side conditions that the comments place in a Table A.1 stand in Section 5.1, and the mutation studies stand in Section 9.4 and not in a Section 10. The excluded verdict pairs are Corollary 1 of the paper, where the comments say Corollary 2, and the note "Corollary 1" that the decision tree attaches to an answer "cannot be proved" on the linear encoding denotes Remark 1 of the paper. The script of the decision tree in [`diagnosis/`](../diagnosis/) carries the same comments. Table 4 keeps its number, and so does Section 4.3, which the generated Tamarin models with a misuse rule cite in a comment. The archive keeps the bytes of these files, because the inventory identifies each of them by its hash.

## Run the generator and its tests

```bash
(cd cimc/v0.1.3 && python3 -B -m cimc ../../cim/signers/lms_s2.toml "$(mktemp -d)")
(
  cd cimc/v0.1.3 &&
  python3 -B tests/test_correspondence_guards.py &&
  python3 -B tests/test_hygiene.py &&
  python3 -B tests/test_literals.py &&
  python3 -B tests/test_al.py
)
```

The four test files report 9, 13 and 5 passing unit tests and 37 passing assertions. Version 0.1.4 runs the same commands with the same results. Versions 0.1.1 and 0.1.2 run the same commands without the files that they lack. Version 0.1.0 has `tests/test_al.py` with 33 assertions.

The script `tests/regress_al.py` of the versions 0.1.0 and 0.1.2 recomputes the Achievement Levels from the stored sandbox records under `tests/data/` and compares them with the stored reports. The program `python3 -m cimc.al_assign` computes the levels and the diagnosis of a model set from its verdict records, and the validation scripts call it for the levels of series V1.

## Stored outputs of version 0.1.2

The directory [`v0.1.2/audit_0_1_2/`](v0.1.2/audit_0_1_2/) holds the outputs of the audit that accompanied version 0.1.2. They include the logs of the 9 guard tests, the 13 hygiene tests and the 37 assertions, the models before and after the change, and the ProVerif and Tamarin logs of the captured-variable counterexample. The script `audit_fix.py` produced them in the directory layout of that session. The directory [`v0.1.2/out/`](v0.1.2/out/) holds generated models of the two signers.

The hash list [`validation/plan/generator.txt`](../validation/plan/generator.txt) fixes the nine source files of version 0.1.2, and `python3 -B scripts/verify_evidence.py` compares them with it.
