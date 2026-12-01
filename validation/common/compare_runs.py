#!/usr/bin/env python3
"""Compare the two runs of a follow-up of series V1.

    python3 -B validation/common/compare_runs.py FOLLOWUP [--no-write]

FOLLOWUP is validation/V1-families/reveal_followup or
validation/V1-families/public_derivation_followup. The first run lies in
FOLLOWUP/sets and used the second Tamarin binary of release 1.12.0. The
second run lies in FOLLOWUP/rerun_validation_binary/sets and used the binary
of the validation series. The script starts no prover. It compares

  1. the generated files of both runs with each other and with
     FOLLOWUP/models.sha256,
  2. every ProVerif and every Tamarin record of both runs,
  3. the environment records of both runs with the records of the member of
     series V1 from which each set derives,
  4. the sums of the measured times.

It prints the comparison and writes
FOLLOWUP/rerun_validation_binary/records/comparison.txt. With --no-write it
writes no file. The exit status is 0 if the two runs agree in every answer,
in every number of steps and in every model hash, and 1 otherwise.
"""
import hashlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, '..', '..'))
V1 = os.path.join(ROOT, 'validation', 'V1-families', 'sets')
RUNNER = os.path.join(HERE, 'run_set_monotonic.py')
TOOLS = (('pv_results.jsonl', 'query', 'ProVerif'), ('tam_results.jsonl', 'lemma', 'Tamarin'))


def sha256(path):
    with open(path, 'rb') as handle:
        return hashlib.sha256(handle.read()).hexdigest()


def records(path, key):
    """Rows of a record file. If a job has several records, the last one counts."""
    table, rows = {}, 0
    with open(path, encoding='utf-8') as handle:
        for line in handle:
            if line.strip():
                record = json.loads(line)
                table[(record['model'], record[key])] = record
                rows += 1
    return table, rows


def environment(directory):
    with open(os.path.join(directory, 'results', 'environment.json'), encoding='utf-8') as handle:
        return json.load(handle)


def build(version):
    revision = re.search(r'Git revision: ([^|]*)', version)
    compiled = re.search(r'Compiled at: ([^|]*)', version)
    return 'Git revision: %s, Compiled at: %s' % (revision.group(1).strip() if revision else '?',
                                                  compiled.group(1).strip() if compiled else '?')


def generated(directory):
    return sorted(name for name in os.listdir(directory) if os.path.isfile(os.path.join(directory, name)))


def main():
    arguments = [a for a in sys.argv[1:] if a != '--no-write']
    if len(arguments) != 1:
        sys.exit(__doc__)
    followup = os.path.abspath(arguments[0])
    first = os.path.join(followup, 'sets')
    second = os.path.join(followup, 'rerun_validation_binary', 'sets')
    out = []
    say = out.append
    say('Two runs of the follow-up %s' % os.path.relpath(followup, ROOT).replace(os.sep, '/'))
    say('first run: sets, second run: rerun_validation_binary/sets')
    say('')

    expected = {}
    with open(os.path.join(followup, 'models.sha256'), encoding='utf-8') as handle:
        for line in handle:
            if line.strip():
                digest, name = line.split(None, 1)
                expected[name.strip()] = digest
    sets = sorted(name for name in os.listdir(first) if os.path.isdir(os.path.join(first, name)))
    sets_second = sorted(name for name in os.listdir(second) if os.path.isdir(os.path.join(second, name)))
    files = identical = listed = 0
    for name in sets:
        for item in generated(os.path.join(first, name)):
            files += 1
            a = sha256(os.path.join(first, name, item))
            other = os.path.join(second, name, item)
            identical += os.path.isfile(other) and a == sha256(other)
            relative = 'sets/%s/%s' % (name, item)
            listed += expected.get(relative) == a
    say('1. Model sets and generated files')
    say('   sets in both runs: %d' % len(set(sets) & set(sets_second)))
    say('   generated files: %d, byte-identical in both runs: %d, listed in models.sha256 with this hash: %d of %d entries'
        % (files, identical, listed, len(expected)))
    say('')

    count = {}
    answers = {}
    several = [0, 0]
    rows_total = [0, 0]
    seconds = {'ProVerif': [0.0, 0.0], 'Tamarin': [0.0, 0.0]}
    differences = []
    for name in sets:
        for filename, key, tool in TOOLS:
            a, rows_a = records(os.path.join(first, name, 'results', filename), key)
            b, rows_b = records(os.path.join(second, name, 'results', filename), key)
            rows_total[0] += rows_a
            rows_total[1] += rows_b
            several[0] += rows_a - len(a)
            several[1] += rows_b - len(b)
            for job in sorted(set(a) | set(b)):
                count[(tool, 'jobs')] = count.get((tool, 'jobs'), 0) + 1
                if job not in a or job not in b:
                    differences.append('%s %s %s: record in one run only' % (name, job[0], job[1]))
                    continue
                x, y = a[job], b[job]
                answers[y['verdict']] = answers.get(y['verdict'], 0) + 1
                for field in ('verdict', 'sha256', 'timeout_s', 'rc') + (('quantifier', 'steps', 'raw', 'heap_cap') if tool == 'Tamarin' else ()):
                    same = x.get(field) == y.get(field)
                    count[(tool, field)] = count.get((tool, field), 0) + same
                    if not same and field in ('verdict', 'sha256', 'quantifier', 'steps'):
                        differences.append('%s %s %s: %s %r and %r' % (name, job[0], job[1], field, x.get(field), y.get(field)))
                if tool == 'Tamarin':
                    seconds[tool][0] += x.get('seconds') or 0
                    seconds[tool][1] += y.get('seconds') or 0
        # ProVerif runs once per file, and every query of a file carries the seconds of the file.
        for index, run in enumerate((first, second)):
            table, _ = records(os.path.join(run, name, 'results', 'pv_results.jsonl'), 'query')
            per_file = {}
            for (model, _), record in table.items():
                per_file[model] = record.get('seconds') or 0
            seconds['ProVerif'][index] += sum(per_file.values())
    pv, tm = count.get(('ProVerif', 'jobs'), 0), count.get(('Tamarin', 'jobs'), 0)
    say('2. Records')
    say('   record lines: %d and %d, jobs with a later record that replaces an earlier one: %d and %d'
        % (rows_total[0], rows_total[1], several[0], several[1]))
    say('   ProVerif jobs: %d, same answer: %d' % (pv, count.get(('ProVerif', 'verdict'), 0)))
    say('   Tamarin jobs: %d, same result: %d, same quantifier: %d, same number of steps: %d, same result line: %d'
        % (tm, count.get(('Tamarin', 'verdict'), 0), count.get(('Tamarin', 'quantifier'), 0),
           count.get(('Tamarin', 'steps'), 0), count.get(('Tamarin', 'raw'), 0)))
    say('   same model hash: %d, same time limit: %d, same exit code: %d, same heap limit of Tamarin: %d'
        % (count.get(('ProVerif', 'sha256'), 0) + count.get(('Tamarin', 'sha256'), 0),
           count.get(('ProVerif', 'timeout_s'), 0) + count.get(('Tamarin', 'timeout_s'), 0),
           count.get(('ProVerif', 'rc'), 0) + count.get(('Tamarin', 'rc'), 0), count.get(('Tamarin', 'heap_cap'), 0)))
    say('   answers of the second run: ' + ', '.join('%s %d' % (k, answers[k]) for k in sorted(answers)))
    say('')

    runner_hash = sha256(RUNNER)
    builds = {'V1': {}, 'first': {}, 'second': {}}
    equal = {'tm_first': 0, 'tm_second': 0, 'pv_first': 0, 'pv_second': 0, 'runner_first': 0, 'runner_second': 0,
             'limits': 0, 'host': 0}
    for name in sets:
        base = os.path.join(V1, name.rsplit('_', 1)[0])
        e0, e1, e2 = environment(base), environment(os.path.join(first, name)), environment(os.path.join(second, name))
        for label, env in (('V1', e0), ('first', e1), ('second', e2)):
            builds[label][build(env['tamarin'])] = builds[label].get(build(env['tamarin']), 0) + 1
        equal['tm_first'] += e1['tamarin'] == e0['tamarin']
        equal['tm_second'] += e2['tamarin'] == e0['tamarin']
        equal['pv_first'] += e1['proverif'] == e0['proverif']
        equal['pv_second'] += e2['proverif'] == e0['proverif']
        equal['runner_first'] += e1.get('script_sha256') == runner_hash
        equal['runner_second'] += e2.get('script_sha256') == runner_hash
        equal['limits'] += e1.get('limits') == e2.get('limits')
        equal['host'] += e1.get('host') == e2.get('host') == 'host-redacted'
    say('3. Environment')
    for label, title in (('V1', 'Tamarin of the members of series V1'), ('first', 'Tamarin of the first run'),
                         ('second', 'Tamarin of the second run')):
        for text, number in sorted(builds[label].items()):
            say('   %s: %s (%d sets)' % (title, text, number))
    n = len(sets)
    say('   version record of Tamarin equal to series V1: first run %d of %d, second run %d of %d'
        % (equal['tm_first'], n, equal['tm_second'], n))
    say('   version record of ProVerif equal to series V1: first run %d of %d, second run %d of %d'
        % (equal['pv_first'], n, equal['pv_second'], n))
    say('   runner validation/common/run_set_monotonic.py with the recorded hash: first run %d of %d, second run %d of %d'
        % (equal['runner_first'], n, equal['runner_second'], n))
    say('   same limits as the first run: %d of %d, host placeholder in both runs: %d of %d' % (equal['limits'], n, equal['host'], n))
    say('')
    say('4. Time')
    say('   sum of the ProVerif file seconds: %.1f in the first run and %.1f in the second' % tuple(seconds['ProVerif']))
    say('   sum of the Tamarin lemma seconds: %.1f in the first run and %.1f in the second' % tuple(seconds['Tamarin']))
    say('')

    agreement = (not differences and identical == files and pv == count.get(('ProVerif', 'verdict'), 0)
                 and tm == count.get(('Tamarin', 'verdict'), 0) == count.get(('Tamarin', 'steps'), 0)
                 and set(sets) == set(sets_second))
    if agreement:
        say('AGREEMENT: the two runs return the same answer in all %d records, the same number of steps in all %d '
            'Tamarin results and the same hash for every model file.' % (pv + tm, tm))
    else:
        for line in differences:
            say('   ' + line)
        say('DIFFERENCE: the two runs differ in %d comparisons.' % max(len(differences), 1))
    text = '\n'.join(out) + '\n'
    sys.stdout.write(text)
    if '--no-write' not in sys.argv[1:]:
        target = os.path.join(followup, 'rerun_validation_binary', 'records', 'comparison.txt')
        with open(target, 'w', encoding='utf-8') as handle:
            handle.write(text)
    return 0 if agreement else 1


if __name__ == '__main__':
    sys.exit(main())
