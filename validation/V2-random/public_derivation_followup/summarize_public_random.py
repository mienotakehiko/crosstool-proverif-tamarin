#!/usr/bin/env python3
"""Summarize the public-derivation follow-up of the random models of series V2.

    python3 -B summarize_public_random.py REPOSITORY WORKDIR [--no-write]

REPOSITORY is the root of this reproduction package. WORKDIR holds the model
sets and the records of run_public_random.sh under sets/<set>_pub/, and for
the records of this repository the call is

    python3 -B validation/V2-random/public_derivation_followup/summarize_public_random.py . validation/V2-random/public_derivation_followup --no-write

The script starts no prover. It uses the cross-check of the
validation series (validation/common/xcheck.py) and the helper functions of
the extension of the public-derivation follow-up of series V1. It reports

  1. the records, the verdicts and the excluded pairs of the inclusion chain,
  2. the outcome of every property of series V2 against the record of V2,
  3. the outcomes of the two new properties against the prediction,
  4. the models in which the authentication property needs its reveal
     alternative on the standard system in both tools,
  5. the agreement of the two tools on the standard system, and the time.

It prints the summary and writes records/summary.txt, records/cells.tsv,
records/xcheck.txt, records/xcheck.json and, if the raw outputs are present,
records/raw-verdict-lines.tsv. With --no-write it writes no file. The exit
status is 0 if every set has records, no outcome contradicts a prediction or
the chain, and no property of V2 changes its outcome, and 1 otherwise.
"""
import collections
import importlib.util
import json
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
NEW = ('auth_noreveal', 'forge_noreveal')
COLUMNS = ('U', 'Urb', 'lin', 'rep', 'base', 'rb1', 'cl1', 'omega')


def load_module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    arguments = [a for a in sys.argv[1:] if a != '--no-write']
    write = '--no-write' not in sys.argv[1:]
    if len(arguments) != 2:
        sys.exit(__doc__)
    repository, work = arguments
    common = os.path.join(repository, 'validation', 'common')
    helper = os.path.join(repository, 'validation', 'V1-families', 'public_derivation_extension',
                          'summarize_public_extension.py')
    v2_sets = os.path.join(repository, 'validation', 'V2-random', 'sets')
    for path in (os.path.join(common, 'xcheck.py'), helper, v2_sets):
        if not os.path.exists(path):
            sys.exit(f'{path}: not found, is REPOSITORY the root of the reproduction package?')
    sys.path.insert(0, common)
    import xcheck
    ext = load_module(helper, 'summarize_public_extension')
    expected_path = os.path.join(HERE, 'inputs', 'expected_public_random.tsv')
    expected = xcheck.read_expected(expected_path)

    names = sorted(os.listdir(v2_sets))
    not_run, run_dirs = [], []
    total = collections.Counter()
    kept = collections.Counter()          # cells of V2 properties
    new_cells = collections.Counter()     # cells of the new properties, by (tool, outcome)
    need = collections.Counter()          # reading of the reveal alternative per set with a verifier
    steps = collections.Counter()
    changed, excluded, unexpected, need_open, cells, raw_rows, raw_differing = [], [], [], [], [], [], []
    seconds = collections.Counter()
    for name in names:
        setdir = os.path.join(work, 'sets', name + '_pub')
        if not os.path.exists(os.path.join(setdir, 'results', 'pv_results.jsonl')):
            not_run.append(name)
            continue
        run_dirs.append(setdir)
        report = xcheck.check_set(setdir, expected)
        total['records'] += report['records']
        total['conclusive'] += report['conclusive']
        total['properties'] += report['properties']
        total['agree_T'] += report['both_tools_agree_on_T']
        total['differ_T'] += report['both_tools_differ_on_T']
        total['predicted_without_verdict'] += len(report['unresolved'])
        excluded += [f"{name}_pub {p['property']}: holds on {p['holds_on']}, trace on {p['trace_on']}"
                     for p in report['excluded_pairs']]
        unexpected += [f"{name}_pub {u['property']} on {u['model']}: {u['outcome']} (expected {u['expected']})"
                       for u in report['unexpected']]
        new = ext.outcomes(xcheck, setdir)
        old = ext.outcomes(xcheck, os.path.join(v2_sets, name))
        for (prop, col), (outcome, _raw, old_steps, _s) in sorted(old.items()):
            found = new.get((prop, col))
            if found is None:
                changed.append(f'{name}_pub {prop} on {col}: no record')
                kept['missing'] += 1
                continue
            if outcome != 'N' and found[0] != 'N':
                if outcome == found[0]:
                    kept['same'] += 1
                    if old_steps is not None and found[2] is not None:
                        steps['compared'] += 1
                        steps['same'] += old_steps == found[2]
                else:
                    kept['different'] += 1
                    changed.append(f'{name}_pub {prop} on {col}: {outcome} in V2, {found[0]} now')
            elif outcome != 'N':
                kept['lost'] += 1
            elif found[0] != 'N':
                kept['gained'] += 1
            else:
                kept['open_in_both'] += 1
        for (prop, col), (outcome, raw, _steps, used) in sorted(new.items()):
            tool = 'Tamarin' if col in ('base', 'rb1', 'cl1', 'omega') else 'ProVerif'
            if prop in NEW:
                new_cells[(tool, outcome)] += 1
            if tool == 'Tamarin' and used is not None:
                seconds['tamarin'] += max(0.0, float(used))
            cells.append((name + '_pub', prop, col, outcome, raw))
        for record in xcheck.last_records(os.path.join(setdir, 'results', 'pv_results.jsonl'), 'query'):
            seconds[('pv', record['model'])] = max(0.0, float(record.get('seconds') or 0.0))
        if ('auth', 'base') in new:
            pv_column = 'U' if xcheck.bound_holds(setdir) else 'lin'
            on_t = {prop: (new.get((prop, pv_column), ('N',))[0], new.get((prop, 'base'), ('N',))[0])
                    for prop in ('auth', 'forge') + NEW}
            if 'N' in on_t['auth'] + on_t['forge'] + on_t[NEW[0]] + on_t[NEW[1]]:
                need['open'] += 1
                need_open.append(name + '_pub')
            elif on_t[NEW[0]] != ('W', 'W') or on_t[NEW[1]] != ('W', 'W'):
                need['new property without a trace'] += 1
            elif on_t['auth'] == ('H', 'H') and on_t['forge'] == ('H', 'H'):
                need['needs the reveal alternative'] += 1
            elif on_t['auth'] == ('W', 'W') and on_t['forge'] == ('W', 'W'):
                need['fails already with the alternative'] += 1
            else:
                need['tools differ'] += 1
        rows, differing = ext.raw_lines(xcheck, name + '_pub', setdir)
        raw_rows += rows
        raw_differing += differing
    proverif_seconds = sum(v for k, v in seconds.items() if isinstance(k, tuple))

    out = []
    done = len(run_dirs)
    out.append('Public-derivation follow-up of the random models of series V2')
    out.append(f'sets with records: {done} of {len(names)}' + (f' (missing: {", ".join(not_run[:8])}{" ..." if len(not_run) > 8 else ""})' if not_run else ''))
    out.append('')
    out.append('1. Records and inclusion chain')
    out.append(f'   records: {total["records"]}, with a verdict: {total["conclusive"]}, properties: {total["properties"]}')
    out.append(f'   excluded pairs: {len(excluded)}, outcomes against a prediction: {len(unexpected)}, '
               f'predicted outcomes without a verdict: {total["predicted_without_verdict"]}')
    for line in (excluded + unexpected)[:30]:
        out.append('      ' + line)
    out.append('')
    out.append('2. Properties of series V2 (cells of model and property)')
    out.append(f'   same outcome as in V2: {kept["same"]}, different outcome: {kept["different"]}, '
               f'no outcome in both runs: {kept["open_in_both"]}')
    out.append(f'   outcome in V2 and none now: {kept["lost"]}, none in V2 and an outcome now: {kept["gained"]}, '
               f'cells without a record: {kept["missing"]}')
    out.append(f'   Tamarin results with the same number of steps: {steps["same"]} of {steps["compared"]}')
    for line in changed[:30]:
        out.append('      ' + line)
    if len(changed) > 30:
        out.append(f'      ... and {len(changed) - 30} further cells')
    out.append('')
    out.append('3. New properties auth_noreveal and forge_noreveal (prediction: a trace on every model)')
    for tool in ('ProVerif', 'Tamarin'):
        out.append(f'   {tool:<8} trace: {new_cells[(tool, "W")]}, no trace: {new_cells[(tool, "H")]}, '
                   f'no outcome: {new_cells[(tool, "N")]}')
    out.append('')
    out.append('4. Reveal alternative on the standard system, sets with a verifier')
    out.append('   (ProVerif on the unrolled encoding, Tamarin on the base theory, auth and forge with their two new forms)')
    for key in ('needs the reveal alternative', 'fails already with the alternative', 'tools differ',
                'new property without a trace', 'open'):
        out.append(f'   {key}: {need[key]}')
    if need_open:
        out.append(f'      open: {", ".join(need_open[:12])}{" ..." if len(need_open) > 12 else ""}')
    out.append('')
    out.append('5. Agreement and time')
    out.append(f'   properties that both tools decide on the standard system: {total["agree_T"] + total["differ_T"]}, '
               f'agreeing: {total["agree_T"]}, differing: {total["differ_T"]}')
    out.append(f'   sum of the ProVerif file seconds: {proverif_seconds:.1f}, sum of the Tamarin lemma seconds: {seconds["tamarin"]:.1f}')
    if raw_rows:
        out.append(f'   tool outputs read for raw-verdict-lines.tsv: {len(raw_rows)} verdict lines, '
                   f'{len(raw_differing)} of them differ from the records')
    if done:
        out.append('   ' + ' | '.join(ext.tool_lines(run_dirs[0])[1:4]))
    out.append('')
    complete = not not_run and need['open'] == 0 and kept['missing'] == 0
    clean = not excluded and not unexpected and kept['different'] == 0 and total['differ_T'] == 0 \
        and need['tools differ'] == 0 and need['new property without a trace'] == 0 and not raw_differing
    if not done:
        verdict = 'NOT RUN: no set has records.'
    elif not clean:
        verdict = 'NOT CONFIRMED: at least one outcome contradicts a prediction, the chain or the record of V2 (see above).'
    elif not complete:
        verdict = (f'INCOMPLETE: no contradiction so far. {len(not_run)} set(s) without records, '
                   f'{need["open"]} set(s) with an open outcome on the standard system.')
    else:
        verdict = (f'CONFIRMED for all {done} sets: every property of V2 keeps its outcome where both runs decide it, '
                   f'both new properties have a trace on the standard system in both tools in all '
                   f'{need["needs the reveal alternative"] + need["fails already with the alternative"]} sets with a verifier, '
                   f'and authentication needs its reveal alternative in {need["needs the reveal alternative"]} of them.')
    out.append(verdict)
    text = '\n'.join(out) + '\n'
    sys.stdout.write(text)
    if write:
        records = os.path.join(work, 'records')
        os.makedirs(records, exist_ok=True)
        with open(os.path.join(records, 'summary.txt'), 'w', encoding='utf-8') as handle:
            handle.write(text)
        with open(os.path.join(records, 'cells.tsv'), 'w', encoding='utf-8') as handle:
            handle.write('# set\tproperty\tmodel\toutcome\traw verdict\n')
            for row in cells:
                handle.write('\t'.join(str(x) for x in row) + '\n')
        if run_dirs:
            result = subprocess.run([sys.executable, '-B', os.path.join(common, 'xcheck.py'), *run_dirs,
                                     '--expected', expected_path, '--json', os.path.join(records, 'xcheck.json')],
                                    capture_output=True, text=True)
            with open(os.path.join(records, 'xcheck.txt'), 'w', encoding='utf-8') as handle:
                handle.write(result.stdout)
        if raw_rows:
            header = ('set', 'tool', 'model', 'property', 'verdict', 'source_path_in_work_directory',
                      'source_sha256', 'result_line')
            with open(os.path.join(records, 'raw-verdict-lines.tsv'), 'w', encoding='utf-8') as handle:
                handle.write('\n'.join('\t'.join(row) for row in [header] + raw_rows) + '\n')
    sys.exit(0 if done and clean and complete else 1)


if __name__ == '__main__':
    main()
