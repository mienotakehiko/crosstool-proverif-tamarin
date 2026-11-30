"""Regression test: rerun al_assign on the stored sandbox records of
LMS_S2 and LMOTS and compare with the stored JSON. Run from the directory
of this version after generating out/lms_s2 and out/lmots.

The stored JSON files are outputs of version 0.1.0, which called the
correspondence hypothesis "Theorem 1". The comparison maps this name to
"Hypothesis 1", the name that version 0.1.4 prints."""
import json, subprocess, sys, tempfile, os
CASES = [('lms_s2', 'LMS_S2'), ('lmots', 'LMOTS')]
bad = 0
for cim, name in CASES:
    with tempfile.TemporaryDirectory() as d:
        pre = os.path.join(d, 'al')
        subprocess.run([sys.executable, '-m', 'cimc.al_assign', f'cims/{cim}.toml',
                        f'out/{cim}/{name}_checks.txt', '-o', pre,
                        '--pv', f'tests/data/{cim}_pv_sandbox.jsonl',
                        '--tm', f'tests/data/{cim}_tam_sandbox.tsv'],
                       check=True, stdout=subprocess.DEVNULL)
        got = json.load(open(pre + '.json'))
    exp = json.loads(open(f'tests/data/al_{cim}_sandbox.json', encoding='utf-8').read().replace('Theorem 1', 'Hypothesis 1'))
    for k in ('cimc', 'al_assign_sha256', 'diagnosis_sha256'):
        got.pop(k, None); exp.pop(k, None)
    ok = got == exp
    bad += not ok
    print(f'{name}: {"SAME" if ok else "DIFF"}')
sys.exit(1 if bad else 0)
